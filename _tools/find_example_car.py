import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import pandas as pd

v = pd.read_csv(r'C:\Users\anaca\Desktop\WWF\docs\downloads\planilha_vigor.csv', dtype={'cod_imov': str})
v['p2025'] = v['pasto_2025']
muns = ['Araputanga', 'Barra do Bugres', 'Caceres', 'Denise', "Lambari D'Oeste",
        "Mirassol d'Oeste", 'Porto Estrela']
cand = v[v.municipio.isin(muns) & v.area_ha.between(10000, 60000) & (v.p2025 > 3000)]
cand = cand.sort_values('p2025', ascending=False)
print(cand[['cod_imov', 'municipio', 'area_ha', 'pasto_2000', 'p2025']].head(12).to_string(index=False))
