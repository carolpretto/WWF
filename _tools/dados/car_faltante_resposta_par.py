"""Resposta à lista CAR_faltante_LAPIG — versão PARALELA (multiprocessing).

Cada CAR é calculado de forma independente (sem "roubo" de pixels entre sobrepostos).
Divide os CARs em N processos; cada um varre a grade lendo só as bandas necessárias
na janela dos seus CARs.
Saída: entregas/car_faltantes_LAPIG.xlsx (+ csv)
"""
import io, sys, os, time, glob
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.path.insert(0, r'C:\Users\anaca\Desktop\WWF\_tools')

ROOT = r'C:\Users\anaca\Desktop\WWF'
RAST = os.path.join(ROOT, 'rasters_c11')
OUT = os.path.join(ROOT, 'entregas')
X0, Y0, RES = 4339380.0, 8478810.0, 30.0
PX_HA = RES * RES / 1e4
PAST = 15
WORKERS = 4


def load_sel(codes):
    import geopandas as gpd, shapely
    cars = gpd.read_file(os.path.join(ROOT, 'CAR_Cabeceiras'), layer='CAR_Cabeceiras').drop_duplicates('cod_imovel')
    cars['cod_imovel'] = cars['cod_imovel'].astype(str).str.upper()
    sel = cars[cars.cod_imovel.isin(codes)].to_crs(5880)
    sel['area_ha_full'] = sel.area / 1e4
    sel['g'] = shapely.set_precision(shapely.simplify(sel.geometry.values, 20.0), 1.0)
    sel = sel[shapely.is_valid(sel.g.values)].reset_index(drop=True)
    return sel


