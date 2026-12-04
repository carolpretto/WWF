import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import tifffile
import numpy as np

TIF = r'C:\Users\anaca\Desktop\WWF\rasters_c11\cov_c11_2018_2020.tif'
with tifffile.TiffFile(TIF) as tf:
    p = tf.pages[0]
    print('páginas:', len(tf.pages))
    print('shape:', p.shape, '| dtype:', p.dtype)
    print('compression:', p.compression)
    print('predictor:', p.predictor, '| planar:', p.planarconfig)
    print('tags geo:', {t.name: str(t.value)[:80] for t in p.tags.values() if t.name in
                        ('ModelPixelScaleTag', 'ModelTiepointTag', 'GDAL_NODATA', 'GeoKeyDirectoryTag', 'GDAL_METADATA')})
    arr = p.asarray()
    print('array:', arr.shape, arr.dtype, '| min', arr.min(), 'max', arr.max())
    # valores por banda
    a2 = arr if arr.ndim == 3 else arr[None]
    for i in range(a2.shape[0]):
        u, c = np.unique(a2[i], return_counts=True)
        top = sorted(zip(u.tolist(), c.tolist()), key=lambda x: -x[1])[:8]
        print(f'banda {i}: top classes', top)
