"""演習14 第6問　ヨーロッパ（EUの国々）の地誌（大問1つ、解答番号26〜30）を組み立てる。
データ:
  tools/data/m14_q6_europe_dem.json   断面（問1）と水路の縦断面（問5）。tools/build_m14_q6_europe_dem.py で作る
  tools/data/m14_q6_europe_map.npz    図1の標高の格子（z5）
  tools/data/m14_q6_europe_ne.json    国境（Natural Earth 50m）
  tools/data/m14_q6_europe_facts.json 統計（Eurostat・OICA）と運河の閘門の表。出典は同ファイル内
図はすべて PIL で PNG に描き、base64 で埋め込む。
使い方: python3 tools/build_m14_q6_europe.py
出力: practice/m14_q6_europe/index.html, key.json（kaisetsu.md は手で書く）
"""
import base64, io, json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from compress_images import compress_text  # noqa: E402  読むだけ

ROOT = os.path.join(HERE, '..')
OUT = os.path.join(ROOT, 'practice', 'm14_q6_europe')
os.makedirs(OUT, exist_ok=True)
STYLE = open(os.path.join(HERE, 'page_style.html'), encoding='utf-8').read()
DEM = json.load(open(os.path.join(HERE, 'data', 'm14_q6_europe_dem.json'), encoding='utf-8'))
FA = json.load(open(os.path.join(HERE, 'data', 'm14_q6_europe_facts.json'), encoding='utf-8'))
NE = json.load(open(os.path.join(HERE, 'data', 'm14_q6_europe_ne.json'), encoding='utf-8'))['polys']
HM = np.load(os.path.join(HERE, 'data', 'm14_q6_europe_map.npz'))['elev'].astype(np.float32)

FONT = '/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf'
SS = 2
FIGDIR = os.environ.get('FIGDIR')  # 確認用に PNG を書き出す先（任意）
_figno = [0]


def font(px):
    return ImageFont.truetype(FONT, int(px * SS))


def png(img, width):
    img = img.resize((width, int(img.height * width / img.width)), Image.LANCZOS)
    if FIGDIR:
        _figno[0] += 1
        img.save(os.path.join(FIGDIR, f'fig{_figno[0]}.png'))
    buf = io.BytesIO()
    img.save(buf, 'PNG', optimize=True)
    return f'<img src="data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}" style="max-width:100%;height:auto;display:block;margin:8px auto" width="{width}" alt="">'


def label(d, xy, s, size=15, box=True, anchor='mm', fill='black'):
    f = font(size)
    if box:
        l, t, r, b = d.textbbox(xy, s, font=f, anchor=anchor)
        d.rectangle((l - 3 * SS, t - 2 * SS, r + 3 * SS, b + 2 * SS), fill='white')
    d.text(xy, s, font=f, fill=fill, anchor=anchor)


def deg2num(lon, lat, z):
    n = 2 ** z
    return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n


# ---------------------------------------------------------------- 図1 地図と線ア〜エ
BINS = [0, 200, 500, 1000, 2000]
GRAY = [255, 236, 210, 178, 132, 80]


