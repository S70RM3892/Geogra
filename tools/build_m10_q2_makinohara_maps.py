"""演習10 第2問（牧之原台地と大井川下流）の図を作る。
地理院タイル（標高・写真・地図）と重ねるハザードマップ（国管理河川の洪水浸水想定）を使う。
出力: practice/m10_q2_makinohara/fig*.png
"""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps
import gsi_tiles as g

HERE = os.path.dirname(__file__)
OUT = os.path.join(HERE, '..', 'practice', 'm10_q2_makinohara')
os.makedirs(OUT, exist_ok=True)
FP = '/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf'
F = ImageFont.truetype(FP, 24)
FS = ImageFont.truetype(FP, 18)
FT = ImageFont.truetype(FP, 15)


def label(d, x, y, t, f=F):
    bb = d.textbbox((x, y), t, font=f)
    d.rectangle((bb[0] - 4, bb[1] - 3, bb[2] + 4, bb[3] + 3), fill='white', outline='black', width=2)
    d.text((x, y), t, font=f, fill='black')


def scalebar(d, x, y, px, text):
    d.rectangle((x - 8, y - 28, x + px + 56, y + 12), fill='white')
    d.line((x, y, x + px, y), fill='black', width=4)
    for xx in (x, x + px):
        d.line((xx, y - 9, xx, y + 5), fill='black', width=3)
    d.text((x - 4, y - 27), '0', font=FS, fill='black')
    d.text((x + px - 14, y - 27), text, font=FS, fill='black')


def north(d, x, y):
    d.rectangle((x - 18, y - 6, x + 18, y + 54), fill='white', outline='black', width=2)
    d.polygon([(x, y), (x - 9, y + 26), (x + 9, y + 26)], fill='black')
    d.text((x - 6, y + 28), 'N', font=FS, fill='black')


def dem(z, w, s, e, n):
    m = g.mosaic('dem_png', z, w, s, e, n).convert('RGBA')
    a = np.array(m).astype(np.int64)
    x = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
    h = np.where(x < 2 ** 23, x, x - 2 ** 24) * 0.01
    return np.where((x == 2 ** 23) | (a[..., 3] == 0), np.nan, h)


def box(a, k):
    """k×k の平均（端は欠測を無視）"""
    v = np.nan_to_num(a)
    c = (~np.isnan(a)).astype(float)
    def s2(t):
        p = np.pad(t, k, mode='edge').cumsum(0).cumsum(1)
        return p[k:-k, k:-k] - p[:-2 * k, k:-k] - p[k:-k, :-2 * k] + p[:-2 * k, :-2 * k]
    r = k // 2
    pv = np.pad(v, ((r, k - r), (r, k - r)))
    pc = np.pad(c, ((r, k - r), (r, k - r)))
    cv = pv.cumsum(0).cumsum(1); cc = pc.cumsum(0).cumsum(1)
    cv = np.pad(cv, ((1, 0), (1, 0))); cc = np.pad(cc, ((1, 0), (1, 0)))
    H, W = a.shape
    sv = cv[k:k + H, k:k + W] - cv[:H, k:k + W] - cv[k:k + H, :W] + cv[:H, :W]
    sc = cc[k:k + H, k:k + W] - cc[:H, k:k + W] - cc[k:k + H, :W] + cc[:H, :W]
    return np.where(sc > 0, sv / np.maximum(sc, 1), np.nan)


def hillshade(h, mpp):
    hz = np.nan_to_num(h)
    gy, gx = np.gradient(hz, mpp)
    slope = np.arctan(np.hypot(gx, gy) * 2.0)
    aspect = np.arctan2(-gx, gy)
    az, alt = math.radians(315), math.radians(45)
    sh = np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - aspect)
    return np.clip(sh, 0, 1)


def water(z, w, s, e, n, shape):
    """標準地図の水部の色（190,210,255）を取り出して、指定の大きさにそろえる"""
    m = np.array(g.mosaic('std', z, w, s, e, n).convert('RGB')).astype(int)
    wm = (abs(m[..., 0] - 190) < 12) & (abs(m[..., 1] - 210) < 12) & (m[..., 2] > 240)
    im = Image.fromarray((wm * 255).astype(np.uint8)).resize((shape[1], shape[0]), Image.BOX)
    return np.array(im) > 40


def mpp_at(z, lat):
    return 156543.03 * math.cos(math.radians(lat)) / 2 ** z


