"""通し演習11 第6問 問5 の図6（タイの標高段彩図）を作る。
標高: AWS Terrain Tiles (terrarium, z8, 赤道で約600m/画素)。標高＝R×256＋G＋B/256−32768。
国境・海岸線: Natural Earth 1:10m（tools/data/m11_q6/asean_countries_10m.geojson、build_m11_q6_asean_geo.mjs で作成）。
タイ国内だけを標高帯で塗り分け、周りの国は斜線（標高は示さない。問1の答えが漏れないように）、海は白。
出力: tools/data/m11_q6/thai_relief.png（画像）と tools/data/m11_q6/thai_relief.json（範囲・画素数・確かめの値）
gsi_tiles.py は読むだけ（mosaic / deg2num / to_px を使う）。
"""
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gsi_tiles as g

AWS = 'https://elevation-tiles-prod.s3.amazonaws.com'
Z = 8
W_, S_, E_, N_ = 97.0, 5.4, 106.0, 20.8
GJ = json.load(open(os.path.join(HERE, 'data', 'm11_q6', 'asean_countries_10m.geojson')))
OUTW = 680  # 出力画像の幅（ページでは半分の大きさで表示）

a = np.array(g.mosaic('terrarium', Z, W_, S_, E_, N_, base=AWS)).astype(np.float64)
h = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
H, Wd = h.shape


def px(lon, la):
    return g.to_px(lon, la, Z, W_, N_)


def mask_of(iso, scale=1.0):
    w, hh = int(round(Wd * scale)), int(round(H * scale))
    m = Image.new('L', (w, hh), 0)
    d = ImageDraw.Draw(m)
    for ft in GJ['features']:
        if iso != '*' and ft['properties']['iso'] != iso:
            continue
        gm = ft['geometry']
        polys = gm['coordinates'] if gm['type'] == 'MultiPolygon' else [gm['coordinates']]
        for poly in polys:
            d.polygon([tuple(v * scale for v in px(*c[:2])) for c in poly[0]], fill=1)
            for hole in poly[1:]:
                d.polygon([tuple(v * scale for v in px(*c[:2])) for c in hole], fill=0)
    return np.array(m).astype(bool)


tha = mask_of('THA')
land = mask_of('*')
BANDS = [(-1e9, 5), (5, 100), (100, 200), (200, 500), (500, 1e9)]
GRAY = [0, 236, 200, 150, 95]  # 5m未満は黒、標高が上がるほど濃い灰色
cls = np.zeros(h.shape, dtype=np.uint8)
for i, (lo, hi) in enumerate(BANDS):
    cls[(h >= lo) & (h < hi)] = i
img = np.full(h.shape, 255, dtype=np.uint8)
for i, gv in enumerate(GRAY):
    img[tha & (cls == i)] = gv
# 周りの国: 白地に斜線、海: 白
yy, xx = np.mgrid[0:H, 0:Wd]
hatch = ((xx + yy) % 14) < 2
img[land & ~tha] = 255
img[land & ~tha & hatch] = 170
img[~land] = 255
big = Image.fromarray(img, 'L')
scale = OUTW / Wd
out = big.resize((OUTW, int(round(H * scale))), Image.LANCZOS)
# 国境・海岸線を描く
d = ImageDraw.Draw(out)
for ft in GJ['features']:
    gm = ft['geometry']
    polys = gm['coordinates'] if gm['type'] == 'MultiPolygon' else [gm['coordinates']]
    for poly in polys:
        for ring in poly:
            pts = [tuple(v * scale for v in px(*c[:2])) for c in ring]
            if len(pts) > 2:
                d.line(pts + [pts[0]], fill=0, width=2 if ft['properties']['iso'] == 'THA' else 1)
os.makedirs(os.path.join(HERE, 'data', 'm11_q6'), exist_ok=True)
out.save(os.path.join(HERE, 'data', 'm11_q6', 'thai_relief.png'), optimize=True)

# 確かめの値
wgt = None
lat = np.degrees(np.arctan(np.sinh(np.pi * (1 - 2 * (g.deg2num(W_, N_, Z)[1] + (np.arange(H) + 0.5) / 256) / 2 ** Z))))
wgt = (np.cos(np.radians(lat)) ** 2)[:, None] * np.ones((1, Wd))
tot = wgt[tha].sum()
shares = [round(float(wgt[tha & (cls == i)].sum() / tot * 100), 2) for i in range(len(BANDS))]
pts = {'バンコク': (100.50, 13.75), 'アユタヤ': (100.57, 14.35), 'サムットプラカーン': (100.60, 13.60), 'ナコンサワン': (100.12, 15.70),
       'コンケン': (102.83, 16.43), 'ナコーンラーチャシーマー': (102.10, 14.97), 'ウボンラーチャターニー': (104.85, 15.24), 'ノーンカーイ': (102.74, 17.88),
       'チェンマイ': (98.98, 18.79), 'ハートヤイ': (100.47, 7.01)}
samp = {}
for k, (lo, la) in pts.items():
    x, y = px(lo, la)
    win = h[int(y) - 2:int(y) + 3, int(x) - 2:int(x) + 3]
    samp[k] = {'center_m': round(float(h[int(y), int(x)]), 1), 'median_5x5_m': round(float(np.median(win)), 1)}
# 標高5m未満の土地のうち、北緯13〜15度・東経99.5〜101.5度（チャオプラヤ川の下流）にある割合
lo5 = tha & (cls == 0)
latg = lat[:, None] * np.ones((1, Wd))
long_ = W_ + (np.arange(Wd)[None, :] + 0.5) / Wd * (E_ - W_) * np.ones((H, 1))
delta = (latg > 13.0) & (latg < 15.0) & (long_ > 99.5) & (long_ < 101.5)
ne = (latg > 14.0) & (long_ > 101.5)  # 東北部（コラート高原）のおおよその範囲
info = {'source': {'terrarium': AWS + '/terrarium/{z}/{x}/{y}.png', 'zoom': Z, 'borders': 'Natural Earth 1:10m (world-atlas@2)', 'retrieved': '2026-11-30'},
        'extent': [W_, S_, E_, N_], 'image_px': list(out.size), 'native_px': [Wd, H],
        'bands_m': [[lo, hi] for lo, hi in BANDS], 'gray': GRAY, 'tha_shares': shares,
        'lt5_share_in_lower_chao_phraya_box': round(float(wgt[lo5 & delta].sum() / wgt[lo5].sum() * 100), 1),
        'lt5_share_in_northeast_box': round(float(wgt[lo5 & ne].sum() / wgt[lo5].sum() * 100), 2),
        'northeast_box_shares': [round(float(wgt[tha & ne & (cls == i)].sum() / wgt[tha & ne].sum() * 100), 2) for i in range(len(BANDS))],
        'samples': samp}
json.dump(info, open(os.path.join(HERE, 'data', 'm11_q6', 'thai_relief.json'), 'w'), ensure_ascii=False, indent=1)
print(json.dumps(info, ensure_ascii=False, indent=1))
