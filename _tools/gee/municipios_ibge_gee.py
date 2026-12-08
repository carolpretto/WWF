"""Estatísticas municipais OFICIAIS via GEE sobre a malha municipal do IBGE (2022).
- polígonos: IBGE malha municipal 2022 (MT/MS), filtrados pelos 80 municípios do recorte
- dados: MapBiomas Col. 11, contagem de pixels de 30 m por classe x 0,09 ha
Saída: estatisticas_por_municipio.xlsx (uso_territorio_oficial) + zip.
"""
import io, sys, os, json, zipfile, time, unicodedata
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import ee, geopandas as gpd, pandas as pd

ee.Initialize(project='anapretto')
ROOT = r'C:\Users\anaca\Desktop\WWF'
OUT = os.path.join(ROOT, 'entregas')
DL = os.path.join(ROOT, 'docs', 'downloads')
IBGE = os.path.join(ROOT, 'dados_entrada', 'ibge')
PX = 0.09
ANOS = list(range(1985, 2026))

def noacc(s):
    return unicodedata.normalize('NFKD', str(s)).encode('ascii', 'ignore').decode()

def norm(s):
    return ' '.join(noacc(s).lower().split())

# códigos IBGE dos municípios do recorte (prefixo do CAR)
cars = gpd.read_file(os.path.join(ROOT, 'CAR_Cabeceiras'), layer='CAR_Cabeceiras', columns=['cod_imovel'])
cars['cod_imovel'] = cars.cod_imovel.astype(str).str.upper()
codigos = set(cars.cod_imovel.str.split('-').str[1].str[:7])
print('códigos IBGE alvo:', len(codigos))

# malha IBGE
gdfs = []
for uf in ('MT', 'MS'):
    z = os.path.join(IBGE, f'{uf}_Municipios_2022.zip')
    g = gpd.read_file(f'zip://{z}')
    gdfs.append(g)
malha = pd.concat(gdfs, ignore_index=True)
malha = gpd.GeoDataFrame(malha, geometry='geometry', crs=gdfs[0].crs)
malha['CD_MUN'] = malha.CD_MUN.astype(str)
sel = malha[malha.CD_MUN.isin(codigos)].to_crs(4326)
print('municípios encontrados na malha:', len(sel), 'de', len(codigos))
faltando = codigos - set(sel.CD_MUN)
if faltando:
    print('SEM MALHA:', sorted(faltando))

sel = sel.copy()
sel['geometry'] = sel.geometry.simplify(0.0005, preserve_topology=True)
feats = [ee.Feature(ee.Geometry(r.geometry.__geo_interface__),
                    {'mun': str(r.NM_MUN), 'uf': str(r.SIGLA_UF), 'cod': str(r.CD_MUN)})
         for r in sel.itertuples()]
FC = ee.FeatureCollection(feats)
print('features:', len(feats))

NOMES = {int(k): v for k, v in json.load(open(os.path.join(ROOT, 'docs', 'data', 'regional_serie.json'), encoding='utf-8'))['classes_nomes'].items()}
cov = ee.Image('projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_coverage_v3')

t0 = time.time()
rows = []
for y in ANOS:
    b = cov.select(f'classification_{y}').rename(f'c{y}')
    h = b.reduceRegions(FC, ee.Reducer.frequencyHistogram(), scale=30, tileScale=4).getInfo()
    for ft in h['features']:
        p = ft['properties']; hist = p.get('histogram') or {}
        for k, v in hist.items():
            cid = int(round(float(k)))
            ha = round(float(v) * PX, 1)
            if ha > 0:
                rows.append({'municipio': noacc(p['mun']), 'uf': p['uf'], 'cod_ibge': p['cod'], 'ano': y,
                             'classe_id': cid, 'classe': NOMES.get(cid, 'Classe %d' % cid), 'area_ha': ha})
    print('%d | %d linhas | %.0f s' % (y, len(rows), time.time() - t0), flush=True)

df = pd.DataFrame(rows).sort_values(['uf', 'municipio', 'ano', 'classe_id'])
nota = pd.DataFrame({'nota': [
    'Estatísticas OFICIAIS por MUNICÍPIO: MapBiomas Coleção 11 sobre a malha municipal do IBGE (2022).',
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
print('ok: municípios %d | linhas %d | %.1f MB | %.1f min' % (df.municipio.nunique(), len(df), os.path.getsize(z)/1e6, (time.time()-t0)/60))
