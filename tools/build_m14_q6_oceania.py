"""演習14 第6問　オセアニアの地誌（大問1つ、解答番号26〜30）を組み立てる。
データ:
  tools/data/m14_q6_oceania_ghcn.json   NOAA GHCN-Daily の月平均気温・月降水量（tools/build_m14_q6_oceania_ghcn.py）
  tools/data/m14_q6_oceania_dem.json    AWS Terrain Tiles の断面（tools/build_m14_q6_oceania_dem.py）
  tools/data/m14_q6_oceania/map_z5.npz  図1の標高の格子（同上）
  tools/data/m14_q6_oceania_geo.json    Natural Earth の海岸線・湖・ニュージーランドのリージョン界（tools/build_m14_q6_oceania_geo.py）
  tools/data/m14_q6_oceania_facts.json  ニュージーランドの家畜頭数・灌漑面積・年降水量、オーストラリアの輸出、太平洋の島国（ウェブで照合した値と出典）
図はすべて PIL で PNG に描き、base64 で埋め込む（tools/build_m14_q6_centralasia.py の書き方を写して使う）。
使い方: python3 tools/build_m14_q6_oceania.py
出力: practice/m14_q6_oceania/index.html, key.json（kaisetsu.md は手で書く）
"""
import base64, io, json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gsi_tiles as g  # noqa: E402  読むだけ（to_px）
from compress_images import compress_text  # noqa: E402

ROOT = os.path.join(HERE, '..')
OUT = os.path.join(ROOT, 'practice', 'm14_q6_oceania')
os.makedirs(OUT, exist_ok=True)
STYLE = open(os.path.join(HERE, 'page_style.html'), encoding='utf-8').read()
GH = json.load(open(os.path.join(HERE, 'data', 'm14_q6_oceania_ghcn.json'), encoding='utf-8'))['stations']
DEM = json.load(open(os.path.join(HERE, 'data', 'm14_q6_oceania_dem.json'), encoding='utf-8'))
GEO = json.load(open(os.path.join(HERE, 'data', 'm14_q6_oceania_geo.json'), encoding='utf-8'))
FACTS = json.load(open(os.path.join(HERE, 'data', 'm14_q6_oceania_facts.json'), encoding='utf-8'))
H = np.load(os.path.join(HERE, 'data', 'm14_q6_oceania', 'map_z5.npz'))['elev'].astype(np.float32)

FONT = '/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf'
SS = 2
FW = {'A': 'Ａ', 'B': 'Ｂ', 'C': 'Ｃ', 'P': 'Ｐ', 'Q': 'Ｑ', 'R': 'Ｒ'}


def font(px):
    return ImageFont.truetype(FONT, int(px * SS))


def png(img, width):
    img = img.resize((width, int(img.height * width / img.width)), Image.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, 'PNG', optimize=True)
    return f'<img src="data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}" style="max-width:100%;height:auto;display:block;margin:8px auto" width="{width}" alt="">'


def label(d, xy, s, size=15, box=True, anchor='mm'):
    f = font(size)
    if box:
        l, t, r, b = d.textbbox(xy, s, font=f, anchor=anchor)
        d.rectangle((l - 3 * SS, t - 2 * SS, r + 3 * SS, b + 2 * SS), fill='white')
    d.text(xy, s, font=f, fill='black', anchor=anchor)


def mask_from_rings(size, ringlists, P):
    m = Image.new('L', size, 0)
    md = ImageDraw.Draw(m)
    for rs in ringlists:
        for r in rs:
            if len(r) >= 3:
                md.polygon([P(x, y) for x, y in r], fill=255)
    return np.array(m) > 0


# ---------------------------------------------------------------- 図1 オーストラリアの地図
MZ, MW0, MN0 = DEM['map']['zoom'], DEM['map']['w'], DEM['map']['n']
W1, E1, S1, N1 = 110.0, 156.0, -45.0, -9.0
BINS = [0, 200, 500, 1000]
GRAY = [235, 214, 178, 130]   # 0〜200、200〜500、500〜1000、1000m以上


