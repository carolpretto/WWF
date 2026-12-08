"""Demais informações dos 276 CARs solicitados (lista LAPIG), via GEE interativo:
  - composição por grupo de uso, 1985-2025
  - conversões de pastagem por grupo de destino, 1986-2025
  - ganho/perda de pastagem por ano
  - matriz de transição de grupos nos pares-âncora 1985/2000/2020 -> 2025
Saída: abas novas em entregas/car_faltantes_LAPIG.xlsx e docs/downloads/CAR_solicitados.xlsx
"""
import io, sys, os, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import ee, geopandas as gpd, pandas as pd
import numpy as np

ee.Initialize(project='anapretto')
ROOT = r'C:\Users\anaca\Desktop\WWF'
OUT = os.path.join(ROOT, 'entregas')
DL = os.path.join(ROOT, 'docs', 'downloads')
COD_DIA = 'MT-5103502-BA7772371F76447FB987114F652E9D75'

GRUPOS = {
    'pastagem': [15], 'soja': [39], 'outras_culturas': [20, 35, 40, 41, 46, 47, 48, 62],
    'silvicultura': [9], 'mosaico': [21],
    'vegetacao_nativa': [1, 3, 4, 5, 6, 7, 10, 11, 12, 49, 50, 77, 84],
    'demais': [23, 24, 25, 26, 29, 30, 31, 32, 33, 75, 91],
}
GN = list(GRUPOS.keys()) + ['nao_obs']          # códigos 1..8
FRM, TO = [], []
for gi, (k, cs) in enumerate(GRUPOS.items(), start=1):
    FRM += cs; TO += [gi] * len(cs)

CY = list(range(1985, 2026))
VY = list(range(2000, 2026))
ANCH = [1985, 2000, 2020]

# ---------- features ----------
lista = pd.read_excel(os.path.join(ROOT, 'dados_entrada', 'CAR_faltante_LAPIG.ods'), engine='odf')
cod_lista = set(lista.iloc[:, 0].astype(str).str.strip().str.upper()); cod_lista.discard('CAR')
cod_lista.add(COD_DIA)

cars = gpd.read_file(os.path.join(ROOT, 'CAR_Cabeceiras'), layer='CAR_Cabeceiras').drop_duplicates('cod_imovel')
cars['cod_imovel'] = cars['cod_imovel'].astype(str).str.upper()
sub = cars[cars.cod_imovel.isin(cod_lista)][['cod_imovel', 'geometry']].to_crs(4326)
d = gpd.read_file(os.path.join(ROOT, 'CAR_MT', 'AREA_IMOVEL_1.shp'))
dia = d[d.cod_imovel.astype(str).str.upper() == COD_DIA][['cod_imovel', 'geometry']].to_crs(4326)
sub = pd.concat([sub, dia], ignore_index=True)
sub = gpd.GeoDataFrame(sub, geometry='geometry', crs=4326)
print('features:', len(sub))

feats = [ee.Feature(ee.Geometry(g.simplify(0.0001).__geo_interface__), {'cod': c})
         for c, g in zip(sub.cod_imovel, sub.geometry)]
FC = ee.FeatureCollection(feats)

area = pd.read_csv(os.path.join(OUT, 'car_faltantes_LAPIG.csv'), dtype={'cod_imov': str}).set_index('cod_imov')['area_ha']

cov = ee.Image('projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_coverage_v3')
g = {y: cov.select(f'classification_{y}').remap(FRM, TO, 8) for y in CY}

def run(bands, label):
    """bands: lista de (nome, imagem). Consulta em blocos; devolve dict cod -> {nome: fração}."""
    res = {}
    CH = 40
    for i in range(0, len(bands), CH):
        chunk = bands[i:i + CH]
        img = ee.Image.cat([b.rename(n) for n, b in chunk])
        fc = img.reduceRegions(collection=FC, reducer=ee.Reducer.mean(), scale=30, tileScale=4)
        info = fc.getInfo()
        for f in info['features']:
            p = f['properties']
            cur = res.setdefault(p['cod'], {})
            for n, _ in chunk:
                cur[n] = p.get(n)
        print('  %s %d-%d/%d ok (%.0f s)' % (label, i + 1, min(i + CH, len(bands)), len(bands), time.time() - t0), flush=True)
    return res

t0 = time.time()

# composição por grupo e ano
bands = [(f'c{y}_{GN[k-1]}', g[y].eq(k)) for y in CY for k in range(1, 9)]
comp_frac = run(bands, 'composicao')

# conversões pasto -> grupo (ano y, destino != pastagem)
bands = []
for y in CY[1:]:
    past = g[y - 1].eq(1)
    for k in range(2, 9):
        bands.append((f'k{y}_{GN[k-1]}', past.multiply(g[y].eq(k))))
conv_frac = run(bands, 'conversoes')

# ganho/perda de pastagem
bands = []
for y in CY[1:]:
    prev, cur = g[y - 1].eq(1), g[y].eq(1)
    both = prev.multiply(cur)
    bands.append((f'ganho_{y}', cur.subtract(both)))
    bands.append((f'perda_{y}', prev.subtract(both)))
