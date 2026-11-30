"""通し演習11 第2問（十勝平野）の図を作る。
地理院タイル（標高タイル dem_png、標準地図 std、空中写真 gazo1・seamlessphoto）を使う。
出力: tools/data/m11_q2/*.png と tools/data/m11_q2/profile.json（問2の断面）
先に build_m11_q2_tokachi_admin.py（市町村界）と build_m11_q2_tokachi_data.py（統計）を実行しておくこと。
"""
import os, sys, math, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gsi_tiles as g  # noqa: E402

OUT = os.path.join(HERE, 'data', 'm11_q2')
os.makedirs(OUT, exist_ok=True)
FP = '/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf'
F = ImageFont.truetype(FP, 24)
FS = ImageFont.truetype(FP, 18)
FT = ImageFont.truetype(FP, 15)


def label(d, x, y, t, f=F, box=True):
    bb = d.textbbox((x, y), t, font=f)
    if box:
        d.rectangle((bb[0] - 4, bb[1] - 3, bb[2] + 4, bb[3] + 3), fill='white', outline='black', width=2)
    else:
        d.rectangle((bb[0] - 2, bb[1] - 2, bb[2] + 2, bb[3] + 2), fill='white')
    d.text((x, y), t, font=f, fill='black')


def scalebar(d, x, y, px, text):
    d.rectangle((x - 8, y - 28, x + px + 60, y + 12), fill='white')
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


def shrink(a, k):
    H, W = a.shape
    a = a[:H - H % k, :W - W % k].reshape(H // k, k, W // k, k)
    return np.nanmean(a, axis=(1, 3))


def hillshade(h, mpp):
    hz = np.nan_to_num(h)
    gy, gx = np.gradient(hz, mpp)
    slope = np.arctan(np.hypot(gx, gy) * 2.0)
    aspect = np.arctan2(-gx, gy)
    az, alt = math.radians(315), math.radians(45)
    sh = np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - aspect)
    return np.clip(sh, 0, 1)


def water(z, w, s, e, n, shape):
    m = np.array(g.mosaic('std', z, w, s, e, n).convert('RGB')).astype(int)
    wm = (abs(m[..., 0] - 190) < 14) & (abs(m[..., 1] - 210) < 14) & (m[..., 2] > 240)
    im = Image.fromarray((wm * 255).astype(np.uint8)).resize((shape[1], shape[0]), Image.BOX)
    return np.array(im) > 60


def mpp_at(z, lat):
    return 156543.03 * math.cos(math.radians(lat)) / 2 ** z


def edge_of(mask):
    return mask & (~np.roll(mask, 1, 0) | ~np.roll(mask, 1, 1) | ~np.roll(mask, -1, 0) | ~np.roll(mask, -1, 1))


def dot(d, x, y, r=7):
    d.ellipse((x - r, y - r, x + r, y + r), fill='white', outline='black', width=3)
    d.ellipse((x - 2, y - 2, x + 2, y + 2), fill='black')


info = {}

# ───────── 図1（問1）十勝地方の概観 ─────────
W1, S1, E1, N1 = 142.55, 42.30, 143.85, 43.40
z1 = 10
h1 = dem(z1, W1, S1, E1, N1)
mpp1 = mpp_at(z1, 42.85)
sea1 = np.isnan(h1) | (h1 < 0.5)
sh1 = hillshade(h1, mpp1)
b1 = [(0, 100, 250), (100, 200, 228), (200, 500, 200), (500, 1000, 160), (1000, 9999, 115)]
cls = np.full(h1.shape, 255.0)
for lo, hi, gv in b1:
    cls[(h1 >= lo) & (h1 < hi)] = gv
img = cls * (0.6 + 0.4 * sh1)
wat = water(z1, W1, S1, E1, N1, h1.shape) & ~sea1
img[wat] = 40
img[sea1] = 255
im = Image.fromarray(img.clip(0, 255).astype(np.uint8)).convert('RGB')
im = im.resize((int(im.width * 0.78), int(im.height * 0.78)), Image.LANCZOS)
sc1 = 0.78
d = ImageDraw.Draw(im)
seaR = Image.fromarray((sea1 * 255).astype(np.uint8)).resize(im.size, Image.NEAREST)
sm = np.array(seaR) > 0
ys, xs = np.where(edge_of(sm))
for x, y in zip(xs, ys):
    d.point((x, y), fill=(0, 0, 0))


def px1(lon, lat):
    x, y = g.to_px(lon, lat, z1, W1, N1)
    return x * sc1, y * sc1


