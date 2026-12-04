"""Exporta TABELAS por CAR a partir do produto de vigor do MapBiomas (sem rasters):
  vigtrans_XX : matriz 3x3 de vigor entre anos consecutivos (2000->2001 ... 2024->2025)
  vigconv_XX  : vigor no ano anterior em conversões pasto -> grupo (2001..2025)
Uso: python gee_vig_transitions.py [--only trans|conv] [--max N]
"""
import io, sys, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import geopandas as gpd
import shapely
import ee

ARGS = sys.argv[1:]
ONLY = 'trans'
if '--only' in ARGS:
    ONLY = ARGS[ARGS.index('--only') + 1]
MAXC = None
if '--max' in ARGS:
    MAXC = int(ARGS[ARGS.index('--max') + 1])

ee.Initialize(project='anapretto')
VIG = ee.Image('projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_pasture_vigor_v1')
COV = ee.Image('projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_coverage_v3')
PAST = 15
G = {'soja': [39], 'outras_culturas': [20, 35, 40, 41, 46, 47, 48, 62],
     'vegetacao_nativa': [1, 3, 4, 5, 6, 7, 10, 11, 12, 49, 50, 77, 84],
     'mosaico': [21]}

def vig(y):
    return VIG.select(f'classification_{y}')

def cov(y):
    return COV.select(f'classification_{y}')

# --- CARs ---
sub = gpd.read_file(r'C:\Users\anaca\Desktop\WWF\CAR_Cabeceiras', layer='CAR_Cabeceiras').drop_duplicates('cod_imovel')
sub = sub[sub.ind_status == 'AT'].to_crs(5880)
sub['area_ha'] = sub.area / 1e4
sub = sub[sub.area_ha >= 0.5].reset_index(drop=True)
sub['g'] = shapely.set_precision(shapely.simplify(sub.geometry.values, 20.0), 1.0)
sub = sub[shapely.is_valid(sub.g.values)].reset_index(drop=True)
print('CARs:', len(sub))
sub['cod'] = sub['cod_imovel'].str.slice(0, 50)
sub['mun'] = sub['municipio'].fillna('').str.slice(0, 40)
sub['tipo_'] = sub['ind_tipo'].fillna('')

CHUNK = 4000
nchunks = (len(sub) + CHUNK - 1) // CHUNK
if MAXC:
    nchunks = min(nchunks, MAXC)
print('chunks:', nchunks)

def fc_of(rows):
    return ee.FeatureCollection([
        ee.Feature(ee.Geometry(r.g.__geo_interface__),
                   {'cod_imov': r.cod, 'municipio': r.mun, 'tipo': r.tipo_,
                    'area_ha': float(r.area_ha)})
        for r in rows.itertuples()])

def img_trans():
    bands = [ee.Image.pixelArea().rename('area_car')]
    for y in range(2000, 2025):
        a, b = vig(y), vig(y + 1)
        for ca in (1, 2, 3):
            for cb in (1, 2, 3):
                m = a.eq(ca).And(b.eq(cb))
                bands.append(ee.Image.pixelArea().updateMask(m).rename(f't{y}_{ca}{cb}'))
    return ee.Image.cat(bands)

def img_conv():
    bands = [ee.Image.pixelArea().rename('area_car')]
    for y in range(2001, 2026):
        c0, c1 = cov(y - 1), cov(y)
        past = c0.eq(PAST)
        v0 = vig(y - 1)
        for gname, codes in G.items():
            dest = ee.Image.constant(0)
            for c in codes:
                dest = dest.Or(c1.eq(c))
            conv = past.And(dest)
            for k in (1, 2, 3):
                m = conv.And(v0.eq(k))
                bands.append(ee.Image.pixelArea().updateMask(m).rename(f'c{y}_{gname}_{k}'))
    return ee.Image.cat(bands)

def submit(family, img, describe_prefix):
    for i in range(nchunks):
        rows = sub.iloc[i * CHUNK:(i + 1) * CHUNK]
        fc = fc_of(rows)
        coll = img.reduceRegions(collection=fc, reducer=ee.Reducer.sum().forEachBand(img), scale=30)
        ee.batch.Export.table.toDrive(collection=coll, description=f'{describe_prefix}_{i:02d}',
                                      folder='GEE_Cabeceiras', fileFormat='CSV').start()
        print('enviado:', f'{describe_prefix}_{i:02d}', flush=True)

if ONLY in ('trans', 'both'):
    submit('trans', img_trans(), 'vigtrans')
if ONLY in ('conv', 'both'):
    submit('conv', img_conv(), 'vigconv')
print('CONCLUIDO ENVIO:', ONLY)
