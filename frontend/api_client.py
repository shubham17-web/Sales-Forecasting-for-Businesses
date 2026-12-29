import os
import time
from typing import Any

import requests


class APIClientError(RuntimeError):
    pass


class APIClient:
    def __init__(
        self,
        base_url: str | None = None,
        timeout: float | None = None,
    ) -> None:
        self.base_url = (
            base_url or os.getenv("BACKEND_BASE_URL", "http://127.0.0.1:8000")
        ).rstrip("/")
        if timeout is None:
            timeout = float(os.getenv("API_TIMEOUT_SECONDS", "30"))
        self.timeout = timeout
        self.max_attempts = 3

    def get(self, path: str) -> Any:
        for attempt in range(self.max_attempts):
            try:
                response = requests.get(
                    f"{self.base_url}{path}",
                    timeout=self.timeout,
                )
                response.raise_for_status()
                return response.json()
            except requests.Timeout as exc:
                if attempt == self.max_attempts - 1:
                    raise APIClientError(
                        "The backend did not respond before the timeout."
                    ) from exc
            except requests.ConnectionError as exc:
                if attempt == self.max_attempts - 1:
                    raise APIClientError(
                        "Unable to connect to the backend API."
                    ) from exc
            except requests.HTTPError as exc:
                detail = "The backend returned an error."
                try:
                    detail = response.json().get("detail", detail)
                except (ValueError, AttributeError):
                    pass
                raise APIClientError(detail) from exc

            if attempt < self.max_attempts - 1:
                time.sleep(1)

        raise APIClientError("Unable to connect to the backend API.")
