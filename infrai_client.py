"""Small typed-enough HTTP client for the observability example."""
from __future__ import annotations

import os
import time
from typing import Any

import requests


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: Any, status: int):
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail
        self.status = status


class InfraiClient:
    def __init__(self, base_url: str = "https://api.infrai.cc"):
        self.base_url = base_url.rstrip("/")
        self.key = os.environ["INFRAI_API_KEY"]

    def request(self, method: str, path: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        headers = {"Authorization": f"Bearer {self.key}"}
        for attempt in range(3):
            response = requests.request(method=method, url=f"{self.base_url}{path}", json=payload, headers=headers, timeout=20)
            envelope = response.json()
            if not envelope.get("ok"):
                error = envelope.get("error") or {}
                raise InfraiError(str(error.get("code", "REQUEST_REJECTED")), error, response.status_code)
            if response.status_code == 429 and attempt < 2:
                retry_after = response.headers.get("Retry-After")
                time.sleep(float(retry_after) if retry_after else 2**attempt)
                continue
            return envelope.get("data") or {}
        raise RuntimeError("request retries exhausted")

    def capture(self, *, title: str, message: str, exception: str, context: dict[str, Any]) -> dict[str, Any]:
        return self.request("POST", "/v1/errors/capture", {
            "title": title,
            "message": message,
            "level": "error",
            "exception": exception,
            "context": context,
            "fingerprint": ["game-backend", title],
        })

    def schedule_health_check(self, task_url: str, cron_expr: str = "*/5 * * * *") -> dict[str, Any]:
        return self.request("POST", "/v1/cron/create", {"cron_expr": cron_expr, "task": task_url})
