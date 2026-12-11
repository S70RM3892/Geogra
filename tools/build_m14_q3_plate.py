"""演習14 第3問　プレートの動きと地震・火山、その災害（大問1つ、解答番号9〜14）を組み立てる。
データ（tools/build_m14_q3_plate_data.py が作る。2026年12月11日取得）:
  tools/data/m14_q3_plate_pb2002.json   PB2002 のプレート境界（種類別の集計、海嶺P・Qの相対速度、地図用の線）
  tools/data/m14_q3_plate_dem.json      AWS Terrain Tiles の断面（海嶺P・Q、トンガ→奄美）と震央の位置
  tools/data/m14_q3_plate_tonga.npz     図3の標高の格子
  tools/data/m14_q3_plate_land110.geojson  Natural Earth 1:110m の陸地
  tools/data/m14_q3_plate_facts.json    地震・噴火・津波の公表値と出典（ウェブで照合）
図はすべて PIL で PNG に描き、base64 で埋め込む。
使い方: python3 tools/build_m14_q3_plate.py
出力: practice/m14_q3_plate/index.html, key.json（kaisetsu.md は手で書く）
"""
import base64, io, json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from compress_images import compress_text  # noqa: E402

ROOT = os.path.join(HERE, '..')
OUT = os.path.join(ROOT, 'practice', 'm14_q3_plate')
os.makedirs(OUT, exist_ok=True)
STYLE = open(os.path.join(HERE, 'page_style.html'), encoding='utf-8').read()
D = os.path.join(HERE, 'data')
PB = json.load(open(os.path.join(D, 'm14_q3_plate_pb2002.json'), encoding='utf-8'))
DEM = json.load(open(os.path.join(D, 'm14_q3_plate_dem.json'), encoding='utf-8'))
FACTS = json.load(open(os.path.join(D, 'm14_q3_plate_facts.json'), encoding='utf-8'))
LAND = json.load(open(os.path.join(D, 'm14_q3_plate_land110.geojson'), encoding='utf-8'))
_T = np.load(os.path.join(D, 'm14_q3_plate_tonga.npz'))

FONT = '/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf'
SS = 2
SAVE_PNG = os.environ.get('M14Q3_PNG')  # 確認用に図をPNGで書き出すフォルダ


def font(px):
    return ImageFont.truetype(FONT, int(px * SS))


_fig_no = [0]


def png(img, width):
    img = img.resize((width, int(img.height * width / img.width)), Image.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, 'PNG', optimize=True)
    _fig_no[0] += 1
    if SAVE_PNG:
        os.makedirs(SAVE_PNG, exist_ok=True)
        img.save(os.path.join(SAVE_PNG, f'fig{_fig_no[0]}.png'))
    return f'<img src="data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}" style="max-width:100%;height:auto;display:block;margin:8px auto" width="{width}" alt="">'


def label(d, xy, s, size=15, box=True, anchor='mm'):
    f = font(size)
    if box:
        l, t, r, b = d.textbbox(xy, s, font=f, anchor=anchor)
        d.rectangle((l - 3 * SS, t - 2 * SS, r + 3 * SS, b + 2 * SS), fill='white')
    d.text(xy, s, font=f, fill='black', anchor=anchor)


ZEN = {'A': 'Ａ', 'B': 'Ｂ', 'C': 'Ｃ', 'P': 'Ｐ', 'Q': 'Ｑ', 'S': 'Ｓ', 'T': 'Ｔ', 'U': 'Ｕ', 'J': 'Ｊ', 'K': 'Ｋ', 'L': 'Ｌ'}


