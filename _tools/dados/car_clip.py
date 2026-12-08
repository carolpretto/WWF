import io, sys, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import geopandas as gpd
import pandas as pd

bap = gpd.read_file(r'C:\Users\anaca\Desktop\WWF\BAP_Cabeceiras_Pantanal\BAP_Cabeceiras_Pantanal.shp')
bap = bap.to_crs(4674)
uni = bap.union_all()
bx = uni.bounds
print('bbox paisagem (4674):', bx)

cols = ['cod_imovel', 'municipio', 'num_area', 'ind_status', 'ind_tipo', 'des_condic', 'dat_criaca', 'dat_atuali', 'geometry']

frames = []
for name, path in [('MT', r'C:\Users\anaca\Desktop\WWF\CAR_MT\AREA_IMOVEL_1.shp'),
                   ('MS', r'C:\Users\anaca\Desktop\WWF\CAR_MS\AREA_IMOVEL_1.shp')]:
    t0 = time.time()
    g = gpd.read_file(path, bbox=bx, columns=cols)
    print(f'{name}: lidos {len(g)} no bbox ({time.time()-t0:.0f}s)')
    inter = g[g.intersects(uni)].copy()
    inter['uf'] = name
    print(f'{name}: intersepta paisagem: {len(inter)}')
    frames.append(inter)

sub = gpd.GeoDataFrame(pd.concat(frames, ignore_index=True), crs='EPSG:4674')
print('total subset:', len(sub))
print(sub['municipio'].value_counts().head(15))
print('status:', sub['ind_status'].value_counts().to_dict())
print('tipo:', sub['ind_tipo'].value_counts().to_dict())
sub.to_file(r'C:\Users\anaca\Desktop\WWF\CAR_Cabeceiras', layer='CAR_Cabeceiras', driver='GPKG')
print('gravado GPKG')
