import io, sys, collections
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import ee
import numpy as np

ee.Initialize(project='anapretto-510216')
COV = ee.Image('projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_coverage_v3')
boxes = {'chamada_planalto': ee.Geometry.Rectangle([-57.5, -15.80, -57.37, -15.70]),
         'caceres': ee.Geometry.Rectangle([-57.95, -15.75, -57.82, -15.62])}
for yr in (2025, 2010):
    img = COV.select(f'classification_{yr}').toInt32()
    for nome, box in boxes.items():
        feat = img.clip(box).unmask(0).sampleRectangle().getInfo()
        data = np.array(feat['properties']['classification_%s' % yr], dtype=np.int32)
        c = collections.Counter(data.flatten())
        print(yr, nome, sorted(c.items(), key=lambda x: -x[1])[:28])
