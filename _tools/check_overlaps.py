"""Quantifica sobreposições entre CARs ativos (o motor antigo atribuía pixels ao primeiro)."""
import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import geopandas as gpd, shapely, numpy as np, pandas as pd

ROOT = r'C:\Users\anaca\Desktop\WWF'
cars = gpd.read_file(ROOT + r'\CAR_Cabeceiras', layer='CAR_Cabeceiras').drop_duplicates('cod_imovel')
cars = cars[cars.ind_status == 'AT'].to_crs(5880)
cars['area_ha'] = cars.area / 1e4
cars = cars[cars.area_ha >= 0.5].reset_index(drop=True)
cars['g'] = shapely.set_precision(shapely.simplify(cars.geometry.values, 20.0), 1.0)
cars = cars[shapely.is_valid(cars.g.values)].reset_index(drop=True)
n = len(cars)
print('CARs AT:', n)
g = cars.g.values
tree = shapely.STRtree(g)
pairs = tree.query(g, predicate='intersects')
i0, i1 = pairs
keep = i0 < i1
i0, i1 = i0[keep], i1[keep]
print('pares que se tocam:', len(i0))
inter = shapely.area(shapely.intersection(g[i0], g[i1])) / 1e4
area = cars.area_ha.values
frac0 = inter / area[i0]
frac1 = inter / area[i1]
sig = inter > 0.5  # > 0,5 ha
print('pares com interseção >0,5 ha:', int(sig.sum()))
# CARs cuja área é >10% coberta por outro CAR
cov = np.zeros(n)
for a, b, f0, f1, s in zip(i0, i1, frac0, frac1, sig):
    if s:
        cov[a] += min(1.0, f0); cov[b] += min(1.0, f1)
print('CARs com sobreposição >0:', int((cov > 0).sum()), '(%.1f%%)' % (100 * (cov > 0).mean()))
print('CARs com sobreposição >10% da área:', int((cov > 0.10).sum()), '(%.1f%%)' % (100 * (cov > 0.10).mean()))
print('CARs com sobreposição >50%:', int((cov > 0.50).sum()), '(%.1f%%)' % (100 * (cov > 0.50).mean()))
print('área total dos CARs:', round(area.sum()/1e6, 2), 'milhões ha')
