"""Measure targeting approaches on the same catalog; no simulated tokens."""

import asyncio
import datetime
import json
import os
import time
from pathlib import Path

from apps.browser import Task, execute


async def run():
    if not os.getenv("OLLAMA_MODEL"):
        raise RuntimeError("Set OLLAMA_MODEL to a vision model")
    rows = []

    async def allow(op):
        pass

    for rep in range(3):
        for perception in ["dom", "hybrid", "vision"]:
            task = Task(scenario="catalog", perception=perception, ceiling=150)
            state = {}
            started = time.perf_counter()
            try:
                async with asyncio.timeout(task.seconds):
                    await execute(task, state, lambda: None, allow)
                status = "success"
            except (ValueError, TimeoutError) as e:
                status = type(e).__name__
            rows.append(
                {
                    "task": task.model_dump(),
                    "round": rep,
                    "time": datetime.datetime.now(datetime.UTC).isoformat(),
                    "status": status,
                    "elapsed": round(time.perf_counter() - started, 3),
                    "vision": state.get("vision"),
                    "steps": len(state.get("events", [])),
                }
            )
            print(perception, status, rows[-1]["elapsed"], flush=True)
    Path("benchmarks/vision").mkdir(exist_ok=True)
    Path(
        "benchmarks/vision/"
        + datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        + ".json"
    ).write_text(json.dumps(rows, indent=2))


if __name__ == "__main__":
    asyncio.run(run())
