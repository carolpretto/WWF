import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import geopandas as gpd
import shapely
import ee

TEST = '--test' in sys.argv
RUN = '--run' in sys.argv

ee.Initialize(project='anapretto-510216')

Y0, Y1 = 2000, 2025
AGRI = (18, 19, 20, 33)
PAST = 15
COVIMG = ee.Image('projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_coverage_v3')
VIGIMG = ee.Image('projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_pasture_vigor_v1')

def cov_b(y):
    return COVIMG.select(f'classification_{y}')

def vig_b(y):
    return VIGIMG.select(f'classification_{y}')

def area(mask, name):
    return ee.Image.pixelArea().updateMask(mask).rename(name)

sub = gpd.read_file(r'C:\Users\anaca\Desktop\WWF\CAR_Cabeceiras', layer='CAR_Cabeceiras')
sub = sub.drop_duplicates('cod_imovel')
sub['geom_s'] = shapely.set_precision(sub.simplify(0.0002, preserve_topology=True).geometry.values, 0.00001)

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

sub['geom_s'] = sub.geom_s.apply(sanitize)
sub = sub[shapely.is_valid(sub.geom_s.values)]
sub = sub[~shapely.is_empty(sub.geom_s.values)]
sub = sub[~sub.geom_s.isna()]
sub = sub.set_geometry('geom_s', crs=4674)
sub = sub.drop_duplicates('cod_imovel')

cx = sub.geom_s.centroid.x.round(1)
cy = sub.geom_s.centroid.y.round(1)
sub = sub.assign(cell=cx.astype(str) + '|' + cy.astype(str)).sort_values(
    ['cell', 'cod_imovel']).reset_index(drop=True)
sub['cod_imov'] = sub['cod_imovel'].str.slice(0, 50)
sub['municipio'] = sub['municipio'].fillna('').str.slice(0, 40)
sub['status'] = sub['ind_status'].fillna('')
sub['tipo'] = sub['ind_tipo'].fillna('')
sub['area_ha_s'] = (sub.geom_s.to_crs(5880).area / 10000).round(1)

CHUNK = 4000
ONLY = None
for a in sys.argv:
    if a.startswith('--only-chunk='):
        ONLY = int(a.split('=')[1])
N = len(sub)
CHUNKS = 1 if TEST else (N + CHUNK - 1) // CHUNK
print('features:', N, '| chunks:', CHUNKS)

# proxy do tamanho do payload do chunk 0 (limite GEE: 10 MB)
rows0 = sub.iloc[:CHUNK]
proxy = rows0.geom_s.to_json()
print('tamanho geojson chunk0: %.1f MB' % (len(proxy) / 1e6))

def fc_from_rows(rows):
    feats = [ee.Feature(ee.Geometry(r.geom_s.__geo_interface__), {
        'cod_imov': r['cod_imov'], 'municipio': r['municipio'], 'uf': r['uf'],
        'status': r['status'], 'tipo': r['tipo'], 'area_ha_s': float(r['area_ha_s'])})
        for _, r in rows.iterrows()]
    return ee.FeatureCollection(feats)

def conv_mask(t):  # pasto em t-1 -> agricultura em t (t+1 confirma, quando existe)
    c0, c1 = cov_b(t - 1), cov_b(t)
    m = c0.eq(PAST)
    for g in AGRI:
        m = m.Or(c1.eq(g))
    if t + 1 <= Y1:
        nxt = c1.eq(PAST).Not()
        for g in AGRI:
            nxt = nxt.Or(cov_b(t + 1).eq(g))
        m = m.And(nxt)
    return m

def sum_image():
    bands = [ee.Image.pixelArea().rename('area_car')]
    for y in range(Y0, Y1 + 1):
        past = cov_b(y).eq(PAST)
        bands.append(area(past, f'p_{y}'))
        v = vig_b(y)
        for cls in (1, 2, 3):
            bands.append(area(past.And(v.eq(cls)), f'p{y}_v{cls}'))
    for t in range(Y0 + 1, Y1 + 1):
        m = conv_mask(t)
        v0 = vig_b(t - 1)
        for cls in (1, 2, 3):
            bands.append(area(m.And(v0.eq(cls)), f'c{t}_v{cls}'))
    return ee.Image.cat(bands)

def dur_image():
    dur = None
    for t in range(Y0 + 1, Y1 + 1):
        kmax = min(8, t - Y0)
        run, acc = ee.Image.constant(0), None
        for k in range(1, kmax + 1):
            low = (cov_b(t - k).eq(PAST)).And(vig_b(t - k).eq(1))
            acc = low if k == 1 else acc.And(low)
            run = run.add(acc)
        step = run.updateMask(conv_mask(t)).rename('dur')
        dur = step if dur is None else dur.blend(step)
    return dur

def chunk_rows(i):
    return sub.iloc[i * CHUNK:(i + 1) * CHUNK] if not TEST else sub.iloc[:1200]

fc0 = fc_from_rows(chunk_rows(0))
print('gfc size getInfo (teste de grafo):', fc0.limit(1).getInfo()['type'])

if TEST:
    si = sum_image()
    out = si.reduceRegions(collection=fc0.limit(3), reducer=ee.Reducer.sum().forEachBand(si), scale=30).limit(2).getInfo()
    f0 = out['features'][0]['properties']
    print('props de exemplo:', {k: round(v, 1) if isinstance(v, (int, float)) else v for k, v in list(f0.items())[:12]})
    di = dur_image()
    out2 = di.reduceRegions(collection=fc0.limit(3),
                            reducer=ee.Reducer.mean().combine(ee.Reducer.percentile([25, 50, 75]), sharedInputs=True).forEachBand(di), scale=30).limit(1).getInfo()
    print('dur props:', out2['features'][0]['properties'])
    sys.exit(0)

if not RUN:
    sys.exit(0)

_indices = range(ONLY, ONLY + 1) if ONLY is not None else range(CHUNKS)
for i in _indices:
    fc = fc_from_rows(chunk_rows(i))
    si = sum_image()
    ee.batch.Export.table.toDrive(
        collection=si.reduceRegions(collection=fc, reducer=ee.Reducer.sum().forEachBand(si), scale=30),
        description=f'car_soma_{i:02d}', folder='GEE_Cabeceiras', fileFormat='CSV').start()
    di = dur_image()
    ee.batch.Export.table.toDrive(
        collection=di.reduceRegions(collection=fc, reducer=ee.Reducer.mean().combine(ee.Reducer.percentile([10, 25, 50, 75, 90]), sharedInputs=True).forEachBand(di), scale=30),
        description=f'car_dur_{i:02d}', folder='GEE_Cabeceiras', fileFormat='CSV').start()
    print(f'chunk {i}: tarefas criadas')
print('TODAS AS TAREFAS ENVIADAS')
