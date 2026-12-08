"""Planilha por MUNICÍPIO (documentos oficiais + CARs ativos):
  uso_territorio_oficial | uso_cars_ativos | vigor_cars_ativos | ganho_perda_cars_ativos | nota
Saída: entregas/estatisticas_por_municipio.xlsx + docs/downloads/estatisticas_por_municipio.zip
"""
import io, sys, os, zipfile
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import pandas as pd

ROOT = r'C:\Users\anaca\Desktop\WWF'
TAB = os.path.join(ROOT, 'entregas', 'tabelas')
OUT = os.path.join(ROOT, 'entregas')
DL = os.path.join(ROOT, 'docs', 'downloads')
GRUPOS = ['pastagem', 'soja', 'outras_culturas', 'silvicultura', 'mosaico',
          'vegetacao_nativa', 'demais', 'nao_obs']
ANOS = list(range(1985, 2026))
VANOS = list(range(2000, 2026))

ofic = pd.read_csv(os.path.join(TAB, 'oficial_uso_municipios.csv'))
ofic = ofic[['municipio', 'ano', 'classe_id', 'classe', 'area_ha']].rename(columns={'municipio': 'recorte'})
ofic['ano'] = ofic['ano'].astype(int)
ofic = ofic.sort_values(['recorte', 'ano', 'classe_id'])

vv = pd.read_csv(os.path.join(DL, 'planilha_vigor.csv'), dtype={'cod_imov': str})
meta = vv[['cod_imov', 'municipio']].drop_duplicates('cod_imov')
comp = pd.read_csv(os.path.join(TAB, 'composicao_uso_por_car.csv'), dtype={'cod_imov': str})
comp = comp.drop(columns=[c for c in ('uf', 'municipio') if c in comp.columns]).merge(meta, on='cod_imov', how='left')
area = pd.read_csv(os.path.join(TAB, 'area_pastagem_por_car.csv'), dtype={'cod_imov': str})
area = area.drop(columns=[c for c in ('uf', 'municipio') if c in area.columns]).merge(meta, on='cod_imov', how='left')

def uso_cars(df):
    rows = []
    for key, g in df.groupby('municipio'):
        for y in ANOS:
            r = {'recorte': key, 'ano': y}
            for grp in GRUPOS:
                c = f'{grp}_{y}'
                r[grp] = round(float(g[c].sum()), 1) if c in g.columns else 0.0
            rows.append(r)
    return pd.DataFrame(rows)

def vigor_cars(df):
    rows = []
    for key, g in df.groupby('municipio'):
        for y in VANOS:
            rows.append({'recorte': key, 'ano': y, 'pasto_ha': round(float(g[f'pasto_{y}'].sum()), 1),
                         'baixo_ha': round(float(g[f'vigor_baixo_{y}'].sum()), 1),
                         'medio_ha': round(float(g[f'vigor_medio_{y}'].sum()), 1),
                         'alto_ha': round(float(g[f'vigor_alto_{y}'].sum()), 1)})
    return pd.DataFrame(rows)

def ganho_perda(df):
    rows = []
    for key, g in df.groupby('municipio'):
        for met in ('pasto', 'ganho', 'perda'):
            d = g[g.metrica == met]
            for y in ANOS:
                rows.append({'recorte': key, 'metrica': met, 'ano': y, 'area_ha': round(float(d[str(y)].sum()), 1)})
    return pd.DataFrame(rows)

NOTAS = [
    'uso_territorio_oficial: estatísticas oficiais do MapBiomas (Coleção 11) para o MUNICÍPIO inteiro (polígono IBGE).',
    'uso_cars_ativos / vigor_cars_ativos / ganho_perda_cars_ativos: soma das áreas dos CARs ATIVOS do município (inclui só imóveis cadastrados).',
    'vigor_cars_ativos: vigor da pastagem somando os CARs ativos (o produto oficial de vigor territorial não é publicado em planilha).',
    'Áreas em hectares; classes originais preservadas na aba oficial.'
]

xl = os.path.join(OUT, 'estatisticas_por_municipio.xlsx')
with pd.ExcelWriter(xl, engine='openpyxl') as w:
    ofic.to_excel(w, sheet_name='uso_territorio_oficial', index=False)
    uso_cars(comp).to_excel(w, sheet_name='uso_cars_ativos', index=False)
    vigor_cars(vv.drop(columns=[c for c in ('bioma',) if c in vv.columns])).to_excel(w, sheet_name='vigor_cars_ativos', index=False)
    ganho_perda(area).to_excel(w, sheet_name='ganho_perda_cars_ativos', index=False)
    pd.DataFrame({'nota': ['Estatísticas por município.'] + NOTAS}).to_excel(w, sheet_name='nota', index=False)

z = os.path.join(DL, 'estatisticas_por_municipio.zip')
with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zz:
    zz.write(xl, 'estatisticas_por_municipio.xlsx')
print('gerado: %s | xlsx %.1f MB | zip %.1f MB' % (os.path.basename(z), os.path.getsize(xl) / 1e6, os.path.getsize(z) / 1e6))
