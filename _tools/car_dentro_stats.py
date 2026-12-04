"""Estatísticas da PORÇÃO DENTRO das cabeceiras para os imóveis parciais:
  area integral x area dentro x %, + pastagem e vigor (anos disponíveis) dentro.
Saída: entregas/tabelas/car_porcao_dentro.csv
"""
import io, sys, os, time, glob
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.path.insert(0, r'C:\Users\anaca\Desktop\WWF\_tools')
import numpy as np
import pandas as pd
import geopandas as gpd
import shapely
from matplotlib.path import Path
from tiff_lzw_reader import TiffWin

ROOT = r'C:\Users\anaca\Desktop\WWF'
RAST = os.path.join(ROOT, 'rasters_c11')
OUT = os.path.join(ROOT, 'entregas', 'tabelas')
X0, Y0, RES = 4339380.0, 8478810.0, 30.0
PAST = 15

reg = gpd.read_file(os.path.join(ROOT, r'BAP_Cabeceiras_Pantanal\BAP_Cabeceiras_Pantanal.shp')).to_crs(5880)
reg_geom = reg.union_all().buffer(0)

sub = gpd.read_file(os.path.join(ROOT, 'CAR_Cabeceiras'), layer='CAR_Cabeceiras').drop_duplicates('cod_imovel')
sub = sub[sub.ind_status == 'AT'].to_crs(5880)
sub['area_full'] = sub.area / 1e4
sub = sub[sub.area_full >= 0.5].reset_index(drop=True)
sub['area_dentro'] = gpd.GeoSeries(sub.geometry.values, crs=5880).intersection(reg_geom).area / 1e4
part = sub[(sub.area_full - sub.area_dentro) > 1.0].reset_index(drop=True)
part['g'] = shapely.set_precision(shapely.intersection(part.geometry.values, reg_geom), 1.0)
part = part[shapely.is_valid(part.g.values)].reset_index(drop=True)
n = len(part)
print('imóveis parciais:', n)

gx = part.g.values
bx = shapely.bounds(gx)
tree = shapely.STRtree(gx)

mask_npz = np.load(os.path.join(RAST, '_region_mask.npz'))
R0, R1 = int(mask_npz['r0']), int(mask_npz['r1'])
C0, C1 = int(mask_npz['c0']), int(mask_npz['c1'])
W = C1 - C0

YEARS = list(range(1985, 2026))
YI = {y: i for i, y in enumerate(YEARS)}
pasto = np.zeros((n, len(YEARS)), dtype=np.int64)

vig_years = []
vig_tifs = []
for f in sorted(glob.glob(os.path.join(RAST, 'vig_c11_*.tif'))):
    base = os.path.basename(f).replace('vig_c11_', '').replace('.tif', '').split('_')
    ys = [int(x) for x in base]
    yr = [ys[0]] if len(ys) == 1 else list(range(ys[0], ys[1] + 1))
    vig_tifs.append((yr, f))
    vig_years += yr
vig_years = sorted(vig_years)
vig_classes = {y: np.zeros((n, 3), dtype=np.int64) for y in vig_years}

cov_tifs = []
for f in sorted(glob.glob(os.path.join(RAST, 'cov_c11_*.tif'))):
    base = os.path.basename(f).replace('cov_c11_', '').replace('.tif', '').split('_')
    ys = [int(x) for x in base]
    yr = [ys[0]] if len(ys) == 1 else list(range(ys[0], ys[1] + 1))
    cov_tifs.append((yr, f))

tw = {}
for yr, f in cov_tifs + vig_tifs:
    tw[f] = TiffWin(f)

def read_from(tifs, year, rs, re_):
    for yr, f in tifs:
        if year in yr:
            data = tw[f].read(rs, re_, C0, C1)
            return data[:, :, yr.index(year)]
    raise KeyError(year)

STRIP = 256
t_all = time.time()
sid = 0
for rs in range(R0, R1, STRIP):
    re_ = min(R1, rs + STRIP)
    H = re_ - rs
    rows_y0, rows_y1 = Y0 - re_ * RES, Y0 - rs * RES
    cand = tree.query(shapely.box(X0 + C0 * RES, rows_y0, X0 + C1 * RES, rows_y1))
    idx = np.zeros((H, W), dtype=np.int32)
    ys = Y0 - (np.arange(rs, re_) + 0.5) * RES
    xs = X0 + (np.arange(C0, C1) + 0.5) * RES
    XX, YY = np.meshgrid(xs, ys)
    for ci in cand:
        geom = gx[ci]
        gbx0, gby0, gbx1, gby1 = bx[ci]
        cc0 = max(0, int((gbx0 - X0) / RES) - 1 - C0); cc1 = min(W, int((gbx1 - X0) / RES) + 2 - C0)
        rr0 = max(0, int((Y0 - gby1) / RES) - 1 - rs); rr1 = min(H, int((Y0 - gby0) / RES) + 2 - rs)
        if cc1 <= cc0 or rr1 <= rr0:
            continue
        pts = np.column_stack([XX[rr0:rr1, cc0:cc1].ravel(), YY[rr0:rr1, cc0:cc1].ravel()])
        for poly in (geom.geoms if geom.geom_type == 'MultiPolygon' else [geom]):
            verts, cc = [], []
            for ring in [poly.exterior] + list(poly.interiors):
                xy = np.asarray(ring.coords)
                verts.append(xy)
                cc.extend([Path.MOVETO] + [Path.LINETO] * (len(xy) - 2) + [Path.CLOSEPOLY])
            inside = Path(np.vstack(verts), cc).contains_points(pts).reshape(rr1 - rr0, cc1 - cc0)
            sl = idx[rr0:rr1, cc0:cc1]
            sl[inside & (sl == 0)] = ci + 1
    m_any = idx > 0
    if m_any.any():
        for y in YEARS:
            band = read_from(cov_tifs, y, rs, re_)
            m = m_any & (band == PAST)
            if m.any():
                pasto[:, YI[y]] += np.bincount(idx[m] - 1, minlength=n)
        for y in vig_years:
            band = read_from(vig_tifs, y, rs, re_)
            for k in (1, 2, 3):
                m = m_any & (band == k)
                if m.any():
                    vig_classes[y][:, k - 1] += np.bincount(idx[m] - 1, minlength=n)
    sid += 1
    print('bloco %d/%d | %.0f min' % (sid, (R1 - R0 + STRIP - 1) // STRIP, (time.time() - t_all) / 60), flush=True)

for t in tw.values():
    t.close()

PX_HA = 900 / 1e4
out = pd.DataFrame({
    'cod_imov': part.cod_imovel.values,
    'municipio': part.municipio.values,
    'area_full_ha': part.area_full.round(1).values,
    'area_dentro_ha': part.area_dentro.round(1).values,
    'pct_dentro': (100 * part.area_dentro / part.area_full).round(1).values,
})
for y in YEARS:
    out[f'pasto_{y}'] = (pasto[:, YI[y]] * PX_HA).round(1)
for y in vig_years:
    for k, nome in enumerate(('baixo', 'medio', 'alto'), start=1):
        out[f'vigor_{nome}_{y}'] = (vig_classes[y][:, k - 1] * PX_HA).round(1)
out.to_csv(os.path.join(OUT, 'car_porcao_dentro.csv'), index=False)
print('car_porcao_dentro.csv:', out.shape)
print('CONCLUIDO em %.0f min' % ((time.time() - t_all) / 60))
