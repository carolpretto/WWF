"""Planilhas de estatísticas por BIOMA e por ESTADO (CARs ativos):
  - uso: hectares por grupo, por ano (1985-2025)
  - vigor: hectares por classe, por ano (2000-2025)
  - ganho/perda de pastagem por ano
Saídas: entregas/estatisticas_por_bioma.xlsx, entregas/estatisticas_por_estado.xlsx
        e cópias em docs/downloads (zip)."""
import io, sys, os, zipfile
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import pandas as pd
import numpy as np

ROOT = r'C:\Users\anaca\Desktop\WWF'
TAB = os.path.join(ROOT, 'entregas', 'tabelas')
OUT = os.path.join(ROOT, 'entregas')
DOCS = os.path.join(ROOT, 'docs', 'downloads')
os.makedirs(OUT, exist_ok=True); os.makedirs(DOCS, exist_ok=True)

GRUPOS = ['pastagem', 'soja', 'outras_culturas', 'silvicultura', 'mosaico',
          'vegetacao_nativa', 'demais', 'nao_obs']
ANOS = list(range(1985, 2026))
VANOS = list(range(2000, 2026))

# mapa cod -> municipio, uf, bioma
vv = pd.read_csv(os.path.join(DOCS, 'planilha_vigor.csv'), dtype={'cod_imov': str})
meta = vv[['cod_imov', 'uf']].copy()
bio = pd.read_csv(os.path.join(TAB, 'car_bioma.csv'), dtype={'cod_imov': str})[['cod_imov', 'bioma']]
meta = meta.merge(bio, on='cod_imov', how='left')
meta['bioma'] = meta['bioma'].fillna('Sem bioma')

# uso por CAR (wide) + metadados
comp = pd.read_csv(os.path.join(TAB, 'composicao_uso_por_car.csv'), dtype={'cod_imov': str})
comp = comp[['cod_imov'] + [f'{g}_{y}' for g in GRUPOS for y in ANOS if f'{g}_{y}' in comp.columns]]
comp = comp.merge(meta, on='cod_imov', how='left')

def agg_uso(df, by):
    rows = []
    for key, g in df.groupby(by):
        for y in ANOS:
            r = {'recorte': key, 'ano': y}
            for grp in GRUPOS:
                c = f'{grp}_{y}'
                r[grp] = round(float(g[c].sum()), 1) if c in g.columns else 0.0
            rows.append(r)
    return pd.DataFrame(rows)

# vigor por CAR
vig = vv[['cod_imov'] + [f'vigor_baixo_{y}' for y in VANOS] + [f'vigor_medio_{y}' for y in VANOS]
         + [f'vigor_alto_{y}' for y in VANOS] + [f'pasto_{y}' for y in VANOS]].copy()
vig = vig.merge(meta, on='cod_imov', how='left')

def agg_vigor(df, by):
    rows = []
    for key, g in df.groupby(by):
        for y in VANOS:
            rows.append({'recorte': key, 'ano': y,
                         'pasto_ha': round(float(g[f'pasto_{y}'].sum()), 1),
                         'baixo_ha': round(float(g[f'vigor_baixo_{y}'].sum()), 1),
                         'medio_ha': round(float(g[f'vigor_medio_{y}'].sum()), 1),
                         'alto_ha': round(float(g[f'vigor_alto_{y}'].sum()), 1)})
    return pd.DataFrame(rows)

# ganho/perda
area = pd.read_csv(os.path.join(TAB, 'area_pastagem_por_car.csv'), dtype={'cod_imov': str})
area = area.drop(columns=['uf'], errors='ignore')
area = area.merge(meta, on='cod_imov', how='left')
ycols = [str(y) for y in ANOS]
def agg_gp(df, by):
    rows = []
    for key, g in df.groupby(by):
        for met in ('pasto', 'ganho', 'perda'):
            d = g[g.metrica == met]
            for y in ycols:
                rows.append({'recorte': key, 'metrica': met, 'ano': int(y),
                             'area_ha': round(float(d[y].sum()), 1)})
    return pd.DataFrame(rows)

def build(by, label, fname):
    xl = os.path.join(OUT, fname)
    with pd.ExcelWriter(xl, engine='openpyxl') as w:
        agg_uso(comp, by).to_excel(w, sheet_name='uso_grupos', index=False)
        agg_vigor(vig, by).to_excel(w, sheet_name='vigor', index=False)
        agg_gp(area, by).to_excel(w, sheet_name='ganho_perda', index=False)
        pd.DataFrame({'nota': [
            f'Estatísticas por {label} — soma das áreas dos CARs ATIVOS (não é o território inteiro).',
            'Uso: hectares por grupo e ano (MapBiomas Col. 11, 30 m).',
            'Vigor: hectares por classe e ano (2000–2025).',
            'Ganho/perda: cruzamento espacial anual da pastagem.',
            'Território inteiro (MapBiomas sobre o polígono IBGE) entra em atualização futura.'
        ]}).to_excel(w, sheet_name='nota', index=False)
    z = os.path.join(DOCS, fname.replace('.xlsx', '.zip'))
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zz:
        zz.write(xl, fname)
    print('gerado:', fname, '%.1f MB | zip %.1f MB' % (os.path.getsize(xl) / 1e6, os.path.getsize(z) / 1e6))

build('bioma', 'bioma', 'estatisticas_por_bioma.xlsx')
build('uf', 'estado', 'estatisticas_por_estado.xlsx')
print('CONCLUIDO')
