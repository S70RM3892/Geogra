"""通し演習12 第6問（中国の地誌）の標高データを作る。
標高: AWS Terrain Tiles (terrarium; SRTM・GMTED などの合成)。標高＝R×256＋G＋B/256−32768。
省の境界: Natural Earth 1:10m admin-1（tools/data/m12_q6/china_provinces_ne10m.geojson）。
出力: tools/data/m12_q6_china_dem.json
  - profiles: 3本の東西断面（緯度一定の線上の標高、z8 ≒ 中国付近で約500m/画素）
  - bands: 自治区ごとの標高帯別の面積割合（z7、画素の面積で重みづけ）
gsi_tiles.py は読むだけ（mosaic / deg2num / to_px を使う）。
"""
import os, sys, json, math
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gsi_tiles as g

AWS = 'https://elevation-tiles-prod.s3.amazonaws.com'
OUT = {'source': {'terrarium': AWS + '/terrarium/{z}/{x}/{y}.png (AWS Terrain Tiles)',
                  'borders': 'Natural Earth 1:10m admin-1 (github.com/nvkelso/natural-earth-vector)', 'retrieved': '2026-12-01'}}

def elev(img):
    a = np.array(img).astype(np.float64)
    return a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768

# ---- 断面 ----
LINES = {'P': (40.0, 76.0, 119.5), 'Q': (34.0, 104.0, 120.0), 'R': (27.0, 99.0, 120.2)}
ZP = 8
OUT['profiles'] = {'zoom': ZP, 'step_deg': 0.02, 'lines': {}}
for k, (lat, w, e) in LINES.items():
    h = elev(g.mosaic('terrarium', ZP, w - 0.1, lat - 0.1, e + 0.1, lat + 0.1, base=AWS))
    lons = np.round(np.arange(w, e + 1e-9, 0.02), 3)
    vals = []
    for lon in lons:
        x, y = g.to_px(lon, lat, ZP, w - 0.1, lat + 0.1)
        vals.append(round(float(h[int(y), int(x)]), 0))
    OUT['profiles']['lines'][k] = {'lat': lat, 'lon_w': w, 'lon_e': e, 'lon': lons.tolist(), 'elev_m': vals}
    v = np.array(vals)
    print(k, lat, w, e, 'n', len(v), 'max', v.max(), 'min', v.min(), 'mean', round(v.mean()))
    for a in range(int(w), int(e) + 1, 2):
        sel = (lons >= a) & (lons < a + 2)
        if sel.any():
            print('   ', a, int(v[sel].mean()), int(v[sel].max()))

# ---- 標高帯別の面積割合 ----
GJ = json.load(open(os.path.join(HERE, 'data', 'm12_q6', 'china_provinces_ne10m.geojson')))
Z = 7
W_, S_, E_, N_ = 73.0, 20.5, 127.0, 53.6
h = elev(g.mosaic('terrarium', Z, W_, S_, E_, N_, base=AWS))
H, Wd = h.shape
x0, y0 = g.deg2num(W_, N_, Z)
ys = y0 + (np.arange(H) + 0.5) / 256
lat = np.degrees(np.arctan(np.sinh(np.pi * (1 - 2 * ys / 2 ** Z))))
wgt = (np.cos(np.radians(lat)) ** 2)[:, None] * np.ones((1, Wd))
BANDS = [(-1e9, 500), (500, 1000), (1000, 2000), (2000, 3000), (3000, 4000), (4000, 1e9)]
OUT['bands'] = {'zoom': Z, 'bands_m': [[lo, hi] for lo, hi in BANDS], 'regions': {},
                'method': 'z7（中国付近で約1km/画素）の標高を省・自治区の多角形で切り出し、画素の面積（cos²緯度に比例）で重みをつけて標高帯別の面積割合を求めた。'}
for ft in GJ['features']:
    iso = ft['properties']['iso']
    if iso not in ('CN-XJ', 'CN-XZ', 'CN-NM', 'CN-QH', 'CN-GX', 'CN-NX', 'CN-YN', 'CN-GS', 'CN-SC'):
        continue
    mask = Image.new('L', (Wd, H), 0)
    d = ImageDraw.Draw(mask)
    gm = ft['geometry']
    polys = gm['coordinates'] if gm['type'] == 'MultiPolygon' else [gm['coordinates']]
    for poly in polys:
        d.polygon([g.to_px(c[0], c[1], Z, W_, N_) for c in poly[0]], fill=1)
        for hole in poly[1:]:
            d.polygon([g.to_px(c[0], c[1], Z, W_, N_) for c in hole], fill=0)
    m = np.array(mask).astype(bool)
    hh, ww = h[m], wgt[m]
    tot = ww.sum()
    shares = [round(float(ww[(hh >= lo) & (hh < hi)].sum() / tot * 100), 2) for lo, hi in BANDS]
    mean = round(float((hh.clip(min=0) * ww).sum() / tot), 1)
    OUT['bands']['regions'][iso] = {'name': ft['properties']['name'], 'shares': shares, 'mean_m': mean, 'npx': int(m.sum()),
                                    'min_m': round(float(hh.min()), 0), 'max_m': round(float(hh.max()), 0)}
    print(iso, ft['properties']['name'], m.sum(), shares, 'mean', mean, 'min', hh.min(), 'max', hh.max())
json.dump(OUT, open(os.path.join(HERE, 'data', 'm12_q6_china_dem.json'), 'w'), ensure_ascii=False)
