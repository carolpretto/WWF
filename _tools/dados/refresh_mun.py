"""Re-baixa as estatísticas oficiais municipais do zero (cache v2), em lotes.
Uso: python refresh_mun.py [n]
"""
import io, sys, os, asyncio, time, unicodedata
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import pandas as pd
from agrobr.mapbiomas import cobertura

ROOT = r'C:\Users\anaca\Desktop\WWF'
CACHE = os.path.join(ROOT, 'entregas', 'tabelas', 'oficial_uso_municipios_v2.csv')
N = int(sys.argv[1]) if len(sys.argv) > 1 else 15

def norm(s):
    s = unicodedata.normalize('NFKD', str(s)).encode('ascii', 'ignore').decode()
    return ' '.join(s.lower().split())

v = pd.read_csv(os.path.join(ROOT, 'docs', 'downloads', 'planilha_vigor.csv'),
                dtype={'cod_imov': str}, usecols=['municipio', 'uf'])
alvo = v.groupby('municipio')['uf'].agg(lambda s: s.value_counts().index[0]).reset_index()

old = pd.read_csv(CACHE) if os.path.exists(CACHE) else pd.DataFrame(
    columns=['bioma','uf','municipio','classe_id','classe','nivel_0','ano','area_ha'])
if old.empty:
    old = pd.DataFrame(columns=['bioma','uf','municipio','classe_id','classe','nivel_0','ano','area_ha'])
feitos = set(norm(m) for m in old.municipio.unique())
falta = alvo[~alvo.municipio.map(norm).isin(feitos)]
print('total:', len(alvo), '| feitos:', len(feitos & set(alvo.municipio.map(norm))), '| faltam:', len(falta))

frames = [old] if len(old) else []
for r in falta.head(N).itertuples():
    for tent in range(3):
        try:
            df = asyncio.run(cobertura(nivel='municipio', municipio=r.municipio, uf=r.uf, colecao=11))
            df = df[['bioma','uf','municipio','classe_id','classe','nivel_0','ano','area_ha']]
            frames.append(df)
            pd.concat(frames, ignore_index=True).drop_duplicates(['municipio','ano','classe_id'], keep='last') \
              .to_csv(CACHE, index=False, encoding='utf-8-sig')
            print('ok', r.municipio, r.uf, len(df), flush=True)
            break
        except Exception as e:
            print('falhou', r.municipio, str(e)[:80], flush=True)
            time.sleep(3)
