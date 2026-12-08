"""Inverte a fila de vigor no projeto indicado: do mais recente ao mais antigo.
Cancela tarefas READY de vigor e reenvia na ordem reversa (mantém a que já está rodando).
Uso: python reorder_vigor_reverse.py anapretto
"""
import io, sys, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import ee

PROJECT = sys.argv[1] if len(sys.argv) > 1 else 'anapretto'
ee.Initialize(project=PROJECT)

VIGIMG = ee.Image('projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_pasture_vigor_v1')
foot = json.load(open(r'C:\Users\anaca\Desktop\WWF\_tools\footprint_cabeceiras.json'))
foot_g = ee.Geometry(foot)
aoi = ee.Geometry.Rectangle([-60.109, -22.602, -52.821, -13.752])

READY = [(2024, 2025), (2021, 2023), (2018, 2020), (2015, 2017),
         (2012, 2014), (2009, 2011), (2006, 2008), (2003, 2005)]  # reverso

running = set()
for t in ee.data.getTaskList():
    d = str(t.get('description', ''))
    if d.startswith('vig_c11'):
        if t['state'] == 'READY':
            ee.data.cancelTask(t['id'])
            print('cancelada:', d)
        elif t['state'] == 'RUNNING':
            running.add(d)

for a, b in READY:
    d = f'vig_c11_{a}_{b}'
    if d in running:
        print('mantida (rodando):', d)
        continue
    ys = list(range(a, b + 1))
    img = ee.Image.cat([VIGIMG.select(f'classification_{y}').toInt8().unmask(-99) for y in ys]).clip(foot_g)
    ee.batch.Export.image.toDrive(image=img, description=d, folder='GEE_Cabeceiras',
                                  region=aoi, crs='EPSG:5880', scale=30, maxPixels=1e13).start()
    print('reenviada (ordem reversa):', d, flush=True)
print('OK — fila invertida no projeto', PROJECT)