def fig1():
    x0, y0 = g.to_px(W1, N1, MZ, MW0, MN0)
    x1, y1 = g.to_px(E1, S1, MZ, MW0, MN0)
    h = H[int(y0):int(y1), int(x0):int(x1)]
    TW = 760 * SS
    K = TW / h.shape[1]
    big = np.array(Image.fromarray(h).resize((TW, int(h.shape[0] * K)), Image.BILINEAR))

    def P(lon, lat):
        x, y = g.to_px(lon, lat, MZ, W1, N1)
        return x * K, y * K
    size = (big.shape[1], big.shape[0])
    land = mask_from_rings(size, [GEO['land50'][a] for a in ('AUS', 'PNG', 'IDN', 'TLS', 'NZL')], P)
    lake = mask_from_rings(size, list(GEO['lakes50'].values()), P)
    A = np.full(big.shape, 255, np.uint8)
    idx = np.digitize(big, BINS)   # 0: 0m未満, 1: 0〜200 …
    for i, c in enumerate(GRAY, 1):
        A[land & (idx == i)] = c
    below = land & (idx == 0)
    A[below] = 255
    yy, xx = np.mgrid[0:A.shape[0], 0:A.shape[1]]
    A[lake & ~below] = 255
    A[below & (yy % (4 * SS) < SS) & (xx % (4 * SS) < SS)] = 40
    # 湖（塩湖）の輪郭
    edge = lake & ~(np.roll(lake, SS, 0) & np.roll(lake, -SS, 0) & np.roll(lake, SS, 1) & np.roll(lake, -SS, 1))
    A[edge] = 0
    img = Image.fromarray(A, 'L').convert('RGB')
    d = ImageDraw.Draw(img)
    for rs in [GEO['land50'][a] for a in ('AUS', 'PNG', 'IDN', 'TLS', 'NZL')]:
        for r in rs:
            d.line([P(x, y) for x, y in r] + [P(*r[0])], fill='black', width=SS)
    W_, H_ = img.size
    for lon in (115, 125, 135, 145, 155):
        x, _ = P(lon, N1)
        d.line((x, 0, x, 8 * SS), fill='black', width=SS)
        d.line((x, H_ - 8 * SS, x, H_), fill='black', width=SS)
        label(d, (x, H_ - 16 * SS), f'{lon}°E', 12)
    for lat in (-10, -20, -30, -40):
        _, y = P(W1, lat)
        d.line((0, y, 8 * SS, y), fill='black', width=SS)
        d.line((W_ - 8 * SS, y, W_, y), fill='black', width=SS)
        label(d, (W_ - 12 * SS, y - 10 * SS), f'{-lat}°S', 12, anchor='rm')
    # 線ア〜エ（西の海岸から東の海岸まで）
    L = DEM['profiles']['lines']
    for lat, k in (('-20.0', 'ア'), ('-24.0', 'イ'), ('-28.4', 'ウ'), ('-33.0', 'エ')):
        v = np.array(L[lat]['elev_m'])
        lo = np.array(L[lat]['lon'])
        a, b = LINE_ENDS[lat]
        xa, y = P(a, float(lat))
        xb, _ = P(b, float(lat))
        d.line((xa, y, xb, y), fill='black', width=3 * SS)
        for x in (xa, xb):
            d.line((x, y - 6 * SS, x, y + 6 * SS), fill='black', width=3 * SS)
        label(d, (xa - 16 * SS, y), k, 17)
    # 地点Ａ〜Ｃ
    for k, off in (('A', (16, -12)), ('B', (16, -6)), ('C', (-17, -12))):
        s = STN[k]
        x, y = P(GH[s]['lon'], GH[s]['lat'])
        r = 6 * SS
        d.ellipse((x - r, y - r, x + r, y + r), fill='white', outline='black', width=2 * SS)
        d.ellipse((x - 2 * SS, y - 2 * SS, x + 2 * SS, y + 2 * SS), fill='black')
        label(d, (x + off[0] * SS, y + off[1] * SS), FW[k], 17)
    # 縮尺（南緯30度付近）
    km = 500
    dlon = km / (111.32 * np.cos(np.radians(30)))
    x0_, y0_ = P(112.0, -42.5)
    x1_, _ = P(112.0 + dlon, -42.5)
    d.rectangle((x0_ - 6 * SS, y0_ - 26 * SS, x1_ + 40 * SS, y0_ + 6 * SS), fill='white')
    d.line((x0_, y0_, x1_, y0_), fill='black', width=2 * SS)
    for x in (x0_, x1_):
        d.line((x, y0_ - 5 * SS, x, y0_), fill='black', width=2 * SS)
    label(d, ((x0_ + x1_) / 2 + 10 * SS, y0_ - 14 * SS), '500km（南緯30度付近）', 11, box=False)
    # 凡例
    lg = Image.new('RGB', (W_, 46 * SS), 'white')
    ld = ImageDraw.Draw(lg)
    items = [('0m未満', 'below')] + [(t, c) for t, c in zip(['0〜200', '200〜500', '500〜1000', '1000m以上'], GRAY)] + [('湖（塩湖を含む）', 'lake')]
    x = 10 * SS
    for t, c in items:
        box = (x, 12 * SS, x + 22 * SS, 30 * SS)
        if c == 'below':
            ld.rectangle(box, fill='white', outline='black', width=SS)
            for y_ in range(box[1] + 2 * SS, box[3] - SS, 4 * SS):
                for x_ in range(box[0] + 2 * SS, box[2] - SS, 4 * SS):
                    ld.rectangle((x_, y_, x_ + SS - 1, y_ + SS - 1), fill=(40, 40, 40))
        elif c == 'lake':
            ld.rectangle(box, fill='white', outline='black', width=2 * SS)
        else:
            ld.rectangle(box, fill=(c, c, c), outline='black', width=SS)
        ld.text((x + 26 * SS, 21 * SS), t, font=font(12), fill='black', anchor='lm')
        x += 26 * SS + int(ld.textlength(t, font=font(12))) + 14 * SS
    full = Image.new('RGB', (W_, img.height + lg.height), 'white')
    full.paste(img, (0, 0))
    full.paste(lg, (0, img.height))
    ImageDraw.Draw(full).rectangle((0, 0, W_ - 1, img.height - 1), outline='black', width=2 * SS)
    return png(full, 760)


