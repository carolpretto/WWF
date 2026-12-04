"""A partir da planilha por CAR (vigor) + composição de uso por CAR:
  docs/data/agg_box.json      — distribuição do % de baixo vigor por município/bioma (quantis)
  docs/data/scatter.json      — amostra de CARs: % vegetação nativa × % baixo vigor
"""
import io, sys, os, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import pandas as pd
import numpy as np

ROOT = r'C:\Users\anaca\Desktop\WWF'
DOCS = os.path.join(ROOT, 'docs', 'data')
TAB = os.path.join(ROOT, 'entregas', 'tabelas')

# ---- vigor por CAR (anos 2000-2025) ----
v = pd.read_csv(os.path.join(ROOT, 'docs', 'downloads', 'planilha_vigor.csv'), dtype={'cod_imov': str})
anos = list(range(2000, 2026))
low = v[[f'vigor_baixo_{y}' for y in anos]].sum(axis=1)
val = v[[f'vigor_baixo_{y}' for y in anos]].sum(axis=1) + \
      v[[f'vigor_medio_{y}' for y in anos]].sum(axis=1) + \
      v[[f'vigor_alto_{y}' for y in anos]].sum(axis=1)
v['low_pct'] = np.where(val > 0, 100 * low / val, np.nan)
v['area_ha'] = v['area_ha'].fillna(0)

# ---- composição 2025 por CAR ----
comp = pd.read_csv(os.path.join(TAB, 'composicao_uso_por_car.csv'), dtype={'cod_imov': str})
grp = ['pastagem', 'soja', 'outras_culturas', 'silvicultura', 'mosaico',
       'vegetacao_nativa', 'demais', 'nao_obs']
cols2025 = [f'{g}_2025' for g in grp]
comp['total'] = comp[cols2025].sum(axis=1)
comp['native_pct'] = np.where(comp['total'] > 0, 100 * comp['vegetacao_nativa_2025'] / comp['total'], np.nan)
comp['pasture_pct'] = np.where(comp['total'] > 0, 100 * comp['pastagem_2025'] / comp['total'], np.nan)
comp_s = comp[['cod_imov', 'native_pct', 'pasture_pct']]

d = v[['cod_imov', 'municipio', 'low_pct', 'area_ha']].merge(comp_s, on='cod_imov', how='inner')
bio = pd.read_csv(os.path.join(TAB, 'car_bioma.csv'), dtype={'cod_imov': str})[['cod_imov', 'bioma']]
d = d.merge(bio, on='cod_imov', how='left')
d['bioma'] = d['bioma'].fillna('Sem bioma')
d = d[d.low_pct.notna()]
print('CARs com vigor e composição:', len(d))

# ---- box: quantis por município e bioma ----
def quantis(df):
    s = df.low_pct.dropna()
    if len(s) < 5:
        return None
    q = s.quantile([.1, .25, .5, .75, .9])
    return {'n': int(len(s)), 'p10': round(float(q[.1]), 1), 'p25': round(float(q[.25]), 1),
            'med': round(float(q[.5]), 1), 'p75': round(float(q[.75]), 1), 'p90': round(float(q[.9]), 1),
            'media': round(float(s.mean()), 1)}

box = {'municipios': {}, 'biomas': {}, 'regiao': quantis(d)}
for mun, g in d.groupby('municipio'):
    q = quantis(g)
    if q:
        box['municipios'][str(mun)] = q
for b, g in d.groupby('bioma'):
    q = quantis(g)
    if q:
        box['biomas'][str(b)] = q
json.dump(box, open(os.path.join(DOCS, 'agg_box.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('agg_box.json | municípios:', len(box['municipios']))

# ---- scatter: amostra de CARs ----
s = d[d.native_pct.notna() & d.low_pct.notna()].copy()
s = s.sample(min(len(s), 6000), random_state=42)
sc = {'pontos': [{'mun': r.municipio, 'bio': r.bioma, 'nat': round(float(r.native_pct), 1),
                  'low': round(float(r.low_pct), 1), 'area': round(float(r.area_ha), 0)}
                 for r in s.itertuples()],
      'nota': 'amostra aleatória de até 6.000 imóveis ativos; eixos em % da área do imóvel / da pastagem com vigor válido'}
json.dump(sc, open(os.path.join(DOCS, 'scatter.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('scatter.json | pontos:', len(sc['pontos']))
