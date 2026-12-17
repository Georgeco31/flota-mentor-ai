create table if not exists flota_private.answer_sources (
 thread_id uuid not null references public.conversations(id) on delete cascade,
 message_id text not null,
 sources jsonb not null,
 primary key(thread_id,message_id)
);
alter table flota_private.answer_sources enable row level security;
revoke all on flota_private.answer_sources from public,anon,authenticated;
