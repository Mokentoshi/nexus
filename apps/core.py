import os
import time
import uuid
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import JSON, Float, String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Plan(Strict):
    scenario: Literal[
        "catalog",
        "crm",
        "qa",
        "document",
        "desktop",
        "recovery",
        "fallback",
        "parallel",
        "injection",
    ]
    ceiling: int = Field(default=150, ge=1, le=5000)


class Task(Plan):
    goal: str = Field(default="", max_length=400)
    mode: Literal["demo", "local", "cloud"] = "demo"
    budget: float = Field(default=0, ge=0, le=1)
    seconds: int = Field(default=120, ge=5, le=300)
    steps: int = Field(default=15, ge=1, le=30)
    browser: Literal["chromium", "firefox", "webkit"] = "chromium"
    actions: list[str] = Field(default_factory=list, max_length=20)
    perception: Literal["dom", "hybrid", "vision"] = "dom"
    single: bool = False


class Base(DeclarativeBase):
    pass


class Run(Base):
    __tablename__ = "runs"
    id: Mapped[str] = mapped_column(
        String(64), primary_key=True, default=lambda: uuid.uuid4().hex
    )
    created: Mapped[float] = mapped_column(Float(53), default=time.time, index=True)
    status: Mapped[str] = mapped_column(default="queued", index=True)
    task: Mapped[dict] = mapped_column(JSON)
    state: Mapped[dict] = mapped_column(JSON, default=dict)


engine = create_engine(os.getenv("DATABASE_URL", "sqlite:///nexus.db"))
