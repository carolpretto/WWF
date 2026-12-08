"""Cancela duplicatas na fila do projeto anapretto:
- toda cobertura (já temos 1985-2025 localmente)
- vigor já concluído (2000-02, 2021-23, 2024-25)
- mantém UMA cópia de cada vigor faltante"""
import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import ee
from collections import defaultdict

ee.Initialize(project='anapretto')
tasks = [t for t in ee.data.getTaskList()
         if str(t.get('description', '')).startswith(('cov_c11', 'vig_c11'))]

COMPLETED = {t['description'] for t in tasks if t['state'] == 'COMPLETED'}
MISSING = [d for d in ('vig_c11_2018_2020', 'vig_c11_2015_2017', 'vig_c11_2012_2014',
                        'vig_c11_2009_2011', 'vig_c11_2006_2008', 'vig_c11_2003_2005')
           if d not in COMPLETED]

active = defaultdict(list)
for t in tasks:
    if t['state'] in ('READY', 'RUNNING'):
        active[t['description']].append(t)

n = 0
for desc, lst in active.items():
    if desc.startswith('cov_c11') or desc in COMPLETED:
        for t in lst:
            ee.data.cancelTask(t['id']); n += 1
            print('cancelada (duplicada/concluida):', desc, t['id'])
    elif desc in MISSING and len(lst) > 1:
        lst.sort(key=lambda x: x['creation_timestamp_ms'])
        for t in lst[1:]:
            ee.data.cancelTask(t['id']); n += 1
            print('cancelada (copia extra):', desc, t['id'])

print('total canceladas:', n)
print('fila restante:', {k: len(v) for k, v in active.items() if k in MISSING})