def fig1():
    M = DEM['map']
    TW = 760 * SS
    K = TW / HM.shape[1]
    idx = np.digitize(HM, BINS)
    a = np.zeros(HM.shape, np.uint8)
    for i, c in enumerate(GRAY):
        a[idx == i] = c
    img = Image.fromarray(a, 'L').resize((TW, int(HM.shape[0] * K)), Image.NEAREST).convert('RGB')
    d = ImageDraw.Draw(img)
    X0, Y0 = deg2num(M['w'], M['n'], M['z'])

    def P(lon, lat):
        x, y = deg2num(lon, lat, M['z'])
        return (x - X0) * 256 * K, (y - Y0) * 256 * K
    # 海岸線と国境（細線）
    for p in NE:
        ring = [P(x, y) for x, y in p['ring']]
        if len(ring) > 2:
            d.line(ring + [ring[0]], fill=(90, 90, 90), width=SS)
    W_, H_ = img.size
    for lon in (0, 10, 20, 30):
        x, _ = P(lon, M['n'])
        d.line((x, H_ - 8 * SS, x, H_), fill='black', width=SS)
        label(d, (x, H_ - 16 * SS), f'{lon}°E' if lon else '0°', 12)
    for lat in (40, 50, 60):
        _, y = P(M['w'], lat)
        d.line((W_ - 8 * SS, y, W_, y), fill='black', width=SS)
        label(d, (W_ - 12 * SS, y - 10 * SS), f'{lat}°N', 12, anchor='rm')
    # 線
    for k, pr in DEM['profiles'].items():
        x0, y = P(pr['lon0'], pr['lat'])
        x1, _ = P(pr['lon1'], pr['lat'])
        d.line((x0, y, x1, y), fill='black', width=4 * SS)
        d.line((x0, y, x1, y), fill='white', width=SS)
        for x in (x0, x1):
            d.line((x, y - 7 * SS, x, y + 7 * SS), fill='black', width=3 * SS)
        label(d, (x0 - 16 * SS, y), k, 17)
    # 縮尺（北緯50度付近）
    km = 500
    dlon = km / (111.32 * math.cos(math.radians(50)))
    x0, y0 = P(-10.5, 37.0)
    x1, _ = P(-10.5 + dlon, 37.0)
    d.rectangle((x0 - 6 * SS, y0 - 26 * SS, x1 + 8 * SS, y0 + 6 * SS), fill='white')
    d.line((x0, y0, x1, y0), fill='black', width=2 * SS)
    for x in (x0, x1):
        d.line((x, y0 - 5 * SS, x, y0), fill='black', width=2 * SS)
    label(d, ((x0 + x1) / 2, y0 - 14 * SS), '500km（北緯50度付近）', 11, box=False)
    # 凡例
    lg = Image.new('RGB', (W_, 46 * SS), 'white')
    ld = ImageDraw.Draw(lg)
    items = [('海', 255), ('0〜200', 236), ('200〜500', 210), ('500〜1000', 178), ('1000〜2000', 132), ('2000m以上', 80)]
    x = 10 * SS
    for t, c in items:
        ld.rectangle((x, 12 * SS, x + 22 * SS, 30 * SS), fill=(c, c, c), outline='black', width=SS)
        ld.text((x + 26 * SS, 21 * SS), t, font=font(12), fill='black', anchor='lm')
        x += 26 * SS + int(ld.textlength(t, font=font(12))) + 14 * SS
    ld.text((x + 6 * SS, 21 * SS), '細線は海岸線と国境', font=font(12), fill='black', anchor='lm')
    full = Image.new('RGB', (W_, img.height + lg.height), 'white')
    full.paste(img, (0, 0))
    full.paste(lg, (0, img.height))
    ImageDraw.Draw(full).rectangle((0, 0, W_ - 1, img.height - 1), outline='black', width=2 * SS)
    return png(full, 760)


# ---------------------------------------------------------------- 図2 断面
def fig2():
    v = np.array(DEM['profiles']['ウ']['elev_m'], float)
    km = np.arange(len(v))
    W_, H_ = 720 * SS, 250 * SS
    L, R, T, B = 60 * SS, 20 * SS, 20 * SS, 44 * SS
    img = Image.new('RGB', (W_, H_), 'white')
    d = ImageDraw.Draw(img)
    ymax = 2000

    def X(k):
        return L + k / (len(v) - 1) * (W_ - L - R)

    def Y(e):
        return H_ - B - e / ymax * (H_ - T - B)
    for e in range(0, ymax + 1, 500):
        d.line((L, Y(e), W_ - R, Y(e)), fill=(205, 205, 205), width=SS)
        d.text((L - 8 * SS, Y(e)), f'{e:,}', font=font(12), fill='black', anchor='rm')
    for k in range(0, 661, 100):
        d.line((X(k), H_ - B, X(k), H_ - B + 5 * SS), fill='black', width=SS)
        d.text((X(k), H_ - B + 8 * SS), str(k), font=font(11), fill='black', anchor='mt')
    pts = [(X(a), Y(max(b, 0))) for a, b in zip(km, v)]
    d.polygon([(X(0), Y(0))] + pts + [(X(km[-1]), Y(0))], fill=(170, 170, 170))
    d.line(pts, fill='black', width=SS)
    d.line((L, Y(0), W_ - R, Y(0)), fill='black', width=SS)
    d.line((L, T, L, H_ - B), fill='black', width=SS)
    d.text((L - 50 * SS, T - 16 * SS), '（m）', font=font(12), fill='black')
    d.text(((L + W_ - R) / 2, H_ - 12 * SS), '西端からの距離（km）', font=font(12), fill='black', anchor='mm')
    return png(img, 720)