# ---------------------------------------------------------------- 図1 世界地図
def fig_world():
    W_, H_ = 760 * SS, 400 * SS
    lon0, lon1, lat0, lat1 = -180, 180, -62, 80
    img = Image.new('RGB', (W_, H_), 'white')
    d = ImageDraw.Draw(img)

    def P(lon, lat):
        return (lon - lon0) / (lon1 - lon0) * W_, (lat1 - lat) / (lat1 - lat0) * H_
    for g in LAND['features']:
        polys = g['geometry']['coordinates'] if g['geometry']['type'] == 'MultiPolygon' else [g['geometry']['coordinates']]
        for poly in polys:
            ring = [P(x, y) for x, y in poly[0]]
            if len(ring) > 2:
                d.polygon(ring, fill=(205, 205, 205), outline=(120, 120, 120))
    for lat in (-60, -30, 0, 30, 60):
        _, y = P(0, lat)
        d.line((0, y, W_, y), fill=(225, 225, 225), width=1)
    # プレート境界（種類は区別しない）
    for c, x0, y0, x1, y1 in PB['steps']:
        if abs(x1 - x0) > 180:
            continue
        d.line((P(x0, y0), P(x1, y1)), fill='black', width=int(1.6 * SS))
    # 海嶺を横切る線 P・Q
    for k, (lo, la) in {'P': DEM['ridge_profiles']['P']['center'], 'Q': DEM['ridge_profiles']['Q']['center']}.items():
        dl = 1000 / (111.32 * math.cos(math.radians(la)))
        a, b = P(lo - dl, la), P(lo + dl, la)
        d.line((a, b), fill='black', width=4 * SS)
        for q in (a, b):
            d.line((q[0], q[1] - 5 * SS, q[0], q[1] + 5 * SS), fill='black', width=3 * SS)
        label(d, (b[0] + 14 * SS, b[1]), ZEN[k], 16)
    # 火山 ▲Ｓ〜Ｕ
    E = FACTS['eruptions']
    vol = {'S': (-19.62, 63.63, (0, -16)), 'T': (-75.32, 4.89, (-16, -10)), 'U': (120.35, 15.13, (16, -10))}
    for k, (lo, la, off) in vol.items():
        x, y = P(lo, la)
        r = 7 * SS
        d.polygon([(x, y - r), (x - r, y + r * 0.8), (x + r, y + r * 0.8)], fill='black', outline='white')
        label(d, (x + off[0] * SS, y + off[1] * SS), ZEN[k], 15)
    # 震央 ●Ａ〜Ｃ
    Q5 = FACTS['earthquakes_damage']
    eq = {'A': (Q5['turkey2023']['lon'], Q5['turkey2023']['lat'], (-15, -12)), 'B': (Q5['nepal2015']['lon'], Q5['nepal2015']['lat'], (0, -17)),
          'C': (Q5['chile2010']['lon'], Q5['chile2010']['lat'], (16, 4))}
    for k, (lo, la, off) in eq.items():
        x, y = P(lo, la)
        r = 6 * SS
        d.ellipse((x - r, y - r, x + r, y + r), fill='white', outline='black', width=2 * SS)
        d.ellipse((x - 2 * SS, y - 2 * SS, x + 2 * SS, y + 2 * SS), fill='black')
        label(d, (x + off[0] * SS, y + off[1] * SS), ZEN[k], 15)
    for lon in (-120, -60, 0, 60, 120):
        x, _ = P(lon, 0)
        s = f'{abs(lon)}°{"W" if lon < 0 else "E" if lon > 0 else ""}'
        label(d, (x, H_ - 10 * SS), s, 11)
    for lat in (-30, 0, 30, 60):
        _, y = P(0, lat)
        label(d, (14 * SS, y), f'{abs(lat)}°{"S" if lat < 0 else "N" if lat > 0 else ""}', 11)
    d.rectangle((0, 0, W_ - 1, H_ - 1), outline='black', width=2 * SS)
    # 凡例
    lg = Image.new('RGB', (W_, 34 * SS), 'white')
    ld = ImageDraw.Draw(lg)
    x = 12 * SS
    ld.line((x, 17 * SS, x + 30 * SS, 17 * SS), fill='black', width=int(1.6 * SS))
    ld.text((x + 36 * SS, 17 * SS), 'プレート境界', font=font(12), fill='black', anchor='lm')
    x += 150 * SS
    ld.line((x, 17 * SS, x + 30 * SS, 17 * SS), fill='black', width=4 * SS)
    ld.text((x + 36 * SS, 17 * SS), '線Ｐ・Ｑ（問2）', font=font(12), fill='black', anchor='lm')
    x += 160 * SS
    r = 7 * SS
    ld.polygon([(x, 17 * SS - r), (x - r, 17 * SS + r * 0.8), (x + r, 17 * SS + r * 0.8)], fill='black')
    ld.text((x + 14 * SS, 17 * SS), '火山Ｓ〜Ｕ（問4）', font=font(12), fill='black', anchor='lm')
    x += 170 * SS
    ld.ellipse((x - 6 * SS, 11 * SS, x + 6 * SS, 23 * SS), outline='black', width=2 * SS)
    ld.text((x + 14 * SS, 17 * SS), '震央Ａ〜Ｃ（問5）', font=font(12), fill='black', anchor='lm')
    full = Image.new('RGB', (W_, H_ + lg.height), 'white')
    full.paste(img, (0, 0))
    full.paste(lg, (0, H_))
    return png(full, 760)


