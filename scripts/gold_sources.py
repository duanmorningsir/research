"""Normalize a public gold quote and a reviewed World Bank news item."""

import json
import re
from datetime import datetime, timezone
from decimal import Decimal
from html.parser import HTMLParser


GOLD_PRICE_URL = "https://api.gold-api.com/price/XAU"
GOLD_NEWS_URL = (
    "https://blogs.worldbank.org/en/opendata/"
    "commodity-prices-fell-across-the-board-in-november-pink-sheet"
)


def normalize_gold_quote(body):
    data = json.loads(body, parse_float=Decimal, parse_int=Decimal)
    if not isinstance(data, dict) or (data.get("symbol"), data.get("currency")) != ("XAU", "USD"):
        raise ValueError("Unexpected gold symbol or currency")
    price = data.get("price")
    if not isinstance(price, Decimal) or not price.is_finite() or price <= 0:
        raise ValueError("Invalid gold quote")
    timestamp = data.get("updatedAt")
    if not isinstance(timestamp, str):
        raise ValueError("Missing quote update time")
    updated = datetime.fromisoformat(timestamp)
    if updated.utcoffset() is None:
        raise ValueError("Missing quote time zone")
    updated = updated.astimezone(timezone.utc).isoformat()
    return {
        f"XAU/USD:{updated}": {"updated_utc": updated, "usd_per_ounce": str(price)},
    }


class ArticleMetadata(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = ""
        self.date = ""
        self.capturing = None
        self.text = []
        self.mentions_gold = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "meta" and attrs.get("property") == "og:title":
            self.title = (attrs.get("content") or "").strip()
        if tag == "p" or (tag == "time" and not self.date):
            self.capturing = tag
            self.text = []

    def handle_data(self, data):
        if self.capturing is not None:
            self.text.append(data)

    def handle_endtag(self, tag):
        if tag != self.capturing:
            return
        text = " ".join(self.text).strip()
        if tag == "time":
            self.date = text
        elif re.search(r"\bgold\b", text, re.IGNORECASE):
            self.mentions_gold = True
        self.capturing = None


def normalize_gold_news(body):
    article = ArticleMetadata()
    article.feed(body.decode("utf-8"))
    article.close()
    if not 1 <= len(article.title) <= 250 or not article.mentions_gold:
        raise ValueError("Missing article title or gold coverage")
    published = datetime.strptime(article.date, "%B %d, %Y").date().isoformat()
    return {
        GOLD_NEWS_URL: {
            "title": article.title,
            "published_date": published,
            "source_url": GOLD_NEWS_URL,
        },
    }


GOLD_SOURCES = (
    ("gold-quote", GOLD_PRICE_URL, normalize_gold_quote, "gold-quote.json"),
    ("gold-news", GOLD_NEWS_URL, normalize_gold_news, "gold-news.html"),
)
