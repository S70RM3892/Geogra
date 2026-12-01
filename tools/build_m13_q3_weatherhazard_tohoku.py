"""通し演習13 第3問 問2の図3（山形県付近の段彩図と2本の東西断面）を作る。
- 標高: 地理院タイル dem_png（地図はズーム10、断面はズーム11）。海は欠測（2^23）の画素。
- 地点: 気象庁の地点情報（酒田 38°54.5'N 139°50.6'E、新庄 38°45.4'N 140°18.7'E、山形 38°15.3'N 140°20.7'E）
出力: tools/data/m13_q3/tohoku_relief.png, tools/data/m13_q3/tohoku.json
使い方: python3 tools/build_m13_q3_weatherhazard_tohoku.py
"""
import os, sys, math, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gsi_tiles as g  # noqa: E402

OUT = os.path.join(HERE, 'data', 'm13_q3')
FP = '/usr/share/fonts/opentype/ipafont-mincho/ipam.ttf'
if not os.path.exists(FP):
    FP = '/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf'
F = ImageFont.truetype(FP, 76)
FS = ImageFont.truetype(FP, 48)

ST = {'酒田': (139 + 50.6 / 60, 38 + 54.5 / 60), '新庄': (140 + 18.7 / 60, 38 + 45.4 / 60), '山形': (140 + 20.7 / 60, 38 + 15.3 / 60)}
LAB = {'酒田': 'A', '新庄': 'B', '山形': 'C'}
W, S, E, N = 139.28, 38.05, 140.90, 39.12
Z = 10
# 断面の線（東西方向）。X は B（新庄）、Y は C（山形）を通る。西端は海上から始める
LINES = {'X': (ST['新庄'][1], 139.36, 140.80), 'Y': (ST['山形'][1], 139.36, 140.80)}
CLS = [(-1e9, 100, 252), (100, 300, 212), (300, 700, 168), (700, 1200, 112), (1200, 1e9, 52)]


def dem_grid(z, w, s, e, n):
    a = np.array(g.mosaic('dem_png', z, w, s, e, n).convert('RGBA')).astype(np.int64)
    x = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
    h = np.where(x < 2 ** 23, x, x - 2 ** 24) * 0.01
    return np.where((x == 2 ** 23) | (a[..., 3] == 0), np.nan, h)


