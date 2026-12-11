"""演習14 第1問　地図と地理情報（図法・統計地図・GIS）（大問1つ、解答番号1〜4）を組み立てる。
データ: tools/data/m14_q1_gis.json、tools/data/m14_q1_gis_ne.json.gz（tools/build_m14_q1_gis_data.py が作る）
図はすべて PIL で PNG に描き、base64 で埋め込む。
使い方: python3 tools/build_m14_q1_gis.py   （--png DIR を付けると図をPNGでも書き出す）
出力: practice/m14_q1_gis/index.html, key.json（kaisetsu.md は手で書く）
"""
import base64, gzip, io, json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from compress_images import compress_text  # noqa: E402

ROOT = os.path.join(HERE, '..')
OUT = os.path.join(ROOT, 'practice', 'm14_q1_gis')
os.makedirs(OUT, exist_ok=True)
STYLE = open(os.path.join(HERE, 'page_style.html'), encoding='utf-8').read()
D = json.load(open(os.path.join(HERE, 'data', 'm14_q1_gis.json'), encoding='utf-8'))
with gzip.open(os.path.join(HERE, 'data', 'm14_q1_gis_ne.json.gz'), 'rt', encoding='utf-8') as fp:
    GEO = json.load(fp)
PNGDIR = sys.argv[sys.argv.index('--png') + 1] if '--png' in sys.argv else None

FONT = '/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf'
SS = 2
R_KM = 6371.0088
LAND = (175, 175, 175)


def font(px):
    return ImageFont.truetype(FONT, int(px * SS))


_n = [0]


def png(img, width):
    img = img.resize((width, int(img.height * width / img.width)), Image.LANCZOS)
    _n[0] += 1
    if PNGDIR:
        os.makedirs(PNGDIR, exist_ok=True)
        img.save(os.path.join(PNGDIR, f'fig{_n[0]}.png'))
    buf = io.BytesIO()
    img.save(buf, 'PNG', optimize=True)
    return f'<img src="data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}" style="max-width:100%;height:auto;display:block;margin:8px auto" width="{width}" alt="">'


def label(d, xy, s, size=15, box=True, anchor='mm', pad=3):
    f = font(size)
    if box:
        l, t, r, b = d.textbbox(xy, s, font=f, anchor=anchor)
        d.rectangle((l - pad * SS, t - 2 * SS, r + pad * SS, b + 2 * SS), fill='white', outline='black', width=SS)
    d.text(xy, s, font=f, fill='black', anchor=anchor)


def text(d, xy, s, size=12, anchor='mm'):
    d.text(xy, s, font=font(size), fill='black', anchor=anchor)


# ---------------------------------------------------------------- 陸地のラスター（経緯度 0.2度）
RES = 0.1
_mw, _mh = int(360 / RES), int(180 / RES)
_m = Image.new('L', (_mw, _mh), 0)
_md = ImageDraw.Draw(_m)
for ring in GEO['land110']:
    _md.polygon([((x + 180) / RES, (90 - y) / RES) for x, y in ring], fill=255)
LANDMASK = np.array(_m) > 0


def is_land(lat, lon):
    i = np.clip(((90 - lat) / RES).astype(int), 0, _mh - 1)
    j = np.clip((((lon + 180) % 360) / RES).astype(int), 0, _mw - 1)
    return LANDMASK[i, j]


def paint(mask):
    """陸地を灰色、海を白にし、海岸線を黒で描いたRGB画像。mask: True=陸, None=範囲外"""
    h, w = mask.shape
    a = np.full((h, w, 3), 255, np.uint8)
    a[mask] = LAND
    edge = mask & ~(np.roll(mask, 1, 0) & np.roll(mask, -1, 0) & np.roll(mask, 1, 1) & np.roll(mask, -1, 1))
    a[edge] = (60, 60, 60)
    return a


def dashed(d, pts, width, dash=6, gap=5):
    acc, on = 0.0, True
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        seg = math.hypot(x1 - x0, y1 - y0)
        if on:
            d.line((x0, y0, x1, y1), fill='black', width=width)
        acc += seg
        if acc > (dash if on else gap) * SS:
            acc, on = 0.0, not on


