create role research_gold_quote_writer login noinherit;

grant usage on schema public to research_gold_quote_writer;
grant select on table public.research_gold_quote_versions to research_gold_quote_writer;
grant insert (source, symbol, observed_at, usd_per_troy_ounce)
    on table public.research_gold_quote_versions to research_gold_quote_writer;

create policy gold_api_quote_read on public.research_gold_quote_versions
    for select to research_gold_quote_writer
    using (source = 'https://api.gold-api.com/price/XAU');

create policy gold_api_quote_insert on public.research_gold_quote_versions
    for insert to research_gold_quote_writer
    with check (source = 'https://api.gold-api.com/price/XAU');
