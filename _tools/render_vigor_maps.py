"""Re-renderiza os mapas anuais de VIGOR com as cores oficiais do MapBiomas,
em resolução mais fina (stride 8 = 240 m/px). Atualiza o manifest."""

import io, sys, os, glob, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.path.insert(0, r'C:\Users\anaca\Desktop\WWF\_tools')
import numpy as np
from PIL import Image
from tiff_lzw_reader import TiffWin

ROOT = r'C:\Users\anaca\Desktop\WWF'
OUT = os.path.join(ROOT, 'docs', 'img', 'mapas')
STRIDE = 8
VIG_COL = {1: (250, 105, 112), 2: (247, 180, 126), 3: (68, 177, 96)}  # MapBiomas
BG = (249, 249, 249)
NO_PAST = (232, 232, 232)

mask_npz = np.load(os.path.join(ROOT, 'rasters_c11', '_region_mask.npz'))
packed = mask_npz['packed']
R0, R1 = int(mask_npz['r0']), int(mask_npz['r1'])
C0, C1 = int(mask_npz['c0']), int(mask_npz['c1'])
MASK_W = int(mask_npz['width'])
STRIP = STRIDE * 20
HP = (R1 - R0 + STRIDE - 1) // STRIDE
WP = (C1 - C0 + STRIDE - 1) // STRIDE
print('preview:', HP, 'x', WP)


def build(tif_path, band_index):
    tw = TiffWin(tif_path)
    out = np.full((HP, WP), -128, dtype=np.int16)
    si = 0
    for rs in range(R0, R1, STRIP):
        re_ = min(R1, rs + STRIP)
        data = tw.read(rs, re_, C0, C1)
        m = np.unpackbits(packed[si:si + (re_ - rs)], axis=1)[:, :MASK_W].astype(bool)
        si += (re_ - rs)
        rows_idx = np.arange(0, re_ - rs, STRIDE)
        cols_idx = np.arange(0, C1 - C0, STRIDE)
        band = data[np.ix_(rows_idx, cols_idx)][:, :, band_index]
        msub = m[np.ix_(rows_idx, cols_idx)]
        pr0 = (rs - R0) // STRIDE
        sub = out[pr0:pr0 + len(rows_idx), :band.shape[1]]
        sub[msub] = band[msub].astype(np.int16)
        out[pr0:pr0 + len(rows_idx), :band.shape[1]] = sub
    tw.close()
    return out


def save(preview, path):
    img = np.zeros((preview.shape[0], preview.shape[1], 3), dtype=np.uint8)
    img[:] = BG
    inside = preview != -128
    img[inside] = NO_PAST
    for v, col in VIG_COL.items():
        sel = inside & (preview == v)
        img[sel] = col
    Image.fromarray(img).save(path, optimize=True)


years = []
for tif in sorted(glob.glob(os.path.join(ROOT, 'rasters_c11', 'vig_c11_*.tif'))):
    base = os.path.basename(tif).replace('vig_c11_', '').replace('.tif', '').split('_')
    ys = [int(x) for x in base]
    if len(ys) == 1:
        ylist = [ys[0]]
    else:
        ylist = list(range(ys[0], ys[1] + 1))
    for b, y in enumerate(ylist):
        p = build(tif, b)
        save(p, os.path.join(OUT, f'vigor_{y}.png'))
        years.append(y)
        print('vigor', y, 'ok', flush=True)

# manifest: preserva a lista de uso existente
man_path = os.path.join(OUT, 'manifest.json')
man = {}
if os.path.exists(man_path):
    try:
        man = json.load(open(man_path, encoding='utf-8'))
    except Exception:
        man = {}
man['vigor'] = sorted(years)
json.dump(man, open(man_path, 'w', encoding='utf-8'))
print('manifest atualizado:', man)
print('CONCLUIDO')
