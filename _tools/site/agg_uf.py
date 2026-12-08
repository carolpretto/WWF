"""Agregações por UF (CARs ativos): vigor por ano, composição por grupo e ganho/perda.
Saída: docs/data/agg_uf.json"""
import io, sys, os, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import pandas as pd

ROOT = r'C:\Users\anaca\Desktop\WWF'
TAB = os.path.join(ROOT, 'entregas', 'tabelas')
DL = os.path.join(ROOT, 'docs', 'downloads')
DOCS = os.path.join(ROOT, 'docs', 'data')
GRUPOS = ['pastagem', 'soja', 'outras_culturas', 'silvicultura', 'mosaico',
          'vegetacao_nativa', 'demais', 'nao_obs']
ANOS = list(range(1985, 2026)); VANOS = list(range(2000, 2026))

v = pd.read_csv(os.path.join(DL, 'planilha_vigor.csv'), dtype={'cod_imov': str})

# vigor por UF
out = {'ufs': {}}
for uf, g in v.groupby('uf'):
    serie = {}
    for y in VANOS:
        serie[str(y)] = {'pasto_ha': round(float(g[f'pasto_{y}'].sum()), 1),
                         'baixo_ha': round(float(g[f'vigor_baixo_{y}'].sum()), 1),
                         'medio_ha': round(float(g[f'vigor_medio_{y}'].sum()), 1),
                         'alto_ha': round(float(g[f'vigor_alto_{y}'].sum()), 1)}
    out['ufs'][uf] = {'n_cars': int(len(g)), 'serie': serie}

# composição por UF
comp = pd.read_csv(os.path.join(TAB, 'composicao_uso_por_car.csv'), dtype={'cod_imov': str})
comp = comp.drop(columns=['uf'], errors='ignore').merge(v[['cod_imov', 'uf']], on='cod_imov', how='left')
for uf, g in comp.groupby('uf'):
    compo = {}
    for grp in GRUPOS:
        cols = [f'{grp}_{y}' for y in ANOS if f'{grp}_{y}' in g.columns]
        compo[grp] = [round(float(g[c].sum()), 0) for c in cols]
    out['ufs'].setdefault(uf, {})['composicao'] = compo

# ganho/perda por UF
area = pd.read_csv(os.path.join(TAB, 'area_pastagem_por_car.csv'), dtype={'cod_imov': str}).drop(columns=['uf'], errors='ignore')
area = area.merge(v[['cod_imov', 'uf']], on='cod_imov', how='left')
ycols = [str(y) for y in ANOS]
for uf, g in area.groupby('uf'):
    gp = {}
    for met in ('ganho', 'perda'):
        d = g[g.metrica == met]
        gp[met] = {y: round(float(d[y].sum()), 1) for y in ycols}
    out['ufs'].setdefault(uf, {})['ganho_perda'] = gp
out['anos'] = ANOS
json.dump(out, open(os.path.join(DOCS, 'agg_uf.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('agg_uf.json | UFs:', len(out['ufs']), '| %.1f MB' % (os.path.getsize(os.path.join(DOCS, 'agg_uf.json')) / 1e6))
