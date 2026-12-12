import sys
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from daily_market import INSTRUMENTS, daily_bars, normalize


class DailyMarketTest(unittest.TestCase):
    day = date(2026, 12, 4)
    row = {"date": day, "open": "18.50", "high": "20.1", "low": "18", "close": "19"}

    def test_uses_market_specific_symbol_and_keeps_exchange_dates(self):
        client = Mock()
        client.stock_zh_a_hist_sina.return_value.to_dict.return_value = [
            {**self.row, "date": date(2026, 12, 5)},
            self.row,
        ]
        bars = daily_bars(INSTRUMENTS["cn"], self.day, date(2026, 12, 5), client=client)
        client.stock_zh_a_hist_sina.assert_called_once_with(
            symbol="sh600519", period="daily", adjust="", start_date="20261204", end_date="20261205",
        )
        self.assertEqual([bar["trading_date"] for bar in bars], ["2026-12-04", "2026-12-05"])
        self.assertEqual(bars[0]["currency"], "CNY")
        self.assertEqual(bars[0]["open"], "18.50")
        self.assertEqual(bars[0]["adjustment"], "unadjusted")

    def test_gold_unit_and_date_range(self):
        seller = INSTRUMENTS["gold"]
        rows = [{**self.row, "date": date(2026, 12, 3)}, self.row]
        (bar,) = normalize(seller, rows, self.day, self.day)
        self.assertEqual((bar["symbol"], bar["market"], bar["price_unit"]), ("Au99.99", "SGE", "gram"))
        self.assertIsNone(bar["adjustment"])

    def test_rejects_bad_ranges_and_duplicate_trade_dates(self):
        instrument = INSTRUMENTS["us"]
        for rows in ([self.row, self.row], [{**self.row, "high": "18"}], [{**self.row, "close": "NaN"}]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                normalize(instrument, rows, self.day, self.day)
