"""演習14 第6問　アメリカ合衆国の地誌（大問1つ、解答番号26〜30）を組み立てる。
データ:
  tools/data/m14_q6_usa_dem.json, tools/data/m14_q6_usa/map_z5.npz  AWS Terrain Tiles の断面と地図の標高（tools/build_m14_q6_usa_dem.py）
  tools/data/m14_q6_usa_ghcn.json   NOAA GHCN-Daily の月平均気温・月降水量 1991〜2020年（tools/build_m14_q6_usa_ghcn.py）
  tools/data/m14_q6_usa_geo.json    Natural Earth 50m の州境・国境・湖（tools/build_m14_q6_usa_data.py）
  tools/data/m14_q6_usa_facts.json  州の人口（Census Bureau）と農業（USDA 2022年農業センサス）の値と出典（同上）
図はすべて PIL で PNG に描き、base64 で埋め込む。地図はアルベルス正積円錐図法（標準緯線 北緯29.5度・45.5度、中央経線 西経96度）。
使い方: python3 tools/build_m14_q6_usa.py
出力: practice/m14_q6_usa/index.html, key.json（kaisetsu.md は手で書く）
"""
import base64, io, json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gsi_tiles as g  # noqa: E402  読むだけ（deg2num）
from compress_images import compress_text  # noqa: E402

ROOT = os.path.join(HERE, '..')
OUT = os.path.join(ROOT, 'practice', 'm14_q6_usa')
os.makedirs(OUT, exist_ok=True)
STYLE = open(os.path.join(HERE, 'page_style.html'), encoding='utf-8').read()
D = os.path.join(HERE, 'data')
GH = json.load(open(os.path.join(D, 'm14_q6_usa_ghcn.json'), encoding='utf-8'))['stations']
DEM = json.load(open(os.path.join(D, 'm14_q6_usa_dem.json'), encoding='utf-8'))
GEO = json.load(open(os.path.join(D, 'm14_q6_usa_geo.json'), encoding='utf-8'))
FACTS = json.load(open(os.path.join(D, 'm14_q6_usa_facts.json'), encoding='utf-8'))
HM = np.load(os.path.join(D, 'm14_q6_usa', 'map_z5.npz'))['elev'].astype(np.float32)

FONT = '/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf'
SS = 2


def font(px):
    return ImageFont.truetype(FONT, int(px * SS))


def png(img, width):
    img = img.resize((width, int(img.height * width / img.width)), Image.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, 'PNG', optimize=True)
    return f'<img src="data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}" style="max-width:100%;height:auto;display:block;margin:8px auto" width="{width}" alt="">'


def label(d, xy, s, size=15, box=True, anchor='mm', fill='black'):
    f = font(size)
    if box:
        l, t, r, b = d.textbbox(xy, s, font=f, anchor=anchor)
        d.rectangle((l - 3 * SS, t - 2 * SS, r + 3 * SS, b + 2 * SS), fill='white')
    d.text(xy, s, font=f, fill=fill, anchor=anchor)


# ---------------------------------------------------------------- 投影（アルベルス正積円錐図法、球）
P1, P2, LAT0, LON0 = map(math.radians, (29.5, 45.5, 23.0, -96.0))
NN = (math.sin(P1) + math.sin(P2)) / 2
CC = math.cos(P1) ** 2 + 2 * NN * math.sin(P1)
RHO0 = math.sqrt(CC - 2 * NN * math.sin(LAT0)) / NN


def alb(lon, lat):
    lon = np.radians(lon); lat = np.radians(lat)
    rho = np.sqrt(CC - 2 * NN * np.sin(lat)) / NN
    th = NN * (lon - LON0)
    return rho * np.sin(th), RHO0 - rho * np.cos(th)


def ialb(x, y):
    rho = np.sqrt(x ** 2 + (RHO0 - y) ** 2)
    th = np.arctan2(x, RHO0 - y)
    lat = np.arcsin(np.clip((CC - (rho * NN) ** 2) / (2 * NN), -1, 1))
    return np.degrees(th / NN + LON0), np.degrees(lat)


