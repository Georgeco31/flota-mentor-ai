create extension if not exists vector;
create schema if not exists flota_private;
revoke all on schema flota_private from public, anon, authenticated;
create table if not exists public.conversations (
 id uuid primary key, user_id uuid not null references auth.users(id) on delete cascade,
 title text not null default 'Nueva conversación', created_at timestamptz not null default now()
);
alter table public.conversations enable row level security;
drop policy if exists own_conversations on public.conversations;
create policy own_conversations on public.conversations to authenticated
 using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id);
grant select on public.conversations to authenticated;
revoke all on public.conversations from anon;
create index if not exists conversations_owner on public.conversations(user_id, created_at desc);
create table if not exists flota_private.chunks (
 id text primary key, document_id text not null, content text not null, metadata jsonb not null,
 embedding vector(768) not null
);
create table if not exists flota_private.usage (
 bucket text primary key, count integer not null check(count >= 0)
);
alter table flota_private.chunks enable row level security;
alter table flota_private.usage enable row level security;
-- Sin políticas públicas: únicamente conexión privada del backend.
