"""AnÃ¡lises de VIGOR em nÃ­vel de pixel, com os tifs disponÃ­veis (2000-2002, 2021-2025):
  1) matriz 3x3 entre pares anuais disponÃ­veis
  2) persistÃªncia de baixo vigor por CAR (Ã¡rea ponderada)
  3) vigor no ano anterior Ã s conversÃµes pasto->grupo (exato por pixel)
SaÃ­das: entregas/tabelas/vigor_transicoes_por_car.csv, vig_persistencia_por_car.csv,
        conv_vigor_exato_por_car.csv e docs/data/agg_vig_pixel.json
"""
import io, sys, os, time, glob, json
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
DOCS = os.path.join(ROOT, 'docs', 'data')
os.makedirs(OUT, exist_ok=True)
X0, Y0, RES = 4339380.0, 8478810.0, 30.0
PAST = 15
G = {'soja': [39], 'outras_culturas': [20, 35, 40, 41, 46, 47, 48, 62],
     'vegetacao_nativa': [1, 3, 4, 5, 6, 7, 10, 11, 12, 49, 50, 77, 84], 'mosaico': [21]}
GK = list(G.keys())
GLUT = np.full(256, 99, dtype=np.int16)
for gi, k in enumerate(GK):
    for c in G[k]:
        GLUT[c] = gi

# --- anos de vigor disponÃ­veis ---
VY = []
vig_tifs = {}
for f in sorted(glob.glob(os.path.join(RAST, 'vig_c11_*.tif'))):
    base = os.path.basename(f).replace('vig_c11_', '').replace('.tif', '').split('_')
    ys = [int(x) for x in base]
    yr = [ys[0]] if len(ys) == 1 else list(range(ys[0], ys[1] + 1))
    vig_tifs[os.path.basename(f)] = (yr, f)
    VY += yr
VY = sorted(VY)
print('anos de vigor:', VY)

# pares consecutivos disponÃ­veis
PAIRS = [(a, b) for a, b in zip(VY, VY[1:]) if b - a == 1]
# anos de cobertura necessÃ¡rios para conversÃµes (a=ano-1 de cada par)
COV_NEED = sorted({b - 1 for a, b in PAIRS} | {b for a, b in PAIRS})
cov_tifs = {}
for f in sorted(glob.glob(os.path.join(RAST, 'cov_c11_*.tif'))):
    base = os.path.basename(f).replace('cov_c11_', '').replace('.tif', '').split('_')
    ys = [int(x) for x in base]
    yr = [ys[0]] if len(ys) == 1 else list(range(ys[0], ys[1] + 1))
    cov_tifs[os.path.basename(f)] = (yr, f)
print('pares de vigor:', PAIRS)

# --- CARs ---
sub = gpd.read_file(os.path.join(ROOT, 'CAR_Cabeceiras'), layer='CAR_Cabeceiras').drop_duplicates('cod_imovel')
sub = sub[sub.ind_status == 'AT'].to_crs(5880)
sub['area_ha'] = sub.area / 1e4
sub = sub[sub.area_ha >= 0.5].reset_index(drop=True)
sub['g'] = shapely.set_precision(shapely.simplify(sub.geometry.values, 20.0), 1.0)
sub = sub[shapely.is_valid(sub.g.values)].reset_index(drop=True)
n = len(sub)
print('CARs:', n)
gx = sub.g.values
bx = shapely.bounds(gx)
tree = shapely.STRtree(gx)

mask_npz = np.load(os.path.join(RAST, '_region_mask.npz'))
R0, R1 = int(mask_npz['r0']), int(mask_npz['r1'])
C0, C1 = int(mask_npz['c0']), int(mask_npz['c1'])
W = C1 - C0

tw = {}
for name, (yr, f) in vig_tifs.items():
    tw[name] = TiffWin(f)
cwt = {}
for name, (yr, f) in cov_tifs.items():
    cwt[name] = TiffWin(f)

vig_years = VY
cov_years = sorted(COV_NEED)

def read_year(years_store, windows, year, rs, re_, C0, C1):
    for name, (yr, f) in years_store.items():
        if year in yr:
            data = windows[name].read(rs, re_, C0, C1)
            return data[:, :, yr.index(year)]
    raise KeyError(year)

pairs = PAIRS
trans = {p: np.zeros((n, 9), dtype=np.int64) for p in pairs}
convv = {(b, g, k): np.zeros(n, dtype=np.int64) for a, b in pairs for g in GK for k in (1, 2, 3)}
low_area = np.zeros(n, dtype=np.int64)
valid_area = np.zeros(n, dtype=np.int64)