class Frame:
    """経緯度の範囲を、幅 W（描画の画素）の画像に収める"""

    def __init__(self, w, s, e, n, W, pad=0.02):
        lons = np.r_[np.linspace(w, e, 50), np.linspace(w, e, 50), np.full(50, w), np.full(50, e)]
        lats = np.r_[np.full(50, s), np.full(50, n), np.linspace(s, n, 50), np.linspace(s, n, 50)]
        x, y = alb(lons, lats)
        self.x0, self.x1, self.y0, self.y1 = x.min(), x.max(), y.min(), y.max()
        dx = (self.x1 - self.x0) * pad
        self.x0 -= dx; self.x1 += dx
        dy = (self.y1 - self.y0) * pad
        self.y0 -= dy; self.y1 += dy
        self.k = W / (self.x1 - self.x0)
        self.W, self.H = W, int((self.y1 - self.y0) * self.k)

    def px(self, lon, lat):
        x, y = alb(np.asarray(lon, float), np.asarray(lat, float))
        return (x - self.x0) * self.k, (self.y1 - y) * self.k

    def grid(self):
        xs = self.x0 + (np.arange(self.W) + 0.5) / self.k
        ys = self.y1 - (np.arange(self.H) + 0.5) / self.k
        X, Y = np.meshgrid(xs, ys)
        return ialb(X, Y)


def poly(fr, ring):
    a = np.array(ring)
    x, y = fr.px(a[:, 0], a[:, 1])
    return list(zip(x.tolist(), y.tolist()))


def us_mask(fr):
    m = Image.new('L', (fr.W, fr.H), 0)
    d = ImageDraw.Draw(m)
    for s in GEO['states'].values():
        for r in s['rings']:
            d.polygon(poly(fr, r), fill=255)
    return np.array(m) > 0


