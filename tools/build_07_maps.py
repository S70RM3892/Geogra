"""通し演習2の地図画像と断面データを作る"""
import os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps
import gsi_tiles as g

OUT = os.path.join(os.path.dirname(__file__), '..', 'practice', '07_tsushi_2')
F = ImageFont.truetype('/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf', 22)
FS = ImageFont.truetype('/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf', 18)
FL = ImageFont.truetype('/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf', 30)

def lab(d, x, y, t, f=F):
    bb = d.textbbox((x, y), t, font=f)
    d.rectangle((bb[0] - 4, bb[1] - 3, bb[2] + 4, bb[3] + 3), fill='white', outline='black', width=2)
    d.text((x, y), t, font=f, fill='black')

def scalebar(d, x, y, px, text):
    d.rectangle((x - 8, y - 28, x + px + 46, y + 12), fill='white')
    d.line((x, y, x + px, y), fill='black', width=4)
    for xx in (x, x + px):
        d.line((xx, y - 9, xx, y + 5), fill='black', width=3)
    d.text((x, y - 28), '0', font=FS, fill='black')
    d.text((x + px - 12, y - 28), text, font=FS, fill='black')

def dem_h(img):
    a = np.array(img.convert('RGBA')).astype(np.int64)
    x = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
    h = np.where(x < 2 ** 23, x, x - 2 ** 24) * 0.01
    na = (x == 2 ** 23) | (a[..., 3] == 0)
    return np.where(na, np.nan, h), na

# ---- 新潟平野 ----
h, na = dem_h(g.mosaic('dem_png', 12, 138.85, 37.72, 139.30, 38.00))
cls = np.full(h.shape, 255, np.uint8)
cls[h < 0] = 55; cls[(h >= 0) & (h < 5)] = 150; cls[(h >= 5) & (h < 20)] = 205; cls[h >= 20] = 240; cls[na] = 255
img = Image.fromarray(cls).convert('RGB')
win = h[380:520, 700:900]
iy, ix = np.unravel_index(np.nanargmax(np.where((win >= 5) & (win < 20), win, -1)), win.shape)
P = (700 + ix, 380 + iy)
Q = (760, 600)
print('P', P, h[P[1], P[0]], 'Q', Q, h[Q[1], Q[0]])
X0, Y0, X1, Y1 = 520, 260, 960, 640
sc = 0.5
img = img.resize((int(img.width * sc), int(img.height * sc)), Image.NEAREST)
d = ImageDraw.Draw(img)
d.line((X0 * sc, Y0 * sc, X1 * sc, Y1 * sc), fill='black', width=3)
lab(d, X0 * sc - 30, Y0 * sc - 30, 'X'); lab(d, X1 * sc + 6, Y1 * sc - 6, 'Y')
for (px, py, t) in [(P[0] * sc, P[1] * sc, 'P'), (Q[0] * sc, Q[1] * sc, 'Q')]:
    d.ellipse((px - 7, py - 7, px + 7, py + 7), fill='white', outline='black', width=3)
    lab(d, px + 10, py - 34, t)
lab(d, 60, 60, '日本海')
lx, ly = img.width - 180, img.height - 170
d.rectangle((lx - 8, ly - 6, lx + 165, ly + 150), fill='white', outline='black', width=2)
for i, (c, t) in enumerate([(55, '0m未満'), (150, '0〜5m'), (205, '5〜20m'), (240, '20m以上')]):
    d.rectangle((lx, ly + 4 + i * 36, lx + 30, ly + 28 + i * 36), fill=(c, c, c), outline='black')
    d.text((lx + 40, ly + 5 + i * 36), t, font=FS, fill='black')
