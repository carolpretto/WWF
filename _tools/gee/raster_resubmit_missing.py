"""Reenvia os 12 rasters faltantes no projeto GEE informado (default: mestrado-manejo).
Já prontos (não reenviar): cov_c11_1985_1987 ... cov_c11_2015_2017 (11 tifs)."""
import io, sys, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import ee

PROJECT = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else 'mestrado-manejo'
ee.Initialize(project=PROJECT)

COVIMG = ee.Image('projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_coverage_v3')
VIGIMG = ee.Image('projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_pasture_vigor_v1')

foot = json.load(open(r'C:\Users\anaca\Desktop\WWF\_tools\footprint_cabeceiras.json'))
foot_g = ee.Geometry(foot)
aoi = ee.Geometry.Rectangle([-60.109, -22.602, -52.821, -13.752])

MISSING_COV = [(2018, 2020), (2021, 2023), (2024, 2025)]
MISSING_VIG = [(2000, 2002), (2003, 2005), (2006, 2008), (2009, 2011), (2012, 2014),
               (2015, 2017), (2018, 2020), (2021, 2023), (2024, 2025)]

def years(a, b):
    return list(range(a, b + 1))

for a, b in MISSING_COV:
    ys = years(a, b)
    img = ee.Image.cat([COVIMG.select(f'classification_{y}').toInt8().unmask(0) for y in ys]).clip(foot_g)
    d = f'cov_c11_{a}_{b}'
    ee.batch.Export.image.toDrive(image=img, description=d, folder='GEE_Cabeceiras',
                                  region=aoi, crs='EPSG:5880', scale=30, maxPixels=1e13).start()
    print('enviado:', d, flush=True)

for a, b in MISSING_VIG:
    ys = years(a, b)
    img = ee.Image.cat([VIGIMG.select(f'classification_{y}').toInt8().unmask(-99) for y in ys]).clip(foot_g)
    d = f'vig_c11_{a}_{b}'
    ee.batch.Export.image.toDrive(image=img, description=d, folder='GEE_Cabeceiras',
                                  region=aoi, crs='EPSG:5880', scale=30, maxPixels=1e13).start()
    print('enviado:', d, flush=True)

print('TOTAL 12 EXPORTS SUBMETIDAS NO PROJETO', PROJECT)
