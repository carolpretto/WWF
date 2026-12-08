"""Completa o vigor 2003-2018 dos 276 CARs solicitados via GEE interativo
e regrava a planilha (mantendo as demais abas) + cópia em docs/downloads.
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
ANOS_V = list(range(2000, 2026))
NOVOS = list(range(2003, 2019))

main = pd.read_csv(os.path.join(OUT, 'car_faltantes_LAPIG.csv'), dtype={'cod_imov': str})
area = main.set_index('cod_imov')['area_ha']

cars = gpd.read_file(os.path.join(ROOT, 'CAR_Cabeceiras'), layer='CAR_Cabeceiras').drop_duplicates('cod_imovel')
cars['cod_imovel'] = cars['cod_imovel'].astype(str).str.upper()
sub = cars[cars.cod_imovel.isin(set(main.cod_imov))][['cod_imovel', 'geometry']].to_crs(4326)
d = gpd.read_file(os.path.join(ROOT, 'CAR_MT', 'AREA_IMOVEL_1.shp'))
dia = d[d.cod_imovel.astype(str).str.upper() == COD_DIA][['cod_imovel', 'geometry']].to_crs(4326)
sub = pd.concat([sub, dia], ignore_index=True)
sub = gpd.GeoDataFrame(sub, geometry='geometry', crs=4326).drop_duplicates('cod_imovel')
print('features:', len(sub))

FC = ee.FeatureCollection([ee.Feature(ee.Geometry(g.simplify(0.0001).__geo_interface__), {'cod': c})
                           for c, g in zip(sub.cod_imovel, sub.geometry)])
vig = ee.Image('projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_pasture_vigor_v1')
cov = ee.Image('projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_coverage_v3')

t0 = time.time()
res = {}
CH = 40
bands = []
for y in NOVOS:
    past = cov.select(f'classification_{y}').eq(15)      # vigor só dentro da pastagem (mesma regra dos rasters locais)
    b = vig.select(f'classification_{y}')
    for k, nome in ((1, 'baixo'), (2, 'medio'), (3, 'alto')):
        bands.append((f'{nome}_{y}', past.multiply(b.eq(k))))
for i in range(0, len(bands), CH):
    chunk = bands[i:i + CH]
    img = ee.Image.cat([b.rename(n) for n, b in chunk])
    fc = img.reduceRegions(collection=FC, reducer=ee.Reducer.mean(), scale=30, tileScale=4)
    info = fc.getInfo()
    for f in info['features']:
        p = f['properties']; cod = p['cod']
        cur = res.setdefault(cod, {})
        for n, _ in chunk:
            cur[n] = p.get(n)
    print('bloco %d-%d/%d | %.0f s' % (i + 1, min(i + CH, len(bands)), len(bands), time.time() - t0), flush=True)

# monta colunas
# o produto de vigor é mascarado fora da pastagem: o "mean" do EE é a fração DENTRO
# da pastagem válida -> multiplicar pela área de pastagem do ano (não pela área total)
for nome in ('baixo', 'medio', 'alto'):
    for y in NOVOS:
        col = f'vigor_{nome}_{y}'
        main[col] = [round(float(res.get(c, {}).get(f'{nome}_{y}') or 0) * float(main.loc[main.cod_imov == c, f'pasto_{y}'].iloc[0] or 0), 1)
                     for c in main.cod_imov]
for y in NOVOS:
    main[f'sem_classe_{y}'] = (main[f'pasto_{y}'] -
        main[[f'vigor_baixo_{y}', f'vigor_medio_{y}', f'vigor_alto_{y}']].sum(axis=1)).round(1)

# persistência 2019-2025 (recalcula a partir das colunas de vigor)
vy = list(range(2019, 2026))
low = main[[f'vigor_baixo_{y}' for y in vy]].sum(axis=1)
tot = low + main[[f'vigor_medio_{y}' for y in vy]].sum(axis=1) + main[[f'vigor_alto_{y}' for y in vy]].sum(axis=1)
main['pers_baixo_2019_2025_pct'] = np.where(tot > 0, (100 * low / tot).round(1), np.nan)

# ordem final
front = ['cod_imov', 'municipio', 'uf', 'status', 'tipo', 'area_ha', 'area_dentro_ha', 'pct_dentro']
cols = front + [f'pasto_{y}' for y in range(1985, 2026)]
for y in ANOS_V:
    cols += [f'vigor_baixo_{y}', f'vigor_medio_{y}', f'vigor_alto_{y}', f'sem_classe_{y}']
cols += ['pers_baixo_2019_2025_pct']
main = main[cols]
main.to_csv(os.path.join(OUT, 'car_faltantes_LAPIG.csv'), index=False, encoding='utf-8-sig')

# planilha: preserva abas e substitui faltantes/nota
xl = os.path.join(OUT, 'car_faltantes_LAPIG.xlsx')
abas = {s: pd.read_excel(xl, s, dtype={'cod_imov': str}) for s in pd.ExcelFile(xl).sheet_names}
nota = pd.DataFrame({'nota': [
    'CARs solicitados (lista LAPIG) — 276 códigos, todos calculados.',
    'Aba faltantes: resumo (área, pastagem 1985-2025, vigor 2000-2025, persistência 2019-2025).',
    'Aba uso_grupos: hectares por grupo de uso e ano (1985-2025), em colunas grupo_ano.',
    'Aba conversoes: eventos anuais de pastagem convertida para cada grupo de destino (ha).',
    'Aba ganho_perda: ganho e perda anual de pastagem (ha).',
    'Aba transicoes: matriz de grupos nos pares-âncora 1985→2025, 2000→2025 e 2020→2025 (só fluxos > 0).',
    'Fonte: MapBiomas Coleção 11. Uso/conversões/transições por consulta interativa ao GEE; vigor 2000-2002 e 2019-2025 calculado localmente (rasters) e 2003-2018 por consulta interativa ao GEE.',
    'Pequenas diferenças (<1%) entre abas possível por arredondamento/grade.',
]})
with pd.ExcelWriter(xl, engine='openpyxl') as w:
    main.to_excel(w, sheet_name='faltantes', index=False)
    for s in ('uso_grupos', 'conversoes', 'ganho_perda', 'transicoes'):
        abas[s].to_excel(w, sheet_name=s, index=False)
    nota.to_excel(w, sheet_name='nota', index=False)
shutil.copyfile(xl, os.path.join(DL, 'CAR_solicitados.xlsx'))
print('ok:', xl, '%.1f MB' % (os.path.getsize(xl) / 1e6), '| %.1f min' % ((time.time() - t0) / 60))
