"""Planilhas por BIOMA e por ESTADO:
  - uso_territorio_oficial: estatísticas OFICIAIS do MapBiomas (Col. 11) por classe/ano
  - uso_cars_ativos: grupos de uso somando os CARs ativos
  - vigor_cars_ativos: vigor por classe (CARs ativos) — vigor territorial entra quando o GEE concluir
  - ganho_perda_cars_ativos
"""
import io, sys, os, zipfile, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import pandas as pd

ROOT = r'C:\Users\anaca\Desktop\WWF'
TAB = os.path.join(ROOT, 'entregas', 'tabelas')
DOCS_D = os.path.join(ROOT, 'docs', 'data')
OUT = os.path.join(ROOT, 'entregas')
DL = os.path.join(ROOT, 'docs', 'downloads')
os.makedirs(OUT, exist_ok=True); os.makedirs(DL, exist_ok=True)

GRUPOS = ['pastagem', 'soja', 'outras_culturas', 'silvicultura', 'mosaico',
          'vegetacao_nativa', 'demais', 'nao_obs']
ANOS = list(range(1985, 2026))
VANOS = list(range(2000, 2026))

oficial = pd.read_csv(os.path.join(DOCS_D, 'oficial_uso_biomas.csv'))
conv_cod = json.load(open(os.path.join(DOCS_D, 'agg_conversoes_codigo.json'), encoding='utf-8'))

vv = pd.read_csv(os.path.join(DL, 'planilha_vigor.csv'), dtype={'cod_imov': str})
meta_uf = vv[['cod_imov', 'uf']].drop_duplicates('cod_imov')
bio = pd.read_csv(os.path.join(TAB, 'car_bioma.csv'), dtype={'cod_imov': str})[['cod_imov', 'bioma']]
bio['bioma'] = bio['bioma'].fillna('Sem bioma')

comp = pd.read_csv(os.path.join(TAB, 'composicao_uso_por_car.csv'), dtype={'cod_imov': str})
comp = comp.drop(columns=['uf'], errors='ignore')
comp = comp.merge(meta_uf, on='cod_imov', how='left').merge(bio, on='cod_imov', how='left')
vig = vv.merge(bio, on='cod_imov', how='left')
area = pd.read_csv(os.path.join(TAB, 'area_pastagem_por_car.csv'), dtype={'cod_imov': str}).drop(columns=['uf'], errors='ignore')
area = area.merge(meta_uf, on='cod_imov', how='left').merge(bio, on='cod_imov', how='left')
ycols = [str(y) for y in ANOS]

def uso_ofic(df, col):
    sub = df[[col, 'ano', 'classe_id', 'classe', 'area_ha']].copy()
    sub = sub.rename(columns={col: 'recorte'})
    sub['ano'] = sub['ano'].astype(int)
    return sub.sort_values(['recorte', 'ano', 'classe_id'])

def uso_cars(df, by):
    rows = []
    for key, g in df.groupby(by):
        for y in ANOS:
            r = {'recorte': key, 'ano': y}
            for grp in GRUPOS:
                c = f'{grp}_{y}'
                r[grp] = round(float(g[c].sum()), 1) if c in g.columns else 0.0
            rows.append(r)
    return pd.DataFrame(rows)

def vigor_cars(df, by):
    rows = []
    for key, g in df.groupby(by):
        for y in VANOS:
            rows.append({'recorte': key, 'ano': y,
                         'pasto_ha': round(float(g[f'pasto_{y}'].sum()), 1),
                         'baixo_ha': round(float(g[f'vigor_baixo_{y}'].sum()), 1),
                         'medio_ha': round(float(g[f'vigor_medio_{y}'].sum()), 1),
                         'alto_ha': round(float(g[f'vigor_alto_{y}'].sum()), 1)})
    return pd.DataFrame(rows)

def ganho_perda(df, by):
    rows = []
    for key, g in df.groupby(by):
        for met in ('pasto', 'ganho', 'perda'):
            d = g[g.metrica == met]
            for y in ycols:
                rows.append({'recorte': key, 'metrica': met, 'ano': int(y), 'area_ha': round(float(d[y].sum()), 1)})
    return pd.DataFrame(rows)

NOTAS = [
    'uso_territorio_oficial: estatísticas oficiais do MapBiomas (Coleção 11) para o TERRITÓRIO INTEIRO (polígono IBGE).',
    'uso_cars_ativos / vigor_cars_ativos / ganho_perda_cars_ativos: soma das áreas dos CARs ATIVOS (inclui apenas imóveis cadastrados).',
    'vigor_cars_ativos: vigor da pastagem somando os CARs ativos do recorte (não é o território inteiro; o produto oficial de vigor territorial não é publicado em planilha).',
    'conversoes_codigo: pastagem convertida para cada código original de destino, por CAR e ano.',
    'Áreas em hectares; classes originais preservadas na aba oficial.'
]

def build(col, label, fname):
    xl = os.path.join(OUT, fname)
    with pd.ExcelWriter(xl, engine='openpyxl') as w:
        uso_ofic(oficial, col).to_excel(w, sheet_name='uso_territorio_oficial', index=False)
        uso_cars(comp, col).to_excel(w, sheet_name='uso_cars_ativos', index=False)
        vigor_cars(vig, col).to_excel(w, sheet_name='vigor_cars_ativos', index=False)
        ganho_perda(area, col).to_excel(w, sheet_name='ganho_perda_cars_ativos', index=False)
        chave = 'biomas' if col == 'bioma' else 'ufs'
        cc = [r for lst in conv_cod.get(chave, {}).values() for r in lst]
        pd.DataFrame([{'recorte': r['recorte'], 'ano': r['ano'], 'codigo_destino': r['codigo'],
                       'classe_destino': r['classe'], 'area_ha': r['ha']} for r in cc]) \
            .to_excel(w, sheet_name='conversoes_codigo', index=False)
        pd.DataFrame({'nota': [f'Estatísticas por {label}.'] + NOTAS}).to_excel(w, sheet_name='nota', index=False)
    z = os.path.join(DL, fname.replace('.xlsx', '.zip'))
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zz:
        zz.write(xl, fname)
    print('gerado:', fname, '| xlsx %.1f MB | zip %.1f MB' % (os.path.getsize(xl) / 1e6, os.path.getsize(z) / 1e6))

build('bioma', 'bioma (Brasil inteiro)', 'estatisticas_por_bioma.xlsx')
build('uf', 'estado (UF inteira)', 'estatisticas_por_estado.xlsx')
print('CONCLUIDO')
