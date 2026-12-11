"""演習14 第6問（アメリカ合衆国）の地形データを作る。
標高: AWS Terrain Tiles（terrarium）。標高＝R×256＋G＋B/256−32768。2026-12-11 取得。
- 図1の地図用: z5 の標高の格子（西経126〜66度、北緯24〜50度）。
- 問1の断面: 北緯39.0度の緯線に沿って、西経124度から西経75度まで（z8、0.05度ごと、各点は東西±0.02度の5点の中央値）。
出力: tools/data/m14_q6_usa_dem.json、tools/data/m14_q6_usa/map_z5.npz（elev: int16）
タイルの一時置き場は /tmp/m14_q6_usa/tiles（共有の tools/gsi/cache は使わない）。gsi_tiles.py は to_px / deg2num だけ読む。
"""
import os, sys, io, json, time, urllib.request
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gsi_tiles as g

AWS = 'https://elevation-tiles-prod.s3.amazonaws.com/terrarium/{z}/{x}/{y}.png'
CACHE = '/tmp/m14_q6_usa/tiles'
OUT = os.path.join(HERE, 'data', 'm14_q6_usa')
os.makedirs(OUT, exist_ok=True)


def tile(z, x, y):
    p = os.path.join(CACHE, str(z), f'{x}_{y}.png')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if not os.path.exists(p):
        for i in range(4):
            try:
                open(p, 'wb').write(urllib.request.urlopen(AWS.format(z=z, x=x, y=y), timeout=60).read())
                break
            except Exception:
                time.sleep(1 + i)
    return Image.open(p).convert('RGB')


def mosaic(z, w, s, e, n):
    x0, y0 = g.deg2num(w, n, z)
    x1, y1 = g.deg2num(e, s, z)
    tx0, ty0, tx1, ty1 = int(x0), int(y0), int(x1), int(y1)
    img = Image.new('RGB', ((tx1 - tx0 + 1) * 256, (ty1 - ty0 + 1) * 256))
    for tx in range(tx0, tx1 + 1):
        for ty in range(ty0, ty1 + 1):
            img.paste(tile(z, tx, ty), ((tx - tx0) * 256, (ty - ty0) * 256))
    return img.crop((int((x0 - tx0) * 256), int((y0 - ty0) * 256), int((x1 - tx0) * 256), int((y1 - ty0) * 256)))


def elev(img):
    a = np.array(img).astype(np.float64)
    return a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768


MW, MS, ME, MN, MZ = -126.0, 24.0, -66.0, 50.0, 5
hm = elev(mosaic(MZ, MW, MS, ME, MN))
np.savez_compressed(os.path.join(OUT, 'map_z5.npz'), elev=np.round(hm).astype(np.int16))

PZ = 8
LAT = 39.0
PW, PE = -124.5, -74.5
hp = elev(mosaic(PZ, PW, LAT - 0.3, PE, LAT + 0.3))


def at(lon, lat):
    x, y = g.to_px(lon, lat, PZ, PW, LAT + 0.3)
    return float(hp[int(y), int(x)])


LON0, LON1, STEP = -124.0, -75.0, 0.05
lons = np.round(np.arange(LON0, LON1 + 1e-9, STEP), 3)
prof = [round(float(np.median([at(lo + d, LAT) for d in (-0.02, -0.01, 0, 0.01, 0.02)])), 0) for lo in lons]
out = {'source': {'terrarium': AWS + ' (AWS Terrain Tiles)', 'retrieved': '2026-12-11'},
       'map': {'w': MW, 's': MS, 'e': ME, 'n': MN, 'zoom': MZ, 'shape': list(hm.shape)},
       'profile': {'lat': LAT, 'lon0': LON0, 'lon1': LON1, 'step_deg': STEP, 'zoom': PZ, 'lon': lons.tolist(), 'elev_m': prof}}
json.dump(out, open(os.path.join(HERE, 'data', 'm14_q6_usa_dem.json'), 'w'), ensure_ascii=False)
v = np.array(prof)
for a in range(-124, -75, 2):
    m = (lons >= a) & (lons < a + 2)
    print(a, int(v[m].min()), int(v[m].max()), int(np.median(v[m])))
