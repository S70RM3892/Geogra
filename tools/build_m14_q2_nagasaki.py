"""演習14 第2問　長崎市とその周辺の地域調査（大問1つ、解答番号5〜8）を組み立てる。
データ:
  tools/data/m14_q2_nagasaki/dem_z13.npz  AWS Terrain Tiles（terrarium）z13 の標高（tools/build_m14_q2_nagasaki_dem.py）
  tools/data/m14_q2_nagasaki.json         長崎の日降水量（NOAA GHCN-Daily）、長崎豪雨の被害、斜面市街地の町丁目、市町の国勢調査の値と出典
図はすべて PIL で PNG に描き、base64 で埋め込む。
使い方: python3 tools/build_m14_q2_nagasaki.py
出力: practice/m14_q2_nagasaki/index.html, key.json（kaisetsu.md は手で書く）
"""
import base64, io, json, math, os, sys
from collections import deque
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from compress_images import compress_text  # noqa: E402  読むだけ

ROOT = os.path.join(HERE, '..')
OUT = os.path.join(ROOT, 'practice', 'm14_q2_nagasaki')
os.makedirs(OUT, exist_ok=True)
STYLE = open(os.path.join(HERE, 'page_style.html'), encoding='utf-8').read()
D = json.load(open(os.path.join(HERE, 'data', 'm14_q2_nagasaki.json'), encoding='utf-8'))
_Z = np.load(os.path.join(HERE, 'data', 'm14_q2_nagasaki', 'dem_z13.npz'))
H = _Z['elev'] / 10.0
ZM = int(_Z['z'])
BW, BS, BE, BN = [float(v) for v in _Z['box']]
NPX = 2 ** ZM * 256
PNGDIR = '/tmp/m14_q2_nagasaki/png'
os.makedirs(PNGDIR, exist_ok=True)

FONT = '/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf'
SS = 2


def font(px):
    return ImageFont.truetype(FONT, int(px * SS))


def gpx(lon, lat):
    """DEM 格子の画素位置（列, 行）"""
    x = (lon + 180) / 360 * NPX
    y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * NPX
    x0 = (BW + 180) / 360 * NPX
    y0 = (1 - math.asinh(math.tan(math.radians(BN))) / math.pi) / 2 * NPX
    return x - x0, y - y0


def elev_at(lon, lat):
    x, y = gpx(lon, lat)
    return float(np.median(H[int(y) - 1:int(y) + 2, int(x)]))


def elev_hs(lon, lat):
    """図3の段彩・等高線と同じ面（メディアンフィルタ後）の標高"""
    x, y = gpx(lon, lat)
    return float(HS[int(round(y)), int(round(x))])


M_PER_PX = 40075016.686 * math.cos(math.radians(32.75)) / NPX   # 1画素の東西の長さ（m）

# 海：標高3m以下で外海につながる範囲（メディアンフィルタで細かい誤差をならす）
HS = np.array(Image.fromarray(H.astype(np.float32)).filter(ImageFilter.MedianFilter(5)))


def sea_mask():
    m = np.zeros(H.shape, bool)
    q = deque()
    for seed in ((H.shape[0] - 5, 5), (H.shape[0] - 5, H.shape[1] - 5), (int(H.shape[0] * 0.55), 3)):
        if HS[seed] <= 3:
            m[seed] = True
            q.append(seed)
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            yy, xx = y + dy, x + dx
            if 0 <= yy < H.shape[0] and 0 <= xx < H.shape[1] and not m[yy, xx] and HS[yy, xx] <= 3:
                m[yy, xx] = True
                q.append((yy, xx))
    return m


SEA = sea_mask()


def png(img, width, name):
    img = img.resize((width, int(img.height * width / img.width)), Image.LANCZOS)
    img.save(os.path.join(PNGDIR, name + '.png'))
    buf = io.BytesIO()
    img.save(buf, 'PNG', optimize=True)
    return f'<img src="data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}" style="max-width:100%;height:auto;display:block;margin:8px auto" width="{width}" alt="">'


