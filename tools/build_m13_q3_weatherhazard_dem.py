"""通し演習13 第3問 問5 図8: 国ごとの標高別の土地面積の割合。
標高: AWS Terrain Tiles（terrarium、SRTM・GMTEDなどの合成）。標高＝R×256＋G＋B/256−32768。
国の範囲: Natural Earth 10m（world-atlas、tools/build_m13_q3_weatherhazard_geo.mjs が書き出す）。
方法: ズーム7（約1km/画素）のタイルをつなぎ、国のポリゴン内の画素を、面積の重み（cos 緯度）をつけて標高の区分ごとに数える。
出力: tools/data/m13_q3/hypso.json
"""
import os, sys, json, math
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gsi_tiles as g  # noqa: E402

AWS = 'https://elevation-tiles-prod.s3.amazonaws.com'
Z = 7
BBOX = {'JPN': (122.8, 24.0, 146.0, 45.6), 'NLD': (3.2, 50.7, 7.3, 53.6), 'VNM': (102.1, 8.4, 109.6, 23.4),
        'BGD': (88.0, 20.6, 92.7, 26.7), 'EGY': (24.6, 21.7, 37.0, 31.7)}
CLS = [(-1e9, 50), (50, 200), (200, 500), (500, 1e9)]
gj = json.load(open(os.path.join(HERE, 'data', 'm13_q3', 'countries5.geojson')))
out = {'source': {'dem': AWS + '/terrarium/{z}/{x}/{y}.png', 'zoom': Z, 'borders': 'Natural Earth 10m (world-atlas countries-10m)',
                  'retrieved': '2026-12-01'}, 'classes_m': ['<50', '50-200', '200-500', '>=500'], 'countries': {}}
for f in gj['features']:
    iso = f['properties']['iso3']
    w, s, e, n = BBOX[iso]
    a = np.array(g.mosaic('terrarium', Z, w, s, e, n, base=AWS)).astype(np.float64)
    h = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    H, W = h.shape
    mask = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(mask)
    for poly in f['geometry']['coordinates']:
        for k, ring in enumerate(poly):
            pts = [g.to_px(lo, la, Z, w, n) for lo, la in ring if w - 1 <= lo <= e + 1 and s - 1 <= la <= n + 1]
            if len(pts) >= 3:
                d.polygon(pts, fill=255 if k == 0 else 0)
    m = np.array(mask) > 0
    ys = np.arange(H)
    # 各行の緯度 → メルカトル画素の面積の重み cos^2(lat)
    n_px = 2 ** Z * 256
    y0 = g.deg2num(w, n, Z)[1] * 256
    lat = np.degrees(np.arctan(np.sinh(np.pi * (1 - 2 * (y0 + ys + 0.5) / n_px))))
    wt = (np.cos(np.radians(lat)) ** 2)[:, None] * np.ones((1, W))
    tot = (wt * m).sum()
    shares = []
    for lo, hi in CLS:
        sel = m & (h >= lo) & (h < hi)
        shares.append(round(float((wt * sel).sum() / tot * 100), 1))
    below5 = round(float((wt * (m & (h <= 5))).sum() / tot * 100), 1)
    mean = round(float((wt * m * h).sum() / tot), 0)
    out['countries'][iso] = {'shares_pct': shares, 'mean_elev_m': mean, 'check_le5m_pct': below5, 'pixels': int(m.sum())}
    print(iso, shares, 'mean', mean, '<=5m', below5, 'px', int(m.sum()))
json.dump(out, open(os.path.join(HERE, 'data', 'm13_q3', 'hypso.json'), 'w'), ensure_ascii=False, indent=1)
