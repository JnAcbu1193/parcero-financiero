-- =============================================================
-- Parcero Financiero · Tabla de INGRESOS
-- Pega este archivo en Supabase → SQL Editor → New query → Run
-- (Se puede ejecutar más de una vez sin problema.)
-- =============================================================

create table if not exists public.ingresos (
    id           bigint generated always as identity primary key,
    user_id      uuid not null default auth.uid() references auth.users (id) on delete cascade,
    fecha        date not null default current_date,
    descripcion  text not null check (char_length(descripcion) between 1 and 60),
    categoria    text not null check (categoria in ('Salario','Mesada','Trabajos extra','Ventas',
                                                    'Beca o auxilio','Otros ingresos')),
    monto        bigint not null check (monto > 0),
    creado_en    timestamptz not null default now()
);

create index if not exists ingresos_usuario_fecha on public.ingresos (user_id, fecha);

-- Seguridad: cada usuario solo ve y modifica sus propios ingresos
alter table public.ingresos enable row level security;

drop policy if exists "ingresos: ver los propios"    on public.ingresos;
drop policy if exists "ingresos: crear los propios"  on public.ingresos;
drop policy if exists "ingresos: editar los propios" on public.ingresos;
drop policy if exists "ingresos: borrar los propios" on public.ingresos;

create policy "ingresos: ver los propios"    on public.ingresos for select to authenticated using ((select auth.uid()) = user_id);
create policy "ingresos: crear los propios"  on public.ingresos for insert to authenticated with check ((select auth.uid()) = user_id);
create policy "ingresos: editar los propios" on public.ingresos for update to authenticated using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id);
create policy "ingresos: borrar los propios" on public.ingresos for delete to authenticated using ((select auth.uid()) = user_id);

grant select, insert, update, delete on public.ingresos to authenticated;
