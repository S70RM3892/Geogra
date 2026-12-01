"""通し演習13 第2問（金沢市の地域調査）の図を作る。
先に build_m13_q2_kanazawa_data.py を実行して tools/data/m13_q2_kanazawa.json を作っておくこと。
- 図1（問1）: 500mメッシュの3指標（人口密度・人口増減率・65歳以上人口の割合）を、それぞれ3等分した階級で塗った3枚の地図
- 図2（問2）: 標高段彩（標高タイル dem_png z14）と陰影、河川、地点P〜R
- 図3（問3）: 1961〜69年の写真（ort_old10）、1974〜78年の写真（gazo1）、現在の写真（seamlessphoto）、現在の地図（std）
出力: tools/data/m13_q2/*.png
"""
import os, sys, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gsi_tiles as g  # noqa: E402

OUT = os.path.join(HERE, 'data', 'm13_q2')
os.makedirs(OUT, exist_ok=True)
D = json.load(open(os.path.join(HERE, 'data', 'm13_q2_kanazawa.json'), encoding='utf-8'))
FP = '/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf'
F = lambda s: ImageFont.truetype(FP, s)  # noqa: E731


def label(d, x, y, t, f, box=True, anchor='la'):
    bb = d.textbbox((x, y), t, font=f, anchor=anchor)
    if box:
        d.rectangle((bb[0] - 5, bb[1] - 4, bb[2] + 5, bb[3] + 4), fill='white', outline='black', width=2)
    else:
        d.rectangle((bb[0] - 2, bb[1] - 2, bb[2] + 2, bb[3] + 2), fill='white')
    d.text((x, y), t, font=f, fill='black', anchor=anchor)


def scalebar(d, x, y, px, text, f):
    d.rectangle((x - 10, y - 34, x + px + 70, y + 14), fill='white')
    d.line((x, y, x + px, y), fill='black', width=4)
    for xx in (x, x + px):
        d.line((xx, y - 10, xx, y + 6), fill='black', width=3)
    d.text((x - 5, y - 33), '0', font=f, fill='black')
    d.text((x + px - 10, y - 33), text, font=f, fill='black')


def north(d, x, y, s=1.0):
    d.rectangle((x - 20 * s, y - 6 * s, x + 20 * s, y + 60 * s), fill='white', outline='black', width=2)
    d.polygon([(x, y), (x - 10 * s, y + 30 * s), (x + 10 * s, y + 30 * s)], fill='black')
    d.text((x, y + 44 * s), 'N', font=F(int(22 * s)), fill='black', anchor='mm')


def km_px(z, lat, km):
    return km * 1000 / (156543.03 * math.cos(math.radians(lat)) / 2 ** z)


def water_mask(z, w, s, e, n):
    m = np.array(g.mosaic('std', z, w, s, e, n).convert('RGB')).astype(int)
    return (abs(m[..., 0] - 190) < 16) & (abs(m[..., 1] - 210) < 16) & (m[..., 2] > 238)


def split_water(wat, min_river):
    """水部を、まとまった広い水面（海・港・湖沼）と細長い河川に分ける。"""
    from scipy import ndimage
    wc = ndimage.binary_closing(wat, iterations=1) | wat
    lab, nl = ndimage.label(wc)
    sea = np.zeros_like(wat)
    riv = np.zeros_like(wat)
    for i, sl in enumerate(ndimage.find_objects(lab)):
        comp = lab[sl] == i + 1
        area = comp.sum()
        fill = area / comp.size
        if area > 3000 and fill > 0.2:
            sea[sl] |= comp
        elif area > min_river:
            riv[sl] |= comp
    return sea, riv


def dem(z, w, s, e, n):
    a = np.array(g.mosaic('dem_png', z, w, s, e, n).convert('RGBA')).astype(np.int64)
    x = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
    h = np.where(x < 2 ** 23, x, x - 2 ** 24) * 0.01
    return np.where((x == 2 ** 23) | (a[..., 3] == 0), np.nan, h)


def hillshade(h, mpp):
    hz = np.nan_to_num(h)
    gy, gx = np.gradient(hz, mpp)
    slope = np.arctan(np.hypot(gx, gy) * 3.0)
    aspect = np.arctan2(-gx, gy)
    az, alt = math.radians(315), math.radians(45)
    sh = np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - aspect)
    return np.clip(sh, 0, 1)


