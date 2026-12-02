-- v15: reservas começando na meia hora. Rodar num banco novo com schema + pre9.sql:
--   bash rodar.sh t15 ../../consultorio-thalia/supabase/schema.sql pre9.sql
--   psql -q -d t15 -f test15.sql 2>&1 | grep -E '^M[0-9]|ERROR'     (compare com out15.txt)
\set ON_ERROR_STOP 0
\pset pager off
\pset format unaligned
\pset tuples_only on
\set L '11111111-1111-1111-1111-111111111111'
\set M '22222222-2222-2222-2222-222222222222'
\set A '99999999-9999-9999-9999-999999999999'
select set_config('app.bypass','on',false);
update public.dentists set termos_versao = (select max(versao) from public.termos_versoes);
select set_config('app.bypass','',false);
-- dois dias de funcionamento a partir de depois de amanhã
select min(d) as d1 from generate_series(current_date + 2, current_date + 14, '1 day') d where extract(dow from d)::int = any (public.cfg_dias()) \gset
select min(d) as d2 from generate_series(:'d1'::date + 1, current_date + 21, '1 day') d where extract(dow from d)::int = any (public.cfg_dias()) \gset
\set RL 'public.reservar(''Lucas Andrade'', ''CRO 1'', ''(31) 98841-5460'', '
\set RM 'public.reservar(''Mariana'', '''', ''(31) 99712-3344'', '

set role authenticated; select set_config('request.jwt.claim.sub', :'L', false) is null;
select 'M1 lucas 13h30-14h30', :RL :'d1'::date, 13, 14, p_meia => true) is not null;
select 'M1 metades', string_agg(hour || '/' || metade, ' ' order by hour, metade) from public.slots where date = :'d1';
select 'M1 ini fim valor', ini, fim, valor, meia from public.bookings where date = :'d1' and dentist_id = :'L';
reset role;

set role authenticated; select set_config('request.jwt.claim.sub', :'M', false) is null;
select 'M2 mari 13-14 cruza', :RM :'d1'::date, 13, 14);
select 'M2 mari 14-15 cruza', :RM :'d1'::date, 14, 15);
select 'M3 mari 14h30-15h30', :RM :'d1'::date, 14, 15, p_meia => true) is not null;
select 'M4 mari 12-13 encosta', :RM :'d1'::date, 12, 13) is not null;
select 'M5 mari 15-16 cruza', :RM :'d1'::date, 15, 16);
select 'M5 mari 15h30-16h30 encosta', :RM :'d1'::date, 15, 16, p_meia => true) is not null;
select 'M6 meia com 4h', :RM :'d2'::date, 8, 12, p_meia => true);
select 'M6 meia com 3h', :RM :'d2'::date, 8, 11, p_meia => true) is not null;
select 'M7 passa do fechamento', :RM :'d2'::date, public.cfg_fecha() - 1, public.cfg_fecha(), p_meia => true);
select 'M7 termina no fechamento', :RM :'d2'::date, public.cfg_fecha() - 2, public.cfg_fecha() - 1, p_meia => true) is not null;
select 'M8 sem meia continua igual', :RM :'d2'::date, 12, 13) is not null;
select 'M8 metades d1', string_agg(hour || '/' || metade, ' ' order by hour, metade) from public.slots where date = :'d1';
reset role;

-- administradora: bloqueio de hora inteira ocupa as duas metades e respeita as meias horas
set role authenticated; select set_config('request.jwt.claim.sub', :'A', false) is null;
select 'M9 bloquear 17-18', public.bloquear(:'d1'::date, 17, 18, 'Manutenção') is not null;
select 'M9 metades 17', count(*) from public.slots where date = :'d1' and hour = 17;
select 'M9 bloquear 16-17 cruza 16h30', public.bloquear(:'d1'::date, 16, 17, 'x');
select 'M9 sem sobra 16/0', count(*) from public.slots s join public.bookings b on b.id = s.booking_id where s.date = :'d1' and s.hour = 16 and b.origem = 'bloqueio';
select 'M10 admin reserva meia p/ lucas', public.reservar('Lucas Andrade', '', '(31) 98841-5460', :'d2'::date, 18, 19, p_dentist => :'L', p_meia => true) is not null;
reset role;

-- textos
select 'M11 quando', public.quando_txt(date '2026-12-07', 13.5, 14.5);
select 'M11 quando inteira', public.quando_txt(date '2026-12-07', 8, 13);
select 'M11 hora', public.hora_txt(date '2026-12-07', 13.5, 15.5), public.hora_txt(date '2026-12-07', 9, 10);
select 'M11 h_txt', public.h_txt(8), public.h_txt(13.5);
select 'M11 ics', public.ics_utc(date '2026-12-07', 13.5), public.ics_utc(date '2026-12-07', 13);
select 'M11 link', substring(public.link_agenda(b) from 'dates=[^&]+') from public.bookings b where b.date = :'d1' and b.dentist_id = :'L';

-- consultas dos pacientes: meia hora de resolução
select set_config('app.bypass','on',false) is null;
insert into public.pacientes (nome, telefone) values ('Joana Silva', '(31) 98888-7777');
insert into public.consultas (paciente_id, data, inicio, fim) select id, :'d2'::date, '13:15', '13:45' from public.pacientes;
select set_config('app.bypass','',false) is null;
select 'M12 metades consulta', string_agg(hour || '/' || metade, ' ' order by hour, metade) from public.slots where date = :'d2' and consulta;
set role authenticated; select set_config('request.jwt.claim.sub', :'M', false) is null;
select 'M12 mari 13h30 cruza consulta', :RM :'d2'::date, 13, 14, p_meia => true);
select 'M12 mari 14-15 livre', :RM :'d2'::date, 14, 15) is not null;
reset role;
select set_config('app.bypass','on',false) is null;
insert into public.consultas (paciente_id, data, inicio, fim) select id, :'d1'::date, '13:00', '13:30' from public.pacientes;
select 'M13 consulta 13h-13h30 antes da meia', count(*) from public.consultas where data = :'d1';
insert into public.consultas (paciente_id, data, inicio, fim) select id, :'d1'::date, '13:30', '14:00' from public.pacientes;
select 'M13 consulta 13h30 cruza reserva 13h30', count(*) from public.consultas where data = :'d1';
select set_config('app.bypass','',false) is null;

-- cancelar libera as metades
set role authenticated; select set_config('request.jwt.claim.sub', :'L', false) is null;
select 'M14 lucas cancela', public.cancelar(id)::text = '' from public.bookings where date = :'d1' and dentist_id = :'L' and status = 'ativo';
reset role;
select 'M14 metades 13-14 livres', count(*) from public.slots where date = :'d1' and ((hour = 13 and metade = 1) or (hour = 14 and metade = 0));
-- dentista não muda "meia" por conta própria
set role authenticated; select set_config('request.jwt.claim.sub', :'M', false) is null;
update public.bookings set meia = false where dentist_id = :'M' and meia;
reset role;
select 'M15 meia protegida', count(*) from public.bookings where dentist_id = :'M' and meia;
