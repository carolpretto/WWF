"""Mapas de uso e vigor em resolução mais fina (stride 6 = 180 m/px) para 2020-2025.
Saída: docs/img/mapas/uso_fine_AAAA.png e vigor_fine_AAAA.png; atualiza manifest."""
import io, sys, os, glob, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.path.insert(0, r'C:\Users\anaca\Desktop\WWF\_tools')
import numpy as np
from PIL import Image
from tiff_lzw_reader import TiffWin

ROOT = r'C:\Users\anaca\Desktop\WWF'
OUT = os.path.join(ROOT, 'docs', 'img', 'mapas')
STRIDE = 6
YEARS_ALVO = [2020, 2021, 2022, 2023, 2024, 2025]

PAL = {0:(255,255,255),3:(31,141,73),4:(125,201,117),5:(4,56,29),6:(0,117,102),7:(81,151,153),
 10:(214,188,116),11:(81,151,153),12:(214,188,116),15:(237,222,142),21:(255,239,195),9:(122,89,0),
 20:(213,166,189),35:(122,89,0),39:(242,166,0),40:(255,239,195),41:(255,239,195),46:(213,166,189),
 47:(213,166,189),48:(213,166,189),62:(242,166,0),23:(214,39,30),24:(214,39,30),25:(214,39,30),
 26:(65,120,197),29:(214,39,30),30:(156,0,39),31:(65,120,197),32:(65,120,197),33:(65,120,197),
 75:(214,39,30),91:(214,39,30)}
LUT = np.zeros((256,3), dtype=np.uint8); LUT[:] = (200,200,200)
for k,v in PAL.items(): LUT[k] = v
VIG = {1:(250,105,112), 2:(247,180,126), 3:(68,177,96)}
BG = (249,249,249); NO_PAST = (232,232,232)

mask = np.load(os.path.join(ROOT, 'rasters_c11', '_region_mask.npz'))
packed = mask['packed']; R0=int(mask['r0']); R1=int(mask['r1']); C0=int(mask['c0']); C1=int(mask['c1'])
MW = int(mask['width']); STRIP = STRIDE*20
HP = (R1-R0+STRIDE-1)//STRIDE; WP=(C1-C0+STRIDE-1)//STRIDE
print('preview:', HP, 'x', WP)

def build(tif, band):
    tw = TiffWin(tif)
    out = np.full((HP, WP), -128, dtype=np.int16)
    si = 0
    for rs in range(R0, R1, STRIP):
        re_ = min(R1, rs+STRIP)
        data = tw.read(rs, re_, C0, C1)
        m = np.unpackbits(packed[si:si+(re_-rs)], axis=1)[:, :MW].astype(bool)
        si += (re_-rs)
        rows = np.arange(0, re_-rs, STRIDE); cols = np.arange(0, C1-C0, STRIDE)
        bandv = data[np.ix_(rows, cols)][:,:,band]
        msub = m[np.ix_(rows, cols)]
        pr0 = (rs-R0)//STRIDE
        sub = out[pr0:pr0+len(rows), :bandv.shape[1]]
        sub[msub] = bandv[msub].astype(np.int16)
        out[pr0:pr0+len(rows), :bandv.shape[1]] = sub
    tw.close(); return out

def save_uso(p, path):
    img = np.zeros((p.shape[0], p.shape[1], 3), np.uint8); img[:] = BG
    inside = p != -128
    img[inside] = LUT[np.clip(p,0,255).astype(np.uint8)[inside]]
    Image.fromarray(img).save(path, optimize=True)

def save_vig(p, path):
    img = np.zeros((p.shape[0], p.shape[1], 3), np.uint8); img[:] = BG
    inside = p != -128
    img[inside] = NO_PAST
    for v,col in VIG.items():
        sel = inside & (p == v); img[sel] = col
    Image.fromarray(img).save(path, optimize=True)

def tif_years(f):
    base = os.path.basename(f).replace('cov_c11_','').replace('vig_c11_','').replace('.tif','').split('_')
    ys = [int(x) for x in base]
    return [ys[0]] if len(ys)==1 else list(range(ys[0], ys[1]+1))

uso_years, vig_years = [], []
for f in sorted(glob.glob(os.path.join(ROOT,'rasters_c11','cov_c11_*.tif'))):
    ys = tif_years(f)
    for b,y in enumerate(ys):
        if y in YEARS_ALVO:
            save_uso(build(f,b), os.path.join(OUT, f'uso_fine_{y}.png'))
            uso_years.append(y); print('uso_fine', y, 'ok', flush=True)
for f in sorted(glob.glob(os.path.join(ROOT,'rasters_c11','vig_c11_*.tif'))):
    ys = tif_years(f)
    for b,y in enumerate(ys):
        if y in YEARS_ALVO:
            save_vig(build(f,b), os.path.join(OUT, f'vigor_fine_{y}.png'))
            vig_years.append(y); print('vigor_fine', y, 'ok', flush=True)

man_path = os.path.join(OUT,'manifest.json')
man = json.load(open(man_path, encoding='utf-8')) if os.path.exists(man_path) else {}
man['uso_fine'] = sorted(uso_years); man['vigor_fine'] = sorted(vig_years)
json.dump(man, open(man_path,'w',encoding='utf-8'))
print('manifest:', man)
print('CONCLUIDO')
