import io, sys, glob
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.path.insert(0, r'C:\Users\anaca\Desktop\WWF\_tools')
import numpy as np, geopandas as gpd, shapely
from matplotlib.path import Path
from tiff_lzw_reader import TiffWin

ROOT = r'C:\Users\anaca\Desktop\WWF'
X0, Y0, RES = 4339380.0, 8478810.0, 30.0
COD = 'MT-5101258-EEC9DDA812264463BF9D18FDC1C0056D'

cars = gpd.read_file(ROOT + r'\CAR_Cabeceiras', layer='CAR_Cabeceiras').drop_duplicates('cod_imovel')
c = cars[cars.cod_imovel == COD].to_crs(5880)
g = shapely.set_precision(shapely.simplify(c.geometry.values, 20.0), 1.0)[0]
bx = shapely.bounds(g)
print('area total:', c.area.iloc[0]/1e4, 'ha | bbox', bx)

cov = TiffWin(glob.glob(ROOT + r'\rasters_c11\cov_c11_2024_2025.tif')[0])
vig = TiffWin(glob.glob(ROOT + r'\rasters_c11\vig_c11_2024_2025.tif')[0])

# sem offset de máscara: índices absolutos na grade do tif
r0 = max(0, int((Y0 - bx[3]) / RES) - 2); r1 = int((Y0 - bx[1]) / RES) + 2
c0 = max(0, int((bx[0] - X0) / RES) - 2); c1 = int((bx[2] - X0) / RES) + 2
print('janela tif', r0, r1, c0, c1)
a = cov.read(r0, r1, c0, c1)
b = vig.read(r0, r1, c0, c1)
ys = Y0 - (np.arange(r0, r1) + 0.5) * RES
xs = X0 + (np.arange(c0, c1) + 0.5) * RES
XX, YY = np.meshgrid(xs, ys)
pts = np.column_stack([XX.ravel(), YY.ravel()])
polys = g.geoms if g.geom_type == 'MultiPolygon' else [g]
inside = np.zeros(pts.shape[0], dtype=bool)
for poly in polys:
    verts, cc = [], []
    for ring in [poly.exterior] + list(poly.interiors):
        xy = np.asarray(ring.coords); verts.append(xy)
        cc.extend([Path.MOVETO] + [Path.LINETO] * (len(xy)-2) + [Path.CLOSEPOLY])
    inside |= Path(np.vstack(verts), cc).contains_points(pts)
inside = inside.reshape(r1-r0, c1-c0)
px_ha = RES*RES/1e4
print('pixels dentro:', int(inside.sum()), '->', round(inside.sum()*px_ha, 1), 'ha (geom', round(g.area/1e4,1), 'ha)')
for name, band in (('cov2024', 0), ('cov2025', 1)):
    av = a[:,:,band][inside]
    u, n = np.unique(av, return_counts=True)
    print(name, dict(zip(u.tolist(), (n*px_ha).round(1).tolist())))
for name, band in (('vig2024', 0), ('vig2025', 1)):
    bv = b[:,:,band][inside]
    u, n = np.unique(bv, return_counts=True)
    print(name, dict(zip(u.tolist(), (n*px_ha).round(1).tolist())))
