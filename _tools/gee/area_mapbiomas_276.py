"""Recalcula os 276 CARs com o padrão de área do MapBiomas: contagem de pixels de 30 m.
  área (ha) = nº de pixels da classe x 0,09
Regrava: planilha (faltantes, uso_grupos, conversoes, ganho_perda, transicoes, comparacao) e cópia em docs/downloads.
"""
import io, sys, os, shutil, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import ee, geopandas as gpd, pandas as pd
import numpy as np

ee.Initialize(project='anapretto')
ROOT = r'C:\Users\anaca\Desktop\WWF'
OUT = os.path.join(ROOT, 'entregas')
DL = os.path.join(ROOT, 'docs', 'downloads')
COD_DIA = 'MT-5103502-BA7772371F76447FB987114F652E9D75'
PX = 0.09  # ha por pixel de 30 m
ANOS = list(range(1985, 2026))
VY = list(range(2000, 2026))
ANCH = [1985, 2000, 2020]
GN = ['pastagem', 'soja', 'outras_culturas', 'silvicultura', 'mosaico', 'vegetacao_nativa', 'demais', 'nao_obs']
GRUPOS = {'pastagem': [15], 'soja': [39], 'outras_culturas': [20, 35, 40, 41, 46, 47, 48, 62],
          'silvicultura': [9], 'mosaico': [21],
          'vegetacao_nativa': [1, 3, 4, 5, 6, 7, 10, 11, 12, 49, 50, 77, 84],
          'demais': [23, 24, 25, 26, 29, 30, 31, 32, 33, 75, 91]}
FRM, TO = [], []
for gi, (k, cs) in enumerate(GRUPOS.items(), start=1):
    FRM += cs; TO += [gi] * len(cs)

main_antigo = pd.read_csv(os.path.join(OUT, 'car_faltantes_LAPIG.csv'), dtype={'cod_imov': str})
cars = gpd.read_file(os.path.join(ROOT, 'CAR_Cabeceiras'), layer='CAR_Cabeceiras').drop_duplicates('cod_imovel')
cars['cod_imovel'] = cars.cod_imovel.astype(str).str.upper()
sub = cars[cars.cod_imovel.isin(set(main_antigo.cod_imov))][['cod_imovel', 'geometry']].to_crs(4326)
d = gpd.read_file(os.path.join(ROOT, 'CAR_MT', 'AREA_IMOVEL_1.shp'))
dia = d[d.cod_imovel.astype(str).str.upper() == COD_DIA][['cod_imovel', 'geometry']].to_crs(4326)
sub = pd.concat([sub, dia], ignore_index=True)
sub = gpd.GeoDataFrame(sub, geometry='geometry', crs=4326).drop_duplicates('cod_imovel')
print('features:', len(sub))
FC = ee.FeatureCollection([ee.Feature(ee.Geometry(g.simplify(0.0001).__geo_interface__), {'cod': c})
                           for c, g in zip(sub.cod_imovel, sub.geometry)])
cov = ee.Image('projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_coverage_v3')
vig = ee.Image('projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_pasture_vigor_v1')
g = {y: cov.select(f'classification_{y}').remap(FRM, TO, 8) for y in ANOS}

t0 = time.time()

def hist(band, prop, label):
    """contagem por valor de uma banda dentro de cada CAR -> dict cod -> {valor: n}"""
    feats = band.reduceRegions(FC, ee.Reducer.frequencyHistogram(), scale=30, tileScale=4)
    info = feats.getInfo()
    out = {}
    for f in info['features']:
        raw = f['properties'].get('histogram') or f['properties'].get(prop) or {}
        out[f['properties']['cod']] = {int(round(float(k))): float(v) for k, v in raw.items()}
    print('  %s | %.0f s' % (label, time.time() - t0), flush=True)
    return out

# composição (histograma por ano)
COMP = {}
for y in ANOS:
    r = hist(g[y].rename(f'c{y}'), f'c{y}', f'comp{y}')
    for cod, dct in r.items():
        COMP.setdefault(cod, {})[y] = {int(k): v for k, v in dct.items()}
print('composição ok')

# vigor
VIG = {}
for y in VY:
    r = hist(vig.select(f'classification_{y}').rename(f'v{y}'), f'v{y}', f'vig{y}')
    for cod, dct in r.items():
        VIG.setdefault(cod, {})[y] = {int(k): v for k, v in dct.items()}
print('vigor ok')

# conversões e ganho/perda (uma banda por ano, valores = código do destino / 1 ganho 2 perda)
CONV, GP = {}, {}
for y in ANOS[1:]:
    past = g[y - 1].eq(1)
    dest = g[y].multiply(past)
    r = hist(dest.rename(f'k{y}'), f'k{y}', f'conv{y}')
    for cod, dct in r.items():
        CONV.setdefault(cod, {})[y] = {int(k): v for k, v in dct.items()}
    band = past.multiply(g[y].eq(1).subtract(1)).add(0)  # placeholder
    # ganho = 1 onde não-pasto antes e pasto agora; perda = 2 onde pasto antes e não agora
    ganho = g[y].eq(1).multiply(g[y - 1].eq(1).eq(0))
    perda = g[y - 1].eq(1).multiply(g[y].eq(1).eq(0))
    band = ganho.add(perda.multiply(2))
    r = hist(band.rename(f'gp{y}'), f'gp{y}', f'gp{y}')
    for cod, dct in r.items():
        GP.setdefault(cod, {})[y] = {int(k): v for k, v in dct.items()}
