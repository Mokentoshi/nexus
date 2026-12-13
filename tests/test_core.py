import asyncio

import httpx
import pytest
from pydantic import ValidationError

from apps.browser import execute
from apps.router import Task, drill, route


@pytest.mark.parametrize(
    "bad",
    [
        dict(url="http://169.254.169.254"),
        dict(path="../"),
        dict(steps=0),
        dict(budget=-1),
        dict(browser="shell"),
        dict(ceiling=999999),
    ],
)
def test_policy(bad):
    with pytest.raises(ValidationError):
        Task(scenario="catalog", **bad)


@pytest.mark.asyncio
async def test_fallback():
    assert "secondary" in await drill()


@pytest.mark.asyncio
async def test_budget():
    with pytest.raises(ValueError):
        await route(
            Task(mode="cloud", scenario="crm", budget=0),
            [dict(local=False, rate=10, model="paid")],
        )


@pytest.mark.asyncio
async def test_invalid():
    with pytest.raises(ValueError):
        await route(
            Task(mode="local", scenario="crm"),
            [
                dict(
                    kind="ollama", model="broken", url="http://mock", rate=0, local=True
                )
            ],
            httpx.MockTransport(
                lambda r: httpx.Response(
                    200,
                    json={
                        "response": "not json",
                        "prompt_eval_count": 5,
                        "eval_count": 2,
                    },
                )
            ),
        )


async def allow(op):
    pass


@pytest.mark.asyncio
async def test_restart():
    state = {}
    task = Task(scenario="catalog", ceiling=100)

    async def interrupt(op):
        if op == "filter":
            raise asyncio.CancelledError

    with pytest.raises(asyncio.CancelledError):
        await execute(task, state, lambda: None, interrupt)
    assert len(state["events"]) == 1
    await execute(task, state, lambda: None, allow)
    assert (
        len(state["events"]) == 3
        and "Orbit" in state["csv"]
        and "Vector" not in state["csv"]
    )


@pytest.mark.asyncio
async def test_uncertain():
    with pytest.raises(ValueError, match="Uncertain"):
        await execute(Task(scenario="crm"), {"intent": "save"}, lambda: None, allow)


@pytest.mark.asyncio
@pytest.mark.parametrize("engine", ["chromium", "firefox", "webkit"])
async def test_browser(engine):
    state = {}
    await execute(Task(scenario="catalog", browser=engine), state, lambda: None, allow)
    assert "Vector" in state["csv"]
