"""Gera os dados agregados para o site (docs/):
A) série regional 1985-2020 por grupo E por classe original (tifs cov_c11_*.tif)
B) amostra de CARs (CSVs v1): série anual total e por município (top 12)
C) mapa PNG dos CARs por status + contorno da paisagem
Saídas em docs/data/*.json e docs/img/*.png
"""
import io, sys, os, json, glob
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.path.insert(0, r'C:\Users\anaca\Desktop\WWF\_tools')
import numpy as np
import pandas as pd
import geopandas as gpd
import shapely
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from tiff_lzw_reader import TiffWin

ROOT = r'C:\Users\anaca\Desktop\WWF'
DOCS = os.path.join(ROOT, 'docs')
os.makedirs(os.path.join(DOCS, 'data'), exist_ok=True)
os.makedirs(os.path.join(DOCS, 'img'), exist_ok=True)

X0, Y0, RES = 4339380.0, 8478810.0, 30.0

reg = gpd.read_file(os.path.join(ROOT, r'BAP_Cabeceiras_Pantanal\BAP_Cabeceiras_Pantanal.shp')).to_crs(5880)
reg_geom = shapely.simplify(reg.union_all(), 30.0)
reg_bounds = reg_geom.bounds

GROUPS = {
    'pastagem': {15},
    'natural': {1, 3, 4, 5, 6, 7, 10, 11, 12, 49, 50, 77, 84},
    'agricultura': {20, 35, 39, 40, 41, 46, 47, 48, 62},
    'silvicultura': {9},
    'mosaico': {21},
    'outros': {23, 24, 25, 26, 29, 30, 31, 32, 33, 75, 91},
}
CODES = {15: 'Pastagem', 3: 'Formação Florestal', 4: 'Formação Savânica', 5: 'Mangue',
         6: 'Floresta Alagável', 7: 'Savana Alagada', 11: 'Campo Alagado e Área Pantanosa',
         12: 'Formação Campestre', 21: 'Mosaico de Usos', 9: 'Silvicultura', 20: 'Cana-de-açúcar',
         35: 'Dendê', 39: 'Soja', 40: 'Arroz', 41: 'Outras Lavouras Temporárias', 46: 'Café',
         47: 'Citrus', 48: 'Outras Lavouras Perenes', 62: 'Algodão', 24: 'Área Urbanizada',
         25: 'Outras Áreas Não Vegetadas', 26: 'Corpo D\'Água', 29: 'Afloramento Rochoso',
         30: 'Mineração', 31: 'Aquicultura', 33: 'Rio, Lago e Oceano'}

# ---------- A) série regional ----------
tifs = sorted(glob.glob(os.path.join(ROOT, 'rasters_c11', 'cov_c11_*.tif')))
print('tifs de cobertura locais:', len(tifs))
regional = {}
mask_npz = np.load(os.path.join(ROOT, 'rasters_c11', '_region_mask.npz'))
packed = mask_npz['packed']
R0, R1 = int(mask_npz['r0']), int(mask_npz['r1'])
C0, C1 = int(mask_npz['c0']), int(mask_npz['c1'])
MASK_W = int(mask_npz['width'])
print('janela da região:', R1 - R0, 'x', C1 - C0)

def mask_strip(i0, i1):
    return np.unpackbits(packed[i0:i1], axis=1)[:, :MASK_W].astype(bool)

if tifs:
    for tif in tifs:
        tw = TiffWin(tif)
        base = os.path.basename(tif).replace('cov_c11_', '').replace('.tif', '').split('_')
        years = list(range(int(base[0]), int(base[1]) + 1))
        acc = {y: {'grupos': {k: 0.0 for k in GROUPS},
                   'classes': {str(c): 0.0 for c in CODES}} for y in years}
        si = 0
        for rs in range(R0, R1, 512):
            re_ = min(R1, rs + 512)
            data = tw.read(rs, re_, C0, C1)
            m = mask_strip(si, si + (re_ - rs))
            si += (re_ - rs)
            for b, year in enumerate(years):
                vals = data[:, :, b][m]
                if vals.size == 0:
                    continue
                u, c = np.unique(vals, return_counts=True)
                cnt = dict(zip(u.tolist(), c.tolist()))
                for gname, gcodes in GROUPS.items():
                    acc[year]['grupos'][gname] += sum(cnt.get(x, 0) for x in gcodes) * 0.09
                for code in CODES:
                    acc[year]['classes'][str(code)] += cnt.get(code, 0) * 0.09
        tw.close()
        for year in years:
            regional[year] = {'grupos': {k: round(v, 1) for k, v in acc[year]['grupos'].items()},
                              'classes': {k: round(v, 1) for k, v in acc[year]['classes'].items()}}
        print('processado:', os.path.basename(tif), '| anos:', years, flush=True)

