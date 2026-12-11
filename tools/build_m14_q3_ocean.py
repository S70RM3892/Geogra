"""演習14 第3問　世界の海洋と海流・沿岸の自然環境と災害（大問1つ、解答番号9〜14）を組み立てる。
データ:
  tools/data/m14_q3_ocean_ghcn.json  NOAA GHCN-Daily の月平均気温・月降水量（tools/build_m14_q3_ocean_ghcn.py）
  tools/data/m14_q3_ocean_dem.json   AWS Terrain Tiles の断面・範囲（tools/build_m14_q3_ocean_dem.py）
  tools/data/m14_q3_ocean/*.npz      地図用の標高の格子（同上）
  tools/data/m14_q3_ocean/ne_50m_land_subset.json  Natural Earth の陸地（tools/build_m14_q3_ocean_geo.py）
  tools/data/m14_q3_ocean_facts.json 1991年のサイクロンの中心気圧と高潮（ウェブで照合した値と出典）
図はすべて PIL で PNG に描き、base64 で埋め込む。
使い方: python3 tools/build_m14_q3_ocean.py
出力: practice/m14_q3_ocean/index.html, key.json（kaisetsu.md は手で書く）
"""
import base64, io, json, os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from compress_images import compress_text  # noqa: E402  読むだけ

ROOT = os.path.join(HERE, '..')
OUT = os.path.join(ROOT, 'practice', 'm14_q3_ocean')
os.makedirs(OUT, exist_ok=True)
D = os.path.join(HERE, 'data')
STYLE = open(os.path.join(HERE, 'page_style.html'), encoding='utf-8').read()
GH = json.load(open(os.path.join(D, 'm14_q3_ocean_ghcn.json'), encoding='utf-8'))
DEM = json.load(open(os.path.join(D, 'm14_q3_ocean_dem.json'), encoding='utf-8'))
NE = json.load(open(os.path.join(D, 'm14_q3_ocean', 'ne_50m_land_subset.json'), encoding='utf-8'))
FACTS = json.load(open(os.path.join(D, 'm14_q3_ocean_facts.json'), encoding='utf-8'))
ST = GH['stations']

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


def legend(W_, items, size=12):
    """items: [(文字, 塗り)]。塗りは灰色の値か、関数（box を受け取って描く）"""
    lg = Image.new('RGB', (W_, 40 * SS), 'white')
    ld = ImageDraw.Draw(lg)
    x = 10 * SS
    for t, c in items:
        box = (x, 10 * SS, x + 22 * SS, 28 * SS)
        if callable(c):
            c(ld, box)
        else:
            ld.rectangle(box, fill=(c, c, c), outline='black', width=SS)
        ld.text((x + 26 * SS, 19 * SS), t, font=font(size), fill='black', anchor='lm')
        x += 26 * SS + int(ld.textlength(t, font=font(size))) + 14 * SS
    return lg


