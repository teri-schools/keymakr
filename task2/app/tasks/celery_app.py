"""Celery application: Redis broker, periodic user export."""

from __future__ import annotations

import os
from datetime import timedelta

from celery import Celery

broker = os.environ.get("CELERY_BROKER_URL", "redis://localhost:6379/0")
backend = os.environ.get("CELERY_RESULT_BACKEND", broker)

celery = Celery(
    "task2",
    broker=broker,
    backend=backend,
    include=["app.tasks.tasks"],
)

celery.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone=os.environ.get("CELERY_TIMEZONE", "UTC"),
    enable_utc=True,
)

_beat_seconds = int(os.environ.get("FETCH_USERS_INTERVAL_SECONDS", "3600"))
celery.conf.beat_schedule = {
    "fetch-users-periodic": {
        "task": "app.tasks.fetch_users_task",
        "schedule": timedelta(seconds=_beat_seconds),
    },
}

import app.tasks.tasks  # noqa: E402, F401 — register tasks
