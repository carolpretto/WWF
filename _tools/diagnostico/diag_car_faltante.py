"""Diagnóstico dos CARs da lista LAPIG (CAR_faltante_LAPIG.ods):
onde eles estão/por que faltam nas planilhas.
Saída: entregas/car_faltante_diagnostico.csv + resumo no console.
"""
import io, sys, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import pandas as pd

ROOT = r'C:\Users\anaca\Desktop\WWF'
TAB = os.path.join(ROOT, 'entregas', 'tabelas')
OUT = os.path.join(ROOT, 'entregas')

lista = pd.read_excel(os.path.join(ROOT, 'dados_entrada', 'CAR_faltante_LAPIG.ods'), engine='odf', header=0)
lista.columns = [str(c).strip() for c in lista.columns]
col = [c for c in lista.columns if c.upper() == 'CAR'][0]
cod = lista[col].astype(str).str.strip()
cod = cod[cod.str.len() > 10].drop_duplicates()
cod = cod.str.upper()
print('códigos na lista:', len(cod))

# SICAR recortado
sub = pd.read_csv(os.path.join(TAB, 'car_bioma.csv'), dtype={'cod_imov': str}) if os.path.exists(os.path.join(TAB, 'car_bioma.csv')) else None
print('car_bioma disponível:', sub is not None)

uso = pd.read_csv(os.path.join(ROOT, 'docs', 'downloads', 'planilha_uso.csv'), dtype={'cod_imov': str}, usecols=['cod_imov'])
vig = pd.read_csv(os.path.join(ROOT, 'docs', 'downloads', 'planilha_vigor.csv'), dtype={'cod_imov': str}, usecols=['cod_imov', 'status', 'area_ha', 'municipio', 'uf', 'pasto_2025'])
print('planilha_uso:', len(uso), '| planilha_vigor:', len(vig))

import geopandas as gpd
cars = gpd.read_file(os.path.join(ROOT, 'CAR_Cabeceiras'), layer='CAR_Cabeceiras')
cars['cod_imovel'] = cars['cod_imovel'].astype(str).str.upper()
print('CAR_Cabeceiras:', len(cars), '| status:', cars['ind_status'].value_counts().to_dict())

lista_up = set(cod)
cars['na_lista'] = cars.cod_imovel.isin(lista_up)
print('na base SICAR recortada:', int(cars.na_lista.sum()))

# códigos da lista que aparecem em cada fonte
in_sicar = set(cars.cod_imovel)
in_uso = set(uso.cod_imov.str.upper())
in_vig = set(vig.cod_imov.str.upper())
print('presentes em: SICAR recorte=%d | planilha_uso=%d | planilha_vigor=%d' % (
    len(lista_up & in_sicar), len(lista_up & in_uso), len(lista_up & in_vig)))

# diagnóstico por CAR (para os que estão na base SICAR)
reg = gpd.read_file(os.path.join(ROOT, 'BAP_Cabeceiras_Pantanal', 'BAP_Cabeceiras_Pantanal.shp')).to_crs(5880)
regiao = reg.union_all()
c2 = cars[cars.na_lista].to_crs(5880)
c2['area_ha'] = c2.area / 1e4
c2['pct_dentro'] = 100 * c2.geometry.intersection(regiao).area / c2.area
c2['n_parts'] = c2.geometry.apply(lambda g: len(g.geoms) if g.geom_type == 'MultiPolygon' else 1)
diag = c2[['cod_imovel', 'ind_status', 'municipio', 'area_ha', 'pct_dentro', 'n_parts']].copy()
diag['in_uso'] = diag.cod_imovel.isin(in_uso)
diag['in_vigor'] = diag.cod_imovel.isin(in_vig)

def motivo(r):
    if r.ind_status != 'AT': return 'status ' + str(r.ind_status) + ' (só AT entra nas planilhas)'
    if r.area_ha <= 0.5: return 'geometria degenerada/lasca (<=0,5 ha)'
    if not r.in_uso: return 'ausente da planilha de uso'
    if not r.in_vigor: return 'sem pastagem/vigor classificado (ou fora da lista vigor)'
    return 'ok'
diag['motivo'] = diag.apply(motivo, axis=1)

faltou = pd.DataFrame({'cod_imov': sorted(lista_up - in_sicar)})
faltou['motivo'] = 'não está na base SICAR recortada (fora da paisagem, não AT, degenerado ou código divergente)'

full = pd.concat([diag.rename(columns={}), faltou], ignore_index=True)
full.to_csv(os.path.join(OUT, 'car_faltante_diagnostico.csv'), index=False, encoding='utf-8-sig')
print('\nmotivos:')
print(full.motivo.value_counts().to_string())
print('\nstatus dos encontrados:')
print(diag.ind_status.value_counts().to_string())
print('\nsalvo: entregas/car_faltante_diagnostico.csv')

