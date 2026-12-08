"""Vigor por CAR, LOCAL, para os imóveis ativos que ficaram fora dos exports GEE
(csv_v1 cobriu 64.000 dos 85.116 CARs; a planilha de vigor só tem 54.276 AT).

Para cada CAR AT ausente da planilha de vigor atual:
  pasto 1985-2025 (motor de uso: composicao_uso_por_car.csv)
  vigor baixo/medio/alto nos anos com tif (2000-2002, 2019-2025)
Saída: entregas/tabelas/vigor_local_missing.csv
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
TAB = os.path.join(ROOT, 'entregas', 'tabelas')
X0, Y0, RES = 4339380.0, 8478810.0, 30.0
PX_HA = RES * RES / 1e4

# --- alvo: AT sem linha na planilha de vigor ---
vig = pd.read_csv(os.path.join(ROOT, 'docs', 'downloads', 'planilha_vigor.csv'), dtype={'cod_imov': str}, usecols=['cod_imov'])
alvo = pd.read_csv(os.path.join(TAB, 'composicao_uso_por_car.csv'), dtype={'cod_imov': str}, usecols=['cod_imov', 'area_ha', 'municipio', 'uf', 'status'])
alvo = alvo[alvo.status == 'AT'].drop_duplicates('cod_imov')
alvo = alvo[~alvo.cod_imov.isin(set(vig.cod_imov))]
print('CARs AT sem vigor:', len(alvo))

cars = gpd.read_file(os.path.join(ROOT, 'CAR_Cabeceiras'), layer='CAR_Cabeceiras').drop_duplicates('cod_imovel')
cars = cars[cars.ind_status == 'AT'].to_crs(5880)
cars = cars[cars.cod_imovel.isin(set(alvo.cod_imov))]
cars['area_ha'] = cars.area / 1e4
cars = cars[cars.area_ha >= 0.5].reset_index(drop=True)
cars['g'] = shapely.set_precision(shapely.simplify(cars.geometry.values, 20.0), 1.0)
cars = cars[shapely.is_valid(cars.g.values)].reset_index(drop=True)
n = len(cars)
print('com geometria válida:', n)

gx = cars.g.values
bx = shapely.bounds(gx)
tree = shapely.STRtree(gx)

mask_npz = np.load(os.path.join(RAST, '_region_mask.npz'))
R0, R1 = int(mask_npz['r0']), int(mask_npz['r1'])
C0, C1 = int(mask_npz['c0']), int(mask_npz['c1'])
W = C1 - C0

vig_years, vig_tifs = [], []
for f in sorted(glob.glob(os.path.join(RAST, 'vig_c11_*.tif'))):
    base = os.path.basename(f).replace('vig_c11_', '').replace('.tif', '').split('_')
    ys = [int(x) for x in base]
    yr = [ys[0]] if len(ys) == 1 else list(range(ys[0], ys[1] + 1))
    vig_tifs.append((yr, f)); vig_years += yr
vig_years = sorted(vig_years)
print('anos de vigor:', vig_years)
vig_classes = {y: np.zeros((n, 3), dtype=np.int64) for y in vig_years}
tw = {f: TiffWin(f) for yr, f in vig_tifs}

def read_vig(year, rs, re_):
    for yr, f in vig_tifs:
        if year in yr:
            return tw[f].read(rs, re_, C0, C1)[:, :, yr.index(year)]
    raise KeyError(year)

STRIP = 256
t_all = time.time()
nb = (R1 - R0 + STRIP - 1) // STRIP
sid = 0
for rs in range(R0, R1, STRIP):
    re_ = min(R1, rs + STRIP)
    H = re_ - rs
    rows_y0, rows_y1 = Y0 - re_ * RES, Y0 - rs * RES
    cand = tree.query(shapely.box(X0 + C0 * RES, rows_y0, X0 + C1 * RES, rows_y1))
    if len(cand):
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
            for y in vig_years:
                band = read_vig(y, rs, re_)
                for k in (1, 2, 3):
                    m = m_any & (band == k)
                    if m.any():
                        vig_classes[y][:, k - 1] += np.bincount(idx[m] - 1, minlength=n)
    sid += 1
    if sid % 20 == 0:
        print('bloco %d/%d | %.0f min' % (sid, nb, (time.time() - t_all) / 60), flush=True)

for t in tw.values():
    try: t.close()
    except Exception: pass

out = pd.DataFrame({'cod_imov': cars.cod_imovel, 'municipio': cars.municipio, 'uf': cars.uf,
                    'status': cars.ind_status, 'tipo': cars.ind_tipo, 'area_ha': cars.area_ha.round(1)})
for y in vig_years:
    for k, nome in enumerate(('baixo', 'medio', 'alto'), start=1):
        out[f'vigor_{nome}_{y}'] = (vig_classes[y][:, k - 1] * PX_HA).round(1)
out.to_csv(os.path.join(TAB, 'vigor_local_missing.csv'), index=False, encoding='utf-8-sig')
print('gerado:', os.path.join(TAB, 'vigor_local_missing.csv'), out.shape)
print('CONCLUIDO em %.0f min' % ((time.time() - t_all) / 60))
