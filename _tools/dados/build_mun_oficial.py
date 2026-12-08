"""Monta a planilha municipal OFICIAL (MapBiomas/IBGE) a partir do cache de agrobr.
Saída: entregas/estatisticas_por_municipio.xlsx + docs/downloads/estatisticas_municipio.zip
"""
import io, sys, os, zipfile, unicodedata
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import pandas as pd

ROOT = r'C:\Users\anaca\Desktop\WWF'
OUT = os.path.join(ROOT, 'entregas')
DL = os.path.join(ROOT, 'docs', 'downloads')
CACHE = os.path.join(ROOT, 'entregas', 'tabelas', 'oficial_uso_municipios.csv')

def norm(s):
    s = unicodedata.normalize('NFKD', str(s)).encode('ascii', 'ignore').decode()
    return ' '.join(s.lower().split())

d = pd.read_csv(CACHE)
v = pd.read_csv(os.path.join(DL, 'planilha_vigor.csv'), dtype={'cod_imov': str}, usecols=['municipio'])
nomes = {norm(m): m for m in v.municipio.dropna().unique()}
d['municipio_norm'] = d.municipio.map(norm)
d = d[d.municipio_norm.isin(nomes)]
d['municipio'] = d.municipio_norm.map(nomes)
d['ano'] = d.ano.astype(int)
out = (d.groupby(['municipio', 'uf', 'ano', 'classe_id', 'classe'], as_index=False)['area_ha'].sum()
       .sort_values(['uf', 'municipio', 'ano', 'classe_id']))
print('municípios:', out.municipio.nunique(), '| linhas:', len(out))

nota = pd.DataFrame({'nota': [
    'Estatísticas OFICIAIS do MapBiomas (Coleção 11) por MUNICÍPIO, no polígono municipal do IBGE.',
    'Uso e cobertura por classe e ano (1985-2025), áreas em hectares — não depende de CAR nem de sobreposição de cadastros.',
    'Fonte: estatísticas oficiais do MapBiomas; mesma base das planilhas de bioma e estado.',
    'Vigor municipal NÃO é publicado oficialmente pelo MapBiomas; na plataforma, o vigor por município é a soma dos CARs ativos.',
]})
xl = os.path.join(OUT, 'estatisticas_por_municipio.xlsx')
with pd.ExcelWriter(xl, engine='openpyxl') as w:
    out.to_excel(w, sheet_name='uso_territorio_oficial', index=False)
    nota.to_excel(w, sheet_name='nota', index=False)
z = os.path.join(DL, 'estatisticas_municipio.zip')
with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zz:
    zz.write(xl, 'estatisticas_por_municipio.xlsx')
print('ok: %.1f MB' % (os.path.getsize(z) / 1e6))
