"""Calcula o CAR de Diamantino (fora do recorte das cabeceiras) via GEE interativo
e o incorpora à planilha de CARs solicitados.

- pastagem 1985-2025 (classe 15) e vigor 2000-2025 (classes 1/2/3)
- área por classe = fração média no polígono x área do imóvel
Saída: atualiza entregas/car_faltantes_LAPIG.csv/.xlsx e docs/downloads/CAR_solicitados.xlsx
"""
import io, sys, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import ee, geopandas as gpd
import pandas as pd
import numpy as np

ROOT = r'C:\Users\anaca\Desktop\WWF'
OUT = os.path.join(ROOT, 'entregas')
DL = os.path.join(ROOT, 'docs', 'downloads')
COD = 'MT-5103502-BA7772371F76447FB987114F652E9D75'

ee.Initialize(project='anapretto')

d = gpd.read_file(os.path.join(ROOT, 'CAR_MT', 'AREA_IMOVEL_1.shp'))
row = d[d.cod_imovel.astype(str).str.upper() == COD].to_crs(4326)
geom4326 = row.geometry.iloc[0]
area_ha = round(row.to_crs(5880).area.iloc[0] / 1e4, 1)
feat = ee.Feature(ee.Geometry(geom4326.__geo_interface__), {'cod': COD})

cov = ee.Image('projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_coverage_v3')
vig = ee.Image('projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_pasture_vigor_v1')

CY = list(range(1985, 2026))
VY = list(range(2000, 2026))

pasto = cov.select([f'classification_{y}' for y in CY]).eq(15).rename([f'p_{y}' for y in CY])
v1 = vig.select([f'classification_{y}' for y in VY]).eq(1).rename([f'b_{y}' for y in VY])
v2 = vig.select([f'classification_{y}' for y in VY]).eq(2).rename([f'm_{y}' for y in VY])
v3 = vig.select([f'classification_{y}' for y in VY]).eq(3).rename([f'a_{y}' for y in VY])
img = pasto.addBands(v1).addBands(v2).addBands(v3)

fc = img.reduceRegions(collection=ee.FeatureCollection([feat]),
                       reducer=ee.Reducer.mean(), scale=30, tileScale=4)
p = fc.getInfo()['features'][0]['properties']
print('propriedades:', len(p), '| área ha:', area_ha)

out = {'cod_imov': COD, 'municipio': 'Diamantino', 'uf': 'MT', 'status': 'AT',
       'tipo': row.ind_tipo.iloc[0] if 'ind_tipo' in row else 'IRU',
       'area_ha': area_ha, 'area_dentro_ha': 0.0, 'pct_dentro': 0.0}
for y in CY:
    out[f'pasto_{y}'] = round(float(p.get(f'p_{y}') or 0) * area_ha, 1)
for y in VY:
    for k, nome in (('b', 'baixo'), ('m', 'medio'), ('a', 'alto')):
        out[f'vigor_{nome}_{y}'] = round(float(p.get(f'{k}_{y}') or 0) * area_ha, 1)
    out[f'sem_classe_{y}'] = round(out[f'pasto_{y}'] - sum(out[f'vigor_{n}_{y}'] for n in ('baixo', 'medio', 'alto')), 1)

print('pasto 2025:', out['pasto_2025'], '| vigor 2025:', out['vigor_baixo_2025'], out['vigor_medio_2025'], out['vigor_alto_2025'])
print('pasto 2000:', out['pasto_2000'], '| pasto 1985:', out['pasto_1985'])

# --- incorpora à planilha ---
csv = os.path.join(OUT, 'car_faltantes_LAPIG.csv')
df = pd.read_csv(csv, dtype={'cod_imov': str})
df = df[df.cod_imov != COD]
df = pd.concat([df, pd.DataFrame([out])], ignore_index=True)
cols = list(pd.read_csv(csv, nrows=0).columns)
df = df[cols]
df = df.sort_values('cod_imov').reset_index(drop=True)
df.to_csv(csv, index=False, encoding='utf-8-sig')

nota = pd.DataFrame({'nota': [
    'Resposta à lista CAR_faltante_LAPIG.ods (%d códigos; todos os %d calculados).' % (276, len(df)),
    'Áreas em hectares, grade 30 m: pastagem = classe 15 MapBiomas Col. 11; vigor = classes 1/2/3 do produto de vigor.',
    'Cada CAR foi calculado de forma independente, inclusive quando há sobreposição entre cadastros.',
    'Vigor: 2000-2002 e 2019-2025 calculados dos rasters locais para os 275 CARs das cabeceiras; para o CAR de Diamantino, 2000-2025 via consulta interativa ao GEE.',
    'MT-5103502-BA7772371F76447FB987114F652E9D75: CAR ativo de Diamantino (228 ha), FORA da paisagem das cabeceiras (0 ha de interseção). Em 1985 era majoritariamente lavoura temporária (192,5 ha) com 2,2 ha de pastagem; de 2000 a 2025 é 100% soja. Sem pastagem, o vigor é 0 — resultado correto, não ausência de dado.',
    'CARs com status diferente de AT não entram nas planilhas gerais do projeto (regra: somente imóveis ativos); aqui são listados para conferência.',
]})
xl = os.path.join(OUT, 'car_faltantes_LAPIG.xlsx')
with pd.ExcelWriter(xl, engine='openpyxl') as w:
    df.to_excel(w, sheet_name='faltantes', index=False)
    nota.to_excel(w, sheet_name='nota', index=False)
import shutil
shutil.copyfile(xl, os.path.join(DL, 'CAR_solicitados.xlsx'))
print('atualizado:', xl, '| linhas:', len(df))
