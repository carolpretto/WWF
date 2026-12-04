"""Repartição da paisagem e dos CARs ativos por bioma (IBGE 1:250.000)."""
import io, sys, os, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import geopandas as gpd
import shapely
import pandas as pd
import numpy as np

ROOT = r'C:\Users\anaca\Desktop\WWF'
DOCS = os.path.join(ROOT, 'docs')
OUT = os.path.join(ROOT, 'entregas', 'tabelas')
os.makedirs(OUT, exist_ok=True)
os.makedirs(os.path.join(DOCS, 'data'), exist_ok=True)

bio = gpd.read_file(os.path.join(ROOT, r'_refs\Biomas250\lm_bioma_250.shp')).to_crs(5880)
bio['geometry'] = bio.geometry.buffer(0)
bio = bio[~bio.geometry.is_empty]

reg = gpd.read_file(os.path.join(ROOT, r'BAP_Cabeceiras_Pantanal\BAP_Cabeceiras_Pantanal.shp')).to_crs(5880)
reg_geom = reg.union_all().buffer(0)

# --- paisagem por bioma ---
rows = []
for _, r in bio.iterrows():
    inter = reg_geom.intersection(r.geometry)
    ha = inter.area / 1e4
    if ha > 0:
        rows.append({'bioma': r['Bioma'], 'area_ha': round(ha, 0)})
tot = sum(x['area_ha'] for x in rows)
for x in rows:
    x['pct'] = round(100 * x['area_ha'] / tot, 1)
print('paisagem por bioma:', rows)

# --- CARs por bioma (interseção majoritária) ---
sub = gpd.read_file(os.path.join(ROOT, 'CAR_Cabeceiras'), layer='CAR_Cabeceiras').drop_duplicates('cod_imovel')
sub = sub[sub.ind_status == 'AT'].to_crs(5880)
sub['area_ha'] = sub.area / 1e4
sub = sub[sub.area_ha >= 0.5].reset_index(drop=True)
sub['geometry'] = shapely.simplify(sub.geometry.values, 30.0)
tree = shapely.STRtree(bio.geometry.values)
bioma_car = np.full(len(sub), '', dtype=object)
area_bioma = np.zeros((len(sub), len(bio)), dtype=float)
for i, g in enumerate(sub.geometry.values):
    cands = tree.query(g)
    best, best_a = '', 0.0
    for ci in cands:
        a = g.intersection(bio.geometry.values[ci]).area
        area_bioma[i, ci] = a
        if a > best_a:
            best_a, best = a, bio['Bioma'].values[ci]
    bioma_car[i] = best
sub['bioma'] = bioma_car

car_tab = sub[['cod_imovel', 'municipio', 'bioma', 'area_ha']].rename(columns={'cod_imovel': 'cod_imov'})
car_tab.to_csv(os.path.join(OUT, 'car_bioma.csv'), index=False)

cars_por_bioma = []
for bname in bio['Bioma'].values:
    d = sub[sub.bioma == bname]
    if len(d):
        cars_por_bioma.append({'bioma': bname, 'cars': int(len(d)), 'area_ha': round(float(d.area_ha.sum()), 0)})
print('CARs por bioma:', cars_por_bioma)

splits = [{'bioma': bio['Bioma'].values[ci],
           'car_area_ha': round(float(area_bioma[:, ci].sum() / 1e4), 0)}
          for ci in range(len(bio)) if area_bioma[:, ci].sum() > 0]

json.dump({'paisagem': rows, 'cars': cars_por_bioma, 'car_area_split': splits},
          open(os.path.join(DOCS, 'data', 'biomas.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('gravado docs/data/biomas.json')