# ---------------------------------------------------------------- 図1 正距方位図法（Ｐ中心）
P = D['q1']['P']
Qp = D['q1']['Q']


def aeqd_inv(x, y, lat0, lon0):
    """正距方位図法の逆変換。x,y は中心からの距離（ラジアン）"""
    c = np.hypot(x, y)
    la0, lo0 = math.radians(lat0), math.radians(lon0)
    with np.errstate(invalid='ignore', divide='ignore'):
        sinc = np.sin(c)
        lat = np.arcsin(np.cos(c) * math.sin(la0) + np.where(c > 0, y * sinc * math.cos(la0) / np.where(c > 0, c, 1), 0))
        lon = lo0 + np.arctan2(x * sinc, c * math.cos(la0) * np.cos(c) - y * math.sin(la0) * sinc)
    return np.degrees(lat), (np.degrees(lon) + 180) % 360 - 180


def aeqd_fwd(lat, lon, lat0, lon0):
    la, lo, la0, lo0 = map(math.radians, (lat, lon, lat0, lon0))
    c = math.acos(max(-1, min(1, math.sin(la0) * math.sin(la) + math.cos(la0) * math.cos(la) * math.cos(lo - lo0))))
    az = math.atan2(math.sin(lo - lo0) * math.cos(la), math.cos(la0) * math.sin(la) - math.sin(la0) * math.cos(la) * math.cos(lo - lo0))
    return c * math.sin(az), c * math.cos(az)


def fig1():
    S_ = 680 * SS
    rad = S_ / 2 - 16 * SS
    yy, xx = np.mgrid[0:S_, 0:S_]
    X = (xx - S_ / 2) / rad * math.pi
    Y = -(yy - S_ / 2) / rad * math.pi
    inside = np.hypot(X, Y) <= math.pi
    lat, lon = aeqd_inv(X, Y, *P)
    m = is_land(np.nan_to_num(lat), np.nan_to_num(lon)) & inside
    a = paint(m)
    a[~inside] = 255
    img = Image.fromarray(a)
    d = ImageDraw.Draw(img)
    cx = cy = S_ / 2
    # 距離の円（5,000km ごと）
    for km in (5000, 10000, 15000):
        r = km / (math.pi * R_KM) * rad
        pts = [(cx + r * math.cos(t), cy + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 400)]
        dashed(d, pts, SS)
        label(d, (cx + r * math.cos(math.radians(38)), cy + r * math.sin(math.radians(38))), f'{km:,}km', 11, pad=2)
    d.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), outline='black', width=2 * SS)
    # 赤道
    pts = []
    for lo in np.arange(-180, 180.5, 1.0):
        x, y = aeqd_fwd(0, lo, *P)
        pts.append((cx + x / math.pi * rad, cy - y / math.pi * rad))
    dashed(d, pts, SS, dash=2, gap=3)
    # 最短経路（直線）
    qx, qy = aeqd_fwd(*Qp, *P)
    q = (cx + qx / math.pi * rad, cy - qy / math.pi * rad)
    d.line((cx, cy, q[0], q[1]), fill='black', width=3 * SS)
    for (x, y), s, off in (((cx, cy), 'Ｐ', (16, 14)), (q, 'Ｑ', (-16, 14))):
        d.ellipse((x - 5 * SS, y - 5 * SS, x + 5 * SS, y + 5 * SS), fill='black')
        label(d, (x + off[0] * SS, y + off[1] * SS), s, 15)
    # 北の方向
    d.line((cx, cy - 22 * SS, cx, cy - 60 * SS), fill='black', width=2 * SS)
    d.polygon([(cx, cy - 66 * SS), (cx - 5 * SS, cy - 54 * SS), (cx + 5 * SS, cy - 54 * SS)], fill='black')
    label(d, (cx + 14 * SS, cy - 62 * SS), '北', 12, box=False)
    return png(img, 680)


# ---------------------------------------------------------------- 図2 メルカトル図法と線ア〜エ
def my(lat):
    return math.degrees(math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)))


