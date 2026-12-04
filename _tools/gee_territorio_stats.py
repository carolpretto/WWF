"""Estatísticas gerais do MapBiomas para TERRITÓRIOS INTEIROS (não só CARs):
  biomas (3), estados (MT, MS) e 7 municípios prioritários.
Para cada unidade: histograma de classes por ano (1985-2025) a 250 m, exportado em tabela.
Uso: python gee_territorio_stats.py [--only bio|uf|mun|all]
"""
import io, sys, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import geopandas as gpd
import shapely
import ee

ROOT = r'C:\Users\anaca\Desktop\WWF'
ARGS = sys.argv[1:]
ONLY = ARGS[ARGS.index('--only') + 1] if '--only' in ARGS else 'all'
ee.Initialize(project='anapretto')
COV = ee.Image('projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_coverage_v3')
YEARS = list(range(1985, 2026))

def slug(s):
    import re, unicodedata
    s = unicodedata.normalize('NFKD', str(s)).encode('ascii', 'ignore').decode()
    return re.sub(r'[^A-Za-z0-9]+', '_', s).strip('_')

def submit(level, name, geom):
    img = COV.select([f'classification_{y}' for y in YEARS])
    red = img.reduceRegion(
        reducer=ee.Reducer.frequencyHistogram().forEachBand(img),
        geometry=ee.Geometry(shapely.simplify(geom, 500).__geo_interface__),
        scale=250, crs='EPSG:5880', maxPixels=1e13, tileScale=16)
    feat = ee.Feature(None, red)
    desc = f'terr_{level}_{slug(name)[:40]}'
    ee.batch.Export.table.toDrive(collection=ee.FeatureCollection([feat]),
                                  description=desc, folder='GEE_Cabeceiras',
                                  fileFormat='CSV').start()
    print('enviado:', desc)

# biomas
if ONLY in ('all', 'bio'):
    bio = gpd.read_file(ROOT + r'\_refs\Biomas250\lm_bioma_250.shp').to_crs(5880)
    for nm in ['Amazônia', 'Cerrado', 'Pantanal']:
        g = bio.loc[bio.Bioma == nm, 'geometry'].union_all().buffer(0)
        submit('bio', nm, g)

# estados
if ONLY in ('all', 'uf'):
    uf = gpd.read_file(ROOT + r'\_refs\BR_UF_2022\BR_UF_2022.shp').to_crs(5880)
    for sig in ['MT', 'MS']:
        g = uf.loc[uf.SIGLA_UF == sig, 'geometry'].union_all().buffer(0)
        submit('uf', sig, g)

# municípios prioritários
if ONLY in ('all', 'mun'):
    mun = gpd.read_file(ROOT + r'\_refs\MT_Municipios_2022\MT_Municipios_2022.shp').to_crs(5880)
    alvo = ['Araputanga', 'Barra do Bugres', 'Cáceres', 'Denise',
            "Lambari D'Oeste", "Mirassol d'Oeste", 'Porto Estrela']
    for nm in alvo:
        row = mun[mun.NM_MUN.str.lower() == nm.lower()]
        if len(row) == 0:
            print('NAO ENCONTRADO:', nm); continue
        submit('mun', nm, row['geometry'].union_all().buffer(0))
print('CONCLUIDO ENVIO:', ONLY)
