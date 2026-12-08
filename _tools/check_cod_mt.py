import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import geopandas as gpd, shapely

COD = 'MT-5103502-BA7772371F76447FB987114F652E9D75'
d = gpd.read_file(r'C:\Users\anaca\Desktop\WWF\CAR_MT\AREA_IMOVEL_1.shp')
hit = d[d.cod_imovel.astype(str).str.upper() == COD].to_crs(5880)
print(hit[['cod_imovel', 'ind_status', 'municipio', 'num_area']].to_string(index=False) if 'ind_status' in hit.columns else hit.drop(columns='geometry').to_string(index=False))
print('área geom (ha):', round(hit.area.iloc[0] / 1e4, 1))
reg = gpd.read_file(r'C:\Users\anaca\Desktop\WWF\BAP_Cabeceiras_Pantanal\BAP_Cabeceiras_Pantanal.shp').to_crs(5880)
rg = reg.union_all()
inter = hit.geometry.iloc[0].intersection(rg).area / 1e4
print('interseção com cabeceiras (ha):', round(inter, 2))
print('centroide:', hit.geometry.iloc[0].centroid)
