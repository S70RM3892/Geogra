"""演習14 第2問（長崎市とその周辺の地域調査）の地形データを作る。
標高: AWS Terrain Tiles（terrarium）https://elevation-tiles-prod.s3.amazonaws.com/terrarium/{z}/{x}/{y}.png
  標高＝R×256＋G＋B/256−32768。2026年12月11日取得。
出力: tools/data/m14_q2_nagasaki/dem_z13.npz（長崎市中心部。東経129.80〜129.94度、北緯32.70〜32.82度）
タイルの一時保存は /tmp/m14_q2_nagasaki/tiles。
"""
import io, math, os, time, urllib.request
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'data', 'm14_q2_nagasaki')
CACHE = '/tmp/m14_q2_nagasaki/tiles'
os.makedirs(OUT, exist_ok=True)
os.makedirs(CACHE, exist_ok=True)
AWS = 'https://elevation-tiles-prod.s3.amazonaws.com/terrarium'


def deg2num(lon, lat, z):
    n = 2 ** z
    return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n


def tile(z, x, y):
    p = os.path.join(CACHE, f'{z}_{x}_{y}.png')
    if not os.path.exists(p):
        for i in range(3):
            try:
                open(p, 'wb').write(urllib.request.urlopen(f'{AWS}/{z}/{x}/{y}.png', timeout=30).read())
                break
            except Exception:
                time.sleep(1 + i)
    return Image.open(p).convert('RGB')


def mosaic(z, w, s, e, n):
    x0, y0 = deg2num(w, n, z)
    x1, y1 = deg2num(e, s, z)
    tx0, ty0, tx1, ty1 = int(x0), int(y0), int(x1), int(y1)
    img = Image.new('RGB', ((tx1 - tx0 + 1) * 256, (ty1 - ty0 + 1) * 256))
    for tx in range(tx0, tx1 + 1):
        for ty in range(ty0, ty1 + 1):
            img.paste(tile(z, tx, ty), ((tx - tx0) * 256, (ty - ty0) * 256))
    img = img.crop((int((x0 - tx0) * 256), int((y0 - ty0) * 256), int((x1 - tx0) * 256), int((y1 - ty0) * 256)))
    a = np.array(img).astype(np.float64)
    return a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768


for name, z, box in (('dem_z13', 13, (129.80, 32.70, 129.94, 32.82)),):
    h = mosaic(z, *box)
    np.savez_compressed(os.path.join(OUT, name + '.npz'), elev=np.round(h * 10).astype(np.int32), z=z, box=np.array(box))
    print(name, h.shape, h.min(), h.max())