gp_frac = run(bands, 'ganho/perda')

# transições nos pares-âncora
bands = []
for a in ANCH:
    for i in range(1, 9):
        for f in range(1, 9):
            bands.append((f't{a}_{GN[i-1]}_{GN[f-1]}', g[a].eq(i).multiply(g[2025].eq(f))))
tr_frac = run(bands, 'transicoes')

print('consultas concluídas em %.1f min' % ((time.time() - t0) / 60))

# ---------- montagem ----------
def area_of(cod):
    return float(area.get(cod, 0.0)) or 1.0

codes = list(comp_frac.keys())

uso = []
for cod in codes:
    a = area_of(cod)
    row = {'cod_imov': cod}
    for y in CY:
        for k in GN:
            row[f'{k}_{y}'] = round((comp_frac[cod].get(f'c{y}_{k}') or 0) * a, 1)
    uso.append(row)
uso = pd.DataFrame(uso)

conv_rows = []
for cod in codes:
    a = area_of(cod)
    for y in CY[1:]:
        for k in GN[1:]:
            v = round((conv_frac[cod].get(f'k{y}_{k}') or 0) * a, 1)
            if v > 0:
                conv_rows.append({'cod_imov': cod, 'ano': y, 'destino': k, 'ha': v})
conv = pd.DataFrame(conv_rows)

gp_rows = []
for cod in codes:
    a = area_of(cod)
    for y in CY[1:]:
        gv = round((gp_frac[cod].get(f'ganho_{y}') or 0) * a, 1)
        pv = round((gp_frac[cod].get(f'perda_{y}') or 0) * a, 1)
        if gv or pv:
            gp_rows.append({'cod_imov': cod, 'ano': y, 'ganho_ha': gv, 'perda_ha': pv})
gp = pd.DataFrame(gp_rows)

tr_rows = []
for cod in codes:
    a = area_of(cod)
    for an in ANCH:
        for i in GN:
            for f in GN:
                v = round((tr_frac[cod].get(f't{an}_{i}_{f}') or 0) * a, 1)
                if v > 0:
                    tr_rows.append({'cod_imov': cod, 'ano_ini': an, 'ano_fim': 2025,
                                    'de': i, 'para': f, 'ha': v})
tr = pd.DataFrame(tr_rows)

# main + persistência 2019-2025
main = pd.read_csv(os.path.join(OUT, 'car_faltantes_LAPIG.csv'), dtype={'cod_imov': str})
anos_v = [y for y in range(2019, 2026)]
low = main[[f'vigor_baixo_{y}' for y in anos_v]].sum(axis=1)
tot = low + main[[f'vigor_medio_{y}' for y in anos_v]].sum(axis=1) + main[[f'vigor_alto_{y}' for y in anos_v]].sum(axis=1)
main['pers_baixo_2019_2025_pct'] = np.where(tot > 0, (100 * low / tot).round(1), np.nan)

nota = pd.DataFrame({'nota': [
    'CARs solicitados (lista LAPIG) — 276 códigos, todos calculados.',
    'Aba faltantes: resumo (área, pastagem 1985-2025, vigor, persistência 2019-2025).',
    'Aba uso_grupos: hectares por grupo de uso e ano (1985-2025), em colunas grupo_ano.',
    'Aba conversoes: eventos anuais de pastagem convertida para cada grupo de destino (ha).',
    'Aba ganho_perda: ganho e perda anual de pastagem (ha).',
    'Aba transicoes: matriz de grupos nos pares-âncora 1985→2025, 2000→2025 e 2020→2025 (só fluxos > 0).',
    'Fonte: MapBiomas Coleção 11, consulta interativa ao GEE (polígono integral de cada CAR, inclusive sobreposições).',
    'Vigor do resumo: 2000-2002 e 2019-2025 calculado localmente para 275 CARs; CAR de Diamantino com 2000-2025 (GEE).',
    'Pequenas diferenças (<1%) entre abas possível por arredondamento/grade.',
]})

xl = os.path.join(OUT, 'car_faltantes_LAPIG.xlsx')
with pd.ExcelWriter(xl, engine='openpyxl') as w:
    main.to_excel(w, sheet_name='faltantes', index=False)
    uso.to_excel(w, sheet_name='uso_grupos', index=False)
    conv.to_excel(w, sheet_name='conversoes', index=False)
    gp.to_excel(w, sheet_name='ganho_perda', index=False)
    tr.to_excel(w, sheet_name='transicoes', index=False)
    nota.to_excel(w, sheet_name='nota', index=False)
import shutil
shutil.copyfile(xl, os.path.join(DL, 'CAR_solicitados.xlsx'))
print('ok:', xl, '%.1f MB' % (os.path.getsize(xl) / 1e6), '| uso %d | conv %d | gp %d | tr %d' % (len(uso), len(conv), len(gp), len(tr)))

