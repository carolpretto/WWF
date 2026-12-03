"""Driver v2 — especificação 'Análise da dinâmica das pastagens nas regiões de
cabeceiras de MT' (MapBiomas Col. 11, 30 m).
Fase 1 (item 1+2): área anual de pastagem 1985-2025 (permanência/ganho/perda)
+ vigor por classe/sem classe 2000-2025, por CAR (FULL e DENTRO) e por região.
"""
import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import geopandas as gpd
import pandas as pd
import shapely
import ee

TEST = '--test' in sys.argv
RUN = any(a.startswith('--phase') for a in sys.argv)
PHASE = next((a.split('phase')[1].split('=')[0] for a in sys.argv if a.startswith('--phase')), None)

ee.Initialize(project='anapretto-510216')

COVIMG = ee.Image('projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_coverage_v3')
VIGIMG = ee.Image('projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_pasture_vigor_v1')
PAST = 15

def cov_b(y):
    return COVIMG.select(f'classification_{y}')

def vig_b(y):
    return VIGIMG.select(f'classification_{y}')

def area(mask, name):
    return ee.Image.pixelArea().updateMask(mask).rename(name)

# ---------- geometrias ----------
sub = gpd.read_file(r'C:\Users\anaca\Desktop\WWF\CAR_Cabeceiras', layer='CAR_Cabeceiras')
sub = sub.drop_duplicates('cod_imovel')

def sanitize(g):
    if g is None or g.is_empty:
        return None
    if not g.is_valid:
        g = shapely.make_valid(g)
    if g.geom_type == 'MultiPolygon':
        parts = [p for p in g.geoms if p.area > 1e-10 and len(p.exterior.coords) >= 4]
        if not parts:
            return None
        g = shapely.MultiPolygon(parts)
    elif g.geom_type == 'Polygon' and (g.area <= 1e-10 or len(g.exterior.coords) < 4):
        return None
    return g

sub['geom_s'] = shapely.set_precision(sub.simplify(0.0002, preserve_topology=True).geometry.values, 0.00001)
sub['geom_s'] = sub.geom_s.apply(sanitize)
sub = sub[shapely.is_valid(sub.geom_s.values)]
sub = sub[~shapely.is_empty(sub.geom_s.values)]
sub = sub.drop_duplicates('cod_imovel')

reg = gpd.read_file(r'C:\Users\anaca\Desktop\WWF\BAP_Cabeceiras_Pantanal\BAP_Cabeceiras_Pantanal.shp').to_crs(4674)
reg_geom = shapely.set_precision(reg.union_all().buffer(0), 0.00001)
if reg_geom.geom_type == 'MultiPolygon':
    reg_parts = reg_geom.geoms
else:
    reg_parts = [reg_geom]

areas = gpd.GeoSeries(sub.geom_s.values, crs=4674).to_crs(5880).area / 10000.0
sub['area_ha'] = areas.round(1)
inter = gpd.GeoSeries(shapely.intersection(sub.geom_s.values, reg_geom), crs=4674)
inter = inter.apply(sanitize)
sub['area_int_ha'] = (gpd.GeoSeries(inter.values, crs=4674).to_crs(5880).area / 10000.0).round(1)
sub['dentro'] = (sub.area_ha - sub.area_int_ha) > 1.0
n_dentro = int(sub.dentro.sum())
print('CARs:', len(sub), '| com porção dentro <100%:', n_dentro)

cx = sub.geom_s.centroid.x.round(1)
cy = sub.geom_s.centroid.y.round(1)
sub['cell'] = cx.astype(str) + '|' + cy.astype(str)
sub = sub.sort_values(['cell', 'cod_imovel']).reset_index(drop=True)

CHUNK = 4000
N = len(sub)
CHUNKS = 1 if TEST else (N + CHUNK - 1) // CHUNK
print('chunks:', CHUNKS)

