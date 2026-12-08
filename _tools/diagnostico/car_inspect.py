import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import pyogrio

for path in [r'C:\Users\anaca\Desktop\WWF\CAR_MT\AREA_IMOVEL_1.shp',
             r'C:\Users\anaca\Desktop\WWF\CAR_MS\AREA_IMOVEL_1.shp']:
    print('===', path)
    info = pyogrio.read_info(path)
    print('  features:', info['features'])
    print('  crs:', info['crs'])
    print('  fields:', list(zip(info['fields'].tolist(), info['dtypes'].tolist()))[:20])

bap = pyogrio.read_info(r'C:\Users\anaca\Desktop\WWF\BAP_Cabeceiras_Pantanal\BAP_Cabeceiras_Pantanal.shp')
print('=== BAP paisagem')
print('  features:', bap['features'], '| crs:', bap['crs'])
print('  fields:', bap['fields'].tolist())
