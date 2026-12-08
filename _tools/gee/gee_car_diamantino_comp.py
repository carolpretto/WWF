import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import ee, geopandas as gpd

ee.Initialize(project='anapretto')
COD = 'MT-5103502-BA7772371F76447FB987114F652E9D75'
d = gpd.read_file(r'C:\Users\anaca\Desktop\WWF\CAR_MT\AREA_IMOVEL_1.shp')
row = d[d.cod_imovel.astype(str).str.upper() == COD].to_crs(4326)
geom = ee.Geometry(row.geometry.iloc[0].__geo_interface__)
print('área GEE (ha):', round(geom.area().getInfo()/1e4, 1))

cov = ee.Image('projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_coverage_v3')
CLASSES = {3:'Formação Florestal', 4:'Formação Savânica', 12:'Formação Campestre', 15:'Pastagem',
           21:'Mosaico de Usos', 25:'Outra área não vegetada', 39:'Soja', 41:'Outras lavouras temporárias',
           9:'Silvicultura', 33:'Rio/Lago/Oceano'}
for y in (1985, 2000, 2025):
    b = cov.select(f'classification_{y}')
    means = ee.Image.cat([b.eq(c).rename(str(c)) for c in CLASSES])
    fc = means.reduceRegions(ee.FeatureCollection([ee.Feature(geom)]), ee.Reducer.mean(), 30, tileScale=4)
    p = fc.first().getInfo()['properties']
    print(y, {CLASSES[int(k)]: round(v*geom.area().getInfo()/1e4, 1) for k, v in p.items() if v and v > 0.001})
