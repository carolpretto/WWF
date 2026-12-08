"""Calibra o deslocamento de grade entre tifs de cobertura (33070x26269) e de vigor (33072x26271).
Escolhe o deslocamento que maximiza a concordância pastagem(classe 15) x vigor(1-3)."""
import io, sys, glob, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.path.insert(0, r'C:\Users\anaca\Desktop\WWF\_tools')
import numpy as np
from tiff_lzw_reader import TiffWin

R = r'C:\Users\anaca\Desktop\WWF\rasters_c11'
cov = TiffWin(os.path.join(R, 'cov_c11_2000_2002.tif'))
vig = TiffWin(os.path.join(R, 'vig_c11_2000_2002.tif'))
print('cov', cov.H, cov.W, '| vig', vig.H, vig.W)

# janelas com pastagem (região central)
rows = [(3000, 3400), (9000, 9400), (15000, 15400), (22000, 22400)]
cols = [(4000, 4400), (9000, 9400), (14000, 14400), (19000, 19400)]
best = None
for dr in range(-2, 3):
    for dc in range(-2, 3):
        tot_inter = tot_union = 0
        for r0, r1 in rows:
            for c0, c1 in cols:
                a = cov.read(r0, r1, c0, c1)[:, :, 0]  # 2000
                b = vig.read(r0 + dr, r1 + dr, c0 + dc, c1 + dc)[:, :, 0]
                pa = a == 15
                vb = np.isin(b, [1, 2, 3])
                tot_inter += int((pa & vb).sum())
                tot_union += int((pa | vb).sum())
        iou = tot_inter / max(1, tot_union)
        if best is None or iou > best[0]:
            best = (iou, dr, dc)
        print('dr=%2d dc=%2d IoU=%.4f' % (dr, dc, iou))
print('MELHOR:', best)

# confere também os arquivos de cobertura antigos e novos
for f in sorted(glob.glob(os.path.join(R, 'cov_c11_*.tif'))):
    import tifffile
    with tifffile.TiffFile(f) as t:
        print(os.path.basename(f), t.pages[0].shape)
