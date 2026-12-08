"""Auditoria dos 276 CARs solicitados:
  - completude de vigor (2000-2025) e transições (3 pares)
  - comparação do método atual (média x área) com a estatística por contagem de pixels 30 m
    (padrão do código de área do MapBiomas) em uma amostra de CARs.
"""
import io, sys, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import ee, geopandas as gpd, pandas as pd
import numpy as np

ee.Initialize(project='anapretto')
ROOT = r'C:\Users\anaca\Desktop\WWF'
XL = os.path.join(ROOT, 'entregas', 'car_faltantes_LAPIG.xlsx')
COD_DIA = 'MT-5103502-BA7772371F76447FB987114F652E9D75'
ANOS = list(range(2000, 2026))
PAIRS = [(1985, 2025), (2000, 2025), (2020, 2025)]

f = pd.read_excel(XL, 'faltantes', dtype={'cod_imov': str})
tr = pd.read_excel(XL, 'transicoes', dtype={'cod_imov': str})
uso = pd.read_excel(XL, 'uso_grupos', dtype={'cod_imov': str})
conv = pd.read_excel(XL, 'conversoes', dtype={'cod_imov': str})
print('CARs:', len(f))

# --- completude ---
falta_vig = []
for r in f.itertuples():
    for y in ANOS:
        cols = [f'vigor_baixo_{y}', f'vigor_medio_{y}', f'vigor_alto_{y}']
        if any(pd.isna(getattr(r, c, np.nan)) for c in cols):
            falta_vig.append((r.cod_imov, y)); break
print('CARs com algum ano de vigor faltando:', len(falta_vig))

pares_por_car = tr.groupby('cod_imov').apply(lambda g: set(zip(g.ano_ini, g.ano_fim)))
sem_pares = [c for c in f.cod_imov if not all(p in pares_por_car.get(c, set()) for p in PAIRS)]
print('CARs sem os 3 pares de transição:', len(sem_pares), sem_pares[:5])

# composição soma a área?
comp_cols = [f'{g}_{y}' for y in range(1985, 2026) for g in
             ['pastagem','soja','outras_culturas','silvicultura','mosaico','vegetacao_nativa','demais','nao_obs']]
soma2025 = uso.set_index('cod_imov')[[f'{g}_2025' for g in
           ['pastagem','soja','outras_culturas','silvicultura','mosaico','vegetacao_nativa','demais','nao_obs']]].sum(axis=1)
area = f.set_index('cod_imov')['area_ha']
dif = (soma2025 - area).abs()
print('composição 2025 x área: diferença mediana %.2f ha | máx %.2f ha' % (dif.median(), dif.max()))

# soma vigor = pasto?
for y in (2000, 2010, 2025):
    s = f[[f'vigor_baixo_{y}', f'vigor_medio_{y}', f'vigor_alto_{y}']].sum(axis=1) - f[f'pasto_{y}']
    print('vigor x pasto %d: diferença máx %.2f ha' % (y, s.abs().max()))

# --- estatística MapBiomas: contagem de pixels 30 m vs média x área (amostra) ---
amostra = f.sample(min(12, len(f)), random_state=7).cod_imov.tolist()
cars = gpd.read_file(os.path.join(ROOT, 'CAR_Cabeceiras'), layer='CAR_Cabeceiras').drop_duplicates('cod_imovel')
cars['cod_imovel'] = cars.cod_imovel.astype(str).str.upper()
sub = cars[cars.cod_imovel.isin(set(amostra))][['cod_imovel', 'geometry']].to_crs(4326)
d = gpd.read_file(os.path.join(ROOT, 'CAR_MT', 'AREA_IMOVEL_1.shp'))
dia = d[d.cod_imovel.astype(str).str.upper() == COD_DIA][['cod_imovel', 'geometry']].to_crs(4326)
sub = pd.concat([sub, dia], ignore_index=True)
sub = gpd.GeoDataFrame(sub, geometry='geometry', crs=4326).drop_duplicates('cod_imovel')

FC = ee.FeatureCollection([ee.Feature(ee.Geometry(g.simplify(0.0001).__geo_interface__), {'cod': c})
                           for c, g in zip(sub.cod_imovel, sub.geometry)])
cov = ee.Image('projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_coverage_v3')
vig = ee.Image('projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_pasture_vigor_v1')

for y in (2005, 2015, 2025):
    hist_p = cov.select(f'classification_{y}').reduceRegions(
        FC, ee.Reducer.frequencyHistogram(), scale=30, tileScale=4).getInfo()
    hist_v = vig.select(f'classification_{y}').reduceRegions(
        FC, ee.Reducer.frequencyHistogram(), scale=30, tileScale=4).getInfo()
    hv = {ft['properties']['cod']: (ft['properties'].get('histogram') or {}) for ft in hist_v['features']}
    hp = {ft['properties']['cod']: (ft['properties'].get('histogram') or {}) for ft in hist_p['features']}
    print('\n--- %d: contagem de pixels 30 m (MapBiomas) x média x área ---' % y)
    for cod in list(hv)[:5]:
        row = f[f.cod_imov == cod].iloc[0]
        pasto_cnt = float(hp[cod].get('15', 0)) * 0.09
        v = sum(float(hv[cod].get(str(k), 0)) * 0.09 for k in (1, 2, 3))
        print('%s | pasto: contagem %.1f x planilha %.1f | vigor: contagem %.1f x planilha %.1f' % (
            cod[:20], pasto_cnt, row[f'pasto_{y}'], v,
            row[f'vigor_baixo_{y}'] + row[f'vigor_medio_{y}'] + row[f'vigor_alto_{y}']))
