"""演習14 第6問（オセアニアの地誌）の地形データを作る。
標高: AWS Terrain Tiles（terrarium。陸上はSRTMなど）。標高＝R×256＋G＋B/256−32768。
- 図1の地図用: z5 の標高の格子（東経110〜180度、南緯8〜48度）。
- 問1の断面: 南緯20.0・24.0・28.4・33.0度の緯線に沿って、西の海岸から東の海岸まで（z7、0.05度ごと、各点は東西±0.02度の5点の中央値）。
出力: tools/data/m14_q6_oceania_dem.json、tools/data/m14_q6_oceania/map_z5.npz（elev: 標高 int16）
タイルの一時保存は /tmp/m14_q6_oceania/tiles（共有の tools/gsi/cache には書かない）。gsi_tiles.py は読むだけ（deg2num / to_px を使う）。
"""
import os, sys, io, json, time, urllib.request
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gsi_tiles as g

AWS = 'https://elevation-tiles-prod.s3.amazonaws.com/terrarium'
CACHE = '/tmp/m14_q6_oceania/tiles'
OUT = os.path.join(HERE, 'data', 'm14_q6_oceania')
os.makedirs(OUT, exist_ok=True)


def tile(z, x, y):
    p = os.path.join(CACHE, str(z), f'{x}_{y}.png')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if not os.path.exists(p):
        for i in range(4):
            try:
                open(p, 'wb').write(urllib.request.urlopen(f'{AWS}/{z}/{x}/{y}.png', timeout=60).read())
                break
            except Exception:
                time.sleep(1 + i)
    return Image.open(p).convert('RGB')


def mosaic(z, w, s, e, n):
    x0, y0 = g.deg2num(w, n, z)
    x1, y1 = g.deg2num(e, s, z)
    tx0, ty0, tx1, ty1 = int(x0), int(y0), int(min(x1, 2 ** z - 1e-9)), int(y1)
    img = Image.new('RGB', ((tx1 - tx0 + 1) * 256, (ty1 - ty0 + 1) * 256))
    for tx in range(tx0, tx1 + 1):
        for ty in range(ty0, ty1 + 1):
            img.paste(tile(z, tx, ty), ((tx - tx0) * 256, (ty - ty0) * 256))
    img = img.crop((int((x0 - tx0) * 256), int((y0 - ty0) * 256), int((x1 - tx0) * 256), int((y1 - ty0) * 256)))
    a = np.array(img).astype(np.float64)
    return a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768


MW, MS, ME, MN, MZ = 110.0, -48.0, 180.0, -8.0, 5
hm = mosaic(MZ, MW, MS, ME, MN)
np.savez_compressed(os.path.join(OUT, 'map_z5.npz'), elev=np.round(hm).astype(np.int16))
print('map', hm.shape)

LATS = (-20.0, -24.0, -28.4, -33.0)
PZ, STEP = 7, 0.05
prof = {}
for lat in LATS:
    h = mosaic(PZ, 112.0, lat - 0.3, 154.5, lat + 0.3)

    def at(lon):
        x, y = g.to_px(lon, lat, PZ, 112.0, lat + 0.3)
        return float(h[int(y), int(x)])
    lons = np.round(np.arange(112.5, 154.0 + 1e-9, STEP), 3)
    v = [round(float(np.median([at(lo + d) for d in (-0.02, -0.01, 0, 0.01, 0.02)])), 0) for lo in lons]
    prof[str(lat)] = {'lon': lons.tolist(), 'elev_m': v}
    a = np.array(v)
    land = np.where(a > 0)[0]
    print(lat, 'first land', lons[land[0]], 'last land', lons[land[-1]], 'max', a.max(), 'at', lons[a.argmax()], 'min on land span', a[land[0]:land[-1]].min(), lons[land[0] + a[land[0]:land[-1]].argmin()])

ST = {'A': ('ダーウィン', 130.8925, -12.4239), 'B': ('ケアンズ', 145.7458, -16.8736), 'C': ('ブルーム', 122.2353, -17.9475)}
out = {'source': {'terrarium': AWS + '/{z}/{x}/{y}.png (AWS Terrain Tiles)', 'retrieved': '2026-12-11'},
       'map': {'w': MW, 's': MS, 'e': ME, 'n': MN, 'zoom': MZ, 'shape': list(hm.shape)},
       'profiles': {'zoom': PZ, 'step_deg': STEP, 'lines': prof}}
json.dump(out, open(os.path.join(HERE, 'data', 'm14_q6_oceania_dem.json'), 'w'), ensure_ascii=False)
