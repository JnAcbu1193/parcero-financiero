-- =============================================================
-- Parcero Financiero · Base de datos en Supabase
-- Pega TODO este archivo en Supabase → SQL Editor → New query → Run
-- (Se puede ejecutar más de una vez sin problema.)
-- =============================================================

-- 1) Tabla de gastos: cada fila pertenece a un usuario
create table if not exists public.gastos (
    id           bigint generated always as identity primary key,
    user_id      uuid not null default auth.uid() references auth.users (id) on delete cascade,
    fecha        date not null default current_date,
    descripcion  text not null check (char_length(descripcion) between 1 and 60),
    categoria    text not null check (categoria in ('Comida','Domicilios','Transporte','Servicios',
                                                    'Educación','Salud','Ocio','Compras','Otros')),
    monto        bigint not null check (monto > 0),
    creado_en    timestamptz not null default now()
);

create index if not exists gastos_usuario_fecha on public.gastos (user_id, fecha);

-- 2) Perfil del usuario: por ahora solo guarda el presupuesto mensual
create table if not exists public.perfiles (
    user_id      uuid primary key default auth.uid() references auth.users (id) on delete cascade,
    presupuesto  bigint not null default 0 check (presupuesto >= 0),
    actualizado  timestamptz not null default now()
);

-- 3) Seguridad a nivel de fila (Row Level Security):
--    cada usuario SOLO puede ver y modificar sus propios datos,
--    aunque alguien intente usar la API directamente.
alter table public.gastos   enable row level security;
alter table public.perfiles enable row level security;

drop policy if exists "gastos: ver los propios"      on public.gastos;
drop policy if exists "gastos: crear los propios"    on public.gastos;
drop policy if exists "gastos: editar los propios"   on public.gastos;
drop policy if exists "gastos: borrar los propios"   on public.gastos;
drop policy if exists "perfiles: ver el propio"      on public.perfiles;
drop policy if exists "perfiles: crear el propio"    on public.perfiles;
drop policy if exists "perfiles: editar el propio"   on public.perfiles;

create policy "gastos: ver los propios"    on public.gastos for select to authenticated using ((select auth.uid()) = user_id);
create policy "gastos: crear los propios"  on public.gastos for insert to authenticated with check ((select auth.uid()) = user_id);
create policy "gastos: editar los propios" on public.gastos for update to authenticated using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id);
create policy "gastos: borrar los propios" on public.gastos for delete to authenticated using ((select auth.uid()) = user_id);

create policy "perfiles: ver el propio"    on public.perfiles for select to authenticated using ((select auth.uid()) = user_id);
create policy "perfiles: crear el propio"  on public.perfiles for insert to authenticated with check ((select auth.uid()) = user_id);
create policy "perfiles: editar el propio" on public.perfiles for update to authenticated using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id);

-- 4) Permisos para los usuarios que inician sesión (las reglas de arriba siguen aplicando)
grant select, insert, update, delete on public.gastos   to authenticated;
grant select, insert, update         on public.perfiles to authenticated;

-- 5) Ingresos (igual que supabase_ingresos.sql)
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
