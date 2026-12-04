"""Exporta vigor em tarefas leves: UM ano por tif.
Uso: python export_vig_single_years.py 2017 2018 2019 2020
"""
import io, sys, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import ee

YEARS = [int(a) for a in sys.argv[1:]] or [2017, 2018, 2019, 2020]
PROJECT = 'anapretto'
ee.Initialize(project=PROJECT)

VIG = ee.Image('projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_pasture_vigor_v1')
foot = ee.Geometry(json.load(open(r'C:\Users\anaca\Desktop\WWF\_tools\footprint_cabeceiras.json')))
aoi = ee.Geometry.Rectangle([-60.109, -22.602, -52.821, -13.752])

for y in YEARS:
    img = VIG.select(f'classification_{y}').toInt8().unmask(-99).clip(foot)
    d = f'vig_c11_{y}'
    ee.batch.Export.image.toDrive(image=img, description=d, folder='GEE_Cabeceiras',
                                  region=aoi, crs='EPSG:5880', scale=30, maxPixels=1e13).start()
    print('enviado:', d, flush=True)
print('TOTAL:', len(YEARS), 'tarefas leves')