# ---------------------------------------------------------------- 図3 1人当たりGDPの推移（問2）
def fig3():
    G = FA['gdp_pps_index']
    yrs = G['years']
    series = [('ドイツ', G['DE'], 'dash'), ('ア', G['PL'], 'solid'), ('イ', G['RO'], 'dot'), ('ウ', G['EL'], 'thick')]
    W_, H_ = 720 * SS, 330 * SS
    L, R, T, B = 56 * SS, 80 * SS, 20 * SS, 40 * SS
    img = Image.new('RGB', (W_, H_), 'white')
    d = ImageDraw.Draw(img)
    ymin, ymax = 20, 140

    def X(y):
        return L + (y - yrs[0]) / (yrs[-1] - yrs[0]) * (W_ - L - R)

    def Y(v):
        return H_ - B - (v - ymin) / (ymax - ymin) * (H_ - T - B)
    for v in range(ymin, ymax + 1, 20):
        d.line((L, Y(v), W_ - R, Y(v)), fill=(205, 205, 205) if v != 100 else (110, 110, 110), width=SS)
        d.text((L - 8 * SS, Y(v)), str(v), font=font(12), fill='black', anchor='rm')
    for y in range(2000, 2025, 4):
        d.line((X(y), H_ - B, X(y), H_ - B + 5 * SS), fill='black', width=SS)
        d.text((X(y), H_ - B + 8 * SS), str(y), font=font(11), fill='black', anchor='mt')
    d.text((X(2024) + 6 * SS, H_ - B + 8 * SS), '（年）', font=font(11), fill='black', anchor='lt')
    d.line((L, T, L, H_ - B), fill='black', width=SS)
    d.line((L, H_ - B, W_ - R, H_ - B), fill='black', width=SS)
    for name, vals, sty in series:
        pts = [(X(y), Y(v)) for y, v in zip(yrs, vals)]
        if sty == 'dash':
            for i in range(len(pts) - 1):
                if i % 2 == 0:
                    d.line(pts[i:i + 2], fill='black', width=2 * SS)
        elif sty == 'dot':
            d.line(pts, fill='black', width=2 * SS)
            for p in pts:
                d.ellipse((p[0] - 3 * SS, p[1] - 3 * SS, p[0] + 3 * SS, p[1] + 3 * SS), fill='white', outline='black', width=SS)
        elif sty == 'thick':
            d.line(pts, fill='black', width=4 * SS)
        else:
            d.line(pts, fill='black', width=2 * SS)
            for p in pts:
                d.rectangle((p[0] - 2.5 * SS, p[1] - 2.5 * SS, p[0] + 2.5 * SS, p[1] + 2.5 * SS), fill='black')
        ly = Y({'ア': 88, 'イ': 77, 'ウ': 64}.get(name, vals[-1]))
        d.line((pts[-1][0] + 2 * SS, pts[-1][1], pts[-1][0] + 14 * SS, ly), fill='black', width=SS)
        label(d, (pts[-1][0] + 16 * SS, ly), name, 14, box=False, anchor='lm')
    d.text((L + 6 * SS, Y(100) - 4 * SS), 'EU平均＝100', font=font(11), fill='black', anchor='lb')
    return png(img, 720)


