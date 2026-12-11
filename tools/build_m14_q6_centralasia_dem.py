"""演習14 第6問（中央アジアの地誌）の地形データを作る。
標高: AWS Terrain Tiles（terrarium。陸上はSRTMなど、2000年ごろ）。標高＝R×256＋G＋B/256−32768。
- 図1の地図用: z6 の標高の格子（東経48〜82度、北緯34〜48度）と、湖の範囲（標高が一定の平らな水面を、種の点から広げて求める）。
- 問1の断面: 北緯37.0・39.5・42.5・45.5度の緯線に沿って、東経55度から80度まで（z7、0.05度ごと、各点は東西±0.02度の5点の中央値）。
出力: tools/data/m14_q6_centralasia_dem.json、tools/data/m14_q6/map_z6.npz（elev: 標高 int16、lakes: 湖の番号 uint8）
gsi_tiles.py は読むだけ（mosaic / to_px を使う）。
"""
import os, sys, json, collections
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gsi_tiles as g

AWS = 'https://elevation-tiles-prod.s3.amazonaws.com'
OUT = os.path.join(HERE, 'data', 'm14_q6')
os.makedirs(OUT, exist_ok=True)


def elev(img):
    a = np.array(img).astype(np.float64)
    return a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768


# --- 地図（z6）
MW, MS, ME, MN, MZ = 48.0, 34.0, 82.0, 48.0, 6
hm = elev(g.mosaic('terrarium', MZ, MW, MS, ME, MN, base=AWS))


def px(lon, lat, z=MZ, w=MW, n=MN):
    x, y = g.to_px(lon, lat, z, w, n)
    return int(round(y)), int(round(x))


def flood(h, seed, cond):
    """seed から 4近傍で cond を満たす画素を広げる"""
    m = np.zeros(h.shape, bool)
    q = collections.deque([seed])
    m[seed] = True
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            yy, xx = y + dy, x + dx
            if 0 <= yy < h.shape[0] and 0 <= xx < h.shape[1] and not m[yy, xx] and cond(h[yy, xx]):
                m[yy, xx] = True
                q.append((yy, xx))
    return m


LAKES = {  # 名前: 種の点（経度, 緯度）または種を探す範囲（西, 南, 東, 北）と水面の標高m。
    # 水面は平らなので、水面の標高と±0.5mの画素だけを、種からつながる範囲で広げる。カスピ海は湖面（約−28m）以下の範囲。
    'カスピ海': ((51.0, 41.5), None),
    'アラル海（南）': ((58.5, 43.8, 61.5, 46.0), 29),
    'アラル海（北）': ((60.0, 46.0, 61.8, 46.9), 39),
    'イシク湖': ((76.0, 42.1, 78.5, 42.8), 1601),
    'バルハシ湖': ((73.5, 45.5, 79.5, 47.3), 338),
}
lakes = np.zeros(hm.shape, np.uint8)
info = {}
for i, (k, (where, lev)) in enumerate(LAKES.items(), 1):
    if lev is None:
        s = px(*where)
        m = flood(hm, s, lambda v: v <= -27.5)
        lev = float(hm[s])
    else:
        y0, x0 = px(where[0], where[3]); y1, x1 = px(where[2], where[1])
        m = np.zeros(hm.shape, bool)
        for y in range(y0, y1):
            for x in range(x0, x1):
                if abs(hm[y, x] - lev) <= 0.5 and not m[y, x]:
                    m |= flood(hm, (y, x), lambda v, lev=lev: abs(v - lev) <= 0.5)
    lakes[m & (lakes == 0)] = i
    info[k] = {'surface_m': lev, 'pixels': int(m.sum())}
    print(k, lev, int(m.sum()))
np.savez_compressed(os.path.join(OUT, 'map_z6.npz'), elev=np.round(hm).astype(np.int16), lakes=lakes.astype(np.uint8))

# --- 断面（z7）
PW, PS, PE, PN, PZ = 54.5, 36.5, 80.5, 46.0, 7
hp = elev(g.mosaic('terrarium', PZ, PW, PS, PE, PN, base=AWS))


def at(lon, lat):
    x, y = g.to_px(lon, lat, PZ, PW, PN)
    return float(hp[int(y), int(x)])


LON0, LON1, STEP = 55.0, 80.0, 0.05
lons = np.round(np.arange(LON0, LON1 + 1e-9, STEP), 3)
prof = {}
for lat in (37.0, 39.5, 42.5, 45.5):
    prof[str(lat)] = [round(float(np.median([at(lo + d, lat) for d in (-0.02, -0.01, 0, 0.01, 0.02)])), 0) for lo in lons]
    v = np.array(prof[str(lat)])
    print(lat, 'min', v.min(), 'max', v.max(), 'below0', int((v < 0).sum()))

ST = {'A': ('ヌクス', 59.617, 42.45), 'B': ('タシケント', 69.269, 41.27), 'C': ('カシュガル', 75.983, 39.467), 'D': ('アルマトイ', 76.933, 43.233)}
out = {'source': {'terrarium': AWS + '/terrarium/{z}/{x}/{y}.png (AWS Terrain Tiles)', 'retrieved': '2026-12-11'},
       'map': {'w': MW, 's': MS, 'e': ME, 'n': MN, 'zoom': MZ, 'shape': list(hm.shape), 'lakes': {k: dict(info[k], id=i) for i, k in enumerate(LAKES, 1)}},
       'profiles': {'lon0': LON0, 'lon1': LON1, 'step_deg': STEP, 'zoom': PZ, 'lon': lons.tolist(), 'elev_m': prof},
       'stations': {k: {'name': n, 'lon': lo, 'lat': la, 'elev_dem_m': round(float(hm[px(lo, la)]))} for k, (n, lo, la) in ST.items()}}
json.dump(out, open(os.path.join(HERE, 'data', 'm14_q6_centralasia_dem.json'), 'w'), ensure_ascii=False)
print(out['stations'])
