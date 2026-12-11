"""演習14 第3問（世界の海洋と海流・沿岸の自然環境と災害）の地形データを作る。
標高: AWS Terrain Tiles（terrarium）。標高＝R×256＋G＋B/256−32768。海域は ETOPO1・GEBCO などの海底地形、陸上は SRTM など（2000年ごろ）。
  https://elevation-tiles-prod.s3.amazonaws.com/terrarium/{z}/{x}/{y}.png　2026-12-11 取得（タイルは /tmp/m14_q3_ocean/tiles に一時保存）
出力: tools/data/m14_q3_ocean_dem.json（断面・地点・範囲）、tools/data/m14_q3_ocean/*.npz（地図用の標高の格子、int16）
- 問1: 大西洋の地図（z4、西経80度〜東経30度、南緯60度〜北緯72度）と、緯線に沿った4本の線の断面（z7。陸側の端から海側へ2000km、陸側に100kmを足す。10kmごと、各点は東西±0.02度の5点の中央値）。
- 問4: 北緯60度に沿った陸と海の別（z4、経度0.5度ごと）。
- 問5: 3つの海岸（約50km四方、z10）の標高の格子。ノルウェーはソグネフィヨルド中部、スペインはリアスバイシャス、フランスはアルカション湾付近。
- 問6: ベンガル湾の地図（z6、東経78〜98度、北緯8〜24度）と、地点Ｐ・Ｑから沖へ300kmの断面（z8、5kmごと）。
使い方: python3 tools/build_m14_q3_ocean_dem.py
"""
import os, sys, json, math, time, urllib.request
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'data', 'm14_q3_ocean')
os.makedirs(OUT, exist_ok=True)
AWS = 'https://elevation-tiles-prod.s3.amazonaws.com/terrarium'
CACHE = '/tmp/m14_q3_ocean/tiles'
os.makedirs(CACHE, exist_ok=True)


def deg2num(lon, lat, z):
    n = 2 ** z
    return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n


_T = {}


def tile(z, x, y):
    k = (z, x, y)
    if k in _T:
        return _T[k]
    p = f'{CACHE}/{z}_{x}_{y}.png'
    if not os.path.exists(p):
        for i in range(4):
            try:
                open(p, 'wb').write(urllib.request.urlopen(f'{AWS}/{z}/{x}/{y}.png', timeout=60).read())
                break
            except Exception:
                time.sleep(1 + i)
    a = np.array(Image.open(p).convert('RGB')).astype(np.float64)
    _T[k] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    return _T[k]


def mosaic(z, w, s, e, n):
    """Webメルカトルの画素の格子（左上 = (w, n)）"""
    x0, y0 = deg2num(w, n, z)
    x1, y1 = deg2num(e, s, z)
    tx0, ty0, tx1, ty1 = int(x0), int(y0), int(x1), int(y1)
    A = np.zeros(((ty1 - ty0 + 1) * 256, (tx1 - tx0 + 1) * 256))
    for tx in range(tx0, tx1 + 1):
        for ty in range(ty0, ty1 + 1):
            A[(ty - ty0) * 256:(ty - ty0 + 1) * 256, (tx - tx0) * 256:(tx - tx0 + 1) * 256] = tile(z, tx % 2 ** z, ty)
    return A[int((y0 - ty0) * 256):int((y1 - ty0) * 256), int((x0 - tx0) * 256):int((x1 - tx0) * 256)]


def plate(z, w, s, e, n, res):
    """経緯度の等間隔の格子（res 度ごと）に、z の画素を最近傍で取り出す"""
    lons = np.arange(w, e, res) + res / 2
    lats = np.arange(n, s, -res) - res / 2
    out = np.zeros((len(lats), len(lons)))
    for i, la in enumerate(lats):
        for j, lo in enumerate(lons):
            out[i, j] = at(z, lo, la)
    return out


def at(z, lon, lat):
    x, y = deg2num(lon, lat, z)
    tx, ty = int(x), int(y)
    return tile(z, tx % 2 ** z, ty)[min(255, int((y - ty) * 256)), min(255, int((x - tx) * 256))]


def med(z, lon, lat):
    return float(np.median([at(z, lon + d, lat) for d in (-0.02, -0.01, 0, 0.01, 0.02)]))


R = 6371.0


def dlon_km(lat):
    return math.pi / 180 * R * math.cos(math.radians(lat))


res = {'source': {'terrarium': AWS + '/{z}/{x}/{y}.png (AWS Terrain Tiles)', 'retrieved': '2026-12-11'}}

