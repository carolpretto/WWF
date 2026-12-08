import io, sys, glob, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import geopandas as gpd

COD = 'MT-5103502-BA7772371F76447FB987114F652E9D75'
for p in glob.glob(r'C:\Users\anaca\Desktop\WWF\CAR_MT\*.shp'):
    try:
        d = gpd.read_file(p)
        hit = d[d.cod_imovel.astype(str).str.upper() == COD]
        print(os.path.basename(p), len(d), '-> encontrado:', len(hit))
        if len(hit):
            print(hit[['cod_imovel', 'status', 'municipio']].to_string(index=False))
    except Exception as e:
        print(os.path.basename(p), 'erro:', str(e)[:100])
