"""Transições anuais (todos os pares consecutivos 1985→1986 ... 2024→2025)
para os 276 CARs, por grupo de uso (8 grupos). Acrescenta a aba 'transicoes_anuais'.
"""
import io, sys, os, shutil, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import ee, geopandas as gpd, pandas as pd

ee.Initialize(project='anapretto')
ROOT = r'C:\Users\anaca\Desktop\WWF'
OUT = os.path.join(ROOT, 'entregas')
DL = os.path.join(ROOT, 'docs', 'downloads')
COD_DIA = 'MT-5103502-BA7772371F76447FB987114F652E9D75'
PX = 0.09
ANOS = list(range(1985, 2026))
GN = ['pastagem','soja','outras_culturas','silvicultura','mosaico','vegetacao_nativa','demais','nao_obs']
GRUPOS = {'pastagem': [15], 'soja': [39], 'outras_culturas': [20,35,40,41,46,47,48,62],
          'silvicultura': [9], 'mosaico': [21],
          'vegetacao_nativa': [1,3,4,5,6,7,10,11,12,49,50,77,84],
          'demais': [23,24,25,26,29,30,31,32,33,75,91]}
FRM, TO = [], []
for gi,(k,cs) in enumerate(GRUPOS.items(), start=1):
    FRM += cs; TO += [gi]*len(cs)

main = pd.read_excel(os.path.join(OUT,'car_faltantes_LAPIG.xlsx'),'faltantes',dtype={'cod_imov':str})
codes = set(main.cod_imov)
cars = gpd.read_file(os.path.join(ROOT,'CAR_Cabeceiras'), layer='CAR_Cabeceiras').drop_duplicates('cod_imovel')
cars['cod_imovel'] = cars.cod_imovel.astype(str).str.upper()
sub = cars[cars.cod_imovel.isin(codes)][['cod_imovel','geometry']].to_crs(4326)
d = gpd.read_file(os.path.join(ROOT,'CAR_MT','AREA_IMOVEL_1.shp'))
dia = d[d.cod_imovel.astype(str).str.upper()==COD_DIA][['cod_imovel','geometry']].to_crs(4326)
sub = pd.concat([sub,dia],ignore_index=True)
sub = gpd.GeoDataFrame(sub, geometry='geometry', crs=4326).drop_duplicates('cod_imovel')
FC = ee.FeatureCollection([ee.Feature(ee.Geometry(g.simplify(0.0001).__geo_interface__),{'cod':c})
                           for c,g in zip(sub.cod_imovel,sub.geometry)])
cov = ee.Image('projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_coverage_v3')
g = {y: cov.select(f'classification_{y}').remap(FRM,TO,8) for y in ANOS}

t0 = time.time()
rows = []
for y in ANOS[1:]:
    band = g[y-1].multiply(10).add(g[y]).rename(f't{y}')
    feats = band.reduceRegions(FC, ee.Reducer.frequencyHistogram(), scale=30, tileScale=4)
    info = feats.getInfo()
    for f in info['features']:
        cod = f['properties']['cod']
        h = f['properties'].get('histogram') or {}
        for k,v in h.items():
            val = int(round(float(k)))
            if val <= 0: continue
            i, j = divmod(val, 10)
            if 1 <= i <= 8 and 1 <= j <= 8:
                ha = round(float(v)*PX, 1)
                if ha > 0:
                    rows.append({'cod_imov':cod,'ano_ini':y-1,'ano_fim':y,
                                 'de':GN[i-1],'para':GN[j-1],'ha':ha})
    print('%d->%d | %.0f s' % (y-1,y,time.time()-t0), flush=True)

tr = pd.DataFrame(rows)
print('linhas:', len(tr), '| pares:', tr[['ano_ini','ano_fim']].drop_duplicates().shape[0])

xl = os.path.join(OUT,'car_faltantes_LAPIG.xlsx')
abas = {s: pd.read_excel(xl,s,dtype={'cod_imov':str}) for s in pd.ExcelFile(xl).sheet_names}
nota = abas['nota'].copy()
nota.loc[len(nota)] = ['transicoes_anuais: matriz de grupos em TODOS os pares consecutivos (1985→1986 ... 2024→2025), só fluxos > 0.']
with pd.ExcelWriter(xl, engine='openpyxl') as w:
    for s,d_ in abas.items():
        (nota if s=='nota' else d_).to_excel(w, sheet_name=s, index=False)
    tr.to_excel(w, sheet_name='transicoes_anuais', index=False)
shutil.copyfile(xl, os.path.join(DL,'car_solicitados.xlsx'))
print('ok: %.1f MB | %.1f min' % (os.path.getsize(xl)/1e6, (time.time()-t0)/60))
