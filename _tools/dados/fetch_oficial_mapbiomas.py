"""Baixa as estatísticas OFICIAIS do MapBiomas (Coleção 11) por bioma via agrobr,
e monta agregados para biomas (Brasil inteiro) e UFs.
Saída: docs/data/oficial_uso_biomas.csv e docs/data/terr_oficial.json
"""
import io, sys, asyncio, json, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import pandas as pd
from agrobr import mapbiomas

ROOT = r'C:\Users\anaca\Desktop\WWF'
DOCS = os.path.join(ROOT, 'docs', 'data')
BIOMAS = ['Amazônia', 'Caatinga', 'Cerrado', 'Mata Atlântica', 'Pampa', 'Pantanal']

async def baixar():
    frames = []
    for b in BIOMAS:
        try:
            df = await mapbiomas.cobertura(bioma=b, colecao=11)
            df['bioma'] = b
            frames.append(df)
            print('ok:', b, df.shape, flush=True)
        except Exception as e:
            print('ERRO', b, str(e)[:150])
    return pd.concat(frames, ignore_index=True) if frames else None

df = asyncio.run(baixar())
if df is None:
    sys.exit(1)
df.to_csv(os.path.join(DOCS, 'oficial_uso_biomas.csv'), index=False)
print('csv oficial:', df.shape)

# classes por bioma/ano (soma sobre UFs) — bioma = Brasil inteiro
out = {'biomas': {}, 'ufs': {}}
for b, g in df.groupby('bioma'):
    anos = {}
    for y, gy in g.groupby('ano'):
        agg = gy.groupby('classe_id')['area_ha'].sum()
        anos[str(int(y))] = {str(int(c)): round(float(v), 0) for c, v in agg.items()}
    out['biomas'][b] = {'anos': anos}

# estados: soma por UF (todos os biomas)
for uf, g in df.groupby('uf'):
    anos = {}
    for y, gy in g.groupby('ano'):
        agg = gy.groupby('classe_id')['area_ha'].sum()
        anos[str(int(y))] = {str(int(c)): round(float(v), 0) for c, v in agg.items()}
    out['ufs'][uf] = {'anos': anos}

json.dump(out, open(os.path.join(DOCS, 'terr_oficial.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('terr_oficial.json | biomas:', len(out['biomas']), '| UFs:', len(out['ufs']))
print('tamanho: %.1f MB' % (os.path.getsize(os.path.join(DOCS, 'terr_oficial.json')) / 1e6))
