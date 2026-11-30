"""演習08 第2問（浦安）の図を作る"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps
import gsi_tiles as g

OUT = os.path.join(os.path.dirname(__file__), '..', 'practice', '08_dai2mon_urayasu')
F = ImageFont.truetype('/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf', 24)
FS = ImageFont.truetype('/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf', 18)
W, S, E, N = 139.875, 35.625, 139.935, 35.665
SC = 0.6

def lab(d, x, y, t, f=F):
    bb = d.textbbox((x, y), t, font=f)
    d.rectangle((bb[0] - 4, bb[1] - 3, bb[2] + 4, bb[3] + 3), fill='white', outline='black', width=2)
    d.text((x, y), t, font=f, fill='black')

def scalebar(d, x, y, px, text):
    d.rectangle((x - 8, y - 28, x + px + 50, y + 12), fill='white')
    d.line((x, y, x + px, y), fill='black', width=4)
    for xx in (x, x + px):
        d.line((xx, y - 9, xx, y + 5), fill='black', width=3)
    d.text((x, y - 28), '0', font=FS, fill='black')
    d.text((x + px - 12, y - 28), text, font=FS, fill='black')

MPP = 156543.03 * np.cos(np.radians(35.645)) / 2 ** 15 / SC
PTS1 = {'A': (300, 130), 'B': (480, 227), 'C': (440, 400)}  # 縮小後の座標

def finish(im, pts, title=None):
    d = ImageDraw.Draw(im)
    for t, (x, y) in pts.items():
        d.ellipse((x - 7, y - 7, x + 7, y + 7), fill='white', outline='black', width=3)
        lab(d, x + 10, y - 34, t)
    if title:
        lab(d, 12, 12, title)
    scalebar(d, 24, im.height - 22, int(500 / MPP), '500m')
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline='black', width=2)
    return im

def get(layer):
    m = g.mosaic(layer, 15, W, S, E, N).convert('RGB')
    return m.resize((int(m.width * SC), int(m.height * SC)), Image.LANCZOS)

old = ImageOps.grayscale(get('ort_old10')).convert('RGB')
mid = ImageOps.grayscale(get('gazo1')).convert('RGB')
now = ImageOps.grayscale(get('std')).convert('RGB')
finish(old, PTS1, '1960年代').save(os.path.join(OUT, 'fig_1960s.png'))
finish(mid, PTS1, '1970年代後半').save(os.path.join(OUT, 'fig_1970s.png'))
finish(now, PTS1, '現在').save(os.path.join(OUT, 'fig_now.png'))

# 高潮の浸水想定（3階級）と標高
std = ImageOps.grayscale(g.mosaic('std', 15, W, S, E, N).convert('RGB'))
std = Image.eval(std, lambda v: 150 + v * 105 // 255).convert('RGB')
hz = g.mosaic('03_hightide_l2_shinsuishin_data', 15, W, S, E, N, base='https://disaportaldata.gsi.go.jp/raster').convert('RGBA')
classes = [((247, 245, 169), 0), ((255, 216, 192), 1), ((255, 183, 183), 2), ((255, 145, 145), 2), ((242, 133, 201), 2), ((220, 122, 220), 2)]
fills = [(220, 220, 220), (150, 150, 150), (70, 70, 70)]
sp, hp = std.load(), hz.load()
for yy in range(std.height):
    for xx in range(std.width):
        r, gg, b, a = hp[xx, yy]
        if a < 60:
            continue
        best = min(classes, key=lambda c: (c[0][0] - r) ** 2 + (c[0][1] - gg) ** 2 + (c[0][2] - b) ** 2)
        f = fills[best[1]]; o = sp[xx, yy]
        sp[xx, yy] = tuple((f[i] * 3 + o[i]) // 4 for i in range(3))
std = std.resize((int(std.width * SC), int(std.height * SC)), Image.LANCZOS)
PTS2 = {'P': (250, 160), 'Q': (640, 330)}
d = ImageDraw.Draw(std)
lx, ly = std.width - 210, std.height - 160
d.rectangle((lx - 8, ly - 6, std.width - 10, ly + 118), fill='white', outline='black', width=2)
for i, t in enumerate(['0.5m未満', '0.5〜3m', '3m以上']):
    d.rectangle((lx, ly + 4 + i * 36, lx + 30, ly + 28 + i * 36), fill=fills[i], outline='black')
    d.text((lx + 40, ly + 5 + i * 36), t, font=FS, fill='black')
finish(std, PTS2).save(os.path.join(OUT, 'fig_hightide.png'))

dem = g.mosaic('dem5a_png', 15, W, S, E, N).convert('RGBA')
a = np.array(dem).astype(np.int64); x = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
h = np.where(x < 2 ** 23, x, x - 2 ** 24) * 0.01
h = np.where((x == 2 ** 23) | (a[..., 3] == 0), np.nan, h)
for t, (px, py) in PTS2.items():
    X, Y = int(px / SC), int(py / SC)
    print(t, 'elev', round(float(np.nanmean(h[Y - 4:Y + 5, X - 4:X + 5])), 2))
print('mpp', MPP)
