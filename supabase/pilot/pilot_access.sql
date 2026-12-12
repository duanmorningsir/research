-- Included inside the writer's transaction, before any fixture writes.
do $$
declare
    client_role name;
begin
    if session_user <> 'research_gold_pilot_writer' or current_user <> session_user
       or not row_security_active('public.research_gold_quote_versions'::regclass) then
        raise exception 'The pilot requires a direct login as the restricted writer with active RLS';
    end if;

    foreach client_role in array array['anon', 'authenticated', 'service_role']::name[] loop
        if has_any_column_privilege(client_role, 'public.research_gold_quote_versions', 'SELECT, INSERT, UPDATE, REFERENCES')
           or has_table_privilege(client_role, 'public.research_gold_quote_versions', 'DELETE, TRUNCATE, TRIGGER') then
            raise exception 'Unexpected pilot table privilege for %', client_role;
        end if;
    end loop;

    begin
        update public.research_gold_quote_versions set usd_per_troy_ounce = 1 where false;
        raise exception 'Writer update was allowed';
    exception when insufficient_privilege then null;
    end;
    begin
        delete from public.research_gold_quote_versions where false;
        raise exception 'Writer deletion was allowed';
    exception when insufficient_privilege then null;
    end;
    begin
        truncate public.research_gold_quote_versions;
        raise exception 'Writer truncate was allowed';
    exception when insufficient_privilege then null;
    end;
    begin
        insert into public.research_gold_quote_versions
            (source, symbol, observed_at, usd_per_troy_ounce, first_ingested_at)
        values ('mornlight-pilot-fixture', 'XAU/USD', '2026-01-12T10:00:00Z', 1, '2026-01-01T00:00:00Z');
        raise exception 'Writer set its own ingestion timestamp';
    exception when insufficient_privilege then null;
    end;
    begin
        insert into public.research_gold_quote_versions (source, symbol, observed_at, usd_per_troy_ounce)
        values ('outside-pilot-fixture', 'XAU/USD', '2026-01-12T10:00:00Z', 1);
        raise exception 'Writer inserted a quote outside the pilot fixture';
    exception when insufficient_privilege then null;
    end;

    if exists (select 1 from public.research_gold_quote_versions where source <> 'mornlight-pilot-fixture') then
        raise exception 'Writer read a quote outside the pilot fixture';
    end if;
end $$;
