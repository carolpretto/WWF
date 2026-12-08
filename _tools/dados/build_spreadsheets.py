"""Gera as duas planilhas de download do site (somente CARs ativos):
  docs/downloads/planilha_vigor.zip  -> planilha_vigor.csv
  docs/downloads/planilha_uso.zip    -> planilha_uso.csv
Pesquisável/filtrável pelo código do CAR."""
import io, sys, os, glob, zipfile
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import numpy as np
import pandas as pd

ROOT = r'C:\Users\anaca\Desktop\WWF'
OUT = os.path.join(ROOT, 'docs', 'downloads')
TAB = os.path.join(ROOT, 'entregas', 'tabelas')
os.makedirs(OUT, exist_ok=True)

# ---------- planilha de VIGOR ----------
csvs = sorted(glob.glob(os.path.join(ROOT, 'csv_v1', 'car_soma_*.csv')))
df = pd.concat([pd.read_csv(c, dtype={'cod_imov': str}) for c in csvs], ignore_index=True)
df = df.drop_duplicates('cod_imov')
df = df[df['status'] == 'AT'].copy()
years = sorted(int(c[2:]) for c in df.columns if c.startswith('p_') and c[2:].isdigit())

vig = pd.DataFrame({
    'cod_imov': df['cod_imov'],
    'municipio': df['municipio'],
    'uf': df['uf'],
    'status': df['status'],
    'tipo': df['tipo'],
    'area_ha': (df['area_ha_s']).round(1),
})
for y in years:
    for name, col in (('pasto', f'p_{y}'), ('vigor_baixo', f'p{y}_v1'),
                      ('vigor_medio', f'p{y}_v2'), ('vigor_alto', f'p{y}_v3')):
        vig[f'{name}_{y}'] = (df[col] / 1e4).round(1)
    tot = (df[f'p{y}_v1'] + df[f'p{y}_v2'] + df[f'p{y}_v3']) / 1e4
    vig[f'sem_classe_{y}'] = (df[f'p_{y}'] / 1e4 - tot).round(1)

p_vig = os.path.join(OUT, 'planilha_vigor.csv')
vig.to_csv(p_vig, index=False, encoding='utf-8-sig')
with zipfile.ZipFile(os.path.join(OUT, 'planilha_vigor.zip'), 'w', zipfile.ZIP_DEFLATED) as z:
    z.write(p_vig, 'planilha_vigor.csv')
print('vigor: %d CARs x %d colunas | csv %.1f MB' % (len(vig), len(vig.columns), os.path.getsize(p_vig) / 1e6))

# ---------- planilha de USO ----------
# preferência: composição completa (motor v2); senão, área/ganho/perda (motor v1)
comp_path = os.path.join(TAB, 'composicao_uso_por_car.csv')
area_path = os.path.join(TAB, 'area_pastagem_por_car.csv')

if os.path.exists(comp_path):
    uso = pd.read_csv(comp_path, dtype={'cod_imov': str})
    uso = uso.rename(columns={'area_ha': 'area_ha'})
    src = 'composicao (motor v2)'
elif os.path.exists(area_path):
    raw = pd.read_csv(area_path, dtype={'cod_imov': str})
    base = raw[['cod_imov', 'municipio', 'uf', 'status', 'tipo', 'area_ha']].drop_duplicates('cod_imov')
    piv = raw.pivot_table(index='cod_imov', columns='metrica', values=[c for c in raw.columns if c.isdigit()], aggfunc='first')
    piv.columns = [f'{met}_{yr}' for met, yr in piv.columns]
    piv = piv.reset_index()
    uso = base.merge(piv, on='cod_imov', how='left')
    src = 'area/ganho/perda (motor v1)'
else:
    print('planilha de uso: ainda sem arquivos do motor — pula')
    uso = None

if uso is not None:
    p_uso = os.path.join(OUT, 'planilha_uso.csv')
    uso.to_csv(p_uso, index=False, encoding='utf-8-sig')
    with zipfile.ZipFile(os.path.join(OUT, 'planilha_uso.zip'), 'w', zipfile.ZIP_DEFLATED) as z:
        z.write(p_uso, 'planilha_uso.csv')
    print('uso (%s): %d CARs x %d colunas | csv %.1f MB' % (
        src, len(uso), len(uso.columns), os.path.getsize(p_uso) / 1e6))
print('CONCLUIDO')
