"""Trajetórias de uso COM CÓDIGO ORIGINAL, a partir dos tifs de cobertura:
  para cada CAR e ano: pastagem (ano-1) -> código de destino (ano), em hectares.
Saídas:
  entregas/tabelas/conversoes_codigo_por_car.csv (longo esparso)
  docs/data/agg_conversoes_codigo.json (agregado por bioma, UF, município)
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

NOMES = {1:'Floresta (agregada)',3:'Formação Florestal',4:'Formação Savânica',5:'Mangue',6:'Floresta Alagável',
 7:'Savana Alagada',9:'Silvicultura',10:'Veg. Herbácea e Arbustiva',11:'Campo Alagado e Área Pantanosa',
 12:'Formação Campestre',15:'Pastagem',18:'Agricultura (agregada)',19:'Lavoura Temporária (agregada)',
 20:'Cana-de-açúcar',21:'Mosaico de Usos',23:'Praia, Duna e Areal',24:'Área Urbanizada',
 25:'Outras Áreas Não Vegetadas',26:'Corpo D\'Água',27:'Veg. Lenhosa não Florestal',29:'Afloramento Rochoso',
 30:'Mineração',31:'Aquicultura',32:'Apicum',33:'Rio, Lago e Oceano',35:'Dendê',39:'Soja',40:'Arroz',
 41:'Outras Lavouras Temporárias',46:'Café',47:'Citrus',48:'Outras Lavouras Perenes',49:'Restinga Arbórea',
 50:'Restinga Herbácea/Arbustiva',62:'Algodão',75:'Usina Fotovoltaica',77:'Formação Herbácea Arbustiva',
 84:'Marisma',91:'Parque Eólico'}
CODES = sorted(NOMES.keys())
NC = len(CODES)
C2I = np.full(256, -1, dtype=np.int16)
for i, c in enumerate(CODES):
    C2I[c] = i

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

mask = np.load(os.path.join(RAST, '_region_mask.npz'))
R0, R1 = int(mask['r0']), int(mask['r1'])
C0, C1 = int(mask['c0']), int(mask['c1'])
W = C1 - C0

tifs = []
for f in sorted(glob.glob(os.path.join(RAST, 'cov_c11_*.tif'))):
    base = os.path.basename(f).replace('cov_c11_', '').replace('.tif', '').split('_')
    ys = [int(x) for x in base]
    yr = [ys[0]] if len(ys) == 1 else list(range(ys[0], ys[1] + 1))
    tifs.append((yr, f))
YEARS = list(range(1985, 2026))
YI = {y: i for i, y in enumerate(YEARS)}
tw = {f: TiffWin(f) for yr, f in tifs}

# acumulador: por código (NC) -> matriz (n carros, 41 anos) uint32
acc = np.zeros((NC, n, len(YEARS)), dtype=np.uint32)
print('memoria acumulador: %.0f MB' % (acc.nbytes / 1e6))

def read_year_cache(yr_list, f, rs, re_):
    data = tw[f].read(rs, re_, C0, C1)
    return {y: data[:, :, k] for k, y in enumerate(yr_list)}

STRIP = 256
t_all = time.time()
sid = 0
for rs in range(R0, R1, STRIP):
    re_ = min(R1, rs + STRIP)
    H = re_ - rs
    t0 = time.time()
    covs = {}
    for yr_list, f in tifs:
        covs.update(read_year_cache(yr_list, f, rs, re_))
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
    for y in range(1986, 2026):
        past_prev = covs[y - 1] == PAST
        conv = inside_any & past_prev & (covs[y] != PAST)
        if not conv.any():
            continue
        dest_idx = C2I[covs[y][conv].astype(np.int32) & 255]
        ok = dest_idx >= 0
        if not ok.any():
            continue
        car = idx[conv][ok] - 1
        key = car * NC + dest_idx[ok]
        cnt = np.bincount(key, minlength=n * NC).reshape(n, NC)
        yi = YI[y]
        # acumula somente colunas com contagem>0
        nz = np.nonzero(cnt.any(axis=0))[0]
        if len(nz):
            acc[nz, :, yi] += cnt[:, nz].T.astype(np.uint32)
    sid += 1
    print('bloco %d/%d | %.1fs | total %.0f min' % (sid, (R1 - R0 + STRIP - 1) // STRIP,
          time.time() - t0, (time.time() - t_all) / 60), flush=True)

for t in tw.values():
    t.close()

PX_HA = 900.0 / 1e4
code_parts, car_parts, year_parts, val_parts = [], [], [], []
for ci, c in enumerate(CODES):
    sa = acc[ci]
    cars, yy = np.nonzero(sa)
    if len(cars) == 0:
        continue
    code_parts.append(np.full(len(cars), c, dtype=np.int16))
    car_parts.append(cars.astype(np.int32))
    year_parts.append(yy.astype(np.int16))
    val_parts.append(sa[cars, yy].astype(np.float64) * PX_HA)
code_all = np.concatenate(code_parts)
car_all = np.concatenate(car_parts)
year_idx = np.concatenate(year_parts)
vals = np.concatenate(val_parts)
anos_arr = np.array(YEARS, dtype=np.int16)[year_idx]
nomes_arr = np.array([NOMES[c] for c in CODES], dtype=object)[C2I[code_all]]
tr = pd.DataFrame({'cod_imov': sub.cod_imovel.values[car_all], 'ano': anos_arr,
                   'codigo_destino': code_all, 'classe_destino': nomes_arr,
                   'area_ha': np.round(vals, 3)})
tr = tr.sort_values(['cod_imov', 'ano', 'codigo_destino'])
tr.to_csv(os.path.join(OUT, 'conversoes_codigo_por_car.csv'), index=False)
print('conversoes_codigo_por_car.csv:', tr.shape)

# agregados por bioma/UF/município
bio = pd.read_csv(os.path.join(OUT, 'car_bioma.csv'), dtype={'cod_imov': str})[['cod_imov', 'bioma']]
mun = sub[['cod_imovel', 'municipio', 'uf']].rename(columns={'cod_imovel': 'cod_imov'})
t2 = tr.merge(mun, on='cod_imov', how='left').merge(bio, on='cod_imov', how='left')
def agg(df, by):
    g = df.groupby([by, 'ano', 'codigo_destino', 'classe_destino'])['area_ha'].sum().reset_index()
    return [{'recorte': str(r[0]), 'ano': int(r.ano), 'codigo': int(r.codigo_destino),
             'classe': r.classe_destino, 'ha': round(float(r.area_ha), 1)} for r in g.itertuples(index=False)]
out = {'regiao': agg(t2.assign(rec='regiao'), 'rec'),
       'biomas': {}, 'ufs': {}, 'municipios': {}}
for b, d in t2.groupby('bioma'):
    out['biomas'][str(b)] = agg(d.assign(rec=str(b)), 'rec')
for u, d in t2.groupby('uf'):
    out['ufs'][str(u)] = agg(d.assign(rec=str(u)), 'rec')
for m, d in t2.groupby('municipio'):
    out['municipios'][str(m)] = agg(d.assign(rec=str(m)), 'rec')
json.dump(out, open(os.path.join(DOCS, 'agg_conversoes_codigo.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('agg_conversoes_codigo.json %.1f MB' % (os.path.getsize(os.path.join(DOCS, 'agg_conversoes_codigo.json')) / 1e6))
print('CONCLUIDO em %.0f min' % ((time.time() - t_all) / 60))
