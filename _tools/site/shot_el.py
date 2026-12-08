"""Screenshot de um elemento/rota via CDP (Edge headless)."""
import io, sys, json, time, base64
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import subprocess, requests, websocket

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
URL, OUT = sys.argv[1], sys.argv[2]
SEL = sys.argv[3] if len(sys.argv) > 3 else None  # seletor CSS opcional
PORT = 9448
proc = subprocess.Popen([EDGE, '--headless=new', '--disable-gpu', '--hide-scrollbars',
                         '--window-size=1400,2400',
                         f'--remote-debugging-port={PORT}',
                         '--user-data-dir=C:\\Users\\anaca\\Desktop\\WWF\\_shots\\edge_shot2', 'about:blank'])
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
    def send(method, params=None):
        mid[0] += 1
        ws.send(json.dumps({'id': mid[0], 'method': method, 'params': params or {}}))
        while True:
            msg = json.loads(ws.recv())
            if msg.get('id') == mid[0]:
                return msg
    send('Runtime.enable'); send('Page.enable')
    send('Emulation.setDeviceMetricsOverride', {'width': 1400, 'height': 2400, 'deviceScaleFactor': 1, 'mobile': False})
    send('Page.navigate', {'url': URL})
    time.sleep(12)
    if len(sys.argv) > 4:
        expr = open(sys.argv[4], encoding='utf-8').read()
        r = send('Runtime.evaluate', {'expression': expr, 'returnByValue': True, 'awaitPromise': True})
        print('EVAL:', r.get('result', {}).get('result', {}).get('value'))
    clip = None
    if SEL:
        r = send('Runtime.evaluate', {'expression': f"(function(){{const e=document.querySelector({json.dumps(SEL)});if(!e)return null;e.scrollIntoView({{block:'center'}});const b=e.getBoundingClientRect();return JSON.stringify({{x:b.x,y:b.y,w:b.width,h:b.height}});}})()", 'returnByValue': True})
        s = r.get('result', {}).get('result', {}).get('value')
        time.sleep(1)
        if s:
            r2 = send('Runtime.evaluate', {'expression': f"(function(){{const e=document.querySelector({json.dumps(SEL)});const b=e.getBoundingClientRect();return JSON.stringify({{x:b.x,y:b.y,w:b.width,h:b.height}});}})()", 'returnByValue': True})
            d = json.loads(r2.get('result', {}).get('result', {}).get('value'))
            clip = {'x': d['x'], 'y': d['y'], 'width': d['w'], 'height': d['h'], 'scale': 1}
    p = {'format': 'png'}
    r = send('Page.captureScreenshot', p)
    data = r['result']['data']
    open(OUT, 'wb').write(base64.b64decode(data))
    print('ok', OUT, len(data) * 3 // 4, 'bytes')
finally:
    try: proc.terminate()
    except Exception: pass
