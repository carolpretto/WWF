"""Área dos CARs com e sem sobreposição (para todos os imóveis do recorte).
  area_cadastro_ha      = área integral do polígono (com sobreposição)
  area_sobreposta_ha    = área coberta por outros CARs (união das interseções)
  area_sem_sobreposicao_ha = area_cadastro - area_sobreposta
  pct_sobreposta, n_sobreposicoes
Saída: entregas/tabelas/areas_por_car.csv
"""
import io, sys, time
from collections import defaultdict
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import geopandas as gpd, shapely, numpy as np, pandas as pd

ROOT = r'C:\Users\anaca\Desktop\WWF'
OUT = ROOT + r'\entregas\tabelas'

cars = gpd.read_file(ROOT + r'\CAR_Cabeceiras', layer='CAR_Cabeceiras').drop_duplicates('cod_imovel').to_crs(5880)
cars['cod_imovel'] = cars.cod_imovel.astype(str).str.upper()
cars['area_ha'] = shapely.area(cars.geometry.values) / 1e4
cars = cars[cars.area_ha >= 0.5].reset_index(drop=True)
cars['g'] = shapely.set_precision(shapely.simplify(cars.geometry.values, 1.0), 1.0)
cars = cars[shapely.is_valid(cars.g.values)].reset_index(drop=True)
n = len(cars)
print('CARs:', n)

g = cars.g.values
tree = shapely.STRtree(g)
pairs = tree.query(g, predicate='intersects')
i0, i1 = pairs
m = i0 < i1
i0, i1 = i0[m], i1[m]
inter = shapely.intersection(g[i0], g[i1])
keep = shapely.area(inter) > 1.0        # > 1 m²
i0, i1, inter = i0[keep], i1[keep], inter[keep]
print('pares com interseção > 1 m²:', len(i0))

by = defaultdict(list)
for a, b, gi in zip(i0, i1, inter):
    by[a].append(gi); by[b].append(gi)

t0 = time.time()
sobrep = np.zeros(n)
for idx, geoms in by.items():
    sobrep[idx] = shapely.area(shapely.union_all(geoms))
    if idx % 20000 == 0:
        print('  %d/%d | %.1f min' % (idx, n, (time.time() - t0) / 60), flush=True)

area_g = shapely.area(g)
sobrep = np.minimum(sobrep, area_g)   # precisão: interseção não pode exceder o polígono

out = pd.DataFrame({
    'cod_imov': cars.cod_imovel.values,
    'municipio': cars.municipio.values,
    'uf': cars.uf.values,
    'status': cars.ind_status.values,
    'area_cadastro_ha': (area_g / 1e4).round(2),
    'area_sobreposta_ha': (sobrep / 1e4).round(2),
    'area_sem_sobreposicao_ha': ((area_g - sobrep) / 1e4).round(2),
    'pct_sobreposta': (100 * sobrep / area_g).round(2),
    'n_sobreposicoes': [len(by.get(i, [])) for i in range(n)],
})
out.to_csv(OUT + r'\areas_por_car.csv', index=False, encoding='utf-8-sig')
print('ok:', out.shape, '| %.1f min' % ((time.time() - t0) / 60))
print(out[['area_cadastro_ha', 'area_sobreposta_ha', 'pct_sobreposta']].describe().round(2).to_string())
print('CARs com sobreposição > 0,5 ha:', int((out.area_sobreposta_ha > 0.5).sum()))


