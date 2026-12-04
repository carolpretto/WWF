import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import ee
from collections import Counter
ee.Initialize(project='anapretto')
tasks = ee.data.getTaskList()
rows = [t for t in tasks if str(t.get('description', '')).startswith(('vig_c11_', 'vterr_'))]
print('tarefas:', len(rows), dict(Counter(t['state'] for t in rows)))
for t in tasks:
    d = t.get('description', '')
    if d.startswith(('vig_c11_', 'vterr_')):
        print(f"{d:<22} {t['state']:<10} {t.get('start_time_ms', '')} {(t.get('error_message') or '')[:90]}")
