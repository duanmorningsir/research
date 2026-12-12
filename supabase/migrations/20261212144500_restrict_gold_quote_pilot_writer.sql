create role research_gold_pilot_writer login noinherit;

revoke all on table public.research_gold_quote_versions from service_role;
grant usage on schema public to research_gold_pilot_writer;
grant select on table public.research_gold_quote_versions to research_gold_pilot_writer;
grant insert (source, symbol, observed_at, usd_per_troy_ounce)
    on table public.research_gold_quote_versions to research_gold_pilot_writer;

create policy gold_pilot_writer_read on public.research_gold_quote_versions
    for select to research_gold_pilot_writer
    using (source = 'mornlight-pilot-fixture');

create policy gold_pilot_writer_insert on public.research_gold_quote_versions
    for insert to research_gold_pilot_writer
    with check (source = 'mornlight-pilot-fixture');
