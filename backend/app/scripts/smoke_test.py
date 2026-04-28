from __future__ import annotations

import json
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


API_BASE = "http://127.0.0.1:8000"
REPORTS_ROOT = "/home/sonnh/projects/tools/TradingAgents/reports"


def main() -> None:
    checks = [
        ("GET /reports", lambda: check_reports()),
        ("GET /jobs", lambda: check_jobs()),
        ("GET /analytics/accuracy", lambda: check_accuracy()),
        ("POST /imports/reports", lambda: check_import_enqueue()),
    ]

    failures: list[str] = []
    for label, fn in checks:
        try:
            fn()
            print(f"PASS {label}")
        except Exception as exc:  # pragma: no cover - smoke test entrypoint
            failures.append(f"FAIL {label}: {exc}")

    if failures:
        print("\n".join(failures))
        raise SystemExit(1)

    print("Smoke test completed successfully")


def check_reports() -> None:
    payload = request_json("GET", "/reports")
    require(
        "items" in payload and isinstance(payload["items"], list),
        "Missing report items",
    )
    require(
        "pagination" in payload and isinstance(payload["pagination"], dict),
        "Missing pagination",
    )


def check_jobs() -> None:
    payload = request_json("GET", "/jobs")
    require(isinstance(payload, list), "Jobs endpoint must return a list")


def check_accuracy() -> None:
    payload = request_json("GET", "/analytics/accuracy?horizon_days=5")
    require("summary" in payload, "Missing summary in accuracy response")
    require("by_ticker" in payload, "Missing by_ticker in accuracy response")


def check_import_enqueue() -> None:
    payload = request_json(
        "POST",
        "/imports/reports",
        {"reports_root": REPORTS_ROOT},
    )
    require(
        payload.get("status") in {"queued", "running", "succeeded"},
        "Unexpected import job status",
    )
    require("id" in payload, "Missing job id in import enqueue response")


def request_json(method: str, path: str, body: dict | None = None):
    data = None
    headers = {"Content-Type": "application/json"}
    if body is not None:
        data = json.dumps(body).encode("utf-8")
    request = Request(f"{API_BASE}{path}", method=method, data=data, headers=headers)
    try:
        with urlopen(request, timeout=20) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code}: {detail}") from exc
    except URLError as exc:
        raise RuntimeError(f"Unable to reach API at {API_BASE}: {exc}") from exc


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


if __name__ == "__main__":
    main()