# ---------------------------------------------------------------- 図2 海嶺の断面
def profile_panel(k, title, W_=720, H_=200):
    p = DEM['ridge_profiles'][k]
    x = np.array(p['x_km'])
    v = np.array(p['elev_m'])
    W_, H_ = W_ * SS, H_ * SS
    L, R, T, B = 62 * SS, 16 * SS, 26 * SS, 34 * SS
    img = Image.new('RGB', (W_, H_), 'white')
    d = ImageDraw.Draw(img)
    ymin, ymax = -6500, -1500

    def X(a):
        return L + (a + 1000) / 2000 * (W_ - L - R)

    def Y(e):
        return T + (ymax - e) / (ymax - ymin) * (H_ - T - B)
    for e in range(-6000, -1499, 1000):
        d.line((L, Y(e), W_ - R, Y(e)), fill=(205, 205, 205), width=SS)
        d.text((L - 6 * SS, Y(e)), f'{-e:,}', font=font(11), fill='black', anchor='rm')
    for a in range(-1000, 1001, 250):
        d.line((X(a), H_ - B, X(a), H_ - B + 4 * SS), fill='black', width=SS)
    for a in (-1000, -500, 0, 500, 1000):
        d.text((X(a), H_ - B + 6 * SS), f'{a:+d}' if a else '0', font=font(11), fill='black', anchor='mt')
    pts = [(X(a), Y(max(b, ymin))) for a, b in zip(x, v)]
    d.polygon([(X(x[0]), Y(ymin))] + pts + [(X(x[-1]), Y(ymin))], fill=(165, 165, 165))
    d.line(pts, fill='black', width=int(1.5 * SS))
    d.rectangle((L, T, W_ - R, H_ - B), outline='black', width=SS)
    d.text((L - 6 * SS, T - 6 * SS), '水深（m）', font=font(11), fill='black', anchor='rb')
    d.text((W_ - R, H_ - 6 * SS), '海嶺の中軸からの距離（km）（左が西、右が東）', font=font(11), fill='black', anchor='rb')
    d.text((L + 8 * SS, T + 4 * SS), title, font=font(16), fill='black', anchor='lt')
    return img


def fig_ridges():
    a = profile_panel('Q', 'ア')
    b = profile_panel('P', 'イ')
    full = Image.new('RGB', (a.width, a.height * 2 + 8 * SS), 'white')
    full.paste(a, (0, 0))
    full.paste(b, (0, a.height + 8 * SS))
    return png(full, 720)


# ---------------------------------------------------------------- 図3 トンガ付近
TB = [0, -2000, -4000, -6000, -8000]
TG = [45, 238, 212, 178, 135, 85]   # 陸地, 0〜2000, 2000〜4000, 4000〜6000, 6000〜8000, 8000m以上


