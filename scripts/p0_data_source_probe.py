"""Check two public sources and emit only a bounded, public-safe summary."""

import os
import sys
from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation
from email.utils import parsedate_to_datetime
from time import monotonic
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from xml.etree import ElementTree


ECB = "https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist-90d.xml"
FED = "https://www.federalreserve.gov/feeds/press_all.xml"
FX_NAMESPACE = "{http://www.ecb.int/vocabulary/2002-08-01/eurofxref}"
MAX_BYTES = 512 * 1024


def read_exchange_rates(root):
    observations = {}
    for day in root.findall(f".//{FX_NAMESPACE}Cube[@time]"):
        observation_date = date.fromisoformat(day.attrib["time"])
        usd = day.find(f"{FX_NAMESPACE}Cube[@currency='USD']")
        if usd is None or observation_date in observations:
            raise ValueError("USD missing or observation date duplicated")
        rate = Decimal(usd.attrib["rate"])
        if not rate.is_finite() or rate <= 0:
            raise ValueError("Invalid reference rate")
        observations[observation_date] = rate
    if len(observations) < 2:
        raise ValueError("Insufficient daily observations")
    return observations


def exchange_rates(root):
    observations = read_exchange_rates(root)
    newest = max(observations)
    return len(observations), f"`observation_date={newest}; pair=EUR/USD; usd_per_eur={observations[newest]}`"


def read_press_releases(root):
    entries = []
    for item in root.findall("./channel/item"):
        published = parsedate_to_datetime(item.findtext("pubDate", ""))
        link = urlsplit(item.findtext("link", ""))
        if published.tzinfo is None or link.scheme != "https" or link.netloc != "www.federalreserve.gov":
            raise ValueError("Invalid publication timestamp or source link")
        entries.append((link._replace(fragment="").geturl(), published))
    if not entries:
        raise ValueError("RSS contains no entries")
    return entries


def press_releases(root):
    entries = read_press_releases(root)
    newest = max(published.astimezone(timezone.utc) for _, published in entries)
    return len(entries), f"`published_utc={newest.isoformat()}; publisher=Federal Reserve Board`"


def open_source(url):
    request = Request(url, headers={"User-Agent": "MornLightResearch/1.0 public source probe"})
    return urlopen(request, timeout=20)


def read_source_body(stream):
    body = stream.read(MAX_BYTES + 1)
    if len(body) > MAX_BYTES:
        raise ValueError("Response exceeds size limit")
    return body


def check(name, url, parse, simulate_failure):
    started = monotonic()
    status = "—"
    try:
        if simulate_failure:
            raise HTTPError(url, 503, "Simulated upstream response", None, None)
        with open_source(url) as response:
            status = str(response.status)
            body = read_source_body(response)
        count, sample = parse(ElementTree.fromstring(body))
        result = f"通过 | {count} | {sample}"
        passed = True
    except HTTPError as error:
        status = f"{error.code}（模拟）" if simulate_failure else str(error.code)
        result = "失败（受控故障） | — | —" if simulate_failure else "失败（上游 HTTP） | — | —"
        passed = False
    except (URLError, TimeoutError, ElementTree.ParseError, ValueError, KeyError, InvalidOperation) as error:
        result = f"失败（{type(error).__name__}） | — | —"
        passed = False
    elapsed_ms = round((monotonic() - started) * 1000)
    return f"| [{name}]({url}) | {status} | {elapsed_ms} | {result} |", passed


def main():
    attempt = int(os.environ["GITHUB_RUN_ATTEMPT"])
    inject = os.environ.get("PROBE_MODE") == "failure-drill" and attempt == 1
    started_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    fx_row, fx_ok = check("ECB EUR/USD 日频参考汇率", ECB, exchange_rates, inject)
    rss_row, rss_ok = check("美联储新闻稿 RSS", FED, press_releases, False)
    summary = "\n".join([
        "## P0 数据源连通验证",
        "",
        f"运行 ID `{os.environ['GITHUB_RUN_ID']}` · 尝试 `{attempt}` · 开始时间 `{started_at}`",
        "",
        "| 来源 | HTTP | 耗时 ms | 结果 | 有效记录数 | 脱敏样本 |",
        "| --- | --- | ---: | --- | ---: | --- |",
        fx_row,
        rss_row,
        "",
    ])
    print(summary)
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as output:
        output.write(summary)
    return 0 if fx_ok and rss_ok else 1


if __name__ == "__main__":
    sys.exit(main())
