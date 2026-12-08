"""Motor v2: composição de uso por CAR × ano (grupos) + transições entre anos-âncora.
Saídas em entregas/tabelas/:
  composicao_uso_por_car.csv      (wide: g<grupo>_<ano> em ha)
  transicoes_ancora_por_car.csv   (longo esparso: ano_ini, ano_fim, grupo_ini, grupo_fim, ha)
"""
import io, sys, os, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.path.insert(0, r'C:\Users\anaca\Desktop\WWF\_tools')
import numpy as np
import pandas as pd
import geopandas as gpd
import shapely
from matplotlib.path import Path
from tiff_lzw_reader import TiffWin

ROOT = r'C:\Users\anaca\Desktop\WWF'
OUT = os.path.join(ROOT, 'entregas', 'tabelas')
os.makedirs(OUT, exist_ok=True)
RAST = os.path.join(ROOT, 'rasters_c11')

X0, Y0, RES = 4339380.0, 8478810.0, 30.0
ANCHORS = [1985, 2000, 2010, 2015, 2020, 2025]
PAIRS = [(a, b) for i, a in enumerate(ANCHORS) for b in ANCHORS[i + 1:]]

GKEYS = ['pastagem', 'soja', 'outras_culturas', 'silvicultura', 'mosaico',
         'vegetacao_nativa', 'demais', 'nao_obs']
GROUPS = {
    'pastagem': {15},
    'soja': {39},
    'outras_culturas': {20, 35, 40, 41, 46, 47, 48, 62},
    'silvicultura': {9},
    'mosaico': {21},
    'vegetacao_nativa': {1, 3, 4, 5, 6, 7, 10, 11, 12, 49, 50, 77, 84},
    'demais': {23, 24, 25, 26, 29, 30, 31, 32, 33, 75, 91},
}
NG = len(GKEYS)
GLUT = np.full(256, NG - 1, dtype=np.int16)
for gi, k in enumerate(GKEYS[:-1]):
    for c in GROUPS[k]:
        GLUT[c] = gi

sub = gpd.read_file(os.path.join(ROOT, 'CAR_Cabeceiras'), layer='CAR_Cabeceiras').drop_duplicates('cod_imovel')
sub = sub[sub.ind_status == 'AT'].to_crs(5880)
sub['area_ha'] = sub.area / 1e4
sub = sub[sub.area_ha >= 0.5].reset_index(drop=True)
sub['g'] = shapely.set_precision(shapely.simplify(sub.geometry.values, 20.0), 1.0)
sub = sub[shapely.is_valid(sub.g.values)].reset_index(drop=True)
n = len(sub)
print('CARs ativos:', n)

gx = sub.g.values
bx = shapely.bounds(gx)
tree = shapely.STRtree(gx)

mask_npz = np.load(os.path.join(RAST, '_region_mask.npz'))
R0, R1 = int(mask_npz['r0']), int(mask_npz['r1'])
C0, C1 = int(mask_npz['c0']), int(mask_npz['c1'])
W = C1 - C0

tif_files = []
for f in sorted(os.listdir(RAST)):
    if f.startswith('cov_c11_') and f.endswith('.tif'):
        a, b = f.replace('cov_c11_', '').replace('.tif', '').split('_')
        tif_files.append((int(a), int(b), os.path.join(RAST, f)))
tif_files.sort()
YEARS = list(range(1985, 2026))
YI = {y: i for i, y in enumerate(YEARS)}
NY = len(YEARS)
twins = {a: TiffWin(f) for a, b, f in tif_files}

comp = np.zeros((n, NG, NY), dtype=np.int32)     # contagens de px
trans = np.zeros((len(PAIRS), n, NG * NG), dtype=np.int32)
AI = [YI[a] for a in ANCHORS]

STRIP = 256
t_all = time.time()
sid = 0
for rs in range(R0, R1, STRIP):
    re_ = min(R1, rs + STRIP)
    H = re_ - rs
    t0 = time.time()
    classes = np.empty((NY, H, W), dtype=np.int8)
    for a, b, _ in tif_files:
        tw = twins[a]
        data = tw.read(rs, re_, C0, C1)
        for k, y in enumerate(range(a, b + 1)):
            classes[YI[y]] = data[:, :, k]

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

    # composição por ano
    inside_any = idx > 0
    for yi in range(NY):
        m = inside_any
        key = (idx[m] - 1) * NG + GLUT[classes[yi][m].astype(np.int32) & 255]
        cnt = np.bincount(key, minlength=n * NG).reshape(n, NG)
        comp[:, :, yi] += cnt.astype(np.int32)

    # transições nos anos-âncora
    for pi, (a, b) in enumerate(PAIRS):
        ga = GLUT[classes[YI[a]][inside_any].astype(np.int32) & 255]
        gb = GLUT[classes[YI[b]][inside_any].astype(np.int32) & 255]
        key = (idx[inside_any] - 1) * (NG * NG) + ga * NG + gb
        cnt = np.bincount(key, minlength=n * NG * NG).reshape(n, NG * NG)
        trans[pi] += cnt.astype(np.int32)

    sid += 1
    print('bloco %d/%d | %.1f s | total %.0f min' % (
        sid, (R1 - R0 + STRIP - 1) // STRIP, time.time() - t0, (time.time() - t_all) / 60), flush=True)

for tw in twins.values():
    tw.close()

PX_HA = 900.0 / 1e4
base = sub[['cod_imovel', 'municipio', 'uf', 'ind_status', 'ind_tipo', 'area_ha']].copy()
base = base.rename(columns={'cod_imovel': 'cod_imov', 'ind_status': 'status', 'ind_tipo': 'tipo'}).reset_index(drop=True)

# composição (wide)
cols = {}
for gi, gk in enumerate(GKEYS):
    for yi, y in enumerate(YEARS):
        cols[f'{gk}_{y}'] = comp[:, gi, yi] * PX_HA
comp_df = pd.concat([base, pd.DataFrame(cols)], axis=1)
comp_df.to_csv(os.path.join(OUT, 'composicao_uso_por_car.csv'), index=False)
print('gravado composicao_uso_por_car.csv:', comp_df.shape)

# transições (longo esparso)
rows = []
for pi, (a, b) in enumerate(PAIRS):
    t = trans[pi].reshape(n, NG, NG) * PX_HA
    nz = np.argwhere(t > 0.0)
    if len(nz) == 0:
        continue
    cars, gi, gj = nz[:, 0], nz[:, 1], nz[:, 2]
    vals = t[cars, gi, gj]
    rows.append(pd.DataFrame({
        'cod_imov': base.cod_imov.values[cars],
        'ano_ini': a, 'ano_fim': b,
        'grupo_ini': [GKEYS[i] for i in gi],
        'grupo_fim': [GKEYS[j] for j in gj],
        'area_ha': np.round(vals, 3)}))
tr_df = pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()
tr_df.to_csv(os.path.join(OUT, 'transicoes_ancora_por_car.csv'), index=False)
print('gravado transicoes_ancora_por_car.csv:', tr_df.shape)
print('CONCLUIDO em %.0f min' % ((time.time() - t_all) / 60))
