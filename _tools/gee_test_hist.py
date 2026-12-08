"""Teste: composição por grupo em 2025 para 5 CARs via frequencyHistogram no GEE."""
import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import ee, geopandas as gpd, pandas as pd

ee.Initialize(project='anapretto')
ROOT = r'C:\Users\anaca\Desktop\WWF'
COD = ['MT-5101258-EEC9DDA812264463BF9D18FDC1C0056D',
       'MT-5100102-CA12D901EA854937B82DC1C62F60E070']

cars = gpd.read_file(ROOT + r'\CAR_Cabeceiras', layer='CAR_Cabeceiras').drop_duplicates('cod_imovel')
cars['cod_imovel'] = cars['cod_imovel'].astype(str).str.upper()
sel = cars[cars.cod_imovel.isin(COD)].to_crs(4326)

feats = ee.FeatureCollection([
    ee.Feature(ee.Geometry(r.geometry.__geo_interface__), {'cod': r.cod_imovel})
    for r in sel.itertuples()])

cov = ee.Image('projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_coverage_v3')

GRUPOS = {
 'pastagem': [15],
 'soja': [39],
 'outras_culturas': [20, 35, 40, 41, 46, 47, 48, 62],
 'silvicultura': [9],
 'mosaico': [21],
 'vegetacao_nativa': [1, 3, 4, 5, 6, 7, 10, 11, 12, 49, 50, 77, 84],
 'demais': [23, 24, 25, 26, 29, 30, 31, 32, 33, 75, 91],
}
frm, to = [], []
for gi, (k, cs) in enumerate(GRUPOS.items(), start=1):
    frm += cs; to += [gi] * len(cs)

g2025 = cov.select('classification_2025').remap(frm, to, 8).rename('g_2025')

fc = g2025.reduceRegions(collection=feats, reducer=ee.Reducer.frequencyHistogram(), scale=30, tileScale=4)
info = fc.getInfo()
for f in info['features']:
    p = f['properties']
    print(p['cod'])
    hist = p.get('histogram') or {}
    print('  ', {k: round(v * 0.09, 1) for k, v in hist.items()})