def label(d, xy, s, size=15, box=True, anchor='mm', fill='black'):
    f = font(size)
    if box:
        l, t, r, b = d.textbbox(xy, s, font=f, anchor=anchor)
        d.rectangle((l - 3 * SS, t - 2 * SS, r + 3 * SS, b + 2 * SS), fill='white')
    d.text(xy, s, font=f, fill=fill, anchor=anchor)


def relief(crop, out_w, bins, grays):
    """crop=(lon_w, lat_s, lon_e, lat_n) の段彩＋陰影の画像（幅 out_w×SS 画素）と座標変換を返す"""
    w, s, e, n = crop
    x0, y0 = gpx(w, n)
    x1, y1 = gpx(e, s)
    c0, r0, c1, r1 = int(x0), int(y0), int(math.ceil(x1)), int(math.ceil(y1))
    h = HS[r0:r1, c0:c1]
    sea = SEA[r0:r1, c0:c1]
    scale = out_w * SS / (c1 - c0)
    W_, H_ = out_w * SS, int(round((r1 - r0) * scale))
    hb = np.array(Image.fromarray(h.astype(np.float32)).resize((W_, H_), Image.BICUBIC))
    seab = np.array(Image.fromarray(sea.astype(np.uint8) * 255).resize((W_, H_), Image.BILINEAR)) > 127
    idx = np.digitize(hb, bins)
    base = np.zeros(hb.shape, np.float32)
    for i, gv in enumerate(grays):
        base[idx == i] = gv
    gy, gx = np.gradient(hb, M_PER_PX / scale)
    shade = np.clip(1 + (-gx + gy) * 0.35, 0.72, 1.12)        # 北西からの光
    a = np.clip(base * shade, 0, 255)
    a[seab] = 255
    yy, xx = np.mgrid[0:H_, 0:W_]
    a[seab & ((yy + xx) % (7 * SS) < SS)] = 150          # 海は斜線
    img = Image.fromarray(a.astype(np.uint8), 'L').convert('RGB')
    A = np.array(img)
    edge = seab & ~(np.roll(seab, 1, 0) & np.roll(seab, -1, 0) & np.roll(seab, 1, 1) & np.roll(seab, -1, 1))
    A[edge] = 0
    img = Image.fromarray(A)

    def P(lon, lat):
        x, y = gpx(lon, lat)
        return (x - c0) * scale, (y - r0) * scale
    return img, P, hb, seab, scale


def scalebar(d, x0, y0, m, scale_px_per_m, text, size=12):
    x1 = x0 + m * scale_px_per_m
    d.rectangle((x0 - 6 * SS, y0 - 24 * SS, x1 + 8 * SS, y0 + 6 * SS), fill='white')
    d.line((x0, y0, x1, y0), fill='black', width=2 * SS)
    for x in (x0, (x0 + x1) / 2, x1):
        d.line((x, y0 - 5 * SS, x, y0), fill='black', width=2 * SS)
    label(d, ((x0 + x1) / 2, y0 - 14 * SS), text, size, box=False)


def north(d, x, y):
    d.polygon([(x, y - 16 * SS), (x - 7 * SS, y + 4 * SS), (x, y - 1 * SS), (x + 7 * SS, y + 4 * SS)], fill='black')
    label(d, (x, y + 14 * SS), 'N', 12, box=True)


def legend_strip(width, items, size=12):
    lg = Image.new('RGB', (width, 36 * SS), 'white')
    ld = ImageDraw.Draw(lg)
    x = 8 * SS
    for t, c in items:
        box = (x, 8 * SS, x + 22 * SS, 26 * SS)
        if c == 'sea':
            ld.rectangle(box, fill='white', outline='black', width=SS)
            for yy_ in range(box[1] + SS, box[3] - SS):
                for xx_ in range(box[0] + SS, box[2] - SS):
                    if (yy_ + xx_) % (7 * SS) < SS:
                        ld.point((xx_, yy_), fill=(150, 150, 150))
        else:
            ld.rectangle(box, fill=(c, c, c), outline='black', width=SS)
        ld.text((x + 26 * SS, 17 * SS), t, font=font(size), fill='black', anchor='lm')
        x += 26 * SS + int(ld.textlength(t, font=font(size))) + (12 if size > 10 else 8) * SS
    return lg


