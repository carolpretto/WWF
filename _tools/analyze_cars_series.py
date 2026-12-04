"""Motor local: sÃ©ries por CAR ativo a partir dos tifs de cobertura (1985-2025).
SaÃ­das em entregas/tabelas/:
  area_pastagem_por_car.csv   (p, g, l por ano)
  conversao_destino_por_car.csv (longo, grupos de destino)
  idade_pasto_por_car.csv     (idade mÃ©dia e Ã¡rea desde 1985)
  resumo_regiao.csv           (agregado da paisagem)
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
PAST = 15
GROUPS = {
    'soja': {39},
    'outras_culturas': {20, 35, 40, 41, 46, 47, 48, 62},
    'silvicultura': {9},
    'mosaico': {21},
    'vegetacao_nativa': {1, 3, 4, 5, 6, 7, 10, 11, 12, 49, 50, 77, 84},
    'demais': {23, 24, 25, 26, 29, 30, 31, 32, 33, 75, 91},
}
GKEYS = list(GROUPS.keys()) + ['nao_obs']
GLUT = np.full(256, len(GKEYS) - 1, dtype=np.int16)  # default: nao_obs
for gi, k in enumerate(GKEYS[:-1]):
    for c in GROUPS[k]:
        GLUT[c] = gi

# --- CARs ativos, sÃ³lidos ---
sub = gpd.read_file(os.path.join(ROOT, 'CAR_Cabeceiras'), layer='CAR_Cabeceiras').drop_duplicates('cod_imovel')
sub = sub[sub.ind_status == 'AT'].to_crs(5880)
sub['area_ha'] = sub.area / 1e4
sub = sub[sub.area_ha >= 0.5].reset_index(drop=True)
sub['g'] = shapely.set_precision(shapely.simplify(sub.geometry.values, 20.0), 1.0)
sub = sub[shapely.is_valid(sub.g.values)]
sub = sub.reset_index(drop=True)
n = len(sub)
print('CARs ativos analisados:', n)

gx = np.array([x for x in sub.g.values], dtype=object)
bx = shapely.bounds(gx)
tree = shapely.STRtree(gx)

# --- janela da regiÃ£o (grade dos tifs) ---
mask_npz = np.load(os.path.join(RAST, '_region_mask.npz'))
R0, R1 = int(mask_npz['r0']), int(mask_npz['r1'])
C0, C1 = int(mask_npz['c0']), int(mask_npz['c1'])
W = C1 - C0

# --- tifs de cobertura, ordenados por ano ---
tif_files = []
for f in sorted(os.listdir(RAST)):
    if f.startswith('cov_c11_') and f.endswith('.tif'):
        a, b = f.replace('cov_c11_', '').replace('.tif', '').split('_')
        tif_files.append((int(a), int(b), os.path.join(RAST, f)))
tif_files.sort()
YEARS = list(range(1985, 2026))
YI = {y: i for i, y in enumerate(YEARS)}
NY = len(YEARS)
print('tifs:', len(tif_files), '| anos:', YEARS[0], '-', YEARS[-1])

twins = {a: TiffWin(f) for a, b, f in tif_files}

# --- acumuladores ---
p_cnt = np.zeros((n, NY), dtype=np.int64)
g_cnt = np.zeros((n, NY), dtype=np.int64)
l_cnt = np.zeros((n, NY), dtype=np.int64)
conv_cnt = {k: np.zeros((n, NY), dtype=np.int64) for k in GKEYS}
age_sum = np.zeros((n, NY), dtype=np.int64)
age_w = np.zeros((n, NY), dtype=np.int64)
age_1985 = np.zeros((n, NY), dtype=np.int64)

STRIP = 256
TEST = '--test' in sys.argv
t_all = time.time()
sid = 0
for rs in range(R0, R1, STRIP):
    if TEST and sid >= 2:
        break
    re_ = min(R1, rs + STRIP)
    H = re_ - rs
    t0 = time.time()
    # lÃª todas as bandas desse bloco
    classes = np.empty((NY, H, W), dtype=np.int8)
    for a, b, _ in tif_files:
        tw = twins[a]
        data = tw.read(rs, re_, C0, C1)
        for k, y in enumerate(range(a, b + 1)):
            classes[YI[y]] = data[:, :, k]

    # rasteriza CARs do bloco
    rows_y0 = Y0 - re_ * RES
    rows_y1 = Y0 - rs * RES
    cand = tree.query(shapely.box(C0 * 0 + X0 + C0 * RES, rows_y0, X0 + C1 * RES, rows_y1))
    idx = np.zeros((H, W), dtype=np.int32)
    ys = Y0 - (np.arange(rs, re_) + 0.5) * RES
    xs = X0 + (np.arange(C0, C1) + 0.5) * RES
    XX, YY = np.meshgrid(xs, ys)
    for ci in cand:
        geom = gx[ci]
        gbx0, gby0, gbx1, gby1 = bx[ci]
        cc0 = max(0, int((gbx0 - X0) / RES) - 1 - C0)
        cc1 = min(W, int((gbx1 - X0) / RES) + 2 - C0)
        rr0 = max(0, int((Y0 - gby1) / RES) - 1 - rs)
        rr1 = min(H, int((Y0 - gby0) / RES) + 2 - rs)
        if cc1 <= cc0 or rr1 <= rr0:
            continue
        pts = np.column_stack([XX[rr0:rr1, cc0:cc1].ravel(), YY[rr0:rr1, cc0:cc1].ravel()])
        for poly in (geom.geoms if geom.geom_type == 'MultiPolygon' else [geom]):
            verts, codes_ = [], []
            for ring in [poly.exterior] + list(poly.interiors):
                xy = np.asarray(ring.coords)
                verts.append(xy)
                codes_.extend([Path.MOVETO] + [Path.LINETO] * (len(xy) - 2) + [Path.CLOSEPOLY])
            inside = Path(np.vstack(verts), codes_).contains_points(pts).reshape(rr1 - rr0, cc1 - cc0)
            sl = idx[rr0:rr1, cc0:cc1]
            sl[inside & (sl == 0)] = ci + 1

    # mÃ¡scara da regiÃ£o (para o resumo regional)
    # (o resumo regional Ã© calculado pelo build_site_data; aqui focamos nos CARs)

    past = classes == PAST
    # idade (anos consecutivos de pasto terminando no ano) e pasto contÃ­nuo desde 1985
    age = np.zeros((H, W), dtype=np.int8)
    since85 = np.ones((H, W), dtype=bool)
    for yi in range(NY):
        age = np.where(past[yi], np.minimum(age + 1, 41), 0).astype(np.int8)
        since85 = since85 & past[yi]
        m = past[yi] & (idx > 0)
        if not m.any():
            continue
        car = idx[m] - 1
        p_cnt[:, yi] += np.bincount(car, minlength=n)
        if yi > 0:
            gm = past[yi] & ~past[yi - 1] & (idx > 0)
            lm = ~past[yi] & past[yi - 1] & (idx > 0)
            if gm.any():
                g_cnt[:, yi] += np.bincount(idx[gm] - 1, minlength=n)
            if lm.any():
                l_cnt[:, yi] += np.bincount(idx[lm] - 1, minlength=n)
            cm = ~past[yi] & past[yi - 1] & (idx > 0)
            if cm.any():
                key = (idx[cm] - 1) * len(GKEYS) + GLUT[classes[yi][cm].astype(np.int32) & 255]
                cnt = np.bincount(key, minlength=n * len(GKEYS))
                for gi, k in enumerate(GKEYS):
                    conv_cnt[k][:, yi] += cnt[gi::len(GKEYS)][:n]
        a_vals = age[m]
        age_sum[:, yi] += np.bincount(car, weights=a_vals, minlength=n).astype(np.int64)
        age_w[:, yi] += np.bincount(car, minlength=n)
        g85 = since85 & (idx > 0)
        if g85.any():
            age_1985[:, yi] += np.bincount(idx[g85] - 1, minlength=n)
    sid += 1
    print('bloco %d/%d | %d linhas | %.1f s | total %.0f min' % (
        sid, (R1 - R0 + STRIP - 1) // STRIP, H, time.time() - t0, (time.time() - t_all) / 60), flush=True)

for tw in twins.values():
    tw.close()

if TEST:
    print('TESTE: pasto total 2020 (ha):', p_cnt[:, YI[2020]].sum() * 900 / 1e4)
    print('TESTE: CARs com pasto:', int((p_cnt[:, YI[2020]] > 0).sum()), '/', n)
    print('TESTE: conversÃµes soja 2020 (ha):', conv_cnt['soja'][:, YI[2020]].sum() * 900 / 1e4)
    print('TESTE: idade mÃ©dia 2020 (global):', round(age_sum[:, YI[2020]].sum() / max(age_w[:, YI[2020]].sum(), 1), 2))
    print('TESTE OK')
    sys.exit(0)

PX_HA = 900.0 / 1e4
base = sub[['cod_imovel', 'municipio', 'uf', 'ind_status', 'ind_tipo', 'area_ha']].copy()
base = base.rename(columns={'cod_imovel': 'cod_imov', 'ind_status': 'status', 'ind_tipo': 'tipo'})

def wide(cnt):
    df = pd.DataFrame({f'{y}': cnt[:, YI[y]] * PX_HA for y in YEARS})
    return pd.concat([base.reset_index(drop=True), df], axis=1)

area_df = pd.concat([
    wide(p_cnt).assign(metrica='pasto'),
    wide(g_cnt).assign(metrica='ganho'),
    wide(l_cnt).assign(metrica='perda'),
], ignore_index=True)
area_df.to_csv(os.path.join(OUT, 'area_pastagem_por_car.csv'), index=False)
print('gravado area_pastagem_por_car.csv:', area_df.shape)

conv_rows = []
for k in GKEYS:
    d = wide(conv_cnt[k])
    d['grupo'] = k
    conv_rows.append(d)
conv_df = pd.concat(conv_rows, ignore_index=True)
conv_df = conv_df.loc[:, (conv_df.notna().any() | conv_df.columns.isin(['cod_imov','municipio','uf','status','tipo','area_ha','grupo']))]
conv_df.to_csv(os.path.join(OUT, 'conversao_destino_por_car.csv'), index=False)
print('gravado conversao_destino_por_car.csv:', conv_df.shape)

idade = pd.DataFrame()
idade['cod_imov'] = base.cod_imov.values
for y in YEARS:
    yi = YI[y]
    w = age_w[:, yi]
    mean_age = np.where(w > 0, age_sum[:, yi] / np.maximum(w, 1), np.nan)
    idade[f'idade_media_{y}'] = np.round(mean_age, 1)
    idade[f'desde1985_ha_{y}'] = age_1985[:, yi] * PX_HA
idade = pd.concat([base[['cod_imov','municipio','status','area_ha']].reset_index(drop=True), idade], axis=1)
idade.to_csv(os.path.join(OUT, 'idade_pasto_por_car.csv'), index=False)
print('gravado idade_pasto_por_car.csv:', idade.shape)

# resumo da regiÃ£o (reaproveita a sÃ©rie regional jÃ¡ calculada)
try:
    import json
    rj = json.load(open(os.path.join(ROOT, 'docs', 'data', 'regional_serie.json'), encoding='utf-8'))
    rows = [{'ano': int(y), 'pasto_ha': v['grupos']['pastagem']} for y, v in sorted(rj['anos'].items(), key=lambda kv: int(kv[0]))]
    pd.DataFrame(rows).to_csv(os.path.join(OUT, 'resumo_regiao.csv'), index=False)
    print('gravado resumo_regiao.csv')
except Exception as e:
    print('aviso resumo_regiao:', e)
print('CONCLUIDO em %.0f min' % ((time.time() - t_all) / 60))
