-- Zastosowane w bazie 25.12.2026. Skrzynka na wynik ze skryptu Auchan: trzyma tylko skrót kodu, dostęp wyłącznie przez trzy funkcje.
create table public.przekazy (
  skrot bytea primary key,
  wlasciciel uuid not null references auth.users(id) on delete cascade,
  utworzono timestamptz not null default now(),
  dane text,
  zapisano timestamptz,
  wersja bigint not null default 0,
  constraint przekazy_rozmiar check (dane is null or length(dane) <= 60000)
);
create index przekazy_wlasciciel on public.przekazy(wlasciciel, utworzono);
alter table public.przekazy enable row level security;
revoke all on public.przekazy from anon, authenticated;

create function public.przekaz_otworz(p_kod text) returns boolean language plpgsql security definer set search_path = '' as $$
begin
  if auth.uid() is null then raise exception 'brak dostępu' using errcode='42501'; end if;
  if p_kod !~ '^[A-Za-z0-9_-]{32,64}$' then return false; end if;
  delete from public.przekazy where utworzono < now() - interval '7 days';
  update public.przekazy set dane = null where dane is not null and zapisano < now() - interval '24 hours';
  insert into public.przekazy(skrot, wlasciciel) values (sha256(convert_to(p_kod,'UTF8')), auth.uid()) on conflict do nothing;
  delete from public.przekazy where wlasciciel = auth.uid() and skrot in (
    select skrot from public.przekazy where wlasciciel = auth.uid() order by utworzono desc offset 10);
  return exists(select 1 from public.przekazy where skrot = sha256(convert_to(p_kod,'UTF8')) and wlasciciel = auth.uid());
end $$;

create function public.przekaz_wyslij(p_kod text, p_dane text) returns boolean language plpgsql security definer set search_path = '' as $$
begin
  if p_kod !~ '^[A-Za-z0-9_-]{32,64}$' or p_dane !~ '^planerwynik=[A-Za-z0-9_-]+$' or length(p_dane) > 60000 then return false; end if;
  update public.przekazy set dane = p_dane, zapisano = now(), wersja = wersja + 1
    where skrot = sha256(convert_to(p_kod,'UTF8')) and utworzono > now() - interval '7 days';
  return found;
end $$;

create function public.przekaz_odbierz(p_kod text, p_mam bigint default 0) returns jsonb language plpgsql security definer set search_path = '' as $$
declare r public.przekazy;
begin
  if auth.uid() is null then raise exception 'brak dostępu' using errcode='42501'; end if;
  update public.przekazy set dane = null where skrot = sha256(convert_to(p_kod,'UTF8')) and wlasciciel = auth.uid() and wersja <= p_mam and dane is not null;
  select * into r from public.przekazy where skrot = sha256(convert_to(p_kod,'UTF8')) and wlasciciel = auth.uid();
  if r.skrot is null then return null; end if;
  return jsonb_build_object('wersja', r.wersja, 'dane', case when r.zapisano > now() - interval '24 hours' then r.dane end);
end $$;

revoke all on function public.przekaz_otworz(text) from public, anon;
revoke all on function public.przekaz_odbierz(text,bigint) from public, anon;
revoke all on function public.przekaz_wyslij(text,text) from public;
grant execute on function public.przekaz_otworz(text) to authenticated;
grant execute on function public.przekaz_odbierz(text,bigint) to authenticated;
grant execute on function public.przekaz_wyslij(text,text) to anon, authenticated;

-- Druga część (też 25.12.2026): nieodebrana treść starsza niż doba kasuje się przy każdym użyciu skrzynki, nie tylko przy zakładaniu kodu.
create or replace function public.przekaz_wyslij(p_kod text, p_dane text) returns boolean language plpgsql security definer set search_path = '' as $$
begin
  if p_kod is null or p_dane is null or p_kod !~ '^[A-Za-z0-9_-]{32,64}$' or length(p_dane) > 60000 or p_dane !~ '^planerwynik=[A-Za-z0-9_-]+$' then return false; end if;
  update public.przekazy set dane = null where dane is not null and zapisano < now() - interval '24 hours';
  update public.przekazy set dane = p_dane, zapisano = now(), wersja = wersja + 1
    where skrot = sha256(convert_to(p_kod,'UTF8')) and utworzono > now() - interval '7 days';
  return found;
end $$;

create or replace function public.przekaz_odbierz(p_kod text, p_mam bigint default 0) returns jsonb language plpgsql security definer set search_path = '' as $$
declare r public.przekazy;
begin
  if auth.uid() is null then raise exception 'brak dostępu' using errcode='42501'; end if;
  update public.przekazy set dane = null where dane is not null and zapisano < now() - interval '24 hours';
  update public.przekazy set dane = null where skrot = sha256(convert_to(p_kod,'UTF8')) and wlasciciel = auth.uid() and wersja <= p_mam and dane is not null;
  select * into r from public.przekazy where skrot = sha256(convert_to(p_kod,'UTF8')) and wlasciciel = auth.uid();
  if r.skrot is null then return null; end if;
  return jsonb_build_object('wersja', r.wersja, 'dane', r.dane);
end $$;
