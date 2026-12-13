import asyncio
import copy
import json
import logging
import os
import re
import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

import httpx
from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import Response, StreamingResponse
from fastapi.staticfiles import StaticFiles
from playwright.async_api import Error as BrowserError
from prometheus_client import Counter, generate_latest
from sqlalchemy import select
from sqlalchemy.orm import Session
from starlette.middleware.trustedhost import TrustedHostMiddleware

from .browser import PLANS, execute, valid_chain
from .core import Base, Run, Task, engine
from .telemetry import buffer, latency, tracer

terminal = {"success", "failed", "stopped", "rejected"}
jobs: dict[str, asyncio.Task] = {}
count = Counter("nexus_runs", "Finished tasks", ["status"])


def get(db, id):
    row = db.get(Run, id)
    if row is None:
        raise HTTPException(404)
    return row


def update(id, **values):
    with Session(engine) as db:
        row = get(db, id)
        for k, v in values.items():
            if k == "state":
                v["commands"] = row.state.get("commands", [])
            setattr(row, k, v)
        db.commit()


@tracer.start_as_current_span(
    "run", record_exception=False, set_status_on_exception=False
)
async def work(id):
    with Session(engine) as db:
        row = get(db, id)
        task = Task.model_validate(row.task)
        state = copy.deepcopy(row.state)
    state.setdefault("start", time.time())
    state.setdefault("audit", [])

    def checkpoint():
        update(id, state=state)

    async def gate(op):
        while True:
            with Session(engine) as db:
                status = get(db, id).status
            if status == "running" or status == "step":
                if op in ("save", "sheet", "approval"):
                    state["audit"].append(["request", op, time.time()])
                    checkpoint()
                    update(id, status="approval")
                else:
                    if status == "step":
                        update(id, status="paused")
                    return
            elif status == "approved":
                update(id, status="running")
                state["audit"].append(["approved", op, time.time()])
                return
            elif status in terminal:
                raise asyncio.CancelledError
            await asyncio.sleep(0.15)

    try:
        async with asyncio.timeout(task.seconds - (time.time() - state["start"])):
            for attempt in range(3):
                try:
                    await execute(task, state, checkpoint, gate)
                    break
                except Exception as e:
                    from playwright.async_api import Error

                    if not isinstance(e, Error) or state.get("intent") or attempt == 2:
                        raise
                    state["audit"].append(["retry", type(e).__name__, time.time()])
                    await asyncio.sleep(0.4 * 2**attempt)
        status = "success"
    except (
        BrowserError,
        OSError,
        ValueError,
        KeyError,
        TypeError,
        RuntimeError,
        httpx.HTTPError,
    ) as e:
        logging.getLogger(__name__).error(
            json.dumps({"id": id, "failure": type(e).__name__}), exc_info=False
        )
        status = "failed"
        state["error"] = type(e).__name__ + (
            ": " + str(e) if isinstance(e, ValueError) and len(str(e)) < 90 else ""
        )
    state["elapsed"] = round(time.time() - state["start"], 3)
    latency.observe(state["elapsed"])
    count.labels(status).inc()
    update(id, state=state, status=status)


async def scheduler():
    while True:
        with Session(engine) as db:
            for row in db.scalars(
                select(Run)
                .where(Run.status == "queued")
                .order_by(Run.created)
                .limit(2 - len(jobs))
            ):
                row.status = "paused" if row.task.get("single") else "running"
                db.commit()
                job = jobs[row.id] = asyncio.create_task(work(row.id))
                job.add_done_callback(lambda _, key=row.id: jobs.pop(key, None))
        await asyncio.sleep(0.2)


@asynccontextmanager
async def lifespan(app):
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        for row in db.scalars(
            select(Run).where(Run.status.not_in(terminal | {"queued"}))
        ):
            row.task = {**row.task, "single": row.status == "paused"}
            row.status = "queued"
        db.commit()
    loop = asyncio.create_task(scheduler())
    yield
    tasks = [loop, *jobs.values()]
    for job in tasks:
        job.cancel()
    await asyncio.gather(*tasks, return_exceptions=True)


app = FastAPI(title="NEXUS", lifespan=lifespan)
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["localhost", "127.0.0.1", "testserver", "nexus"],
)