TOWNS = {'帯広市': (143.1976, 42.9232), '更別村': (143.1839, 42.6521), '士幌町': (143.2416, 43.1721), '大樹町': (143.2828, 42.5004),
         '芽室町': (143.0508, 42.9119)}  # 芽室町は問1の選択肢に入れる（r3）。役場の位置は admin.json と同じ
for nm, (lon, lat) in TOWNS.items():
    x, y = px1(lon, lat)
    d.ellipse((x - 8, y - 8, x + 8, y + 8), fill='white', outline='black', width=3)
    d.ellipse((x - 3, y - 3, x + 3, y + 3), fill='black')
    if nm == '芽室町':  # 図2の枠の上辺より上に置く（帯広市・図4の注記と重ならないように）
        tw = d.textbbox((0, 0), nm, font=FS)[2]
        label(d, x - tw / 2, y - 46, nm, FS)
    else:
        label(d, x + 12, y - 12, nm, FS)
# 図2・図4の範囲
for (w, s, e, n), t in [((142.98, 42.66, 143.26, 42.93), '図2の範囲'), ((143.115, 42.855, 143.205, 42.905), '図4')]:
    x0, y0 = px1(w, n)
    x1, y1 = px1(e, s)
    d.rectangle((x0, y0, x1, y1), outline='black', width=3 if t != '図4' else 2)
    if t == '図2の範囲':
        label(d, x0 - 118, y1 - 26, t, FT)
    else:
        label(d, x0 + 4, y1 + 8, t, FT)  # 図4の枠の下に置く（芽室町の記号と重ならないように）
x, y = px1(143.62, 42.45)
label(d, x, y, '太平洋', FS, box=False)
x, y = px1(143.50, 42.86)
label(d, x - 30, y - 6, '十勝川', FT, box=False)
north(d, im.width - 34, 12)
scalebar(d, 22, im.height - 22, int(20000 / (mpp1 / sc1)), '20km')
lx, ly = 12, 12
d.rectangle((lx, ly, lx + 176, ly + 30 + 26 * len(b1)), fill='white', outline='black', width=2)
d.text((lx + 8, ly + 6), '標高', font=FS, fill='black')
for i, (lo, hi, gv) in enumerate(b1[::-1]):
    yy = ly + 30 + i * 26
    d.rectangle((lx + 8, yy, lx + 38, yy + 20), fill=(int(gv * 0.92),) * 3, outline='black')
    d.text((lx + 46, yy + 1), f'{lo}m以上' if hi > 5000 else f'{lo}〜{hi}m', font=FT, fill='black')
d.rectangle((0, 0, im.width - 1, im.height - 1), outline='black', width=2)
im.save(os.path.join(OUT, 'fig1_overview.png'))
print('fig1', im.size)

# ───────── 図1（下）十勝地方の市町村別 畜産の割合（問1） ─────────
# 市町村の範囲と役場の位置は build_m11_q2_tokachi_admin.py で作った admin.json
# （e-Stat 統計GIS 境界データ、地理院地図Vector）。
ADM = json.load(open(os.path.join(OUT, 'admin.json'), encoding='utf-8'))
AGR = json.load(open(os.path.join(HERE, 'data', 'm11_q2_tokachi.json'), encoding='utf-8'))['y2024']
W5, S5, E5, N5 = 142.55, 42.12, 144.06, 43.66
z5 = 10
h5 = dem(z5, W5, S5, E5, N5)
sea5 = np.isnan(h5) | (h5 < 0.5)
H5, Wd5 = h5.shape
SS = 2  # 2倍の細かさで塗ってから縮める


def px5(lon, lat):
    return g.to_px(lon, lat, z5, W5, N5)


labi = Image.new('L', (Wd5 * SS, H5 * SS), 0)
dlab = ImageDraw.Draw(labi)
regions = {}
for k, nm in enumerate(sorted(ADM['areas']), start=1):
    regions[nm] = k
    for ring in ADM['areas'][nm]:
        if len(ring) >= 3:
            dlab.polygon([(x * SS, y * SS) for x, y in (px5(*p) for p in ring)], fill=k)
lab = np.array(labi)
assert len(regions) == 19 and set(regions) == set(AGR), regions
for nm, k in regions.items():  # 役場がその市町村の範囲に入っているか
    x, y = px5(*ADM['offices'][nm])
    assert lab[int(y * SS), int(x * SS)] == k, nm
share5 = {nm: AGR[nm]['chikusan'] / AGR[nm]['total'] * 100 for nm in regions}
CL5 = [(70, 101, 95, '70%以上'), (25, 70, 175, '25〜70%'), (0, 25, 238, '25%未満')]  # r3: 境を30%→25%に（芽室町だけが最下位の階級）
img = np.full(lab.shape, 255, np.uint8)
for nm, k in regions.items():
    img[lab == k] = next(gv for lo, hi, gv, _ in CL5 if lo <= share5[nm] < hi)
