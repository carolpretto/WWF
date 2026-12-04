"""Baixa estatísticas OFICIAIS do MapBiomas (Col. 11) por MUNICÍPIO (agrobr),
para os municípios com CAR ativo nas cabeceiras. Gera:
  docs/data/terr_municipios.json   -> {municipios: {nome: {uf, anos:{ano:{classe:ha}}}}}
  entregas/tabelas/oficial_uso_municipios.csv (cache/resume)
"""
import io, sys, os, json, asyncio, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import pandas as pd
from agrobr.mapbiomas import cobertura

ROOT = r'C:\Users\anaca\Desktop\WWF'
DOCS = os.path.join(ROOT, 'docs', 'data')
CACHE = os.path.join(ROOT, 'entregas', 'tabelas', 'oficial_uso_municipios.csv')

v = pd.read_csv(os.path.join(ROOT, 'docs', 'downloads', 'planilha_vigor.csv'),
                dtype={'cod_imov': str}, usecols=['cod_imov', 'municipio', 'uf'])
m = (v.groupby('municipio')['uf'].agg(lambda s: s.value_counts().index[0]).reset_index())
m = m.sort_values('municipio').reset_index(drop=True)
print('municípios:', len(m))

done = {}
if os.path.exists(CACHE):
    old = pd.read_csv(CACHE)
    done = {k: g for k, g in old.groupby('municipio')}
    print('cache:', len(done))

frames = []
if done:
    frames.append(pd.read_csv(CACHE))

falhas = []
for i, r in m.iterrows():
    nome, uf = r.municipio, r.uf
    if nome in done:
        continue
    for tent in range(3):
        try:
            df = asyncio.run(cobertura(nivel='municipio', municipio=nome, uf=uf, colecao=11))
            if df is None or not len(df):
                raise RuntimeError('vazio')
            df = df[['bioma', 'uf', 'municipio', 'classe_id', 'classe', 'nivel_0', 'ano', 'area_ha']].copy()
            frames.append(df)
            pd.concat(frames, ignore_index=True).to_csv(CACHE, index=False, encoding='utf-8-sig')
            print(f'[{i+1}/{len(m)}] {nome}/{uf}: {len(df)} linhas')
            break
        except Exception as e:
            print(f'[{i+1}/{len(m)}] {nome}/{uf} tentativa {tent+1} falhou: {str(e)[:90]}')
            time.sleep(3)
    else:
        falhas.append((nome, uf))

if falhas:
    print('FALHAS:', falhas)

df = pd.concat(frames, ignore_index=True).drop_duplicates(['municipio', 'ano', 'classe_id'])
df['municipio'] = df['municipio'].astype(str)
df['ano'] = df['ano'].astype(int)
df['classe_id'] = df['classe_id'].astype(int)
df['area_ha'] = df['area_ha'].astype(float)

out = {}
for nome, g in df.groupby('municipio'):
    uf = g['uf'].mode().iat[0]
    anos = {}
    for y, gy in g.groupby('ano'):
        d = gy.groupby('classe_id')['area_ha'].sum()
        anos[str(int(y))] = {str(int(k)): round(float(val), 1) for k, val in d.items()}
    out[str(nome)] = {'uf': str(uf), 'anos': anos}

p = os.path.join(DOCS, 'terr_municipios.json')
json.dump({'municipios': out}, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('gerado:', p, '%.1f MB' % (os.path.getsize(p) / 1e6), '| municípios:', len(out))
