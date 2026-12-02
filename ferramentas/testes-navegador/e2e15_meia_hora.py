# v15: dentista reserva começando na meia hora (ex.: 13h30 às 14h30), sempre em horas inteiras.
import datetime, json, os, re
from playwright.sync_api import sync_playwright
AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.environ.get('COTS_SAIDA', '/tmp/cots-testes'); os.makedirs(SAIDA, exist_ok=True)
mock = 'window.MOCK_TERMOS_OK=1;\n' + open(AQUI + '/mock-supabase.js', encoding='utf-8').read()
cfg = "window.APP_CONFIG={supabaseUrl:'https://abcdefghijkl.supabase.co',supabaseAnonKey:'" + 'x' * 60 + "'};"
# um dia de funcionamento (seg a sáb) daqui a pelo menos 3 dias
D = datetime.date.today() + datetime.timedelta(days=3)
while D.weekday() == 6: D += datetime.timedelta(days=1)
D = D.isoformat()
seed = {'slots': [{'date': D, 'hour': 9, 'metade': 1, 'booking_id': 'bm'}, {'date': D, 'hour': 10, 'metade': 0, 'booking_id': 'bm'},
                  {'date': D, 'hour': 15, 'booking_id': 'bh'}],
  'bookings': [{'id': 'bm', 'dentist_id': 'mari1', 'nome': 'Mariana', 'tel': '(31) 99712-3344', 'date': D, 'h_from': 9, 'h_to': 10, 'meia': True, 'status': 'ativo', 'origem': 'site', 'pago': False, 'criado_em': '2026-11-01T10:00:00'},
               {'id': 'bh', 'dentist_id': 'mari1', 'nome': 'Mariana', 'tel': '(31) 99712-3344', 'date': D, 'h_from': 15, 'h_to': 16, 'status': 'ativo', 'origem': 'site', 'pago': False, 'criado_em': '2026-11-01T10:00:00'}],
  'cfg': {'valorHora': 50}, 'secret': 'k', 'sent': [], 'admins': ['adm1'],
  'adm': {'adm1': {'nivel': 'completo', 'nome': 'Dra. Thalia Santiago'}}, 'faq': [], 'app_config': [], 'avisos': [], 'problemas': [], 'espera': [],
  'dentists': [{'id': 'lucas1', 'nome': 'Lucas Andrade', 'cro': 'CRO-MG 41.122', 'whatsapp': '(31) 98841-5460', 'email': 'lucas@x.com', 'status': 'liberado', 'criado_em': '2026-09-01T10:00:00'},
               {'id': 'mari1', 'nome': 'Mariana', 'cro': '', 'whatsapp': '(31) 99712-3344', 'email': 'mari@x.com', 'status': 'liberado', 'criado_em': '2026-09-01T10:00:00'}],
  'pacientes': [], 'consultas': [],
  'users': [{'id': 'adm1', 'email': 't@x.com', 'password': 'senha12345'}, {'id': 'lucas1', 'email': 'lucas@x.com', 'password': 'abc12345'}, {'id': 'mari1', 'email': 'mari@x.com', 'password': 'abc12345'}]}
init = "if(!localStorage.getItem('mockdb'))localStorage.setItem('mockdb'," + json.dumps(json.dumps(seed)) + ");"
errs = []
def chk(name, cond, extra=''):
    print(('OK  ' if cond else 'FALHA ') + name + ('' if cond else f'  -> {extra}'))
    if not cond: chk.fail += 1