# ---------------------------------------------------------------- 図1 長崎市中心部の地形（問1・問3）
LINES = {'P': 32.775, 'Q': 32.748, 'R': 32.730}
LW, LE = 129.830, 129.910
BINS1 = [20, 50, 100, 200, 300]
GRAYS1 = [228, 206, 184, 156, 126, 96]


def fig1():
    img, P, hb, seab, S = relief((129.815, 32.712, 129.925, 32.800), 680, BINS1, GRAYS1)
    d = ImageDraw.Draw(img)
    W_, H_ = img.size
    for k, lat in LINES.items():
        x0, y = P(LW, lat)
        x1, _ = P(LE, lat)
        d.line((x0, y, x1, y), fill='black', width=3 * SS)
        for x in (x0, x1):
            d.line((x, y - 7 * SS, x, y + 7 * SS), fill='black', width=3 * SS)
        kk = {'P': 'Ｐ', 'Q': 'Ｑ', 'R': 'Ｒ'}[k]
        label(d, (x0 - 14 * SS, y), kk, 16)
        label(d, (x1 + 15 * SS, y), kk + '′', 16)
    scalebar(d, 14 * SS, H_ - 14 * SS, 1000, S / M_PER_PX, '1km')
    north(d, W_ - 20 * SS, 26 * SS)
    lg = legend_strip(W_, [('20m未満', GRAYS1[0]), ('20〜50', GRAYS1[1]), ('50〜100', GRAYS1[2]), ('100〜200', GRAYS1[3]),
                           ('200〜300', GRAYS1[4]), ('300m以上', GRAYS1[5]), ('海', 'sea')], size=13)
    full = Image.new('RGB', (W_, H_ + lg.height), 'white')
    full.paste(img, (0, 0))
    full.paste(lg, (0, H_))
    ImageDraw.Draw(full).rectangle((0, 0, W_ - 1, H_ - 1), outline='black', width=2 * SS)
    return png(full, 680, 'fig1')


# ---------------------------------------------------------------- 図2 断面（問1）
LONS = np.round(np.arange(LW, LE + 1e-9, 0.0005), 4)


def profile(lat):
    return np.array([elev_at(lo, lat) for lo in LONS])


PROF = {k: profile(v) for k, v in LINES.items()}
PORDER = {'ア': 'Q', 'イ': 'R', 'ウ': 'P'}          # 正解: Ｐ＝ウ、Ｑ＝ア、Ｒ＝イ


