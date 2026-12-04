"""Agrega os produtos do motor v2 para o site:
  docs/data/agg_municipio.json  — composição (8 grupos) e transições por município
  docs/data/agg_bioma.json      — idem por bioma
  docs/data/agg_regiao.json     — totais da paisagem (CARs ativos)
Roda depois de analyze_composition_transitions.py."""
import io, sys, os, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import pandas as pd
import numpy as np

ROOT = r'C:\Users\anaca\Desktop\WWF'
TAB = os.path.join(ROOT, 'entregas', 'tabelas')
DOCS = os.path.join(ROOT, 'docs', 'data')
os.makedirs(DOCS, exist_ok=True)

GRUPOS = ['pastagem', 'soja', 'outras_culturas', 'silvicultura', 'mosaico',
          'vegetacao_nativa', 'demais', 'nao_obs']
ANCHORS = [1985, 2000, 2010, 2015, 2020, 2025]
PAIRS = [(a, b) for i, a in enumerate(ANCHORS) for b in ANCHORS[i + 1:]]

comp = pd.read_csv(os.path.join(TAB, 'composicao_uso_por_car.csv'), dtype={'cod_imov': str})
print('composição:', comp.shape)

bioma = None
p_bio = os.path.join(TAB, 'car_bioma.csv')
if os.path.exists(p_bio):
    bioma = pd.read_csv(p_bio, dtype={'cod_imov': str})[['cod_imov', 'bioma']]
    comp = comp.merge(bioma, on='cod_imov', how='left')

anos = [str(y) for y in range(1985, 2026)]
def comp_agg(df):
    out = {}
    for g in GRUPOS:
        cols = [f'{g}_{y}' for y in anos if f'{g}_{y}' in df.columns]
        out[g] = [round(float(df[c].sum()), 0) for c in cols]
    return out

def por_grupo(col):
    res = {}
    for key, df in comp.groupby(col):
        res[str(key)] = {'n_cars': int(len(df)), 'composicao': comp_agg(df)}
    return res

agg = {'anos': [int(y) for y in anos], 'grupos': GRUPOS,
       'municipios': por_grupo('municipio')}
if bioma is not None:
    agg['biomas'] = por_grupo('bioma')
agg['regiao'] = {'n_cars': int(len(comp)), 'composicao': comp_agg(comp)}
json.dump(agg, open(os.path.join(DOCS, 'agg_uso.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('agg_uso.json gravado | municípios:', len(agg['municipios']), '| biomas:', len(agg.get('biomas', {})))

# transições (se existirem)
p_tr = os.path.join(TAB, 'transicoes_ancora_por_car.csv')
if os.path.exists(p_tr):
    tr = pd.read_csv(p_tr, dtype={'cod_imov': str})
    mun = comp[['cod_imov', 'municipio']].drop_duplicates('cod_imov')
    tr = tr.merge(mun, on='cod_imov', how='left')
    if bioma is not None:
        tr = tr.merge(bioma, on='cod_imov', how='left')
    def tr_agg(df):
        g = df.groupby(['ano_ini', 'ano_fim', 'grupo_ini', 'grupo_fim'])['area_ha'].sum().reset_index()
        return [{'ini': int(r.ano_ini), 'fim': int(r.ano_fim), 'de': r.grupo_ini,
                 'para': r.grupo_fim, 'ha': round(float(r.area_ha), 0)} for r in g.itertuples()]
    out_tr = {'regiao': tr_agg(tr)}
    if 'municipio' in tr.columns:
        out_tr['municipios'] = {str(k): tr_agg(d) for k, d in tr.groupby('municipio')}
    if bioma is not None:
        out_tr['biomas'] = {str(k): tr_agg(d) for k, d in tr.groupby('bioma')}
    json.dump(out_tr, open(os.path.join(DOCS, 'agg_transicoes.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print('agg_transicoes.json gravado')
else:
    print('transições ainda não disponíveis')
print('CONCLUIDO')
