import time

import httpx

with httpx.Client(
    base_url="http://127.0.0.1:8765/api/", headers={"x-nexus": "1"}
) as client:
    key = (
        client.post("runs", json={"scenario": "desktop"})
        .raise_for_status()
        .json()["id"]
    )
    for _ in range(60):
        row = client.get("runs/" + key).raise_for_status().json()
        if row["status"] == "approval":
            client.post("runs/" + key + "/approve").raise_for_status()
        if row["status"] in ["success", "failed"]:
            break
        time.sleep(1)
    if row["status"] != "success" or row["csv"] != "SKU,Units\nA17,42\n":
        raise RuntimeError(row["status"])
