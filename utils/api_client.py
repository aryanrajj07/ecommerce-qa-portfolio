"""Reusable HTTP API client wrapping Python Requests with Allure attachments."""

from __future__ import annotations

import json
import time
from typing import Any

import allure
import requests

from utils.logger import get_logger

logger = get_logger(__name__)


class APIClient:
    """Thin wrapper over requests.Session with timing, logging, and reporting."""

    def __init__(self, base_url: str, timeout: int = 20) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"Accept": "application/json"})

    def _build_url(self, endpoint: str) -> str:
        if endpoint.startswith("http"):
            return endpoint
        return f"{self.base_url}/{endpoint.lstrip('/')}"

    def request(
        self,
        method: str,
        endpoint: str,
        *,
        params: dict[str, Any] | None = None,
        json_body: dict[str, Any] | None = None,
        data: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> requests.Response:
        url = self._build_url(endpoint)
        start = time.perf_counter()
        response = self.session.request(
            method=method.upper(),
            url=url,
            params=params,
            json=json_body,
            data=data,
            headers=headers,
            timeout=self.timeout,
        )
        elapsed_ms = (time.perf_counter() - start) * 1000
        logger.info("%s %s -> %s (%.1f ms)", method.upper(), url, response.status_code, elapsed_ms)

        try:
            summary = {
                "method": method.upper(),
                "url": url,
                "status_code": response.status_code,
                "elapsed_ms": round(elapsed_ms, 2),
                "response_preview": response.text[:1500],
            }
            allure.attach(
                json.dumps(summary, indent=2),
                name=f"API {method.upper()} {endpoint}",
                attachment_type=allure.attachment_type.JSON,
            )
        except Exception:
            pass

        return response

    def get(self, endpoint: str, **kwargs: Any) -> requests.Response:
        return self.request("GET", endpoint, **kwargs)

    def post(self, endpoint: str, **kwargs: Any) -> requests.Response:
        return self.request("POST", endpoint, **kwargs)

    def put(self, endpoint: str, **kwargs: Any) -> requests.Response:
        return self.request("PUT", endpoint, **kwargs)

    def patch(self, endpoint: str, **kwargs: Any) -> requests.Response:
        return self.request("PATCH", endpoint, **kwargs)

    def delete(self, endpoint: str, **kwargs: Any) -> requests.Response:
        return self.request("DELETE", endpoint, **kwargs)

    def close(self) -> None:
        self.session.close()