# ---------------------------------------------------------------- 図4 自動車生産台数（問3）
def fig4():
    C = FA['car_production']
    rows = [('ドイツ', 'DE'), ('フランス', 'FR'), ('Ｐ', 'CZ'), ('Ｑ', 'PL')]
    W_, H_ = 640 * SS, 250 * SS
    L, R, T, B = 90 * SS, 70 * SS, 30 * SS, 34 * SS
    img = Image.new('RGB', (W_, H_), 'white')
    d = ImageDraw.Draw(img)
    vmax = 600

    def X(v):
        return L + v / vmax * (W_ - L - R)
    for v in range(0, vmax + 1, 100):
        d.line((X(v), T - 6 * SS, X(v), H_ - B), fill=(210, 210, 210), width=SS)
        d.text((X(v), H_ - B + 6 * SS), str(v), font=font(11), fill='black', anchor='mt')
    d.text((W_ - R + 8 * SS, H_ - B + 6 * SS), '（万台）', font=font(11), fill='black', anchor='lt')
    rh = (H_ - T - B) / len(rows)
    for i, (nm, k) in enumerate(rows):
        y = T + i * rh
        d.text((L - 10 * SS, y + rh / 2), nm, font=font(14), fill='black', anchor='rm')
        for j, yr in enumerate(('2000', '2023')):
            v = C[yr][k] / 10000
            y0 = y + rh * (0.14 + 0.36 * j)
            y1 = y0 + rh * 0.32
            d.rectangle((X(0), y0, X(v), y1), fill=(255, 255, 255) if j == 0 else (120, 120, 120), outline='black', width=SS)
            d.text((X(v) + 5 * SS, (y0 + y1) / 2), f'{v:,.0f}', font=font(11), fill='black', anchor='lm')
    d.line((X(0), T - 6 * SS, X(0), H_ - B), fill='black', width=SS)
    # 凡例
    lx = X(380)
    for j, t in enumerate(('2000年', '2023年')):
        yy = T - 22 * SS + 0 * j
        xx = lx + j * 90 * SS
        d.rectangle((xx, yy, xx + 18 * SS, yy + 11 * SS), fill=(255, 255, 255) if j == 0 else (120, 120, 120), outline='black', width=SS)
        d.text((xx + 22 * SS, yy + 5.5 * SS), t, font=font(12), fill='black', anchor='lm')
    return png(img, 640)


# ---------------------------------------------------------------- 図5 水路の地図（問5）
EU = set(FA['eu_members_2025'])


def fig5():
    w, s, e, n = -1.0, 41.5, 31.0, 56.0
    TW = 760 * SS
    x0, y0 = deg2num(w, n, 8)
    x1, y1 = deg2num(e, s, 8)
    K = TW / ((x1 - x0) * 256)
    TH = int((y1 - y0) * 256 * K)

    def P(lon, lat):
        x, y = deg2num(lon, lat, 8)
        return (x - x0) * 256 * K, (y - y0) * 256 * K
    img = Image.new('RGB', (TW, TH), (226, 226, 226))
    d = ImageDraw.Draw(img)
    for p in NE:
        ring = [P(x, y) for x, y in p['ring']]
        if len(ring) > 2:
            d.polygon(ring, fill=(185, 185, 185) if p['iso'] in EU else (255, 255, 255))
    for p in NE:
        ring = [P(x, y) for x, y in p['ring']]
        if len(ring) > 2:
            d.line(ring + [ring[0]], fill=(40, 40, 40), width=SS)
    WW = DEM['waterway']
    north = [P(a, b) for a, b in zip(WW['north']['lon'], WW['north']['lat'])]
    dan = [P(a, b) for a, b in zip(WW['danube']['lon'], WW['danube']['lat'])]
    for line in (north, dan):
        d.line(line, fill='white', width=7 * SS)
        d.line(line, fill='black', width=4 * SS)
    # 運河（バンベルク→ケルハイム、直線で模式的に）
    a, b = north[-1], dan[0]
    nseg = 10
    for i in range(nseg):
        if i % 2 == 0:
            p0 = (a[0] + (b[0] - a[0]) * i / nseg, a[1] + (b[1] - a[1]) * i / nseg)
            p1 = (a[0] + (b[0] - a[0]) * (i + 1) / nseg, a[1] + (b[1] - a[1]) * (i + 1) / nseg)
            d.line((p0, p1), fill='black', width=4 * SS)
    for q, t, off in ((north[0], 'Ｓ', (-14, -14)), (dan[-1], 'Ｔ', (16, -14))):
        r = 6 * SS
        d.ellipse((q[0] - r, q[1] - r, q[0] + r, q[1] + r), fill='white', outline='black', width=2 * SS)
        label(d, (q[0] + off[0] * SS, q[1] + off[1] * SS), t, 16)
    label(d, P(3.0, 54.6), '北海', 14)
    label(d, P(30.0, 43.4), '黒海', 14)
    d.rectangle((0, 0, TW - 1, TH - 1), outline='black', width=2 * SS)
    lg = Image.new('RGB', (TW, 44 * SS), 'white')
    ld = ImageDraw.Draw(lg)
    x = 10 * SS
    for t, c in (('EU加盟国', (185, 185, 185)), ('EU非加盟国', (255, 255, 255)), ('海', (226, 226, 226))):
        ld.rectangle((x, 12 * SS, x + 22 * SS, 30 * SS), fill=c, outline='black', width=SS)
        ld.text((x + 26 * SS, 21 * SS), t, font=font(12), fill='black', anchor='lm')
        x += 26 * SS + int(ld.textlength(t, font=font(12))) + 16 * SS
    ld.line((x, 21 * SS, x + 30 * SS, 21 * SS), fill='black', width=4 * SS)
    ld.text((x + 36 * SS, 21 * SS), '河川', font=font(12), fill='black', anchor='lm')
    x += 36 * SS + int(ld.textlength('河川', font=font(12))) + 16 * SS
    for i in range(3):
        ld.line((x + i * 12 * SS, 21 * SS, x + i * 12 * SS + 6 * SS, 21 * SS), fill='black', width=4 * SS)
    ld.text((x + 40 * SS, 21 * SS), '運河（模式的に示した）', font=font(12), fill='black', anchor='lm')
    full = Image.new('RGB', (TW, TH + lg.height), 'white')
    full.paste(img, (0, 0))
    full.paste(lg, (0, TH))
    return png(full, 760)