STN = {'A': 'ダーウィン', 'B': 'ケアンズ', 'C': 'ブルーム'}


def line_ends():
    """各線の西端・東端（海岸）。標高タイルの値が初めて／最後に0mを超える経度。"""
    out = {}
    for lat, p in DEM['profiles']['lines'].items():
        v = np.array(p['elev_m'])
        lo = np.array(p['lon'])
        landi = np.where(v > 0)[0]
        out[lat] = (float(lo[landi[0]]), float(lo[landi[-1]]))
    return out


LINE_ENDS = line_ends()


# ---------------------------------------------------------------- 図2 断面
def fig2(lat='-28.4'):
    p = DEM['profiles']['lines'][lat]
    lo = np.array(p['lon'])
    v = np.array(p['elev_m'])
    a, b = LINE_ENDS[lat]
    sel = (lo >= a) & (lo <= b)
    lo, v = lo[sel], v[sel]
    km = (lo - a) * 111.32 * np.cos(np.radians(abs(float(lat))))
    W_, H_ = 720 * SS, 270 * SS
    Lm, R, T, B = 64 * SS, 20 * SS, 24 * SS, 46 * SS
    img = Image.new('RGB', (W_, H_), 'white')
    d = ImageDraw.Draw(img)
    ymin, ymax = -200, 1200
    xmax = 4000

    def X(k):
        return Lm + k / xmax * (W_ - Lm - R)

    def Y(e):
        return H_ - B - (e - ymin) / (ymax - ymin) * (H_ - T - B)
    for e in range(-200, ymax + 1, 200):
        d.line((Lm, Y(e), W_ - R, Y(e)), fill=(205, 205, 205), width=SS)
        d.text((Lm - 8 * SS, Y(e)), f'{e:,}', font=font(12), fill='black', anchor='rm')
    for k in range(0, xmax + 1, 500):
        d.line((X(k), H_ - B, X(k), H_ - B + 5 * SS), fill='black', width=SS)
        d.text((X(k), H_ - B + 8 * SS), f'{k:,}', font=font(11), fill='black', anchor='mt')
    poly = [(X(km[0]), Y(ymin))] + [(X(k), Y(e)) for k, e in zip(km, v)] + [(X(km[-1]), Y(ymin))]
    d.polygon(poly, fill=(175, 175, 175))
    d.line([(X(k), Y(e)) for k, e in zip(km, v)], fill='black', width=2 * SS)
    d.line((Lm, Y(0), W_ - R, Y(0)), fill='black', width=2 * SS)
    i = int(np.argmin(v))
    xm, ym = X(km[i]), Y(v[i])
    d.line((xm, ym + 4 * SS, xm, Y(-120)), fill='black', width=SS)
    label(d, (xm, Y(-150)), f'最も低い地点（{v[i]:.0f}m）', 11)
    d.line((Lm, T, Lm, H_ - B), fill='black', width=SS)
    d.text((Lm - 56 * SS, T - 18 * SS), '（m）', font=font(12), fill='black')
    d.text(((W_ + Lm) / 2, H_ - 10 * SS), '西端からの距離（km）', font=font(12), fill='black', anchor='mm')
    return png(img, 720)


# ---------------------------------------------------------------- 雨温図
def climograph(st, title, w=236):
    T = GH[st]['TAVG']
    Pp = GH[st]['PRCP']
    W_, H_ = w * SS, 260 * SS
    L, R, Tp, B = 38 * SS, 40 * SS, 34 * SS, 30 * SS
    img = Image.new('RGB', (W_, H_), 'white')
    d = ImageDraw.Draw(img)
    tmin, tmax, pmax = 0, 40, 500
    ph = H_ - Tp - B

    def YT(t):
        return Tp + (tmax - t) / (tmax - tmin) * ph

    def YP(p):
        return Tp + (pmax - p) / pmax * ph
    cw = (W_ - L - R) / 12
    for t in range(0, 41, 5):
        d.line((L, YT(t), W_ - R, YT(t)), fill=(215, 215, 215), width=SS)
        d.text((L - 4 * SS, YT(t)), str(t), font=font(10), fill='black', anchor='rm')
    for p in range(0, 501, 100):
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
    d.text((W_ - R - 3 * SS, Tp + 3 * SS), f'年降水量 {GH[st]["PRCP_year"]:,.0f}mm', font=font(10), fill='black', anchor='rt')
    return img


