"""地理院タイルを取得して1枚の画像につなぐ。
使い方: python3 gsi_tiles.py LAYER ZOOM LON_W LAT_S LON_E LAT_N OUT.png
LAYER: std（標準地図）, hillshademap（陰影起伏図）, seamlessphoto（写真） など
"""
import math, sys, io, os, time, urllib.request
from PIL import Image

def deg2num(lon, lat, z):
    n = 2 ** z
    x = (lon + 180) / 360 * n
    y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
    return x, y

def fetch(url, cache):
    if os.path.exists(cache):
        return Image.open(cache).convert('RGBA')
    for i in range(3):
        try:
            data = urllib.request.urlopen(url, timeout=30).read()
            open(cache, 'wb').write(data)
            return Image.open(io.BytesIO(data)).convert('RGBA')
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return Image.new('RGBA', (256, 256), (0, 0, 0, 0))
            time.sleep(1 + i)
        except Exception:
            time.sleep(1 + i)
    raise RuntimeError(url)

def mosaic(layer, z, w, s, e, n, base='https://cyberjapandata.gsi.go.jp/xyz'):
    ext = 'jpg' if layer in ('seamlessphoto', 'gazo1', 'gazo2', 'gazo3', 'gazo4') else 'png'
    x0, y0 = deg2num(w, n, z)
    x1, y1 = deg2num(e, s, z)
    tx0, ty0, tx1, ty1 = int(x0), int(y0), int(x1), int(y1)
    img = Image.new('RGBA', ((tx1 - tx0 + 1) * 256, (ty1 - ty0 + 1) * 256), (255, 255, 255, 0))
    cdir = os.path.join(os.path.dirname(__file__), 'gsi', 'cache', layer, str(z))
    os.makedirs(cdir, exist_ok=True)
    for tx in range(tx0, tx1 + 1):
        for ty in range(ty0, ty1 + 1):
            t = fetch(f'{base}/{layer}/{z}/{tx}/{ty}.{ext}', os.path.join(cdir, f'{tx}_{ty}.{ext}'))
            img.paste(t, ((tx - tx0) * 256, (ty - ty0) * 256))
    crop = (int((x0 - tx0) * 256), int((y0 - ty0) * 256), int((x1 - tx0) * 256), int((y1 - ty0) * 256))
    return img.crop(crop)

def to_px(lon, lat, z, w, n):
    x0, y0 = deg2num(w, n, z)
    x, y = deg2num(lon, lat, z)
    return (x - x0) * 256, (y - y0) * 256

if __name__ == '__main__':
    layer, z = sys.argv[1], int(sys.argv[2])
    w, s, e, n = map(float, sys.argv[3:7])
    mosaic(layer, z, w, s, e, n).save(sys.argv[7])
