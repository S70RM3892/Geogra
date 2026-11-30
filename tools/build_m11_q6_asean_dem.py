"""通し演習11 第6問（東南アジア）の標高データを作る。
標高: AWS Terrain Tiles (terrarium; SRTM・GMTED などの合成)。標高＝R×256＋G＋B/256−32768。
国境: Natural Earth 1:10m（world-atlas countries-10m.json を build_m11_q6_asean_geo.mjs で GeoJSON にしたもの）。
出力: tools/data/m11_q6_asean_dem.json（国ごとの標高帯別の面積割合）
gsi_tiles.py は読むだけ（mosaic / deg2num を使う）。
"""
import os, sys, json, math
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gsi_tiles as g

AWS = 'https://elevation-tiles-prod.s3.amazonaws.com'
Z = 8
W_, S_, E_, N_ = 92.0, -11.5, 141.5, 28.6
GJ = json.load(open(os.path.join(HERE, 'data', 'm11_q6', 'asean_countries_10m.geojson')))

a = np.array(g.mosaic('terrarium', Z, W_, S_, E_, N_, base=AWS)).astype(np.float64)
h = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
H, Wd = h.shape
print('mosaic', Wd, H)
# 画素の緯度（Webメルカトル）と面積の重み（cos^2(lat)）
x0, y0 = g.deg2num(W_, N_, Z)
ys = y0 + (np.arange(H) + 0.5) / 256
lat = np.degrees(np.arctan(np.sinh(np.pi * (1 - 2 * ys / 2 ** Z))))
wgt = (np.cos(np.radians(lat)) ** 2)[:, None] * np.ones((1, Wd))

def px(lon, la):
    x, y = g.to_px(lon, la, Z, W_, N_)
    return (x, y)

BANDS = [(-1e9, 5), (5, 100), (100, 200), (200, 500), (500, 1000), (1000, 1e9)]
OUT = {'source': {'terrarium': AWS + '/terrarium/{z}/{x}/{y}.png (AWS Terrain Tiles)', 'zoom': Z,
                  'borders': 'Natural Earth 1:10m via world-atlas@2 countries-10m.json', 'retrieved': '2026-11-30',
                  'method': 'z8（赤道で約600m/画素）の標高を国境の多角形で切り出し、画素の面積（cos²緯度に比例）で重みをつけて標高帯別の面積割合を求めた。海面下の値は0m未満として最下位の帯に含めた。'},
       'bands_m': [[lo, hi] for lo, hi in BANDS], 'countries': {}}
for ft in GJ['features']:
    iso = ft['properties']['iso']
    mask = Image.new('L', (Wd, H), 0)
    d = ImageDraw.Draw(mask)
    gm = ft['geometry']
    polys = gm['coordinates'] if gm['type'] == 'MultiPolygon' else [gm['coordinates']]
    for poly in polys:
        d.polygon([px(*c[:2]) for c in poly[0]], fill=1)
        for hole in poly[1:]:
            d.polygon([px(*c[:2]) for c in hole], fill=0)
    m = np.array(mask).astype(bool)
    hh, ww = h[m], wgt[m]
    tot = ww.sum()
    shares = [float(ww[(hh >= lo) & (hh < hi)].sum() / tot * 100) for lo, hi in BANDS]
    mean = float((hh.clip(min=0) * ww).sum() / tot)
    OUT['countries'][iso] = {'shares': [round(s, 2) for s in shares], 'mean_m': round(mean, 1), 'npx': int(m.sum()),
                             'lt100': round(shares[0] + shares[1], 2), 'ge1000': round(shares[-1], 2), 'ge500': round(shares[-1] + shares[-2], 2)}
    print(iso, m.sum(), [round(s, 1) for s in shares], 'mean', round(mean))
json.dump(OUT, open(os.path.join(HERE, 'data', 'm11_q6_asean_dem.json'), 'w'), ensure_ascii=False, indent=1)
