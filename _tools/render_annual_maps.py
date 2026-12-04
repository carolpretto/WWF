"""Gera mapas PNG por ano (uso/cobertura e vigor) para o site:
docs/img/mapas/uso_AAAA.png e vigor_AAAA.png (resolução de visualização ~720 m/px)
"""
import io, sys, os, glob
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.path.insert(0, r'C:\Users\anaca\Desktop\WWF\_tools')
import numpy as np
from PIL import Image
from tiff_lzw_reader import TiffWin

ROOT = r'C:\Users\anaca\Desktop\WWF'
OUT = os.path.join(ROOT, 'docs', 'img', 'mapas')
os.makedirs(OUT, exist_ok=True)

STRIDE = 24  # 30 m -> 720 m/px

mask_npz = np.load(os.path.join(ROOT, 'rasters_c11', '_region_mask.npz'))
packed = mask_npz['packed']
R0, R1 = int(mask_npz['r0']), int(mask_npz['r1'])
C0, C1 = int(mask_npz['c0']), int(mask_npz['c1'])
MASK_W = int(mask_npz['width'])
HP = (R1 - R0 + STRIDE - 1) // STRIDE
WP = (C1 - C0 + STRIDE - 1) // STRIDE
print('preview:', HP, 'x', WP)

# paleta de classes (inspirada na legenda MapBiomas)
PAL = {
    0: (255, 255, 255),
    3: (31, 141, 73), 4: (125, 201, 117), 5: (4, 56, 29), 6: (0, 117, 102),
    7: (81, 151, 153), 10: (214, 188, 116), 11: (81, 151, 153), 12: (214, 188, 116),
    15: (237, 222, 142), 21: (255, 239, 195), 9: (122, 89, 0),
    20: (213, 166, 189), 35: (122, 89, 0), 39: (242, 166, 0), 40: (255, 239, 195),
    41: (255, 239, 195), 46: (213, 166, 189), 47: (213, 166, 189), 48: (213, 166, 189),
    62: (242, 166, 0), 23: (214, 39, 30), 24: (214, 39, 30), 25: (214, 39, 30),
    26: (65, 120, 197), 29: (214, 39, 30), 30: (156, 0, 39), 31: (65, 120, 197),
    32: (65, 120, 197), 33: (65, 120, 197), 75: (214, 39, 30), 91: (214, 39, 30),
}
LUT = np.zeros((256, 3), dtype=np.uint8)
LUT[:] = (200, 200, 200)  # classes não mapeadas
for k, v in PAL.items():
    LUT[k] = v
# vigor -> ramp ordinal (baixo->alto); -99 (sem pasto) e negativo -> fundo
VIG_COL = {1: (132, 185, 243), 2: (51, 140, 237), 3: (27, 100, 190)}
BG = (249, 249, 249)

def build_preview(tif_path, band_index):
    tw = TiffWin(tif_path)
    out = np.full((HP, WP), -128, dtype=np.int16)  # -128 = fora da região
    si = 0
    for rs in range(R0, R1, 480):
        re_ = min(R1, rs + 480)
        data = tw.read(rs, re_, C0, C1)
        m = np.unpackbits(packed[si:si + (re_ - rs)], axis=1)[:, :MASK_W].astype(bool)
        si += (re_ - rs)
        # subamostra (cuidado: escrever de volta no array de saída, sem cópia)
        rows_idx = np.arange(0, re_ - rs, STRIDE)
        cols_idx = np.arange(0, C1 - C0, STRIDE)
        band = data[np.ix_(rows_idx, cols_idx)][:, :, band_index]
        msub = m[np.ix_(rows_idx, cols_idx)]
        pr0 = (rs - R0) // STRIDE
        pr1 = pr0 + len(rows_idx)
        sub = out[pr0:pr1, :band.shape[1]]
        sub[msub] = band[msub].astype(np.int16)
        out[pr0:pr1, :band.shape[1]] = sub
    tw.close()
    return out

def save_uso(preview, path):
    img = np.zeros((preview.shape[0], preview.shape[1], 3), dtype=np.uint8)
    img[:] = BG
    inside = preview != -128
    codes = np.clip(preview, 0, 255).astype(np.uint8)
    img[inside] = LUT[codes[inside]]
    Image.fromarray(img).save(path, optimize=True)

def save_vigor(preview, path):
    img = np.zeros((preview.shape[0], preview.shape[1], 3), dtype=np.uint8)
    img[:] = BG
    inside = preview != -128
    img[inside] = (232, 232, 232)  # dentro, fora da pastagem
    for v, col in VIG_COL.items():
        sel = inside & (preview == v)
        img[sel] = col
    Image.fromarray(img).save(path, optimize=True)

uso_years, vig_years = [], []
for tif in sorted(glob.glob(os.path.join(ROOT, 'rasters_c11', 'cov_c11_*.tif'))):
    base = os.path.basename(tif).replace('cov_c11_', '').replace('.tif', '').split('_')
    years = list(range(int(base[0]), int(base[1]) + 1))
    for b, y in enumerate(years):
        p = build_preview(tif, b)
        save_uso(p, os.path.join(OUT, f'uso_{y}.png'))
        uso_years.append(y)
        print('uso', y, 'ok', flush=True)

for tif in sorted(glob.glob(os.path.join(ROOT, 'rasters_c11', 'vig_c11_*.tif'))):
    base = os.path.basename(tif).replace('vig_c11_', '').replace('.tif', '').split('_')
    years = list(range(int(base[0]), int(base[1]) + 1))
    for b, y in enumerate(years):
        p = build_preview(tif, b)
        save_vigor(p, os.path.join(OUT, f'vigor_{y}.png'))
        vig_years.append(y)
        print('vigor', y, 'ok', flush=True)

import json
json.dump({'uso': sorted(uso_years), 'vigor': sorted(vig_years)},
          open(os.path.join(OUT, 'manifest.json'), 'w'))
print('CONCLUIDO')
