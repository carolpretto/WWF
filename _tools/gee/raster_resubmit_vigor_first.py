"""Reenvia rasters no projeto da conta nova — VIGOR primeiro, cobertura depois.
Uso: python raster_resubmit_vigor_first.py <project_id>

Ordem:
  1) 9 tifs de vigor 2000-2025
  2) cov_c11_2024_2025
  (cov_c11_2021_2023 fica rodando no mestrado-manejo; só reenviar se pedido)
"""
import io, sys, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import ee

if len(sys.argv) < 2:
    print('informe o project id: python raster_resubmit_vigor_first.py <project>')
    sys.exit(1)
PROJECT = sys.argv[1]
INCLUDE_2021 = '--com-2021' in sys.argv
ee.Initialize(project=PROJECT)

COVIMG = ee.Image('projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_coverage_v3')
VIGIMG = ee.Image('projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_pasture_vigor_v1')
foot = json.load(open(r'C:\Users\anaca\Desktop\WWF\_tools\footprint_cabeceiras.json'))
foot_g = ee.Geometry(foot)
aoi = ee.Geometry.Rectangle([-60.109, -22.602, -52.821, -13.752])

VIG = [(2000, 2002), (2003, 2005), (2006, 2008), (2009, 2011), (2012, 2014),
       (2015, 2017), (2018, 2020), (2021, 2023), (2024, 2025)]
COV = [(2024, 2025)] + ([(2021, 2023)] if INCLUDE_2021 else [])

def submit(img_src, a, b, unmask_val, prefix):
    ys = list(range(a, b + 1))
    img = ee.Image.cat([img_src.select(f'classification_{y}').toInt8().unmask(unmask_val) for y in ys]).clip(foot_g)
    d = f'{prefix}_{a}_{b}'
    ee.batch.Export.image.toDrive(image=img, description=d, folder='GEE_Cabeceiras',
                                  region=aoi, crs='EPSG:5880', scale=30, maxPixels=1e13).start()
    print('enviado:', d, flush=True)

print('=== VIGOR (prioridade) ===')
for a, b in VIG:
    submit(VIGIMG, a, b, -99, 'vig_c11')
print('=== COBERTURA ===')
for a, b in COV:
    submit(COVIMG, a, b, 0, 'cov_c11')
print('TOTAL ENVIADO NO PROJETO', PROJECT)
