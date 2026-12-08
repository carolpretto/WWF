"""Teste: dá para calcular o CAR de Diamantino (fora do recorte) via GEE interativo,
mesmo com o projeto em modo restrito? Uma feição, 227 ha."""
import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import ee, geopandas as gpd

ee.Initialize(project='anapretto')
COD = 'MT-5103502-BA7772371F76447FB987114F652E9D75'
d = gpd.read_file(r'C:\Users\anaca\Desktop\WWF\CAR_MT\AREA_IMOVEL_1.shp')
row = d[d.cod_imovel.astype(str).str.upper() == COD].to_crs(4326)
geom = row.geometry.iloc[0].__geo_interface__
feat = ee.Feature(ee.Geometry(geom), {'cod': COD})

cov = ee.Image('projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_coverage_v3')
vig = ee.Image('projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_pasture_vigor_v1')

# pastagem por ano (classe 15) e vigor por ano
cov_bands = [f'classification_{y}' for y in range(1985, 2026)]
vig_bands = [f'classification_{y}' for y in range(2000, 2026)]
img = cov.select(cov_bands).eq(15).rename([f'p_{y}' for y in range(1985, 2026)]).addBands(
    vig.select(vig_bands).rename([f'v_{y}' for y in range(2000, 2026)]))
try:
    fc = img.reduceRegions(collection=ee.FeatureCollection([feat]), reducer=ee.Reducer.mean(), scale=30, tileScale=4)
    val = fc.getInfo()
    props = val['features'][0]['properties']
    print('OK — propriedades calculadas:', len(props))
    for k in list(props)[:6]:
        print(' ', k, props[k])
except Exception as e:
    print('FALHOU:', str(e)[:400])