def castle(d, x, y, r=9):
    d.ellipse((x - r, y - r, x + r, y + r), fill='white', outline='black', width=3)
    d.ellipse((x - r / 2.4, y - r / 2.4, x + r / 2.4, y + r / 2.4), fill='black')


def station(d, x, y, r=8):
    d.rectangle((x - r, y - r, x + r, y + r), fill='black', outline='white', width=2)


CASTLE = (136.6594, 36.5650)   # 金沢城跡（本丸付近）
STATION = (136.6483, 36.5781)  # 金沢駅
info = {}

from scipy import ndimage  # noqa: E402
# ───────── 図1（問1）3指標のメッシュ地図 ─────────
W1, S1, E1, N1 = D['q1']['extent']
z1 = 14
wat1 = water_mask(z1, W1, S1, E1, N1)
H1, Wd1 = wat1.shape
# 海（日本海）と河北潟などの大きな水面: 画像の端につながる水部
from scipy import ndimage  # noqa: E402
big, _ = split_water(wat1, 250)
river = np.zeros_like(big)  # 河川は描かない（メッシュの判読を妨げるため）

rows = []
for k, m in D['q1']['mesh'].items():
    if m['htk'] == '2' or not m['pop2020'] or not m['pop2000'] or m['old2020'] is None:
        continue
    if m['pop2020'] < 100 or m['pop2000'] < 100:
        continue
    w, s, e, n = m['bbox']
    area = (e - w) * 111.320 * math.cos(math.radians((s + n) / 2)) * (n - s) * 110.574
    rows.append((k, m['pop2020'] / area, (m['pop2020'] - m['pop2000']) / m['pop2000'] * 100, m['old2020'] / m['pop2020'] * 100))
ind = {'density': [r[1] for r in rows], 'change': [r[2] for r in rows], 'old': [r[3] for r in rows]}
cuts = {k: [float(np.percentile(v, 100 / 3)), float(np.percentile(v, 200 / 3))] for k, v in ind.items()}
info['q1'] = {'n_mesh': len(rows), 'cuts': cuts}
print('q1 meshes', len(rows), cuts)
PANEL = [('ア', 'density'), ('イ', 'change'), ('ウ', 'old')]  # 正解: 人口密度＝ア、人口増減率＝イ、65歳以上＝ウ
col_idx = {'density': 1, 'change': 2, 'old': 3}
FILL = [(255, 255, 255), (150, 150, 150), (25, 25, 25)]
panels = []
for lab_t, key in PANEL:
    im = Image.new('RGB', (Wd1, H1), 'white')
    a = np.array(im)
    a[big] = (215, 215, 215)
    im = Image.fromarray(a)
    d = ImageDraw.Draw(im)
    c0, c1 = cuts[key]
    for r in rows:
        v = r[col_idx[key]]
        cl = 0 if v < c0 else (1 if v < c1 else 2)
        w, s, e, n = D['q1']['mesh'][r[0]]['bbox']
        x0, y0 = g.to_px(w, n, z1, W1, N1)
        x1, y1 = g.to_px(e, s, z1, W1, N1)
        d.rectangle((x0, y0, x1, y1), fill=FILL[cl], outline=(90, 90, 90), width=1)
    # 河川（犀川・浅野川など）を白縁の黒線で重ねる
    rv = Image.fromarray((river * 255).astype(np.uint8))
    from PIL import ImageFilter
    halo = np.array(rv.filter(ImageFilter.MaxFilter(7))) > 0
    a = np.array(im)
    a[halo] = (255, 255, 255)
    a[np.array(rv.filter(ImageFilter.MaxFilter(3))) > 0] = (0, 0, 0)
    a[big] = (215, 215, 215)
    im = Image.fromarray(a)
    d = ImageDraw.Draw(im)
    # 海岸線
    edge = big & ~np.roll(big, 1, 0) | big & ~np.roll(big, 1, 1) | big & ~np.roll(big, -1, 0) | big & ~np.roll(big, -1, 1)
    ys, xs = np.where(edge)
    for x, y in zip(xs, ys):
        d.point((x, y), fill='black')
    cx, cy = g.to_px(*CASTLE, z1, W1, N1)
    castle(d, cx, cy, 13)
    sx, sy = g.to_px(*STATION, z1, W1, N1)
    station(d, sx, sy, 11)
    d.rectangle((1, 1, Wd1 - 2, H1 - 2), outline='black', width=3)
    label(d, 22, 18, lab_t, F(52))
    panels.append(im)

