"""Vigor dos 276 CARs solicitados — TODOS os anos (2000-2025) pelo GEE (método único)
+ comparação com o cálculo local dos rasters (anos em que os dois existem).

Saídas:
  entregas/car_faltantes_LAPIG.xlsx (aba faltantes regravada; nova aba comparacao_vigor)
  docs/downloads/CAR_solicitados.xlsx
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
ANOS = list(range(2000, 2026))
LOCAIS = [2000, 2001, 2002] + list(range(2019, 2026))   # anos que vieram dos rasters locais

main = pd.read_csv(os.path.join(OUT, 'car_faltantes_LAPIG.csv'), dtype={'cod_imov': str})
antes = main.copy()   # para comparação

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

t0 = time.time()
res = {}
CH = 40
bands = []
for y in ANOS:
    b = vig.select(f'classification_{y}')
    for k, nome in ((1, 'baixo'), (2, 'medio'), (3, 'alto')):
        bands.append((f'{nome}_{y}', b.eq(k)))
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

# áreas: fração (dentro da pastagem válida) x área de pastagem do ano (mesma fonte GEE)
pasto = main.set_index('cod_imov')
for nome in ('baixo', 'medio', 'alto'):
    for y in ANOS:
        main[f'vigor_{nome}_{y}'] = [round(float(res.get(c, {}).get(f'{nome}_{y}') or 0) * float(pasto.loc[c, f'pasto_{y}'] or 0), 1)
                                     for c in main.cod_imov]
for y in ANOS:
    main[f'sem_classe_{y}'] = (main[f'pasto_{y}'] -
        main[[f'vigor_baixo_{y}', f'vigor_medio_{y}', f'vigor_alto_{y}']].sum(axis=1)).round(1)

# ---------- comparação GEE x local ----------
comp = []
for y in LOCAIS:
    for classe in ('baixo', 'medio', 'alto'):
        col = f'vigor_{classe}_{y}'
        a = antes[col].astype(float).values
        b = main[col].astype(float).values
        dif = b - a
        tot_a, tot_b = a.sum(), b.sum()
        comp.append({'ano': y, 'classe': classe,
                     'local_ha': round(float(tot_a), 1), 'gee_ha': round(float(tot_b), 1),
                     'dif_total_ha': round(float(tot_b - tot_a), 1),
                     'dif_pct': round(100 * (tot_b - tot_a) / tot_a, 2) if tot_a else None,
                     'mae_ha': round(float(np.mean(np.abs(dif))), 1),
                     'corr': round(float(np.corrcoef(a, b)[0, 1]), 4) if a.std() and b.std() else None})
comp = pd.DataFrame(comp)
print('\ncomparação por ano (soma das 3 classes):')
summ = comp.groupby('ano').agg(local=('local_ha', 'sum'), gee=('gee_ha', 'sum')).reset_index()
summ['dif_pct'] = (100 * (summ.gee - summ.local) / summ.local).round(2)
print(summ.to_string(index=False))

# persistência e ordem das colunas
vy = list(range(2019, 2026))
low = main[[f'vigor_baixo_{y}' for y in vy]].sum(axis=1)
tot = low + main[[f'vigor_medio_{y}' for y in vy]].sum(axis=1) + main[[f'vigor_alto_{y}' for y in vy]].sum(axis=1)
main['pers_baixo_2019_2025_pct'] = np.where(tot > 0, (100 * low / tot).round(1), np.nan)

front = ['cod_imov', 'municipio', 'uf', 'status', 'tipo', 'area_ha', 'area_dentro_ha', 'pct_dentro']
cols = front + [f'pasto_{y}' for y in range(1985, 2026)]
for y in ANOS:
    cols += [f'vigor_baixo_{y}', f'vigor_medio_{y}', f'vigor_alto_{y}', f'sem_classe_{y}']
cols += ['pers_baixo_2019_2025_pct']
main = main[cols]
main.to_csv(os.path.join(OUT, 'car_faltantes_LAPIG.csv'), index=False, encoding='utf-8-sig')

xl = os.path.join(OUT, 'car_faltantes_LAPIG.xlsx')
abas = {s: pd.read_excel(xl, s, dtype={'cod_imov': str}) for s in pd.ExcelFile(xl).sheet_names}
med = summ.assign(metrica='soma 3 classes')[['ano', 'metrica', 'local', 'gee', 'dif_pct']]
nota = pd.DataFrame({'nota': [
    'CARs solicitados (lista LAPIG) — 276 códigos, todos calculados.',
    'Aba faltantes: resumo (área, pastagem 1985-2025, vigor 2000-2025, persistência 2019-2025).',
    'Vigor: todos os anos (2000-2025) calculados pelo MESMO método, por consulta interativa ao GEE (média da classe dentro da pastagem x área de pastagem do ano).',
    'Aba comparacao_vigor: confronto entre o cálculo dos rasters locais (2000-2002 e 2019-2025) e o GEE.',
    'Abas uso_grupos, conversoes, ganho_perda e transicoes: MapBiomas Coleção 11 via GEE.',
    'Pequenas diferenças (<1%) entre abas possível por arredondamento/grade.',
]})
with pd.ExcelWriter(xl, engine='openpyxl') as w:
    main.to_excel(w, sheet_name='faltantes', index=False)
    comp.to_excel(w, sheet_name='comparacao_vigor', index=False)
    for s in ('uso_grupos', 'conversoes', 'ganho_perda', 'transicoes'):
        abas[s].to_excel(w, sheet_name=s, index=False)
    nota.to_excel(w, sheet_name='nota', index=False)
shutil.copyfile(xl, os.path.join(DL, 'CAR_solicitados.xlsx'))
print('\nok:', xl, '%.1f MB | %.1f min' % (os.path.getsize(xl) / 1e6, (time.time() - t0) / 60))