def fig2():
    W0, E0, S0, N0 = -100.0, 60.0, 15.0, 80.0
    kx = 4.6 * SS  # 経度1度あたりの画素
    Wp = int((E0 - W0) * kx)
    Hp = int((my(N0) - my(S0)) * kx)
    yy, xx = np.mgrid[0:Hp, 0:Wp]
    lon = W0 + xx / kx
    yv = my(N0) - yy / kx
    lat = np.degrees(2 * np.arctan(np.exp(np.radians(yv))) - np.pi / 2)
    img = Image.fromarray(paint(is_land(lat, lon)))
    d = ImageDraw.Draw(img)

    def XY(la, lo):
        return (lo - W0) * kx, (my(N0) - my(la)) * kx
    for lo in range(-100, 61, 20):
        x, _ = XY(0, lo)
        d.line((x, 0, x, Hp), fill=(120, 120, 120), width=1)
    for la in (20, 40, 60, 70):
        _, y = XY(la, 0)
        d.line((0, y, Wp, y), fill=(120, 120, 120), width=1)
    lon_r = D['q1']['route_lon']
    labs = {'south': ('ア', 0.45), 'rhumb': ('イ', 0.56), 'gc': ('ウ', 0.62), 'north': ('エ', 0.52)}
    for key in ('south', 'rhumb', 'gc', 'north'):
        lat_r = D['q1']['routes'][key]['lat']
        pts = [XY(a, b) for a, b in zip(lat_r, lon_r)]
        d.line(pts, fill='black', width=3 * SS if key != 'rhumb' else 3 * SS)
        s, t = labs[key]
        i = int(t * (len(pts) - 1))
        x, y = pts[i]
        dy = {'south': 16, 'rhumb': 14, 'gc': -16, 'north': -16}[key]
        label(d, (x, y + dy * SS), s, 15)
    for (la, lo), s, off in ((P, 'Ｐ', (14, 14)), (Qp, 'Ｑ', (-4, 18))):
        x, y = XY(la, lo)
        d.ellipse((x - 5 * SS, y - 5 * SS, x + 5 * SS, y + 5 * SS), fill='black')
        label(d, (x + off[0] * SS, y + off[1] * SS), s, 15)
    full = Image.new('RGB', (Wp + 46 * SS, Hp + 26 * SS), 'white')
    full.paste(img, (0, 0))
    fd = ImageDraw.Draw(full)
    fd.rectangle((0, 0, Wp - 1, Hp - 1), outline='black', width=2 * SS)
    for lo in range(-100, 61, 20):
        x, _ = XY(0, lo)
        text(fd, (min(max(x, 22 * SS), Wp - 14 * SS), Hp + 12 * SS), f'{abs(lo)}°{"W" if lo < 0 else ("E" if lo > 0 else "")}', 11)
    for la in (20, 40, 60, 70):
        _, y = XY(la, 0)
        text(fd, (Wp + 6 * SS, y), f'{la}°N', 11, anchor='lm')
    return png(full, 740)


# ---------------------------------------------------------------- 図3 島Ａ〜Ｃ（メルカトル図法、同じ縮尺）
ISL = GEO['islands50']
ORDER = (('Ａ', 'hokkaido'), ('Ｂ', 'java'), ('Ｃ', 'iceland'))


