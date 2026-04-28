from __future__ import annotations

from datetime import UTC, date, datetime, timedelta
import json
from typing import Any
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import urlopen

from sqlalchemy.orm import Session

from app.models.price_bar import PriceBar


def get_price_bars(
    db: Session, ticker: str, start_date: date, end_date: date
) -> list[PriceBar]:
    return (
        db.query(PriceBar)
        .filter(PriceBar.ticker == ticker)
        .filter(PriceBar.trading_date >= start_date)
        .filter(PriceBar.trading_date <= end_date)
        .order_by(PriceBar.trading_date.asc())
        .all()
    )


def ensure_price_bars(
    db: Session,
    ticker: str,
    start_date: date,
    end_date: date,
    vendor: str = "yahoo",
) -> list[PriceBar]:
    existing = get_price_bars(db, ticker, start_date, end_date)
    covered_dates = {bar.trading_date for bar in existing}
    total_days = (end_date - start_date).days + 1
    coverage_ratio = len(covered_dates) / max(total_days, 1)

    if coverage_ratio < 0.6:
        fetched = fetch_and_store_yahoo_price_bars(db, ticker, start_date, end_date)
        if fetched:
            return get_price_bars(db, ticker, start_date, end_date)

    existing = get_price_bars(db, ticker, start_date, end_date)
    if not existing:
        seed_placeholder_price_bars(
            db, ticker, start_date + (end_date - start_date) / 2
        )
        existing = get_price_bars(db, ticker, start_date, end_date)
    return existing


def fetch_and_store_yahoo_price_bars(
    db: Session, ticker: str, start_date: date, end_date: date
) -> int:
    params = {
        "period1": int(
            datetime.combine(start_date, datetime.min.time(), tzinfo=UTC).timestamp()
        ),
        "period2": int(
            datetime.combine(
                end_date + timedelta(days=1), datetime.min.time(), tzinfo=UTC
            ).timestamp()
        ),
        "interval": "1d",
        "includePrePost": "false",
        "events": "div|split",
    }
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?{urlencode(params)}"
    try:
        with urlopen(url, timeout=20) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (URLError, TimeoutError, json.JSONDecodeError):
        return 0

    try:
        result = payload["chart"]["result"][0]
        timestamps = result["timestamp"]
        quote = result["indicators"]["quote"][0]
    except (KeyError, IndexError, TypeError):
        return 0

    inserted = 0
    for index, timestamp in enumerate(timestamps):
        open_price = _coerce_float(_value_at(quote.get("open"), index))
        high_price = _coerce_float(_value_at(quote.get("high"), index))
        low_price = _coerce_float(_value_at(quote.get("low"), index))
        close_price = _coerce_float(_value_at(quote.get("close"), index))
        volume = _coerce_float(_value_at(quote.get("volume"), index))
        if None in {open_price, high_price, low_price, close_price}:
            continue
        open_value = open_price
        high_value = high_price
        low_value = low_price
        close_value = close_price
        volume_value = volume

        trading_date = datetime.fromtimestamp(timestamp, tz=UTC).date()
        existing = (
            db.query(PriceBar)
            .filter(PriceBar.ticker == ticker)
            .filter(PriceBar.trading_date == trading_date)
            .filter(PriceBar.vendor == "yahoo")
            .one_or_none()
        )
        if existing is None:
            existing = PriceBar(
                ticker=ticker,
                trading_date=trading_date,
                open=open_value,
                high=high_value,
                low=low_value,
                close=close_value,
                volume=volume_value,
                vendor="yahoo",
            )
            inserted += 1
        else:
            existing.open = open_value
            existing.high = high_value
            existing.low = low_value
            existing.close = close_value
            existing.volume = volume_value
        db.add(existing)

    if inserted:
        db.commit()
    else:
        db.flush()
    return inserted


def _value_at(values: list | None, index: int):
    if not values or index >= len(values):
        return None
    return values[index]


def _coerce_float(value: Any) -> float | None:
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def seed_placeholder_price_bars(
    db: Session, ticker: str, center_date: date, days: int = 30
) -> None:
    if (
        db.query(PriceBar)
        .filter(PriceBar.ticker == ticker)
        .filter(PriceBar.trading_date >= center_date - timedelta(days=days))
        .first()
        is not None
    ):
        return
    price = 100.0
    for offset in range(-days, days + 1):
        trading_day = center_date + timedelta(days=offset)
        price = max(1.0, price + (offset % 5 - 2) * 0.5)
        db.add(
            PriceBar(
                ticker=ticker,
                trading_date=trading_day,
                open=price,
                high=price + 1.5,
                low=price - 1.5,
                close=price + 0.3,
                volume=1000 + offset,
                vendor="placeholder",
            )
        )
    db.commit()
