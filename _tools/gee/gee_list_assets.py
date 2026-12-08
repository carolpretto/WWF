import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import ee
ee.Initialize(project='anapretto-510216')

parents = {
 'mapbiomas-public/collection11': 'projects/mapbiomas-public/assets/brazil/lulc/collection11',
 'mapbiomas-public/lulc': 'projects/mapbiomas-public/assets/brazil/lulc',
 'mapbiomas-workapi': 'projects/mapbiomas-workapi/assets',
 'gpw/ggpp-30m/v1': 'projects/global-pasture-watch/assets/ggpp-30m/v1',
 'gpw/gsvh-30m/v1': 'projects/global-pasture-watch/assets/gsvh-30m/v1',
}
for name, parent in parents.items():
    print('===', name, parent)
    try:
        r = ee.data.getAssets({'parent': parent})
        for a in r.get('assets', []):
            print('  ', a['type'].ljust(16), a['id'].replace(parent, ''))
    except Exception as e:
        print('   ERR:', str(e)[:150])
