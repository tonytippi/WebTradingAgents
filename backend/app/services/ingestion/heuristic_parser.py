from __future__ import annotations

import re

from app.services.ingestion.stable_parser import ParsedSignal


ENTRY_PATTERN = re.compile(
    r"(?:mo truoc|mua khi hoi ve vung|entry|vao lenh).*?`([^`]+)`", re.IGNORECASE
)
STOP_PATTERN = re.compile(r"(?:stop|thoat|thu?ng).*?`([^`]+)`", re.IGNORECASE)
TARGET_PATTERN = re.compile(r"(?:muc tieu|target).*?`([^`]+)`", re.IGNORECASE)


def enrich_signal_from_decision(
    content: str, signal: ParsedSignal | None
) -> ParsedSignal | None:
    if signal is None:
        return None

    lines = [line.strip(" -") for line in content.splitlines() if line.strip()]
    summary = None
    for line in lines:
        if line.lower().startswith("quyet dinh cuoi cung") or line.lower().startswith(
            "toi cung"
        ):
            summary = line
            break
    if summary is None:
        summary = next((line for line in lines if len(line) > 40), None)

    entry_match = ENTRY_PATTERN.search(content)
    stop_match = STOP_PATTERN.search(content)
    target_match = TARGET_PATTERN.search(content)

    signal.thesis_summary = summary
    signal.entry_zone = entry_match.group(1) if entry_match else None
    signal.stop_zone = stop_match.group(1) if stop_match else None
    signal.target_zone = target_match.group(1) if target_match else None
    return signal
