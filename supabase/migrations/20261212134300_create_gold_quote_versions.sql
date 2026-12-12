create table public.research_gold_quote_versions (
    source text not null check (btrim(source) <> ''),
    symbol text not null check (symbol = 'XAU/USD'),
    observed_at timestamptz not null,
    usd_per_troy_ounce numeric not null
        check (usd_per_troy_ounce > 0 and usd_per_troy_ounce < 'Infinity'::numeric),
    first_ingested_at timestamptz not null default now(),
    primary key (source, symbol, observed_at, usd_per_troy_ounce)
);

alter table public.research_gold_quote_versions enable row level security;

revoke all on table public.research_gold_quote_versions from public, anon, authenticated, service_role;
grant select, insert on table public.research_gold_quote_versions to service_role;