def fig2():
    km = (LONS - LW) * 111.32 * math.cos(math.radians(32.75))
    W_, PH = 640 * SS, 150 * SS
    L, R, T, B = 58 * SS, 16 * SS, 14 * SS, 26 * SS
    panels = []
    for k, key in PORDER.items():
        v = np.maximum(PROF[key], 0)
        img = Image.new('RGB', (W_, PH), 'white')
        d = ImageDraw.Draw(img)
        ymax = 400

        def X(x):
            return L + x / km[-1] * (W_ - L - R)

        def Y(e):
            return PH - B - e / ymax * (PH - T - B)
        for e in range(0, ymax + 1, 100):
            d.line((L, Y(e), W_ - R, Y(e)), fill=(205, 205, 205), width=SS)
            d.text((L - 6 * SS, Y(e)), str(e), font=font(11), fill='black', anchor='rm')
        poly = [(X(km[0]), Y(0))] + [(X(a), Y(b)) for a, b in zip(km, v)] + [(X(km[-1]), Y(0))]
        d.polygon(poly, fill=(175, 175, 175))
        d.line([(X(a), Y(b)) for a, b in zip(km, v)], fill='black', width=2 * SS)
        d.line((L, Y(0), W_ - R, Y(0)), fill='black', width=SS)
        d.line((L, T, L, PH - B), fill='black', width=SS)
        for x in range(0, int(km[-1]) + 1):
            d.line((X(x), PH - B, X(x), PH - B + 4 * SS), fill='black', width=SS)
            d.text((X(x), PH - B + 6 * SS), f'{x}', font=font(11), fill='black', anchor='mt')
        d.text((W_ - R, PH - B + 6 * SS), '（km）', font=font(11), fill='black', anchor='rt')
        d.text((8 * SS, T + 2 * SS), k, font=font(16), fill='black', anchor='lt')
        d.text((L - 6 * SS, T - 6 * SS), '（m）', font=font(10), fill='black', anchor='rb')
        panels.append(img)
    full = Image.new('RGB', (W_, PH * 3), 'white')
    for i, p in enumerate(panels):
        full.paste(p, (0, i * PH))
    return png(full, 640, 'fig2')


# ---------------------------------------------------------------- 図3 斜面市街地の拡大図（問2）
CROP2 = (129.862, 32.724, 129.890, 32.742)
PM = (129.8725, 32.7345)
PN = (129.8820, 32.7340)


def fig3():
    img, P, hb, seab, S = relief(CROP2, 600, [20, 40, 60, 80, 100, 120, 140], [232, 222, 212, 200, 188, 176, 162, 148])
    d = ImageDraw.Draw(img)
    W_, H_ = img.size
    # 等高線（20mごと、100mごとは太線）
    for lev in range(20, 241, 20):
        m = (hb >= lev) & ~seab
        e = m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1))
        ys, xs = np.nonzero(e)
        wdt = 2 if lev % 100 == 0 else 1
        A = np.array(img)
        for dy in range(wdt * SS):
            for dx in range(wdt * SS):
                yy = np.clip(ys + dy, 0, H_ - 1)
                xx = np.clip(xs + dx, 0, W_ - 1)
                A[yy, xx] = 60 if lev % 100 == 0 else 110
        img = Image.fromarray(A)
    d = ImageDraw.Draw(img)
    for (lon, lat), k in ((PM, 'Ｍ'), (PN, 'Ｎ')):
        x, y = P(lon, lat)
        r = 6 * SS
        d.ellipse((x - r, y - r, x + r, y + r), fill='white', outline='black', width=2 * SS)
        d.ellipse((x - 2 * SS, y - 2 * SS, x + 2 * SS, y + 2 * SS), fill='black')
        label(d, (x, y - 20 * SS), f'{k}（{round(elev_hs(lon, lat))}m）', 15)
    scalebar(d, 16 * SS, H_ - 14 * SS, 500, S / M_PER_PX, '500m')
    north(d, W_ - 20 * SS, 26 * SS)
    lg = legend_strip(W_, [('20m未満', 232), ('20〜40', 222), ('40〜60', 212), ('60〜80', 200), ('80〜100', 188),
                           ('100〜120', 176), ('120〜140', 162), ('140m以上', 148), ('海', 'sea')], size=10)
    full = Image.new('RGB', (W_, H_ + lg.height), 'white')
    full.paste(img, (0, 0))
    full.paste(lg, (0, H_))
    ImageDraw.Draw(full).rectangle((0, 0, W_ - 1, H_ - 1), outline='black', width=2 * SS)
    return png(full, 600, 'fig3')