STRIP = 256
t_all = time.time()
sid = 0
for rs in range(R0, R1, STRIP):
    re_ = min(R1, rs + STRIP)
    H = re_ - rs
    t0 = time.time()
    # rasteriza CARs do bloco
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
    inside_any = idx > 0

    # persistÃªncia (vigor vÃ¡lido)
    for y in vig_years:
        v = read_year(vig_tifs, tw, y, rs, re_, C0, C1)
        m = inside_any & (v >= 1) & (v <= 3)
        if not m.any():
            continue
        car = idx[m] - 1
        valid_area += np.bincount(car, minlength=n)
        low = m & (v == 1)
        if low.any():
            low_area += np.bincount(idx[low] - 1, minlength=n)

    # transiÃ§Ãµes 3x3 e conversÃµes
    for a, b in pairs:
        va = read_year(vig_tifs, tw, a, rs, re_, C0, C1)
        vb = read_year(vig_tifs, tw, b, rs, re_, C0, C1)
        ok = inside_any & (va >= 1) & (va <= 3) & (vb >= 1) & (vb <= 3)
        if ok.any():
            key = (idx[ok] - 1) * 9 + (va[ok].astype(np.int32) - 1) * 3 + (vb[ok].astype(np.int32) - 1)
            cnt = np.bincount(key, minlength=n * 9).reshape(n, 9)
            trans[(a, b)] += cnt
        # conversÃ£o pasto(a) -> grupo(b)
        if a in cov_years and b in cov_years:
            ca = read_year(cov_tifs, cwt, a, rs, re_, C0, C1)
            cb = read_year(cov_tifs, cwt, b, rs, re_, C0, C1)
            conv = inside_any & (ca == PAST) & (cb != PAST)
            if conv.any():
                gcode = GLUT[cb[conv].astype(np.int32) & 255]
                vv = va[conv].astype(np.int32)
                okc = (gcode < 99) & (vv >= 1) & (vv <= 3)
                if okc.any():
                    key = (idx[conv][okc] - 1) * (len(GK) * 3) + gcode[okc] * 3 + (vv[okc] - 1)
                    cnt = np.bincount(key, minlength=n * len(GK) * 3).reshape(n, len(GK), 3)
                    for gi, g in enumerate(GK):
                        for k in (1, 2, 3):
                            convv[(b, g, k)] += cnt[:, gi, k - 1]

    sid += 1
    print('bloco %d/%d | %.1fs | total %.0f min' % (sid, (R1 - R0 + STRIP - 1) // STRIP,
          time.time() - t0, (time.time() - t_all) / 60), flush=True)

for t in list(tw.values()) + list(cwt.values()):
    t.close()

PX_HA = 900.0 / 1e4
base = sub[['cod_imovel', 'municipio', 'uf', 'area_ha']].rename(columns={'cod_imovel': 'cod_imov'}).reset_index(drop=True)

# transiÃ§Ãµes
rows = []
for (a, b), arr in trans.items():
    nz = np.argwhere(arr > 0)
    for car, ci in nz:
        ca, cb = ci // 3 + 1, ci % 3 + 1
        rows.append({'cod_imov': base.cod_imov[car], 'ano_ini': a, 'ano_fim': b,
                     'vigor_ini': ca, 'vigor_fim': cb, 'area_ha': round(arr[car, ci] * PX_HA, 3)})
pd.DataFrame(rows).to_csv(os.path.join(OUT, 'vigor_transicoes_por_car.csv'), index=False)
print('vigor_transicoes_por_car.csv:', len(rows))

# persistÃªncia
pers = base.copy()
pers['pasto_vigor_valido_ha'] = valid_area * PX_HA
pers['baixo_vigor_ha'] = low_area * PX_HA
pers['pct_baixo'] = np.where(valid_area > 0, 100 * low_area / valid_area, np.nan)
pers.to_csv(os.path.join(OUT, 'vig_persistencia_por_car.csv'), index=False)
print('vig_persistencia_por_car.csv:', pers.shape)

# conversÃµes com vigor exato
crows = []
for (b, g, k), arr in convv.items():
    nz = np.where(arr > 0)[0]
    for car in nz:
        crows.append({'cod_imov': base.cod_imov[car], 'ano': b, 'grupo': g,
                      'vigor_anterior': k, 'area_ha': round(arr[car] * PX_HA, 3)})
pd.DataFrame(crows).to_csv(os.path.join(OUT, 'conv_vigor_exato_por_car.csv'), index=False)
print('conv_vigor_exato_por_car.csv:', len(crows))

# agregado para o site
cv = pd.DataFrame(crows)
site = {'anos_pares': [[a, b] for a, b in pairs],
        'regiao': {'conv': {str(b): {g: [round(cv[(cv.ano == b) & (cv.grupo == g) & (cv.vigor_anterior == k)].area_ha.sum(), 1)
                                             for k in (1, 2, 3)] for g in GK} for b in sorted(cv.ano.unique())} if len(cv) else {}}}
json.dump(site, open(os.path.join(DOCS, 'agg_vig_pixel.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('agg_vig_pixel.json gravado')
print('CONCLUIDO em %.0f min' % ((time.time() - t_all) / 60))