def island_panel(key, kx, mark):
    ring = np.array(ISL[key])
    lo0, lo1 = math.floor(ring[:, 0].min()) - 0.5, math.ceil(ring[:, 0].max()) + 0.5
    la0, la1 = math.floor(ring[:, 1].min()), math.ceil(ring[:, 1].max())
    la0 -= 0.4
    la1 += 0.4
    Wp = int((lo1 - lo0) * kx)
    Hp = int((my(la1) - my(la0)) * kx)
    img = Image.new('RGB', (Wp, Hp), 'white')
    d = ImageDraw.Draw(img)

    def XY(la, lo):
        return (lo - lo0) * kx, (my(la1) - my(la)) * kx
    d.polygon([XY(b, a) for a, b in ring], fill=LAND, outline=(40, 40, 40))
    for la in range(int(math.ceil(la0)), int(math.floor(la1)) + 1):
        _, y = XY(la, 0)
        d.line((0, y, Wp, y), fill='black', width=1)
        hemi = 'N' if la > 0 else 'S'
        text(d, (Wp + 4 * SS, y), f'{abs(la)}°{hemi}', 10, anchor='lm')
    for lo in range(int(math.ceil(lo0)), int(math.floor(lo1)) + 1):
        if lo % 2:
            continue
        x, _ = XY(0, lo)
        d.line((x, 0, x, Hp), fill=(150, 150, 150), width=1)
    d.rectangle((0, 0, Wp - 1, Hp - 1), outline='black', width=SS)
    out = Image.new('RGB', (Wp + 40 * SS, Hp + 34 * SS), 'white')
    out.paste(img, (0, 28 * SS))
    od = ImageDraw.Draw(out)
    text(od, (Wp / 2, 12 * SS), mark, 16)
    for la in range(int(math.ceil(la0)), int(math.floor(la1)) + 1):
        y = (my(la1) - my(la)) * kx + 28 * SS
        hemi = 'N' if la > 0 else 'S'
        text(od, (Wp + 4 * SS, y), f'{abs(la)}°{hemi}', 10, anchor='lm')
    return out


def fig3():
    kx = 24 * SS
    ims = [island_panel(k, kx, m) for m, k in ORDER]
    Hm = max(i.height for i in ims)
    W_ = sum(i.width for i in ims) + 16 * SS * (len(ims) - 1)
    full = Image.new('RGB', (W_, Hm + 26 * SS), 'white')
    x = 0
    for im in ims:
        full.paste(im, (x, Hm - im.height))
        x += im.width + 16 * SS
    d = ImageDraw.Draw(full)
    text(d, (W_ / 2, Hm + 14 * SS), '黒い横線は緯線（1度ごと）、灰色の縦線は経線（2度ごと）', 11)
    return png(full, 740)


# ---------------------------------------------------------------- 図4 南アメリカの統計地図
ST = D['q3']['stats_2024']
CENTER = {  # 円を置く位置（国土のほぼ中央、経度・緯度）
    'BRA': (-51, -10), 'COL': (-73.5, 4), 'ARG': (-65, -35), 'PER': (-75, -9.5), 'VEN': (-66, 7.5),
    'CHL': (-70.5, -30), 'ECU': (-78.5, -1.5), 'BOL': (-64.5, -17), 'PRY': (-58.5, -23.3), 'URY': (-56, -32.8),
    'GUY': (-58.8, 5), 'SUR': (-55.8, 4.1)}
GREYS = [235, 190, 130, 60]


def classes(v, br):
    return int(np.digitize([v], br)[0])


def sa_panel(kind, mark):
    W0, E0, S0, N0 = -83.0, -33.0, -56.5, 13.5
    kx = 4.4 * SS
    cosf = math.cos(math.radians(20))
    Wp = int((E0 - W0) * kx * cosf)
    Hp = int((N0 - S0) * kx)
    img = Image.new('RGB', (Wp, Hp), 'white')
    d = ImageDraw.Draw(img)

    def XY(lo, la):
        return (lo - W0) * kx * cosf, (N0 - la) * kx
    hatch = Image.new('RGB', (Wp, Hp), 'white')
    hd = ImageDraw.Draw(hatch)
    for i in range(-Hp, Wp, 4 * SS):
        hd.line((i, Hp, i + Hp, 0), fill=(70, 70, 70), width=SS)
    for f in GEO['sa110']:
        iso, ring = f['iso'], [XY(x, y) for x, y in f['ring']]
        if kind == 'pop' or iso not in ST:
            fill = 'white'
        else:
            v = ST[iso]['EN.POP.DNST'] if kind == 'dens' else ST[iso]['SP.URB.TOTL.IN.ZS']
            br = [10, 20, 40] if kind == 'dens' else [70, 80, 90]
            fill = (GREYS[classes(v, br)],) * 3
        if kind != 'pop' and iso not in ST:
            mk = Image.new('L', (Wp, Hp), 0)
            ImageDraw.Draw(mk).polygon(ring, fill=255)
            img.paste(hatch, (0, 0), mk)
            d.polygon(ring, outline='black')
        else:
            d.polygon(ring, fill=fill, outline='black')
    for f in GEO['sa110']:
        d.line([XY(x, y) for x, y in f['ring']] + [XY(*f['ring'][0])], fill='black', width=SS)
    if kind == 'pop':
        kr = 40 * SS / math.sqrt(2.2e8)
        for iso in sorted(ST, key=lambda c: -ST[c]['SP.POP.TOTL']):
            x, y = XY(*CENTER[iso])
            r = kr * math.sqrt(ST[iso]['SP.POP.TOTL'])
            d.ellipse((x - r, y - r, x + r, y + r), fill=(150, 150, 150), outline='black', width=SS)
    d.rectangle((0, 0, Wp - 1, Hp - 1), outline='black', width=SS)
    out = Image.new('RGB', (Wp, Hp + 30 * SS), 'white')
    out.paste(img, (0, 30 * SS))
    text(ImageDraw.Draw(out), (Wp / 2, 14 * SS), mark, 16)
    return out


