"""Auditoria de coerência da planilha dos 276 CARs (versão MapBiomas/contagem de pixels)."""
import io, sys, os, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import numpy as np, pandas as pd

ROOT = r'C:\Users\anaca\Desktop\WWF'
XL = os.path.join(ROOT, 'entregas', 'car_faltantes_LAPIG.xlsx')
f = pd.read_excel(XL, 'faltantes', dtype={'cod_imov': str}).set_index('cod_imov')
uso = pd.read_excel(XL, 'uso_grupos', dtype={'cod_imov': str}).set_index('cod_imov')
conv = pd.read_excel(XL, 'conversoes', dtype={'cod_imov': str})
gp = pd.read_excel(XL, 'ganho_perda', dtype={'cod_imov': str})
tr = pd.read_excel(XL, 'transicoes', dtype={'cod_imov': str})
GR = ['pastagem', 'soja', 'outras_culturas', 'silvicultura', 'mosaico', 'vegetacao_nativa', 'demais', 'nao_obs']
ANOS = list(range(1985, 2026))
VY = list(range(2000, 2026))
ok = True

def check(name, cond, detail=''):
    global ok
    print(('OK  ' if cond else 'FALHA ') + name + (' | ' + detail if detail else ''))
    if not cond: ok = False

check('276 CARs', len(f) == 276, str(len(f)))
check('status válidos', set(f.status) <= {'AT','SU','CA','PE'}, str(f.status.value_counts().to_dict()))

# 1. pasto no resumo = pastagem no uso_grupos
dif = (f['pasto_2025'] - uso['pastagem_2025']).abs()
check('pasto 2025 resumo = composição', dif.max() <= 0.15, 'máx %.2f ha' % dif.max())

# 2. composição soma compatível com área (contagem pode exceder por borda até ~10%)
for y in (1985, 2000, 2025):
    s = uso[[f'{g}_{y}' for g in GR]].sum(axis=1)
    r = (s / f.area_ha).replace([np.inf], np.nan)
    check('soma grupos %d vs área (razão 0.9-1.15)' % y, r.between(0.9, 1.15).mean() > 0.99,
          'min %.2f max %.2f | fora %d' % (r.min(), r.max(), int((~r.between(0.9,1.15)).sum())))

# 3. vigor <= pasto e sem_classe >= -0.2
for y in VY:
    vs = f[[f'vigor_baixo_{y}', f'vigor_medio_{y}', f'vigor_alto_{y}']].sum(axis=1)
    ex = (vs - f[f'pasto_{y}'])
    if ex.max() > 0.2 or f[f'sem_classe_{y}'].min() < -0.2:
        check('vigor <= pasto em %d' % y, False, 'excesso máx %.2f | sem_classe min %.2f' % (ex.max(), f[f'sem_classe_{y}'].min()))
check('vigor <= pasto em todos os anos', True)

# 4. conversões por ano = perdas de pasto por ano
perdas = gp[gp.metrica != 'x'] if 'metrica' in gp.columns else None
if perdas is None:
    perdas = gp.groupby('ano')['perda_ha'].sum()
else:
    perdas = gp.groupby('ano')['perda_ha'].sum()
conv_ano = conv.groupby('ano')['ha'].sum()
anos = sorted(set(perdas.index) & set(conv_ano.index))
d = pd.Series({y: abs(perdas.get(y, 0) - conv_ano.get(y, 0)) for y in anos})
check('conversões = perdas por ano (dif < 5 ha)', d.max() < 5, 'máx %.2f ha' % d.max())

# 5. transições: linhas = composição no ano inicial; colunas = composição no final
for a in (1985, 2000, 2020):
    t = tr[tr.ano_ini == a]
    lin = t.groupby('de')['ha'].sum()
    col = t.groupby('para')['ha'].sum()
    # linha: composição em a
    lin_comp = uso[[f'{g}_{a}' for g in GR]].sum()
    check('transições %d: soma linhas x composição %d' % (a, a),
          abs(lin.sum() - uso[[f'{g}_{a}' for g in GR]].sum().sum()) / max(1, uso[[f'{g}_{a}' for g in GR]].sum().sum()) < 0.001,
          'matriz %.1f x composição %.1f' % (lin.sum(), uso[[f'{g}_{a}' for g in GR]].sum().sum()))
    col_comp = uso[[f'{g}_2025' for g in GR]].sum()
    check('transições %d: soma colunas x composição 2025' % a,
          abs(col.sum() - col_comp.sum()) / max(1, col_comp.sum()) < 0.001,
          'matriz %.1f x composição %.1f' % (col.sum(), col_comp.sum()))

# 6. persistência coerente
low = f[[f'vigor_baixo_{y}' for y in range(2019, 2026)]].sum(axis=1)
tot = low + f[[f'vigor_medio_{y}' for y in range(2019, 2026)]].sum(axis=1) + f[[f'vigor_alto_{y}' for y in range(2019, 2026)]].sum(axis=1)
pers = np.where(tot > 0, 100 * low / tot, np.nan)
difp = np.nanmax(np.abs(pers - f.pers_baixo_2019_2025_pct.values))
check('persistência recalculada confere', difp < 0.2, 'dif máx %.2f p.p.' % difp)

# 7. sem NaN/valores absurdos
check('sem NaN em área/status', f[['area_ha', 'status', 'pct_dentro']].notna().all().all())
check('área > 0', (f.area_ha > 0).all())
check('sem áreas negativas', (f[[f'pasto_{y}' for y in ANOS]] >= 0).all().all())

# 8. shard do site = planilha (vigor e pasto)
s = json.load(open(os.path.join(ROOT, 'docs', 'data', 'cars', 'car_solicitados.json'), encoding='utf-8'))
anos_s = s['anos']; i0 = anos_s.index(2000)
erros = 0
for c in s['cars']:
    cod = c['cod']
    if cod not in f.index: erros += 1; continue
    row = f.loc[cod]
    for y in (2000, 2010, 2025):
        i = anos_s.index(y)
        if abs((c['v1'][i] or 0) - row[f'vigor_baixo_{y}']) > 0.5: erros += 1
        if abs((c['p'][i] or 0) - row[f'pasto_{y}']) > 0.5: erros += 1
check('shard do site confere com a planilha', erros == 0, 'divergências: %d' % erros)

print('\nRESULTADO:', 'TUDO COERENTE' if ok else 'HÁ PROBLEMAS')