# ---------------------------------------------------------------- 図6 水路の縦断面（問5）
def canal_steps():
    """運河キロ程と水面の標高の階段（北端0km＝マイン川、南端171km＝ドナウ川）"""
    locks = FA['main_danube_canal']['locks']
    pts = [(0.0, round(locks[0][2] - locks[0][3], 2))]
    for i, (nm, km, up, drop) in enumerate(locks):
        low = up - drop
        if i <= 10:      # 北側: 下流（北）側が低い
            pts += [(km, low), (km, up)]
        else:            # 南側: 下流（南）側が低い
            pts += [(km, up), (km, low)]
    pts.append((float(FA['main_danube_canal']['length_km']), pts[-1][1]))
    return pts


def fig6():
    WW = DEM['waterway']
    nk, nv = WW['north']['km'], WW['north']['elev_m']
    nlen = nk[-1]
    CL = FA['main_danube_canal']['length_km']
    cs = canal_steps()
    dk = [nlen + CL + x for x in WW['danube']['km']]
    dv = WW['danube']['elev_m']
    xs = list(nk) + [nlen + a for a, _ in cs] + dk
    ys = list(nv) + [b for _, b in cs] + list(dv)
    total = xs[-1]
    W_, H_ = 740 * SS, 300 * SS
    L, R, T, B = 60 * SS, 24 * SS, 24 * SS, 46 * SS
    img = Image.new('RGB', (W_, H_), 'white')
    d = ImageDraw.Draw(img)
    ymax = 450

    def X(k):
        return L + k / 3200 * (W_ - L - R)

    def Y(e):
        return H_ - B - e / ymax * (H_ - T - B)
    for e in range(0, ymax + 1, 50):
        d.line((L, Y(e), W_ - R, Y(e)), fill=(205, 205, 205) if e % 100 else (150, 150, 150), width=SS)
        if e % 100 == 0:
            d.text((L - 8 * SS, Y(e)), str(e), font=font(12), fill='black', anchor='rm')
    for k in range(0, 3201, 400):
        d.line((X(k), H_ - B, X(k), H_ - B + 5 * SS), fill='black', width=SS)
        d.text((X(k), H_ - B + 8 * SS), f'{k:,}', font=font(11), fill='black', anchor='mt')
    d.line([(X(a), Y(b)) for a, b in zip(xs, ys)], fill='black', width=2 * SS)
    d.line((L, T, L, H_ - B), fill='black', width=SS)
    d.line((L, H_ - B, W_ - R, H_ - B), fill='black', width=SS)
    d.text((L - 50 * SS, T - 18 * SS), '（m）', font=font(12), fill='black')
    d.text(((L + W_ - R) / 2, H_ - 12 * SS), 'Ｓからの距離（km）', font=font(12), fill='black', anchor='mm')
    label(d, (X(0) + 4 * SS, Y(0) - 12 * SS), 'Ｓ', 13, anchor='lm')
    label(d, (X(total) - 4 * SS, Y(0) - 12 * SS), 'Ｔ', 13, anchor='rm')
    # 運河の区間を括弧で示す
    xa, xb = X(nlen), X(nlen + CL)
    yb = Y(430)
    d.line((xa, yb, xb, yb), fill='black', width=SS)
    for xx in (xa, xb):
        d.line((xx, yb, xx, yb + 6 * SS), fill='black', width=SS)
    label(d, ((xa + xb) / 2 + 4 * SS, yb - 10 * SS), '運河（下の拡大図）', 11, box=True, anchor='lm')
    main = img
    # 拡大図
    W2, H2 = 380 * SS, 280 * SS
    L2, R2, T2, B2 = 52 * SS, 14 * SS, 24 * SS, 46 * SS
    im2 = Image.new('RGB', (W2, H2), 'white')
    d2 = ImageDraw.Draw(im2)

    def X2(k):
        return L2 + k / CL * (W2 - L2 - R2)

    def Y2(e):
        return H2 - B2 - (e - 200) / 250 * (H2 - T2 - B2)
    for e in range(200, 451, 50):
        d2.line((L2, Y2(e), W2 - R2, Y2(e)), fill=(205, 205, 205), width=SS)
        d2.text((L2 - 6 * SS, Y2(e)), str(e), font=font(11), fill='black', anchor='rm')
    for k in (0, 50, 100, 150):
        d2.line((X2(k), H2 - B2, X2(k), H2 - B2 + 5 * SS), fill='black', width=SS)
        d2.text((X2(k), H2 - B2 + 8 * SS), str(k), font=font(11), fill='black', anchor='mt')
    d2.line([(X2(a), Y2(b)) for a, b in cs], fill='black', width=2 * SS)
    d2.line((L2, T2, L2, H2 - B2), fill='black', width=SS)
    d2.line((L2, H2 - B2, W2 - R2, H2 - B2), fill='black', width=SS)
    d2.text((L2 - 46 * SS, T2 - 18 * SS), '（m）', font=font(11), fill='black')
    d2.text(((L2 + W2 - R2) / 2, H2 - 12 * SS), '運河の北端からの距離（km）', font=font(11), fill='black', anchor='mm')
    label(d2, (X2(2), Y2(215)), '北端（マイン川）', 10, anchor='lm')
    label(d2, (X2(CL) - 2 * SS, Y2(320)), '南端（ドナウ川）', 10, anchor='rm')
    ImageDraw.Draw(im2).rectangle((0, 0, im2.width - 1, im2.height - 1), outline='black', width=SS)
    return png(main, 740) + '<p class="figtitle" style="font-weight:normal;font-size:13px">運河の区間の拡大図</p>' + png(im2, 380)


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