# ---------------------------------------------------------------- 図4 1982年7月の日降水量（問3）
def fig4():
    v = D['ghcn']['july1982_daily_mm']
    W_, H_ = 640 * SS, 280 * SS
    L, R, T, B = 56 * SS, 40 * SS, 22 * SS, 34 * SS
    img = Image.new('RGB', (W_, H_), 'white')
    d = ImageDraw.Draw(img)
    ymax = 500

    def Y(p):
        return H_ - B - p / ymax * (H_ - T - B)
    cw = (W_ - L - R) / 31
    for p in range(0, ymax + 1, 100):
        d.line((L, Y(p), W_ - R, Y(p)), fill=(210, 210, 210), width=SS)
        d.text((L - 6 * SS, Y(p)), str(p), font=font(11), fill='black', anchor='rm')
    for i, p in enumerate(v):
        x0 = L + i * cw + cw * 0.15
        if p > 0:
            d.rectangle((x0, Y(p), x0 + cw * 0.7, Y(0)), fill=(140, 140, 140), outline='black', width=SS)
        if p >= 100:
            d.text((x0 + cw * 0.35 + (10 * SS if i == 23 else 0), Y(p) - 3 * SS), f'{p:.1f}', font=font(11), fill='black', anchor='mb' if i != 23 else 'lb')
        if (i + 1) in (1, 5, 10, 15, 20, 25, 31):
            d.text((L + (i + 0.5) * cw, H_ - B + 5 * SS), str(i + 1), font=font(11), fill='black', anchor='mt')
    d.line((L, Y(0), W_ - R, Y(0)), fill='black', width=SS)
    d.line((L, T, L, H_ - B), fill='black', width=SS)
    d.text((W_ - 4 * SS, H_ - B + 5 * SS), '（日）', font=font(11), fill='black', anchor='rt')
    d.text((L - 6 * SS, T - 6 * SS), '（mm）', font=font(10), fill='black', anchor='rb')
    return png(img, 640, 'fig4')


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


ST = D['slope_towns']['rows']
EV = D['slope_towns']['inclined_elevator']
MU = D['municipalities']
G = D['ghcn']
TAB = {'ア': '時津町', 'イ': '長崎市', 'ウ': '長与町'}   # 正解: 長崎市＝イ、長与町＝ウ、時津町＝ア


def tab2():
    t = '<table><tr><th></th><th>人口増減率（%）<br>2015〜2020年</th><th>65歳以上人口の<br>割合（%）2020年</th><th>昼夜間人口比率<br>2020年</th></tr>'
    for k, name in TAB.items():
        m = MU[name]
        t += f'<tr><th>{k}</th><td>{m["change_pct"]:.1f}</td><td>{m["aged2020_pct"]:.1f}</td><td>{m["daynight2020"]:.1f}</td></tr>'
    return t + '</table>'


def tab1():
    t = '<table><tr><th>町丁目</th><th>人口（人）<br>2020年</th><th>人口減少率（%）<br>1995〜2020年</th><th>65歳以上人口の<br>割合（%）2020年</th><th>65歳以上人口の割合の<br>上昇幅（ポイント）<br>1995〜2020年</th><th>空き家・空き地<br>の割合（%）</th></tr>'
    for k, r in zip('ｈｉｊｋ', ST):
        t += f'<tr><th>{k}</th><td>{r["pop2020"]}</td><td>{r["pop_decline_1995_2020_pct"]:.1f}</td><td>{r["aged2020_pct"]:.1f}</td><td>{r["aged_increase_pt"]:.1f}</td><td>{r["vacant_pct"]:.1f}</td></tr>'
    return t + '</table>'


