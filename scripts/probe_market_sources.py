"""Run bounded market probes. Emit metadata and validation counts only."""

import argparse
import json
import re
from datetime import date, datetime, timezone
from email.utils import parsedate_to_datetime
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import urlopen
from xml.etree import ElementTree

from daily_market import INSTRUMENTS, daily_bars


BILIBILI_UID = "3493095180077757"
RSS_DIAGNOSTICS = {
    "upstream_verification": r"源站风控|验证码|CaptchaError|(?<!\d)-352\b",
    "upstream_login_required": r"未登录|需要登录|请先登录|(?<!\d)-101\b",
    "upstream_tls": r"ERR_CERT_AUTHORITY_INVALID|SELF_SIGNED_CERT_IN_CHAIN|UNABLE_TO_VERIFY_LEAF_SIGNATURE",
    "upstream_network": r"ECONNRESET|ETIMEDOUT|EAI_AGAIN|ENETUNREACH|ERR_CONNECTION_RESET",
    "browser_launch": r"browserType\.launch|Executable doesn't exist",
}


def check_market(kind, start, end):
    instrument = INSTRUMENTS[kind]
    result = {
        "asset": kind, "symbol": instrument.symbol, "market": instrument.market,
        "source": instrument.source, "adapter": instrument.adapter,
        "currency": instrument.currency, "unit": instrument.price_unit,
        "timezone": instrument.timezone, "adjustment": instrument.adjustment,
    }
    try:
        bars = daily_bars(instrument, start, end)
        if len(bars) < 2:
            raise ValueError("Insufficient daily records")
        result.update(count=len(bars), first=bars[0]["trading_date"], last=bars[-1]["trading_date"])
    except Exception as error:
        result.update(error=type(error).__name__)
    result["checked_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    return result


def check_rss(base):
    url = base.rstrip("/") + f"/bilibili/user/dynamic/{BILIBILI_UID}"
    result = {"source": "RSSHub", "uid": BILIBILI_UID}
    try:
        try:
            with urlopen(url, timeout=40) as response:
                result["http_status"] = response.status
                body = response.read(1024 * 1024 + 1)
        except HTTPError as error:
            result["http_status"] = error.code
            with error:
                body = error.read(8192)
            message = body.decode("utf-8", errors="replace")
            result["error"] = next(
                (name for name, pattern in RSS_DIAGNOSTICS.items() if re.search(pattern, message, re.I)),
                "http_error",
            )
            upstream_status = re.search(r"Response code (403|412|429|500|502|503)\b", message)
            if upstream_status:
                result["upstream_http_status"] = int(upstream_status[1])
            return result
        if len(body) > 1024 * 1024:
            raise ValueError("RSS response too large")
        root = ElementTree.fromstring(body)
        account = urlsplit(root.findtext("./channel/link", ""))
        if account.hostname != "space.bilibili.com" or account.path.strip("/").split("/") != [BILIBILI_UID, "dynamic"]:
            raise ValueError("RSS feed identity mismatch")
        items = root.findall("./channel/item")
        complete = 0
        for item in items:
            link = urlsplit(item.findtext("link", ""))
            published = item.findtext("pubDate", "")
            if (
                link.scheme in ("http", "https")
                and link.hostname in ("t.bilibili.com", "www.bilibili.com", "b23.tv")
                and published
                and parsedate_to_datetime(published).utcoffset() is not None
            ):
                complete += 1
        result.update(items=len(items), with_link_and_date=complete)
        if not complete:
            result.update(error="missing_posts")
    except (URLError, OSError, ValueError, ElementTree.ParseError) as error:
        result.update(error=type(error).__name__)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    market = subparsers.add_parser("market")
    market.add_argument("asset", choices=tuple(INSTRUMENTS))
    market.add_argument("--start", required=True, type=date.fromisoformat)
    market.add_argument("--end", required=True, type=date.fromisoformat)
    rss = subparsers.add_parser("rss")
    rss.add_argument("--base", default="http://127.0.0.1:1200")
    args = parser.parse_args()
    result = check_market(args.asset, args.start, args.end) if args.command == "market" else check_rss(args.base)
    print(json.dumps(result, ensure_ascii=False))
    return int("error" in result)


if __name__ == "__main__":
    raise SystemExit(main())