# ---------- imagem fase 1 ----------
def fase1_image():
    bands = [ee.Image.pixelArea().rename('area_car')]
    for y in range(1985, 2026):
        b = area(cov_b(y).eq(PAST), f'p_{y}')
        if 1985 < y <= 2025:
            prev = cov_b(y - 1)
            cur = cov_b(y)
            past_cur = cur.eq(PAST)
            past_prev = prev.eq(PAST)
            bands.append(area(past_cur.And(past_prev.Not()), f'g_{y}'))
            bands.append(area(past_prev.And(past_cur.Not()), f'l_{y}'))
        if 2000 <= y <= 2025:
            v = vig_b(y).unmask(-1)
            for cls in (1, 2, 3):
                bands.append(area(cov_b(y).eq(PAST).And(v.eq(cls)), f'v{y}_{cls}'))
            bands.append(area(cov_b(y).eq(PAST).And(v.le(0)), f'v{y}_4'))
    return ee.Image.cat(bands)

# ---------- FCs ----------
def fc_region():
    area_reg = float(gpd.GeoSeries([reg_geom], crs=4674).to_crs(5880).area.sum() / 10000)
    f = ee.Feature(ee.Geometry(shapely.set_precision(reg_geom, 0.00001).__geo_interface__), {
        'cod_imov': 'REGIAO_CABECEIRAS', 'municipio': '', 'uf': '',
        'status': '', 'tipo': '', 'area': area_reg, 'part': 'FULL'})
    return ee.FeatureCollection([f])

img1 = fase1_image()
print('bands fase 1:', img1.bandNames().size().getInfo())

# ---------- pré-submissão ----------
if TEST:
    fc = fc_car(sub.iloc[:5], 'FULL', 'geom_s')
    out = img1.reduceRegions(collection=fc, reducer=ee.Reducer.sum().forEachBand(img1), scale=30).limit(1).getInfo()
    p = out['features'][0]['properties']
    print({k: round(v) if isinstance(v, (int, float)) else v for k, v in list(p.items())[:10]})
    print('p2025:', round(p.get('p_2025', 0)), '| g2025:', round(p.get('g_2025', 0)),
          '| l2025:', round(p.get('l_2025', 0)), '| v2025_1..4:',
          [round(p.get(f'v2025_{c}', 0)) for c in (1,2,3,4)])
    sys.exit(0)

if not RUN:
    sys.exit(0)

# ---------- envio ----------
if PHASE in (None, '1'):
    for i in range(CHUNKS):
        rows = sub.iloc[i * CHUNK:(i + 1) * CHUNK]
        feats = []
        for _, r in rows.iterrows():
            feats.append(ee.Feature(ee.Geometry(r.geom_s.__geo_interface__), {
                'cod_imov': r['cod_imovel'], 'municipio': r['municipio'], 'uf': r['uf'],
                'status': r['ind_status'], 'tipo': r['ind_tipo'], 'area': float(r['area_ha']), 'part': 'FULL'}))
            if r['dentro']:
                gi = r['geom_s'].intersection(reg_geom)
                if gi.area > 1e-10:
                    feats.append(ee.Feature(ee.Geometry(gi.__geo_interface__), {
                        'cod_imov': r['cod_imovel'], 'municipio': r['municipio'], 'uf': r['uf'],
                        'status': r['ind_status'], 'tipo': r['ind_tipo'], 'area': float(r['area_int_ha']), 'part': 'DENTRO'}))
        fc = ee.FeatureCollection(feats)
        ee.batch.Export.table.toDrive(
            collection=img1.reduceRegions(collection=fc, reducer=ee.Reducer.sum().forEachBand(img1), scale=30),
            description=f'car_area_{i:02d}', folder='GEE_Cabeceiras', fileFormat='CSV').start()
        print(f'chunk {i} enviado', flush=True)
    # região de cabeceiras (recorte único)
    fr = fc_region()
    ee.batch.Export.table.toDrive(
        collection=img1.reduceRegions(collection=fr, reducer=ee.Reducer.sum().forEachBand(img1), scale=30),
        description='reg_area', folder='GEE_Cabeceiras', fileFormat='CSV').start()
    print('reg_area enviado')
print('CONCLUIDO ENVIO FASE', PHASE)