def run_chunk(args):
    codes, wid = args
    import numpy as np
    import shapely
    from matplotlib.path import Path
    from tiff_lzw_reader import TiffWin

    t0 = time.time()
    sel = load_sel(codes)
    n = len(sel)
    if n == 0:
        return []
    gx = sel.g.values
    bx = shapely.bounds(gx)
    tree = shapely.STRtree(gx)

    mask_npz = np.load(os.path.join(RAST, '_region_mask.npz'))
    R0, R1 = int(mask_npz['r0']), int(mask_npz['r1'])
    C0, C1 = int(mask_npz['c0']), int(mask_npz['c1'])

    cov_tifs, cov_years = [], []
    for f in sorted(glob.glob(os.path.join(RAST, 'cov_c11_*.tif'))):
        base = os.path.basename(f).replace('cov_c11_', '').replace('.tif', '').split('_')
        ys = [int(x) for x in base]
        yr = [ys[0]] if len(ys) == 1 else list(range(ys[0], ys[1] + 1))
        cov_tifs.append((yr, f)); cov_years += yr
    cov_years = sorted(cov_years)

    vig_tifs, vig_years = [], []
    for f in sorted(glob.glob(os.path.join(RAST, 'vig_c11_*.tif'))):
        base = os.path.basename(f).replace('vig_c11_', '').replace('.tif', '').split('_')
        ys = [int(x) for x in base]
        yr = [ys[0]] if len(ys) == 1 else list(range(ys[0], ys[1] + 1))
        vig_tifs.append((yr, f)); vig_years += yr
    vig_years = sorted(vig_years)

    tw = {f: TiffWin(f) for yr, f in cov_tifs + vig_tifs}
    CI = {y: i for i, y in enumerate(cov_years)}

    # deslocamento de grade (verificado nos metadados GeoTIFF):
    #   referência = grade nova (33.072 x 26.271), origem 4339380 / 8478810
    #   cov 1985-2017 (33.070 x 26.269) tem origem 4339410 / 8478780,
    #   ou seja, seu pixel (r,c) é o pixel (r+1,c+1) da referência -> ler com -1.
    def off(f, base_r, base_c):
        t = tw[f]
        dr = -1 if t.H == 33070 else 0
        dc = -1 if t.W == 26269 else 0
        return base_r + dr, base_c + dc

    def band_reader(tifs, year):
        for yr, f in tifs:
            if year in yr:
                return f, yr.index(year)
        raise KeyError(year)
    cov_map = {y: band_reader(cov_tifs, y) for y in cov_years}
    vig_map = {y: band_reader(vig_tifs, y) for y in vig_years}

    pasto = np.zeros((n, len(cov_years)), dtype=np.int32)
    vig = {y: np.zeros((n, 4), dtype=np.int32) for y in vig_years}

    STRIP = 256
    for rs in range(R0, R1, STRIP):
        re_ = min(R1, rs + STRIP)
        H = re_ - rs
        rows_y0, rows_y1 = Y0 - re_ * RES, Y0 - rs * RES
        cand = tree.query(shapely.box(X0 + C0 * RES, rows_y0, X0 + C1 * RES, rows_y1))
        if not len(cand):
            continue
        c_lo = max(C0, int((bx[cand, 0].min() - X0) / RES) - 2)
        c_hi = min(C1, int((bx[cand, 2].max() - X0) / RES) + 3)
        if c_hi <= c_lo:
            continue
        W = c_hi - c_lo
        ys = Y0 - (np.arange(rs, re_) + 0.5) * RES
        xs = X0 + (np.arange(c_lo, c_hi) + 0.5) * RES
        XX, YY = np.meshgrid(xs, ys)

        masks = []
        for ci in cand:
            geom = gx[ci]
            gbx0, gby0, gbx1, gby1 = bx[ci]
            cc0 = max(0, int((gbx0 - X0) / RES) - 1 - c_lo); cc1 = min(W, int((gbx1 - X0) / RES) + 2 - c_lo)
            rr0 = max(0, int((Y0 - gby1) / RES) - 1 - rs); rr1 = min(H, int((Y0 - gby0) / RES) + 2 - rs)
            if cc1 <= cc0 or rr1 <= rr0:
                continue
            pts = np.column_stack([XX[rr0:rr1, cc0:cc1].ravel(), YY[rr0:rr1, cc0:cc1].ravel()])
            inside = np.zeros((rr1 - rr0, cc1 - cc0), dtype=bool)
            for poly in (geom.geoms if geom.geom_type == 'MultiPolygon' else [geom]):
                verts, cc = [], []
                for ring in [poly.exterior] + list(poly.interiors):
                    xy = np.asarray(ring.coords)
                    verts.append(xy)
                    cc.extend([Path.MOVETO] + [Path.LINETO] * (len(xy) - 2) + [Path.CLOSEPOLY])
                inside |= Path(np.vstack(verts), cc).contains_points(pts).reshape(rr1 - rr0, cc1 - cc0)
            masks.append((ci, rr0, rr1, cc0, cc1, inside))

        for y in cov_years:
            f, k = cov_map[y]
            rr, cc = off(f, rs, c_lo)
            arr = tw[f].read(rr, rr + H, cc, cc + W)[:, :, k]
            for ci, rr0, rr1, cc0, cc1, inside in masks:
                pasto[ci, CI[y]] += int(np.count_nonzero(arr[rr0:rr1, cc0:cc1][inside] == PAST))

        for y in vig_years:
            f, k = vig_map[y]
            rr, cc = off(f, rs, c_lo)
            arr = tw[f].read(rr, rr + H, cc, cc + W)[:, :, k]
            for ci, rr0, rr1, cc0, cc1, inside in masks:
                vals = arr[rr0:rr1, cc0:cc1][inside]
                for cls in (1, 2, 3):
                    vig[y][ci, cls] += int(np.count_nonzero(vals == cls))

    for t in tw.values():
        try: t.close()
        except Exception: pass

    rows = []
    for ci in range(n):
        r = {'cod_imov': sel.cod_imovel.iloc[ci], 'municipio': sel.municipio.iloc[ci],
             'uf': sel.uf.iloc[ci], 'status': sel.ind_status.iloc[ci],
             'tipo': sel.ind_tipo.iloc[ci], 'area_ha': round(sel.area_ha_full.iloc[ci], 1),
             'geometry': sel.geometry.iloc[ci].wkt}
        for y in cov_years:
            r[f'pasto_{y}'] = round(float(pasto[ci, CI[y]] * PX_HA), 1)
        for y in vig_years:
            for cls, nome in ((1, 'baixo'), (2, 'medio'), (3, 'alto')):
                r[f'vigor_{nome}_{y}'] = round(float(vig[y][ci, cls] * PX_HA), 1)
        rows.append(r)
    print(f'[worker {wid}] {n} CARs em {time.time()-t0:.0f}s', flush=True)
    return rows


