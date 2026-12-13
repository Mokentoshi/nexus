import base64
import os
import time

import httpx
from playwright.async_api import Page
from pydantic import BaseModel, Field


class Point(BaseModel):
    x: int = Field(ge=0, lt=1000)
    y: int = Field(ge=0, lt=1000)


async def click_apply(page: Page):
    model = os.environ["OLLAMA_MODEL"]
    before = await page.screenshot()
    start = time.monotonic()
    async with httpx.AsyncClient(trust_env=False, timeout=70) as client:
        data = (
            (
                await client.post(
                    os.getenv("OLLAMA_URL", "http://127.0.0.1:11434") + "/api/generate",
                    json={
                        "model": model,
                        "prompt": "Locate the center of the purple Apply button. Output x and y as normalized integers from 0 to 999, origin at top left. Return JSON only.",
                        "images": [base64.b64encode(before).decode()],
                        "format": Point.model_json_schema(),
                        "stream": False,
                        "think": False,
                        "options": {
                            "temperature": 0,
                            "num_ctx": 4096,
                            "num_predict": 64,
                        },
                        "keep_alive": "2m",
                    },
                )
            )
            .raise_for_status()
            .json()
        )
    target = Point.model_validate_json(data["response"])
    viewport = page.viewport_size
    if (
        viewport is None
        or page.url != "https://lab.test/"
        or before != await page.screenshot()
    ):
        raise ValueError("Stale viewport")
    x, y = target.x * viewport["width"] / 1000, target.y * viewport["height"] / 1000
    if not await page.evaluate(
        "([x,y])=>document.elementFromPoint(x,y)?.dataset.action==='apply'", [x, y]
    ):
        raise ValueError(f"VLM missed approved target {x:.0f},{y:.0f}")
    await page.mouse.click(x, y)
    return {
        "model": model,
        "x": x,
        "y": y,
        "tokens": data["prompt_eval_count"] + data["eval_count"],
        "ms": round(1000 * (time.monotonic() - start)),
    }
