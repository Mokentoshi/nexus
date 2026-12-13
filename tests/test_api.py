import time
import uuid

import httpx
import pytest


@pytest.fixture
def client():
    with httpx.Client(
        base_url="http://127.0.0.1:8765/api/", headers={"x-nexus": "1"}, trust_env=False
    ) as c:
        yield c


def poll(c, key, status):
    for _ in range(600):
        r = c.get("runs/" + key).json()
        if r["status"] == status:
            return r
        if r["status"] == "failed":
            pytest.fail(str(r.get("error")))
        time.sleep(0.15)
    pytest.fail("timeout")


def test_security(client):
    for payload in [
        {"actions": ["shell"]},
        {"goal": "password: bad"},
        {"budget": -2},
        {"url": "http://localhost"},
    ]:
        assert (
            client.post("runs", json={"scenario": "crm", **payload}).status_code == 422
        )
    assert (
        client.post(
            "runs", headers={"x-nexus": "0"}, json={"scenario": "crm"}
        ).status_code
        == 403
    )


def test_controls(client):
    key = uuid.uuid4().hex
    h = {"idempotency-key": key}
    for _ in range(2):
        assert (
            client.post(
                "runs", headers=h, json={"scenario": "catalog", "single": True}
            ).json()["id"]
            == key
        )
    assert client.post("runs", headers=h, json={"scenario": "crm"}).status_code == 409
    poll(client, key, "paused")
    assert client.post("runs/" + key + "/approve").status_code == 409
    client.post("runs/" + key + "/resume").raise_for_status()
    client.post("runs/" + key + "/pause").raise_for_status()
    poll(client, key, "paused")
    client.post("runs/" + key + "/stop").raise_for_status()
    poll(client, key, "stopped")


def test_limits(client):
    key = client.post("runs", json={"scenario": "catalog", "steps": 1}).json()["id"]
    for _ in range(40):
        if client.get("runs/" + key).json()["status"] == "failed":
            return
        time.sleep(0.2)
    pytest.fail("step limit")


def test_ollama(client):
    if not client.get("config").json()["local"]:
        pytest.skip("no local model")
    key = client.post(
        "runs",
        json={
            "mode": "local",
            "scenario": "qa",
            "goal": "Compare catalog products with a maximum price of $100",
        },
    ).json()["id"]
    row = poll(client, key, "success")
    assert (
        row["usage"]["tokens"] > 0
        and "Orbit" in row["csv"]
        and "Vector" not in row["csv"]
    )


def test_traces(client):
    assert client.get("traces").status_code == 200


def test_vision(client):
    if not client.get("config").json()["local"]:
        pytest.skip("no local model")
    key = (
        client.post("runs", json={"scenario": "catalog", "perception": "hybrid"})
        .raise_for_status()
        .json()["id"]
    )
    row = poll(client, key, "success")
    assert row["vision"]["tokens"] and "Orbit" in row["csv"]
