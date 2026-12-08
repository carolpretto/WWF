import io, sys, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import pandas as pd

ROOT = r'C:\Users\anaca\Desktop\WWF'
OUT = os.path.join(ROOT, 'entregas')
d = pd.read_csv(os.path.join(OUT, 'car_faltantes_LAPIG.csv'), dtype={'cod_imov': str})
nota = pd.DataFrame({'nota': [
    'Resposta à lista CAR_faltante_LAPIG.ods (276 códigos; %d encontrados no recorte SICAR das cabeceiras).' % len(d),
    'Áreas em hectares, grade 30 m (EPSG:5880): pastagem = classe 15 MapBiomas Col. 11; vigor = classes 1/2/3 do produto de vigor.',
    'Cada CAR foi calculado de forma independente, inclusive quando há sobreposição entre cadastros.',
    'Vigor disponível apenas para 2000-2002 e 2019-2025 (anos com raster baixado). 2003-2018 não está na planilha: a exportação no GEE está bloqueada por cota.',
    'CARs com status diferente de AT não entram nas planilhas gerais do projeto (regra: somente imóveis ativos); aqui são listados para conferência.',
    'Código não encontrado no recorte: MT-5103502-BA7772371F76447FB987114F652E9D75 — CAR ativo de Diamantino (227,5 ha) sem interseção com a paisagem das cabeceiras; está fora do escopo geográfico.',
]})
xl = os.path.join(OUT, 'car_faltantes_LAPIG.xlsx')
with pd.ExcelWriter(xl, engine='openpyxl') as w:
    d.to_excel(w, sheet_name='faltantes', index=False)
    nota.to_excel(w, sheet_name='nota', index=False)
print('ok', xl)
