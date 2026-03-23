"""Celery tasks."""

from __future__ import annotations

import os

from app.tasks.celery_app import celery
from app.tasks.fetch_users import fetch_users_to_csv

_DEFAULT_API = "https://jsonplaceholder.typicode.com/users"
_DEFAULT_CSV = "/data/users.csv"


@celery.task(name="app.tasks.fetch_users_task")
def fetch_users_task() -> dict:
    output_path = os.environ.get("CSV_OUTPUT_PATH", _DEFAULT_CSV)
    api_url = os.environ.get("USERS_API_URL", _DEFAULT_API)
    return fetch_users_to_csv(output_path, api_url)