with open(os.path.join(DOCS, 'data', 'regional_serie.json'), 'w', encoding='utf-8') as f:
    json.dump({'classes_nomes': {str(k): v for k, v in CODES.items()}, 'anos': regional}, f, ensure_ascii=False)

# ---------- B) amostra de CARs ----------
csvs = sorted(glob.glob(os.path.join(ROOT, 'csv_v1', 'car_soma_*.csv')))
print('CSVs v1 locais:', len(csvs))
sample = {}
if csvs:
    frames = [pd.read_csv(c, dtype={'cod_imov': str}) for c in csvs]
    df = pd.concat(frames, ignore_index=True).drop_duplicates('cod_imov')
    print('CARs na amostra:', len(df))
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
            serie[str(y)] = {
                'pasto_ha': round(d[f'p_{y}'].sum() / 1e4, 1),
                'baixo_ha': round(d[f'p{y}_v1'].sum() / 1e4, 1),
                'medio_ha': round(d[f'p{y}_v2'].sum() / 1e4, 1),
                'alto_ha': round(d[f'p{y}_v3'].sum() / 1e4, 1)}
        out['municipios'].append({'nome': str(mun), 'cars': int(top.loc[mun, 'cars']),
                                  'pasto_ha': round(float(top.loc[mun, 'pasto']), 1),
                                  'serie': serie})
    out['status'] = {str(k): int(v) for k, v in df['status'].value_counts().items()} if 'status' in df else {}
    sample = out
    with open(os.path.join(DOCS, 'data', 'car_amostra.json'), 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False)
    print('série da amostra:', min(years), '-', max(years), '| municípios:', len(out['municipios']))

# ---------- C) mapa ----------
sub = gpd.read_file(os.path.join(ROOT, 'CAR_Cabeceiras'), layer='CAR_Cabeceiras').drop_duplicates('cod_imovel')
sub = sub.to_crs(5880)
sub['g'] = shapely.simplify(sub.geometry.values, 500.0)
sub = sub[~shapely.is_empty(sub.g.values)]
cols = {'AT': '#0aac23', 'SU': '#fbb315', 'CA': '#dc3c3d', 'PE': '#f18a59'}
cont = sub['ind_status'].fillna('').value_counts().to_dict()
fig, ax = plt.subplots(figsize=(9, 9), dpi=150)
polys, colors = [], []
for g, s in zip(sub['g'].values, sub['ind_status'].fillna('').values):
    c = cols.get(s, '#c2c2c2')
    for p in (g.geoms if g.geom_type == 'MultiPolygon' else [g]):
        polys.append(np.asarray(p.exterior.coords))
        colors.append(c)
ax.add_collection(PolyCollection(polys, facecolors=colors, edgecolors='none', alpha=0.55))
rx, ry = reg_geom.exterior.xy
ax.plot(rx, ry, color='#191919', linewidth=1.2)
ax.set_aspect('equal'); ax.axis('off')
handles = [plt.Rectangle((0, 0), 1, 1, color=cols[k]) for k in ('AT', 'SU', 'CA', 'PE')]
ax.legend(handles,
          [f'Ativo ({cont.get("AT",0):,})'.replace(',', '.'),
           f'Suspenso ({cont.get("SU",0):,})'.replace(',', '.'),
           f'Cancelado ({cont.get("CA",0):,})'.replace(',', '.'),
           f'Pendente ({cont.get("PE",0):,})'.replace(',', '.')],
          loc='lower right', frameon=False, fontsize=8, title='Status do CAR', title_fontsize=8)
ax.set_title('Imóveis rurais (CAR) na paisagem das Cabeceiras do Pantanal — MT/MS', fontsize=10)
plt.tight_layout()
plt.savefig(os.path.join(DOCS, 'img', 'mapa_cars.png'), bbox_inches='tight', facecolor='#ffffff')
plt.close()
print('mapa salvo')

reg_area_ha = float(gpd.GeoSeries([reg_geom], crs=5880).area.iloc[0] / 1e4)
kpis = {'regiao_ha': round(reg_area_ha, 0), 'n_cars': int(len(sub)), 'n_amostra': int(sample.get('n_cars', 0))}
with open(os.path.join(DOCS, 'data', 'kpis.json'), 'w', encoding='utf-8') as f:
    json.dump(kpis, f, ensure_ascii=False)
print('KPIs:', kpis)
print('CONCLUIDO')