sc = 0.55
pw, ph = int(Wd1 * sc), int(H1 * sc)
gap = 26
fig = Image.new('RGB', (pw * 2 + gap, ph * 2 + gap), 'white')
for i, p in enumerate(panels):
    fig.paste(p.resize((pw, ph), Image.LANCZOS), ((i % 2) * (pw + gap), (i // 2) * (ph + gap)))
d = ImageDraw.Draw(fig)
# 凡例（右下）
lx, ly = pw + gap + 30, ph + gap + 40
d.text((lx, ly), '凡例（各図で共通）', font=F(26), fill='black')
for i, (t, cidx) in enumerate([('値が大きい方から3分の1', 2), ('中位の3分の1', 1), ('値が小さい方から3分の1', 0)]):
    y = ly + 50 + i * 46
    d.rectangle((lx, y, lx + 40, y + 30), fill=FILL[cidx], outline='black', width=2)
    d.text((lx + 54, y + 2), t, font=F(24), fill='black')
y = ly + 50 + 3 * 46 + 10
castle(d, lx + 20, y + 15, 12)
d.text((lx + 54, y + 2), '金沢城跡', font=F(24), fill='black')
station(d, lx + 20, y + 61, 10)
d.text((lx + 54, y + 48), '金沢駅', font=F(24), fill='black')
d.rectangle((lx, y + 92, lx + 40, y + 120), fill=(215, 215, 215), outline='black', width=1)
d.text((lx + 54, y + 94), '海', font=F(24), fill='black')
d.text((lx, y + 140), '方眼のない所は表示対象外', font=F(22), fill='black')
kp = km_px(z1, 36.565, 2) * sc
scalebar(d, lx + 10, y + 262, kp, '2km', F(22))
north(d, lx + 300, y + 200, 1.0)
fig.save(os.path.join(OUT, 'fig1_mesh.png'), optimize=True)
print('fig1', fig.size)

# ───────── 図2（問2）標高段彩と地点 ─────────
W2, S2, E2, N2 = 136.600, 36.556, 136.705, 36.628
z2 = 15


def dem5(z, w, s, e, n):
    a = np.array(g.mosaic('dem5a_png', z, w, s, e, n).convert('RGBA')).astype(np.int64)
    x = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
    h = np.where(x < 2 ** 23, x, x - 2 ** 24) * 0.01
    h = np.where((x == 2 ** 23) | (a[..., 3] == 0), np.nan, h)
    h10 = np.array(Image.fromarray(dem(14, w, s, e, n).astype(np.float32)).resize((h.shape[1], h.shape[0]), Image.BILINEAR))
    return np.where(np.isnan(h), h10, h), h


h2, h5raw = dem5(z2, W2, S2, E2, N2)
mpp2 = 156543.03 * math.cos(math.radians(36.59)) / 2 ** z2
sh2 = hillshade(h2, mpp2)
BANDS = [(-99, 2, 255), (2, 5, 226), (5, 10, 194), (10, 20, 156), (20, 50, 112), (50, 9999, 70)]
cls = np.full(h2.shape, 255.0)
for lo, hi, gv in BANDS:
    cls[(h2 >= lo) & (h2 < hi)] = gv
img = cls * (0.80 + 0.20 * sh2)
wat2 = water_mask(z2, W2, S2, E2, N2)
sea2, _ = split_water(wat2, 600)
sea2 = sea2 | np.isnan(h2)
w16 = water_mask(16, W2, S2, E2, N2)
_, r16 = split_water(w16, 300)
r16 = ndimage.binary_closing(r16, structure=np.ones((3, 3)), iterations=10)
riv2 = np.array(Image.fromarray((r16 * 255).astype(np.uint8)).resize((h2.shape[1], h2.shape[0]), Image.BOX)) > 60
riv2 = ndimage.binary_dilation(riv2, iterations=1) & ~sea2
riv_full = riv2.copy()
img[riv2] = 40
img[sea2] = 255
im2 = Image.fromarray(img.clip(0, 255).astype(np.uint8)).convert('RGB')
sc2 = 0.5
im2 = im2.resize((int(im2.width * sc2), int(im2.height * sc2)), Image.LANCZOS)
sea2 = np.array(Image.fromarray((sea2 * 255).astype(np.uint8)).resize(im2.size, Image.NEAREST)) > 0
d = ImageDraw.Draw(im2)
e2 = sea2 & (~np.roll(sea2, 1, 0) | ~np.roll(sea2, 1, 1) | ~np.roll(sea2, -1, 0) | ~np.roll(sea2, -1, 1))
for y, x in zip(*np.where(e2)):
    d.point((x, y), fill='black')
# sea hatch
for k in range(-im2.height, im2.width, 14):
    for t in range(0, im2.height, 2):
        x = k + t
        if 0 <= x < im2.width and sea2[t, x]:
            d.point((x, t), fill=(120, 120, 120))
def px2(lon, lat):
    x, y = g.to_px(lon, lat, z2, W2, N2)
    return x * sc2, y * sc2


# 断面線（北東─南西方向。Ａ－Ｂは地点Ｐ、Ｃ－Ｄは地点Ｒを通る。どちらも長さ2.0km）
KX, KY = 111.320 * math.cos(math.radians(36.58)), 110.95


def along(c, km, az=45):
    return (c[0] + km * math.sin(math.radians(az)) / KX, c[1] + km * math.cos(math.radians(az)) / KY)


PP = (D['q2']['P']['lon'], D['q2']['P']['lat'])
RR = (D['q2']['R']['lon'], D['q2']['R']['lat'])
SECT = [('Ａ', 'Ｂ', 'Ｐ', along(PP, -0.60), along(PP, 1.40), 0.60),
        ('Ｃ', 'Ｄ', 'Ｒ', along(RR, -0.80), along(RR, 1.20), 0.80)]
NS = 400
profiles = []
for a_, b_, pn, p0, p1, off in SECT:
    hs, rv = [], []
    for i in range(NS + 1):
        t = i / NS
        lon, lat = p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t
        x, y = g.to_px(lon, lat, z2, W2, N2)
        xi, yi = int(x), int(y)
        win = h5raw[yi - 1:yi + 2, xi - 1:xi + 2]  # 5mメッシュのみ（水面は欠測→あとで両岸を結ぶ）
        hs.append(float(np.nanmedian(win)) if np.isfinite(win).any() else np.nan)
        rv.append(bool(riv_full[yi - 2:yi + 3, xi - 2:xi + 3].any()))
    hs = np.array(hs)
    ok = np.isfinite(hs)
    hs = np.interp(np.arange(NS + 1), np.where(ok)[0], hs[ok]).tolist()
    profiles.append({'a': a_, 'b': b_, 'pt': pn, 'p0': p0, 'p1': p1, 'off': off, 'h': hs, 'riv': rv})
    xa, ya = px2(*p0)
    xb, yb = px2(*p1)
    d.line((xa, ya, xb, yb), fill='white', width=7)
    d.line((xa, ya, xb, yb), fill='black', width=3)
    for t_, (xx, yy), dx, dy in [(a_, (xa, ya), -36, 0), (b_, (xb, yb), 8, -30)]:
        label(d, xx + dx, yy + dy, t_, F(26))
info['q2_sections'] = [{'a': s_['a'], 'b': s_['b'], 'p0': s_['p0'], 'p1': s_['p1'],
                        'h_every_100m': [round(s_['h'][i], 1) for i in range(0, NS + 1, NS // 20)],
                        'river_km': sorted({round(i / NS * 2.0, 2) for i, r in enumerate(s_['riv']) if r})} for s_ in profiles]

for nm, (lon, lat) in [(n, (D['q2'][n]['lon'], D['q2'][n]['lat'])) for n in 'PQR']:
    x, y = px2(lon, lat)
    d.ellipse((x - 9, y - 9, x + 9, y + 9), fill='white', outline='black', width=3)
    d.ellipse((x - 3, y - 3, x + 3, y + 3), fill='black')
    lx_, ly_ = {'P': (-44, -40), 'Q': (14, -34), 'R': (-44, -40)}[nm]
    label(d, x + lx_, y + ly_, nm, F(30))
cx, cy = px2(*CASTLE)
castle(d, cx, cy, 11)
sx, sy = px2(*STATION)
station(d, sx, sy, 9)
for t, (lon, lat) in [('浅野川', (136.6800, 36.5640)), ('犀川', (136.6290, 36.5600))]:
    x, y = px2(lon, lat)
    label(d, x, y, t, F(24), box=False)
north(d, im2.width - 50, 20)
kp2 = km_px(z2, 36.59, 1) * sc2
scalebar(d, im2.width - 230, im2.height - 26, kp2, '1km', F(22))
d.rectangle((1, 1, im2.width - 2, im2.height - 2), outline='black', width=3)
# 凡例は別の帯に
leg = Image.new('RGB', (im2.width, 70), 'white')
dl = ImageDraw.Draw(leg)
x = 10
for (lo, hi, gv), t in zip(BANDS, ['2m未満', '2〜5m', '5〜10m', '10〜20m', '20〜50m', '50m以上']):
    dl.rectangle((x, 18, x + 40, 48), fill=(gv, gv, gv), outline='black', width=2)
    dl.text((x + 48, 20), t, font=F(22), fill='black')
    x += 48 + dl.textlength(t, font=F(22)) + 22
dl.line((x, 33, x + 36, 33), fill=(40, 40, 40), width=6)
dl.text((x + 44, 20), '河川', font=F(22), fill='black')
x += 44 + 56
castle(dl, x + 12, 33, 11)
dl.text((x + 30, 20), '金沢城跡', font=F(22), fill='black')
x += 30 + 98
station(dl, x + 10, 33, 9)
dl.text((x + 26, 20), '金沢駅', font=F(22), fill='black')

# 断面図（2本を同じ縮尺で上下に並べる）
PW, PH = im2.width, 340
ML, MR, MT, MB = 86, 30, 40, 52
YMAX = 80
secs = []
for s_ in profiles:
    pim = Image.new('RGB', (PW, PH), 'white')
    dp = ImageDraw.Draw(pim)
    gw, gh = PW - ML - MR, PH - MT - MB
    fx = lambda km: ML + km / 2.0 * gw  # noqa: E731
    fy = lambda v: MT + gh - v / YMAX * gh  # noqa: E731
    for v in range(0, YMAX + 1, 20):
        dp.line((ML, fy(v), ML + gw, fy(v)), fill=(0, 0, 0) if v == 0 else (190, 190, 190), width=2 if v == 0 else 1)
        dp.text((ML - 10, fy(v)), f'{v}', font=F(22), fill='black', anchor='rm')
    for km10 in range(0, 21, 5):
        km = km10 / 10
        dp.line((fx(km), MT + gh, fx(km), MT + gh + 8), fill='black', width=2)
        dp.text((fx(km), MT + gh + 12), f'{km:g}', font=F(22), fill='black', anchor='ma')
    dp.text((ML + gw, PH - 4), '（km）', font=F(20), fill='black', anchor='rd')
    dp.text((ML - 10, MT - 26), '（m）', font=F(20), fill='black', anchor='rm')
    hs = np.array(s_['h'])
    pts = [(fx(i / NS * 2.0), fy(v)) for i, v in enumerate(hs)]
    dp.polygon([(fx(0), fy(0))] + pts + [(fx(2.0), fy(0))], fill=(200, 200, 200))
    dp.line(pts, fill='black', width=3)
    # 河川の位置（▼）
    runs, cur = [], None
    for i, r in enumerate(s_['riv']):
        if r and cur is None:
            cur = i
        if not r and cur is not None:
            runs.append((cur, i - 1)); cur = None
    if cur is not None:
        runs.append((cur, NS))
    for i0, i1 in runs:
        im_ = (i0 + i1) // 2
        xr, yr = fx(im_ / NS * 2.0), fy(float(np.nanmin(hs[i0:i1 + 1])))
        dp.polygon([(xr - 10, yr - 34), (xr + 10, yr - 34), (xr, yr - 16)], fill='black')
        dp.text((xr, yr - 40), '河川', font=F(20), fill='black', anchor='md')
    # 地点
    ip = int(round(s_['off'] / 2.0 * NS))
    xp, yp = fx(s_['off']), fy(hs[ip])
    dp.line((xp, yp, xp, yp - 46), fill='black', width=2)
    dp.ellipse((xp - 9, yp - 9, xp + 9, yp + 9), fill='white', outline='black', width=3)
    dp.ellipse((xp - 3, yp - 3, xp + 3, yp + 3), fill='black')
    label(dp, xp, yp - 58, s_['pt'], F(26), anchor='mm')
    dp.text((ML + 8, MT + 4), s_['a'], font=F(28), fill='black')
    dp.text((ML + gw - 8, MT + 4), s_['b'], font=F(28), fill='black', anchor='ra')
    dp.rectangle((ML, MT, ML + gw, MT + gh), outline='black', width=2)
    secs.append(pim)
cap = Image.new('RGB', (PW, 44), 'white')
ImageDraw.Draw(cap).text((PW // 2, 22), '地図中の線Ａ－Ｂ、Ｃ－Ｄに沿った断面（同じ縮尺）', font=F(24), fill='black', anchor='mm')
fig2 = Image.new('RGB', (im2.width, im2.height + 70 + 44 + PH * 2), 'white')
fig2.paste(im2, (0, 0))
fig2.paste(leg, (0, im2.height))
fig2.paste(cap, (0, im2.height + 70))
for i, pim in enumerate(secs):
    fig2.paste(pim, (0, im2.height + 70 + 44 + PH * i))
fig2.save(os.path.join(OUT, 'fig2_relief.png'), optimize=True)
gwid = PW - ML - MR
info['q2_vex'] = round(((PH - MT - MB) / YMAX) / (gwid / 2000), 2)
print('fig2', fig2.size, 'vertical exaggeration', info['q2_vex'])
for s_ in info['q2_sections']:
    print(s_)

# ───────── 図3（問3）新旧の写真と地図 ─────────
W3, S3, E3, N3 = 136.6185, 36.5755, 136.6500, 36.5990
z3 = 16
X = (136.6325, 36.5862)  # 金沢市中央卸売市場
Y = (136.6256, 36.5944)  # 石川県庁
INSET = (500, 450, 1280, 1040)  # 現在の地図（ズーム16の画素）のうち拡大して示す範囲
for nm, layer in [('fig3_1960s', 'ort_old10'), ('fig3_1970s', 'gazo1'), ('fig3_now', 'seamlessphoto'), ('fig3_map', 'std')]:
    im = g.mosaic(layer, z3, W3, S3, E3, N3).convert('RGB')
    if layer == 'std':
        im = im.convert('L').convert('RGB')
    if layer == 'std':
        base3 = im.copy()
    d = ImageDraw.Draw(im)
    if nm in ('fig3_now', 'fig3_map'):
        for t, p in [('X', X), ('Y', Y)]:
            x, y = g.to_px(*p, z3, W3, N3)
            d.ellipse((x - 12, y - 12, x + 12, y + 12), fill='white', outline='black', width=4)
            d.ellipse((x - 4, y - 4, x + 4, y + 4), fill='black')
            label(d, x + 18, y - 44, t, F(40))
    if nm == 'fig3_map':
        # 拡大図の範囲（破線の枠）
        x0i, y0i, x1i, y1i = INSET
        for k in range(x0i, x1i, 28):
            d.line((k, y0i, min(k + 16, x1i), y0i), fill='black', width=5)
            d.line((k, y1i, min(k + 16, x1i), y1i), fill='black', width=5)
        for k in range(y0i, y1i, 28):
            d.line((x0i, k, x0i, min(k + 16, y1i)), fill='black', width=5)
            d.line((x1i, k, x1i, min(k + 16, y1i)), fill='black', width=5)
        north(d, im.width - 60, 24, 1.3)
        scalebar(d, im.width - 360, im.height - 46, km_px(z3, 36.587, 0.5), '500m', F(28))
    cap = {'fig3_1960s': '1960年代', 'fig3_1970s': '1970年代後半', 'fig3_now': '現在の写真', 'fig3_map': '現在の地図'}[nm]
    label(d, 18, 16, cap, F(44))
    d.rectangle((1, 1, im.width - 2, im.height - 2), outline='black', width=4)
    im = im.resize((im.width * 3 // 5, im.height * 3 // 5), Image.LANCZOS)
    im.save(os.path.join(OUT, nm + '.png'))
    print(nm, im.size)


# 現在の地図の拡大図（ズーム16の画素をそのまま使う）
ins = base3.crop(INSET)
d = ImageDraw.Draw(ins)
x, y = g.to_px(*X, z3, W3, N3)
x, y = x - INSET[0], y - INSET[1]
d.ellipse((x - 10, y - 10, x + 10, y + 10), fill='white', outline='black', width=3)
d.ellipse((x - 3, y - 3, x + 3, y + 3), fill='black')
label(d, x - 46, y - 50, 'X', F(30))
label(d, 12, 10, '現在の地図（破線の枠内の拡大）', F(28))
scalebar(d, ins.width - 200, ins.height - 22, km_px(z3, 36.587, 0.1), '100m', F(22))
d.rectangle((1, 1, ins.width - 2, ins.height - 2), outline='black', width=3)
ins.save(os.path.join(OUT, 'fig3_inset.png'))
print('fig3_inset', ins.size)

json.dump(info, open(os.path.join(OUT, 'info.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