FIG3 = (('ケアンズ', 'ア'), ('ブルーム', 'イ'), ('ダーウィン', 'ウ'))


def fig3():
    ims = [climograph(s, t) for s, t in FIG3]
    W_ = sum(i.width for i in ims) + 18 * SS * 2
    full = Image.new('RGB', (W_, ims[0].height + 30 * SS), 'white')
    x = 0
    for im in ims:
        full.paste(im, (x, 0))
        x += im.width + 18 * SS
    d = ImageDraw.Draw(full)
    d.text((W_ / 2, ims[0].height + 14 * SS), '折れ線は月平均気温（左の目盛り）、棒は月降水量（右の目盛り）', font=font(11), fill='black', anchor='mm')
    return png(full, 740)


# ---------------------------------------------------------------- 図4 ニュージーランド南島
NZ_LAB = {'Canterbury': 'P', 'Otago': 'Q', 'Southland': 'R'}
NZ_RAIN = ['Hokitika', 'Mt Cook', 'Lake Tekapo', 'Christchurch', 'Queenstown', 'Alexandra', 'Dunedin', 'Manapouri', 'Invercargill']
SOUTH = ['Southland', 'Otago', 'Canterbury', 'West Coast', 'Tasman District', 'Nelson City', 'Marlborough District']


def fig4():
    w, e, s, n = 166.0, 175.0, -47.6, -40.3
    TW = 620 * SS
    k = TW / (e - w)
    cosl = np.cos(np.radians(44))
    TH = int((n - s) * k / cosl)

    def P(lon, lat):
        return (lon - w) * k, (n - lat) * k / cosl
    img = Image.new('RGB', (TW, TH), 'white')
    d = ImageDraw.Draw(img)
    # 標高（z5 の格子から。陸地だけ）
    x0, y0 = g.to_px(w, n, MZ, MW0, MN0)
    x1, y1 = g.to_px(e, s, MZ, MW0, MN0)
    hh = H[int(y0):int(y1), int(x0):int(x1)]
    big = np.array(Image.fromarray(hh).resize((TW, TH), Image.BILINEAR))
    land = mask_from_rings((TW, TH), [GEO['nzregions10'][r] for r in SOUTH] + [GEO['nzregions10'][r] for r in GEO['nzregions10'] if r not in SOUTH], P)
    A = np.full(big.shape, 255, np.uint8)
    for lo_, hi_, c in ((0, 500, 238), (500, 1000, 205), (1000, 2000, 160), (2000, 9999, 110)):
        A[land & (big >= lo_) & (big < hi_)] = c
    A[land & (big < 0)] = 238
    img = Image.fromarray(A, 'L').convert('RGB')
    d = ImageDraw.Draw(img)
    for name, rs in GEO['nzregions10'].items():
        wd = 3 * SS if name in NZ_LAB else SS
        for r in rs:
            d.line([P(x, y) for x, y in r] + [P(*r[0])], fill='black', width=wd)
    # リージョンの記号
    for name, (lon, lat) in (('Canterbury', (171.75, -43.05)), ('Otago', (169.75, -45.45)), ('Southland', (167.95, -45.95))):
        x, y = P(lon, lat)
        f = font(22)
        l, t, r_, b = d.textbbox((x, y), FW[NZ_LAB[name]], font=f, anchor='mm')
        d.ellipse((l - 8 * SS, t - 8 * SS, r_ + 8 * SS, b + 8 * SS), fill='white', outline='black', width=2 * SS)
        d.text((x, y), FW[NZ_LAB[name]], font=f, fill='black', anchor='mm')
    # 年降水量
    st = FACTS['nz_rain_mm']['stations']
    offs = {'Hokitika': (-6, -14, 'rm'), 'Mt Cook': (-6, -12, 'rm'), 'Lake Tekapo': (8, 10, 'lm'), 'Christchurch': (8, 0, 'lm'),
            'Queenstown': (-8, -10, 'rm'), 'Alexandra': (8, 2, 'lm'), 'Dunedin': (8, 4, 'lm'), 'Manapouri': (-8, 10, 'rm'), 'Invercargill': (8, 10, 'lm')}
    for kk in NZ_RAIN:
        x, y = P(st[kk]['lon'], st[kk]['lat'])
        d.rectangle((x - 3 * SS, y - 3 * SS, x + 3 * SS, y + 3 * SS), fill='black')
        dx, dy, an = offs[kk]
        label(d, (x + dx * SS, y + dy * SS), f'{st[kk]["mm"]:,.0f}', 12, anchor=an)
    # 経緯度の目盛り
    for lon in (168, 170, 172, 174):
        x, _ = P(lon, n)
        d.line((x, 0, x, 7 * SS), fill='black', width=SS)
        label(d, (x, TH - 12 * SS), f'{lon}°E', 11)
    for lat in (-42, -44, -46):
        _, y = P(w, lat)
        d.line((0, y, 7 * SS, y), fill='black', width=SS)
        label(d, (14 * SS, y), f'{-lat}°S', 11, anchor='lm')
    km = 100
    x0_, y0_ = P(172.4, -46.9)
    x1_ = x0_ + km / (111.32 * cosl) * k
    d.line((x0_, y0_, x1_, y0_), fill='black', width=2 * SS)
    for x in (x0_, x1_):
        d.line((x, y0_ - 5 * SS, x, y0_), fill='black', width=2 * SS)
    label(d, ((x0_ + x1_) / 2, y0_ - 12 * SS), '100km', 11, box=False)
    lg = Image.new('RGB', (TW, 44 * SS), 'white')
    ld = ImageDraw.Draw(lg)
    x = 10 * SS
    for t, c in (('0〜500m', 238), ('500〜1000', 205), ('1000〜2000', 160), ('2000m以上', 110)):
        ld.rectangle((x, 12 * SS, x + 22 * SS, 30 * SS), fill=(c, c, c), outline='black', width=SS)
        ld.text((x + 26 * SS, 21 * SS), t, font=font(12), fill='black', anchor='lm')
        x += 26 * SS + int(ld.textlength(t, font=font(12))) + 12 * SS
    ld.rectangle((x, 18 * SS, x + 6 * SS, 24 * SS), fill='black')
    ld.text((x + 10 * SS, 21 * SS), '観測地点と年降水量（mm）', font=font(12), fill='black', anchor='lm')
    full = Image.new('RGB', (TW, TH + lg.height), 'white')
    full.paste(img, (0, 0))
    full.paste(lg, (0, TH))
    ImageDraw.Draw(full).rectangle((0, 0, TW - 1, TH - 1), outline='black', width=2 * SS)
    return png(full, 620)


