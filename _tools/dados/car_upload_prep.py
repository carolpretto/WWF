import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import geopandas as gpd

sub = gpd.read_file(r'C:\Users\anaca\Desktop\WWF\CAR_Cabeceiras', layer='CAR_Cabeceiras')
print('carregado:', len(sub))
print('cod_imovel unicos:', sub['cod_imovel'].nunique())
sub['area_ha'] = (sub.to_crs(5880).area / 10000).round(1)  # SIRGAS Albers para area
sub = sub.drop_duplicates('cod_imovel')

out = r'C:\Users\anaca\Desktop\WWF\CAR_Cabeceiras_Upload'
gdf = gpd.GeoDataFrame({
    'cod_imov': sub['cod_imovel'].str.slice(0, 50),
    'municipio': sub['municipio'].fillna('').str.slice(0, 40),
    'uf': sub['uf'].fillna(''),
    'status': sub['ind_status'].fillna(''),
    'tipo': sub['ind_tipo'].fillna(''),
    'area_ha': sub['area_ha'],
}, geometry=gpd.GeoSeries(sub.geometry.values, crs=4674), crs='EPSG:4674')
gdf.to_file(out + '.shp', driver='ESRI Shapefile', encoding='utf-8')
print('shape de upload gravado em', out + '.shp')
print('por UF:', gdf['uf'].value_counts().to_dict())
