"""Teste de ponta a ponta: tif de cobertura 2018-2020 vs CSVs v1 (p_2018..p_2020)."""
import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import numpy as np
import pandas as pd
import rasterio
import geopandas as gpd
import shapely

TIF = r'C:\Users\anaca\Desktop\WWF\rasters_c11\cov_c11_2018_2020.tif'

with rasterio.open(TIF) as src:
    print('CRS:', src.crs)
    print('tamanho:', src.width, 'x', src.height, '| bandas:', src.count, '| dtype:', src.dtypes[0])
    print('transform:', src.transform)
    print('nodata:', src.nodata)
    print('bounds:', src.bounds)
    # amostra de valores por banda
    win = rasterio.windows.Window(src.width // 2, src.height // 2, 800, 800)
    arr = src.read(window=win)
    for i in range(src.count):
        u, c = np.unique(arr[i], return_counts=True)
        top = sorted(zip(u.tolist(), c.tolist()), key=lambda x: -x[1])[:8]
        print(f'banda {i+1}: min {arr[i].min()} max {arr[i].max()} | top:', top)

# --- CSVs v1 vs tif para os CARs do sample ---
v1 = pd.read_csv(r'C:\Users\anaca\Desktop\WWF\v1_sample.csv', dtype={'cod_imov': str})
cods = set(v1['cod_imov'])
sub = gpd.read_file(r'C:\Users\anaca\Desktop\WWF\CAR_Cabeceiras', layer='CAR_Cabeceiras')
sub = sub.drop_duplicates('cod_imovel')
sub['g'] = shapely.set_precision(sub.simplify(0.0002, preserve_topology=True).geometry.values, 0.00001)
sub = sub[sub.cod_imovel.isin(cods)]
print('CARs do sample encontrados no GPKG:', len(sub))

g = np.array([x for x in sub.g.values], dtype=object)
bx = shapely.bounds(g)
valid = shapely.is_valid(g) & (~shapely.is_empty(g))
print('validos:', valid.sum())

with rasterio.open(TIF) as src:
    xs = (bx[:, 0] + bx[:, 2]) / 2
    # lê a janela que cobre todos (bbox)
    xmin, ymin = bx[:, 0].min(), bx[:, 1].min()
    xmax, ymax = bx[:, 2].max(), bx[:, 3].max()
    from rasterio.windows import from_bounds
    win = from_bounds(xmin, ymin, xmax, ymax, src.transform)
    win = win.round_offsets().round_lengths()
    data = src.read(window=win)
    tr = src.window_transform(win)
    print('janela:', data.shape)

    from rasterio.features import rasterize
    shapes = ((geom, i + 1) for i, (geom, ok) in enumerate(zip(g, valid)) if ok)
    idx = rasterize(shapes, out_shape=(data.shape[1], data.shape[2]), transform=tr,
                    fill=0, dtype='int32')

# area de pasto (15) por CAR e por ano
rows = []
for b, year in enumerate(range(2018, 2021)):
    past = (data[b] == 15) & (idx > 0)
    px_area = 900.0  # 30 x 30 m = 900 m2
    car_idx = idx[past] - 1
    areas = np.bincount(car_idx, minlength=len(sub)) * px_area / 1e4  # ha
    rows.append(pd.Series(areas, index=sub.index, name=f'p_{year}'))

res = pd.concat(rows, axis=1)
res['cod_imov'] = sub['cod_imovel']
m = res.merge(v1[['cod_imov', 'p_2018', 'p_2019', 'p_2020', 'area_ha_s']],
              on='cod_imov', how='inner')
m['v1_2018_ha'] = m['p_2018'] / 1e4
m['v1_2019_ha'] = m['p_2019'] / 1e4
m['v1_2020_ha'] = m['p_2020'] / 1e4
for y in (2018, 2019, 2020):
    a, b2 = m[f'p_{y}'], m[f'v1_{y}_ha']
    dif = (a - b2).abs()
    print(f'{y}: pares {len(m)} | correlacao {a.corr(b2):.4f} | dif media {dif.mean():.2f} ha | dif mediana {dif.median():.2f} ha | dif max {dif.max():.1f} ha')
print('exemplos:')
print(m[['cod_imov', 'p_2018', 'v1_2018_ha', 'p_2020', 'v1_2020_ha', 'area_ha_s']].head(6).to_string(index=False))