# ---------------------------------------------------------------- 図5 輸出相手国の割合
def fig5():
    D = FACTS['aus_trade']['dest_1963_2013']
    cats = ['イギリス', '日本', '中国', 'その他のアジア', 'アメリカ合衆国', 'その他']
    shade = [(255, 255, 255), (120, 120, 120), (60, 60, 60), (175, 175, 175), (225, 225, 225), (255, 255, 255)]
    hatch = [False, False, False, False, False, True]
    W_, H_ = 740 * SS, 196 * SS
    L, R = 90 * SS, 20 * SS
    img = Image.new('RGB', (W_, H_), 'white')
    d = ImageDraw.Draw(img)

    def X(p):
        return L + p / 100 * (W_ - L - R)
    for i, yr in enumerate(('1963-64', '2013-14')):
        y0 = 20 * SS + i * 64 * SS
        y1 = y0 + 40 * SS
        v = D[yr]
        vals = [v['イギリス'], v['日本'], v['中国'], v['その他のアジア'], v['アメリカ合衆国']]
        vals.append(round(100 - sum(vals), 1))
        acc = 0
        for c, val, sh, ht in zip(cats, vals, shade, hatch):
            xa, xb = X(acc), X(acc + val)
            d.rectangle((xa, y0, xb, y1), fill=sh, outline='black', width=SS)
            if ht:
                for xx in range(int(xa) - 40 * SS, int(xb), 7 * SS):
                    d.line((max(xx, xa), y1 - max(0, xa - xx), min(xx + 40 * SS, xb), y0 + max(0, xx + 40 * SS - xb)), fill=(150, 150, 150), width=SS)
                d.rectangle((xa, y0, xb, y1), outline='black', width=SS)
            if val >= 3:
                col = 'white' if sh[0] < 130 else 'black'
                d.text(((xa + xb) / 2, (y0 + y1) / 2), f'{val:.1f}', font=font(11), fill=col, anchor='mm')
            else:
                d.text(((xa + xb) / 2, y0 - 2 * SS), f'{val:.1f}', font=font(10), fill='black', anchor='mb')
            acc += val
        d.text((L - 8 * SS, (y0 + y1) / 2), f'{yr}年度', font=font(12), fill='black', anchor='rm')
    for p in range(0, 101, 20):
        d.text((X(p), 150 * SS), f'{p}', font=font(10), fill='black', anchor='mt')
    d.text((W_ - R, 136 * SS), '（%）', font=font(10), fill='black', anchor='rb')
    # 凡例
    x = L
    y = 168 * SS
    for c, sh, ht in zip(cats, shade, hatch):
        d.rectangle((x, y, x + 18 * SS, y + 14 * SS), fill=sh, outline='black', width=SS)
        if ht:
            for xx in range(0, 18 * SS, 6 * SS):
                d.line((x + xx, y + 14 * SS, x + min(xx + 14 * SS, 18 * SS), y + max(0, 14 * SS - (18 * SS - xx))), fill=(150, 150, 150), width=SS)
            d.rectangle((x, y, x + 18 * SS, y + 14 * SS), outline='black', width=SS)
        d.text((x + 22 * SS, y + 7 * SS), c, font=font(11), fill='black', anchor='lm')
        x += 22 * SS + int(d.textlength(c, font=font(11))) + 16 * SS
    return png(img, 740)


