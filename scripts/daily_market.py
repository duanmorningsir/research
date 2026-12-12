"""Fetch normalized daily OHLC for the instruments in the AKShare trial."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation


@dataclass(frozen=True)
class Instrument:
    symbol: str
    market: str
    currency: str
    price_unit: str
    timezone: str
    adjustment: str | None
    source: str
    adapter: str
    provider_symbol: str
    supports_date_range: bool


INSTRUMENTS = {
    "gold": Instrument("Au99.99", "SGE", "CNY", "gram", "Asia/Shanghai", None,
                       "Shanghai Gold Exchange", "spot_hist_sge", "Au99.99", False),
    "cn": Instrument("600519", "XSHG", "CNY", "share", "Asia/Shanghai", "unadjusted",
                     "Sina Finance", "stock_zh_a_hist_sina", "sh600519", True),
    "us": Instrument("AAPL", "XNAS", "USD", "share", "America/New_York", "unadjusted",
                     "Sina Finance", "stock_us_hist_sina", "AAPL", False),
}


def daily_bars(instrument, start, end, *, client=None):
    """Return sorted daily bars in the inclusive exchange-local date range."""
    if start > end:
        raise ValueError("Start date must be on or before end date")
    if client is None:
        import akshare as client

    params = {"symbol": instrument.provider_symbol}
    if instrument.adjustment == "unadjusted":
        params.update(period="daily", adjust="")
    if instrument.supports_date_range:
        params.update(start_date=start.strftime("%Y%m%d"), end_date=end.strftime("%Y%m%d"))
    frame = getattr(client, instrument.adapter)(**params)
    return normalize(instrument, frame.to_dict("records"), start, end)


def normalize(instrument, rows, start, end):
    bars = {}
    for row in rows:
        day = date.fromisoformat(str(row["date"])[:10])
        if not start <= day <= end:
            continue
        if day in bars:
            raise ValueError("Duplicate trading date")
        try:
            prices = {key: Decimal(str(row[key])) for key in ("open", "high", "low", "close")}
        except InvalidOperation as error:
            raise ValueError("Invalid OHLC price") from error
        if any(not value.is_finite() or value <= 0 for value in prices.values()):
            raise ValueError("Non-positive or non-finite OHLC price")
        if not prices["low"] <= min(prices["open"], prices["close"]) <= max(
            prices["open"], prices["close"]
        ) <= prices["high"]:
            raise ValueError("Inconsistent OHLC range")
        bars[day] = {
            "symbol": instrument.symbol,
            "market": instrument.market,
            "interval": "1d",
            "trading_date": day.isoformat(),
            "currency": instrument.currency,
            "price_unit": instrument.price_unit,
            "timezone": instrument.timezone,
            "adjustment": instrument.adjustment,
            "source": instrument.source,
            "adapter": instrument.adapter,
            **{key: str(value) for key, value in prices.items()},
        }
    return [bars[day] for day in sorted(bars)]
