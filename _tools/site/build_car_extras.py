"""Gera extras por CAR para a aba de consulta:
  composicao (8 grupos nos anos-âncora), transicoes (top fluxos por par), conversoes (por grupo),
  persistencia (percentual de baixo vigor na série).
Saída: docs/data/cars/extras/<mesmo nome do shard>.json
"""
import io, sys, os, json, re, unicodedata, glob
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import pandas as pd
import numpy as np

ROOT = r'C:\Users\anaca\Desktop\WWF'
TAB = os.path.join(ROOT, 'entregas', 'tabelas')
CARS = os.path.join(ROOT, 'docs', 'data', 'cars')
OUT = os.path.join(CARS, 'extras')
os.makedirs(OUT, exist_ok=True)

def slug(s):
    s = unicodedata.normalize('NFKD', str(s)).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-zA-Z0-9]+', '_', s).strip('_').lower() or 'sem_municipio'

GRUPOS = ['pastagem', 'soja', 'outras_culturas', 'silvicultura', 'mosaico',
          'vegetacao_nativa', 'demais', 'nao_obs']
ANCH = [1985, 2000, 2010, 2015, 2020, 2025]
PAIRS = [(1985, 2025), (2000, 2025), (2020, 2025)]

# composição
comp = pd.read_csv(os.path.join(TAB, 'composicao_uso_por_car.csv'), dtype={'cod_imov': str})
comp_idx = comp.set_index('cod_imov')
print('composição:', comp.shape)

# transições (top fluxos)
tr = pd.read_csv(os.path.join(TAB, 'transicoes_ancora_por_car.csv'), dtype={'cod_imov': str})
mask = (((tr.ano_ini == 1985) & (tr.ano_fim == 2025)) |
        ((tr.ano_ini == 2000) & (tr.ano_fim == 2025)) |
        ((tr.ano_ini == 2020) & (tr.ano_fim == 2025)))
tr = tr[mask]
tr = tr.sort_values(['cod_imov', 'ano_ini', 'ano_fim', 'area_ha'], ascending=[True, True, True, False])
tr = tr.groupby(['cod_imov', 'ano_ini', 'ano_fim']).head(5)
print('transições (top5, 3 pares):', tr.shape)

# conversões por grupo (totais)
conv = pd.read_csv(os.path.join(TAB, 'conversao_destino_por_car.csv'), dtype={'cod_imov': str})
ycols = [c for c in conv.columns if c.isdigit()]
conv['total'] = conv[ycols].sum(axis=1)
conv = conv[conv.total > 0]

# persistência
v = pd.read_csv(os.path.join(ROOT, 'docs', 'downloads', 'planilha_vigor.csv'), dtype={'cod_imov': str})
anos = list(range(2000, 2026))
low = v[[f'vigor_baixo_{y}' for y in anos]].sum(axis=1)
val = low + v[[f'vigor_medio_{y}' for y in anos]].sum(axis=1) + v[[f'vigor_alto_{y}' for y in anos]].sum(axis=1)
v['low_pct'] = np.where(val > 0, 100 * low / val, np.nan)
pers = v.set_index('cod_imov')['low_pct']

# bbox em coordenadas de pixel dos mapas anuais (uso stride 24; vigor stride 8)
import geopandas as gpd
import shapely
X0, Y0, RES = 4339380.0, 8478810.0, 30.0
R0, C0 = 1487, 1371          # janela da região na grade 5880/30m
SUB = gpd.read_file(os.path.join(ROOT, 'CAR_Cabeceiras'), layer='CAR_Cabeceiras').drop_duplicates('cod_imovel')
SUB = SUB[SUB.ind_status == 'AT'].to_crs(5880)
bounds = {r.cod_imovel: r.geometry.bounds for r in SUB.itertuples()}

def px_bbox(b, stride, WMAX, HMAX):
    x0, y0, x1, y1 = b
    px0 = ((x0 - X0) / RES - C0) / stride
    px1 = ((x1 - X0) / RES - C0) / stride
    py0 = ((Y0 - y1) / RES - R0) / stride
    py1 = ((Y0 - y0) / RES - R0) / stride
    return [max(0, int(px0)), max(0, int(py0)),
            min(WMAX, int(np.ceil(px1))), min(HMAX, int(np.ceil(py1)))]

# monta extras por CAR
extras = {}
def put(cod, key, val):
    extras.setdefault(cod, {})[key] = val

for cod in comp_idx.index:
    row = comp_idx.loc[cod]
    put(cod, 'comp', {g: [int(round(row.get(f'{g}_{y}', 0) or 0)) for y in ANCH] for g in GRUPOS})

for cod, grp in tr.groupby('cod_imov'):
    lst = [{'i': int(r.ano_ini), 'f': int(r.ano_fim), 'de': r.grupo_ini, 'para': r.grupo_fim,
            'ha': int(round(r.area_ha))} for r in grp.itertuples()]
    put(cod, 'tr', lst)

for cod, grp in conv.groupby('cod_imov'):
    d = {}
    for r in grp.itertuples():
        if r.total >= 1:
            d[r.grupo] = int(round(d.get(r.grupo, 0) + r.total))
    put(cod, 'conv', d)

for cod, lp in pers.items():
    if pd.notna(lp):
        put(cod, 'pers', round(float(lp), 1))

# recortes nos mapas anuais (uso 986x1256 px @720m; uso8 2959x3768 @240m; vigor 2959x3768)
for cod, b in bounds.items():
    put(cod, 'ub', px_bbox(b, 24, 986, 1256))
    put(cod, 'ub8', px_bbox(b, 8, 2959, 3768))
    put(cod, 'ub6', px_bbox(b, 6, 3944, 5024))
    put(cod, 'vb', px_bbox(b, 8, 2959, 3768))
    put(cod, 'vb6', px_bbox(b, 6, 3944, 5024))

print('CARs com extras:', len(extras))

# distribui nos shards (por município)
shards = {}
for f in glob.glob(os.path.join(CARS, '*.json')):
    if f.endswith('index.json'):
        continue
    data = json.load(open(f, encoding='utf-8'))
    name = os.path.basename(f)
    for car in data['cars']:
        e = extras.get(car['cod'])
        if e:
            shards.setdefault(name, {})[car['cod']] = e

for name, d in shards.items():
    json.dump(d, open(os.path.join(OUT, name), 'w', encoding='utf-8'), separators=(',', ':'))
print('shards de extras:', len(shards))
tot = sum(os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT))
print('tamanho extras: %.1f MB' % (tot / 1e6))
