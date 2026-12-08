"""Agrega os resultados de vigor por pixel para o site:
  - matriz 3x3 por par de anos (região/município/bioma)
  - balanço melhoria/estabilidade/redução
  - persistência (distribuição) por recorte
  - vigor exato antes da conversão por grupo/ano
Saída: docs/data/agg_vig_pixel.json
"""
import io, sys, os, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import pandas as pd
import numpy as np
import geopandas as gpd

ROOT = r'C:\Users\anaca\Desktop\WWF'
TAB = os.path.join(ROOT, 'entregas', 'tabelas')
DOCS = os.path.join(ROOT, 'docs', 'data')

# atributos territoriais
sub = gpd.read_file(os.path.join(ROOT, 'CAR_Cabeceiras'), layer='CAR_Cabeceiras').drop_duplicates('cod_imovel')
sub = sub[sub.ind_status == 'AT'][['cod_imovel', 'municipio']].rename(columns={'cod_imovel': 'cod_imov'})
bio = pd.read_csv(os.path.join(TAB, 'car_bioma.csv'), dtype={'cod_imov': str})[['cod_imov', 'bioma']]
terr = sub.merge(bio, on='cod_imov', how='left')
terr['bioma'] = terr['bioma'].fillna('Sem bioma')

tr = pd.read_csv(os.path.join(TAB, 'vigor_transicoes_por_car.csv'), dtype={'cod_imov': str})
tr = tr.merge(terr, on='cod_imov', how='left')
print('transições vigor:', tr.shape)

def mat(df):
    g = df.groupby(['ano_ini', 'ano_fim', 'vigor_ini', 'vigor_fim'])['area_ha'].sum().reset_index()
    return [{'i': int(r.ano_ini), 'f': int(r.ano_fim), 'a': int(r.vigor_ini), 'b': int(r.vigor_fim),
             'ha': round(float(r.area_ha), 1)} for r in g.itertuples()]

out = {'pares': [[int(a), int(b)] for a, b in tr[['ano_ini', 'ano_fim']].drop_duplicates().itertuples(index=False)],
       'matriz': {'regiao': mat(tr)},
       'municipios': {str(k): mat(d) for k, d in tr.groupby('municipio')},
       'biomas': {str(k): mat(d) for k, d in tr.groupby('bioma')}}

# balanço por recorte
def bal(df):
    res = {}
    for (i, f), d in df.groupby(['ano_ini', 'ano_fim']):
        mel = d[d.vigor_fim < d.vigor_ini].area_ha.sum()
        est = d[d.vigor_fim == d.vigor_ini].area_ha.sum()
        red = d[d.vigor_fim > d.vigor_ini].area_ha.sum()
        res[f'{i}'] = {'f': int(f), 'melhoria': round(float(mel), 1),
                       'estabilidade': round(float(est), 1), 'reducao': round(float(red), 1)}
    return res
out['balanco'] = {'regiao': bal(tr),
                  'municipios': {str(k): bal(d) for k, d in tr.groupby('municipio')},
                  'biomas': {str(k): bal(d) for k, d in tr.groupby('bioma')}}

# persistência (pixel)
pers = pd.read_csv(os.path.join(TAB, 'vig_persistencia_por_car.csv'), dtype={'cod_imov': str})
pers = pers.drop(columns=['municipio'], errors='ignore')
pers = pers.merge(terr, on='cod_imov', how='left')
def dist(df):
    s = df.pct_baixo.dropna()
    if len(s) == 0: return None
    fx = [('0–20%', int((s < 20).sum())), ('20–40%', int(((s >= 20) & (s < 40)).sum())),
          ('40–60%', int(((s >= 40) & (s < 60)).sum())), ('60–80%', int(((s >= 60) & (s < 80)).sum())),
          ('80–100%', int((s >= 80).sum()))]
    return {'n': int(len(s)), 'mediana': round(float(s.median()), 1),
            'p25': round(float(s.quantile(.25)), 1), 'p75': round(float(s.quantile(.75)), 1),
            'faixas': dict(fx)}
out['persistencia'] = {'regiao': dist(pers),
                       'municipios': {str(k): dist(d) for k, d in pers.groupby('municipio')},
                       'biomas': {str(k): dist(d) for k, d in pers.groupby('bioma')}}

# vigor exato antes da conversão
cv = pd.read_csv(os.path.join(TAB, 'conv_vigor_exato_por_car.csv'), dtype={'cod_imov': str})
cv = cv.merge(terr, on='cod_imov', how='left')
def cvagg(df):
    g = df.groupby(['ano', 'grupo', 'vigor_anterior'])['area_ha'].sum().reset_index()
    return [{'ano': int(r.ano), 'grupo': r.grupo, 'vigor': int(r.vigor_anterior),
             'ha': round(float(r.area_ha), 1)} for r in g.itertuples()]
out['conv_vigor'] = {'regiao': cvagg(cv),
                     'municipios': {str(k): cvagg(d) for k, d in cv.groupby('municipio')},
                     'biomas': {str(k): cvagg(d) for k, d in cv.groupby('bioma')}}

json.dump(out, open(os.path.join(DOCS, 'agg_vig_pixel.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('agg_vig_pixel.json | tamanho %.1f MB' % (os.path.getsize(os.path.join(DOCS, 'agg_vig_pixel.json')) / 1e6))
print('CONCLUIDO')
