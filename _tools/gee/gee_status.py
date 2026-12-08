import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import ee
from collections import Counter

ee.Initialize(project='anapretto-510216')
tasks = ee.data.getTaskList()
rows = [t for t in tasks if str(t.get('description', '')).startswith('car_')]
print('tarefas car_*:', len(rows))
print('status:', dict(Counter(t['state'] for t in rows)))
for t in sorted(rows, key=lambda x: x['description']):
    print(f"{t['description']:<14} {t['state']:<10} {(t.get('error_message') or '')[:100]}")
