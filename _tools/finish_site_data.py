"""Conclui o que faltou no build (mapa PNG + KPIs), sem reprocessar os tifs."""
import io, sys, os, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import numpy as np
import geopandas as gpd
import shapely
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection

ROOT = r'C:\Users\anaca\Desktop\WWF'
DOCS = os.path.join(ROOT, 'docs')
os.makedirs(os.path.join(DOCS, 'img'), exist_ok=True)

reg = gpd.read_file(os.path.join(ROOT, r'BAP_Cabeceiras_Pantanal\BAP_Cabeceiras_Pantanal.shp')).to_crs(5880)
reg_geom = shapely.simplify(reg.union_all(), 30.0)
reg_parts = reg_geom.geoms if reg_geom.geom_type == 'MultiPolygon' else [reg_geom]

sub = gpd.read_file(os.path.join(ROOT, 'CAR_Cabeceiras'), layer='CAR_Cabeceiras').drop_duplicates('cod_imovel')
sub = sub[sub.ind_status == 'AT']          # somente CARs ativos
sub = sub.to_crs(5880)
sub['area_ha'] = sub.area / 1e4
sub = sub[sub.area_ha >= 0.5]              # descarta geometrias-lasca
sub['g'] = shapely.simplify(sub.geometry.values, 500.0)
sub = sub[~shapely.is_empty(sub.g.values)]
cols = {'AT': '#257de0'}
cont = sub['ind_status'].fillna('').value_counts().to_dict()

fig, ax = plt.subplots(figsize=(9, 9), dpi=150)
polys, colors = [], []
for g, s in zip(sub['g'].values, sub['ind_status'].fillna('').values):
    c = cols.get(s, '#c2c2c2')
    for p in (g.geoms if g.geom_type == 'MultiPolygon' else [g]):
        polys.append(np.asarray(p.exterior.coords))
        colors.append(c)
ax.add_collection(PolyCollection(polys, facecolors=colors, edgecolors='none', alpha=0.45))
for part in reg_parts:
    rx, ry = part.exterior.xy
    ax.plot(rx, ry, color='#191919', linewidth=1.2)
ax.set_aspect('equal'); ax.axis('off')
ax.set_title(f'Imóveis rurais ativos (CAR status AT) na paisagem das Cabeceiras — {len(sub):,} imóveis'.replace(',', '.'),
             fontsize=10)
plt.tight_layout()
plt.savefig(os.path.join(DOCS, 'img', 'mapa_cars.png'), bbox_inches='tight', facecolor='#ffffff')
plt.close()
print('mapa salvo')

# KPIs — apenas CARs ativos
import glob, pandas as pd
n_amostra = 0
csvs = sorted(glob.glob(os.path.join(ROOT, 'csv_v1', 'car_soma_*.csv')))
if csvs:
    dfs = [pd.read_csv(c, dtype={'cod_imov': str}, usecols=['cod_imov', 'status']) for c in csvs]
    d = pd.concat(dfs, ignore_index=True).drop_duplicates('cod_imov')
    n_amostra = int((d['status'] == 'AT').sum())
reg_area_ha = float(gpd.GeoSeries([reg_geom], crs=5880).area.iloc[0] / 1e4)
kpis = {'regiao_ha': round(reg_area_ha, 0), 'n_cars': int(len(sub)), 'n_amostra': n_amostra}
json.dump(kpis, open(os.path.join(DOCS, 'data', 'kpis.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('KPIs:', kpis)
print('CONCLUIDO')
