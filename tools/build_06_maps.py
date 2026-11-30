"""演習06（通し演習1）の地図画像と断面データを作る"""
import os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps
import gsi_tiles as g

OUT = os.path.join(os.path.dirname(__file__), '..', 'practice', '06_tsushi_1')
F = ImageFont.truetype('/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf', 22)
FS = ImageFont.truetype('/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf', 18)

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

# ---- 濃尾平野の段彩図（標高の階級）----
dem = g.mosaic('dem_png', 12, 136.50, 35.00, 136.90, 35.45).convert('RGBA')
a = np.array(dem).astype(np.int64)
x = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
h = np.where(x < 2 ** 23, x, x - 2 ** 24) * 0.01
na = (x == 2 ** 23) | (a[..., 3] == 0)
h = np.where(na, np.nan, h)
cls = np.full(h.shape, 255, np.uint8)
cls[h < 0] = 55
cls[(h >= 0) & (h < 5)] = 140
cls[(h >= 5) & (h < 20)] = 200
cls[h >= 20] = 238
cls[na] = 255
img = Image.fromarray(cls).convert('RGB')
img = img.resize((img.width // 2, img.height // 2), Image.NEAREST)
d = ImageDraw.Draw(img)
X, Y, ROW = (380, 1150, 1120)
d.line((X / 2, ROW / 2, Y / 2, ROW / 2), fill='black', width=3)
lab(d, X / 2 - 26, ROW / 2 - 14, 'X')
lab(d, Y / 2 - 28, ROW / 2 - 40, 'Y')
for (px, py, t) in [(420, 590, 'P'), (330, 120, 'Q')]:
    d.ellipse((px - 7, py - 7, px + 7, py + 7), fill='white', outline='black', width=3)
    lab(d, px + 10, py - 34, t)
lab(d, 470, 760, '伊勢湾')
lx, ly = 18, 14
d.rectangle((lx - 8, ly - 6, lx + 150, ly + 150), fill='white', outline='black', width=2)
for i, (c, t) in enumerate([(55, '0m未満'), (140, '0〜5m'), (200, '5〜20m'), (238, '20m以上')]):
    d.rectangle((lx, ly + 4 + i * 36, lx + 30, ly + 28 + i * 36), fill=(c, c, c), outline='black')
    d.text((lx + 40, ly + 5 + i * 36), t, font=FS, fill='black')
mpp = 156543.03 * np.cos(np.radians(35.2)) / 2 ** 12 * 2
scalebar(d, 24, img.height - 22, int(5000 / mpp), '5km')
d.rectangle((0, 0, img.width - 1, img.height - 1), outline='black', width=2)
img.save(os.path.join(OUT, 'fig_nobi.png'))

# 断面（4種類）
def prof(row, x0, x1, n=60):
    xs = np.linspace(x0, x1, n).astype(int)
    out = []
    for xx in xs:
        win = h[row - 2:row + 3, max(xx - 4, 0):xx + 5]
        out.append(round(float(np.nanmean(win)), 2))
    return out
true = prof(ROW, X, Y)
north = prof(500, X, Y)
mirror = true[::-1]
low = prof(ROW, 600, Y)
low = [low[int(i * (len(low) - 1) / 59)] for i in range(60)]
json.dump({'km': round((Y - X) * mpp / 2 / 1000, 1), 'true': true, 'north': north, 'mirror': mirror, 'low': low},
          open(os.path.join(OUT, 'profiles.json'), 'w'))
print('nobi', img.size, 'line km', (Y - X) * mpp / 2 / 1000)

# ---- 高知市の津波浸水想定 ----
w, s, e, n = 133.47, 33.49, 133.63, 33.60
std = ImageOps.grayscale(g.mosaic('std', 13, w, s, e, n).convert('RGB'))
std = Image.eval(std, lambda v: 140 + v * 115 // 255).convert('RGB')
ts = g.mosaic('04_tsunami_newlegend_data', 13, w, s, e, n, base='https://disaportaldata.gsi.go.jp/raster').convert('RGBA')
sp, tp = std.load(), ts.load()
for yy in range(std.height):
    for xx in range(std.width):
        if tp[xx, yy][3] > 60:
            o = sp[xx, yy]
            sp[xx, yy] = tuple((95 * 2 + o[i]) // 3 for i in range(3))
d = ImageDraw.Draw(std)
for (px, py, t) in [(705, 440, 'P'), (450, 262, 'Q')]:
    d.ellipse((px - 7, py - 7, px + 7, py + 7), fill='white', outline='black', width=3)
    lab(d, px + 10, py - 34, t)
lx, ly = std.width - 300, 14
d.rectangle((lx - 8, ly - 6, std.width - 10, ly + 40), fill='white', outline='black', width=2)
d.rectangle((lx, ly + 4, lx + 30, ly + 28), fill=(95, 95, 95), outline='black')
d.text((lx + 40, ly + 5), '浸水が想定される区域', font=FS, fill='black')
mpp2 = 156543.03 * np.cos(np.radians(33.55)) / 2 ** 13
scalebar(d, 24, std.height - 22, int(2000 / mpp2), '2km')
d.rectangle((0, 0, std.width - 1, std.height - 1), outline='black', width=2)
std.save(os.path.join(OUT, 'fig_kochi.png'))
print('kochi', std.size)
