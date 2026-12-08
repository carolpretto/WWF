import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.path.insert(0, r'C:\Users\anaca\Desktop\WWF\_tools')
import numpy as np, geopandas as gpd, shapely
from matplotlib.path import Path
from tiff_lzw_reader import TiffWin

ROOT = r'C:\Users\anaca\Desktop\WWF'
X0, Y0, RES = 4339380.0, 8478810.0, 30.0
COD = 'MT-5103502-BA7772371F76447FB987114F652E9D75'

d = gpd.read_file(ROOT + r'\CAR_MT\AREA_IMOVEL_1.shp')
g = d[d.cod_imovel.astype(str).str.upper() == COD].to_crs(5880)
geom = g.geometry.iloc[0]
gx0, gy0, gx1, gy1 = geom.bounds
print('bbox 5880:', [round(v) for v in geom.bounds], '| area ha:', round(geom.area/1e4, 1))

r0 = int((Y0 - gy1) / RES) - 2; r1 = int((Y0 - gy0) / RES) + 2
c0 = int((gx0 - X0) / RES) - 2; c1 = int((gx1 - X0) / RES) + 2
print('janela ref (33072):', r0, r1, c0, c1)

for f, band, label in [
    (r'rasters_c11\cov_c11_2024_2025.tif', 1, 'cov 2025'),
    (r'rasters_c11\vig_c11_2024_2025.tif', 1, 'vig 2025'),
]:
    t = TiffWin(ROOT + '\\' + f)
    print(label, 'tif', t.H, t.W)
    arr = t.read(r0, r1, c0, c1)[:, :, band]
    ys = Y0 - (np.arange(r0, r1) + 0.5) * RES
    xs = X0 + (np.arange(c0, c1) + 0.5) * RES
    XX, YY = np.meshgrid(xs, ys)
    pts = np.column_stack([XX.ravel(), YY.ravel()])
    polys = geom.geoms if geom.geom_type == 'MultiPolygon' else [geom]
    inside = np.zeros(pts.shape[0], dtype=bool)
    for poly in polys:
        verts, cc = [], []
        for ring in [poly.exterior] + list(poly.interiors):
            xy = np.asarray(ring.coords); verts.append(xy)
            cc.extend([Path.MOVETO] + [Path.LINETO] * (len(xy)-2) + [Path.CLOSEPOLY])
        inside |= Path(np.vstack(verts), cc).contains_points(pts)
    inside = inside.reshape(r1-r0, c1-c0)
    vals = arr[inside]
    u, n = np.unique(vals, return_counts=True)
    print('  pixels dentro:', int(inside.sum()), '| valores:', dict(zip(u.tolist(), (n*0.09).round(1).tolist())) if len(u) <= 8 else 'muitos valores')
    t.close()