def main():
    import pandas as pd
    from concurrent.futures import ProcessPoolExecutor
    lista = pd.read_excel(os.path.join(ROOT, 'dados_entrada', 'CAR_faltante_LAPIG.ods'), engine='odf', header=0)
    lista.columns = [str(c).strip() for c in lista.columns]
    col = [c for c in lista.columns if c.upper() == 'CAR'][0]
    cod_lista = lista[col].astype(str).str.strip().str.upper()
    cod_lista = cod_lista[cod_lista.str.len() > 10].drop_duplicates().tolist()
    print('códigos na lista:', len(cod_lista))

    # códigos existentes no recorte
    import geopandas as gpd
    cars = gpd.read_file(os.path.join(ROOT, 'CAR_Cabeceiras'), layer='CAR_Cabeceiras', columns=['cod_imovel', 'ind_status'])
    cars['cod_imovel'] = cars['cod_imovel'].astype(str).str.upper()
    exist = set(cars.cod_imovel)
    cods = [c for c in cod_lista if c in exist]
    faltando = [c for c in cod_lista if c not in exist]
    print('encontrados:', len(cods), '| não encontrados:', len(faltando))

    chunks = [cods[i::WORKERS] for i in range(WORKERS)]
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=WORKERS) as ex:
        results = list(ex.map(run_chunk, [(ch, i) for i, ch in enumerate(chunks)]))
    rows = [r for lst in results for r in lst]
    out = pd.DataFrame(rows)
    print('total linhas:', len(out), '| %.1f min' % ((time.time() - t0) / 60))

    # % dentro das cabeceiras
    import shapely
    from shapely import wkt
    reg = gpd.read_file(os.path.join(ROOT, 'BAP_Cabeceiras_Pantanal', 'BAP_Cabeceiras_Pantanal.shp')).to_crs(5880)
    reg_geom = reg.union_all()
    geoms = shapely.from_wkt(out.geometry.values)
    out['area_dentro_ha'] = (shapely.area(shapely.intersection(geoms, reg_geom)) / 1e4).round(1)
    out['pct_dentro'] = (100 * out.area_dentro_ha / out.area_ha).round(1)
    out = out.drop(columns=['geometry'])

    # ordem das colunas
    front = ['cod_imov', 'municipio', 'uf', 'status', 'tipo', 'area_ha', 'area_dentro_ha', 'pct_dentro']
    pasto_cols = [f'pasto_{y}' for y in range(1985, 2026)]
    vig_cols = []
    for y in (2000, 2001, 2002, 2019, 2020, 2021, 2022, 2023, 2024, 2025):
        vig_cols += [f'vigor_baixo_{y}', f'vigor_medio_{y}', f'vigor_alto_{y}', f'sem_classe_{y}']
        out[f'sem_classe_{y}'] = (out[f'pasto_{y}'] - out[[f'vigor_baixo_{y}', f'vigor_medio_{y}', f'vigor_alto_{y}']].sum(axis=1)).round(1)
    out = out[front + pasto_cols + vig_cols]

    out.to_csv(os.path.join(OUT, 'car_faltantes_LAPIG.csv'), index=False, encoding='utf-8-sig')
    nota = pd.DataFrame({'nota': [
        'Resposta à lista CAR_faltante_LAPIG.ods (%d códigos; %d encontrados no recorte SICAR das cabeceiras).' % (len(cod_lista), len(out)),
        'Áreas em hectares, grade 30 m (EPSG:5880): pastagem = classe 15 MapBiomas Col. 11; vigor = classes 1/2/3 do produto de vigor.',
        'Cada CAR foi calculado de forma independente, inclusive quando há sobreposição entre cadastros.',
        'Vigor disponível apenas para 2000-2002 e 2019-2025 (anos com raster baixado). 2003-2018 não está na planilha: a exportação no GEE está bloqueada por cota.',
        'CARs com status diferente de AT não entram nas planilhas gerais do projeto (regra: somente imóveis ativos); aqui são listados para conferência.',
        'Códigos não encontrados: %s' % (', '.join(faltando) if faltando else 'nenhum'),
    ]})
    xl = os.path.join(OUT, 'car_faltantes_LAPIG.xlsx')
    with pd.ExcelWriter(xl, engine='openpyxl') as w:
        out.to_excel(w, sheet_name='faltantes', index=False)
        nota.to_excel(w, sheet_name='nota', index=False)
    print('gerado:', xl, '%.1f MB' % (os.path.getsize(xl) / 1e6))
    print('CONCLUIDO em %.1f min' % ((time.time() - t0) / 60))


if __name__ == '__main__':
    main()

