"""Vigor por TERRITÓRIO (polígono inteiro): 3 biomas + MT/MS.
Histograma das 3 classes de vigor por ano (2000-2025) a 250 m, via GEE.
"""
import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import geopandas as gpd
import shapely
import ee

ROOT = r'C:\Users\anaca\Desktop\WWF'
ee.Initialize(project='anapretto')
VIG = ee.Image('projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_pasture_vigor_v1')
YEARS = list(range(2000, 2026))

def submit(level, name, geom):
    img = VIG.select([f'classification_{y}' for y in YEARS])
    red = img.reduceRegion(
        reducer=ee.Reducer.frequencyHistogram().forEachBand(img),
        geometry=ee.Geometry(shapely.simplify(geom, 500).__geo_interface__),
        scale=250, crs='EPSG:5880', maxPixels=1e13, tileScale=16)
    feat = ee.Feature(None, red)
    desc = f'vterr_{level}_{name}'
    ee.batch.Export.table.toDrive(collection=ee.FeatureCollection([feat]),
                                  description=desc, folder='GEE_Cabeceiras', fileFormat='CSV').start()
    print('enviado:', desc, flush=True)

bio = gpd.read_file(ROOT + r'\_refs\Biomas250\lm_bioma_250.shp').to_crs(5880)
for nm, slug in [('Amazônia', 'Amazonia'), ('Cerrado', 'Cerrado'), ('Pantanal', 'Pantanal')]:
    g = bio.loc[bio.Bioma == nm, 'geometry'].union_all().buffer(0)
    submit('bio', slug, g)

uf = gpd.read_file(ROOT + r'\_refs\BR_UF_2022\BR_UF_2022.shp').to_crs(5880)
for sig in ['MT', 'MS']:
    g = uf.loc[uf.SIGLA_UF == sig, 'geometry'].union_all().buffer(0)
    submit('uf', sig, g)
print('CONCLUIDO (5 tarefas)')