mpp = 156543.03 * np.cos(np.radians(37.86)) / 2 ** 12 / sc
scalebar(d, 24, img.height - 22, int(5000 / mpp), '5km')
d.rectangle((0, 0, img.width - 1, img.height - 1), outline='black', width=2)
img.save(os.path.join(OUT, 'fig_niigata.png'))
xs = np.linspace(X0, X1, 50); ys = np.linspace(Y0, Y1, 50)
true = [round(float(np.nanmean(h[int(y) - 2:int(y) + 3, int(x) - 2:int(x) + 3])), 2) for x, y in zip(xs, ys)]
true = [true[1]] + true[1:] if np.isnan(true[0]) else true
km = float(np.hypot(X1 - X0, Y1 - Y0) * mpp * sc / 1000)
nodune = [min(v, 3.0) if i < 6 else v for i, v in enumerate(true)]
json.dump({'km': round(km, 1), 'true': true, 'rev': true[::-1], 'nodune': nodune, 'x3': [v * 3 for v in true]},
          open(os.path.join(OUT, 'profiles.json'), 'w'))
print('line km', km)

# ---- 地形4種の陰影起伏図 ----
panels = [('ア', (139.05, 36.645)), ('イ', (138.715, 35.648)), ('ウ', (131.31, 34.245)), ('エ', (132.45, 34.385))]
tiles = []
for t, (lon, lat) in panels:
    dd = 0.035
    im = ImageOps.grayscale(g.mosaic('hillshademap', 14, lon - dd, lat - dd * 0.8, lon + dd, lat + dd * 0.8).convert('RGB')).resize((330, 330))
    im = im.convert('RGB'); dr = ImageDraw.Draw(im)
    lab(dr, 10, 10, t, FL)
    mpp3 = 156543.03 * np.cos(np.radians(lat)) / 2 ** 14 * (816 / 330)
    scalebar(dr, 16, 316, int(1000 / mpp3), '1km')
    dr.rectangle((0, 0, 329, 329), outline='black', width=2)
    tiles.append(im)
canvas = Image.new('RGB', (680, 680), 'white')
for i, im in enumerate(tiles):
    canvas.paste(im, ((i % 2) * 350, (i // 2) * 350))
canvas.save(os.path.join(OUT, 'fig_landforms.png'))

# ---- 広島市の土石流警戒区域 ----
w, s, e, n = 132.44, 34.455, 132.50, 34.495
std = ImageOps.grayscale(g.mosaic('std', 15, w, s, e, n).convert('RGB'))
std = Image.eval(std, lambda v: 135 + v * 120 // 255).convert('RGB')
hz = g.mosaic('05_dosekiryukeikaikuiki', 15, w, s, e, n, base='https://disaportaldata.gsi.go.jp/raster').convert('RGBA')
sp, hp = std.load(), hz.load()
for yy in range(std.height):
    for xx in range(std.width):
        r, gg, b, a = hp[xx, yy]
        if a > 60:
            o = sp[xx, yy]
            f = 70 if r > 150 and gg < 80 else 105
            sp[xx, yy] = tuple((f * 2 + o[i]) // 3 for i in range(3))
sc2 = 2 / 3
std = std.resize((int(std.width * sc2), int(std.height * sc2)), Image.LANCZOS)
d = ImageDraw.Draw(std)
for (px, py, t) in [(700, 300, 'Q'), (760, 520, 'P')]:
    d.ellipse((px - 7, py - 7, px + 7, py + 7), fill='white', outline='black', width=3)
    lab(d, px + 10, py - 34, t)
lx, ly = 14, 14
d.rectangle((lx - 6, ly - 6, lx + 310, ly + 40), fill='white', outline='black', width=2)
d.rectangle((lx, ly + 4, lx + 30, ly + 28), fill=(105, 105, 105), outline='black')
d.text((lx + 40, ly + 5), '土石流の土砂災害警戒区域', font=FS, fill='black')
mpp4 = 156543.03 * np.cos(np.radians(34.47)) / 2 ** 15 / sc2
scalebar(d, 24, std.height - 22, int(500 / mpp4), '500m')
d.rectangle((0, 0, std.width - 1, std.height - 1), outline='black', width=2)
std.save(os.path.join(OUT, 'fig_hiroshima.png'))
print('done')
