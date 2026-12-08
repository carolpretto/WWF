import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import geopandas as gpd
import shapely
import numpy as np

sub = gpd.read_file(r'C:\Users\anaca\Desktop\WWF\CAR_Cabeceiras', layer='CAR_Cabeceiras')
print('total linhas gpkg:', len(sub))
u = sub.drop_duplicates('cod_imovel')
print('codigos unicos:', len(u))

g = shapely.make_valid(u.geometry.values)
v = shapely.is_valid(g)
e = shapely.is_empty(g)
bx = shapely.bounds(g)
in_range = (bx[:, 0] > -75) & (bx[:, 1] < -12) & (bx[:, 0] < -40) & (bx[:, 1] > -35)
print('validos:', int(v.sum()), '| vazios:', int(e.sum()), '| fora de range:', int((~in_range).sum()),
      '| invalidos fora range:', int((~v & ~in_range).sum()))

ok = v & (~e) & in_range
areas = gpd.GeoSeries(g[ok], crs=4674).to_crs(5880).area / 1e4
ok2 = (areas > 0.5) & (areas < 500000)
print('solidos (area 0,5 ha - 500k ha):', int(ok2.sum()))

for nome, mask in [('todos', np.ones(len(u), bool)), ('solidos ok2', np.where(ok)[0][ok2])]:
    idx = np.where(mask)[0]
    d = u.iloc[idx]
    print(nome, '| n:', len(d), '|', d['ind_status'].value_counts().to_dict())
