import io, sys, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import ee
from collections import Counter

PROJECT = sys.argv[1] if len(sys.argv) > 1 else 'anapretto-510216'
ee.Initialize(project=PROJECT)
TERMINAIS = {'COMPLETED', 'FAILED', 'CANCELLED', 'CANCELED'}

while True:
    tasks = ee.data.getTaskList()
    rows = [t for t in tasks if str(t.get('description', '')).startswith(('cov_c11', 'vig_c11'))]
    states = Counter(t['state'] for t in rows)
    print('raster exports:', dict(states), flush=True)
    if not rows or all(s in TERMINAIS for s in states):
        print('FINAL:', dict(states))
        for t in sorted(rows, key=lambda x: x['description']):
            if t['state'] == 'FAILED':
                print('FALHA:', t['description'], (t.get('error_message') or '')[:150], flush=True)
        break
    time.sleep(420)
print('TODAS AS EXPORTS DE RASTER TERMINARAM')
