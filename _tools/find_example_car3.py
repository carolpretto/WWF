import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import geopandas as gpd
import shapely
import pandas as pd

ROOT = r'C:\Users\anaca\Desktop\WWF'
v = pd.read_csv(ROOT + r'\docs\downloads\planilha_vigor.csv', dtype={'cod_imov': str})
v['p2025'] = v['pasto_2025']

sub = gpd.read_file(ROOT + r'\CAR_Cabeceiras', layer='CAR_Cabeceiras').drop_duplicates('cod_imovel')
sub = sub[sub.ind_status == 'AT'].to_crs(5880)
sub['area_ha'] = sub.area / 1e4
sub = sub[sub.area_ha.between(6000, 25000)].reset_index(drop=True)

reg = gpd.read_file(ROOT + r'\BAP_Cabeceiras_Pantanal\BAP_Cabeceiras_Pantanal.shp').to_crs(5880).union_all()
sub['dentro_ha'] = gpd.GeoSeries(sub.geometry.values, crs=5880).intersection(reg).area / 1e4
sub['pct_dentro'] = 100 * sub.dentro_ha / sub.area_ha
sub = sub[sub.pct_dentro > 99.9]

sub['nparts'] = sub.geometry.apply(lambda g: len(g.geoms) if g.geom_type == 'MultiPolygon' else 1)
b = sub.bounds
sub['compact'] = sub.area.values / ((b.maxx.values - b.minx.values) * (b.maxy.values - b.miny.values))
sub = sub[(sub.nparts == 1) & (sub.compact > 0.5)]

cand = sub.merge(v[['cod_imov', 'p2025']], left_on='cod_imovel', right_on='cod_imov', how='inner')
cand = cand[cand.p2025 > 2000].sort_values('p2025', ascending=False)
print(cand[['cod_imovel', 'municipio', 'area_ha', 'p2025', 'compact', 'pct_dentro']].head(12).to_string(index=False))