POP = FA['population_1jan']


def pidx(k):
    return f"{POP['2025'][k] / POP['2000'][k] * 100:.1f}"


FM = FA['farms_2023']
IW = FA['freight_modal_split_2024']['inland_waterway_share']
P23 = POP['2023']

html = f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>演習14 第6問 ヨーロッパ（EUの国々）の地誌</title>
{STYLE}
<style>u{{text-decoration:none;border-bottom:1.5px solid #000}}</style>
</head><body><main>
<h1>第6問　ヨーロッパ（EUの国々）の地誌（配点 17）</h1>
<p class="meta">解答番号 26 〜 30 ／ 目標 10分 ／ 演習14</p>
<p class="lead">ヨーロッパ連合（EU）の国々とその周辺に関する次の問い（問1〜5）に答えよ。</p>

<section>
<p><span class="q">問1</span>　ヨーロッパには、成り立ちの異なるさまざまな山地がみられる。次の図1は、ヨーロッパを示したものであり、図2は、図1中の線ア〜エのいずれかに沿った地形の断面を示したものである。図2に該当する線を、後の①〜④のうちから一つ選べ。{mark(26)}</p>
<p class="figtitle">図1</p>
{fig1()}
<p class="src">線ア〜エは、いずれも緯線に沿った長さ660kmの線である。AWS Terrain Tiles、Natural Earthにより作成。</p>
<p class="figtitle">図2</p>
{fig2()}
<p class="src">線に沿って1kmごとの地表の標高を示した。海面と湖面は、その水面の高さで示している。高さは強調して表現している。AWS Terrain Tilesにより作成。</p>
<ol class="opts"><li>①　ア</li><li>②　イ</li><li>③　ウ</li><li>④　エ</li></ol>
</section>

<section>
<p><span class="q">問2</span>　EUは加盟国を増やしながら、国どうしの経済格差の縮小を目標としてきた。次の図3は、ドイツと、ギリシャ、ポーランド、ルーマニアのいずれかであるア〜ウについて、1人当たり国内総生産（GDP）の推移をEU平均との比で示したものであり、表1は、それらの国の人口の変化を示したものである。国名とア〜ウとの正しい組合せを、後の①〜⑥のうちから一つ選べ。{mark(27)}</p>
<p class="figtitle">図3</p>
{fig3()}
<p class="src">物価の違いを調整した購買力標準（PPS）による値で、EU27か国の平均を100とした指数。2023・2024年のドイツとギリシャは速報値。Eurostatの資料により作成。</p>
<p class="figtitle">表1</p>
<table><tr><th></th><th>ドイツ</th><th>ア</th><th>イ</th><th>ウ</th></tr>
<tr><th>2025年の人口<br>（2000年＝100）</th><td>{pidx('DE')}</td><td>{pidx('PL')}</td><td>{pidx('RO')}</td><td>{pidx('EL')}</td></tr></table>
<p class="src">各年1月1日の人口による。Eurostatの資料により作成。</p>
{choices(['ギリシャ', 'ポーランド', 'ルーマニア'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問3</span>　ヨーロッパでは、自動車工業の生産拠点の分布が変化してきた。次の図4は、ドイツ、フランスと、チェコ、ポーランドのいずれかであるＰ・Ｑについて、自動車の生産台数を示したものであり、表2は、ＰとＱの人口を示したものである。図4と表2をもとに高校生のカイさんがまとめた後のメモ中の空欄Ｘ・Ｙに当てはまる記号と文との組合せとして最も適当なものを、後の①〜④のうちから一つ選べ。{mark(28)}</p>
<p class="figtitle">図4</p>
{fig4()}
<p class="src">乗用車と商用車（トラック・バスを含む）の合計。OICA（国際自動車工業連合会）の資料により作成。</p>
<p class="figtitle">表2</p>
<table><tr><th></th><th>Ｐ</th><th>Ｑ</th></tr>
<tr><th>人口（2023年、万人）</th><td>{round(P23['CZ'] / 10000):,}</td><td>{round(P23['PL'] / 10000):,}</td></tr></table>
<p class="src">1月1日の人口。Eurostatの資料により作成。</p>
<div class="memo">ＰとＱのうち、チェコに該当するのは（　Ｘ　）である。チェコでは、2000年から2023年にかけて自動車の生産台数が大きく増えた。その背景には、（　Ｙ　）ことがあると考えられる。</div>
<p>Ｙ　ｆ　2004年のEU加盟の前後から、西ヨーロッパより賃金が低い労働力と、関税なしで輸出できるEU市場への近さを求めて、外国の自動車企業が工場を建設した<br>
　　ｇ　国内で産出する石炭や鉄鉱石を背景に、社会主義の時代に国営企業が重工業の一部として育てた自動車工業が、国内向けの生産をさらに増やした</p>
{choices(['Ｘ', 'Ｙ'], [['Ｐ', 'Ｐ', 'Ｑ', 'Ｑ'], ['ｆ', 'ｇ', 'ｆ', 'ｇ']])}
</section>

<section>
<p><span class="q">問4</span>　EUの国々の農業は、経営の規模や生産性に違いがある。次の表3中のア〜ウは、イタリア、スペイン、ルーマニアのいずれかについて、EU全体に占める農場数、農用地面積、標準産出額の割合を示したものであり、ＸとＹは農場数と農用地面積のいずれかである。農場数に該当する指標と、ルーマニアに該当するものとの組合せとして最も適当なものを、後の①〜⑥のうちから一つ選べ。{mark(29)}</p>
<p class="figtitle">表3</p>
<table><tr><th></th><th>Ｘ（%）</th><th>Ｙ（%）</th><th>標準産出額（%）</th></tr>
<tr><th>ア</th><td>{FM['holdings_share']['ES']}</td><td>{FM['uaa_share']['ES']}</td><td>{FM['standard_output_share']['ES']}</td></tr>
<tr><th>イ</th><td>{FM['holdings_share']['RO']}</td><td>{FM['uaa_share']['RO']}</td><td>{FM['standard_output_share']['RO']}</td></tr>
<tr><th>ウ</th><td>{FM['holdings_share']['IT']}</td><td>{FM['uaa_share']['IT']}</td><td>{FM['standard_output_share']['IT']}</td></tr></table>
<p class="src">2023年。いずれもEU27か国の合計に占める割合。標準産出額は、農場で生産される作物や家畜の量を、地域ごとの標準的な価格で金額に換算したもの。Eurostatの資料により作成。</p>
{choices(['農場数', 'ルーマニア'], [['Ｘ', 'Ｘ', 'Ｘ', 'Ｙ', 'Ｙ', 'Ｙ'], ['ア', 'イ', 'ウ', 'ア', 'イ', 'ウ']])}
</section>

<section>
<p><span class="q">問5</span>　ヨーロッパでは、国境を越えて流れる河川が交通路として利用されてきた。次の図5は、北海の河口付近の地点Ｓから、ライン川、マイン川、運河、ドナウ川を通って黒海に近い地点Ｔに至る水路を示したものであり、図6は、この水路に沿った水面の標高を示したものである。また、表4は、いくつかの国の貨物輸送に占める内陸水運の割合を示したものである。図5・図6と表4について述べた後の文章中の下線部①〜④のうちから、<b>適当でないもの</b>を一つ選べ。{mark(30)}</p>
<p class="figtitle">図5</p>
{fig5()}
<p class="src">EU加盟国は2025年現在。Natural Earthにより作成。</p>
<p class="figtitle">図6</p>
{fig6()}
<p class="src">距離は、河川の線に沿って測った概数。河川の区間はAWS Terrain Tilesの標高、運河の区間（拡大図）は各閘門の水面の標高による。各種資料により作成。</p>
<p class="figtitle">表4</p>
<table><tr><th></th><th>ルーマニア</th><th>オランダ</th><th>ブルガリア</th><th>EU全体</th></tr>
<tr><th>内陸水運の割合（%）</th><td>{IW['RO']}</td><td>{IW['NL']}</td><td>{IW['BG']}</td><td>{IW['EU27']}</td></tr></table>
<p class="src">2024年。海上輸送・道路・鉄道・内陸水運・航空による貨物輸送量（トンキロ、各国の領域内で行われた輸送）の合計に占める割合。Eurostatの資料により作成。</p>
<div class="memo">1992年に現在の運河が完成し、大型の船が北海と黒海の間を行き来できるようになった。図6をみると、①<u>Ｓから運河の最高地点までの平均の勾配は、運河の最高地点からＴまでの平均の勾配の2倍以上である</u>。運河には多くの閘門（水位の異なる水面の間で船を上下させる施設）が設けられており、②<u>運河の北端から最高地点までに上る高さは、最高地点から南端までに下る高さの約3分の1である</u>。図5をみると、③<u>ドナウ川は複数の国を流れ、その中にはEUに加盟していない国も含まれる</u>。表4をみると、④<u>貨物輸送に占める内陸水運の割合は、ルーマニアの方が、ライン川の河口に位置するオランダより高い</u>。</div>
</section>
</main></body></html>
'''
html = compress_text(html)
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(html)
key = {'title': '第6問　ヨーロッパ（EUの国々）の地誌', 'dai': 6, 'start': 26, 'keys': [3, 5, 1, 2, 2], 'points': [3, 4, 3, 4, 3], 'n': [4, 6, 4, 6, 4]}
json.dump(key, open(os.path.join(OUT, 'key.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('wrote', OUT, len(html) // 1024, 'KB')
