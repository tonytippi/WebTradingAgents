from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
import re


REPORT_DIR_PATTERN = re.compile(r"^(?P<ticker>.+)_(?P<stamp>\d{8}_\d{6})$")


@dataclass
class ReportCandidate:
    ticker: str
    generated_at: datetime
    report_dir: Path
    complete_report_path: Path | None
    decision_path: Path | None


def scan_report_directories(reports_root: str | Path) -> list[ReportCandidate]:
    root = Path(reports_root)
    if not root.exists():
        return []

    candidates: list[ReportCandidate] = []
    for child in sorted(root.iterdir()):
        if not child.is_dir():
            continue
        match = REPORT_DIR_PATTERN.match(child.name)
        if not match:
            continue
        generated_at = datetime.strptime(match.group("stamp"), "%Y%m%d_%H%M%S")
        complete_report_path = child / "complete_report.md"
        decision_path = child / "5_portfolio" / "decision.md"
        candidates.append(
            ReportCandidate(
                ticker=match.group("ticker"),
                generated_at=generated_at,
                report_dir=child,
                complete_report_path=complete_report_path
                if complete_report_path.exists()
                else None,
                decision_path=decision_path if decision_path.exists() else None,
            )
        )
    return candidates