def draw_base(fr, d, state_w=1, country_w=2):
    for a3, rr in GEO['countries'].items():
        if a3 == 'USA':
            continue
        for r in rr:
            d.polygon(poly(fr, r), outline=(90, 90, 90), width=country_w * SS // 2 or 1)
    for s in GEO['states'].values():
        for r in s['rings']:
            d.line(poly(fr, r) + poly(fr, r)[:1], fill=(80, 80, 80), width=state_w * SS)


def draw_lakes(fr, d):
    for lk in GEO['lakes']:
        d.polygon(poly(fr, lk['ring']), fill='white', outline=(60, 60, 60), width=SS)


def dem_at(lon, lat):
    m = DEM['map']
    x0, y0 = g.deg2num(m['w'], m['n'], m['zoom'])
    xx = np.empty_like(lon); yy = np.empty_like(lat)
    n = 2 ** m['zoom']
    xx = (lon + 180) / 360 * n
    yy = (1 - np.arcsinh(np.tan(np.radians(lat))) / np.pi) / 2 * n
    ix = np.clip(((xx - x0) * 256).astype(int), 0, HM.shape[1] - 1)
    iy = np.clip(((yy - y0) * 256).astype(int), 0, HM.shape[0] - 1)
    return HM[iy, ix]


# ---------------------------------------------------------------- 図1 地形の地図
BINS = [200, 500, 1000, 2000, 3000]
GRAY = [240, 220, 198, 168, 130, 90]
FR1 = Frame(-125.0, 24.5, -66.5, 49.5, 760 * SS)
ST_PTS = {'Ａ': 'サンフランシスコ', 'Ｂ': 'リノ', 'Ｃ': 'デンヴァー'}


def fig1():
    fr = FR1
    lon, lat = fr.grid()
    h = dem_at(lon, lat)
    idx = np.digitize(h, BINS)
    a = np.array(GRAY, np.uint8)[idx]
    mask = us_mask(fr)
    a[~mask] = 255
    img = Image.fromarray(a, 'L').convert('RGB')
    d = ImageDraw.Draw(img)
    draw_lakes(fr, d)
    draw_base(fr, d)
    # 経緯線（細い破線）
    for la in (30, 40):
        pts = poly(fr, [[lo, la] for lo in np.arange(-125, -66, 0.5)])
        for i in range(0, len(pts) - 1, 2):
            d.line(pts[i:i + 2], fill=(120, 120, 120), width=SS)
        x, y = pts[0]
        label(d, (x + 4 * SS, y - 9 * SS), f'北緯{la}度', 11, anchor='lm')
    for lo in (-120, -110, -100, -90, -80, -70):
        pts = poly(fr, [[lo, la] for la in np.arange(24.5, 49.6, 0.5)])
        for i in range(0, len(pts) - 1, 2):
            d.line(pts[i:i + 2], fill=(120, 120, 120), width=SS)
        x, y = pts[0]
        label(d, (x, fr.H - 12 * SS), f'西経{-lo}度', 11)
    # 断面の線（北緯39度）
    p = DEM['profile']
    pts = poly(fr, [[lo, 39.0] for lo in np.arange(-123.65, -75.0 + 1e-6, 0.25)])
    d.line(pts, fill='black', width=3 * SS)
    for x, y in (pts[0], pts[-1]):
        d.line((x, y - 7 * SS, x, y + 7 * SS), fill='black', width=3 * SS)
    label(d, (pts[0][0] - 16 * SS, pts[0][1] + 2 * SS), 'Ｘ', 15)
    label(d, (pts[-1][0] + 16 * SS, pts[-1][1] + 2 * SS), 'Ｙ', 15)
    # 地点
    offs = {'Ａ': (-18, 6), 'Ｂ': (14, -14), 'Ｃ': (16, -14)}
    for k, nm in ST_PTS.items():
        s = GH[nm]
        x, y = fr.px(s['lon'], s['lat'])
        r = 6 * SS
        d.ellipse((x - r, y - r, x + r, y + r), fill='white', outline='black', width=2 * SS)
        d.ellipse((x - 2 * SS, y - 2 * SS, x + 2 * SS, y + 2 * SS), fill='black')
        label(d, (x + offs[k][0] * SS, y + offs[k][1] * SS), k, 16)
    d.rectangle((0, 0, fr.W - 1, fr.H - 1), outline='black', width=2 * SS)
    # 凡例
    lg = Image.new('RGB', (fr.W, 40 * SS), 'white')
    ld = ImageDraw.Draw(lg)
    items = list(zip(['200m未満', '200〜500', '500〜1000', '1000〜2000', '2000〜3000', '3000m以上'], GRAY))
    x = 10 * SS
    for t, c in items:
        ld.rectangle((x, 10 * SS, x + 22 * SS, 28 * SS), fill=(c, c, c), outline='black', width=SS)
        ld.text((x + 26 * SS, 19 * SS), t, font=font(12), fill='black', anchor='lm')
        x += 26 * SS + int(ld.textlength(t, font=font(12))) + 14 * SS
    ld.rectangle((x, 10 * SS, x + 22 * SS, 28 * SS), fill='white', outline='black', width=SS)
    ld.text((x + 26 * SS, 19 * SS), '湖', font=font(12), fill='black', anchor='lm')
    full = Image.new('RGB', (fr.W, fr.H + lg.height), 'white')
    full.paste(img, (0, 0)); full.paste(lg, (0, fr.H))
    return png(full, 760)


# ---------------------------------------------------------------- 図2 断面
SECT = [('ア', -120.0, -113.0), ('イ', -107.5, -105.0), ('ウ', -104.0, -98.0), ('エ', -81.0, -78.0)]


def fig2():
    p = DEM['profile']
    lon = np.array(p['lon']); v = np.array(p['elev_m'])
    m = lon >= -123.65
    lon, v = lon[m], v[m]
    W_, H_ = 760 * SS, 300 * SS
    L, R, T, B = 62 * SS, 22 * SS, 46 * SS, 44 * SS
    img = Image.new('RGB', (W_, H_), 'white')
    d = ImageDraw.Draw(img)
    ymax = 4000

    def X(lo):
        return L + (lo + 123.65) / (123.65 - 75.0) * (W_ - L - R)

    def Y(e):
        return H_ - B - e / ymax * (H_ - T - B)
    for e in range(0, ymax + 1, 500):
        d.line((L, Y(e), W_ - R, Y(e)), fill=(215, 215, 215) if e % 1000 else (170, 170, 170), width=SS)
        if e % 1000 == 0:
            d.text((L - 8 * SS, Y(e)), f'{e:,}', font=font(12), fill='black', anchor='rm')
    poly_ = [(X(lon[0]), Y(0))] + [(X(a), Y(max(b, 0))) for a, b in zip(lon, v)] + [(X(lon[-1]), Y(0))]
    d.polygon(poly_, fill=(175, 175, 175))
    d.line([(X(a), Y(max(b, 0))) for a, b in zip(lon, v)], fill='black', width=2 * SS)
    d.line((L, Y(0), W_ - R, Y(0)), fill='black', width=SS)
    d.line((L, T - 10 * SS, L, H_ - B), fill='black', width=SS)
    d.text((L - 56 * SS, T - 30 * SS), '（m）', font=font(12), fill='black')
    for lo in (-120, -110, -100, -90, -80):
        d.line((X(lo), H_ - B, X(lo), H_ - B + 5 * SS), fill='black', width=SS)
        d.text((X(lo), H_ - B + 8 * SS), f'西経{-lo}度', font=font(11), fill='black', anchor='mt')
    label(d, (X(-123.65) + 2 * SS, H_ - B + 30 * SS), 'Ｘ', 13, box=False, anchor='lm')
    label(d, (X(-75.0) - 2 * SS, H_ - B + 30 * SS), 'Ｙ', 13, box=False, anchor='rm')
    for k, a, b in SECT:
        y = T - 16 * SS
        d.line((X(a), y, X(b), y), fill='black', width=2 * SS)
        for x in (X(a), X(b)):
            d.line((x, y, x, y + 7 * SS), fill='black', width=2 * SS)
        label(d, ((X(a) + X(b)) / 2, y - 10 * SS), k, 14)
    return png(img, 760)


# ---------------------------------------------------------------- 雨温図
def climograph(st, title, w=230, pmax=150):
    T = GH[st]['TAVG']; Pp = GH[st]['PRCP']
    W_, H_ = w * SS, 250 * SS
    L, R, Tp, B = 38 * SS, 38 * SS, 34 * SS, 30 * SS
    img = Image.new('RGB', (W_, H_), 'white')
    d = ImageDraw.Draw(img)
    tmin, tmax = -10, 35
    ph = H_ - Tp - B

    def YT(t):
        return Tp + (tmax - t) / (tmax - tmin) * ph

    def YP(p):
        return Tp + (pmax - p) / pmax * ph
    cw = (W_ - L - R) / 12
    for t in range(-10, 36, 5):
        d.line((L, YT(t), W_ - R, YT(t)), fill=(215, 215, 215), width=SS)
        d.text((L - 4 * SS, YT(t)), str(t), font=font(10), fill='black', anchor='rm')
    for p in range(0, pmax + 1, 30):
        d.text((W_ - R + 4 * SS, YP(p)), str(p), font=font(10), fill='black', anchor='lm')
    for i in range(12):
        x0 = L + i * cw + cw * 0.15
        d.rectangle((x0, YP(Pp[i]), x0 + cw * 0.7, YP(0)), fill=(150, 150, 150), outline='black', width=SS)
        if i in (0, 3, 6, 9):
            d.text((L + (i + 0.5) * cw, H_ - B + 4 * SS), str(i + 1), font=font(10), fill='black', anchor='mt')
    d.text((L + 11.5 * cw, H_ - B + 4 * SS), '12', font=font(10), fill='black', anchor='mt')
    d.text((W_ / 2, H_ - 8 * SS), '（月）', font=font(10), fill='black', anchor='mm')
    pts = [(L + (i + 0.5) * cw, YT(T[i])) for i in range(12)]
    d.line(pts, fill='black', width=2 * SS)
    for x, y in pts:
        d.ellipse((x - 3 * SS, y - 3 * SS, x + 3 * SS, y + 3 * SS), fill='black')
    d.rectangle((L, Tp, W_ - R, H_ - B), outline='black', width=SS)
    d.text((L - 4 * SS, Tp - 6 * SS), '（℃）', font=font(10), fill='black', anchor='rb')
    d.text((W_ - R + 2 * SS, Tp - 6 * SS), '（mm）', font=font(10), fill='black', anchor='lb')
    d.text((W_ / 2, 12 * SS), title, font=font(15), fill='black', anchor='mm')
    return img


CLIM = [('ア', 'デンヴァー'), ('イ', 'サンフランシスコ'), ('ウ', 'リノ')]


def fig3():
    ims = [climograph(s, k, pmax=120) for k, s in CLIM]
    W_ = sum(i.width for i in ims) + 20 * SS * 2
    full = Image.new('RGB', (W_, ims[0].height + 30 * SS), 'white')
    x = 0
    for im in ims:
        full.paste(im, (x, 0)); x += im.width + 20 * SS
    d = ImageDraw.Draw(full)
    d.text((W_ / 2, ims[0].height + 14 * SS), '折れ線は月平均気温（左の目盛り）、棒は月降水量（右の目盛り）', font=font(11), fill='black', anchor='mm')
    return png(full, 730)


# ---------------------------------------------------------------- 図4 経度と年降水量
TRANS = ['コロラドスプリングズ', 'ライモン', 'バーリントン', 'グッドランド', 'ヒルシティ', 'ラッセル', 'サライナ', 'トピーカ', 'カンザスシティ', 'コロンビア', 'セントルイス']


def fig4():
    W_, H_ = 600 * SS, 330 * SS
    L, R, T, B = 66 * SS, 24 * SS, 24 * SS, 48 * SS
    img = Image.new('RGB', (W_, H_), 'white')
    d = ImageDraw.Draw(img)
    xw, xe, ymax = -106.0, -89.0, 1200

    def X(lo):
        return L + (lo - xw) / (xe - xw) * (W_ - L - R)

    def Y(p):
        return H_ - B - p / ymax * (H_ - T - B)
    for p in range(0, ymax + 1, 100):
        d.line((L, Y(p), W_ - R, Y(p)), fill=(170, 170, 170) if p % 500 == 0 else (225, 225, 225), width=SS)
        if p % 200 == 0:
            d.text((L - 8 * SS, Y(p)), f'{p:,}', font=font(12), fill='black', anchor='rm')
    for lo in range(-106, -88, 1):
        d.line((X(lo), H_ - B, X(lo), H_ - B + (6 if lo % 2 == 0 else 3) * SS), fill='black', width=SS)
        d.line((X(lo), T, X(lo), H_ - B), fill=(235, 235, 235), width=SS)
        if lo % 2 == 0:
            d.text((X(lo), H_ - B + 9 * SS), f'{-lo}', font=font(12), fill='black', anchor='mt')
    d.text(((L + W_ - R) / 2, H_ - 12 * SS), '経度（西経、度）', font=font(12), fill='black', anchor='mm')
    d.text((L - 60 * SS, T - 16 * SS), '（mm）', font=font(12), fill='black')
    d.rectangle((L, T, W_ - R, H_ - B), outline='black', width=SS)
    pts = sorted((GH[s]['lon'], GH[s]['PRCP_year']) for s in TRANS)
    d.line([(X(a), Y(b)) for a, b in pts], fill='black', width=SS)
    for a, b in pts:
        r = 5 * SS
        d.ellipse((X(a) - r, Y(b) - r, X(a) + r, Y(b) + r), fill='black')
    return png(img, 600)


# ---------------------------------------------------------------- 図5 州の地図（問4）
Q4ST = {'Ｄ': 'IA', 'Ｅ': 'NE', 'Ｆ': 'KS'}
FR5 = Frame(-112.0, 33.5, -86.0, 46.5, 600 * SS, pad=0.0)


def fig5():
    fr = FR5
    img = Image.new('RGB', (fr.W, fr.H), 'white')
    d = ImageDraw.Draw(img)
    for k, ps in Q4ST.items():
        for r in GEO['states'][ps]['rings']:
            d.polygon(poly(fr, r), fill=(190, 190, 190))
    draw_lakes(fr, d)
    draw_base(fr, d)
    for lo in (-110, -105, -100, -95, -90):
        pts = poly(fr, [[lo, la] for la in np.arange(33.0, 47.01, 0.25)])
        for i in range(0, len(pts) - 1, 2):
            d.line(pts[i:i + 2], fill=(60, 60, 60), width=SS)
        x, y = pts[-1]
        label(d, (x, 12 * SS), f'西経{-lo}度', 11)
    for la in (35, 40, 45):
        pts = poly(fr, [[lo, la] for lo in np.arange(-112.5, -85.5, 0.25)])
        for i in range(0, len(pts) - 1, 2):
            d.line(pts[i:i + 2], fill=(150, 150, 150), width=SS)
        x, y = fr.px(-111.6, la)
        label(d, (x, y), f'北緯{la}度', 10, anchor='lm')
    ctr = {'IA': (-93.5, 42.0), 'NE': (-99.8, 41.5), 'KS': (-98.4, 38.5)}
    for k, ps in Q4ST.items():
        x, y = fr.px(*ctr[ps])
        label(d, (x, y), k, 18)
    d.rectangle((0, 0, fr.W - 1, fr.H - 1), outline='black', width=2 * SS)
    return png(img, 600)


# ---------------------------------------------------------------- 図6 人口増減率の州別の地図（問5）
PCLS = [(-99, 0, '減少', 255), (0, 3.1, '0〜3.1%', 222), (3.1, 6.0, '3.1〜6.0%', 160), (6.0, 99, '6.0%以上', 70)]


def fig6():
    fr = FR1
    pop = FACTS['population']['states']
    img = Image.new('RGB', (fr.W, fr.H), 'white')
    d = ImageDraw.Draw(img)
    hatch = []
    for ps, s in GEO['states'].items():
        if ps == 'DC':
            continue
        v = pop[s['name']]['pct']
        for lo, hi, t, c in PCLS:
            if lo <= v < hi:
                break
        for r in s['rings']:
            d.polygon(poly(fr, r), fill=(c, c, c))
        if v < 0:
            hatch.append(s)
    # 減少の州は白地に斜線
    hm = Image.new('L', (fr.W, fr.H), 0)
    hd = ImageDraw.Draw(hm)
    for s in hatch:
        for r in s['rings']:
            hd.polygon(poly(fr, r), fill=255)
    A = np.array(img)
    yy, xx = np.mgrid[0:fr.H, 0:fr.W]
    A[(np.array(hm) > 0) & ((xx + yy) % (7 * SS) < SS)] = 80
    img = Image.fromarray(A)
    d = ImageDraw.Draw(img)
    draw_lakes(fr, d)
    draw_base(fr, d)
    pts = poly(fr, [[lo, 37.0] for lo in np.arange(-125, -66, 0.5)])
    for i in range(0, len(pts) - 1, 2):
        d.line(pts[i:i + 2], fill='black', width=2 * SS)
    label(d, (pts[0][0] + 6 * SS, pts[0][1] - 10 * SS), '北緯37度', 11, anchor='lm')
    d.rectangle((0, 0, fr.W - 1, fr.H - 1), outline='black', width=2 * SS)
    lg = Image.new('RGB', (fr.W, 40 * SS), 'white')
    ld = ImageDraw.Draw(lg)
    x = 10 * SS
    for lo, hi, t, c in PCLS:
        ld.rectangle((x, 10 * SS, x + 22 * SS, 28 * SS), fill=(c, c, c), outline='black', width=SS)
        if lo < 0:
            sw = Image.new('RGB', (22 * SS, 18 * SS), 'white')
            sd = ImageDraw.Draw(sw)
            for k in range(-20 * SS, 24 * SS, 7 * SS):
                sd.line((k, 18 * SS, k + 18 * SS, 0), fill=(80, 80, 80), width=SS)
            lg.paste(sw, (x, 10 * SS))
            ld.rectangle((x, 10 * SS, x + 22 * SS, 28 * SS), outline='black', width=SS)
        ld.text((x + 26 * SS, 19 * SS), t, font=font(12), fill='black', anchor='lm')
        x += 26 * SS + int(ld.textlength(t, font=font(12))) + 18 * SS
    full = Image.new('RGB', (fr.W, fr.H + lg.height), 'white')
    full.paste(img, (0, 0)); full.paste(lg, (0, fr.H))
    return png(full, 760)


# ---------------------------------------------------------------- ページ
nums = ['①', '②', '③', '④', '⑤', '⑥']


def choices(head, rows):
    t = '<table class="ch"><tr><th></th>' + ''.join(f'<th>{nums[i]}</th>' for i in range(len(rows[0]))) + '</tr>'
    for h_, r in zip(head, rows):
        t += f'<tr><th>{h_}</th>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>'
    return t + '</table>'


def perm3(a, b, c):
    return [[a, a, b, b, c, c], [b, c, a, c, a, b], [c, b, c, a, b, a]]


def mark(n):
    return f'<span class="mark">{n}</span>'


AG = FACTS['agriculture']['states']
Q4ROWS = [('ア', 'Nebraska'), ('イ', 'Kansas'), ('ウ', 'Iowa')]
NG = {k: GH[k] for k in ('サンフランシスコ', 'リノ', 'デンヴァー')}
nyears_den = min(GH['デンヴァー']['PRCP_nyears'] + GH['デンヴァー']['TAVG_nyears'])
trans_years = sorted({min(GH[s]['PRCP_nyears']) for s in TRANS})


def agrow(k, st):
    v = AG[st]
    return (f'<tr><th>{k}</th><td>{v["avg_ha"]}</td><td>{v["corn_pct_of_harvested"]:.1f}</td>'
            f'<td>{v["irrigated_pct_of_harvested"]:.1f}</td><td>{v["livestock_pct"]:.1f}</td></tr>')


html = f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>演習14 第6問 アメリカ合衆国の地誌</title>
{STYLE}
<style>u{{text-decoration:none;border-bottom:1.5px solid #000}}</style>
</head><body><main>
<h1>第6問　アメリカ合衆国の地誌（配点 17）</h1>
<p class="meta">解答番号 26 〜 30 ／ 目標 10分 ／ 演習14</p>
<p class="lead">アメリカ合衆国に関する次の問い（問1〜5）に答えよ。</p>

<section>
<p><span class="q">問1</span>　次の図1はアメリカ合衆国本土の地形を示したものであり、図2は図1中の線ＸＹ（北緯39度）に沿った地形の断面を示したものである。図2中の区間ア〜エのうち、次の文に当てはまる区間として最も適当なものを、後の①〜④のうちから一つ選べ。{mark(26)}</p>
<p class="figtitle">図1</p>
{fig1()}
<p class="src">州境と国境を示した。アメリカ合衆国以外の陸地は白く示した。AWS Terrain Tiles、Natural Earthにより作成。</p>
<p class="figtitle">図2</p>
{fig2()}
<p class="src">高さは強調して表現している。AWS Terrain Tilesにより作成。</p>
<div class="memo">南北に延びる幅の狭い山脈と、平らな盆地が交互に並んでいる。盆地の底は標高1,200〜2,000m程度で、山脈は盆地より1,000m前後高い。地殻が東西に引き伸ばされてできた断層による地形で、盆地には海まで流れ出る川がない所が多い。</div>
<ol class="opts"><li>①　ア</li><li>②　イ</li><li>③　ウ</li><li>④　エ</li></ol>
</section>

<section>
<p><span class="q">問2</span>　次の図3中のア〜ウは、図1中の地点Ａ〜Ｃのいずれかにおける月平均気温と月降水量を示したものである。Ａ〜Ｃとア〜ウとの正しい組合せを、後の①〜⑥のうちから一つ選べ。{mark(27)}</p>
<p class="figtitle">図3</p>
{fig3()}
<p class="src">1991〜2020年の平均値（各月とも、欠測の少ない年の値を平均した。1地点は1995年以降の値）。NOAA（アメリカ海洋大気庁）の資料により作成。</p>
{choices(['Ａ', 'Ｂ', 'Ｃ'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問3</span>　高校生のミオさんは、アメリカ合衆国の中央部で降水量が東西にどう変わるかを調べ、次の図4と文章を作成した。文章中の空欄Ｐには語句カかキのいずれか、空欄Ｑには文ｆかｇのいずれかが当てはまる。空欄Ｐ・Ｑに当てはまるものの組合せとして最も適当なものを、後の①〜④のうちから一つ選べ。{mark(28)}</p>
<p class="figtitle">図4</p>
{fig4()}
<p class="src">北緯38.7〜39.6度にある11地点の年降水量。1991〜2020年の平均値（各月とも、欠測の少ない年の値を平均した）。NOAAの資料により作成。</p>
<div class="memo">図4をみると、年降水量は西ほど少なくなる。北緯39度付近では経度1度がおよそ87kmにあたるので、年降水量が約1,000mmの所から約500mmの所までの東西の距離は（　Ｐ　）である。西部ほど降水量が少なくなるのは、（　Ｑ　）ためと考えられる。</div>
<p>Ｐ　カ　約1,200km　　キ　約600km</p>
<p>Ｑ　ｆ　西部の高い山脈が太平洋からの湿った空気をさえぎり、メキシコ湾から北上する湿った空気も西ほど届きにくくなる<br>
　　ｇ　太平洋岸の沖合を流れる寒流によって大気の下層が冷やされて安定し、上昇気流が生じにくくなる</p>
{choices(['Ｐ', 'Ｑ'], [['カ', 'カ', 'キ', 'キ'], ['ｆ', 'ｇ', 'ｆ', 'ｇ']])}
</section>

<section>
<p><span class="q">問4</span>　次の図5中のＤ〜Ｆはアメリカ合衆国中央部の三つの州を示したものであり、表1中のア〜ウは、Ｄ〜Ｆのいずれかの州の農業に関する指標を示したものである。Ｄ〜Ｆとア〜ウとの正しい組合せを、後の①〜⑥のうちから一つ選べ。{mark(29)}</p>
<p class="figtitle">図5</p>
{fig5()}
<p class="figtitle">表1</p>
<table><tr><th></th><th>1農場当たりの<br>経営面積（ha）</th><th>収穫面積に占める<br>とうもろこしの割合（%）</th><th>灌漑地の面積の<br>収穫面積に対する割合（%）</th><th>農産物販売額に占める<br>畜産物の割合（%）</th></tr>
{''.join(agrow(k, s) for k, s in Q4ROWS)}</table>
<p class="src">統計年次は2022年。とうもろこしは穀物用。灌漑地には牧草地などを含む。USDA（アメリカ合衆国農務省）の資料により作成。</p>
{choices(['Ｄ', 'Ｅ', 'Ｆ'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問5</span>　次の図6は、アメリカ合衆国本土の各州について、2020年から2025年までの人口の増減率を示したものである。図6をみた高校生のレンさんとユイさんの会話文中の下線部①〜④のうちから、<b>適当でないもの</b>を一つ選べ。{mark(30)}</p>
<p class="figtitle">図6</p>
{fig6()}
<p class="src">2020年4月から2025年7月までの増減率。全国の増加率は3.1%。アラスカ州とハワイ州は示していない。アメリカ合衆国センサス局の推計により作成。</p>
<div class="memo">レン：人口が減った州は、五大湖周辺や北東部だけでなく、①<u>太平洋に面した州にもある</u>ね。<br>
ユイ：増加率が6.0%以上の州は、②<u>いずれも北緯37度より南の、サンベルトとよばれる地域にある</u>よ。<br>
レン：南部でも、③<u>メキシコ湾に面した州の中に、人口が減少した州がある</u>のは意外だね。<br>
ユイ：西部では、④<u>ロッキー山脈の周辺の内陸の州にも、全国を上回る増加率の州が多くみられる</u>ね。</div>
</section>
</main></body></html>
'''
html = compress_text(html)
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(html)
key = {'title': '第6問　アメリカ合衆国の地誌', 'dai': 6, 'start': 26, 'keys': [1, 4, 3, 5, 2], 'points': [3, 4, 3, 4, 3], 'n': [4, 6, 4, 6, 4]}
json.dump(key, open(os.path.join(OUT, 'key.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('wrote', OUT, len(html) // 1024, 'KB')
