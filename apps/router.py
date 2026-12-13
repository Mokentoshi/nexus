import json
import os
import time

import httpx

from .cache import cache_plan
from .core import Plan, Task

cooldown: dict[str, float] = {}


async def route(task: Task, registry=None, transport=None):
    if task.mode == "demo":
        return Plan(scenario=task.scenario, ceiling=task.ceiling), {}
    prompt = (
        "Select one scenario for this goal. ceiling is maximum price in dollars, default 150. Return JSON only. Schema: "
        + json.dumps(Plan.model_json_schema())
        + " Goal: "
        + task.goal
    )
    options = registry or json.loads(os.getenv("MODELS", "[]"))
    if registry is None and os.getenv("OLLAMA_MODEL"):
        options.append(
            {
                "local": True,
                "url": os.getenv("OLLAMA_URL", "http://127.0.0.1:11434"),
                "model": os.environ["OLLAMA_MODEL"],
                "kind": "ollama",
                "rate": 0,
            }
        )
    failed: list[str] = []
    for opt in sorted(options, key=lambda o: o["rate"]):
        name = opt["model"]
        if (
            opt["local"] != (task.mode == "local")
            or cooldown.get(name, 0) > time.monotonic()
        ):
            continue
        rate = opt["rate"]
        if (
            rate < 0
            or (not opt["local"] and not rate)
            or rate * 4096 / 1e6 > task.budget
        ):
            continue
        cacheable = task.mode == "local" and transport is None and not rate
        scope = json.dumps([name, opt["url"], prompt])
        if cacheable:
            cached = await cache_plan(scope)
            if cached:
                return cached, {
                    "model": name,
                    "cache": True,
                    "estimate": 0,
                    "tokens": 0,
                    "ms": 0,
                }
        start = time.monotonic()
        try:
            async with httpx.AsyncClient(
                transport=transport, timeout=65, trust_env=False
            ) as client:
                if opt.get("kind") == "ollama":
                    res = await client.post(
                        opt["url"] + "/api/generate",
                        json={
                            "model": name,
                            "prompt": prompt,
                            "format": Plan.model_json_schema(),
                            "think": False,
                            "stream": False,
                            "keep_alive": "2m",
                            "options": {
                                "num_ctx": 4096,
                                "num_predict": 180,
                                "temperature": 0,
                            },
                        },
                    )
                    data = res.raise_for_status().json()
                    content = data["response"]
                    tokens = data["prompt_eval_count"] + data["eval_count"]
                elif opt.get("kind") == "anthropic":
                    res = await client.post(
                        opt["url"] + "/messages",
                        headers={
                            "x-api-key": os.environ[opt["key"]],
                            "anthropic-version": "2023-06-01",
                        },
                        json={
                            "model": name,
                            "max_tokens": 180,
                            "messages": [{"role": "user", "content": prompt}],
                        },
                    )
                    data = res.raise_for_status().json()
                    content = data["content"][0]["text"]
                    tokens = (
                        data["usage"]["input_tokens"] + data["usage"]["output_tokens"]
                    )
                else:
                    res = await client.post(
                        opt["url"] + "/chat/completions",
                        headers={
                            "Authorization": "Bearer "
                            + os.getenv(opt.get("key", "MODEL_KEY"), "local")
                        },
                        json={
                            "model": name,
                            "messages": [{"role": "user", "content": prompt}],
                            "max_tokens": 180,
                            "response_format": {"type": "json_object"},
                        },
                    )
                    data = res.raise_for_status().json()
                    content = data["choices"][0]["message"]["content"]
                    tokens = data.get("usage", {}).get("total_tokens")
                plan = Plan.model_validate_json(content)
                if cacheable:
                    await cache_plan(scope, plan)
                return plan, {
                    "model": name,
                    "tokens": tokens,
                    "estimate": tokens * rate / 1e6 if tokens else None,
                    "ms": round(1000 * (time.monotonic() - start)),
                    "failed": failed,
                }
        except (httpx.HTTPError, ValueError, TypeError, KeyError, IndexError) as err:
            cooldown[name] = time.monotonic() + 15
            failed.append(type(err).__name__)
            if rate:
                break
    raise ValueError("No eligible model or invalid response " + str(failed))


async def drill():
    async def handler(request):
        if request.url.host == "primary.test":
            return httpx.Response(503)
        return httpx.Response(
            200,
            json={
                "response": '{"scenario":"catalog"}',
                "prompt_eval_count": 0,
                "eval_count": 0,
            },
        )

    options = [
        {
            "local": True,
            "model": name,
            "url": "https://" + name + ".test",
            "kind": "ollama",
            "rate": 0,
        }
        for name in ("primary", "secondary")
    ]
    plan, info = await route(
        Task(mode="local", scenario="catalog"), options, httpx.MockTransport(handler)
    )
    if plan.scenario != "catalog" or info["model"] != "secondary":
        raise ValueError("Fallback failed")
    return "HTTP fixture • primary unavailable → secondary verified"