def fig_tonga():
    h = _T['elev'].astype(np.float32)
    Z, X0, Y0, W, N, E_, S = _T['meta']
    a = np.full(h.shape, TG[-1], np.uint8)
    a[h >= 0] = TG[0]
    for i in range(4):
        a[(h < TB[i]) & (h >= TB[i + 1])] = TG[i + 1]
    TW = 720 * SS
    K = TW / h.shape[1]
    img = Image.fromarray(a, 'L').resize((TW, int(h.shape[0] * K)), Image.NEAREST).convert('RGB')
    d = ImageDraw.Draw(img)

    def P(lon, lat):
        lon = lon % 360
        n = 2 ** int(Z) * 256
        x = (lon + 180) / 360 * n - X0
        y = (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n - Y0
        return x * K, y * K
    W_, H_ = img.size
    for lon in (175, 180, 185, 190):
        x, _ = P(lon, -12)
        d.line((x, 0, x, 8 * SS), fill='black', width=SS)
        d.line((x, H_ - 8 * SS, x, H_), fill='black', width=SS)
        s = {175: '175°E', 180: '180°', 185: '175°W', 190: '170°W'}[lon]
        label(d, (x, H_ - 16 * SS), s, 11)
    for lat in (-15, -20):
        _, y = P(172, lat)
        d.line((0, y, 8 * SS, y), fill='black', width=SS)
        d.line((W_ - 8 * SS, y, W_, y), fill='black', width=SS)
        label(d, (W_ - 12 * SS, y - 10 * SS), f'{-lat}°S', 11, anchor='rm')
    EQ = FACTS['earthquakes_tonga']
    for k, key, off in (('J', 'fiji2018', (-16, -14)), ('K', 'tonga2006', (-17, 10)), ('L', 'samoa2009', (16, 12))):
        x, y = P(EQ[key]['lon'], EQ[key]['lat'])
        r = 7 * SS
        d.ellipse((x - r, y - r, x + r, y + r), fill='white', outline='black', width=2 * SS)
        d.ellipse((x - 2 * SS, y - 2 * SS, x + 2 * SS, y + 2 * SS), fill='black')
        label(d, (x + off[0] * SS, y + off[1] * SS), ZEN[k], 17)
    # 縮尺 200km（南緯20度付近）
    dlon = 200 / (111.32 * math.cos(math.radians(20)))
    x0, y0 = P(173.0, -24.0)
    x1, _ = P(173.0 + dlon, -24.0)
    d.rectangle((x0 - 6 * SS, y0 - 24 * SS, x1 + 6 * SS, y0 + 6 * SS), fill='white')
    d.line((x0, y0, x1, y0), fill='black', width=2 * SS)
    for xx in (x0, x1):
        d.line((xx, y0 - 5 * SS, xx, y0), fill='black', width=2 * SS)
    label(d, ((x0 + x1) / 2, y0 - 13 * SS), '200km', 11, box=False)
    # 凡例
    lg = Image.new('RGB', (W_, 40 * SS), 'white')
    ld = ImageDraw.Draw(lg)
    names = ['陸地', '水深0〜2000m', '2000〜4000', '4000〜6000', '6000〜8000', '8000m以上']
    x = 10 * SS
    for t, c in zip(names, TG):
        ld.rectangle((x, 10 * SS, x + 22 * SS, 28 * SS), fill=(c, c, c), outline='black', width=SS)
        ld.text((x + 26 * SS, 19 * SS), t, font=font(12), fill='black', anchor='lm')
        x += 26 * SS + int(ld.textlength(t, font=font(12))) + 14 * SS
    full = Image.new('RGB', (W_, H_ + lg.height), 'white')
    full.paste(img, (0, 0))
    full.paste(lg, (0, H_))
    ImageDraw.Draw(full).rectangle((0, 0, W_ - 1, H_ - 1), outline='black', width=2 * SS)
    return png(full, 720)


# ---------------------------------------------------------------- 図4 トンガ→奄美の断面
def fig_path():
    p = DEM['tonga_amami']
    v = np.array(p['elev_m'], dtype=float)
    dist = p['distance_km']
    x = np.linspace(0, dist, len(v))
    W_, H_ = 720 * SS, 250 * SS
    L, R, T, B = 66 * SS, 20 * SS, 24 * SS, 40 * SS
    img = Image.new('RGB', (W_, H_), 'white')
    d = ImageDraw.Draw(img)
    ymin, ymax = -10000, 1000

    def X(a):
        return L + a / 8200 * (W_ - L - R)

    def Y(e):
        return T + (ymax - e) / (ymax - ymin) * (H_ - T - B)
    for e in range(-10000, 1, 2000):
        d.line((L, Y(e), W_ - R, Y(e)), fill=(205, 205, 205), width=SS)
        d.text((L - 6 * SS, Y(e)), f'{-e:,}' if e else '0', font=font(11), fill='black', anchor='rm')
    for a in range(0, 8001, 1000):
        d.line((X(a), H_ - B, X(a), H_ - B + 4 * SS), fill='black', width=SS)
        d.text((X(a), H_ - B + 6 * SS), f'{a:,}', font=font(11), fill='black', anchor='mt')
    sea = [(X(a), Y(min(b, 0))) for a, b in zip(x, v)]
    d.polygon([(X(0), Y(0))] + sea + [(X(dist), Y(0))], fill=(225, 225, 225))
    pts = [(X(a), Y(b)) for a, b in zip(x, v)]
    d.polygon([(X(0), Y(ymin))] + pts + [(X(dist), Y(ymin))], fill=(120, 120, 120))
    d.line(pts, fill='black', width=int(1.2 * SS))
    d.line((L, Y(0), W_ - R, Y(0)), fill='black', width=SS)
    d.rectangle((L, T, W_ - R, H_ - B), outline='black', width=SS)
    d.text((L - 6 * SS, T - 6 * SS), '水深（m）', font=font(11), fill='black', anchor='rb')
    d.text((W_ - R, H_ - 6 * SS), 'トンガの海底火山からの距離（km）', font=font(11), fill='black', anchor='rb')
    label(d, (X(0) + 4 * SS, Y(0) - 10 * SS), 'トンガの海底火山', 11, anchor='lm')
    label(d, (X(dist) - 4 * SS, Y(0) - 10 * SS), '奄美大島', 11, anchor='rm')
    return png(img, 720)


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


ST = PB['stats']


def man(km):
    return f'{km / 10000:.1f}'


def row1(g):
    s = ST[g]
    return f'<td>{man(s["length_km"])}</td><td>{round(s["land_share_pct"])}</td><td>{round(s["deeper4000_share_pct"])}</td><td>{s["mean_rel_velocity_mm_yr"] / 10:.1f}</td>'


RR = PB['ridge_rates']
ET = FACTS['earthquakes_tonga']
ER = FACTS['eruptions']
EQ5 = FACTS['earthquakes_damage']
TA = DEM['tonga_amami']

html = f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>演習14 第3問 プレートの動きと地震・火山、その災害</title>
{STYLE}
<style>u{{text-decoration:none;border-bottom:1.5px solid #000}}</style>
</head><body><main>
<h1>第3問　プレートの動きと地震・火山、その災害（配点 21）</h1>
<p class="meta">解答番号 9 〜 14 ／ 目標 12分 ／ 演習14</p>
<p class="lead">プレートの動きと、それにともなう地震・火山や災害に関する次の問い（問1〜6）に答えよ。</p>

<section>
<p><span class="q">問1</span>　プレート境界は、広がる境界、ずれる境界、狭まる境界に分けられる。次の表1中のア〜ウは、世界のプレート境界を一つのモデルによってこの3種類に分け、それぞれの総延長などを示したものである。境界の種類とア〜ウとの正しい組合せを、後の①〜⑥のうちから一つ選べ。{mark(9)}</p>
<p class="figtitle">表1</p>
<table><tr><th></th><th>総延長<br>（万km）</th><th>陸上にある<br>部分の割合（%）</th><th>水深4,000mより<br>深い部分の割合（%）</th><th>両側のプレートの<br>平均の相対速度（cm/年）</th></tr>
<tr><th>ア</th>{row1('tr')}</tr>
<tr><th>イ</th>{row1('conv')}</tr>
<tr><th>ウ</th>{row1('div')}</tr></table>
<p class="src">割合は総延長に対する長さの割合。陸上は境界の位置の標高が0m以上のところ。狭まる境界には、沈み込み帯と、大陸どうしなどが衝突する境界を含む。<br>Bird（2003）のプレート境界モデル（PB2002）により作成。</p>
{choices(['広がる境界', 'ずれる境界', '狭まる境界'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問2</span>　海嶺でつくられた海洋プレートは、海嶺から離れるにつれて冷えて重くなり、沈んでいく。そのため海底は、つくられてからの時間が長いところほど深い。次の図1中の線Ｐ・Ｑは、いずれも海嶺を東西に横切る長さ2,000kmの線であり、図2中のア・イは、Ｐ・Ｑのいずれかに沿った海底地形の断面である。また、表2は、Ｐ・Ｑの付近の海嶺の両側のプレートが互いに離れる速さを示したものである。Ｐに沿った断面に該当するものと、Ｐの海嶺の中軸から東へ300km離れた地点の海底がつくられた時期との組合せとして最も適当なものを、後の①〜④のうちから一つ選べ。ただし、プレートは海嶺の中軸から両側へ同じ速さで広がり、その速さは変わらなかったものとする。{mark(10)}</p>
<p class="figtitle">図1</p>
{fig_world()}
<p class="src">図1は問4・問5でも用いる。プレート境界はBird（2003）による。Natural Earthなどにより作成。</p>
<p class="figtitle">図2</p>
{fig_ridges()}
<p class="src">ア・イとも、同じ縮尺で示している。AWS Terrain Tilesにより作成。</p>
<p class="figtitle">表2</p>
<table><tr><th></th><th>両側のプレートが互いに離れる速さ（cm/年）</th></tr>
<tr><th>Ｐ</th><td>{RR['P']['rel_velocity_mm_yr'] / 10:.1f}</td></tr>
<tr><th>Ｑ</th><td>{RR['Q']['rel_velocity_mm_yr'] / 10:.1f}</td></tr></table>
<p class="src">Bird（2003）による。</p>
<ol class="opts"><li>①　Ｐの断面：ア　　海底がつくられた時期：約200万年前</li>
<li>②　Ｐの断面：ア　　海底がつくられた時期：約400万年前</li>
<li>③　Ｐの断面：イ　　海底がつくられた時期：約400万年前</li>
<li>④　Ｐの断面：イ　　海底がつくられた時期：約200万年前</li></ol>
</section>

<section>
<p><span class="q">問3</span>　南太平洋のトンガの付近では、規模の大きな地震がたびたび発生している。次の図3は、トンガとその周辺の海底地形と、マグニチュード8.0以上の三つの地震の震央Ｊ〜Ｌを示したものであり、表3中のア〜ウは、Ｊ〜Ｌのいずれかの地震について、震源の深さと被害などを示したものである。Ｊ〜Ｌとア〜ウとの正しい組合せを、後の①〜⑥のうちから一つ選べ。{mark(11)}</p>
<p class="figtitle">図3</p>
{fig_tonga()}
<p class="src">震央は、震源（地下で地震が起きた場所）の真上の地表の地点。AWS Terrain Tilesにより作成。</p>
<p class="figtitle">表3</p>
<table><tr><th></th><th>マグニチュード</th><th>震源の深さ（km）</th><th>観測された津波の<br>最大の高さ（m）</th><th>死者数（人）</th></tr>
<tr><th>ア</th><td>{ET['fiji2018']['Mw']}</td><td>{ET['fiji2018']['depth_km']}</td><td>{ET['fiji2018']['tsunami_max_m']}</td><td>{ET['fiji2018']['deaths']}</td></tr>
<tr><th>イ</th><td>{ET['samoa2009']['Mw']}</td><td>{ET['samoa2009']['depth_km']}</td><td>{ET['samoa2009']['tsunami_max_m']}</td><td>{ET['samoa2009']['deaths']}</td></tr>
<tr><th>ウ</th><td>{ET['tonga2006']['Mw']}</td><td>{round(ET['tonga2006']['depth_km'])}</td><td>{ET['tonga2006']['tsunami_max_m']}</td><td>{ET['tonga2006']['deaths']}</td></tr></table>
<p class="src">マグニチュードはモーメントマグニチュード。震源の深さは機関によって異なることがある。アメリカ地質調査所の資料などにより作成。</p>
{choices(['Ｊ', 'Ｋ', 'Ｌ'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問4</span>　高校生のハルさんは、火山の噴火による災害について調べ、図1中の火山Ｓ〜Ｕの噴火を比べた次の表4と、レポートを作成した。表4をもとに書いたレポート中の下線部①〜④のうちから、<b>適当でないもの</b>を一つ選べ。{mark(12)}</p>
<p class="figtitle">表4</p>
<table><tr><th>火山</th><th>噴火の年</th><th>火山爆発指数（VEI）</th><th>死者数（人）</th></tr>
<tr><th>Ｓ</th><td>2010</td><td>{ER['eyjafjallajokull2010']['VEI']}</td><td>{ER['eyjafjallajokull2010']['deaths']}</td></tr>
<tr><th>Ｔ</th><td>1985</td><td>{ER['ruiz1985']['VEI']}</td><td>約{ER['ruiz1985']['deaths']:,}</td></tr>
<tr><th>Ｕ</th><td>1991</td><td>{ER['pinatubo1991']['VEI']}</td><td>{ER['pinatubo1991']['deaths']}</td></tr></table>
<p class="src">火山爆発指数（VEI）は、噴出物の量などから噴火の規模を0〜8で表したもので、VEIが1大きくなると噴出物の量はおよそ10倍になる（VEI2以上）。スミソニアン協会の資料などにより作成。</p>
<div class="memo"><b>レポート</b><br>
Ｓは、①<u>プレートが広がる境界が海面上に現れた島にあり、2010年の噴火では、噴煙が上空の偏西風に運ばれ、ヨーロッパの多くの国で空港が閉鎖された</u>。Ｔの噴火は、②<u>3つの噴火のうちで規模が最も小さかったが、山頂付近の氷河や雪が融けて発生した火山泥流が約50km離れた町をのみこみ、死者が最も多くなった</u>。Ｕの噴火は20世紀に起きた噴火の中でも最大級で、③<u>噴出物の量は、VEIの値からみてＳの2010年の噴火のおよそ1.5倍であった</u>。Ｕの噴火では、④<u>成層圏まで達した火山ガスからできた細かな粒子が日射をさえぎり、翌年にかけて世界の平均気温が0.5℃程度下がった</u>。</div>
</section>

<section>
<p><span class="q">問5</span>　地震の規模が同じくらいでも、被害の大きさや種類は地震によって大きく異なる。次の表5中のア〜ウは、図1中の震央Ａ〜Ｃのいずれかの地震について、規模や断層のずれ方、被害を示したものである。Ａ〜Ｃとア〜ウとの正しい組合せを、後の①〜⑥のうちから一つ選べ。{mark(13)}</p>
<p class="figtitle">表5</p>
<table><tr><th></th><th>マグニチュード</th><th>断層のずれ方</th><th>観測された津波の<br>最大の高さ</th><th>死者数（人）</th></tr>
<tr><th>ア</th><td>{EQ5['chile2010']['Mw']}</td><td>縦ずれ（逆断層）</td><td>{EQ5['chile2010']['tsunami_max_m']}m</td><td>{EQ5['chile2010']['deaths']}</td></tr>
<tr><th>イ</th><td>{EQ5['turkey2023']['Mw']}</td><td>横ずれ</td><td>{EQ5['turkey2023']['tsunami_max_m']:.1f}m</td><td>約{round(EQ5['turkey2023']['deaths_turkey'], -3):,}<sup>*</sup></td></tr>
<tr><th>ウ</th><td>{EQ5['nepal2015']['Mw']}</td><td>縦ずれ（逆断層）</td><td>観測されていない</td><td>約{round(EQ5['nepal2015']['deaths'], -3):,}</td></tr></table>
<p class="src">マグニチュードはモーメントマグニチュード。＊同じ日に近くで起きたもう一つの大地震による死者を含む。震央がある国の外での死者を除く。<br>アメリカ地質調査所の資料などにより作成。</p>
{choices(['Ａ', 'Ｂ', 'Ｃ'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問6</span>　津波は、水深が深いところほど速く伝わる。水深を <i>h</i>（m）、重力加速度を <i>g</i>（9.8m/s<sup>2</sup>）とすると、津波の伝わる速さは √<span style="text-decoration:overline"><i>gh</i></span>（m/s）で表される。高校生のナツさんは、2022年1月15日の13時15分ごろ（日本時間）に起きたトンガの海底火山の大規模な噴火について調べ、次の図4を作成した。図4は、トンガの海底火山から奄美大島までの約{round(TA['distance_km'], -3):,}kmの経路に沿った海底地形の断面である。図4と会話文をもとに、会話文中の空欄Ｘ・Ｙに当てはまる語句の組合せとして最も適当なものを、後の①〜④のうちから一つ選べ。{mark(14)}</p>
<p class="figtitle">図4</p>
{fig_path()}
<p class="src">経路は、二つの地点を結ぶ地球上の最短の経路（大圏航路）。AWS Terrain Tilesにより作成。</p>
<div class="memo">ナツ：1960年のチリ地震では、約1万7千km離れた日本に、地震の約23時間後に津波が到達したそうです。経路の平均の水深を約4,500mとしてこの式で計算すると、記録とほぼ同じ時間になりました。<br>
先生：経路全体の水深から、到達までの時間を見積もれるのですね。トンガの海底火山の噴火ではどうでしょう。<br>
ナツ：図4から同じように計算すると、奄美大島に津波が到達するのは（　Ｘ　）になります。実際の記録を調べると、奄美大島の潮位の観測地点では、最初の潮位の変化が15日の20時44分に観測されていました。<br>
先生：計算と観測を比べると、（　Ｙ　）と考えられますね。</div>
<p>Ｘ　ａ　16日の0時ごろ　　　ｂ　15日の21時ごろ</p>
<p>Ｙ　ｃ　最初の潮位の変化が観測された時刻は計算とほぼ一致しており、この変化は海を伝わってきた津波によるもの<br>
　　ｄ　最初の潮位の変化は計算よりかなり早く、噴火による気圧の変化（空気の振動）が海を伝わる津波より速く伝わって、海面を動かした</p>
{choices(['Ｘ', 'Ｙ'], [['ａ', 'ａ', 'ｂ', 'ｂ'], ['ｃ', 'ｄ', 'ｃ', 'ｄ']])}
</section>
</main></body></html>
'''
html = compress_text(html)
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(html)
key = {'title': '第3問　プレートの動きと地震・火山、その災害', 'dai': 3, 'start': 9, 'keys': [5, 3, 2, 3, 4, 2],
       'points': [3, 4, 3, 4, 3, 4], 'n': [6, 4, 6, 4, 6, 4]}
json.dump(key, open(os.path.join(OUT, 'key.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('wrote', OUT, len(html) // 1024, 'KB')
