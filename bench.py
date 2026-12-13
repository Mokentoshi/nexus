import datetime
import json
import pathlib
import statistics
import time

import httpx


def run():
    rows = []
    with httpx.Client(
        base_url="http://127.0.0.1:8765/api/runs/",
        headers={"x-nexus": "1"},
        trust_env=False,
    ) as c:
        for _ in range(2):
            for name in [
                "catalog",
                "crm",
                "recovery",
                "document",
                "injection",
                "qa",
                "parallel",
                "fallback",
            ]:
                rid = (
                    c.post("http://127.0.0.1:8765/api/runs", json={"scenario": name})
                    .raise_for_status()
                    .json()["id"]
                )
                while True:
                    data = c.get(rid).raise_for_status().json()
                    if data["status"] == "approval":
                        c.post(rid + "/approve").raise_for_status()
                    if data["status"] in ["success", "failed"]:
                        break
                    time.sleep(0.15)
                data["events"] = [
                    {k: v for k, v in e.items() if k in ["op", "ms", "note"]}
                    for e in data.get("events", [])
                ]
                print(name, data["status"], data.get("error"), flush=True)
                rows.append(data)
    pathlib.Path("benchmarks").mkdir(exist_ok=True)
    pathlib.Path(
        "benchmarks/" + datetime.datetime.now().strftime("%Y%m%d-%H%M%S") + ".json"
    ).write_text(json.dumps(rows, indent=2))
    print(statistics.mean(row["elapsed"] for row in rows))


if __name__ == "__main__":
    run()
