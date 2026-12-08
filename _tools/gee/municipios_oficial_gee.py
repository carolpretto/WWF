"""Estatísticas MUNICIPAIS oficiais direto do GEE (MapBiomas Col. 11) por município,
no polígono do município (FAO/GAUL 2015 nível 2), independente dos CARs.
Substitui a versão 'soma de CARs'. Saída: estatisticas_por_municipio.xlsx + zip.
"""
import io, sys, os, json, zipfile, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import ee, geopandas as gpd, pandas as pd
import unicodedata

ee.Initialize(project='anapretto')
ROOT = r'C:\Users\anaca\Desktop\WWF'
OUT = os.path.join(ROOT, 'entregas')
DL = os.path.join(ROOT, 'docs', 'downloads')
PX = 0.09
ANOS = list(range(1985, 2026))

def norm(s):
    s = unicodedata.normalize('NFKD', str(s)).encode('ascii', 'ignore').decode()
    return ' '.join(s.lower().split())

# municípios do recorte (nome, uf, código IBGE pelo prefixo do CAR)
cars = gpd.read_file(os.path.join(ROOT, 'CAR_Cabeceiras'), layer='CAR_Cabeceiras',
                     columns=['cod_imovel', 'municipio', 'uf', 'ind_status'])
cars['cod_imovel'] = cars.cod_imovel.astype(str).str.upper()
muns = (cars.groupby(['uf', 'municipio']).size().reset_index(name='n')
        .sort_values('n', ascending=False))
muns['cod_ibge'] = [c.cod_imovel.split('-')[1][:7] if False else None for c in [None]*len(muns)]
# código IBGE: primeiro código do município
first = cars.groupby(['uf', 'municipio']).cod_imovel.first().reset_index()
muns = muns.merge(first, on=['uf', 'municipio'])
muns['cod_ibge'] = muns.cod_imovel.str.split('-').str[1].str[:7]
muns = muns.drop(columns=['cod_imovel'])
print('municípios:', len(muns))

# polígonos GAUL
gaul = ee.FeatureCollection('FAO/GAUL/2015/level2').filter(ee.Filter.eq('ADM0_NAME', 'Brazil')).filter(ee.Filter.inList('ADM1_NAME', ['Mato Grosso','Mato Grosso do Sul']))
info = gaul.getInfo()['features']
idx = {}
for ft in info:
    p = ft['properties']
    idx.setdefault((norm(p.get('ADM1_NAME')), norm(p.get('ADM2_NAME'))), ft['geometry'])
print('polígonos GAUL:', len(idx))

feats = []
usados = set()
for r in muns.itertuples():
    key = (norm(r.uf if False else {'MT': 'Mato Grosso', 'MS': 'Mato Grosso do Sul'}.get(r.uf, r.uf)), norm(r.municipio))
    geom = idx.get(key)
    if geom is None:
        # tenta só pelo nome
        cand = [g for (uf_, nome), g in idx.items() if nome == norm(r.municipio)]
        if len(cand) == 1:
            geom = cand[0]
    if geom is None:
        print('SEM POLÍGONO:', r.municipio, r.uf); continue
    feats.append(ee.Feature(ee.Geometry(geom), {'mun': r.municipio, 'uf': r.uf, 'cod': r.cod_ibge}))
    usados.add((r.municipio, r.uf))
print('com polígono:', len(feats))
FC = ee.FeatureCollection(feats)

# nomes de classes
serie = json.load(open(os.path.join(ROOT, 'docs', 'data', 'regional_serie.json'), encoding='utf-8'))
NOMES = {int(k): v for k, v in serie['classes_nomes'].items()}

cov = ee.Image('projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_coverage_v3')
t0 = time.time()
rows = []
for y in ANOS:
    b = cov.select(f'classification_{y}').rename(f'c{y}')
    h = b.reduceRegions(FC, ee.Reducer.frequencyHistogram(), scale=30, tileScale=4).getInfo()
    for ft in h['features']:
        p = ft['properties']
        hist = p.get('histogram') or {}
        for k, v in hist.items():
            cid = int(round(float(k)))
            ha = round(float(v) * PX, 1)
            if ha > 0:
                rows.append({'municipio': p['mun'], 'uf': p['uf'], 'cod_ibge': p['cod'],
                             'ano': y, 'classe_id': cid, 'classe': NOMES.get(cid, 'Classe %d' % cid),
                             'area_ha': ha})
    print('%d | %d linhas | %.0f s' % (y, len(rows), time.time() - t0), flush=True)

df = pd.DataFrame(rows).sort_values(['uf', 'municipio', 'ano', 'classe_id'])
nota = pd.DataFrame({'nota': [
    'Estatísticas OFICIAIS do MapBiomas (Coleção 11) por MUNICÍPIO, no polígono do município (FAO/GAUL 2015 nível 2).',
    'Área = pixels de 30 m por classe x 0,09 ha (padrão MapBiomas); não depende do CAR nem de sobreposição de cadastros.',
    'Colunas: municipio, uf, cod_ibge, ano, classe_id, classe, area_ha.',
    'Cobertura: %d municípios do recorte das cabeceiras.' % len(feats),
]})
xl = os.path.join(OUT, 'estatisticas_por_municipio.xlsx')
with pd.ExcelWriter(xl, engine='openpyxl') as w:
    df.to_excel(w, sheet_name='uso_territorio_oficial', index=False)
    nota.to_excel(w, sheet_name='nota', index=False)
z = os.path.join(DL, 'estatisticas_municipio.zip')
with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zz:
    zz.write(xl, 'estatisticas_por_municipio.xlsx')
print('ok: %d linhas | %.1f MB | %.1f min' % (len(df), os.path.getsize(z)/1e6, (time.time()-t0)/60))

