"""Recalcula agregações de persistência/boxplot de vigor usando SOMENTE 2019-2025
(a interface não mostra vigor anterior a 2019). Sobrescreve:
  docs/data/agg_persistencia.json
  docs/data/agg_box.json
"""
import io, sys, os, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import numpy as np
import pandas as pd

ROOT = r'C:\Users\anaca\Desktop\WWF'
DOCS = os.path.join(ROOT, 'docs', 'data')
TAB = os.path.join(ROOT, 'entregas', 'tabelas')
ANOS = list(range(2019, 2026))

v = pd.read_csv(os.path.join(ROOT, 'docs', 'downloads', 'planilha_vigor.csv'), dtype={'cod_imov': str})
bio = pd.read_csv(os.path.join(TAB, 'car_bioma.csv'), dtype={'cod_imov': str})[['cod_imov', 'bioma']]
bio['bioma'] = bio['bioma'].fillna('Sem bioma')
v = v.merge(bio, on='cod_imov', how='left')
v['bioma'] = v['bioma'].fillna('Sem bioma')

low = v[[f'vigor_baixo_{y}' for y in ANOS]].sum(axis=1)
med = v[[f'vigor_medio_{y}' for y in ANOS]].sum(axis=1)
alt = v[[f'vigor_alto_{y}' for y in ANOS]].sum(axis=1)
tot = low + med + alt
v['low_pct'] = np.where(tot > 0, 100 * low / tot, np.nan)
d = v.dropna(subset=['low_pct'])
print('CARs com vigor válido 2019-2025:', len(d))

def faixas(x):
    b = [0, 20, 40, 60, 80, 100.0001]
    lab = ['0–20%', '20–40%', '40–60%', '60–80%', '80–100%']
    cnt = np.histogram(x, bins=b)[0]
    return {k: int(c) for k, c in zip(lab, cnt)}

def pers(g):
    x = g.low_pct.values
    if not len(x):
        return None
    return {'n_cars': int(len(x)), 'mediana': round(float(np.median(x)), 1),
            'p25': round(float(np.percentile(x, 25)), 1), 'p75': round(float(np.percentile(x, 75)), 1),
            'faixas': faixas(x)}

def box(g):
    x = g.low_pct.values
    if not len(x):
        return None
    return {'n': int(len(x)), 'p10': round(float(np.percentile(x, 10)), 1),
            'p25': round(float(np.percentile(x, 25)), 1), 'med': round(float(np.median(x)), 1),
            'p75': round(float(np.percentile(x, 75)), 1), 'p90': round(float(np.percentile(x, 90)), 1),
            'media': round(float(np.mean(x)), 1)}

P = {'nota': 'percentual da área de pasto com baixo vigor somada na série 2019-2025',
     'regiao': pers(d), 'municipios': {}, 'biomas': {}}
B = {'municipios': {}, 'biomas': {}, 'regiao': box(d)}
for m, g in d.groupby('municipio'):
    P['municipios'][m] = pers(g)
    B['municipios'][m] = box(g)
for b, g in d.groupby('bioma'):
    P['biomas'][b] = pers(g)
    B['biomas'][b] = box(g)

json.dump(P, open(os.path.join(DOCS, 'agg_persistencia.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
json.dump(B, open(os.path.join(DOCS, 'agg_box.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('regiao pers:', P['regiao'])
print('regiao box :', B['regiao'])
print('municipios:', len(P['municipios']), '| biomas:', list(P['biomas']))
