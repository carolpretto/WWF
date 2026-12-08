import io, sys, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import geopandas as gpd
import shapely
import numpy as np

sub = gpd.read_file(r'C:\Users\anaca\Desktop\WWF\CAR_Cabeceiras', layer='CAR_Cabeceiras')
sub = sub.drop_duplicates('cod_imovel')
reg = gpd.read_file(r'C:\Users\anaca\Desktop\WWF\BAP_Cabeceiras_Pantanal\BAP_Cabeceiras_Pantanal.shp').to_crs(4674)

g = sub.geometry.values
g = shapely.make_valid(g)
bx = shapely.bounds(g)
bx = shapely.bounds(g)
lo, la = bx[:, 0], bx[:, 1]
ok = shapely.is_valid(g) & (~shapely.is_empty(g)) & (lo > -75) & (la < -12) & (lo < -40) & (la > -35)
print('geoms ok: %d / %d' % (ok.sum(), len(g)))
bad = (~ok).sum()
g = g[ok]

# area em 5880 das válidas
areas = gpd.GeoSeries(g, crs=4674).to_crs(5880).area / 1e4
ok2 = (areas > 0.5) & (areas < 500000)   # >0,5 ha e < 500 mil ha
g = g[ok2]
print('pos-filtro area: %d | soma km2: %.0f' % (len(g), areas[ok2].sum() / 100))

garr = np.empty(len(g) + 1, dtype=object)
garr[:-1] = g
garr[-1] = reg.union_all().buffer(0)
foot_raw = shapely.union_all(garr)
foot = shapely.simplify(shapely.set_precision(foot_raw, 0.00001), 0.0002, preserve_topology=True)
bb = shapely.bounds(foot)
print('bbox final: [%.3f %.3f %.3f %.3f] | pontos %d | km2 %.0f' % (
    bb[0], bb[1], bb[2], bb[3],
    sum(len(p.exterior.coords) for p in (foot.geoms if foot.geom_type == 'MultiPolygon' else [foot])),
    gpd.GeoSeries([foot], crs=4674).to_crs(5880).area.iloc[0] / 1e6))
json.dump(shapely.geometry.mapping(foot), open(r'C:\Users\anaca\Desktop\WWF\_tools\footprint_cabeceiras.json', 'w'))
print('geoms descartadas (bad+area):', bad + (~ok2).sum())
