"""Gera a tabela de VIGOR por CAR × município × anos (2000–2025) em XLSX.
Entrada: docs/downloads/planilha_vigor.csv (CARs ativos).
Saídas: entregas/...xlsx, docs/downloads/planilha_vigor.xlsx e zip atualizado.
"""
import io, sys, os, zipfile, shutil
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import pandas as pd
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

ROOT = r'C:\Users\anaca\Desktop\WWF'
SRC = os.path.join(ROOT, 'docs', 'downloads', 'planilha_vigor.csv')
OUT_XLSX = os.path.join(ROOT, 'entregas', 'tabela_vigor_por_car_municipio_2000_2025.xlsx')
OUT_SITE = os.path.join(ROOT, 'docs', 'downloads', 'planilha_vigor.xlsx')

df = pd.read_csv(SRC, dtype={'cod_imov': str})
print('linhas:', len(df), '| colunas:', len(df.columns))

anos = list(range(2000, 2026))
cols = ['cod_imov', 'municipio', 'uf', 'status', 'tipo', 'area_ha']
for y in anos:
    for k in ('pasto', 'vigor_baixo', 'vigor_medio', 'vigor_alto', 'sem_classe'):
        c = f'{k}_{y}'
        if c in df.columns:
            cols.append(c)
df = df[cols]

with pd.ExcelWriter(OUT_XLSX, engine='openpyxl') as xw:
    df.to_excel(xw, index=False, sheet_name='vigor_por_CAR')
    ws = xw.sheets['vigor_por_CAR']
    ncol = len(df.columns)
    # cabeçalho estilizado
    hf = Font(bold=True, color='FFFFFF', size=10)
    fill = PatternFill('solid', fgColor='17493E')
    for j in range(1, ncol + 1):
        c = ws.cell(row=1, column=j)
        c.font = hf; c.fill = fill
        c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.freeze_panes = 'G2'
    ws.auto_filter.ref = f'A1:{get_column_letter(ncol)}{len(df)+1}'
    widths = {'A': 46, 'B': 22, 'C': 6, 'D': 8, 'E': 8, 'F': 10}
    for col, w in widths.items():
        ws.column_dimensions[col].width = w
    for j in range(7, ncol + 1):
        ws.column_dimensions[get_column_letter(j)].width = 11
print('xlsx gravado: %.1f MB' % (os.path.getsize(OUT_XLSX) / 1e6))

shutil.copyfile(OUT_XLSX, OUT_SITE)
with zipfile.ZipFile(os.path.join(ROOT, 'docs', 'downloads', 'planilha_vigor.zip'), 'w',
                     zipfile.ZIP_DEFLATED) as z:
    z.write(SRC, 'planilha_vigor.csv')
    z.write(OUT_SITE, 'planilha_vigor.xlsx')
print('zip atualizado: %.1f MB' % (os.path.getsize(os.path.join(ROOT, 'docs', 'downloads', 'planilha_vigor.zip')) / 1e6))