# ---------------------------------------------------------------- 図6 太平洋の島々
def fig6():
    w, e, s, n = 140.0, 215.0, -26.0, 14.0
    TW = 760 * SS
    k = TW / (e - w)
    TH = int((n - s) * k)

    def P(lon, lat):
        if lon < 0:
            lon += 360
        return (lon - w) * k, (n - lat) * k
    img = Image.new('RGB', (TW, TH), 'white')
    d = ImageDraw.Draw(img)
    for lat in (-20, -10, 0, 10):
        _, y = P(w, lat)
        d.line((0, y, TW, y), fill=(200, 200, 200), width=SS)
        label(d, (14 * SS, y), '赤道' if lat == 0 else f'{abs(lat)}°{"N" if lat > 0 else "S"}', 11, anchor='lm')
    for lon in (150, 160, 170, 180, 190, 200, 210):
        x, _ = P(lon, n)
        d.line((x, 0, x, TH), fill=(200, 200, 200), width=SS)
        t = '180°' if lon == 180 else (f'{lon}°E' if lon < 180 else f'{360 - lon}°W')
        label(d, (x, TH - 12 * SS), t, 11)
    for a, rs in GEO['pacific10'].items():
        for r in rs:
            pts = [P(x if x > 0 else x + 360, y) for x, y in r]
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            if max(xs) - min(xs) < 2.5 * SS and max(ys) - min(ys) < 2.5 * SS:
                cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
                d.ellipse((cx - 1.6 * SS, cy - 1.6 * SS, cx + 1.6 * SS, cy + 1.6 * SS), fill='black')
            else:
                d.polygon(pts, fill=(150, 150, 150), outline='black')
    # 記号
    marks = [('P', 173.0, 1.5, (0, -22)), ('P', 188.5, -3.8, (0, -22)), ('P', 202.6, 1.9, (24, 0)), ('Q', 184.8, -21.2, (24, 0)), ('R', 187.8, -13.8, (-6, -20))]
    for kk, lon, lat, (dx, dy) in marks:
        x, y = P(lon, lat)
        label(d, (x + dx * SS, y + dy * SS), FW[kk], 16)
    ImageDraw.Draw(img).rectangle((0, 0, TW - 1, TH - 1), outline='black', width=2 * SS)
    return png(img, 760)


# ---------------------------------------------------------------- ページ
nums = ['①', '②', '③', '④', '⑤', '⑥']


def choices(head, rows):
    t = '<table class="ch"><tr><th></th>' + ''.join(f'<th>{nums[i]}</th>' for i in range(len(rows[0]))) + '</tr>'
    for h_, r in zip(head, rows):
        t += f'<tr><th>{h_}</th>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>'
    return t + '</table>'


def perm3(a, b, c):
    return [[a, a, b, b, c, c], [b, c, a, c, a, b], [c, b, c, a, b, a]]


def mark(nn):
    return f'<span class="mark">{nn}</span>'


LV = FACTS['nz_livestock']
IR = FACTS['nz_irrigated_ha']


def man(x):
    return f'{x / 10000:,.1f}'


def sen(x):
    return f'{x / 1000:,.1f}'