chk.fail = 0
HORAS = "[...document.querySelectorAll('#cn-hours .hour')].map(b => b.firstChild.textContent + '|' + (b.classList.contains('busy') ? 'ocupado' : b.classList.contains('in') ? 'marcado' : 'livre'))"
def horas(pg): return dict(x.split('|') for x in pg.evaluate(HORAS))
def clicar_hora(pg, t): pg.evaluate("t => [...document.querySelectorAll('#cn-hours .hour')].find(b => b.firstChild.textContent === t).click()", t)
with sync_playwright() as p:
    b = p.chromium.launch()
    for vw in [(1280, 900), (390, 844)]:
        c = b.new_context(viewport={'width': vw[0], 'height': vw[1]})
        c.route('**/supabase-js@2.110.1**', lambda r: r.fulfill(status=200, content_type='application/javascript', body=mock))
        c.route('**/config.js', lambda r: r.fulfill(status=200, content_type='application/javascript', body=cfg))
        c.add_init_script(init); pg = c.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        tag = f'[{vw[0]}] '
        pg.goto('http://localhost:8765/#dentista'); pg.wait_for_timeout(800)
        pg.fill('#dl-email', 'lucas@x.com'); pg.fill('#dl-pass', 'abc12345'); pg.evaluate("document.querySelector('#dl-login button[type=submit]').click()"); pg.wait_for_timeout(1500)
        pg.evaluate(f"setCTab('nova')"); pg.wait_for_timeout(500)
        pg.evaluate(f"(() => {{ const c = cnState(); Object.assign(c, {{ date: '{D}', month: new Date({D[:4]}, {int(D[5:7]) - 1}, 1), modo: 'hora' }}); renderCNova(); }})()"); pg.wait_for_timeout(400)
        h = horas(pg)
        chk(tag + 'hora cheia: 09:00 e 10:00 ocupadas pela reserva das 9h30', h.get('09:00') == 'ocupado' and h.get('10:00') == 'ocupado', h)
        chk(tag + 'hora cheia: 11:00 livre e 15:00 ocupada', h.get('11:00') == 'livre' and h.get('15:00') == 'ocupado', h)
        chk(tag + 'escolha de início aparece', pg.is_visible('#cn-meia'))
        pg.click('#cn-meia [data-cnmeia="1"]'); pg.wait_for_timeout(300)
        h = horas(pg)
        chk(tag + 'meia hora: grade começa 08:30 e termina 20:30', list(h)[0] == '08:30' and list(h)[-1] == '20:30', list(h))
        chk(tag + 'meia hora: 09:30 ocupada, 10:30 livre', h.get('09:30') == 'ocupado' and h.get('10:30') == 'livre', h)
        chk(tag + 'meia hora: 14:30 ocupada (cruza as 15h), 13:30 livre', h.get('14:30') == 'ocupado' and h.get('13:30') == 'livre', h)
        clicar_hora(pg, '12:30'); clicar_hora(pg, '13:30'); pg.wait_for_timeout(300)
        sm = pg.inner_text('#cn-sum')
        chk(tag + 'resumo 12:30 às 14:30 (2h)', '12:30' in sm and '14:30' in sm and '(2h)' in sm, sm)
        chk(tag + 'valor de 2 horas', 'R$ 100' in sm.replace('\xa0', ' '), sm)
        # mais de 3 horas começando na meia hora: aviso e botão desligado
        clicar_hora(pg, '10:30'); clicar_hora(pg, '13:30'); pg.wait_for_timeout(300)
        chk(tag + '4h na meia hora: aviso e confirmar desligado', 'até 3 horas' in pg.inner_text('#cn-peraviso') and pg.is_disabled('#cn-confirm'), pg.inner_text('#cn-peraviso'))
        clicar_hora(pg, '12:30'); clicar_hora(pg, '13:30'); pg.wait_for_timeout(300)
        if vw[0] == 390: pg.screenshot(path=SAIDA + '/e2e15-meia-390.png', full_page=False)
        pg.evaluate("document.getElementById('cn-confirm').click()"); pg.wait_for_timeout(1500)
        done = pg.inner_text('#cn-done')
        chk(tag + 'reserva confirmada com 12:30', 'confirmada' in done.lower() and '12:30' in done, done[:200])
        db = pg.evaluate("JSON.parse(localStorage.getItem('mockdb'))")
        bk = [x for x in db['bookings'] if x['dentist_id'] == 'lucas1' and x['status'] == 'ativo']
        chk(tag + 'banco: h_from 12, h_to 14, meia', len(bk) == 1 and bk[0]['h_from'] == 12 and bk[0]['h_to'] == 14 and bk[0].get('meia') is True, bk)
        sl = sorted((s['hour'], s['metade']) for s in db['slots'] if s['booking_id'] == (bk[0]['id'] if bk else ''))
        chk(tag + 'banco: vagas 12/1 13/0 13/1 14/0', sl == [(12, 1), (13, 0), (13, 1), (14, 0)], sl)
        # depois de recarregar, a grade mostra os horários ocupados
        pg.reload(); pg.wait_for_timeout(1500)
        pg.evaluate(f"setCTab('nova')"); pg.wait_for_timeout(400)
        pg.evaluate(f"(() => {{ S.cn = null; const c = cnState(); Object.assign(c, {{ date: '{D}', month: new Date({D[:4]}, {int(D[5:7]) - 1}, 1), modo: 'hora' }}); renderCNova(); }})()"); pg.wait_for_timeout(400)
        h = horas(pg)
        chk(tag + 'hora cheia depois: 12, 13 e 14 ocupadas; 11 livre', [h.get(x) for x in ['11:00', '12:00', '13:00', '14:00']] == ['livre', 'ocupado', 'ocupado', 'ocupado'], h)
        pg.evaluate("setCTab('reservas')"); pg.wait_for_timeout(600)
        txt = pg.inner_text('#view-dent')
        chk(tag + 'Minhas reservas mostra 12:30 – 14:30', re.search(r'12:30\s*[–-]\s*14:30|12:30 às 14:30', txt) is not None, txt[:400])
        ov = pg.evaluate('document.documentElement.scrollWidth - document.documentElement.clientWidth')
        chk(tag + 'sem rolagem lateral', ov <= 0, ov)
        # painel da Dra.: Nova reserva também começa na meia hora
        pg.evaluate("document.querySelector('#view-dent [data-dlogout]').click()"); pg.wait_for_timeout(600)
        pg.evaluate("location.hash='#admin'"); pg.wait_for_timeout(400)
        pg.fill('#dl-email', 't@x.com'); pg.fill('#dl-pass', 'senha12345'); pg.evaluate("document.querySelector('#dl-login button[type=submit]').click()"); pg.wait_for_timeout(1500)
        pg.evaluate("document.getElementById('a-new').click()"); pg.wait_for_timeout(400)
        pg.select_option('#nf-dent', 'lucas1'); pg.fill('#nf-date', D); pg.dispatch_event('#nf-date', 'change'); pg.wait_for_timeout(200)
        das = pg.evaluate("[...document.querySelectorAll('#nf-h1 option')].map(o => o.textContent)")
        chk(tag + 'painel: Das tem 08:30, 10:30 e 11:30; não tem 09:00, 09:30, 12:00, 14:30', all(x in das for x in ['08:00', '08:30', '10:30', '11:30', '16:30']) and not any(x in das for x in ['09:00', '09:30', '12:00', '12:30', '14:00', '14:30', '15:00']), das)
        chk(tag + 'painel: ocupado mostra as faixas', '09:30–10:30' in pg.inner_text('#nf-busy') and '12:30–14:30' in pg.inner_text('#nf-busy') and '15:00–16:00' in pg.inner_text('#nf-busy'), pg.inner_text('#nf-busy'))
        pg.select_option('#nf-h1', '16.5'); pg.dispatch_event('#nf-h1', 'change'); pg.wait_for_timeout(150)
        ate = pg.evaluate("[...document.querySelectorAll('#nf-h2 option')].map(o => o.textContent)")
        chk(tag + 'painel: 16:30 vai até no máximo 19:30', ate[0] == '17:30' and ate[-1] == '19:30' and len(ate) == 3, ate)
        pg.select_option('#nf-h1', '10.5'); pg.dispatch_event('#nf-h1', 'change'); pg.wait_for_timeout(150)
        ate = pg.evaluate("[...document.querySelectorAll('#nf-h2 option')].map(o => o.textContent)")
        chk(tag + 'painel: 10:30 até 11:30 ou 12:30', ate == ['11:30', '12:30'], ate)
        pg.select_option('#nf-h2', '12.5'); pg.evaluate("document.getElementById('nf-go').click()"); pg.wait_for_timeout(1200)
        chk(tag + 'painel: reserva criada 10:30 às 12:30', '10:30' in pg.inner_text('#nf-fb') and '12:30' in pg.inner_text('#nf-fb'), pg.inner_text('#nf-fb'))
        db = pg.evaluate("JSON.parse(localStorage.getItem('mockdb'))")
        bk = [x for x in db['bookings'] if x['dentist_id'] == 'lucas1' and x['status'] == 'ativo' and x['h_from'] == 10]
        chk(tag + 'painel: banco h_from 10, h_to 12, meia', len(bk) == 1 and bk[0]['h_to'] == 12 and bk[0].get('meia') is True, bk)
        if vw[0] == 390: pg.screenshot(path=SAIDA + '/e2e15-painel-390.png', full_page=False)
        c.close()
    b.close()
print('erros JS:', errs[:5]); print('FALHAS:', chk.fail)
