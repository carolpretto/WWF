import io, sys, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import geopandas as gpd
import shapely

foot = json.load(open(r'C:\Users\anaca\Desktop\WWF\_tools\footprint_cabeceiras.json'))
g = shapely.geometry.shape(foot)
print('tipo:', g.geom_type, '| pontos:', sum(len(p.exterior.coords) for p in (g.geoms if g.geom_type == 'MultiPolygon' else [g])))
gs = gpd.GeoSeries([g], crs=4674)
a5880 = gs.to_crs(5880).area.iloc[0]
print('area 5880 (km2): %.1f' % (a5880 / 1e6))
b = gs.total_bounds
print('bbox 4674:', [round(x, 3) for x in b])

sub = gpd.read_file(r'C:\Users\anaca\Desktop\WWF\CAR_Cabeceiras', layer='CAR_Cabeceiras')
sub = sub.drop_duplicates('cod_imovel')
s5880 = sub.to_crs(5880)
areas = s5880.area / 1e4
print('soma area CARs (km2): %.0f' % (areas.sum() / 100),
      '| media ha: %.0f' % areas.mean(),
      '| p90 ha: %.0f' % areas.quantile(0.9))
reg = gpd.read_file(r'C:\Users\anaca\Desktop\WWF\BAP_Cabeceiras_Pantanal\BAP_Cabeceiras_Pantanal.shp').to_crs(5880)
print('area paisagem (km2): %.0f' % (reg.area.sum() / 1e6), '| attr area_ha do shape:', float(gpd.read_file(r'C:\Users\anaca\Desktop\WWF\BAP_Cabeceiras_Pantanal\BAP_Cabeceiras_Pantanal.shp')['area_ha'].iloc[0]))