T1 = (('ア', 'Canterbury'), ('イ', 'Southland'), ('ウ', 'Otago'))
rows1 = ''.join(f'<tr><th>{a}</th><td>{man(LV[r]["dairy"]["2003"])}</td><td>{man(LV[r]["dairy"]["2023"])}</td><td>{man(LV[r]["sheep"]["2003"])}</td><td>{man(LV[r]["sheep"]["2023"])}</td><td>{sen(IR[r]["2002"])}</td><td>{sen(IR[r]["2022"])}</td></tr>' for a, r in T1)
TI = FACTS['aus_trade']['top_items_1963_2013']
PT = FACTS['aus_trade']['partner_2023_24']
PA = FACTS['pacific']
T4 = (('ア', 'Tonga'), ('イ', 'Kiribati'), ('ウ', 'Samoa'))
rows4 = ''.join(f'<tr><th>{a}</th><td>{PA[c]["area_km2"]:,}</td><td>{PA[c]["eez_km2"] / 10000:,.1f}</td><td>{PA[c]["pop"] / 10000:,.1f}</td></tr>' for a, c in T4)


html = f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>演習14 第6問 オセアニアの地誌</title>
{STYLE}
<style>u{{text-decoration:none;border-bottom:1.5px solid #000}}</style>
</head><body><main>
<h1>第6問　オセアニアの地誌（配点 17）</h1>
<p class="meta">解答番号 26 〜 30 ／ 目標 10分 ／ 演習14</p>
<p class="lead">オーストラリア、ニュージーランドと太平洋の島々に関する次の問い（問1〜5）に答えよ。</p>

<section>
<p><span class="q">問1</span>　次の図1は、オーストラリアとその周辺を示したものであり、図2は、図1中の線ア〜エのいずれかに沿った地形の断面を示したものである。図2に該当する線を、後の①〜④のうちから一つ選べ。{mark(26)}</p>
<p class="figtitle">図1</p>
{fig1()}
<p class="src">線ア〜エは、いずれも緯線に沿って、西の海岸から東の海岸まで引いたもの。AWS Terrain Tiles、Natural Earthにより作成。</p>
<p class="figtitle">図2</p>
{fig2()}
<p class="src">高さは強調して表現している。太い横線は海面（0m）。AWS Terrain Tilesにより作成。</p>
<ol class="opts"><li>①　ア</li><li>②　イ</li><li>③　ウ</li><li>④　エ</li></ol>
</section>

<section>
<p><span class="q">問2</span>　オーストラリア北部は、南半球の夏にあたる時期に雨が多く、冬にあたる時期には南東からの貿易風が卓越する。次の図3中のア〜ウは、図1中の地点Ａ〜Ｃのいずれかにおける月平均気温と月降水量を示したものである。Ａ〜Ｃとア〜ウとの正しい組合せを、後の①〜⑥のうちから一つ選べ。{mark(27)}</p>
<p class="figtitle">図3</p>
{fig3()}
<p class="src">1991〜2020年の平均値。各月の欠測の少ない年だけを用いた。NOAA（アメリカ海洋大気庁）の資料により作成。</p>
{choices(['Ａ', 'Ｂ', 'Ｃ'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問3</span>　ニュージーランドの南島では、2000年代以降、羊が減り、乳牛が増えた地域が多い。次の図4は、南島の地形と、いくつかの地点の年降水量を示したものであり、表1中のア〜ウは、図4中の地域Ｐ〜Ｒのいずれかについて、乳牛と羊の頭数、灌漑された農地の面積を示したものである。南島には、西から偏西風が吹きつける。Ｐ〜Ｒとア〜ウとの正しい組合せを、後の①〜⑥のうちから一つ選べ。{mark(28)}</p>
<p class="figtitle">図4</p>
{fig4()}
<p class="src">太線は地域Ｐ〜Ｒの範囲、細線はそのほかの地域の境界。年降水量は1991〜2020年の平年値。NIWA（ニュージーランド国立水圏大気研究所）、AWS Terrain Tiles、Natural Earthにより作成。</p>
<p class="figtitle">表1</p>
<table><tr><th rowspan="2"></th><th colspan="2">乳牛（万頭）</th><th colspan="2">羊（万頭）</th><th colspan="2">灌漑された農地（千ha）</th></tr>
<tr><th>2003年</th><th>2023年</th><th>2003年</th><th>2023年</th><th>2002年</th><th>2022年</th></tr>
{rows1}</table>
<p class="src">頭数は各年6月30日現在。Stats NZ（ニュージーランド統計局）の資料により作成。</p>
{choices(['Ｐ', 'Ｑ', 'Ｒ'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問4</span>　高校生のユウさんは、オーストラリアの輸出の変化について調べ、次の図5と表2・表3を作成し、わかったことをメモにまとめた。メモ中の下線部①〜④のうちから、<b>適当でないもの</b>を一つ選べ。{mark(29)}</p>
<p class="figtitle">図5　オーストラリアの財の輸出額の相手国・地域別の割合</p>
{fig5()}
<p class="src">年度は7月から翌年6月まで。DFAT（オーストラリア外務貿易省）の資料により作成。</p>
<p class="figtitle">表2　オーストラリアの輸出額の上位3品目（百万豪ドル）</p>
<table><tr><th colspan="2">1963-64年度</th><th colspan="2">2013-14年度</th></tr>
<tr><td>羊毛</td><td>{TI['1963-64']['羊毛']:,}</td><td>鉄鉱石</td><td>{TI['2013-14']['鉄鉱石']:,}</td></tr>
<tr><td>小麦</td><td>{TI['1963-64']['小麦']:,}</td><td>石炭</td><td>{TI['2013-14']['石炭']:,}</td></tr>
<tr><td>牛肉</td><td>{TI['1963-64']['牛肉']:,}</td><td>天然ガス</td><td>{TI['2013-14']['天然ガス']:,}</td></tr>
<tr><th>輸出総額</th><td>{TI['1963-64']['total']:,}</td><th>輸出総額</th><td>{TI['2013-14']['total']:,}</td></tr></table>
<p class="src">財とサービスの輸出の合計。DFATの資料により作成。</p>
<p class="figtitle">表3　オーストラリアから中国・日本への輸出額と主な品目（2023-24年度、十億豪ドル）</p>
<table><tr><th>相手国</th><th>輸出総額</th><th colspan="3">主な品目</th></tr>
<tr><th>中国</th><td>{PT['中国']['total']}</td><td>鉄鉱石 {PT['中国']['鉄鉱石']}</td><td>天然ガス {PT['中国']['天然ガス']}</td><td>石炭 {PT['中国']['石炭']}</td></tr>
<tr><th>日本</th><td>{PT['日本']['total']}</td><td>石炭 {PT['日本']['石炭']}</td><td>天然ガス {PT['日本']['天然ガス']}</td><td>鉄鉱石 {PT['日本']['鉄鉱石']}</td></tr></table>
<p class="src">財とサービスの輸出の合計。DFATの資料により作成。</p>
<div class="memo">・1963-64年度には、①<u>羊毛・小麦・牛肉の3品目で輸出総額の半分を上回っており、最大の輸出相手国はイギリスであった</u>。<br>
・②<u>イギリス向けの割合は、2013-14年度までに20ポイント以上低下した。この間にイギリスがEC（ヨーロッパ共同体）に加盟したことが背景の一つである</u>。<br>
・2013-14年度には、③<u>アジア向けが財の輸出額の8割を超え、そのうち中国と日本の2か国で、アジア向けの4分の3以上を占めていた</u>。<br>
・2023-24年度には、④<u>日本向けでは石炭と天然ガスを合わせると輸出総額の6割を超え、中国向けでは鉄鉱石だけで輸出総額の半分を超えていた</u>。</div>
</section>

<section>
<p><span class="q">問5</span>　太平洋の島国の多くは、陸地が狭い一方で、広い排他的経済水域（EEZ）をもつ。次の図6中のＰ〜Ｒは、太平洋の島国を示したものであり、表4中のア〜ウは、Ｐ〜Ｒのいずれかについて、面積、EEZの面積、人口を示したものである。Ｐに該当するものをア〜ウのうちから選び、Ｐの経済について述べた後の文ＸとＹのうちから正しいものを選んだとき、その組合せとして最も適当なものを、後の①〜⑥のうちから一つ選べ。{mark(30)}</p>
<p class="figtitle">図6</p>
{fig6()}
<p class="src">灰色は島、黒い点は図では小さすぎる島の位置。Ｐは三つの島群からなる一つの国である。Natural Earthにより作成。</p>
<p class="figtitle">表4</p>
<table><tr><th></th><th>面積（km²）</th><th>EEZの面積（万km²）</th><th>人口（万人）</th></tr>
{rows4}</table>
<p class="src">人口は2020年または2021年の国勢調査による。各国の統計などにより作成。</p>
<p>Ｘ　海底から採掘したマンガン団塊などの鉱物資源の輸出額が、国内総生産（GDP）の4割を上回っている。<br>
Ｙ　外国の漁船にEEZ内でのマグロ類などの操業を認めて受け取る入漁料が、国内総生産（GDP）の4割を上回る年が続いている。</p>
{choices(['Ｐ', 'Ｐの経済'], [['ア', 'ア', 'イ', 'イ', 'ウ', 'ウ'], ['Ｘ', 'Ｙ', 'Ｘ', 'Ｙ', 'Ｘ', 'Ｙ']])}
</section>
</main></body></html>
'''
html = compress_text(html)
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(html)
key = {'title': '第6問　オセアニアの地誌', 'dai': 6, 'start': 26, 'keys': [3, 5, 2, 3, 4], 'points': [3, 4, 3, 4, 3], 'n': [4, 6, 6, 4, 6]}
json.dump(key, open(os.path.join(OUT, 'key.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('wrote', OUT, len(html) // 1024, 'KB')
