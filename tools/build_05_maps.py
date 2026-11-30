"""演習05 の地図画像を作る（地理院タイルを白黒に加工）"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageOps
import gsi_tiles as g

OUT = os.path.join(os.path.dirname(__file__), '..', 'practice', '05_dai2mon_kofu')
FONT = ImageFont.truetype('/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf', 26)
FONT_S = ImageFont.truetype('/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf', 20)

def label(d, xy, text, font=FONT):
    x, y = xy
    bb = d.textbbox((x, y), text, font=font)
    d.rectangle((bb[0] - 4, bb[1] - 3, bb[2] + 4, bb[3] + 3), fill='white', outline='black', width=2)
    d.text((x, y), text, font=font, fill='black')

def scalebar(d, x, y, px, text):
    d.rectangle((x - 8, y - 30, x + px + 50, y + 14), fill='white')
    d.line((x, y, x + px, y), fill='black', width=4)
    for xx in (x, x + px):
        d.line((xx, y - 10, xx, y + 6), fill='black', width=3)
    d.text((x, y - 32), '0', font=FONT_S, fill='black')
    d.text((x + px - 10, y - 32), text, font=FONT_S, fill='black')

# 図1 扇状地の地形図（標準地図 z16 を白黒に）
w, s, e, n = 138.695, 35.637, 138.735, 35.668
m = g.mosaic('std', 16, w, s, e, n).convert('RGB')
m = ImageOps.grayscale(m).convert('RGB')
m = m.crop((350, 420, 1150, 1550))
sc = 0.75
m = m.resize((int(m.width * sc), int(m.height * sc)), Image.LANCZOS)
d = ImageDraw.Draw(m)
for (x, y, t) in [(297, 749, 'X'), (109, 74, 'Y')]:
    d.ellipse((x - 7, y - 7, x + 7, y + 7), fill='black', outline='white', width=2)
    label(d, (x + 12, y - 34), t)
mpp = 1.941 / sc
scalebar(d, 30, m.height - 30, int(500 / mpp), '500m')
d.rectangle((0, 0, m.width - 1, m.height - 1), outline='black', width=2)
m.save(os.path.join(OUT, 'fig1_fan.png'))
print('fig1', m.size, 'XY dist m =', (((297 - 109) ** 2 + (749 - 74) ** 2) ** 0.5) * mpp)

# 図4 洪水浸水想定区域（3階級の灰色）
w, s, e, n = 138.50, 35.58, 138.66, 35.70
base = g.mosaic('std', 14, w, s, e, n).convert('RGB')
base = ImageOps.grayscale(base)
base = Image.eval(base, lambda v: 150 + v * 105 // 255).convert('RGB')  # 薄くする
fl = g.mosaic('01_flood_l2_shinsuishin_data', 14, w, s, e, n, base='https://disaportaldata.gsi.go.jp/raster').convert('RGBA')
classes = [((247, 245, 169), 0), ((255, 216, 192), 1), ((255, 183, 183), 2), ((255, 145, 145), 2), ((242, 133, 201), 2), ((220, 122, 220), 2)]
fills = [(215, 215, 215), (150, 150, 150), (70, 70, 70)]
bp, fp = base.load(), fl.load()
for yy in range(base.height):
    for xx in range(base.width):
        r, gg, b, a = fp[xx, yy]
        if a < 60:
            continue
        best = min(classes, key=lambda c: (c[0][0] - r) ** 2 + (c[0][1] - gg) ** 2 + (c[0][2] - b) ** 2)
        f = fills[best[1]]
        o = bp[xx, yy]
        bp[xx, yy] = tuple((f[i] * 3 + o[i]) // 4 for i in range(3))
sc2 = 0.5
base = base.resize((int(base.width * sc2), int(base.height * sc2)), Image.LANCZOS)
d = ImageDraw.Draw(base)
# 凡例
lx, ly = base.width - 250, 14
d.rectangle((lx - 10, ly - 6, base.width - 10, ly + 118), fill='white', outline='black', width=2)
for i, t in enumerate(['0.5m未満', '0.5〜3m', '3m以上']):
    d.rectangle((lx, ly + 6 + i * 36, lx + 34, ly + 30 + i * 36), fill=fills[i], outline='black')
    d.text((lx + 46, ly + 6 + i * 36), t, font=FONT_S, fill='black')
mpp2 = 156543.03 * 0.8125 / 2 ** 14 / sc2
scalebar(d, 24, base.height - 26, int(2000 / mpp2), '2km')
d.rectangle((0, 0, base.width - 1, base.height - 1), outline='black', width=2)
base.save(os.path.join(OUT, 'fig4_flood.png'))
print('fig4', base.size)