# ---------------- 問1
Q1 = {  # 名前: (緯度, 陸の中の点の経度, 海へ向かう向き +1=東 −1=西)
    'ノルウェー沖': (63.5, 10.0, -1),
    'ナミビア沖': (-23.0, 15.5, -1),
    'アルゼンチン沖': (-47.5, -67.5, +1),
    'ニューファンドランド沖': (47.0, -53.3, +1),
}
Z1 = 7
prof = {}
for k, (lat, lon_in, sgn) in Q1.items():
    # 陸の中の点から海の向きへ進み、最初に中央値が0m未満になる点を海岸とする
    lon = lon_in
    while med(Z1, lon, lat) >= 0:
        lon += sgn * 0.01
    coast = lon
    dk = dlon_km(lat)
    xs = list(range(-100, 2001, 10))
    v = [round(med(Z1, coast + sgn * x / dk, lat)) for x in xs]
    end = coast + sgn * 2000 / dk
    prof[k] = {'lat': lat, 'coast_lon': round(coast, 3), 'end_lon': round(end, 3), 'dir': sgn, 'x_km': xs, 'elev_m': v,
               'min': min(v), 'shelf_edge_km': next(x for x, e in zip(xs, v) if x > 0 and e < -200)}
    print(k, prof[k]['coast_lon'], prof[k]['end_lon'], 'min', min(v), 'shelf(-200m) at', prof[k]['shelf_edge_km'], 'km')
res['q1_profiles'] = prof
A1 = plate(4, -80, -60, 30, 72, 0.2)
np.savez_compressed(os.path.join(OUT, 'q1_atlantic.npz'), elev=np.round(A1).astype(np.int16))
res['q1_map'] = {'w': -80, 's': -60, 'e': 30, 'n': 72, 'res_deg': 0.2, 'zoom': 4, 'grid': 'plate carree'}

# ---------------- 問4
lons = np.arange(-180, 180, 0.5) + 0.25
res['q4_land_60N'] = {'lon': lons.tolist(), 'land': [int(np.median([at(4, lo, la) for la in (59.5, 60.0, 60.5)]) > 0) for lo in lons]}

# ---------------- 問5
Q5 = {'ノルウェー西岸': (6.30, 60.99, 7.20, 61.40), 'スペイン北西岸': (-9.15, 42.20, -8.55, 42.62), 'フランス南西岸': (-1.45, 44.40, -0.85, 44.82)}
res['q5'] = {}
for k, (w, s, e, n) in Q5.items():
    A = mosaic(10, w, s, e, n)
    np.savez_compressed(os.path.join(OUT, f'q5_{list(Q5).index(k)}.npz'), elev=np.round(A).astype(np.int16))
    cell = 2 * math.pi * 6378137 * math.cos(math.radians((s + n) / 2)) / 2 ** 10 / 256
    res['q5'][k] = {'w': w, 's': s, 'e': e, 'n': n, 'zoom': 10, 'cell_m': round(cell, 1), 'shape': list(A.shape),
                    'max_m': round(float(A.max())), 'file': f'm14_q3_ocean/q5_{list(Q5).index(k)}.npz'}
    print(k, res['q5'][k])

# ---------------- 問6
A6 = plate(6, 78, 8, 98, 24, 0.05)
np.savez_compressed(os.path.join(OUT, 'q6_bengal.npz'), elev=np.round(A6).astype(np.int16))
res['q6_map'] = {'w': 78, 's': 8, 'e': 98, 'n': 24, 'res_deg': 0.05, 'zoom': 6, 'grid': 'plate carree'}
Q6 = {'P': ('ベンガル湾奥（メグナ川河口付近）', 90.6, 22.6, 0.0, -1.0), 'Q': ('インド東岸（チェンナイ付近）', 80.20, 13.08, 1.0, 0.0)}
res['q6_points'] = {}
for k, (nm, lon, lat, dx, dy) in Q6.items():
    # 陸の点から沖の向きへ進んで海岸を求め、そこから300km
    while med(8, lon, lat) >= 0:
        lon += dx * 0.01
        lat += dy * 0.01
    xs = list(range(0, 301, 5))
    v = [round(med(8, lon + dx * x / dlon_km(lat), lat + dy * x / 111.2)) for x in xs]
    res['q6_points'][k] = {'name': nm, 'coast_lon': round(lon, 3), 'coast_lat': round(lat, 3), 'x_km': xs, 'elev_m': v,
                           'km_to_20m': next((x for x, e in zip(xs, v) if e < -20), None),
                           'km_to_50m': next((x for x, e in zip(xs, v) if e < -50), None),
                           'km_to_200m': next((x for x, e in zip(xs, v) if e < -200), None)}
    print(k, {kk: vv for kk, vv in res['q6_points'][k].items() if kk not in ('x_km', 'elev_m')})
json.dump(res, open(os.path.join(HERE, 'data', 'm14_q3_ocean_dem.json'), 'w'), ensure_ascii=False)
