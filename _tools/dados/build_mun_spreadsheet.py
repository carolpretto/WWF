"""Estatísticas por MUNICÍPIO para download (somas dos CARs ativos — mesma base dos gráficos):
  uso_cars_ativos | vigor_cars_ativos | ganho_perda_cars_ativos | nota
Saída: entregas/estatisticas_por_municipio.xlsx + docs/downloads/estatisticas_municipio.zip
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

vv = pd.read_csv(os.path.join(DL, 'planilha_vigor.csv'), dtype={'cod_imov': str})
comp = pd.read_csv(os.path.join(TAB, 'composicao_uso_por_car.csv'), dtype={'cod_imov': str})
comp = comp.drop(columns=[c for c in ('uf', 'municipio') if c in comp.columns])
comp = comp.merge(vv[['cod_imov', 'municipio']].drop_duplicates('cod_imov'), on='cod_imov', how='left')
area = pd.read_csv(os.path.join(TAB, 'area_pastagem_por_car.csv'), dtype={'cod_imov': str})
area = area.drop(columns=[c for c in ('uf', 'municipio') if c in area.columns])
area = area.merge(vv[['cod_imov', 'municipio']].drop_duplicates('cod_imov'), on='cod_imov', how='left')

def uso(df):
    rows = []
    for key, g in df.groupby('municipio'):
        for y in ANOS:
            r = {'municipio': key, 'ano': y}
            for grp in GRUPOS:
                c = f'{grp}_{y}'
                r[grp] = round(float(g[c].sum()), 1) if c in g.columns else 0.0
            rows.append(r)
    return pd.DataFrame(rows)

def vigor(df):
    rows = []
    for key, g in df.groupby('municipio'):
        for y in VANOS:
            rows.append({'municipio': key, 'ano': y,
                         'pasto_ha': round(float(g[f'pasto_{y}'].sum()), 1),
                         'baixo_ha': round(float(g[f'vigor_baixo_{y}'].sum()), 1),
                         'medio_ha': round(float(g[f'vigor_medio_{y}'].sum()), 1),
                         'alto_ha': round(float(g[f'vigor_alto_{y}'].sum()), 1)})
    return pd.DataFrame(rows)

def gp(df):
    rows = []
    for key, g in df.groupby('municipio'):
        for met in ('pasto', 'ganho', 'perda'):
            d = g[g.metrica == met]
            for y in ANOS:
                rows.append({'municipio': key, 'metrica': met, 'ano': y, 'area_ha': round(float(d[str(y)].sum()), 1)})
    return pd.DataFrame(rows)

NOTAS = [
    'Estatísticas por município somando os imóveis ATIVOS do CAR (mesma base dos gráficos da plataforma).',
    'uso_cars_ativos: hectares por grupo de uso e ano (1985-2025).',
    'vigor_cars_ativos: pasto e classes de vigor por ano (2000-2025).',
    'ganho_perda_cars_ativos: ganho e perda anual de pastagem.',
    'Não inclui áreas fora de imóveis cadastrados; para o território oficial use as planilhas de bioma/estado.',
]

xl = os.path.join(OUT, 'estatisticas_por_municipio.xlsx')
with pd.ExcelWriter(xl, engine='openpyxl') as w:
    uso(comp).to_excel(w, sheet_name='uso_cars_ativos', index=False)
    vigor(vv).to_excel(w, sheet_name='vigor_cars_ativos', index=False)
    gp(area).to_excel(w, sheet_name='ganho_perda_cars_ativos', index=False)
    pd.DataFrame({'nota': NOTAS}).to_excel(w, sheet_name='nota', index=False)
z = os.path.join(DL, 'estatisticas_municipio.zip')
with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zz:
    zz.write(xl, 'estatisticas_por_municipio.xlsx')
print('ok: %s | xlsx %.1f MB | zip %.1f MB' % (z, os.path.getsize(xl) / 1e6, os.path.getsize(z) / 1e6))