# ───────── 図1（問1）段彩・陰影図 ─────────
W1, S1, E1, N1 = 138.05, 34.64, 138.36, 34.92
h = dem(14, W1, S1, E1, N1)
k = 5
H, Wd = h.shape
hs = h[:H - H % k, :Wd - Wd % k].reshape(H // k, k, Wd // k, k)
hd = np.nanmean(hs, axis=(1, 3))
mpp1 = mpp_at(14, 34.78) * k
sh = hillshade(hd, mpp1)
cls = np.full(hd.shape, 255.0)
bounds = [(0, 20, 250), (20, 50, 222), (50, 100, 190), (100, 150, 150), (150, 9999, 105)]
for lo, hi, gv in bounds:
    cls[(hd >= lo) & (hd < hi)] = gv
sea = np.isnan(hd) | (hd < 0.3)
img = cls * (0.55 + 0.45 * sh)
wat1 = water(14, W1, S1, E1, N1, hd.shape) & ~sea
img[wat1] = 30
img[sea] = 255
im = Image.fromarray(img.clip(0, 255).astype(np.uint8)).convert('RGB')
d = ImageDraw.Draw(im)
# 海岸線を細線で
edge = sea & ~np.roll(sea, 1, 0) | sea & ~np.roll(sea, 1, 1) | sea & ~np.roll(sea, -1, 0) | sea & ~np.roll(sea, -1, 1)
ys, xs = np.where(edge)
for x, y in zip(xs, ys):
    d.point((x, y), fill=(0, 0, 0))
def px1(lon, lat):
    x, y = g.to_px(lon, lat, 14, W1, N1)
    return x / k, y / k
# 断面線Ｔ—Ｕ（西端Ｔは谷の奥のため池の西の尾根、途中でため池の水面を通る）
TU = ((138.1265, 34.7317), (138.1600, 34.7317))
(xa, ya), (xb, yb) = px1(*TU[0]), px1(*TU[1])
d.line((xa, ya, xb, yb), fill='black', width=3)
for (xx, yy), t, dx in (((xa, ya), 'T', -30), ((xb, yb), 'U', 8)):
    d.ellipse((xx - 3, yy - 3, xx + 3, yy + 3), fill='black')
    label(d, xx + dx, yy - 12, t, FS)
PTS1 = {'P': (138.136, 34.800), 'Q': (138.140, 34.690)}
for t, (lon, lat) in PTS1.items():
    x, y = px1(lon, lat)
    d.ellipse((x - 7, y - 7, x + 7, y + 7), fill='white', outline='black', width=3)
    label(d, x + 10, y - 32, t)
# 河川名（大井川）
x, y = px1(138.232, 34.808)
label(d, x + 8, y + 6, '大井川', FS)
north(d, im.width - 40, 14)
scalebar(d, 24, im.height - 22, int(5000 / mpp1), '5km')
# 凡例
lx, ly = im.width - 175, im.height - 196
d.rectangle((lx - 10, ly - 10, im.width - 10, im.height - 10), fill='white', outline='black', width=2)
for i, (lo, hi, gv) in enumerate(bounds[::-1]):
    yy = ly + i * 34
    d.rectangle((lx, yy, lx + 34, yy + 24), fill=(int(gv * 0.9),) * 3, outline='black')
    t = f'{lo}m以上' if hi > 1000 else f'{lo}〜{hi}m'
    d.text((lx + 44, yy + 2), t, font=FS, fill='black')
d.rectangle((0, 0, im.width - 1, im.height - 1), outline='black', width=2)
im.save(os.path.join(OUT, 'fig1_relief.png'))
print('fig1', im.size, 'P,Q elev', [round(float(np.nanmedian(h[int(g.to_px(*PTS1[t], 14, W1, N1)[1]) - 5:int(g.to_px(*PTS1[t], 14, W1, N1)[1]) + 6, int(g.to_px(*PTS1[t], 14, W1, N1)[0]) - 5:int(g.to_px(*PTS1[t], 14, W1, N1)[0]) + 6])), 1) for t in PTS1])

# ───────── 図2（問2）新旧の空中写真と現在の地図 ─────────
W2, S2, E2, N2 = 138.160, 34.780, 138.215, 34.812
SC2 = 0.55
mpp2 = mpp_at(15, 34.796) / SC2
def tile2(layer):
    m = g.mosaic(layer, 15, W2, S2, E2, N2).convert('RGB')
    m = ImageOps.grayscale(m).convert('RGB')
    return m.resize((int(m.width * SC2), int(m.height * SC2)), Image.LANCZOS)
for layer, name, title in [('gazo1', 'fig2_1970s.png', '1970年代後半'), ('seamlessphoto', 'fig2_now.png', '現在'), ('std', 'fig2_map.png', None)]:
    m = tile2(layer)
    if layer == 'std':
        m = ImageOps.autocontrast(ImageOps.grayscale(m), cutoff=1).convert('RGB')
    d = ImageDraw.Draw(m)
    if title:
        label(d, 10, 10, title, FS)
    if layer == 'std':
        scalebar(d, 24, m.height - 20, int(1000 / mpp2), '1km')
        north(d, m.width - 34, 10)
    d.rectangle((0, 0, m.width - 1, m.height - 1), outline='black', width=2)
    m.save(os.path.join(OUT, name))
print('fig2 size', m.size, 'm/px', round(mpp2, 2))

# ───────── 図3（問3）扇状地の等高線と洪水浸水想定 ─────────
W3, S3, E3, N3 = 138.12, 34.735, 138.36, 34.905
h3 = dem(14, W3, S3, E3, N3)
k3 = 3
H3, W3d = h3.shape
h3 = h3[:H3 - H3 % k3, :W3d - W3d % k3].reshape(H3 // k3, k3, W3d // k3, k3)
h3 = np.nanmean(h3, axis=(1, 3))
mpp3 = mpp_at(14, 34.82) * k3
hsm = box(h3, 9)
sh3 = hillshade(h3, mpp3)
base = 235 + 20 * (sh3 - 0.7)
sea3 = np.isnan(h3) | (h3 < 0.3)
fl = g.mosaic('01_flood_l2_shinsuishin_kuni_data', 13, W3, S3, E3, N3, base='https://disaportaldata.gsi.go.jp/raster').convert('RGBA')
fl = fl.resize((h3.shape[1], h3.shape[0]), Image.NEAREST)
fa = np.array(fl).astype(int)
cols = [((247, 245, 169), 0), ((255, 216, 192), 1), ((255, 183, 183), 2), ((255, 145, 145), 2), ((242, 133, 201), 2), ((220, 122, 220), 2)]
depth = np.full(h3.shape, -1)
alpha = fa[..., 3] > 60
cand = np.stack([((fa[..., :3] - np.array(c)) ** 2).sum(-1) for c, _ in cols], -1)
best = np.array([c for _, c in cols])[cand.argmin(-1)]
depth[alpha] = best[alpha]
fills = [200, 150, 90]
img3 = base.copy()
for i, f in enumerate(fills):
    img3[depth == i] = f + 0.15 * (base[depth == i] - 235)
wat3 = water(14, W3, S3, E3, N3, h3.shape) & ~sea3
img3[wat3] = 40
img3[sea3] = 255
im3 = Image.fromarray(img3.clip(0, 255).astype(np.uint8)).convert('RGB')
d3 = ImageDraw.Draw(im3)
# 等高線（10mごと、100m以下）
lev = np.floor(hsm / 10)
cmask = np.zeros(h3.shape, bool)
for sh_ in [(0, 1), (1, 0)]:
    a = lev; b = np.roll(lev, sh_, (0, 1))
    m_ = (a != b) & (np.fmax(a, b) <= 10) & (np.fmin(a, b) >= 0) & ~np.isnan(a) & ~np.isnan(b)
    cmask |= m_
cmask[:2, :] = False; cmask[:, :2] = False
ys, xs = np.where(cmask & ~sea3)
for x, y in zip(xs, ys):
    d3.point((x, y), fill=(0, 0, 0))
edge3 = sea3 & (~np.roll(sea3, 1, 0) | ~np.roll(sea3, 1, 1) | ~np.roll(sea3, -1, 0) | ~np.roll(sea3, -1, 1))
ys, xs = np.where(edge3)
for x, y in zip(xs, ys):
    d3.point((x, y), fill=(0, 0, 0))
def px3(lon, lat):
    x, y = g.to_px(lon, lat, 14, W3, N3)
    return x / k3, y / k3
# 等高線の数値（いくつか）
for lon, lat in [(138.205, 34.858), (138.255, 34.845), (138.300, 34.840), (138.236, 34.770)]:
    x, y = px3(lon, lat)
    v = int(round(float(hsm[int(y), int(x)]) / 10) * 10)
S_PT = (138.270, 34.810)   # 地点S（局所の傾斜は東向き：最急下降方位 93〜98°）
# 等高線の数値を、東西の線に沿って置く
done = set()
for lat_, lon0 in ((34.852, 138.235), (34.803, 138.252)):
    x0, y0 = px3(lon0, lat_); x1, _ = px3(138.34, lat_)
    yy = int(y0)
    for xx in range(int(x0), int(x1)):
        a, b = lev[yy, xx], lev[yy, xx + 1]
        if np.isnan(a) or np.isnan(b) or a == b or max(a, b) > 8 or wat3[yy, xx] or (lat_, max(a, b)) in done:
            continue
        v = int(max(a, b) * 10)
        done.add((lat_, max(a, b)))
        bb = d3.textbbox((xx, yy), str(v), font=FT)
        w_ = bb[2] - bb[0]
        d3.rectangle((xx - w_ // 2 - 2, yy - 9, xx + w_ // 2 + 2, yy + 9), fill='white')
        d3.text((xx - w_ // 2, yy - 8), str(v), font=FT, fill='black')
x, y = px3(*S_PT)
d3.ellipse((x - 8, y - 8, x + 8, y + 8), fill='white', outline='black', width=3)
label(d3, x + 12, y - 30, 'S')
x, y = px3(138.272, 34.789)
label(d3, x + 8, y, '大井川', FS)
north(d3, im3.width - 34, 12)
scalebar(d3, 24, im3.height - 20, int(2000 / mpp3), '2km')
lx, ly = 14, 14
d3.rectangle((lx, ly, lx + 236, ly + 140), fill='white', outline='black', width=2)
d3.text((lx + 10, ly + 6), '想定される浸水の深さ', font=FS, fill='black')
for i, (f, t) in enumerate(zip(fills, ['0.5m未満', '0.5〜3m', '3m以上'])):
    yy = ly + 34 + i * 26
    d3.rectangle((lx + 10, yy, lx + 44, yy + 20), fill=(f, f, f), outline='black')
    d3.text((lx + 54, yy + 1), t, font=FS, fill='black')
d3.line((lx + 10, ly + 124, lx + 44, ly + 124), fill='black', width=1)
d3.text((lx + 54, ly + 113), '等高線（10mごと）', font=FT, fill='black')
d3.rectangle((0, 0, im3.width - 1, im3.height - 1), outline='black', width=2)
im3.save(os.path.join(OUT, 'fig3_fan.png'))
print('fig3', im3.size)
for nm, (lon, lat) in {'S': S_PT, 'apex': (138.165, 34.835)}.items():
    x, y = px3(lon, lat)
    print(nm, round(float(hsm[int(y), int(x)]), 1))


# ───────── 図2（問1）断面Ｔ—Ｕ（5m標高、水面は10m標高で補う） ─────────
import json
Wp, Sp, Ep, Np = 138.11, 34.72, 138.18, 34.745
h5 = dem5 = None
def dem_l(layer, z):
    a = np.array(g.mosaic(layer, z, Wp, Sp, Ep, Np).convert('RGBA')).astype(np.int64)
    x = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
    hh = np.where(x < 2 ** 23, x, x - 2 ** 24) * 0.01
    return np.where((x == 2 ** 23) | (a[..., 3] == 0), np.nan, hh)
h5 = dem_l('dem5a_png', 15)
h10 = dem_l('dem_png', 14)
ms = np.array(g.mosaic('std', 16, Wp, Sp, Ep, Np).convert('RGB')).astype(int)
wms = (abs(ms[..., 0] - 190) < 12) & (abs(ms[..., 1] - 210) < 12) & (ms[..., 2] > 240)
(lo0, la0), (lo1, la1) = TU
npt = 400
dist_m = (lo1 - lo0) * 111320 * math.cos(math.radians(la0))
prof = []
for i in range(npt + 1):
    lon = lo0 + (lo1 - lo0) * i / npt
    x, y = g.to_px(lon, la0, 15, Wp, Np)
    v = h5[int(y), int(x)]
    x2, y2 = g.to_px(lon, la0, 16, Wp, Np)
    w_ = bool(wms[int(y2), int(x2)])
    if np.isnan(v):
        x3, y3 = g.to_px(lon, la0, 14, Wp, Np)
        v = h10[int(y3), int(x3)]
    prof.append([round(dist_m * i / npt, 1), round(float(v), 1), w_])
# 水面は平らにする（水面の両端の陸の標高の低い方）
wi = [i for i, p in enumerate(prof) if p[2]]
if wi:
    a_, b_ = wi[0], wi[-1]
    lvl = round(min(prof[a_ - 1][1], prof[b_ + 1][1]), 1)
    for i in range(a_, b_ + 1):
        prof[i][1] = lvl
    print('pond', round(prof[a_][0]), '-', round(prof[b_][0]), 'm  level', lvl)
D = json.load(open(os.path.join(HERE, 'data', 'm10_q2.json'), encoding='utf-8'))
D['profile_TU'] = {'source': '地理院タイル dem5a_png z15（5mメッシュ標高）、水面は dem_png z14 と標準地図の水部で判定。2026年11月取得',
                   'T': TU[0], 'U': TU[1], 'length_m': round(dist_m, 1), 'points': prof}
json.dump(D, open(os.path.join(HERE, 'data', 'm10_q2.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('profile', round(dist_m), 'm', 'max', max(p[1] for p in prof), 'min', min(p[1] for p in prof))