def fig4():
    ims = [sa_panel('pop', 'ア'), sa_panel('dens', 'イ'), sa_panel('urb', 'ウ')]
    gap = 14 * SS
    W_ = sum(i.width for i in ims) + gap * 2
    H_ = ims[0].height + 84 * SS
    full = Image.new('RGB', (W_, H_), 'white')
    x = 0
    for im in ims:
        full.paste(im, (x, 0))
        x += im.width + gap
    d = ImageDraw.Draw(full)
    y0 = ims[0].height + 10 * SS
    # 円の凡例
    kr = 40 * SS / math.sqrt(2.2e8)
    cx = 30 * SS
    for v, s in ((1e8, '1億人'), (3e7, '3,000万人'), (5e6, '500万人')):
        r = kr * math.sqrt(v)
        d.ellipse((cx - r, y0 + 30 * SS - r, cx + r, y0 + 30 * SS + r), fill=(150, 150, 150), outline='black', width=SS)
        text(d, (cx, y0 + 30 * SS + 31 * SS), s, 10)
        cx += 2 * r + 34 * SS
    # 階級の凡例
    lx = ims[0].width + gap + 10 * SS
    for i, gco in enumerate(GREYS):
        bx = lx + i * 46 * SS
        d.rectangle((bx, y0 + 8 * SS, bx + 30 * SS, y0 + 24 * SS), fill=(gco,) * 3, outline='black', width=SS)
    text(d, (lx, y0 + 36 * SS), '← 値が小さい', 11, anchor='lm')
    text(d, (lx + 4 * 46 * SS - 16 * SS, y0 + 36 * SS), '値が大きい →', 11, anchor='rm')
    bx = lx + 4 * 46 * SS + 10 * SS
    hatch = Image.new('RGB', (30 * SS, 16 * SS), 'white')
    hd = ImageDraw.Draw(hatch)
    for i in range(-16 * SS, 30 * SS, 4 * SS):
        hd.line((i, 16 * SS, i + 16 * SS, 0), fill=(70, 70, 70), width=SS)
    full.paste(hatch, (int(bx), int(y0 + 8 * SS)))
    d.rectangle((bx, y0 + 8 * SS, bx + 30 * SS, y0 + 24 * SS), outline='black', width=SS)
    text(d, (bx + 36 * SS, y0 + 16 * SS), '資料なし', 11, anchor='lm')
    text(d, (lx, y0 + 54 * SS), 'イ・ウは、それぞれの指標の値によって国を4つの階級に分けて示した。', 11, anchor='lm')
    return png(full, 740)


# ---------------------------------------------------------------- 図5・図6 標高と傾斜（約100m四方の区画）
G4 = D['q4']
EL = np.array(G4['elev_m'])
SLP = np.array(G4['slope_deg'])
R0, R1, C0, C1 = 10, 46, 14, 54           # 図に使う区画の範囲
PTS = {'ア': (21, 33), 'イ': (17, 30), 'ウ': (33, 36), 'エ': (37, 33)}
STN = (31, 40)
CELL_M = G4['cell_m']
E_BR, E_G = [60, 80, 100], [255, 200, 145, 85]
S_BR, S_G = [3, 8], [255, 175, 60]