@app.middleware("http")
async def protect(req: Request, call_next):
    if req.method == "POST" and (
        req.headers.get("x-nexus") != "1"
        or req.headers.get("sec-fetch-site", "same-origin")
        not in {"same-origin", "none"}
    ):
        return Response(status_code=403)
    return await call_next(req)


@app.get("/api/traces")
async def traces():
    return buffer.snapshot()


@app.get("/metrics")
async def metrics():
    return Response(generate_latest(), media_type="text/plain")


@app.get("/api/benchmarks")
async def benchmarks():
    latest = max(Path("benchmarks").glob("*.json"), default=None)
    return json.loads(latest.read_text(encoding="utf-8")) if latest else []


@app.get("/api/config")
async def config():
    return {
        "plans": PLANS,
        "desktop": bool(os.getenv("DESKTOP_URL")),
        "local": bool(os.getenv("OLLAMA_MODEL")),
        "cloud": bool(os.getenv("MODELS")),
    }


@app.post("/api/runs")
async def create(
    task: Task,
    idempotency_key: str | None = Header(None, pattern="^[a-zA-Z0-9_-]{1,64}$"),
):
    if re.search(
        r"password|secret|bearer |api.key|sk-|пароль", task.goal, re.IGNORECASE
    ):
        raise HTTPException(422, "Sensitive input")
    if task.perception != "dom" and (
        task.scenario != "catalog"
        or task.mode != "demo"
        or not os.getenv("OLLAMA_MODEL")
    ):
        raise HTTPException(422, "Vision requires a local catalog session")
    if task.actions and not valid_chain(task.scenario, task.actions):
        raise HTTPException(422, "Unsupported graph")
    if task.actions and task.mode != "demo":
        raise HTTPException(422)
    with Session(engine) as db:
        row = db.get(Run, idempotency_key) if idempotency_key else None
        if row and row.task != task.model_dump():
            raise HTTPException(409)
        if not row:
            row = Run(task=task.model_dump(), id=idempotency_key)
            db.add(row)
            db.commit()
        return {"id": row.id}


def detail(row, full=True):
    s = row.state
    return dict(
        id=row.id,
        created=row.created,
        status=row.status,
        task=row.task,
        **(
            s
            if full
            else {
                "scenario": s.get("scenario", row.task["scenario"]),
                "elapsed": s.get("elapsed"),
                "steps": len(s.get("events", [])),
                "usage": s.get("usage"),
                "error": s.get("error"),
            }
        ),
    )


@app.get("/api/runs")
async def history(offset: int = 0):
    with Session(engine) as db:
        return [
            detail(row, False)
            for row in db.scalars(
                select(Run)
                .order_by(Run.created.desc())
                .offset(max(offset, 0))
                .limit(50)
            )
        ]


@app.get("/api/runs/{id}")
async def report(id: str):
    with Session(engine) as db:
        return detail(get(db, id))


@app.get("/api/runs/{id}/events")
async def events(id: str):
    async def feed():
        last = ""
        while True:
            data = await report(id)
            raw = json.dumps(data)
            if raw != last:
                yield "data: " + raw + "\n\n"
            if data["status"] in terminal:
                return
            last = raw
            await asyncio.sleep(0.35)

    await report(id)
    return StreamingResponse(feed(), media_type="text/event-stream")


@app.post("/api/runs/{id}/{action}")
async def command(
    id: str, action: Literal["pause", "resume", "approve", "reject", "stop", "step"]
):
    with Session(engine) as db:
        row = get(db, id)
        options = {
            "running": {"pause": "paused"},
            "paused": {"resume": "running", "step": "step"},
            "approval": {"approve": "approved", "reject": "rejected"},
        }
        target = options.get(row.status, {}).get(action)
        if action == "stop" and row.status not in terminal:
            target = "stopped"
        if not target:
            raise HTTPException(409)
        if target in terminal and id in jobs:
            jobs[id].cancel()
        row.status = target
        row.state = {
            **row.state,
            "commands": [*row.state.get("commands", []), [action, time.time()]],
        }
        db.commit()
        return target


app.mount("/", StaticFiles(directory="apps/web/out", html=True, check_dir=False))