# 市町村界（ラベルが隣と違う画素）と、十勝の外周（太く）
diff = np.zeros(lab.shape, bool)
for sh in ((0, 1), (1, 0)):
    m = lab != np.roll(lab, sh, axis=(0, 1))
    diff |= m | np.roll(m, (-sh[0], -sh[1]), axis=(0, 1))
outer = diff & ((lab == 0) | (np.roll(lab, 1, 0) == 0) | (np.roll(lab, -1, 0) == 0) | (np.roll(lab, 1, 1) == 0) | (np.roll(lab, -1, 1) == 0))
outer = np.array(Image.fromarray(outer.astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(3))) > 0
img[diff] = 0
img[outer & ~(lab == 0)] = 0
im = Image.fromarray(img).resize((Wd5, H5), Image.LANCZOS)
arr = np.array(im.convert('RGB'))
# 十勝の外の海岸線（灰色の細線）
tokL = np.array(Image.fromarray((lab > 0).astype(np.uint8) * 255).resize((Wd5, H5), Image.NEAREST)) > 0
cst = edge_of(sea5) & ~tokL
arr[cst] = (120, 120, 120)
im = Image.fromarray(arr)
sc5 = 760 / im.width
im = im.resize((760, int(im.height * sc5)), Image.LANCZOS)
d = ImageDraw.Draw(im)
for full in ['帯広市', '士幌町', '更別村', '大樹町', '芽室町']:
    x, y = px5(*ADM['offices'][full])
    x, y = x * sc5, y * sc5
    d.ellipse((x - 7, y - 7, x + 7, y + 7), fill='white', outline='black', width=3)
    d.ellipse((x - 2, y - 2, x + 2, y + 2), fill='black')
    if full == '芽室町':  # 帯広市の記号と近いので左に置く
        tw = d.textbbox((0, 0), full, font=FS)[2]
        label(d, x - 11 - tw, y - 11, full, FS)
    else:
        label(d, x + 11, y - 11, full, FS)
x, y = px5(143.66, 42.30)
label(d, x * sc5, y * sc5, '太平洋', FS, box=False)
north(d, im.width - 34, 12)
scalebar(d, 22, im.height - 22, int(20000 / (mpp_at(z5, 42.9) / sc5)), '20km')
lx, ly = 12, 12
d.rectangle((lx, ly, lx + 232, ly + 34 + 26 * len(CL5) + 26), fill='white', outline='black', width=2)
d.text((lx + 8, ly + 6), '農業産出額に占める', font=FS, fill='black')
d.text((lx + 8, ly + 28), '畜産の割合', font=FS, fill='black')
for i, (lo, hi, gv, t) in enumerate(CL5):
    yy = ly + 56 + i * 26
    d.rectangle((lx + 8, yy, lx + 38, yy + 20), fill=(gv,) * 3, outline='black')
    d.text((lx + 46, yy + 1), t, font=FT, fill='black')
d.rectangle((0, 0, im.width - 1, im.height - 1), outline='black', width=2)
im.save(os.path.join(OUT, 'fig1b_share.png'))
info['share_classes'] = {nm: round(v, 1) for nm, v in share5.items()}
print('fig1b', im.size, info['share_classes'])

# ───────── 図2（問2）札内川流域の標高と断面線 ─────────
W2, S2, E2, N2 = 142.98, 42.66, 143.26, 42.93
z2 = 14
h2 = dem(z2, W2, S2, E2, N2)
k = 4
hd = shrink(h2, k)
mpp2 = mpp_at(z2, 42.8) * k
sh2 = hillshade(hd, mpp2)
b2 = [(0, 80, 252), (80, 120, 230), (120, 160, 205), (160, 200, 180), (200, 300, 150), (300, 9999, 110)]
cls = np.full(hd.shape, 255.0)
for lo, hi, gv in b2:
    cls[(hd >= lo) & (hd < hi)] = gv
img = cls * (0.55 + 0.45 * sh2)
wat2 = water(z2 - 1, W2, S2, E2, N2, hd.shape)
img[wat2] = 35
im = Image.fromarray(img.clip(0, 255).astype(np.uint8)).convert('RGB')
sc2 = 760 / im.width
im = im.resize((760, int(im.height * sc2)), Image.LANCZOS)
d = ImageDraw.Draw(im)


def px2(lon, lat):
    x, y = g.to_px(lon, lat, z2, W2, N2)
    return x / k * sc2, y / k * sc2


def el2(lon, lat, r=3):
    x, y = g.to_px(lon, lat, z2, W2, N2)
    return float(np.nanmedian(h2[int(y) - r:int(y) + r + 1, int(x) - r:int(x) + r + 1]))


