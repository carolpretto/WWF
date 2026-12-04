"""Estatísticas complementares para a página:
  agg_conversoes.json   — conversões de pasto por grupo de destino, ano, município/bioma
  agg_conv_vigor.json   — vigor estimado no ano anterior às conversões (aprox. por composição do CAR)
  agg_persistencia.json — persistência de baixo vigor por CAR (série 2000-2025), agregada
"""
import io, sys, os, json, glob
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import pandas as pd
import numpy as np

ROOT = r'C:\Users\anaca\Desktop\WWF'
TAB = os.path.join(ROOT, 'entregas', 'tabelas')
DOCS = os.path.join(ROOT, 'docs', 'data')

bio = pd.read_csv(os.path.join(TAB, 'car_bioma.csv'), dtype={'cod_imov': str})[['cod_imov', 'bioma']]
bio['bioma'] = bio['bioma'].fillna('Sem bioma')

# ---------- conversões por grupo ----------
conv = pd.read_csv(os.path.join(TAB, 'conversao_destino_por_car.csv'), dtype={'cod_imov': str})
mun = conv[['cod_imov', 'municipio']].drop_duplicates('cod_imov')
conv = conv.drop(columns=[c for c in ('municipio', 'uf') if c in conv.columns])
conv = conv.merge(mun, on='cod_imov', how='left').merge(bio, on='cod_imov', how='left')
ycols = [c for c in conv.columns if c.isdigit()]
print('conversões:', conv.shape)

def agg_conv(df):
    g = df.groupby('grupo')[ycols].sum()
    return {grp: {y: round(float(row[y]), 1) for y in ycols if row[y] > 0}
            for grp, row in g.iterrows()}

out = {'anos': [int(y) for y in ycols],
       'regiao': agg_conv(conv),
       'municipios': {str(k): agg_conv(d) for k, d in conv.groupby('municipio')},
       'biomas': {str(k): agg_conv(d) for k, d in conv.groupby('bioma')}}
json.dump(out, open(os.path.join(DOCS, 'agg_conversoes.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('agg_conversoes.json | municípios:', len(out['municipios']))

# ---------- vigor estimado antes da conversão (aprox.) ----------
csvs = sorted(glob.glob(os.path.join(ROOT, 'csv_v1', 'car_soma_*.csv')))
vg = pd.concat([pd.read_csv(c, dtype={'cod_imov': str}) for c in csvs], ignore_index=True)
vg = vg.drop_duplicates('cod_imov')
vg = vg[vg['status'] == 'AT']
anos = sorted(int(c[2:]) for c in vg.columns if c.startswith('p_') and c[2:].isdigit())

# shares de vigor do CAR no ano anterior
shares = {}
for a in anos:
    b = vg[f'p{a}_v1'] / 1e4; m = vg[f'p{a}_v2'] / 1e4; al = vg[f'p{a}_v3'] / 1e4
    tot = (b + m + al).replace(0, np.nan)
    shares[a] = pd.DataFrame({'cod_imov': vg.cod_imov, 'b': b/tot, 'm': m/tot, 'a': al/tot}).set_index('cod_imov')

crops = conv[conv.grupo.isin(['soja', 'outras_culturas'])]
rows = []
for y in ycols:
    yi = int(y)
    if yi - 1 not in shares:
        continue
    d = crops[['cod_imov', 'municipio', 'bioma', y]].rename(columns={y: 'ha'})
    d = d[d.ha > 0].join(shares[yi - 1], on='cod_imov')
    d['low'] = d.ha * d.b.fillna(0); d['mid'] = d.ha * d.m.fillna(0); d['high'] = d.ha * d.a.fillna(0)
    for key, grp in [('regiao', None)] + [(f'mun:{k}', v) for k, v in d.groupby('municipio')] + \
                     [(f'bio:{k}', v) for k, v in d.groupby('bioma')]:
        if grp is None: grp = d
        if len(grp) == 0: continue
        rows.append({'recorte': key, 'ano': yi,
                     'baixo_ha': round(grp.low.sum(), 1), 'medio_ha': round(grp.mid.sum(), 1),
                     'alto_ha': round(grp.high.sum(), 1)})
cvj = pd.DataFrame(rows)
out2 = {'nota': 'estimativa: área convertida para culturas × composição de vigor do CAR no ano anterior',
        'dados': cvj.to_dict(orient='records')}
json.dump(out2, open(os.path.join(DOCS, 'agg_conv_vigor.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('agg_conv_vigor.json | registros:', len(cvj))

# ---------- persistência de baixo vigor por CAR ----------
vgB = vg[['cod_imov', 'municipio'] + [f'p{a}_v1' for a in anos] + [f'p{a}_v2' for a in anos] + [f'p{a}_v3' for a in anos]].copy()
vgB = vgB.merge(bio, on='cod_imov', how='left')
vgB['bioma'] = vgB['bioma'].fillna('Sem bioma')
low = vgB[[f'p{a}_v1' for a in anos]].sum(axis=1) / 1e4
valid = (vgB[[f'p{a}_v1' for a in anos]].sum(axis=1)
         + vgB[[f'p{a}_v2' for a in anos]].sum(axis=1)
         + vgB[[f'p{a}_v3' for a in anos]].sum(axis=1)) / 1e4
vgB['low_share'] = np.where(valid > 0, 100 * low / valid, np.nan)

# distribuição por faixas
def dist(df):
    s = df.low_share.dropna()
    if len(s) == 0:
        return None
    faixas = [('0–20%', (s < 20).sum()), ('20–40%', ((s >= 20) & (s < 40)).sum()),
              ('40–60%', ((s >= 40) & (s < 60)).sum()), ('60–80%', ((s >= 60) & (s < 80)).sum()),
              ('80–100%', (s >= 80).sum())]
    return {'n_cars': int(len(s)), 'mediana': round(float(s.median()), 1),
            'p25': round(float(s.quantile(.25)), 1), 'p75': round(float(s.quantile(.75)), 1),
            'faixas': {k: int(v) for k, v in faixas}}

out3 = {'nota': 'percentual da área de pasto com baixo vigor somada na série 2000-2025',
        'regiao': dist(vgB),
        'municipios': {str(k): dist(d) for k, d in vgB.groupby('municipio')},
        'biomas': {str(k): dist(d) for k, d in vgB.groupby('bioma')}}
json.dump(out3, open(os.path.join(DOCS, 'agg_persistencia.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('agg_persistencia.json | regiões:', out3['regiao'])
print('CONCLUIDO')
