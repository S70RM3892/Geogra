"""通し演習13 第6問（南アジアの地誌）問1の地形断面を作る。
標高: AWS Terrain Tiles (terrarium; SRTM・GMTED などの合成)。標高＝R×256＋G＋B/256−32768。
断面: 東経91.75度の経線に沿って、北緯24.0度から北緯29.0度まで（バングラデシュ北東部の低地 → メガラヤ台地 → ブラマプトラ川の谷 → ブータンのヒマラヤ山脈 → チベット高原）。
z9（この緯度で約270m/画素）。各点の標高は、その点を中心とする東西±0.01度の範囲の中央値。
観測所の位置の標高（参考）も同じタイルから読む。
出力: tools/data/m13_q6_southasia_dem.json
gsi_tiles.py は読むだけ（mosaic / to_px を使う）。
"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gsi_tiles as g

AWS = 'https://elevation-tiles-prod.s3.amazonaws.com'
LON, S, N, Z, STEP = 91.75, 24.0, 29.0, 9, 0.01
W_, E_ = LON - 0.15, LON + 0.25
img = g.mosaic('terrarium', Z, W_, S - 0.05, E_, N + 0.05, base=AWS)
a = np.array(img).astype(np.float64)
h = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768


def at(lon, lat):
    x, y = g.to_px(lon, lat, Z, W_, N + 0.05)
    return float(h[int(y), int(x)])


lats = np.round(np.arange(S, N + 1e-9, STEP), 3)
prof = []
for lat in lats:
    vals = [at(LON + d, lat) for d in (-0.01, -0.005, 0, 0.005, 0.01)]
    prof.append(round(float(np.median(vals)), 0))
ST = {'チェラプンジ': (91.733, 25.25, 1313), 'シロン': (91.883, 25.567, 1598), 'グワハティ': (91.75, 26.18, 55)}
st = {k: {'lon': lo, 'lat': la, 'elev_ghcn_m': e, 'elev_dem_m': round(at(lo, la))} for k, (lo, la, e) in ST.items()}
out = {'source': {'terrarium': AWS + '/terrarium/{z}/{x}/{y}.png (AWS Terrain Tiles)', 'retrieved': '2026-12-01'},
       'profile': {'lon': LON, 'lat_s': S, 'lat_n': N, 'zoom': Z, 'step_deg': STEP, 'lat': lats.tolist(), 'elev_m': prof},
       'stations': st}
json.dump(out, open(os.path.join(HERE, 'data', 'm13_q6_southasia_dem.json'), 'w'), ensure_ascii=False)
v = np.array(prof)
for a0 in np.arange(24.0, 29.0, 0.25):
    sel = (lats >= a0) & (lats < a0 + 0.25)
    print(round(a0, 2), int(v[sel].min()), int(v[sel].mean()), int(v[sel].max()))
print(st)
