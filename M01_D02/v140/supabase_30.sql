-- Executar uma vez no SQL Editor de um projeto dedicado à demonstração.
-- Apenas os trechos públicos do recorte. Nenhuma conversa ou credencial.
begin;
create schema if not exists extensions;
create extension if not exists vector with schema extensions;
grant usage on schema extensions to anon,authenticated;
do $$
begin
  if to_regtype('extensions.vector') is null then
    raise exception 'Confira o schema da extensão vector. Esperado extensions. Nenhum objeto foi movido.';
  end if;
end $$;
create schema if not exists prev96;
revoke all on schema prev96 from public, anon, authenticated;
create table if not exists prev96.documentos (
  versao text not null check (versao ~ '^[a-f0-9]{64}$'),
  id text not null,
  content text not null check (length(content)>0),
  metadata jsonb not null,
  embedding extensions.vector(1536) not null,
  primary key (versao,id)
);
create table if not exists prev96.ativa (
  unica boolean primary key default true check(unica),
  versao text not null,
  total integer not null check(total>0)
);
alter table prev96.documentos enable row level security;
alter table prev96.ativa enable row level security;
revoke all on prev96.documentos,prev96.ativa from public, anon, authenticated;
-- Um lote interrompido não substitui a versão ativa. O mesmo ID é inserido uma única vez.
create or replace function public.carga_rpps_96(versao_alvo text, lote jsonb, total_esperado int default 0)
returns int language plpgsql security definer set search_path = pg_catalog, extensions as $$
declare n int;
begin
  if jsonb_typeof(lote) is distinct from 'array' or jsonb_array_length(lote)>64 or total_esperado<0 then
    raise exception 'Lote inválido';
  end if;
  perform pg_advisory_xact_lock(960030);
  if not exists(select 1 from prev96.ativa where versao=versao_alvo) then
    insert into prev96.documentos(versao,id,content,metadata,embedding)
       select versao_alvo, x->>'id', x->>'content', x->'metadata', (x->>'embedding')::extensions.vector(1536)
       from jsonb_array_elements(lote) as x on conflict(versao,id) do nothing;
  end if;
  select count(*) into n from prev96.documentos d where d.versao=versao_alvo;
  if total_esperado>0 then
    if n<>total_esperado then raise exception 'Carga incompleta'; end if;
    insert into prev96.ativa(unica,versao,total) values(true,versao_alvo,n)
    on conflict(unica) do update set versao=excluded.versao,total=excluded.total;
  end if;
  return n;
end $$;
revoke all on function public.carga_rpps_96(text,jsonb,int) from public,anon,authenticated;
grant execute on function public.carga_rpps_96(text,jsonb,int) to service_role;
-- Busca exata por cosseno, com filtro antes da ordenação e desempate reproduzível.
create or replace function public.match_documents_rpps_96(
  query_embedding extensions.vector(1536), match_count int default 5, filter jsonb default '{}')
returns table(id text,content text,metadata jsonb,similarity double precision,versao text,total integer)
language sql stable security definer set search_path = pg_catalog, extensions as $$
  select d.id,d.content,d.metadata,1-(d.embedding <=> query_embedding),a.versao,a.total
  from prev96.documentos d join prev96.ativa a on a.versao=d.versao
  where d.metadata @> filter and filter->>'escopo' in ('DF','FEDERAL')
    and vector_dims(query_embedding)=1536 and vector_norm(query_embedding)>0
  order by d.embedding <=> query_embedding,d.id limit least(20,greatest(1,coalesce(match_count,5)))
$$;
revoke all on function public.match_documents_rpps_96(extensions.vector,int,jsonb) from public,anon,authenticated;
grant execute on function public.match_documents_rpps_96(extensions.vector,int,jsonb) to anon,authenticated;
notify pgrst, 'reload schema';
commit;
