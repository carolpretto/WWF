"""Exporta rasters Col.11 (cobertura 1985-2025 + vigor 2000-2025) para o Drive
na grade Albers (EPSG:5880, 30 m) do bbox de interesse — UMA varredura por ano-bloco.
Todo o resto da análise é derivado localmente."""
import io, sys, os, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import geopandas as gpd
import shapely
import ee

ee.Initialize(project='anapretto-510216')

COVIMG = ee.Image('projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_coverage_v3')
VIGIMG = ee.Image('projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_pasture_vigor_v1')

# bbox = união paisagem ∪ CARs
sub = gpd.read_file(r'C:\Users\anaca\Desktop\WWF\CAR_Cabeceiras', layer='CAR_Cabeceiras')
reg = gpd.read_file(r'C:\Users\anaca\Desktop\WWF\BAP_Cabeceiras_Pantanal\BAP_Cabeceiras_Pantanal.shp').to_crs(4674)
allb = sub.total_bounds
rb = reg.total_bounds
bbox = [min(allb[0], rb[0]) - 0.3, min(allb[1], rb[1]) - 0.3,
        max(allb[2], rb[2]) + 0.3, max(allb[3], rb[3]) + 0.3]
print('bbox:', [round(x, 3) for x in bbox])
aoi = ee.Geometry.Rectangle(bbox)
print('tamanho bbox: %.1f graus' % ((bbox[2] - bbox[0]) * (bbox[3] - bbox[1])))

# clip na união dos CARs + região (economiza 2/3 dos pixels exportados)
foot = json.load(open(r'C:\Users\anaca\Desktop\WWF\_tools\footprint_cabeceiras.json'))
foot_g = ee.Geometry(foot)

YEARS_PER_TIF = 3

# cobertura: classe 0 não-observado, 1..91 valores validos
for band0 in range(1985, 2026, YEARS_PER_TIF):
    years = list(range(band0, min(band0 + YEARS_PER_TIF, 2026)))
    img = ee.Image.cat([COVIMG.select(f'classification_{y}').toInt8().unmask(0) for y in years]).clip(foot_g)
    desc = f'cov_c11_{years[0]}_{years[-1]}'
    ee.batch.Export.image.toDrive(image=img, description=desc, folder='GEE_Cabeceiras',
                                  region=aoi, crs='EPSG:5880', scale=30, maxPixels=1e13).start()
    print('export:', desc, flush=True)

# vigor: unmask(-99) deixa explícito o "sem classificação"
for band0 in range(2000, 2026, YEARS_PER_TIF):
    years = list(range(band0, min(band0 + YEARS_PER_TIF, 2026)))
    img = ee.Image.cat([VIGIMG.select(f'classification_{y}').toInt8().unmask(-99) for y in years]).clip(foot_g)
    desc = f'vig_c11_{years[0]}_{years[-1]}'
    ee.batch.Export.image.toDrive(image=img, description=desc, folder='GEE_Cabeceiras',
                                  region=aoi, crs='EPSG:5880', scale=30, maxPixels=1e13).start()
    print('export:', desc, flush=True)
print('TODAS AS EXPORTS DE RASTER SUBMETIDAS')