def relief():
    h = dem_grid(Z, W, S, E, N)
    sea = np.isnan(h)
    img = np.full(h.shape, 255.0)
    for lo, hi, v in CLS:
        img[(~sea) & (h >= lo) & (h < hi)] = v
    # 陰影を薄く重ねる（北西から光）
    hh = np.where(sea, 0, h)
    gy, gx = np.gradient(hh)
    shade = np.clip(1 + (gx * -1 + gy * -1) / 1000, 0.88, 1.06)
    img[~sea] = np.clip(img[~sea] * shade[~sea], 0, 255)
    # 海は斜線
    yy, xx = np.mgrid[0:h.shape[0], 0:h.shape[1]]
    img[sea] = np.where(((xx + yy) % 12)[sea] < 2, 150, 255)
    # 海岸線
    edge = sea & ~np.roll(sea, 1, 0) | sea & ~np.roll(sea, 1, 1) | sea & ~np.roll(sea, -1, 0) | sea & ~np.roll(sea, -1, 1)
    img[edge] = 0
    im = Image.fromarray(img.astype(np.uint8)).convert('RGB')
    # 2倍に拡大して文字を描く
    sc = 2
    im = im.resize((im.width * sc, im.height * sc), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    px = lambda lon, lat: tuple(v * sc for v in g.to_px(lon, lat, Z, W, N))
    for k, (lat, lo0, lo1) in LINES.items():
        a, b = px(lo0, lat), px(lo1, lat)
        d.line((a, b), fill='black', width=5)
        for (x, y), t in ((a, k), (b, k + "'")):
            bb = d.textbbox((0, 0), t, font=F)
            tw = bb[2] - bb[0]
            tx = x + 4 if t == k else x - tw - 4
            d.rectangle((tx - 6, y - 96, tx + tw + 6, y - 10), fill='white', outline='black', width=2)
            d.text((tx, y - 96), t, font=F, fill='black')
    for st, (lon, lat) in ST.items():
        x, y = px(lon, lat)
        d.ellipse((x - 18, y - 18, x + 18, y + 18), fill='black', outline='white', width=4)
        t = LAB[st]
        tx, ty = x + 20, y + 8
        bb = d.textbbox((tx, ty), t, font=F)
        d.rectangle((bb[0] - 5, bb[1] - 4, bb[2] + 5, bb[3] + 4), fill='white', outline='black', width=2)
        d.text((tx, ty), t, font=F, fill='black')
    # 縮尺 20km
    mpp = 156543.03 * math.cos(math.radians((S + N) / 2)) / 2 ** Z / sc
    p20 = 20000 / mpp
    x0, y0 = im.width - p20 - 70, im.height - 34
    d.rectangle((x0 - 20, y0 - 66, x0 + p20 + 50, y0 + 18), fill='white', outline='black', width=2)
    d.line((x0, y0, x0 + p20, y0), fill='black', width=5)
    for xx in (x0, x0 + p20):
        d.line((xx, y0 - 10, xx, y0 + 6), fill='black', width=3)
    d.text((x0 - 6, y0 - 62), '0', font=FS, fill='black')
    d.text((x0 + p20 - 60, y0 - 62), '20km', font=FS, fill='black')
    # 方位
    xn, yn = im.width - 50, 18
    d.rectangle((xn - 30, yn - 6, xn + 30, yn + 92), fill='white', outline='black', width=2)
    d.polygon([(xn, yn), (xn - 16, yn + 42), (xn + 16, yn + 42)], fill='black')
    d.text((xn - 14, yn + 42), 'N', font=FS, fill='black')
    # 凡例
    items = [('1200m以上', 52), ('700〜1200m', 112), ('300〜700m', 168), ('100〜300m', 214), ('100m未満', 246)]
    lx, ly = 16, 16
    d.rectangle((lx, ly, lx + 400, ly + (len(items) + 1) * 64 + 24), fill='white', outline='black', width=2)
    for i, (t, v) in enumerate(items):
        yy = ly + 16 + i * 64
        d.rectangle((lx + 14, yy, lx + 94, yy + 48), fill=(v,) * 3, outline='black', width=2)
        d.text((lx + 108, yy), t, font=FS, fill='black')
    yy = ly + 16 + len(items) * 64
    patch = np.where(((np.mgrid[0:49, 0:81][0] + np.mgrid[0:49, 0:81][1]) % 12) < 2, 150, 255).astype(np.uint8)
    im.paste(Image.fromarray(patch).convert('RGB'), (lx + 14, yy))
    d.rectangle((lx + 14, yy, lx + 94, yy + 48), outline='black', width=2)
    d.text((lx + 108, yy), '海', font=FS, fill='black')
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline='black', width=3)
    im = im.resize((im.width // 2, im.height // 2), Image.LANCZOS).convert('L')
    im.save(os.path.join(OUT, 'tohoku_relief.png'), optimize=True)
    # ページに埋め込む版（幅900px、JPEG）
    im.resize((900, round(im.height * 900 / im.width)), Image.LANCZOS).save(os.path.join(OUT, 'tohoku_relief_web.jpg'), quality=85)
    return im.size


def profiles():
    z = 11
    h = dem_grid(z, W, S, E, N)
    out = {}
    R = 6371.0
    for k, (lat, lo0, lo1) in LINES.items():
        kmdeg = math.pi / 180 * R * math.cos(math.radians(lat))
        L = (lo1 - lo0) * kmdeg
        n = int(L / 0.2)
        pts = []
        for i in range(n + 1):
            lon = lo0 + (lo1 - lo0) * i / n
            x, y = g.to_px(lon, lat, z, W, N)
            v = h[int(y), int(x)]
            pts.append([round(L * i / n, 2), None if np.isnan(v) else round(float(v), 1)])
        st = [s for s in ST if abs(ST[s][1] - lat) < 1e-6]
        out[k] = {'lat': lat, 'lon0': lo0, 'lon1': lo1, 'km': round(L, 2), 'profile': pts,
                  'stations': {LAB[s]: round((ST[s][0] - lo0) * kmdeg, 2) for s in st}}
        land = [p for p in pts if p[1] is not None]
        coast = land[0][0]
        for s in st:
            sx = (ST[s][0] - lo0) * kmdeg
            west = [p[1] for p in land if p[0] < sx]
            out[k]['max_west_of_' + LAB[s]] = max(west)
            out[k]['coast_km'] = coast
        out[k]['max'] = max(p[1] for p in land)
    return out


if __name__ == '__main__':
    size = relief()
    pr = profiles()
    info = {'stations': {LAB[k]: {'name': k, 'lon': round(v[0], 4), 'lat': round(v[1], 4)} for k, v in ST.items()},
            'station_elev_m_jma': {'A': 3.1, 'B': 105.1, 'C': 152.5}, 'map_size': size, 'lines': pr}
    json.dump(info, open(os.path.join(OUT, 'tohoku.json'), 'w'), ensure_ascii=False, indent=1)
    for k, v in pr.items():
        print(k, {kk: vv for kk, vv in v.items() if kk != 'profile'})
    print('size', size)
