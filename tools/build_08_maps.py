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
PTS1 = {'A': (300, 130), 'B': (480, 227), 'C': (440, 400), 'D': (690, 525)}  # 縮小後の座標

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

# 標高の段彩図と、浸水想定図3案（1つは実際の想定、2つは作り物）
dem = g.mosaic('dem5a_png', 15, W, S, E, N).convert('RGBA')
a = np.array(dem).astype(np.int64); x = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
h = np.where(x < 2 ** 23, x, x - 2 ** 24) * 0.01
nodata = (x == 2 ** 23) | (a[..., 3] == 0)
h = np.where(nodata, np.nan, h)
water = nodata | (h < -1)
Hh, Ww = h.shape
def render(cls_img, fills, labels, title):
    im = Image.fromarray(cls_img).convert('RGB')
    im = im.resize((int(Ww * SC), int(Hh * SC)), Image.NEAREST)
    d = ImageDraw.Draw(im)
    lx, ly = im.width - 200, im.height - 40 * len(labels) - 30
    d.rectangle((lx - 8, ly - 6, im.width - 10, ly + 40 * len(labels) - 4), fill='white', outline='black', width=2)
    for i, (f, t) in enumerate(zip(fills, labels)):
        d.rectangle((lx, ly + 4 + i * 36, lx + 30, ly + 28 + i * 36), fill=(f, f, f), outline='black')
        d.text((lx + 40, ly + 5 + i * 36), t, font=FS, fill='black')
    if title:
        lab(d, 12, 12, title)
    scalebar(d, 24, im.height - 22, int(500 / MPP), '500m')
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline='black', width=2)
    return im
# 段彩図
c = np.full(h.shape, 255, np.uint8)
c[(h < 1)] = 60; c[(h >= 1) & (h < 2)] = 120; c[(h >= 2) & (h < 3)] = 180; c[h >= 3] = 230; c[water] = 255
render(c, [60, 120, 180, 230], ['1m未満', '1〜2m', '2〜3m', '3m以上'], None).save(os.path.join(OUT, 'fig_elev.png'))
# 実際の高潮浸水想定
hz = np.array(g.mosaic('03_hightide_l2_shinsuishin_data', 15, W, S, E, N, base='https://disaportaldata.gsi.go.jp/raster').convert('RGBA')).astype(int)
cols = [((247, 245, 169), 0), ((255, 216, 192), 1), ((255, 183, 183), 2), ((255, 145, 145), 2), ((242, 133, 201), 2), ((220, 122, 220), 2)]
real = np.full(h.shape, -1, int)
for yy in range(Hh):
    for xx in range(Ww):
        r, gg, b, al = hz[yy, xx]
        if al > 60:
            real[yy, xx] = min(cols, key=lambda cc: (cc[0][0] - r) ** 2 + (cc[0][1] - gg) ** 2 + (cc[0][2] - b) ** 2)[1]
land = ~water
yy, xx = np.mgrid[0:Hh, 0:Ww]
yy, xx = np.mgrid[0:Hh, 0:Ww]
# 作り物1: 標高が高いところほど深い（実際と逆の関係）
fake1 = np.where(h >= 3, 2, np.where(h >= 1.5, 1, 0))
# 作り物2: 実際の想定の模様を残したまま、海に近いほど深くなるようにずらしたもの
t1 = (xx / Ww + yy / Hh) / 2
fake2 = np.where(real >= 0, real, 1) + np.where(t1 > 0.6, 1, 0) - np.where(t1 < 0.4, 1, 0)
fake2 = np.clip(fake2, 0, 2)
fills3 = [215, 140, 60]
def cls3(arr, mask):
    c = np.full(h.shape, 255, np.uint8)
    for k, f in enumerate(fills3):
        c[(arr == k) & mask] = f
    return c
labs3 = ['0.5m未満', '0.5〜3m', '3m以上']
variants = {'real': cls3(real, land & (real >= 0)), 'coast': cls3(fake1, land), 'river': cls3(fake2, land)}
order = {'サ': 'coast', 'シ': 'river', 'ス': 'real'}
for t, k in order.items():
    render(variants[k], fills3, labs3, t).resize((int(Ww * SC * 0.8), int(Hh * SC * 0.8)), Image.LANCZOS).save(os.path.join(OUT, f'fig_hz_{t}.png'))
print('done')
