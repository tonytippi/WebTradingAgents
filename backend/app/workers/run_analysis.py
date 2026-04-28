from __future__ import annotations

import json
import os
from pathlib import Path
from datetime import datetime


def _ensure_import_path(trading_agents_root: Path) -> None:
    import sys

    root_str = str(trading_agents_root)
    if root_str not in sys.path:
        sys.path.insert(0, root_str)


def _build_report_dir(reports_root: Path, ticker: str) -> Path:
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return reports_root / f"{ticker}_{stamp}"


def _write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def _save_report_artifacts(report_dir: Path, ticker: str, final_state: dict) -> None:
    sections: list[str] = []

    analysts = []
    if final_state.get("market_report"):
        _write_text(
            report_dir / "1_analysts" / "market.md", final_state["market_report"]
        )
        analysts.append(("Market Analyst", final_state["market_report"]))
    if final_state.get("sentiment_report"):
        _write_text(
            report_dir / "1_analysts" / "sentiment.md", final_state["sentiment_report"]
        )
        analysts.append(("Social Analyst", final_state["sentiment_report"]))
    if final_state.get("news_report"):
        _write_text(report_dir / "1_analysts" / "news.md", final_state["news_report"])
        analysts.append(("News Analyst", final_state["news_report"]))
    if final_state.get("fundamentals_report"):
        _write_text(
            report_dir / "1_analysts" / "fundamentals.md",
            final_state["fundamentals_report"],
        )
        analysts.append(("Fundamentals Analyst", final_state["fundamentals_report"]))
    if analysts:
        sections.append(
            "## I. Analyst Team Reports\n\n"
            + "\n\n".join(f"### {name}\n{text}" for name, text in analysts)
        )

    debate = final_state.get("investment_debate_state") or {}
    research_parts = []
    if debate.get("bull_history"):
        _write_text(report_dir / "2_research" / "bull.md", debate["bull_history"])
        research_parts.append(("Bull Researcher", debate["bull_history"]))
    if debate.get("bear_history"):
        _write_text(report_dir / "2_research" / "bear.md", debate["bear_history"])
        research_parts.append(("Bear Researcher", debate["bear_history"]))
    if debate.get("judge_decision"):
        _write_text(report_dir / "2_research" / "manager.md", debate["judge_decision"])
        research_parts.append(("Research Manager", debate["judge_decision"]))
    if research_parts:
        sections.append(
            "## II. Research Team Decision\n\n"
            + "\n\n".join(f"### {name}\n{text}" for name, text in research_parts)
        )

    if final_state.get("trader_investment_plan"):
        _write_text(
            report_dir / "3_trading" / "trader.md",
            final_state["trader_investment_plan"],
        )
        sections.append(
            f"## III. Trading Team Plan\n\n### Trader\n{final_state['trader_investment_plan']}"
        )

    risk = final_state.get("risk_debate_state") or {}
    risk_parts = []
    if risk.get("aggressive_history"):
        _write_text(report_dir / "4_risk" / "aggressive.md", risk["aggressive_history"])
        risk_parts.append(("Aggressive Analyst", risk["aggressive_history"]))
    if risk.get("neutral_history"):
        _write_text(report_dir / "4_risk" / "neutral.md", risk["neutral_history"])
        risk_parts.append(("Neutral Analyst", risk["neutral_history"]))
    if risk.get("conservative_history"):
        _write_text(
            report_dir / "4_risk" / "conservative.md", risk["conservative_history"]
        )
        risk_parts.append(("Conservative Analyst", risk["conservative_history"]))
    if risk_parts:
        sections.append(
            "## IV. Risk Management Team Decision\n\n"
            + "\n\n".join(f"### {name}\n{text}" for name, text in risk_parts)
        )

    final_decision = risk.get("judge_decision") or final_state.get(
        "final_trade_decision"
    )
    if final_decision:
        _write_text(report_dir / "5_portfolio" / "decision.md", final_decision)
        sections.append(
            f"## V. Portfolio Manager Decision\n\n### Portfolio Manager\n{final_decision}"
        )

    header = f"# Trading Analysis Report: {ticker}\n\nGenerated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
    _write_text(report_dir / "complete_report.md", header + "\n\n".join(sections))


def main() -> None:
    payload = json.loads(os.environ["WEBTRADINGAGENTS_RUN_PAYLOAD"])
    trading_agents_root = Path(
        os.environ.get(
            "TRADING_AGENTS_ROOT", "/home/sonnh/projects/tools/TradingAgents"
        )
    )
    reports_root = Path(
        os.environ.get(
            "TRADING_AGENTS_REPORTS_DIR",
            "/home/sonnh/projects/tools/TradingAgents/reports",
        )
    )
    _ensure_import_path(trading_agents_root)

    from tradingagents.default_config import DEFAULT_CONFIG
    from tradingagents.graph.trading_graph import TradingAgentsGraph

    ticker = payload["ticker"]
    config = DEFAULT_CONFIG.copy()
    config["llm_provider"] = payload["llm_provider"]
    config["deep_think_llm"] = payload["deep_think_llm"]
    config["quick_think_llm"] = payload["quick_think_llm"]
    config["output_language"] = payload["output_language"]
    config["results_dir"] = str(reports_root.parent / "logs")
    config["data_cache_dir"] = str(reports_root.parent / "cache")

    graph = TradingAgentsGraph(
        selected_analysts=payload.get("analysts")
        or ["market", "social", "news", "fundamentals"],
        debug=False,
        config=config,
    )
    final_state, decision = graph.propagate(ticker, payload["analysis_date"])
    report_dir = _build_report_dir(reports_root, ticker)
    _save_report_artifacts(report_dir, ticker, final_state)
    print(json.dumps({"report_dir": str(report_dir)}))


if __name__ == "__main__":
    main()
