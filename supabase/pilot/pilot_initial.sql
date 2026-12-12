-- Synthetic data only. The first pilot run commits one immutable observation.
begin;
set local role service_role;

insert into public.research_gold_quote_versions (source, symbol, observed_at, usd_per_troy_ounce)
values ('mornlight-pilot-fixture', 'XAU/USD', '2026-01-12T10:00:00Z', 2500.25)
on conflict do nothing;

do $$
begin
    if not exists (
        select 1 from public.research_gold_quote_versions
        where source = 'mornlight-pilot-fixture' and symbol = 'XAU/USD'
          and observed_at = '2026-01-12T10:00:00Z' and usd_per_troy_ounce = 2500.25
    ) then
        raise exception 'The initial observation was not written';
    end if;
end $$;
commit;
