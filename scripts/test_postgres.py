"""Run against a fresh database configured by the operator."""

import os
import time

from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import text

from apps.api import app
from apps.core import engine

if not os.environ["DATABASE_URL"].startswith("postgresql+psycopg://"):
    raise RuntimeError("PostgreSQL required")
command.upgrade(Config("alembic.ini"), "head")
with engine.connect() as conn:
    print(conn.scalar(text("select version()")))
with TestClient(app, headers={"x-nexus": "1"}) as client:
    key = client.post("/api/runs", json={"scenario": "catalog"}).json()["id"]
    for _ in range(80):
        result = client.get("/api/runs/" + key).json()
        if result["status"] in ["success", "failed"]:
            break
        time.sleep(0.2)
    print(result["status"], result.get("error"))
    assert result["status"] == "success" and "Orbit" in result["csv"]
with engine.connect() as conn:
    assert (
        conn.scalar(text("select status from runs where id=:key"), {"key": key})
        == "success"
    )
