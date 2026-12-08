"""Reconstrói docs/data/car_amostra.json somente com CARs ATIVOS (status AT)."""
import io, sys, os, json, glob
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import pandas as pd

ROOT = r'C:\Users\anaca\Desktop\WWF'
csvs = sorted(glob.glob(os.path.join(ROOT, 'csv_v1', 'car_soma_*.csv')))
df = pd.concat([pd.read_csv(c, dtype={'cod_imov': str}) for c in csvs], ignore_index=True)
df = df.drop_duplicates('cod_imov')
df = df[df['status'] == 'AT']
print('CARs ativos na amostra:', len(df))

years = sorted(int(c[2:]) for c in df.columns if c.startswith('p_') and c[2:].isdigit())
out = {'n_cars': int(len(df)), 'anos': {}, 'municipios': []}
for y in years:
    tot = df[f'p_{y}'].sum() / 1e4
    b = df[f'p{y}_v1'].sum() / 1e4
    m = df[f'p{y}_v2'].sum() / 1e4
    a = df[f'p{y}_v3'].sum() / 1e4
    out['anos'][str(y)] = {'pasto_ha': round(tot, 1), 'baixo_ha': round(b, 1),
                           'medio_ha': round(m, 1), 'alto_ha': round(a, 1),
                           'sem_classe_ha': round(tot - (b + m + a), 1)}

ylast = max(years)
df['_pasto'] = df[f'p_{ylast}'] / 1e4
top = df.groupby('municipio').agg(cars=('cod_imov', 'count'), pasto=('_pasto', 'sum')) \
        .sort_values('pasto', ascending=False).head(12)
for mun in top.index:
    d = df[df['municipio'] == mun]
    serie = {}
    for y in years:
        serie[str(y)] = {'pasto_ha': round(d[f'p_{y}'].sum() / 1e4, 1),
                         'baixo_ha': round(d[f'p{y}_v1'].sum() / 1e4, 1),
                         'medio_ha': round(d[f'p{y}_v2'].sum() / 1e4, 1),
                         'alto_ha': round(d[f'p{y}_v3'].sum() / 1e4, 1)}
    out['municipios'].append({'nome': str(mun), 'cars': int(top.loc[mun, 'cars']),
                              'pasto_ha': round(float(top.loc[mun, 'pasto']), 1), 'serie': serie})
out['status'] = {str(k): int(v) for k, v in df['status'].value_counts().items()}

json.dump(out, open(os.path.join(ROOT, 'docs', 'data', 'car_amostra.json'), 'w', encoding='utf-8'),
          ensure_ascii=False)
print('gravado | anos', years[0], '-', years[-1], '| municipios', len(out['municipios']))
print('pasto 2025 (ha):', out['anos']['2025']['pasto_ha'])
