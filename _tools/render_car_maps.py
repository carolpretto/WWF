"""Mapas coropléticos por CAR (PNG):
  car_vigor_baixo.png — % da pastagem em vigor BAIXO (último ano com vigor)
  car_pasto.png       — área de pastagem por imóvel (último ano)
Somente CARs ativos."""
import io, sys, os, glob
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import numpy as np
import pandas as pd
import geopandas as gpd
import shapely
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.cm import ScalarMappable

ROOT = r'C:\Users\anaca\Desktop\WWF'
DOCS = os.path.join(ROOT, 'docs')
os.makedirs(os.path.join(DOCS, 'img'), exist_ok=True)

# --- séries (CSVs v1) ---
csvs = sorted(glob.glob(os.path.join(ROOT, 'csv_v1', 'car_soma_*.csv')))
df = pd.concat([pd.read_csv(c, dtype={'cod_imov': str}) for c in csvs], ignore_index=True)
df = df.drop_duplicates('cod_imov')
df = df[df['status'] == 'AT'].copy()
Y = 2025
df['pasto'] = df[f'p_{Y}'] / 1e4
totv = (df[f'p{Y}_v1'] + df[f'p{Y}_v2'] + df[f'p{Y}_v3']) / 1e4
df['vbaixo_pct'] = np.where(totv > 0, 100 * (df[f'p{Y}_v1'] / 1e4) / totv, np.nan)
print('CARs ativos com série:', len(df))

# --- geometria ---
sub = gpd.read_file(os.path.join(ROOT, 'CAR_Cabeceiras'), layer='CAR_Cabeceiras').drop_duplicates('cod_imovel')
sub = sub[sub.ind_status == 'AT'].to_crs(5880)
sub['area_ha'] = sub.area / 1e4
sub = sub[sub.area_ha >= 0.5]
sub = sub[sub.cod_imovel.isin(set(df.cod_imov))].copy()
sub['g'] = shapely.simplify(sub.geometry.values, 400.0)
sub = sub[~shapely.is_empty(sub.g.values)]
df = df.set_index('cod_imov')
sub['pasto'] = sub['cod_imovel'].map(df['pasto'])
sub['vbaixo_pct'] = sub['cod_imovel'].map(df['vbaixo_pct'])
print('CARs com geometria:', len(sub))

reg = gpd.read_file(os.path.join(ROOT, r'BAP_Cabeceiras_Pantanal\BAP_Cabeceiras_Pantanal.shp')).to_crs(5880)
reg_geom = shapely.simplify(reg.union_all(), 30.0)
reg_parts = reg_geom.geoms if reg_geom.geom_type == 'MultiPolygon' else [reg_geom]

def polys_of(g):
    return list(g.geoms) if g.geom_type == 'MultiPolygon' else [g]

RAMP_VIG = LinearSegmentedColormap.from_list('vigor_baixo',
    ['#fde2e3', '#fbb9bd', '#fa8e94', '#fa6970', '#d94f57', '#b23b44', '#8a2a33'])
RAMP_PASTO = LinearSegmentedColormap.from_list('azul',
    ['#cce3fd', '#9dc8f7', '#6aabf1', '#338ced', '#2370cd', '#1757ac', '#0e3d7e'])

def choropleth(values, title, fname, vmin, vmax, cbar_label, ramp, is_pct=True):
    fig, ax = plt.subplots(figsize=(9, 9), dpi=150)
    norm = Normalize(vmin=vmin, vmax=vmax)
    polys, cols = [], []
    for g, v in zip(sub['g'].values, values):
        if v is None or (isinstance(v, float) and np.isnan(v)):
            c = '#d9d9d9'
        else:
            c = ramp(norm(v))
        for p in polys_of(g):
            polys.append(np.asarray(p.exterior.coords))
            cols.append(c)
    ax.add_collection(PolyCollection(polys, facecolors=cols, edgecolors='#000000',
                                     linewidths=0.12, alpha=1.0))
    for part in reg_parts:
        rx, ry = part.exterior.xy
        ax.plot(rx, ry, color='#191919', linewidth=1.2)
    allx = np.concatenate([p[:, 0] for p in polys])
    ally = np.concatenate([p[:, 1] for p in polys])
    ax.set_xlim(allx.min() - 3000, allx.max() + 3000)
    ax.set_ylim(ally.min() - 3000, ally.max() + 3000)
    ax.set_aspect('equal'); ax.axis('off')
    ax.set_title(title, fontsize=10)
    sm = ScalarMappable(norm=norm, cmap=ramp); sm.set_array([])
    cb = fig.colorbar(sm, ax=ax, orientation='horizontal', fraction=0.04, pad=0.02)
    cb.set_label(cbar_label, fontsize=8)
    cb.ax.tick_params(labelsize=7)
    plt.tight_layout()
    plt.savefig(os.path.join(DOCS, 'img', fname), bbox_inches='tight', facecolor='#ffffff')
    plt.close()
    print('salvo:', fname)

# 1) % pasto em vigor baixo
v = sub['vbaixo_pct'].values.astype(float)
ok = ~np.isnan(v) & (sub['pasto'].values > 0)
if ok.any():
    choropleth(v, f'Pastagem em vigor baixo (% da área de pasto) — {Y}', 'car_vigor_baixo.png',
               0, 100, '% do pasto em vigor baixo', RAMP_VIG)

# 2) pasto por CAR (escala log para leitura)
p = sub['pasto'].values.astype(float)
p_ok = np.where(p > 0.5, p, np.nan)
if np.isfinite(p_ok).any():
    vmin, vmax = 1, float(np.nanpercentile(p_ok, 99))
    choropleth(p_ok, f'Área de pastagem por imóvel (ha) — {Y}', 'car_pasto.png',
               vmin, vmax, 'hectares de pastagem (escala limitada ao percentil 99)', RAMP_PASTO)
print('CONCLUIDO')
