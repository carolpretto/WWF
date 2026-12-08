"""Calcula UMA VEZ a máscara da região na grade dos tifs (5880/30m) e salva empacotada.
Evita recalcular contains_xy para cada banda/ano nos scripts de agregação."""
import io, sys, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import numpy as np
import geopandas as gpd
import shapely

ROOT = r'C:\Users\anaca\Desktop\WWF'
X0, Y0, RES = 4339380.0, 8478810.0, 30.0
H, W = 33072, 26271  # dimensões do tif

reg = gpd.read_file(os.path.join(ROOT, r'BAP_Cabeceiras_Pantanal\BAP_Cabeceiras_Pantanal.shp')).to_crs(5880)
geom = shapely.simplify(reg.union_all(), 30.0)
b = geom.bounds

c0 = max(0, int((b[0] - X0) / RES) - 2)
c1 = min(W, int((b[2] - X0) / RES) + 3)
r0 = max(0, int((Y0 - b[3]) / RES) - 2)
r1 = min(H, int((Y0 - b[1]) / RES) + 3)
print('janela:', r0, r1, c0, c1, '|', r1 - r0, 'x', c1 - c0)

strips = []
for rs in range(r0, r1, 512):
    re_ = min(r1, rs + 512)
    rows = np.arange(rs, re_)
    cols = np.arange(c0, c1)
    yy = Y0 - (rows + 0.5) * RES
    xx = X0 + (cols + 0.5) * RES
    XX, YY = np.meshgrid(xx, yy)
    m = shapely.contains_xy(geom, XX.ravel(), YY.ravel()).reshape(XX.shape)
    strips.append(np.packbits(m, axis=1))
    print('strip', rs, '-', re_, '| dentro:', int(m.sum()), flush=True)

packed = np.vstack(strips)
np.savez_compressed(os.path.join(ROOT, 'rasters_c11', '_region_mask.npz'),
                    packed=packed, r0=r0, r1=r1, c0=c0, c1=c1, width=c1 - c0)
print('máscara salva | bytes:', packed.nbytes)