print('conversões e ganho/perda ok')

# transições nos pares-âncora
TR = {}
for a in ANCH:
    band = g[a].multiply(10).add(g[2025])
    r = hist(band.rename(f't{a}'), f't{a}', f'tr{a}')
    for cod, dct in r.items():
        TR.setdefault(cod, {})[a] = {int(k): v for k, v in dct.items()}
print('transições ok')

# ---------- montagem ----------
main = main_antigo.copy()
codes = main.cod_imov.tolist()

def cnt(dct, key):
    return float(dct.get(key, 0) or 0)

# composição: largura
for y in ANOS:
    for gi, k in enumerate(GN, start=1):
        main[f'{k}_{y}'] = [round(COMP.get(c, {}).get(y, {}).get(gi, 0) * PX, 1) for c in codes]

# pasto e vigor
for y in ANOS:
    main[f'pasto_{y}'] = [round(COMP.get(c, {}).get(y, {}).get(1, 0) * PX, 1) for c in codes]
for y in VY:
    for k, nome in ((1, 'baixo'), (2, 'medio'), (3, 'alto')):
        main[f'vigor_{nome}_{y}'] = [round(VIG.get(c, {}).get(y, {}).get(k, 0) * PX, 1) for c in codes]
    main[f'sem_classe_{y}'] = (main[f'pasto_{y}'] - main[[f'vigor_baixo_{y}', f'vigor_medio_{y}', f'vigor_alto_{y}']].sum(axis=1)).round(1)

# conversões (longo) e ganho/perda
conv_rows, gp_rows, tr_rows = [], [], []
for c in codes:
    for y in ANOS[1:]:
        for gi in range(2, 9):
            v = round(CONV.get(c, {}).get(y, {}).get(gi, 0) * PX, 1)
            if v > 0:
                conv_rows.append({'cod_imov': c, 'ano': y, 'destino': GN[gi - 1], 'ha': v})
        gv = round(GP.get(c, {}).get(y, {}).get(1, 0) * PX, 1)
        pv = round(GP.get(c, {}).get(y, {}).get(2, 0) * PX, 1)
        if gv or pv:
            gp_rows.append({'cod_imov': c, 'ano': y, 'ganho_ha': gv, 'perda_ha': pv})
    for a in ANCH:
        dct = TR.get(c, {}).get(a, {})
        for val, n in dct.items():
            if n <= 0:
                continue
            i, f = divmod(val, 10)
            if 1 <= i <= 8 and 1 <= f <= 8:
                tr_rows.append({'cod_imov': c, 'ano_ini': a, 'ano_fim': 2025,
                                'de': GN[i - 1], 'para': GN[f - 1], 'ha': round(n * PX, 1)})

conv = pd.DataFrame(conv_rows); gp = pd.DataFrame(gp_rows); tr = pd.DataFrame(tr_rows)
uso_cols = ['cod_imov'] + [f'{k}_{y}' for y in ANOS for k in GN]
uso = main[uso_cols].copy()

# persistência
low = main[[f'vigor_baixo_{y}' for y in VY[-7:]]].sum(axis=1)
tot = low + main[[f'vigor_medio_{y}' for y in VY[-7:]]].sum(axis=1) + main[[f'vigor_alto_{y}' for y in VY[-7:]]].sum(axis=1)
main['pers_baixo_2019_2025_pct'] = np.where(tot > 0, (100 * low / tot).round(1), np.nan)

front = ['cod_imov', 'municipio', 'uf', 'status', 'tipo', 'area_ha', 'area_dentro_ha', 'pct_dentro']
cols = front + [f'pasto_{y}' for y in ANOS]
for y in VY:
    cols += [f'vigor_baixo_{y}', f'vigor_medio_{y}', f'vigor_alto_{y}', f'sem_classe_{y}']
cols += ['pers_baixo_2019_2025_pct']
main = main[cols]
main.to_csv(os.path.join(OUT, 'car_faltantes_LAPIG.csv'), index=False, encoding='utf-8-sig')

nota = pd.DataFrame({'nota': [
    'CARs solicitados (lista LAPIG) — 276 códigos, todos calculados.',
    'Área no padrão MapBiomas: contagem de pixels de 30 m por classe x 0,09 ha (inclui pixels de borda).',
    'Aba faltantes: status, área, pastagem 1985-2025, vigor 2000-2025 e persistência 2019-2025.',
    'Abas uso_grupos, conversoes, ganho_perda e transicoes: contagens por grupo/ano nos mesmos pares-âncora.',
    'Vigor e demais camadas: MapBiomas Coleção 11 via GEE.',
]})
xl = os.path.join(OUT, 'car_faltantes_LAPIG.xlsx')
with pd.ExcelWriter(xl, engine='openpyxl') as w:
    main.to_excel(w, sheet_name='faltantes', index=False)
    uso.to_excel(w, sheet_name='uso_grupos', index=False)
    conv.to_excel(w, sheet_name='conversoes', index=False)
    gp.to_excel(w, sheet_name='ganho_perda', index=False)
    tr.to_excel(w, sheet_name='transicoes', index=False)
    nota.to_excel(w, sheet_name='nota', index=False)
shutil.copyfile(xl, os.path.join(DL, 'car_solicitados.xlsx'))
print('ok: %s | %.1f MB | %.1f min | conv %d gp %d tr %d' % (xl, os.path.getsize(xl) / 1e6, (time.time() - t0) / 60, len(conv), len(gp), len(tr)))



