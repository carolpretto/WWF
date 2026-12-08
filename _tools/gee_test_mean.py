"""Teste 2: composiÃ§Ã£o 2025 por mÃ©dia (8 bandas) para todos os 276 CARs simplificados."""
import io, sys, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import ee, geopandas as gpd, pandas as pd
import numpy as np

ee.Initialize(project='anapretto')
ROOT = r'C:\Users\anaca\Desktop\WWF'

lista = pd.read_excel(ROOT + r'\CAR_faltante_LAPIG.ods', engine='odf')
cod = set(lista.iloc[:, 0].astype(str).str.strip().str.upper()); cod.discard('CAR')
cod.add('MT-5103502-BA7772371F76447FB987114F652E9D75')

cars = gpd.read_file(ROOT + r'\CAR_Cabeceiras', layer='CAR_Cabeceiras').drop_duplicates('cod_imovel')
cars['cod_imovel'] = cars['cod_imovel'].astype(str).str.upper()
sub = cars[cars.cod_imovel.isin(cod)].to_crs(4326)
# Diamantino
d = gpd.read_file(ROOT + r'\CAR_MT\AREA_IMOVEL_1.shp')
dd = d[d.cod_imovel.astype(str).str.upper() == 'MT-5103502-BA7772371F76447FB987114F652E9D75'].to_crs(4326)
sub = gpd.GeoDataFrame(gpd.pd.concat([sub[['cod_imovel', 'geometry']], dd[['cod_imovel', 'geometry']]]), crs=4326)
print('features:', len(sub))

feats = [ee.Feature(ee.Geometry(g.simplify(0.0001).__geo_interface__), {'cod': c})
         for c, g in zip(sub.cod_imovel, sub.geometry)]
FC = ee.FeatureCollection(feats)

cov = ee.Image('projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_coverage_v3')
GRUPOS = {
 'pastagem': [15], 'soja': [39], 'outras_culturas': [20, 35, 40, 41, 46, 47, 48, 62],
 'silvicultura': [9], 'mosaico': [21],
 'vegetacao_nativa': [1, 3, 4, 5, 6, 7, 10, 11, 12, 49, 50, 77, 84],
 'demais': [23, 24, 25, 26, 29, 30, 31, 32, 33, 75, 91]}
b2015 = cov.select('classification_2025')
bands = []
for gi, (k, cs) in enumerate(GRUPOS.items(), start=1):
    bands.append(b2015.remap(cs, [1] * len(cs), 0).rename(f'{k}_2025'))
img = ee.Image.cat(bands)

t0 = time.time()
fc = img.reduceRegions(collection=FC, reducer=ee.Reducer.mean(), scale=30, tileScale=4)
info = fc.getInfo()
print('consulta: %.0f s | features: %d' % (time.time() - t0, len(info['features'])))
for f in info['features'][:2] + [x for x in info['features'] if x['properties']['cod'].endswith('EEC9DDA812264463BF9D18FDC1C0056D')]:
    p = f['properties']
    print(p['cod'], {k: round((p.get(f'{k}_2025') or 0) * 9005.7, 1) for k in GRUPOS})

