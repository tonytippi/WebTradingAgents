from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re


RATING_PATTERN = re.compile(r"\*\*Rating\*\*:\s*([A-Za-z]+)", re.IGNORECASE)

SECTION_LAYOUT = [
    ("1_analysts/market.md", "market", "Market Analyst", 10),
    ("1_analysts/sentiment.md", "social", "Social Analyst", 20),
    ("1_analysts/news.md", "news", "News Analyst", 30),
    ("1_analysts/fundamentals.md", "fundamentals", "Fundamentals Analyst", 40),
    ("2_research/bull.md", "research_bull", "Bull Researcher", 50),
    ("2_research/bear.md", "research_bear", "Bear Researcher", 60),
    ("2_research/manager.md", "research_manager", "Research Manager", 70),
    ("3_trading/trader.md", "trader", "Trader", 80),
    ("4_risk/aggressive.md", "risk_aggressive", "Aggressive Analyst", 90),
    ("4_risk/neutral.md", "risk_neutral", "Neutral Analyst", 100),
    ("4_risk/conservative.md", "risk_conservative", "Conservative Analyst", 110),
    ("5_portfolio/decision.md", "portfolio_decision", "Portfolio Decision", 120),
    ("complete_report.md", "complete_report", "Complete Report", 130),
]


@dataclass
class ParsedSection:
    section_type: str
    title: str
    source_file: str
    content_markdown: str
    sort_order: int


@dataclass
class ParsedSignal:
    final_signal: str
    rating_text_raw: str
    thesis_summary: str | None = None
    entry_zone: str | None = None
    stop_zone: str | None = None
    target_zone: str | None = None


def normalize_signal(value: str | None) -> str:
    if not value:
        return "UNKNOWN"
    normalized = value.strip().upper()
    if normalized in {"BUY", "SELL", "HOLD"}:
        return normalized
    return "UNKNOWN"


def parse_final_signal(decision_path: Path | None) -> ParsedSignal | None:
    if decision_path is None or not decision_path.exists():
        return None
    content = decision_path.read_text(encoding="utf-8")
    match = RATING_PATTERN.search(content)
    raw = match.group(1) if match else "UNKNOWN"
    return ParsedSignal(
        final_signal=normalize_signal(raw),
        rating_text_raw=raw,
    )


def parse_sections(report_dir: Path) -> list[ParsedSection]:
    sections: list[ParsedSection] = []
    for relative_path, section_type, title, sort_order in SECTION_LAYOUT:
        file_path = report_dir / relative_path
        if not file_path.exists():
            continue
        sections.append(
            ParsedSection(
                section_type=section_type,
                title=title,
                source_file=str(file_path),
                content_markdown=file_path.read_text(encoding="utf-8"),
                sort_order=sort_order,
            )
        )
    return sections