PQ = {'P': (143.133, 42.697), 'Q': (143.190, 42.870)}
for t, (lon, lat) in PQ.items():
    x, y = px2(lon, lat)
    dot(d, x, y)
    e = el2(lon, lat)
    info[t] = round(e, 1)
    label(d, x + 12, y - 30, f'{t}（{round(e)}m）', FS)
R, S = (143.060, 42.830), (143.200, 42.750)
xr, yr = px2(*R)
xs_, ys_ = px2(*S)
d.line((xr, yr, xs_, ys_), fill='black', width=3)
label(d, xr - 28, yr - 26, 'R', FS)
label(d, xs_ + 8, ys_ - 4, 'S', FS)
x, y = px2(143.150, 42.732)
label(d, x + 10, y - 4, '札内川', FT)
north(d, im.width - 34, 12)
mpp2d = mpp2 / sc2
scalebar(d, 22, im.height - 22, int(5000 / mpp2d), '5km')
lx, ly = im.width - 190, im.height - 214
d.rectangle((lx, ly, im.width - 12, im.height - 12), fill='white', outline='black', width=2)
d.text((lx + 8, ly + 6), '標高', font=FS, fill='black')
for i, (lo, hi, gv) in enumerate(b2[::-1]):
    yy = ly + 30 + i * 26
    d.rectangle((lx + 8, yy, lx + 38, yy + 20), fill=(int(gv * 0.9),) * 3, outline='black')
    d.text((lx + 46, yy + 1), f'{lo}m以上' if hi > 5000 else (f'{hi}m未満' if lo == 0 else f'{lo}〜{hi}m'), font=FT, fill='black')
d.rectangle((0, 0, im.width - 1, im.height - 1), outline='black', width=2)
im.save(os.path.join(OUT, 'fig2_fan.png'))
# P–Q の距離（球面上）
def dist(a, b):
    la = math.radians((a[1] + b[1]) / 2)
    return math.hypot((b[0] - a[0]) * 111320 * math.cos(la), (b[1] - a[1]) * 110950)
info['PQ_km'] = round(dist(PQ['P'], PQ['Q']) / 1000, 2)
info['RS_km'] = round(dist(R, S) / 1000, 2)
info['PQ_px'] = round(math.dist(px2(*PQ['P']), px2(*PQ['Q'])), 1)
info['scale_5km_px'] = round(5000 / mpp2d, 1)
# 断面 R–S
n = 300
prof = []
for t in np.linspace(0, 1, n):
    lon = R[0] + (S[0] - R[0]) * t
    lat = R[1] + (S[1] - R[1]) * t
    prof.append(round(el2(lon, lat, 1), 1))
info['profile'] = prof
print('fig2', im.size, {k_: v for k_, v in info.items() if k_ != 'profile'})

# ───────── 図4（問3）新旧の空中写真 ─────────
W4, S4, E4, N4 = 143.115, 42.855, 143.205, 42.905
PTS4 = {'X': (143.1500, 42.8770), 'Y': (143.1528, 42.8849), 'Z': (143.1858, 42.8781)}
for layer, name, title in [('gazo1', 'fig4_1970s.png', '1970年代後半の写真'), ('seamlessphoto', 'fig4_now.png', '現在の写真'), ('std', 'fig4_map.png', '現在の地図')]:
    m = g.mosaic(layer, 15, W4, S4, E4, N4).convert('RGB')
    sc4 = 760 / m.width
    m = m.resize((760, int(m.height * sc4)), Image.LANCZOS)
    if layer == 'std':
        m = ImageOps.autocontrast(ImageOps.grayscale(m), cutoff=1).convert('RGB')
    d = ImageDraw.Draw(m)
    label(d, 10, 10, title, FS)
    # 1970年代の写真には地点記号を付けない（道路や区画の形から位置を同定させる）
    for t, (lon, lat) in (PTS4.items() if layer != 'gazo1' else []):
        x, y = g.to_px(lon, lat, 15, W4, N4)
        x, y = x * sc4, y * sc4
        dot(d, x, y, 6)
        label(d, x + 9, y - 28, t, FS)
    mpp4 = mpp_at(15, 42.88) / sc4
    scalebar(d, 24, m.height - 20, int(1000 / mpp4), '1km')
    north(d, m.width - 34, 10)
    d.rectangle((0, 0, m.width - 1, m.height - 1), outline='black', width=2)
    m.save(os.path.join(OUT, name))
print('fig4', m.size)
json.dump(info, open(os.path.join(OUT, 'profile.json'), 'w'), ensure_ascii=False)
