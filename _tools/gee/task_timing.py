import io, sys, datetime as dt
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import ee

PROJECT = sys.argv[1] if len(sys.argv) > 1 else 'mestrado-manejo'
ee.Initialize(project=PROJECT)
ts = [t for t in ee.data.getTaskList() if str(t.get('description', '')).startswith(('cov_c11', 'vig_c11'))]

def f(m):
    return dt.datetime.utcfromtimestamp(m / 1000).strftime('%d/%m %H:%M') if m else '   -   '

for t in sorted(ts, key=lambda x: x['creation_timestamp_ms']):
    print(f"{t['description']:<18} criada {f(t.get('creation_timestamp_ms'))} | inicio {f(t.get('start_timestamp_ms'))} | ult.ativa {f(t.get('update_timestamp_ms'))} | {t['state']}")
