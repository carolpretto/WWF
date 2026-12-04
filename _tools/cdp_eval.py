"""CDP: abre URL, espera, avalia uma expressão JS (arquivo) e imprime resultado + erros."""
import io, sys, json, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import subprocess, requests, websocket

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
URL = sys.argv[1]
EXPR_PATH = sys.argv[2]
EXPR = open(EXPR_PATH, encoding='utf-8').read()
PORT = 9444
proc = subprocess.Popen([EDGE, '--headless=new', '--disable-gpu', f'--remote-debugging-port={PORT}',
                         '--user-data-dir=C:\\Users\\anaca\\Desktop\\WWF\\_shots\\edge_cdp2', 'about:blank'])
try:
    tabs = []
    for _ in range(40):
        try:
            tabs = requests.get(f'http://127.0.0.1:{PORT}/json', timeout=2).json(); break
        except Exception:
            time.sleep(0.5)
    page = [t for t in tabs if t['type'] == 'page'][0]
    ws = websocket.create_connection(page['webSocketDebuggerUrl'], timeout=30)
    mid = [0]
    errors = []
    def handle(msg):
        m = msg.get('method'); p = msg.get('params', {})
        if m == 'Runtime.exceptionThrown':
            d = p.get('exceptionDetails', {})
            errors.append('EXC: ' + str(d.get('exception', {}).get('description') or d.get('text'))[:300])
        elif m == 'Runtime.consoleAPICalled' and p.get('type') == 'error':
            errors.append('CONSOLE: ' + ' '.join(str(a.get('value', a.get('description',''))) for a in p.get('args', []))[:300])
    def send(method, params=None):
        mid[0] += 1
        ws.send(json.dumps({'id': mid[0], 'method': method, 'params': params or {}}))
        while True:
            msg = json.loads(ws.recv())
            if msg.get('id') == mid[0]:
                return msg
            handle(msg)
    send('Runtime.enable'); send('Page.enable')
    send('Page.navigate', {'url': URL})
    time.sleep(10)
    r = send('Runtime.evaluate', {'expression': EXPR, 'returnByValue': True, 'awaitPromise': True})
    val = r.get('result', {}).get('result', {})
    print('RESULT:', val.get('value', val.get('description')))
    for e in errors[:15]:
        print('ERR:', e)
finally:
    try: proc.terminate()
    except Exception: pass
