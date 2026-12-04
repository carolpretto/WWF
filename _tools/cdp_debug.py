"""Abre a página no Edge headless via CDP, coleta erros de console e inspeciona gráficos."""
import io, sys, json, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import subprocess, requests, websocket

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
URL = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8899/analise-geral.html'
PORT = 9333
proc = subprocess.Popen([EDGE, '--headless=new', '--disable-gpu', f'--remote-debugging-port={PORT}',
                         '--user-data-dir=C:\\Users\\anaca\\Desktop\\WWF\\_shots\\edge_cdp', 'about:blank'])
try:
    for _ in range(40):
        try:
            tabs = requests.get(f'http://127.0.0.1:{PORT}/json', timeout=2).json()
            break
        except Exception:
            time.sleep(0.5)
    page = [t for t in tabs if t['type'] == 'page'][0]
    ws = websocket.create_connection(page['webSocketDebuggerUrl'], timeout=30)
    mid = [0]
    def send(method, params=None):
        mid[0] += 1
        ws.send(json.dumps({'id': mid[0], 'method': method, 'params': params or {}}))
        while True:
            msg = json.loads(ws.recv())
            if msg.get('id') == mid[0]:
                return msg
            if msg.get('method') in ('Runtime.exceptionThrown', 'Runtime.consoleAPICalled', 'Log.entryAdded'):
                log_event(msg)
    errors = []
    def log_event(msg):
        m = msg.get('method')
        p = msg.get('params', {})
        if m == 'Runtime.exceptionThrown':
            d = p.get('exceptionDetails', {})
            txt = d.get('exception', {}).get('description') or d.get('text')
            errors.append(('EXC', txt))
        elif m == 'Runtime.consoleAPICalled' and p.get('type') in ('error', 'warning'):
            errors.append((p.get('type').upper(), ' '.join(str(a.get('value', a.get('description', ''))) for a in p.get('args', []))))
        elif m == 'Log.entryAdded':
            e = p.get('entry', {})
            if e.get('level') in ('error', 'warning'):
                errors.append(('LOG-' + e.get('level'), e.get('text', '')[:200]))
    send('Runtime.enable')
    send('Log.enable')
    send('Page.enable')
    send('Page.navigate', {'url': URL})
    time.sleep(12)
    for kind, txt in errors[:20]:
        print(kind, '::', str(txt)[:300])
    # inspeciona estado da composição
    expr = """(() => {
      try {
        const el = document.getElementById('c-composicao');
        const cvs = el ? el.querySelectorAll('canvas') : [];
        const ch = window.Chart ? Chart.getChart(cvs[0]) : null;
        const labels = ch ? ch.data.labels : null;
        const munOpts = document.getElementById('f-mun') ? document.getElementById('f-mun').options.length : -1;
        const vpSel = document.getElementById('vp-pair') ? document.getElementById('vp-pair').options.length : -1;
        return JSON.stringify({labels: labels ? labels.slice(0,4) : null, munOpts, vpSel});
      } catch(e){ return 'ERR ' + e; }
    })()"""
    r = send('Runtime.evaluate', {'expression': expr, 'returnByValue': True})
    print('ESTADO:', r.get('result', {}).get('result', {}).get('value'))
finally:
    try:
        proc.terminate()
    except Exception:
        pass
