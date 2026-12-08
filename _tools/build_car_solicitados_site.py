"""Incorpora os 276 CARs solicitados (lista LAPIG) à consulta por CAR do site:
  - docs/data/cars/car_solicitados.json  (série 1985-2025 + geometria)
  - docs/data/cars/extras/car_solicitados.json (comp, tr, conv, pers, bboxes)
  - docs/data/cars/index.json: mapa cod -> shard
"""
import io, sys, os, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import numpy as np
import pandas as pd
import geopandas as gpd
import shapely

ROOT = r'C:\Users\anaca\Desktop\WWF'
CARS = os.path.join(ROOT, 'docs', 'data', 'cars')
OUT = os.path.join(CARS, 'extras')
XL = os.path.join(ROOT, 'entregas', 'car_faltantes_LAPIG.xlsx')
SHARD = 'car_solicitados'
COD_DIA = 'MT-5103502-BA7772371F76447FB987114F652E9D75'

GRUPOS = ['pastagem', 'soja', 'outras_culturas', 'silvicultura', 'mosaico',
          'vegetacao_nativa', 'demais', 'nao_obs']
ANCH = [1985, 2000, 2010, 2015, 2020, 2025]
PAIRS = [(1985, 2025), (2000, 2025), (2020, 2025)]
ANOS = list(range(1985, 2026))
VIG_YEARS = [2000, 2001, 2002] + list(range(2019, 2026))

main = pd.read_excel(XL, 'faltantes', dtype={'cod_imov': str})
uso = pd.read_excel(XL, 'uso_grupos', dtype={'cod_imov': str})
conv = pd.read_excel(XL, 'conversoes', dtype={'cod_imov': str})
tr = pd.read_excel(XL, 'transicoes', dtype={'cod_imov': str})
print('main', main.shape, 'uso', uso.shape, 'conv', conv.shape, 'tr', tr.shape)

uso_i = uso.set_index('cod_imov')
conv_g = conv.groupby(['cod_imov', 'destino'])['ha'].sum()

# geometria
cars = gpd.read_file(os.path.join(ROOT, 'CAR_Cabeceiras'), layer='CAR_Cabeceiras').drop_duplicates('cod_imovel')
cars['cod_imovel'] = cars['cod_imovel'].astype(str).str.upper()
geo = cars[cars.cod_imovel.isin(set(main.cod_imov))][['cod_imovel', 'geometry']].to_crs(5880)
d = gpd.read_file(os.path.join(ROOT, 'CAR_MT', 'AREA_IMOVEL_1.shp'))
dia = d[d.cod_imovel.astype(str).str.upper() == COD_DIA][['cod_imovel', 'geometry']].to_crs(5880)
geo = pd.concat([geo, dia], ignore_index=True)
geo['cod_imovel'] = geo.cod_imovel.astype(str).str.upper()
geo = gpd.GeoDataFrame(geo, geometry='geometry', crs=5880).drop_duplicates('cod_imovel')
geo['g'] = shapely.simplify(geo.geometry.values, 100.0)
g84 = gpd.GeoSeries(geo.g.values, crs=5880).to_crs(4326)
geom_map = dict(zip(geo.cod_imovel.values, g84.values))
bounds = {r.cod_imovel: r.geometry.bounds for r in geo.itertuples()}

X0, Y0, RES = 4339380.0, 8478810.0, 30.0
R0, C0 = 1487, 1371

def px_bbox(b, stride, WMAX, HMAX):
    x0, y0, x1, y1 = b
    px0 = ((x0 - X0) / RES - C0) / stride
    px1 = ((x1 - X0) / RES - C0) / stride
    py0 = ((Y0 - y1) / RES - R0) / stride
    py1 = ((Y0 - y0) / RES - R0) / stride
    return [max(0, int(px0)), max(0, int(py0)),
            min(WMAX, int(np.ceil(px1))), min(HMAX, int(np.ceil(py1)))]

def num(x):
    try:
        v = float(x)
        return None if np.isnan(v) else round(v, 1)
    except Exception:
        return None

cars_out, extras = [], {}
for r in main.itertuples():
    cod = r.cod_imov
    if cod not in uso_i.index:
        continue
    u = uso_i.loc[cod]
    p = [num(u.get(f'pastagem_{y}', 0)) or 0.0 for y in ANOS]
    v1 = [num(getattr(r, f'vigor_baixo_{y}')) if y in VIG_YEARS else None for y in ANOS]
    v2 = [num(getattr(r, f'vigor_medio_{y}')) if y in VIG_YEARS else None for y in ANOS]
    v3 = [num(getattr(r, f'vigor_alto_{y}')) if y in VIG_YEARS else None for y in ANOS]

    g = geom_map.get(cod)
    coords = []
    if g is not None:
        parts = g.geoms if g.geom_type == 'MultiPolygon' else [g]
        best = max(parts, key=lambda pp: pp.area)
        coords = [[round(x, 5), round(y, 5)] for x, y in best.exterior.coords]

    cars_out.append({'cod': cod, 'municipio': str(r.municipio), 'status': str(r.status),
                     'tipo': None if pd.isna(r.tipo) else str(r.tipo),
                     'area_ha': num(r.area_ha), 'p': p, 'v1': v1, 'v2': v2, 'v3': v3, 'g': coords})

    comp = {gk: [int(round(float(u.get(f'{gk}_{y}', 0) or 0))) for y in ANCH] for gk in GRUPOS}
    trs = tr[tr.cod_imov == cod]
    flows = []
    for (i, f) in PAIRS:
        sub = trs[(trs.ano_ini == i) & (trs.ano_fim == f)].sort_values('ha', ascending=False).head(5)
        for x in sub.itertuples():
            flows.append({'i': int(i), 'f': int(f), 'de': x.de, 'para': x.para, 'ha': int(round(x.ha))})
    cvd = {}
    if cod in conv_g.index.get_level_values(0):
        for gk, v in conv_g.loc[cod].items():
            if v >= 1:
                cvd[gk] = int(round(v))
    e = {'comp': comp, 'tr': flows, 'conv': cvd}
    if pd.notna(r.pers_baixo_2019_2025_pct):
        e['pers'] = round(float(r.pers_baixo_2019_2025_pct), 1)
    b = bounds.get(cod)
    if b:
        e['ub'] = px_bbox(b, 24, 986, 1256)
        e['ub8'] = px_bbox(b, 8, 2959, 3768)
        e['ub6'] = px_bbox(b, 6, 3944, 5024)
        e['vb'] = px_bbox(b, 8, 2959, 3768)
        e['vb6'] = px_bbox(b, 6, 3944, 5024)
    extras[cod] = e

with open(os.path.join(CARS, SHARD + '.json'), 'w', encoding='utf-8') as f:
    json.dump({'anos': ANOS, 'cars': cars_out}, f, separators=(',', ':'), ensure_ascii=False)
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, SHARD + '.json'), 'w', encoding='utf-8') as f:
    json.dump(extras, f, separators=(',', ':'), ensure_ascii=False)

# índice
idx_path = os.path.join(CARS, 'index.json')
idx = json.load(open(idx_path, encoding='utf-8'))
for c in cars_out:
    idx['mapa'][c['cod']] = SHARD
json.dump(idx, open(idx_path, 'w', encoding='utf-8'), separators=(',', ':'), ensure_ascii=False)

print('cars no shard:', len(cars_out), '| extras:', len(extras))
for f in (os.path.join(CARS, SHARD + '.json'), os.path.join(OUT, SHARD + '.json')):
    print(' ', os.path.basename(f), '%.2f MB' % (os.path.getsize(f) / 1e6))
