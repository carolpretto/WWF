"""Agrega por município e bioma (CARs ativos):
  - vigor por ano (pasto, baixo, médio, alto, sem classificação)
  - ganho/perda de pasto por ano
Gera docs/data/agg_vigor.json."""
import io, sys, os, json, glob
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import pandas as pd
import numpy as np

ROOT = r'C:\Users\anaca\Desktop\WWF'
TAB = os.path.join(ROOT, 'entregas', 'tabelas')
DOCS = os.path.join(ROOT, 'docs', 'data')

# vigor por CAR (CSVs v1) — áreas em m² → ha
csvs = sorted(glob.glob(os.path.join(ROOT, 'csv_v1', 'car_soma_*.csv')))
df = pd.concat([pd.read_csv(c, dtype={'cod_imov': str}) for c in csvs], ignore_index=True)
df = df.drop_duplicates('cod_imov')
df = df[df['status'] == 'AT'].copy()
anos = sorted(int(c[2:]) for c in df.columns if c.startswith('p_') and c[2:].isdigit())

# bioma por CAR
bio = pd.read_csv(os.path.join(TAB, 'car_bioma.csv'), dtype={'cod_imov': str})[['cod_imov', 'bioma']]
df = df.merge(bio, on='cod_imov', how='left')
df['bioma'] = df['bioma'].fillna('Sem bioma')

def serie(dfsub):
    out = {}
    for y in anos:
        b = dfsub[f'p{y}_v1'].sum() / 1e4
        m = dfsub[f'p{y}_v2'].sum() / 1e4
        a = dfsub[f'p{y}_v3'].sum() / 1e4
        p = dfsub[f'p_{y}'].sum() / 1e4
        out[str(y)] = {'pasto_ha': round(p, 1), 'baixo_ha': round(b, 1),
                       'medio_ha': round(m, 1), 'alto_ha': round(a, 1),
                       'sem_classe_ha': round(p - (b + m + a), 1)}
    return out

agg = {'anos': anos, 'municipios': {}, 'biomas': {}, 'regiao': {}}
agg['regiao'] = {'n_cars': int(len(df)), 'serie': serie(df)}
for mun, d in df.groupby('municipio'):
    agg['municipios'][str(mun)] = {'n_cars': int(len(d)), 'serie': serie(d)}
for b, d in df.groupby('bioma'):
    agg['biomas'][str(b)] = {'n_cars': int(len(d)), 'serie': serie(d)}
print('municípios:', len(agg['municipios']), '| biomas:', len(agg['biomas']))

# ganho/perda por município/bioma (motor v1)
area = pd.read_csv(os.path.join(TAB, 'area_pastagem_por_car.csv'), dtype={'cod_imov': str})
area = area.merge(bio, on='cod_imov', how='left')
area['bioma'] = area['bioma'].fillna('Sem bioma')
ycols = [c for c in area.columns if c.isdigit()]

def gp(dfsub):
    out = {}
    for met in ('ganho', 'perda'):
        d = dfsub[dfsub.metrica == met]
        out[met] = {y: round(float(d[y].sum()), 1) for y in ycols}
    return out

agg['ganho_perda'] = {'regiao': gp(area),
                      'municipios': {str(k): gp(d) for k, d in area.groupby('municipio')},
                      'biomas': {str(k): gp(d) for k, d in area.groupby('bioma')}}
json.dump(agg, open(os.path.join(DOCS, 'agg_vigor.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('agg_vigor.json gravado')
