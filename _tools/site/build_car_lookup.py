"""Gera base de consulta por CAR para o site:
- shards por município com série anual (pasto e vigor) e geometria simplificada (4326)
- índice cod_imov -> shard
Saída em docs/data/cars/"""
import io, sys, os, json, re, unicodedata
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import numpy as np
import pandas as pd
import geopandas as gpd
import shapely

ROOT = r'C:\Users\anaca\Desktop\WWF'
OUT = os.path.join(ROOT, 'docs', 'data', 'cars')
os.makedirs(OUT, exist_ok=True)

def slug(s):
    s = unicodedata.normalize('NFKD', str(s)).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-zA-Z0-9]+', '_', s).strip('_').lower() or 'sem_municipio'

# --- série (CSVs v1) ---
csvs = sorted(__import__('glob').glob(os.path.join(ROOT, 'csv_v1', 'car_soma_*.csv')))
df = pd.concat([pd.read_csv(c, dtype={'cod_imov': str}) for c in csvs], ignore_index=True)
df = df.drop_duplicates('cod_imov')
years = sorted(int(c[2:]) for c in df.columns if c.startswith('p_') and c[2:].isdigit())
print('CARs com série:', len(df), '| anos:', years[0], '-', years[-1])

# --- atributos e geometria (somente CARs ATIVOS) ---
sub = gpd.read_file(os.path.join(ROOT, 'CAR_Cabeceiras'), layer='CAR_Cabeceiras').drop_duplicates('cod_imovel')
sub = sub[sub.ind_status == 'AT']
sub = sub[sub.cod_imovel.isin(set(df.cod_imov))].copy()
sub = sub.to_crs(5880)
sub['_a'] = sub.area / 1e4
sub = sub[sub._a >= 0.5]
sub['g'] = shapely.simplify(sub.geometry.values, 100.0)
sub = sub[~shapely.is_empty(sub.g.values)]
g84 = gpd.GeoSeries(sub.g.values, crs=5880).to_crs(4326)
print('CARs com geometria:', len(sub))

attrs = sub[['cod_imovel', 'municipio', 'ind_status', 'ind_tipo']].copy()
attrs['cod'] = attrs['cod_imovel']
attr_map = {r.cod: r for r in attrs.itertuples()}
geom_map = dict(zip(sub.cod_imovel.values, g84.values))

df = df[df.cod_imov.isin(attr_map.keys())]

shards = {}
index = {}
for _, r in df.iterrows():
    cod = r['cod_imov']
    a = attr_map[cod]
    mun = a.municipio if isinstance(a.municipio, str) else 'Sem município'
    key = slug(mun)
    g = geom_map.get(cod)
    coords = []
    if g is not None:
        parts = g.geoms if g.geom_type == 'MultiPolygon' else [g]
        best = max(parts, key=lambda p: p.area)
        coords = [[round(x, 5), round(y, 5)] for x, y in best.exterior.coords]
    pasto = [round(float(r[f'p_{y}']) / 1e4, 1) for y in years]
    b = [round(float(r[f'p{y}_v1']) / 1e4, 1) for y in years]
    m = [round(float(r[f'p{y}_v2']) / 1e4, 1) for y in years]
    al = [round(float(r[f'p{y}_v3']) / 1e4, 1) for y in years]
    entry = {'cod': cod, 'municipio': mun, 'status': a.ind_status, 'tipo': a.ind_tipo,
             'area_ha': round(float(r.get('area_ha_s', 0)), 1),
             'p': pasto, 'v1': b, 'v2': m, 'v3': al, 'g': coords}
    shards.setdefault(key, []).append(entry)
    index[cod] = key

years_meta = {'anos': years}
for key, items in shards.items():
    with open(os.path.join(OUT, key + '.json'), 'w', encoding='utf-8') as f:
        json.dump({'anos': years, 'cars': items}, f, separators=(',', ':'), ensure_ascii=False)
print('shards:', len(shards))

with open(os.path.join(OUT, 'index.json'), 'w', encoding='utf-8') as f:
    json.dump({'anos': years, 'mapa': index}, f, separators=(',', ':'))
print('índice:', len(index), 'CARs')
tot = sum(os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT))
print('tamanho total: %.1f MB' % (tot / 1e6))
