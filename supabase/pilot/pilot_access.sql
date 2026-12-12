begin;
do $$
begin
    if not (
        select relrowsecurity from pg_class
        where oid = 'public.research_gold_quote_versions'::regclass
    ) then
        raise exception 'RLS is disabled';
    end if;
end $$;

set local role anon;
do $$
begin
    begin
        perform 1 from public.research_gold_quote_versions;
        raise exception 'Anonymous read was allowed';
    exception when insufficient_privilege then null;
    end;
    begin
        insert into public.research_gold_quote_versions (source, symbol, observed_at, usd_per_troy_ounce)
        values ('mornlight-pilot-fixture', 'XAU/USD', '2026-01-12T10:00:00Z', 1);
        raise exception 'Anonymous write was allowed';
    exception when insufficient_privilege then null;
    end;
end $$;

set local role authenticated;
do $$
begin
    begin
        perform 1 from public.research_gold_quote_versions;
        raise exception 'Client read was allowed';
    exception when insufficient_privilege then null;
    end;
end $$;

set local role service_role;
do $$
begin
    begin
        delete from public.research_gold_quote_versions where source = 'mornlight-pilot-fixture';
        raise exception 'Service-role deletion was allowed';
    exception when insufficient_privilege then null;
    end;
end $$;
rollback;