def gis_panel(arr, br, greys, title):
    cs = 9 * SS
    nr, nc = R1 - R0, C1 - C0
    sub = arr[R0:R1, C0:C1]
    idx = np.digitize(sub, br)
    g = np.array(greys, np.uint8)[idx]
    img = Image.fromarray(g).resize((nc * cs, nr * cs), Image.NEAREST).convert('RGB')
    d = ImageDraw.Draw(img)

    def XY(r, c):
        return (c - C0 + 0.5) * cs, (r - R0 + 0.5) * cs
    for k_, (r, c) in PTS.items():
        x, y = XY(r, c)
        d.ellipse((x - 4 * SS, y - 4 * SS, x + 4 * SS, y + 4 * SS), fill='black', outline='white', width=SS)
        label(d, (x + 13 * SS, y - 11 * SS), k_, 13, pad=2)
    x, y = XY(*STN)
    d.rectangle((x - 5 * SS, y - 5 * SS, x + 5 * SS, y + 5 * SS), fill='white', outline='black', width=2 * SS)
    d.rectangle((x - 2 * SS, y - 2 * SS, x + 2 * SS, y + 2 * SS), fill='black')
    label(d, (x + 13 * SS, y + 12 * SS), 'Ｓ', 13, pad=2)
    # 縮尺 1km
    px1k = 1000 / CELL_M * cs
    x0, y0 = 10 * SS, nr * cs - 14 * SS
    d.rectangle((x0 - 4 * SS, y0 - 20 * SS, x0 + px1k + 8 * SS, y0 + 6 * SS), fill='white')
    d.line((x0, y0, x0 + px1k, y0), fill='black', width=2 * SS)
    for xx in (x0, x0 + px1k / 2, x0 + px1k):
        d.line((xx, y0 - 5 * SS, xx, y0), fill='black', width=2 * SS)
    text(d, (x0, y0 - 13 * SS), '0', 10)
    text(d, (x0 + px1k, y0 - 13 * SS), '1km', 10)
    # 方位
    nx, ny = nc * cs - 16 * SS, 12 * SS
    d.rectangle((nx - 10 * SS, ny - 6 * SS, nx + 10 * SS, ny + 30 * SS), fill='white')
    d.polygon([(nx, ny), (nx - 5 * SS, ny + 12 * SS), (nx + 5 * SS, ny + 12 * SS)], fill='black')
    text(d, (nx, ny + 22 * SS), '北', 11)
    d.rectangle((0, 0, nc * cs - 1, nr * cs - 1), outline='black', width=2 * SS)
    out = Image.new('RGB', (img.width, img.height + 28 * SS), 'white')
    out.paste(img, (0, 28 * SS))
    text(ImageDraw.Draw(out), (img.width / 2, 13 * SS), title, 14)
    return out


def legend(items, width):
    lg = Image.new('RGB', (width, 26 * SS), 'white')
    d = ImageDraw.Draw(lg)
    x = 6 * SS
    for t, gco in items:
        d.rectangle((x, 6 * SS, x + 18 * SS, 20 * SS), fill=(gco,) * 3, outline='black', width=SS)
        d.text((x + 22 * SS, 13 * SS), t, font=font(11), fill='black', anchor='lm')
        x += 22 * SS + int(d.textlength(t, font=font(11))) + 12 * SS
    return lg


def fig56():
    a = gis_panel(EL, E_BR, E_G, '図5　標高')
    b = gis_panel(SLP, S_BR, S_G, '図6　傾斜')
    la = legend([('60m未満', E_G[0]), ('60〜80', E_G[1]), ('80〜100', E_G[2]), ('100m以上', E_G[3])], a.width)
    lb = legend([('3度未満', S_G[0]), ('3〜8度', S_G[1]), ('8度以上', S_G[2])], b.width)
    gap = 16 * SS
    full = Image.new('RGB', (a.width + b.width + gap, a.height + la.height), 'white')
    full.paste(a, (0, 0))
    full.paste(b, (a.width + gap, 0))
    full.paste(la, (0, a.height))
    full.paste(lb, (a.width + gap, b.height))
    return png(full, 740)


