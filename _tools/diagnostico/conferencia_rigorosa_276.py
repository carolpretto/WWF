"""Conferência rigorosa, CAR a CAR, da planilha dos 276 (identidades exatas)."""
import io, sys, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import numpy as np, pandas as pd

ROOT = r'C:\Users\anaca\Desktop\WWF'
XL = os.path.join(ROOT, 'entregas', 'car_faltantes_LAPIG.xlsx')
f = pd.read_excel(XL, 'faltantes', dtype={'cod_imov': str}).set_index('cod_imov')
uso = pd.read_excel(XL, 'uso_grupos', dtype={'cod_imov': str}).set_index('cod_imov')
conv = pd.read_excel(XL, 'conversoes', dtype={'cod_imov': str})
gp = pd.read_excel(XL, 'ganho_perda', dtype={'cod_imov': str}).set_index(['cod_imov', 'ano'])
tr = pd.read_excel(XL, 'transicoes', dtype={'cod_imov': str})
GR = ['pastagem','soja','outras_culturas','silvicultura','mosaico','vegetacao_nativa','demais','nao_obs']

falhas = 0

def rep(nome, difs, tol):
    global falhas
    difs = np.asarray(difs)
    n_bad = int((difs > tol).sum())
    print('%-52s máx %.3f | média %.4f | fora da tolerância (%g): %d' % (nome, difs.max(), difs.mean(), tol, n_bad))
    if n_bad: falhas += n_bad

# A. vigor <= pasto (por CAR-ano)
A = []
for y in range(2000, 2026):
    v = f[[f'vigor_baixo_{y}', f'vigor_medio_{y}', f'vigor_alto_{y}']].sum(axis=1) - f[f'pasto_{y}']
    A += list(np.abs(v))
rep('A. soma do vigor x pastagem (276 x 26)', A, 0.25)

# B. conversões do ano x perda do ano (por CAR-ano)
conv_cy = conv.groupby(['cod_imov', 'ano'])['ha'].sum()
B = []
for (c, y), perda in gp['perda_ha'].items():
    cv = conv_cy.get((c, y), 0.0)
    B.append(abs(cv - perda))
rep('B. conversões anuais x perda anual (CAR-ano)', B, 1.0)

# C. transições por CAR: soma das linhas = composição no ano inicial
C = []
for a in (1985, 2000, 2020):
    t = tr[tr.ano_ini == a].groupby('cod_imov')['ha'].sum()
    comp = uso[[f'{g}_{a}' for g in GR]].sum(axis=1)
    for c in f.index:
        C.append(abs(t.get(c, 0) - comp.get(c, 0)))
rep('C. transições (soma) x composição no ano inicial', C, 1.0)

# D. persistência
low = f[[f'vigor_baixo_{y}' for y in range(2019, 2026)]].sum(axis=1)
tot = low + f[[f'vigor_medio_{y}' for y in range(2019, 2026)]].sum(axis=1) + f[[f'vigor_alto_{y}' for y in range(2019, 2026)]].sum(axis=1)
pers = np.where(tot > 0, 100 * low / tot, np.nan)
rep('D. persistência recalculada (276)', np.abs(np.nan_to_num(pers - f.pers_baixo_2019_2025_pct.values, nan=0)), 0.2)

# E. uso: soma dos grupos x área? (contagem pode exceder; só sanidade de faixa)
E = []
for y in (1985, 2000, 2010, 2025):
    s = uso[[f'{g}_{y}' for g in GR]].sum(axis=1) / f.area_ha
    E += list(np.abs(s - 1))
print('E. soma dos grupos / área: mín %.2f máx %.2f (esperado 1,00–1,05)' % (
    (uso[[f'{g}_2025' for g in GR]].sum(axis=1) / f.area_ha).min(),
    (uso[[f'{g}_2025' for g in GR]].sum(axis=1) / f.area_ha).max()))

# F. nulos
cols = [f'pasto_{y}' for y in range(1985, 2026)] + [f'vigor_{k}_{y}' for y in range(2000, 2026) for k in ('baixo','medio','alto')]
print('F. células nulas em pasto/vigor:', int(f[cols].isna().sum().sum()))

print('\nTOTAL DE FALHAS:', falhas)
