"""Fetch users from a JSON API and write id, name, email to CSV."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

import httpx


def fetch_users_to_csv(output_path: str, api_url: str) -> dict[str, Any]:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with httpx.Client(timeout=30.0) as client:
        response = client.get(api_url)
        response.raise_for_status()
        users: list[dict[str, Any]] = response.json()

    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["id", "name", "email"])
        writer.writeheader()
        for user in users:
            writer.writerow(
                {
                    "id": user["id"],
                    "name": user["name"],
                    "email": user["email"],
                }
            )

    return {"path": str(path.resolve()), "rows": len(users)}