# ---------------------------------------------------------------- ページ
nums = ['①', '②', '③', '④', '⑤', '⑥']


def choices(head, rows):
    t = '<table class="ch"><tr><th></th>' + ''.join(f'<th>{nums[i]}</th>' for i in range(len(rows[0]))) + '</tr>'
    for h_, r in zip(head, rows):
        t += f'<tr><th>{h_}</th>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>'
    return t + '</table>'


def mark(n):
    return f'<span class="mark">{n}</span>'


IS = D['q2']['islands']
REL = {m: IS[k]['merc_rel_iceland100'] for m, k in ORDER}
ORDERS = ['Ａ→Ｂ→Ｃ', 'Ａ→Ｃ→Ｂ', 'Ｂ→Ａ→Ｃ', 'Ｂ→Ｃ→Ａ', 'Ｃ→Ａ→Ｂ', 'Ｃ→Ｂ→Ａ']
COS = [(0, 1.00), (10, 0.98), (20, 0.94), (30, 0.87), (40, 0.77), (45, 0.71), (50, 0.64), (60, 0.50), (65, 0.42), (70, 0.34)]

html = f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>演習14 第1問 地図と地理情報</title>
{STYLE}
<style>u{{text-decoration:none;border-bottom:1.5px solid #000}} table.cos td,table.cos th{{padding:2px 6px;font-size:13px}}</style>
</head><body><main>
<h1>第1問　地図と地理情報（配点 13）</h1>
<p class="meta">解答番号 1 〜 4 ／ 目標 8分 ／ 演習14</p>
<p class="lead">地図は、図法や表現方法によって、同じ地域でも見え方が大きく変わる。地図と地理情報に関する次の問い（問1〜4）に答えよ。</p>

<section>
<p><span class="q">問1</span>　次の図1は、地点Ｐを中心とした正距方位図法で描いた世界地図であり、図中の直線はＰから地点Ｑへの最短経路を示している。図2は、同じＰとＱをメルカトル図法で描いた地図に、線ア〜エを示したものである。図1の最短経路を図2に描いたものとして最も適当なものを、後の①〜④のうちから一つ選べ。{mark(1)}</p>
<p class="figtitle">図1</p>
{fig1()}
<p class="src">破線の円はＰからの距離（5,000kmごと）、細かい破線は赤道を示す。外側の円はＰの対蹠点（地球の反対側の点）にあたる。Natural Earthにより作成。</p>
<p class="figtitle">図2</p>
{fig2()}
<p class="src">Natural Earthにより作成。</p>
<ol class="opts"><li>①　ア</li><li>②　イ</li><li>③　ウ</li><li>④　エ</li></ol>
</section>

<section>
<p><span class="q">問2</span>　次の図3は、メルカトル図法で描いた世界地図から、三つの島Ａ〜Ｃを同じ縮尺で切り出して並べたものであり、表1は、図3の地図上で測ったＡ〜Ｃの面積を示したものである。図3・表1と後の会話文をもとに、Ａ〜Ｃを実際の面積が大きい順に並べたものとして最も適当なものを、後の①〜⑥のうちから一つ選べ。{mark(2)}</p>
<p class="figtitle">図3</p>
{fig3()}
<p class="src">Natural Earthにより作成。</p>
<p class="figtitle">表1　図3の地図上で測った面積</p>
<table><tr><th></th><th>Ａ</th><th>Ｂ</th><th>Ｃ</th></tr>
<tr><th>地図上の面積（Ｃを100とした値）</th><td>{REL['Ａ']:.1f}</td><td>{REL['Ｂ']:.1f}</td><td>{REL['Ｃ']:.0f}</td></tr></table>
<div class="memo">ユウキ：図3では、Ｃの島がとても大きく見えるね。<br>
先生：メルカトル図法では、緯度φの地点の付近は、東西方向にも南北方向にも、赤道上と比べて長さが 1/cosφ 倍に引き伸ばされて描かれます。図3の緯線から各島のおよその緯度を読み取り、表1の値を実際の面積の比に直してみましょう。下の表2も使ってください。</div>
<p class="figtitle">表2　cosφ の値</p>
<table class="cos"><tr><th>φ</th>{''.join(f'<td>{a}°</td>' for a, _ in COS)}</tr><tr><th>cosφ</th>{''.join(f'<td>{b:.2f}</td>' for _, b in COS)}</tr></table>
{choices(['実際の面積が大きい順'], [ORDERS])}
</section>

<section>
<p><span class="q">問3</span>　統計地図では、人口などの絶対値は図形表現図で、人口密度などの相対値は階級区分図で表すことが多い。次の図4のアは、南アメリカの国々の人口を円の面積で示した図形表現図であり、イとウは、人口密度と都市人口率（総人口に占める都市人口の割合）のいずれかを示した階級区分図である。人口密度を示した図と、下の文中の空欄Ｙに当てはまる数値との組合せとして最も適当なものを、後の①〜④のうちから一つ選べ。{mark(3)}</p>
<p class="figtitle">図4</p>
{fig4()}
<p class="src">統計年次は2024年。World Bankの資料により作成。</p>
<p class="memo">アで円が最も大きい国の人口は、円が2番目に大きい国の人口の約（　Ｙ　）倍である。</p>
{choices(['人口密度を示した図', 'Ｙ'], [['イ', 'イ', 'ウ', 'ウ'], ['2', '4', '2', '4']])}
</section>

<section>
<p><span class="q">問4</span>　高校生のハルカさんたちは、大きな川の流域で、洪水のときの避難場所の候補地をGIS（地理情報システム）を使って探した。次の図5と図6は、その地域を約100m四方の区画に分けて、区画ごとの標高と傾斜を示したものである。後の会話文中の条件をすべて満たす地点を、図5・図6中のア〜エのうちから一つ選べ。{mark(4)}</p>
{fig56()}
<p class="src">図5・図6の範囲は同じ。傾斜は、図5のもとになった標高のデータから、区画ごとに計算した。地点Ｓは鉄道の駅。AWS Terrain Tilesにより作成。</p>
<div class="memo">ハルカ：候補地の条件は次の三つにしたよ。<br>
　（条件1）川沿いの低地より十分に高い、標高80m以上の土地であること。<br>
　（条件2）大勢の人が集まれるように、傾斜が3度未満の平らな土地であること。<br>
　（条件3）駅Ｓから歩いて行けるように、Ｓからの直線距離が1.5km以内であること。<br>
ソウタ：図5と図6を重ね合わせて、三つの条件をすべて満たす区画を探せばいいね。条件3は、縮尺を使って距離を測ろう。</div>
<ol class="opts"><li>①　ア</li><li>②　イ</li><li>③　ウ</li><li>④　エ</li></ol>
</section>
</main></body></html>
'''
html = compress_text(html)
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(html)
key = {'title': '第1問　地図と地理情報', 'dai': 1, 'start': 1, 'keys': [3, 4, 2, 1], 'points': [3, 3, 3, 4], 'n': [4, 6, 4, 4]}
json.dump(key, open(os.path.join(OUT, 'key.json'), 'w', encoding='utf-8'), ensure_ascii=False)

# 確認用の数値
if '--check' in sys.argv:
    for k_, (r, c) in PTS.items():
        dist = math.hypot(r - STN[0], c - STN[1]) * CELL_M
        print(k_, 'elev', EL[r, c], 'slope', SLP[r, c], 'dist_m', round(dist))
    for m, k in ORDER:
        la = (IS[k]['lat_min'] + IS[k]['lat_max']) / 2
        print(m, k, 'mid lat', la, 'rel', REL[m], 'x cos2', round(REL[m] * math.cos(math.radians(la)) ** 2, 2), 'x cos', round(REL[m] * math.cos(math.radians(la)), 2))
print('wrote', OUT, len(html) // 1024, 'KB')