html = f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>演習14 第2問 長崎市とその周辺の地域調査</title>
{STYLE}
<style>u{{text-decoration:none;border-bottom:1.5px solid #000}}</style>
</head><body><main>
<h1>第2問　長崎市とその周辺の地域調査（配点 12）</h1>
<p class="meta">解答番号 5 〜 8 ／ 目標 8分 ／ 演習14</p>
<p class="lead">長崎県の高校に通うアオイさんたちは、長崎市とその周辺で地域調査を行った。この地域調査に関する次の問い（問1〜4）に答えよ。</p>

<section>
<p><span class="q">問1</span>　アオイさんたちは、長崎市の中心部の地形を調べるために、次の図1を作成した。図2中のア〜ウは、図1中の線Ｐ－Ｐ′、Ｑ－Ｑ′、Ｒ－Ｒ′のいずれかに沿った地形の断面を示したものである。Ｐ〜Ｒとア〜ウとの正しい組合せを、後の①〜⑥のうちから一つ選べ。{mark(5)}</p>
<p class="figtitle">図1</p>
{fig1()}
<p class="src">陰影をつけて地形の起伏を表現している。海は、標高データから推定した範囲を示した。<br>線Ｐ－Ｐ′、Ｑ－Ｑ′、Ｒ－Ｒ′はいずれも東西方向で、同じ経度の範囲にある。AWS Terrain Tilesにより作成。</p>
<p class="figtitle">図2</p>
{fig2()}
<p class="src">いずれも左端が西（Ｐ・Ｑ・Ｒ）、右端が東（Ｐ′・Ｑ′・Ｒ′）。高さは強調して表現している。AWS Terrain Tilesにより作成。</p>
{choices(['Ｐ', 'Ｑ', 'Ｒ'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問2</span>　アオイさんたちは、長崎港の東側の斜面に広がる住宅地（斜面市街地）を歩き、その特徴と課題を調べた。次の図3は、この地域の地形を示したものであり、表1は、長崎市の斜面市街地にある四つの町丁目ｈ〜ｋについて、人口などを示したものである。図3と表1をもとにアオイさんたちが話し合った会話文中の下線部①〜④のうちから、<b>誤りを含むもの</b>を一つ選べ。{mark(6)}</p>
<p class="figtitle">図3</p>
{fig3()}
<p class="src">（　）内は地点の標高。等高線は20mごと（100mごとは太線）。海は、標高データから推定した範囲を示した。<br>AWS Terrain Tilesにより作成。</p>
<p class="figtitle">表1</p>
{tab1()}
<p class="src">空き家・空き地の割合は、論文に示された町丁目全体の値。いずれの町丁目も、斜面の住民の移動を助ける施設（斜行エレベーターなど）の沿線にある。<br>佐々木・黒瀬（2025）『都市計画論文集』60巻3号により作成。</p>
<div class="memo">
<b>アオイ</b>：この地域には、斜面の下の電停の近くと、斜面の上の住宅地とを結ぶ斜行エレベーターがあるよ。高低差{EV["height_diff_m"]}mを、延長{EV["length_m"]}mの軌道で結んでいるんだって。<br>
<b>ケン</b>：①<u>図3で地点Ｍから地点Ｎまで登るときの平均の傾きは、斜行エレベーターの軌道の平均の傾きの半分よりもゆるやかだ</u>ね。斜行エレベーターは、とくに傾きが急な所につくられたんだね。<br>
<b>アオイ</b>：表1をみると、②<u>いずれの町丁目でも、65歳以上人口の割合は1995年から2020年までに2倍以上になった</u>ことがわかるよ。<br>
<b>ケン</b>：③<u>いずれの町丁目でも、1995年から2020年までに人口が3割以上減少し、なかでも人口減少率が最も大きい町丁目では、空き家・空き地の割合も最も高い</u>ね。<br>
<b>アオイ</b>：④<u>斜面市街地には、道幅が狭く階段の多い道が多いため、自動車が住宅の前まで入れない所があり、高齢者にとっては日常の買い物や通院の負担が大きい</u>と聞いたよ。
</div>
</section>

<section>
<p><span class="q">問3</span>　アオイさんたちは、1982年7月に長崎市とその周辺で起こった豪雨災害（長崎大水害）について調べた。次の図4は、長崎市の気象台で観測された1982年7月の日降水量を示したものである。図1・図4を参考にして、アオイさんたちが作成した下のメモ中の空欄Ｘ・Ｙに当てはまる文の組合せとして最も適当なものを、後の①〜④のうちから一つ選べ。{mark(7)}</p>
<p class="figtitle">図4</p>
{fig4()}
<p class="src">100mm以上の日は値を示した。1982年7月の月降水量は{G["july1982_total_mm"]}mm。また、1951〜1980年の7月の月降水量の平均は{G["july_mean_1951_1980_mm"]}mmである。<br>NOAA（アメリカ海洋大気庁）の資料により作成。</p>
<div class="memo">
・図4をみると、（　Ｘ　）。<br>
・県内の死者・行方不明者は{D["nagasaki_1982"]["dead_missing_pref"]}人で、そのうち{D["nagasaki_1982"]["dead_by_sediment_disaster"]}人は、がけ崩れや土石流などの土砂災害による犠牲者であった。<br>
・市の中心部を流れる川も氾濫し、市街地が浸水した。図1をみると、（　Ｙ　）ことが、浸水の被害が短い時間に広がった原因の一つと考えられる。
</div>
<p>Ｘ　ａ　23日の1日の降水量は、1951〜1980年の7月の月降水量の平均を上回った<br>
　　ｂ　1982年7月の月降水量のうち、半分以上は23日と24日の2日間に降った</p>
<p>Ｙ　ｃ　市の中心部の川は、流域が狭く、山地から海までの距離が短くて傾きが急である<br>
　　ｄ　市の中心部の川は、上流に広く平らな盆地があり、流域の面積が大きい</p>
{choices(['Ｘ', 'Ｙ'], [['ａ', 'ａ', 'ｂ', 'ｂ'], ['ｃ', 'ｄ', 'ｃ', 'ｄ']])}
</section>

<section>
<p><span class="q">問4</span>　アオイさんたちは、長崎市と、その北側に隣接する長与町・時津町との結びつきについて調べ、次のメモと表2を作成した。表2中のア〜ウは、長崎市、長与町、時津町のいずれかについて、人口の変化などを示したものである。市町名とア〜ウとの正しい組合せを、後の①〜⑥のうちから一つ選べ。{mark(8)}</p>
<div class="memo">
・長与町：町の中央を流れる川の下流部で1960年代から市街地が広がり、1980年代からは丘陵地にも大規模な住宅団地が次々と造成された。商業施設は、隣接する時津町と比べて少ない。<br>
・時津町：大村湾に面した港の周辺が広く埋め立てられ、工業団地のほか、大型の商業施設が集まる地区がつくられた。<br>
・長崎市：県庁所在地で、造船業などの工業や、商業・行政などの機能が集まる。
</div>
<p class="figtitle">表2</p>
{tab2()}
<p class="src">昼夜間人口比率は、常住人口100人あたりの昼間人口。いずれも国勢調査による（不詳補完値）。長崎県の資料により作成。</p>
{choices(['長崎市', '長与町', '時津町'], perm3('ア', 'イ', 'ウ'))}
</section>
</main></body></html>
'''
html = compress_text(html)
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(html)
key = {'title': '第2問　長崎市とその周辺の地域調査', 'dai': 2, 'start': 5, 'keys': [5, 3, 1, 4], 'points': [3, 3, 3, 3], 'n': [6, 4, 4, 6]}
json.dump(key, open(os.path.join(OUT, 'key.json'), 'w', encoding='utf-8'), ensure_ascii=False)

# 確かめ用の値
xm, ym = gpx(*PM)
xn, yn = gpx(*PN)
dist = math.hypot((xn - xm), (yn - ym)) * M_PER_PX
em, en = round(elev_hs(*PM)), round(elev_hs(*PN))
ev_h = math.sqrt(EV['length_m'] ** 2 - EV['height_diff_m'] ** 2)
print('M', em, 'N', en, 'dist m', round(dist), 'grade', round((en - em) / dist, 3), 'elevator grade', round(EV['height_diff_m'] / ev_h, 3))
for k, v in PROF.items():
    print(k, 'min', v.min(), 'max', v.max(), 'max east half', v[len(v) // 2:].max(), 'min at lon', LONS[v.argmin()])
print('wrote', OUT, len(html) // 1024, 'KB')
