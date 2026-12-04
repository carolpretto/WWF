"""Validação ponta a ponta: tif cov 2018-2020 (leitor próprio) vs CSVs v1."""
import io, sys, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.path.insert(0, r'C:\Users\anaca\Desktop\WWF\_tools')
import numpy as np
import pandas as pd
import geopandas as gpd
import shapely
from matplotlib.path import Path
from tiff_lzw_reader import TiffWin

TIF = r'C:\Users\anaca\Desktop\WWF\rasters_c11\cov_c11_2018_2020.tif'
X0, Y0, RES = 4339380.0, 8478810.0, 30.0

tw = TiffWin(TIF)
print('tif:', tw.H, 'x', tw.W, '| bandas', tw.B)

v1 = pd.read_csv(r'C:\Users\anaca\Desktop\WWF\v1_sample.csv', dtype={'cod_imov': str})
cods = set(v1['cod_imov'].head(800))
sub = gpd.read_file(r'C:\Users\anaca\Desktop\WWF\CAR_Cabeceiras', layer='CAR_Cabeceiras')
sub = sub.drop_duplicates('cod_imovel')
sub = sub[sub.cod_imovel.isin(cods)].copy()
sub['g'] = shapely.set_precision(sub.simplify(0.0002, preserve_topology=True).geometry.values, 0.00001)
sub = sub[shapely.is_valid(sub.g.values)]
g = gpd.GeoSeries(sub.g.values, crs=4674).to_crs(5880)
bx = g.total_bounds
c0 = max(0, int((bx[0] - X0) / RES) - 2); c1 = min(tw.W, int((bx[2] - X0) / RES) + 3)
r0 = max(0, int((Y0 - bx[3]) / RES) - 2); r1 = min(tw.H, int((Y0 - bx[1]) / RES) + 3)
print('janela:', r1 - r0, 'x', c1 - c0)
t0 = time.time()
data = tw.read(r0, r1, c0, c1)
print('leitura: %.1f s | shape %s' % (time.time() - t0, data.shape))

xs = X0 + (np.arange(c0, c1) + 0.5) * RES
ys = Y0 - (np.arange(r0, r1) + 0.5) * RES
XX, YY = np.meshgrid(xs, ys)

idx = np.zeros((r1 - r0, c1 - c0), dtype=np.int32)
t0 = time.time()
for i, geom in enumerate(g.values):
    gx0, gy0, gx1, gy1 = geom.bounds
    cc0 = max(0, int((gx0 - X0) / RES) - 1 - c0); cc1 = min(c1 - c0, int((gx1 - X0) / RES) + 2 - c0)
    rr0 = max(0, int((Y0 - gy1) / RES) - 1 - r0); rr1 = min(r1 - r0, int((Y0 - gy0) / RES) + 2 - r0)
    if cc1 <= cc0 or rr1 <= rr0:
        continue
    pts = np.column_stack([XX[rr0:rr1, cc0:cc1].ravel(), YY[rr0:rr1, cc0:cc1].ravel()])
    for poly in (geom.geoms if geom.geom_type == 'MultiPolygon' else [geom]):
        verts, codes = [], []
        for ring in [poly.exterior] + list(poly.interiors):
            xy = np.asarray(ring.coords)
            verts.append(xy)
            codes.extend([Path.MOVETO] + [Path.LINETO] * (len(xy) - 2) + [Path.CLOSEPOLY])
        inside = Path(np.vstack(verts), codes).contains_points(pts).reshape(rr1 - rr0, cc1 - cc0)
        sl = idx[rr0:rr1, cc0:cc1]
        sl[inside & (sl == 0)] = i + 1
print('rasterização: %.1f s | CARs na janela: %d' % (time.time() - t0, len(np.unique(idx)) - 1))

res = pd.DataFrame({'cod_imov': sub['cod_imovel']})
for b, year in enumerate(range(2018, 2021)):
    past = (data[:, :, b] == 15) & (idx > 0)
    res[f'p_{year}'] = np.bincount(idx[past] - 1, minlength=len(sub)) * 900.0 / 1e4

m = res.merge(v1[['cod_imov', 'p_2018', 'p_2019', 'p_2020', 'area_ha_s']], on='cod_imov', how='inner', suffixes=('_tif', '_v1'))
print('--- conferência tif local vs v1 (GEE) ---')
for y in (2018, 2019, 2020):
    a, b2 = m[f'p_{y}_tif'], m[f'p_{y}_v1'] / 1e4
    dif = (a - b2).abs()
    print(f'{y}: n={len(m)} | corr={a.corr(b2):.4f} | dif média={dif.mean():.2f} ha | mediana={dif.median():.2f} | p95={dif.quantile(.95):.1f}')
print(m[['cod_imov', 'p_2018_tif', 'p_2018_v1', 'p_2020_tif', 'p_2020_v1', 'area_ha_s']].head(8).to_string(index=False))
