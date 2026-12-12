"""Store the collected Gold API quote and publish the PostgreSQL readback."""

import argparse
import json
import os
import subprocess
from pathlib import Path

from scripts.gold_sources import GOLD_PRICE_URL
from supabase.pilot.run_hosted import postgres_environment


WRITE_AND_READ = """
set time zone 'UTC';

insert into public.research_gold_quote_versions (source, symbol, observed_at, usd_per_troy_ounce)
values (:'source', 'XAU/USD', :'observed_at', :'price')
on conflict do nothing;

select json_build_object(
    'updated_utc', observed_at,
    'usd_per_ounce', usd_per_troy_ounce::text,
    'first_ingested_at_utc', first_ingested_at
)
from public.research_gold_quote_versions
where source = :'source' and symbol = 'XAU/USD'
  and observed_at = :'observed_at' and usd_per_troy_ounce = :'price';
"""


def persist_quote(snapshot, env):
    source = snapshot["sources"]["gold-quote"]
    if snapshot["batch"]["mode"] != "live" or source["attempt"]["url"] != GOLD_PRICE_URL:
        raise ValueError("Expected a live Gold API quote")
    quote, = source["records"]
    result = subprocess.run(
        ["psql", "-X", "-w", "-qAt", "--set=ON_ERROR_STOP=1",
         "--set", f"source={GOLD_PRICE_URL}", "--set", f"observed_at={quote['updated_utc']}",
         "--set", f"price={quote['usd_per_ounce']}"],
        input=WRITE_AND_READ, text=True, stdout=subprocess.PIPE, env=env, check=True,
    )
    quote.update(json.loads(result.stdout))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    path = parser.parse_args().snapshot
    snapshot = json.loads(path.read_text(encoding="utf-8"))
    with postgres_environment(
        os.environ["GOLD_DATABASE_URL"], os.environ["GOLD_PROJECT_REF"],
        os.environ.get("GOLD_CA_CERT"), "research_gold_quote_writer",
    ) as env:
        persist_quote(snapshot, env)
    path.write_text(json.dumps(snapshot, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
    print("Gold API quote stored and read back from Supabase.")


if __name__ == "__main__":
    main()
