"""Resposta à lista de CARs faltantes da LAPIG (CAR_faltante_LAPIG.ods).

Cálculo INDEPENDENTE por CAR (cada polígono conta seus próprios pixels,
mesmo quando outro CAR se sobrepõe):
  - área integral, % dentro das cabeceiras, status, município/UF
  - pastagem 1985-2025 (tif de cobertura, classe 15)
  - vigor baixo/médio/alto nos anos disponíveis (2000-2002, 2019-2025)
Saída: entregas/car_faltantes_LAPIG.xlsx (+ csv)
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
OUT = os.path.join(ROOT, 'entregas')
X0, Y0, RES = 4339380.0, 8478810.0, 30.0
PX_HA = RES * RES / 1e4
PAST = 15

# --- lista ---
lista = pd.read_excel(os.path.join(ROOT, 'CAR_faltante_LAPIG.ods'), engine='odf', header=0)
lista.columns = [str(c).strip() for c in lista.columns]
col = [c for c in lista.columns if c.upper() == 'CAR'][0]
cod_lista = lista[col].astype(str).str.strip().str.upper()
cod_lista = cod_lista[cod_lista.str.len() > 10].drop_duplicates()
print('códigos na lista:', len(cod_lista))

# --- CARs ---
cars = gpd.read_file(os.path.join(ROOT, 'CAR_Cabeceiras'), layer='CAR_Cabeceiras').drop_duplicates('cod_imovel')
cars['cod_imovel'] = cars['cod_imovel'].astype(str).str.upper()
sel = cars[cars.cod_imovel.isin(set(cod_lista))].copy()
print('encontrados no recorte:', len(sel), 'de', len(cod_lista))
faltando = sorted(set(cod_lista) - set(sel.cod_imovel))

reg = gpd.read_file(os.path.join(ROOT, 'BAP_Cabeceiras_Pantanal', 'BAP_Cabeceiras_Pantanal.shp')).to_crs(5880)
reg_geom = reg.union_all()
sel = sel.to_crs(5880)
sel['area_ha_full'] = sel.area / 1e4
sel['area_dentro'] = sel.geometry.intersection(reg_geom).area / 1e4
sel['pct_dentro'] = (100 * sel.area_dentro / sel.area_ha_full).round(1)
sel['g'] = shapely.set_precision(shapely.simplify(sel.geometry.values, 20.0), 1.0)
sel = sel[shapely.is_valid(sel.g.values)].reset_index(drop=True)
n = len(sel)
print('geometrias válidas:', n)

gx = sel.g.values
bx = shapely.bounds(gx)
tree = shapely.STRtree(gx)

mask_npz = np.load(os.path.join(RAST, '_region_mask.npz'))
R0, R1 = int(mask_npz['r0']), int(mask_npz['r1'])
C0, C1 = int(mask_npz['c0']), int(mask_npz['c1'])

# --- tifs ---
cov_tifs, cov_years = [], []
for f in sorted(glob.glob(os.path.join(RAST, 'cov_c11_*.tif'))):
    base = os.path.basename(f).replace('cov_c11_', '').replace('.tif', '').split('_')
    ys = [int(x) for x in base]
    yr = [ys[0]] if len(ys) == 1 else list(range(ys[0], ys[1] + 1))
    cov_tifs.append((yr, f)); cov_years += yr
cov_years = sorted(cov_years)

vig_tifs, vig_years = [], []
for f in sorted(glob.glob(os.path.join(RAST, 'vig_c11_*.tif'))):
    base = os.path.basename(f).replace('vig_c11_', '').replace('.tif', '').split('_')
    ys = [int(x) for x in base]
    yr = [ys[0]] if len(ys) == 1 else list(range(ys[0], ys[1] + 1))
    vig_tifs.append((yr, f)); vig_years += yr
vig_years = sorted(vig_years)
print('anos de cobertura:', len(cov_years), '| anos de vigor:', vig_years)

tw = {f: TiffWin(f) for yr, f in cov_tifs + vig_tifs}
CI = {y: i for i, y in enumerate(cov_years)}

def band_reader(tifs, year):
    for yr, f in tifs:
        if year in yr:
            return f, yr.index(year)
    raise KeyError(year)

pasto = np.zeros((n, len(cov_years)), dtype=np.int32)
vig = {y: np.zeros((n, 4), dtype=np.int32) for y in vig_years}

# pré-cria leitores por ano (arquivo, banda)
cov_map = {y: band_reader(cov_tifs, y) for y in cov_years}
vig_map = {y: band_reader(vig_tifs, y) for y in vig_years}

STRIP = 256
t_all = time.time()
nb = (R1 - R0 + STRIP - 1) // STRIP
sid = 0
for rs in range(R0, R1, STRIP):
    re_ = min(R1, rs + STRIP)
    H = re_ - rs
    rows_y0, rows_y1 = Y0 - re_ * RES, Y0 - rs * RES
    cand = tree.query(shapely.box(X0 + C0 * RES, rows_y0, X0 + C1 * RES, rows_y1))
    sid += 1
    if not len(cand):
        continue
    c_lo = max(C0, int((bx[cand, 0].min() - X0) / RES) - 2)
    c_hi = min(C1, int((bx[cand, 2].max() - X0) / RES) + 3)
    if c_hi <= c_lo:
        continue
    W = c_hi - c_lo
    ys = Y0 - (np.arange(rs, re_) + 0.5) * RES
    xs = X0 + (np.arange(c_lo, c_hi) + 0.5) * RES
    XX, YY = np.meshgrid(xs, ys)

    # máscaras independentes por CAR deste bloco
    masks = []
    for ci in cand:
        geom = gx[ci]
        gbx0, gby0, gbx1, gby1 = bx[ci]
        cc0 = max(0, int((gbx0 - X0) / RES) - 1 - c_lo); cc1 = min(W, int((gbx1 - X0) / RES) + 2 - c_lo)
        rr0 = max(0, int((Y0 - gby1) / RES) - 1 - rs); rr1 = min(H, int((Y0 - gby0) / RES) + 2 - rs)
        if cc1 <= cc0 or rr1 <= rr0:
            continue
        pts = np.column_stack([XX[rr0:rr1, cc0:cc1].ravel(), YY[rr0:rr1, cc0:cc1].ravel()])
        inside = np.zeros((rr1 - rr0, cc1 - cc0), dtype=bool)
        for poly in (geom.geoms if geom.geom_type == 'MultiPolygon' else [geom]):
            verts, cc = [], []
            for ring in [poly.exterior] + list(poly.interiors):
                xy = np.asarray(ring.coords)
                verts.append(xy)
                cc.extend([Path.MOVETO] + [Path.LINETO] * (len(xy) - 2) + [Path.CLOSEPOLY])
            inside |= Path(np.vstack(verts), cc).contains_points(pts).reshape(rr1 - rr0, cc1 - cc0)
        masks.append((ci, rr0, rr1, cc0, cc1, inside))

    for y in cov_years:
        f, k = cov_map[y]
        arr = tw[f].read(rs, re_, c_lo, c_hi)[:, :, k]
        for ci, rr0, rr1, cc0, cc1, inside in masks:
            sub = arr[rr0:rr1, cc0:cc1]
            pasto[ci, CI[y]] += int(np.count_nonzero(sub[inside] == PAST))

    for y in vig_years:
        f, k = vig_map[y]
        arr = tw[f].read(rs, re_, c_lo, c_hi)[:, :, k]
        for ci, rr0, rr1, cc0, cc1, inside in masks:
            sub = arr[rr0:rr1, cc0:cc1]
            vals = sub[inside]
            for cls in (1, 2, 3):
                vig[y][ci, cls] += int(np.count_nonzero(vals == cls))

    if sid % 20 == 0:
        print('bloco %d/%d | %.0f min' % (sid, nb, (time.time() - t_all) / 60), flush=True)

for t in tw.values():
    try: t.close()
    except Exception: pass

out = pd.DataFrame({
    'cod_imov': sel.cod_imovel,
    'municipio': sel.municipio,
    'uf': sel.uf,
    'status': sel.ind_status,
    'tipo': sel.ind_tipo,
    'area_ha': sel.area_ha_full.round(1),
    'area_dentro_ha': sel.area_dentro.round(1),
    'pct_dentro': sel.pct_dentro,
})
for y in cov_years:
    out[f'pasto_{y}'] = (pasto[:, CI[y]] * PX_HA).round(1)
for y in vig_years:
    for cls, nome in ((1, 'baixo'), (2, 'medio'), (3, 'alto')):
        out[f'vigor_{nome}_{y}'] = (vig[y][:, cls] * PX_HA).round(1)
    tot_v = sum(out[f'vigor_{nome}_{y}'] for nome in ('baixo', 'medio', 'alto'))
    out[f'sem_classe_{y}'] = (out[f'pasto_{y}'] - tot_v).round(1)

out.to_csv(os.path.join(OUT, 'car_faltantes_LAPIG.csv'), index=False, encoding='utf-8-sig')

nota = pd.DataFrame({'nota': [
    'Resposta à lista CAR_faltante_LAPIG.ods (%d códigos; %d encontrados no recorte SICAR das cabeceiras).' % (len(cod_lista), n),
    'Áreas em hectares, grade 30 m (EPSG:5880): pastagem = classe 15 MapBiomas Col. 11; vigor = classes 1/2/3 do produto de vigor.',
    'Cada CAR foi calculado de forma independente, inclusive quando há sobreposição entre cadastros.',
    'Vigor disponível apenas para 2000-2002 e 2019-2025 (anos com raster baixado). 2003-2018 não está na planilha: a exportação no GEE está bloqueada por cota.',
    'CARs com status diferente de AT não entram nas planilhas gerais do projeto (regra: somente imóveis ativos); aqui são listados para conferência.',
    'Códigos não encontrados: %s' % (', '.join(faltando) if faltando else 'nenhum'),
]})

xl = os.path.join(OUT, 'car_faltantes_LAPIG.xlsx')
with pd.ExcelWriter(xl, engine='openpyxl') as w:
    out.to_excel(w, sheet_name='faltantes', index=False)
    nota.to_excel(w, sheet_name='nota', index=False)
print('gerado:', xl, '%.1f MB' % (os.path.getsize(xl) / 1e6))
print('CONCLUIDO em %.0f min' % ((time.time() - t_all) / 60))