def stack(*ims, gap=0):
    W_ = max(i.width for i in ims)
    out = Image.new('RGB', (W_, sum(i.height for i in ims) + gap * (len(ims) - 1)), 'white')
    y = 0
    for i in ims:
        out.paste(i, ((W_ - i.width) // 2, y))
        y += i.height + gap
    return out


def classify(h, bins, grays):
    idx = np.digitize(h, bins)
    a = np.zeros(h.shape, np.uint8)
    for i, c in enumerate(grays):
        a[idx == i] = c
    return a


def edges(mask):
    return mask & ~(np.roll(mask, 1, 0) & np.roll(mask, -1, 0) & np.roll(mask, 1, 1) & np.roll(mask, -1, 1))


# ================================================================ 問1　海底地形
Q1L = {'ア': 'ノルウェー沖', 'イ': 'ナミビア沖', 'ウ': 'アルゼンチン沖', 'エ': 'ニューファンドランド沖'}
PR = DEM['q1_profiles']


def fig1_map():
    m = DEM['q1_map']
    h = np.load(os.path.join(D, 'm14_q3_ocean', 'q1_atlantic.npz'))['elev'].astype(np.float32)
    # 海域は5×5の中央値でならして、タイルの細かいノイズを除く（陸の範囲はそのまま）
    sm = np.array(Image.fromarray(h).filter(ImageFilter.MedianFilter(5)))
    h = np.where(h > 0, h, np.minimum(sm, -1))
    K = 1 * SS  # 格子1つ（0.2度）を2画素で描く
    # 海: 0〜200m, 200〜3000m, 3000〜5000m, 5000m以上。陸: 白に近い灰色
    a = classify(-h, [0, 200, 3000, 5000], [246, 222, 190, 150, 105])
    land = h > 0
    img = Image.fromarray(a, 'L').resize((h.shape[1] * K, h.shape[0] * K), Image.NEAREST)
    big = np.array(Image.fromarray(land.astype(np.uint8) * 255).resize(img.size, Image.NEAREST)) > 0
    A = np.array(img)
    A[edges(big)] = 0
    img = Image.fromarray(A, 'L').convert('RGB')
    d = ImageDraw.Draw(img)

    def P(lon, lat):
        return (lon - m['w']) / m['res_deg'] * K, (m['n'] - lat) / m['res_deg'] * K
    W_, H_ = img.size
    for lon in (-60, -30, 0, 30):
        x, _ = P(lon, 0)
        d.line((x, 0, x, H_), fill=(120, 120, 120), width=1)
        if lon < 30:
            label(d, (x, H_ - 12 * SS), f'{abs(lon)}°{"W" if lon < 0 else "E" if lon > 0 else ""}', 11)
    for lat in (-40, -20, 0, 20, 40, 60):
        _, y = P(m['w'], lat)
        d.line((0, y, W_, y), fill=(120, 120, 120), width=1)
        label(d, (16 * SS, y), f'{abs(lat)}°{"N" if lat > 0 else "S" if lat < 0 else ""}', 11)
    for k, nm in Q1L.items():
        p = PR[nm]
        x0, y = P(p['coast_lon'], p['lat'])
        x1, _ = P(p['end_lon'], p['lat'])
        d.line((x0, y, x1, y), fill='white', width=7 * SS)
        d.line((x0, y, x1, y), fill='black', width=3 * SS)
        for x in (x0, x1):
            d.line((x, y - 7 * SS, x, y + 7 * SS), fill='black', width=3 * SS)
        lx = x1 + (16 * SS if p['dir'] > 0 else -16 * SS)
        label(d, (lx, y), k, 17)
    d.rectangle((0, 0, W_ - 1, H_ - 1), outline='black', width=2 * SS)

    def land_box(ld, box):
        ld.rectangle(box, fill=(246, 246, 246), outline='black', width=SS)
    lg = legend(W_, [('陸地', land_box), ('0〜200m', 222), ('200〜3000m', 190), ('3000〜5000m', 150), ('5000m以上', 105)], 12)
    lg2 = Image.new('RGB', (W_, 22 * SS), 'white')
    ImageDraw.Draw(lg2).text((10 * SS, 10 * SS), '海域の色は水深を示す。', font=font(12), fill='black', anchor='lm')
    return png(stack(img, lg, lg2), 600)


def fig1_profile():
    p = PR[Q1L['ウ']]
    xs = np.array(p['x_km'], float)
    v = np.array(p['elev_m'], float)
    W_, H_ = 720 * SS, 270 * SS
    L, R_, T, B = 64 * SS, 20 * SS, 20 * SS, 46 * SS
    img = Image.new('RGB', (W_, H_), 'white')
    d = ImageDraw.Draw(img)
    ymin, ymax = -7000, 1000

    def X(x):
        return L + (x + 100) / 2100 * (W_ - L - R_)

    def Y(e):
        return T + (ymax - e) / (ymax - ymin) * (H_ - T - B)
    for e in range(-7000, 1001, 1000):
        d.line((L, Y(e), W_ - R_, Y(e)), fill=(205, 205, 205), width=SS)
        d.text((L - 6 * SS, Y(e)), f'{e:,}', font=font(11), fill='black', anchor='rm')
    for x in range(0, 2001, 500):
        d.line((X(x), H_ - B, X(x), H_ - B + 5 * SS), fill='black', width=SS)
        d.text((X(x), H_ - B + 8 * SS), f'{x:,}', font=font(11), fill='black', anchor='mt')
    d.text(((L + W_ - R_) / 2, H_ - 10 * SS), '海岸からの距離（km）', font=font(11), fill='black', anchor='mm')
    poly = [(X(xs[0]), Y(ymin))] + [(X(a), Y(b)) for a, b in zip(xs, v)] + [(X(xs[-1]), Y(ymin))]
    d.polygon(poly, fill=(165, 165, 165))
    d.line([(X(a), Y(b)) for a, b in zip(xs, v)], fill='black', width=2 * SS)
    d.line((L, Y(0), W_ - R_, Y(0)), fill='black', width=SS)
    label(d, (X(1500), Y(0) - 10 * SS), '海面（0m）', 11, box=False)
    d.rectangle((L, T, W_ - R_, H_ - B), outline='black', width=SS)
    d.text((L - 6 * SS, T - 10 * SS), '（m）', font=font(11), fill='black', anchor='rm')
    label(d, (X(-100) + 6 * SS, H_ - B + 30 * SS), '陸側', 12, box=False, anchor='lm')
    label(d, (X(2000), H_ - B + 30 * SS), '海側', 12, box=False, anchor='rm')
    return png(img, 720)


# ================================================================ 問2　オーストラリアの3地点
Q2 = {'ア': 'アリススプリングス', 'イ': 'ロックハンプトン', 'ウ': 'カーナーヴォン'}
Q2PT = {'Ａ': 'カーナーヴォン', 'Ｂ': 'アリススプリングス', 'Ｃ': 'ロックハンプトン'}


def climograph(st, title, w=230, tmin=0, tmax=35, pmax=175, pstep=25):
    T = ST[st]['TAVG']
    Pp = ST[st]['PRCP']
    W_, H_ = w * SS, 250 * SS
    L, R_, Tp, B = 38 * SS, 40 * SS, 34 * SS, 30 * SS
    img = Image.new('RGB', (W_, H_), 'white')
    d = ImageDraw.Draw(img)
    ph = H_ - Tp - B

    def YT(t):
        return Tp + (tmax - t) / (tmax - tmin) * ph

    def YP(p):
        return Tp + (pmax - p) / pmax * ph
    cw = (W_ - L - R_) / 12
    for t in range(tmin, tmax + 1, 5):
        d.line((L, YT(t), W_ - R_, YT(t)), fill=(215, 215, 215), width=SS)
        d.text((L - 4 * SS, YT(t)), str(t), font=font(10), fill='black', anchor='rm')
    for p in range(0, pmax + 1, pstep):
        d.text((W_ - R_ + 4 * SS, YP(p)), str(p), font=font(10), fill='black', anchor='lm')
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
    d.rectangle((L, Tp, W_ - R_, H_ - B), outline='black', width=SS)
    d.text((L - 4 * SS, Tp - 6 * SS), '（℃）', font=font(10), fill='black', anchor='rb')
    d.text((W_ - R_ + 2 * SS, Tp - 6 * SS), '（mm）', font=font(10), fill='black', anchor='lb')
    d.text((W_ / 2, 12 * SS), title, font=font(15), fill='black', anchor='mm')
    return img


def draw_rings(d, rings, P, fill=(235, 235, 235), outline='black'):
    for r in rings:
        pts = [P(x, y) for x, y in r]
        d.polygon(pts, fill=fill, outline=outline)


def fig2_map():
    w, s, e, n = 110, -40, 156, -9
    K = 9 * SS
    W_, H_ = int((e - w) * K), int((n - s) * K)
    img = Image.new('RGB', (W_, H_), 'white')
    d = ImageDraw.Draw(img)

    def P(lon, lat):
        return (lon - w) * K, (n - lat) * K
    draw_rings(d, NE['rings']['australia'], P)
    for lat in (-35, -30, -25, -20, -15):
        _, y = P(w, lat)
        d.line((0, y, 6 * SS, y), fill='black', width=SS)
        label(d, (10 * SS, y), f'{-lat}°S', 10, anchor='lm')
    for lon in (115, 125, 135, 145):
        x, _ = P(lon, n)
        d.line((x, H_ - 6 * SS, x, H_), fill='black', width=SS)
        label(d, (x, H_ - 14 * SS), f'{lon}°E', 10)
    # 南回帰線
    _, y = P(w, -23.44)
    for x in range(0, W_, 12 * SS):
        d.line((x, y, x + 6 * SS, y), fill='black', width=SS)
    label(d, P(125, -23.44 + 1.2), '南回帰線', 10)
    offs = {'Ａ': (-18, -12), 'Ｂ': (0, -18), 'Ｃ': (18, -10)}
    for k, nm in Q2PT.items():
        x, y = P(ST[nm]['lon'], ST[nm]['lat'])
        r = 5 * SS
        d.ellipse((x - r, y - r, x + r, y + r), fill='white', outline='black', width=2 * SS)
        d.ellipse((x - 2 * SS, y - 2 * SS, x + 2 * SS, y + 2 * SS), fill='black')
        label(d, (x + offs[k][0] * SS, y + offs[k][1] * SS), k, 16)
    d.rectangle((0, 0, W_ - 1, H_ - 1), outline='black', width=2 * SS)
    return png(img, 380)


def fig2_clim():
    ims = [climograph(Q2[k], k) for k in ('ア', 'イ', 'ウ')]
    W_ = sum(i.width for i in ims) + 20 * SS * 2
    full = Image.new('RGB', (W_, ims[0].height + 30 * SS), 'white')
    x = 0
    for im in ims:
        full.paste(im, (x, 0))
        x += im.width + 20 * SS
    d = ImageDraw.Draw(full)
    d.text((W_ / 2, ims[0].height + 14 * SS), '折れ線は月平均気温（左の目盛り）、棒は月降水量（右の目盛り）', font=font(11), fill='black', anchor='mm')
    return png(full, 730)


# ================================================================ 問3　リマとペンバ
def fig3():
    W_, H_ = 560 * SS, 290 * SS
    L, R_, T, B = 50 * SS, 120 * SS, 20 * SS, 40 * SS
    img = Image.new('RGB', (W_, H_), 'white')
    d = ImageDraw.Draw(img)
    tmin, tmax = 14, 30

    def X(i):
        return L + (i + 0.5) / 12 * (W_ - L - R_)

    def Y(t):
        return T + (tmax - t) / (tmax - tmin) * (H_ - T - B)
    for t in range(tmin, tmax + 1, 2):
        d.line((L, Y(t), W_ - R_, Y(t)), fill=(215, 215, 215), width=SS)
        d.text((L - 5 * SS, Y(t)), str(t), font=font(11), fill='black', anchor='rm')
    for i in range(12):
        d.text((X(i), H_ - B + 6 * SS), str(i + 1), font=font(11), fill='black', anchor='mt')
    d.text(((L + W_ - R_) / 2, H_ - 12 * SS), '（月）', font=font(11), fill='black', anchor='mm')
    d.text((L - 5 * SS, T - 8 * SS), '（℃）', font=font(11), fill='black', anchor='rm')
    for nm, mk in (('リマ', 'o'), ('ペンバ', 's')):
        Tt = ST[nm]['TAVG']
        pts = [(X(i), Y(Tt[i])) for i in range(12)]
        d.line(pts, fill='black', width=2 * SS)
        for x, y in pts:
            r = 4 * SS
            if mk == 'o':
                d.ellipse((x - r, y - r, x + r, y + r), fill='white', outline='black', width=2 * SS)
            else:
                d.rectangle((x - r, y - r, x + r, y + r), fill='black')
        x, y = pts[-1]
        d.text((x + 14 * SS, y), nm, font=font(13), fill='black', anchor='lm')
    d.rectangle((L, T, W_ - R_, H_ - B), outline='black', width=SS)
    return png(img, 560)


# ================================================================ 問4　北緯60度付近の1月と7月
def fig4():
    B4 = GH['band_58_62N']
    pts = sorted([(r['lon'], r['TAVG'][0], r['TAVG'][6]) for r in B4.values() if r.get('TAVG')])
    W_, H_ = 740 * SS, 330 * SS
    L, R_, T, B = 46 * SS, 16 * SS, 18 * SS, 70 * SS
    img = Image.new('RGB', (W_, H_), 'white')
    d = ImageDraw.Draw(img)
    tmin, tmax = -40, 25

    def X(lo):
        return L + (lo + 180) / 360 * (W_ - L - R_)

    def Y(t):
        return T + (tmax - t) / (tmax - tmin) * (H_ - T - B)
    for t in range(tmin, tmax + 1, 10 if tmax % 10 == 0 else 5):
        pass
    for t in range(-40, 21, 10):
        d.line((L, Y(t), W_ - R_, Y(t)), fill=(150, 150, 150) if t == 0 else (215, 215, 215), width=SS)
        d.text((L - 5 * SS, Y(t)), str(t), font=font(11), fill='black', anchor='rm')
    d.text((L - 5 * SS, T - 8 * SS + 2 * SS), '（℃）', font=font(11), fill='black', anchor='rm')
    for lo in range(-180, 181, 30):
        d.line((X(lo), T, X(lo), H_ - B), fill=(225, 225, 225), width=SS)
    # 陸と海の帯（北緯60度に沿って）
    land = DEM['q4_land_60N']
    yb0, yb1 = H_ - B + 8 * SS, H_ - B + 22 * SS
    for lo, f in zip(land['lon'], land['land']):
        if f:
            d.rectangle((X(lo - 0.25), yb0, X(lo + 0.25), yb1), fill=(120, 120, 120))
    d.rectangle((X(-180), yb0, X(180), yb1), outline='black', width=SS)
    for lo in range(-180, 181, 30):
        s = '180°' if abs(lo) == 180 else ('0°' if lo == 0 else f'{abs(lo)}°{"W" if lo < 0 else "E"}')
        d.text((X(lo), yb1 + 5 * SS), s, font=font(11), fill='black', anchor='mt')
    # 系列
    for idx, filled in ((1, True), (2, False)):
        xy = [(X(p[0]), Y(p[idx])) for p in pts]
        for x, y in xy:
            r = 3.5 * SS
            if filled:
                d.ellipse((x - r, y - r, x + r, y + r), fill='black')
            else:
                d.ellipse((x - r, y - r, x + r, y + r), fill='white', outline='black', width=SS)
    d.rectangle((L, T, W_ - R_, H_ - B), outline='black', width=SS)
    # 凡例
    lx, ly = X(-62), Y(-31)
    d.rectangle((lx - 6 * SS, ly - 10 * SS, lx + 200 * SS, ly + 28 * SS), fill='white', outline='black', width=SS)
    d.ellipse((lx, ly - 3.5 * SS, lx + 7 * SS, ly + 3.5 * SS), fill='black')
    d.text((lx + 14 * SS, ly), '1月の月平均気温', font=font(11), fill='black', anchor='lm')
    d.ellipse((lx, ly + 14.5 * SS, lx + 7 * SS, ly + 21.5 * SS), fill='white', outline='black', width=SS)
    d.text((lx + 14 * SS, ly + 18 * SS), '7月の月平均気温', font=font(11), fill='black', anchor='lm')
    d.text((W_ - R_, H_ - 6 * SS), '下の帯は北緯60度に沿った陸地（灰色）と海域（白）', font=font(11), fill='black', anchor='rm')
    return png(img, 740)


# ================================================================ 問5　海岸地形
Q5 = {'ア': 'フランス南西岸', 'イ': 'スペイン北西岸', 'ウ': 'ノルウェー西岸'}
Q5PT = {'Ｐ': 'ノルウェー西岸', 'Ｑ': 'スペイン北西岸', 'Ｒ': 'フランス南西岸'}
Q5INFO = DEM['q5']
CROP_KM = (44.0, 40.0)


def hillshade(A, cell, az=315, alt=40):
    gy, gx = np.gradient(A, cell)
    slope = np.arctan(np.hypot(gx, gy))
    aspect = np.arctan2(-gx, gy)
    a = math.radians(360 - az + 90)
    z = math.radians(90 - alt)
    v = np.cos(z) * np.cos(slope) + np.sin(z) * np.sin(slope) * np.cos(a - aspect)
    return np.clip(v, 0, 1)


def q5_panel(nm, title, emph):
    info = Q5INFO[nm]
    A = np.load(os.path.join(D, info['file']))['elev'].astype(np.float32)
    cell = info['cell_m']
    # 中央を CROP_KM で切り出す
    wpx, hpx = int(CROP_KM[0] * 1000 / cell), int(CROP_KM[1] * 1000 / cell)
    y0, x0 = (A.shape[0] - hpx) // 2, (A.shape[1] - wpx) // 2
    A = A[y0:y0 + hpx, x0:x0 + wpx]
    sea = A <= 0
    h = hillshade(np.where(sea, 0, A) * emph, cell)
    g = (h * 175 + 70).astype(np.uint8)
    g[sea] = 255
    img = Image.fromarray(g, 'L').resize((236 * SS, int(236 * SS * hpx / wpx)), Image.BILINEAR)
    S = np.array(Image.fromarray(sea.astype(np.uint8) * 255).resize(img.size, Image.NEAREST)) > 0
    Arr = np.array(img)
    Arr[edges(S)] = 0
    img = Image.fromarray(Arr, 'L').convert('RGB')
    d = ImageDraw.Draw(img)
    W_, H_ = img.size
    km = 10
    px = km / CROP_KM[0] * W_
    d.rectangle((6 * SS, H_ - 24 * SS, 18 * SS + px, H_ - 4 * SS), fill='white')
    d.line((12 * SS, H_ - 9 * SS, 12 * SS + px, H_ - 9 * SS), fill='black', width=2 * SS)
    d.text((12 * SS + px / 2, H_ - 15 * SS), '10km', font=font(10), fill='black', anchor='mb')
    # 北
    d.polygon([(W_ - 14 * SS, 6 * SS), (W_ - 19 * SS, 18 * SS), (W_ - 9 * SS, 18 * SS)], fill='black')
    label(d, (W_ - 14 * SS, 26 * SS), 'N', 10)
    d.rectangle((0, 0, W_ - 1, H_ - 1), outline='black', width=SS)
    cap = Image.new('RGB', (W_, 26 * SS), 'white')
    ImageDraw.Draw(cap).text((W_ / 2, 13 * SS), title, font=font(15), fill='black', anchor='mm')
    # 最高地点（3×3の中央値で孤立した値を除く）
    mx = float(np.array(Image.fromarray(np.where(sea, 0, A).astype(np.float32)).filter(ImageFilter.MedianFilter(3))).max())
    return stack(cap, img), mx


def fig5():
    panels, mx = [], {}
    for k in ('ア', 'イ', 'ウ'):
        im, m = q5_panel(Q5[k], k, {'ア': 6.0, 'イ': 2.0, 'ウ': 1.0}[k])
        panels.append(im)
        mx[k] = m
    W_ = sum(i.width for i in panels) + 14 * SS * 2
    full = Image.new('RGB', (W_, panels[0].height), 'white')
    x = 0
    for im in panels:
        full.paste(im, (x, 0))
        x += im.width + 14 * SS
    return png(full, 740), mx


def fig5_map():
    w, s, e, n = -16, 36, 16, 64
    K = 9 * SS
    lat0 = 50
    W_, H_ = int((e - w) * K * math.cos(math.radians(lat0))), int((n - s) * K)
    img = Image.new('RGB', (W_, H_), 'white')
    d = ImageDraw.Draw(img)

    def P(lon, lat):
        return (lon - w) * K * math.cos(math.radians(lat0)), (n - lat) * K
    draw_rings(d, NE['rings']['europe'], P)
    for lat in (40, 50, 60):
        _, y = P(w, lat)
        d.line((0, y, 6 * SS, y), fill='black', width=SS)
        label(d, (W_ - 6 * SS, y - 9 * SS), f'{lat}°N', 10, anchor='rm')
    for lon in (-10, 0, 10):
        x, _ = P(lon, n)
        d.line((x, H_ - 6 * SS, x, H_), fill='black', width=SS)
        label(d, (x, H_ - 14 * SS), f'{abs(lon)}°{"W" if lon < 0 else "E" if lon > 0 else ""}', 10)
    offs = {'Ｐ': (-18, 0), 'Ｑ': (18, 0), 'Ｒ': (-18, 4)}
    for k, nm in Q5PT.items():
        i = Q5INFO[nm]
        lon, lat = (i['w'] + i['e']) / 2, (i['s'] + i['n']) / 2
        x, y = P(lon, lat)
        r = 4 * SS
        d.rectangle((x - r, y - r, x + r, y + r), fill='black')
        label(d, (x + offs[k][0] * SS, y + offs[k][1] * SS), k, 15)
    d.rectangle((0, 0, W_ - 1, H_ - 1), outline='black', width=2 * SS)
    return png(img, 260)


# ================================================================ 問6　ベンガル湾
def fig6():
    m = DEM['q6_map']
    h = np.load(os.path.join(D, 'm14_q3_ocean', 'q6_bengal.npz'))['elev'].astype(np.float32)
    K = 2 * SS  # 0.05度 → 2画素
    a = classify(-h, [0, 20, 50, 200], [246, 222, 190, 150, 105])
    land = h > 0
    img = Image.fromarray(a, 'L').resize((h.shape[1] * K, h.shape[0] * K), Image.NEAREST)
    big = np.array(Image.fromarray(land.astype(np.uint8) * 255).resize(img.size, Image.NEAREST)) > 0
    A = np.array(img)
    A[edges(big)] = 0
    img = Image.fromarray(A, 'L').convert('RGB')
    d = ImageDraw.Draw(img)

    def P(lon, lat):
        return (lon - m['w']) / m['res_deg'] * K, (m['n'] - lat) / m['res_deg'] * K
    W_, H_ = img.size
    for lon in (80, 85, 90, 95):
        x, _ = P(lon, 0)
        d.line((x, 0, x, 6 * SS), fill='black', width=SS)
        d.line((x, H_ - 6 * SS, x, H_), fill='black', width=SS)
        label(d, (x, H_ - 14 * SS), f'{lon}°E', 10)
    for lat in (10, 15, 20):
        _, y = P(m['w'], lat)
        d.line((0, y, 6 * SS, y), fill='black', width=SS)
        d.line((W_ - 6 * SS, y, W_, y), fill='black', width=SS)
        label(d, (W_ - 10 * SS, y - 10 * SS), f'{lat}°N', 10, anchor='rm')
    offs = {'P': (16, 10), 'Q': (-16, -12)}
    for k, p in DEM['q6_points'].items():
        x, y = P(p['coast_lon'], p['coast_lat'])
        r = 5 * SS
        d.ellipse((x - r, y - r, x + r, y + r), fill='white', outline='black', width=2 * SS)
        d.ellipse((x - 2 * SS, y - 2 * SS, x + 2 * SS, y + 2 * SS), fill='black')
        label(d, (x + offs[k][0] * SS, y + offs[k][1] * SS), {'P': 'Ｐ', 'Q': 'Ｑ'}[k], 16)
    # 縮尺 200km（北緯15度付近）
    km = 200
    dl = km / (111.32 * math.cos(math.radians(15)))
    x0, y0 = P(87.0, 9.2)
    x1, _ = P(87.0 + dl, 9.2)
    d.rectangle((x0 - 6 * SS, y0 - 22 * SS, x1 + 6 * SS, y0 + 6 * SS), fill='white')
    d.line((x0, y0, x1, y0), fill='black', width=2 * SS)
    for x in (x0, x1):
        d.line((x, y0 - 5 * SS, x, y0), fill='black', width=2 * SS)
    d.text(((x0 + x1) / 2, y0 - 8 * SS), '200km', font=font(10), fill='black', anchor='mb')
    d.rectangle((0, 0, W_ - 1, H_ - 1), outline='black', width=2 * SS)

    def land_box(ld, box):
        ld.rectangle(box, fill=(246, 246, 246), outline='black', width=SS)
    lg = legend(W_, [('陸地', land_box), ('0〜20m', 222), ('20〜50m', 190), ('50〜200m', 150), ('200m以上', 105)], 12)
    return png(stack(img, lg), 560)


# ================================================================ ページ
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


CY = FACTS['cyclone_1991_bangladesh']
f5, MX5 = fig5()
MX5r = {k: int(round(v / 10.0) * 10) for k, v in MX5.items()}

html = f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>演習14 第3問 世界の海洋と海流・沿岸の自然環境と災害</title>
{STYLE}
<style>u{{text-decoration:none;border-bottom:1.5px solid #000}}</style>
</head><body><main>
<h1>第3問　世界の海洋と海流・沿岸の自然環境と災害（配点 21）</h1>
<p class="meta">解答番号 9 〜 14 ／ 目標 12分 ／ 演習14</p>
<p class="lead">世界の海洋と、海に面した地域の自然環境や自然災害に関する次の問い（問1〜6）に答えよ。</p>

<section>
<p><span class="q">問1</span>　海岸から沖へ向かうと、海底の深さの変わり方は場所によって大きく異なる。次の図1は、大西洋とその周辺の海底地形を示したものであり、図2は、図1中の線ア〜エのいずれかに沿った地形の断面を示したものである。図2に該当する線を、後の①〜④のうちから一つ選べ。{mark(9)}</p>
<p class="figtitle">図1</p>
{fig1_map()}
<p class="src">線ア〜エは、いずれも緯線に沿って、海岸から海側へ2000km引いたものである。AWS Terrain Tilesにより作成。</p>
<p class="figtitle">図2</p>
{fig1_profile()}
<p class="src">高さは強調して表現している。横軸の0は海岸の位置で、左端は海岸から陸側へ100kmの地点。AWS Terrain Tilesにより作成。</p>
<ol class="opts"><li>①　ア</li><li>②　イ</li><li>③　ウ</li><li>④　エ</li></ol>
</section>

<section>
<p><span class="q">問2</span>　大陸の沿岸では、同じ緯度でも、大陸の東側と西側、内陸とで気候が異なることがある。次の図3はオーストラリアの地点Ａ〜Ｃを示したものであり、図4中のア〜ウは、Ａ〜Ｃのいずれかにおける月平均気温と月降水量を示したものである。Ａ〜Ｃとア〜ウとの正しい組合せを、後の①〜⑥のうちから一つ選べ。{mark(10)}</p>
<p class="figtitle">図3</p>
{fig2_map()}
<p class="src">Ａ〜Ｃは、いずれも南緯23〜25度にある。Ａ・Ｃは海岸に、Ｂは内陸の標高約550mの地点にある。</p>
<p class="figtitle">図4</p>
{fig2_clim()}
<p class="src">1991〜2020年の平均値（各月の欠測が少ない年の平均）。3地点とも同じ目盛りで示している。NOAA（アメリカ海洋大気庁）の資料により作成。</p>
{choices(['Ａ', 'Ｂ', 'Ｃ'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問3</span>　高校生のハルさんは、ほぼ同じ緯度（南緯12〜13度）にある二つの海岸の都市、太平洋に面した南アメリカのリマと、インド洋に面したアフリカのペンバの気温を比べ、次の図5を作って先生と話し合った。会話文中の空欄Ｘ・Ｙに当てはまる語句と文の組合せとして最も適当なものを、後の①〜④のうちから一つ選べ。{mark(11)}</p>
<p class="figtitle">図5</p>
{fig3()}
<p class="src">月平均気温。リマは1991〜2020年、ペンバは同じ期間のうち欠測の少ない年（月によって9〜19年）の平均値。NOAAの資料により作成。</p>
<div class="memo">ハル：リマは、同じ緯度のペンバより、どの月も気温が低いですね。それに、気温の年較差は（　Ｘ　）。<br>
先生：リマの沖には、南から冷たい海流が流れ、深いところから冷たい海水がわき上がる海域もあります。リマを含むペルーの海岸の平野は、降水がきわめて少ない砂漠になっています。<br>
ハル：海に面しているのに雨が少ないのは、（　Ｙ　）からですね。</div>
<p>Ｘ　ａ　リマの方がペンバより大きい<br>
　　ｂ　ペンバの方がリマより大きい</p>
<p>Ｙ　ｃ　アンデス山脈が、太平洋から吹く湿った偏西風をさえぎる<br>
　　ｄ　冷たい海面で下層の空気が冷やされ、上空の方が暖かい状態になって上昇気流が起こりにくい</p>
{choices(['Ｘ', 'Ｙ'], [['ａ', 'ａ', 'ｂ', 'ｂ'], ['ｃ', 'ｄ', 'ｃ', 'ｄ']])}
</section>

<section>
<p><span class="q">問4</span>　海流や海洋の影響は、高緯度の地域の気温にも表れる。次の図6は、北緯58〜62.5度にある観測所の1月と7月の月平均気温を、観測所の経度に沿って並べたものである。図6から読み取れることや、その背景について述べた下の文章中の下線部①〜④のうちから、<b>適当でないもの</b>を一つ選べ。{mark(12)}</p>
<p class="figtitle">図6</p>
{fig4()}
<p class="src">1991〜2020年の平均値（欠測の少ない年の平均）。観測所は、陸地ではおよそ5〜15度おきになるように{len(GH['band_58_62N'])}地点を選んだ（海域は島などの観測所に限られる）。気温はNOAAの資料、陸地と海域の帯はAWS Terrain Tilesにより作成。</p>
<div class="memo">図6をみると、①<u>1月の月平均気温が0℃以上の観測所は、西経10度から東経10度の間にしかない</u>。この付近のヨーロッパの西岸で冬に温暖なのは、②<u>暖流の上を通ってきた偏西風が、海から陸へ吹き込むため</u>である。一方、ユーラシア大陸の東岸では、③<u>7月の月平均気温も、同じ大陸の西岸（東経5度付近）の観測所より低い</u>。また、北アメリカ大陸では、④<u>西経150〜165度付近の観測所の方が、西経70度付近の観測所より、1月と7月の気温の差が大きい</u>。</div>
</section>

<section>
<p><span class="q">問5</span>　海岸の地形は、陸地の成り立ちや、海面の高さの変化の歴史を反映している。次の図7中のア〜ウは、図8中の範囲Ｐ〜Ｒのいずれかの範囲の陰影図である。Ｐ〜Ｒとア〜ウとの正しい組合せを、後の①〜⑥のうちから一つ選べ。{mark(13)}</p>
<p class="figtitle">図7</p>
{f5}
<p class="src">いずれも東西約44km、南北約40kmの範囲。海域は白で示した。起伏が見やすいように、高さの強調の度合いを範囲ごとに変えている。AWS Terrain Tilesにより作成。</p>
<p class="figtitle">図8</p>
{fig5_map()}
{choices(['Ｐ', 'Ｑ', 'Ｒ'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問6</span>　ベンガル湾の沿岸では、熱帯低気圧（サイクロン）による高潮で大きな被害が繰り返し出ている。次の図9はベンガル湾とその周辺の海底地形を示したものであり、下の文章は高潮について述べたものである。文章中の空欄Ｘ・Ｙに当てはまる文と記号の組合せとして最も適当なものを、後の①〜④のうちから一つ選べ。{mark(14)}</p>
<p class="figtitle">図9</p>
{fig6()}
<p class="src">海域の色は水深を示す。AWS Terrain Tilesにより作成。</p>
<div class="memo">高潮は、主に、気圧が下がって海面が持ち上がる「吸い上げ」と、強い風が海水を海岸へ押し寄せる「吹き寄せ」によって起こる。吸い上げは、気圧が1hPa下がるごとに海面が約1cm上がるとして見積もることができる。{CY['landfall'][:4]}年4月にベンガル湾の奥に上陸したサイクロンでは、中心気圧が{CY['min_pressure_hPa_IMD']}hPa（インド気象局の推定）まで下がり、海岸では約{CY['storm_surge_m']:.0f}mの高潮が記録された。周りの気圧を1010hPaとして見積もると、（　Ｘ　）。また、吹き寄せは、水深の浅い海が沖合まで広く続くところほど大きくなりやすい。図9中の地点Ｐ・Ｑのうち、同じ強さの風が海岸に向かって吹いたとき、吹き寄せによる海面の上昇が大きくなりやすいのは（　Ｙ　）である。</div>
<p>Ｘ　ａ　この高潮の高さの大部分は、吸い上げで説明できる<br>
　　ｂ　吸い上げで説明できるのは、この高潮の高さの2割に満たない</p>
<p>Ｙ　Ｐ　　Ｑ</p>
{choices(['Ｘ', 'Ｙ'], [['ａ', 'ａ', 'ｂ', 'ｂ'], ['Ｐ', 'Ｑ', 'Ｐ', 'Ｑ']])}
<p class="src">高潮と中心気圧は、Wikipedia英語版「1991 Bangladesh cyclone」による。</p>
</section>
</main></body></html>
'''
html = compress_text(html)
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(html)
key = {'title': '第3問　世界の海洋と海流・沿岸の自然環境と災害', 'dai': 3, 'start': 9,
       'keys': [3, 5, 2, 4, 6, 3], 'points': [3, 4, 3, 4, 3, 4], 'n': [4, 6, 4, 4, 6, 4]}
json.dump(key, open(os.path.join(OUT, 'key.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('wrote', OUT, len(html) // 1024, 'KB', 'Q5 max', MX5)
