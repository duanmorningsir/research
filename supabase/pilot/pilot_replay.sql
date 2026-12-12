-- This must run on a new connection after pilot_initial.sql has committed.
begin;
set local role service_role;

do $$
declare
    added integer;
begin
    if not exists (
        select 1 from public.research_gold_quote_versions
        where source = 'mornlight-pilot-fixture' and symbol = 'XAU/USD'
          and observed_at = '2026-01-12T10:00:00Z' and usd_per_troy_ounce = 2500.25
    ) then
        raise exception 'Previous run did not leave a committed observation';
    end if;

    insert into public.research_gold_quote_versions (source, symbol, observed_at, usd_per_troy_ounce)
    values ('mornlight-pilot-fixture', 'XAU/USD', '2026-01-12T10:00:00Z', 2500.2500)
    on conflict do nothing;
    get diagnostics added = row_count;
    if added <> 0 then
        raise exception 'Replaying the original quote inserted a duplicate';
    end if;

    insert into public.research_gold_quote_versions (source, symbol, observed_at, usd_per_troy_ounce)
    values ('mornlight-pilot-fixture', 'XAU/USD', '2026-01-12T10:00:00Z', 2501.75)
    on conflict do nothing;

    if (
        select count(*) from public.research_gold_quote_versions
        where source = 'mornlight-pilot-fixture' and symbol = 'XAU/USD'
          and observed_at = '2026-01-12T10:00:00Z'
          and usd_per_troy_ounce in (2500.25, 2501.75)
    ) <> 2 then
        raise exception 'The original and revised observations were not both retained';
    end if;
end $$;
commit;
