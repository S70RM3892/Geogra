"""演習14 第4問　水産業と林業（大問1つ、解答番号15〜19）を組み立てる。
データ:
  tools/data/m14_q4_fishforest.json  漁獲量・養殖業生産量（World Bank、原資料FAO）、丸太の生産（FAOSTAT、林野庁「森林・林業統計要覧2025」による）、
                                     日本の木材需給（林野庁「令和7年木材需給表」）、日本の水産物輸入（農林水産省「農林水産物輸出入情報」2024年）、
                                     水産資源の状態（FAO SOFIA 2024、国連SDGs報告2024）。いずれも WebFetch で読み取り、取得日 2026-12-11
  tools/data/m14_q4_fishforest_ne110.json.gz  Natural Earth 1:110m の国境（地図用）
図はすべて PIL で PNG に描き、base64 で埋め込む。
使い方: python3 tools/build_m14_q4_fishforest.py
出力: practice/m14_q4_fishforest/index.html, key.json（kaisetsu.md は手で書く）
"""
import base64, gzip, io, json, math, os, sys
from decimal import Decimal, ROUND_HALF_UP
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from compress_images import compress_text  # noqa: E402

ROOT = os.path.join(HERE, '..')
OUT = os.path.join(ROOT, 'practice', 'm14_q4_fishforest')
os.makedirs(OUT, exist_ok=True)
STYLE = open(os.path.join(HERE, 'page_style.html'), encoding='utf-8').read()
D = json.load(open(os.path.join(HERE, 'data', 'm14_q4_fishforest.json'), encoding='utf-8'))
with gzip.open(os.path.join(HERE, 'data', 'm14_q4_fishforest_ne110.json.gz'), 'rt', encoding='utf-8') as f:
    NE = json.load(f)['features']

FONT = '/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf'
SS = 2
FIGDIR = os.environ.get('FIGDIR')  # 指定すると図のPNGも書き出す（目視確認用）


def font(px):
    return ImageFont.truetype(FONT, int(px * SS))


def rnd(x, nd=0):
    q = Decimal(1) if nd == 0 else Decimal('1.' + '0' * nd)
    v = Decimal(str(x)).quantize(q, rounding=ROUND_HALF_UP)
    return v


_n = [0]


def png(img, width):
    img = img.resize((width, int(img.height * width / img.width)), Image.LANCZOS)
    if FIGDIR:
        _n[0] += 1
        img.save(os.path.join(FIGDIR, f'fig{_n[0]}.png'))
    buf = io.BytesIO()
    img.save(buf, 'PNG', optimize=True)
    return f'<img src="data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}" style="max-width:100%;height:auto;display:block;margin:8px auto" width="{width}" alt="">'


def label(d, xy, s, size=15, box=True, anchor='mm'):
    f = font(size)
    if box:
        l, t, r, b = d.textbbox(xy, s, font=f, anchor=anchor)
        d.rectangle((l - 3 * SS, t - 2 * SS, r + 3 * SS, b + 2 * SS), fill='white', outline='black', width=SS)
    d.text(xy, s, font=f, fill='black', anchor=anchor)


# ---------------------------------------------------------------- 世界地図（正距円筒、経度を cos45° で縮める）
def world(lon0, lon1, lat0, lat1, W, fill=None):
    kx = math.cos(math.radians(35))
    sx = W / ((lon1 - lon0) * kx)
    H = int((lat1 - lat0) * sx)

    def P(lon, lat):
        return ((lon - lon0) * kx * sx, (lat1 - lat) * sx)
    img = Image.new('RGB', (W, H), 'white')
    d = ImageDraw.Draw(img)
    fill = fill or {}
    for ft in NE:
        if ft['a3'] == 'ATA':
            continue
        col = fill.get(ft['a3'], (225, 225, 225))
        for poly in ft['polys']:
            ring = poly[0]
            pts = [P(x, y) for x, y in ring]
            d.polygon(pts, fill=col, outline=(90, 90, 90))
    # 経緯線（赤道と回帰線は破線ではなく細線）
    for lat in (0,):
        _, y = P(0, lat)
        d.line((0, y, W, y), fill=(150, 150, 150), width=SS)
    d.rectangle((0, 0, W - 1, H - 1), outline='black', width=2 * SS)
    return img, d, P


def fig1():
    fill = {'EGY': (70, 70, 70), 'RUS': (70, 70, 70), 'VNM': (70, 70, 70)}
    img, d, P = world(-20, 180, -15, 78, 740 * SS, fill)
    for k, (lon, lat), (dx, dy) in (('Ａ', (29.4, 26.2), (-46, 10)), ('Ｂ', (95.0, 62.0), (0, -46)), ('Ｃ', (105.8, 16.0), (40, 18))):
        x, y = P(lon, lat)
        tx, ty = x + dx * SS, y + dy * SS
        d.line((x, y, tx, ty), fill='black', width=SS)
        label(d, (tx, ty), k, 17)
    label(d, P(60, 3), '赤道', 11, box=False)
    return png(img, 740)


def fig2():
    F = D['fisheries_wb']['data']
    order = [('ア', 'VNM'), ('イ', 'RUS'), ('ウ', 'EGY'), ('日本', 'JPN')]

    def share(iso, y):
        a = F[iso]['AQUA'][str(y)]
        c = F[iso]['CAPT'][str(y)]
        return a / (a + c) * 100
    W_, H_ = 640 * SS, 300 * SS
    L, R, T, B = 60 * SS, 20 * SS, 30 * SS, 46 * SS
    img = Image.new('RGB', (W_, H_), 'white')
    d = ImageDraw.Draw(img)

    def Y(v):
        return H_ - B - v / 100 * (H_ - T - B)
    for v in range(0, 101, 20):
        d.line((L, Y(v), W_ - R, Y(v)), fill=(200, 200, 200), width=SS)
        d.text((L - 6 * SS, Y(v)), str(v), font=font(12), fill='black', anchor='rm')
    d.text((L - 10 * SS, T - 16 * SS), '（%）', font=font(12), fill='black', anchor='lm')
    gw = (W_ - L - R) / len(order)
    bw = gw * 0.26
    vals = {}
    for i, (k, iso) in enumerate(order):
        cx = L + gw * (i + 0.5)
        for j, (y, col) in enumerate(((2002, (255, 255, 255)), (2022, (110, 110, 110)))):
            v = share(iso, y)
            vals[(k, y)] = v
            x0 = cx - bw - 3 * SS if j == 0 else cx + 3 * SS
            d.rectangle((x0, Y(v), x0 + bw, Y(0)), fill=col, outline='black', width=SS)
            d.text((x0 + bw / 2, Y(v) - 4 * SS), f'{rnd(v, 1)}', font=font(11), fill='black', anchor='mb')
        d.text((cx, H_ - B + 8 * SS), k, font=font(15), fill='black', anchor='mt')
    d.line((L, Y(0), W_ - R, Y(0)), fill='black', width=SS)
    d.line((L, T, L, Y(0)), fill='black', width=SS)
    # 凡例
    lx = W_ - R - 210 * SS
    for j, (t, col) in enumerate((('2002年', (255, 255, 255)), ('2022年', (110, 110, 110)))):
        x = lx + j * 100 * SS
        d.rectangle((x, 8 * SS, x + 18 * SS, 22 * SS), fill=col, outline='black', width=SS)
        d.text((x + 24 * SS, 15 * SS), t, font=font(12), fill='black', anchor='lm')
    return png(img, 640), vals


def table1():
    F = D['fisheries_wb']['data']
    rows = ''
    for k, iso in (('ア', 'VNM'), ('イ', 'RUS'), ('ウ', 'EGY'), ('日本', 'JPN')):
        c = F[iso]['CAPT']['2022'] / F[iso]['CAPT']['2002'] * 100
        a = F[iso]['AQUA']['2022'] / F[iso]['AQUA']['2002'] * 100
        rows += f'<tr><th>{k}</th><td>{rnd(c)}</td><td>{rnd(a)}</td></tr>'
    return '<table><tr><th></th><th>漁獲量</th><th>養殖業生産量</th></tr>' + rows + '</table>'


# ---------------------------------------------------------------- 問2 表
def table2():
    R = D['forest_fao']
    rw, pu, wf = R['roundwood'], R['pulpwood'], R['woodfuel']
    rows = ''
    for k, c in (('ア', 'BRA'), ('イ', 'CHN'), ('ウ', 'IND'), ('世界', 'WLD')):
        f = lambda v: f'{rnd(v / 1000, 1):,}'
        rows += f'<tr><th>{k}</th><td>{f(rw[c][0])}</td><td>{f(rw[c][4])}</td><td>{f(pu[c][4])}</td><td>{f(wf[c][4])}</td></tr>'
    return ('<table><tr><th rowspan="2"></th><th colspan="2">丸太の生産量</th><th colspan="2">2023年</th></tr>'
            '<tr><th>2019年</th><th>2023年</th><th>Ｐ</th><th>Ｑ</th></tr>' + rows + '</table>')


# ---------------------------------------------------------------- 問3 地図
MARKS = {'ア': 'circle', 'イ': 'tri', 'ウ': 'square'}
Q3 = [('ア', 'たこ（活・生・蔵・凍）', ['MRT', 'MAR', 'CHN']),
      ('イ', 'えび（活・生・蔵・凍）', ['IND', 'VNM', 'IDN']),
      ('ウ', 'かに（活・生・蔵・凍）', ['RUS', 'CAN', 'NOR'])]


def mark_shape(d, x, y, kind, r):
    if kind == 'circle':
        d.ellipse((x - r, y - r, x + r, y + r), fill='black')
    elif kind == 'tri':
        d.polygon([(x, y - r * 1.2), (x - r * 1.1, y + r * 0.8), (x + r * 1.1, y + r * 0.8)], fill='white', outline='black', width=2 * SS)
    else:
        d.rectangle((x - r * 0.9, y - r * 0.9, x + r * 0.9, y + r * 0.9), fill=(120, 120, 120), outline='black', width=SS)


def fig3():
    img, d, P = world(-130, 160, -20, 75, 760 * SS)
    lab = {f['a3']: (f['lx'], f['ly']) for f in NE}
    lab['CHN'] = (104.0, 33.0)
    for k, item, cs in Q3:
        for rank, c in enumerate(cs, 1):
            x, y = P(*lab[c])
            mark_shape(d, x, y, MARKS[k], 7 * SS)
            d.text((x + 10 * SS, y - 1 * SS), str(rank), font=font(13), fill='black', anchor='lm')
    # 凡例
    lg = Image.new('RGB', (img.width, 34 * SS), 'white')
    ld = ImageDraw.Draw(lg)
    x = 14 * SS
    for k in ('ア', 'イ', 'ウ'):
        mark_shape(ld, x + 8 * SS, 17 * SS, MARKS[k], 7 * SS)
        ld.text((x + 22 * SS, 17 * SS), k, font=font(14), fill='black', anchor='lm')
        x += 70 * SS
    ld.text((x + 10 * SS, 17 * SS), '数字は輸入額の順位（1〜3位）', font=font(12), fill='black', anchor='lm')
    full = Image.new('RGB', (img.width, img.height + lg.height), 'white')
    full.paste(img, (0, 0))
    full.paste(lg, (0, img.height))
    return png(full, 760)


def table3():
    I = D['seafood_imports_japan_2024']['items']
    rows = ''
    for k, item, _ in Q3:
        v = I[item]
        rows += f'<tr><th>{k}</th><td>{rnd(v["kg"] / 1e6, 1)}</td><td>{rnd(v["kyen"] / 1e5):,}</td></tr>'
    return '<table><tr><th></th><th>輸入量（千t）</th><th>輸入額（億円）</th></tr>' + rows + '</table>'


# ---------------------------------------------------------------- 問4 図・表
YEARS4 = ['1960', '1970', '1980', '1995', '2000', '2010', '2020', '2025']


def man(v):  # 千m3 -> 万m3（四捨五入）
    return int(rnd(v / 10))


def fig4():
    Rw = D['mokuzai_japan']['rows']
    W_, H_ = 700 * SS, 330 * SS
    L, R, T, B = 64 * SS, 20 * SS, 40 * SS, 40 * SS
    img = Image.new('RGB', (W_, H_), 'white')
    d = ImageDraw.Draw(img)
    vmax = 12000

    def Y(v):
        return H_ - B - v / vmax * (H_ - T - B)
    for v in range(0, vmax + 1, 2000):
        d.line((L, Y(v), W_ - R, Y(v)), fill=(205, 205, 205), width=SS)
        d.text((L - 6 * SS, Y(v)), f'{v:,}', font=font(11), fill='black', anchor='rm')
    d.text((L - 56 * SS, T - 22 * SS), '（万m³）', font=font(11), fill='black', anchor='lm')
    gw = (W_ - L - R) / len(YEARS4)
    bw = gw * 0.55
    for i, y in enumerate(YEARS4):
        r = Rw[y]
        dom, imp = man(r['dom_total']), man(r['imp_total'])
        cx = L + gw * (i + 0.5)
        x0, x1 = cx - bw / 2, cx + bw / 2
        d.rectangle((x0, Y(dom), x1, Y(0)), fill=(90, 90, 90), outline='black', width=SS)
        d.rectangle((x0, Y(dom + imp), x1, Y(dom)), fill='white', outline='black', width=SS)
        d.text((cx, Y(dom + imp) - 3 * SS), f'{imp:,}', font=font(10), fill='black', anchor='mb')
        # 国内生産の数値は濃い棒の中（白抜き）
        d.text((cx, Y(dom) + 3 * SS), f'{dom:,}', font=font(10), fill='white', anchor='mt')
        d.text((cx, H_ - B + 6 * SS), y, font=font(12), fill='black', anchor='mt')
    d.line((L, Y(0), W_ - R, Y(0)), fill='black', width=SS)
    d.line((L, T, L, Y(0)), fill='black', width=SS)
    # 凡例
    lx = L + 40 * SS
    d.rectangle((lx, 8 * SS, lx + 18 * SS, 22 * SS), fill=(90, 90, 90), outline='black', width=SS)
    d.text((lx + 24 * SS, 15 * SS), '国内生産', font=font(12), fill='black', anchor='lm')
    d.rectangle((lx + 120 * SS, 8 * SS, lx + 138 * SS, 22 * SS), fill='white', outline='black', width=SS)
    d.text((lx + 144 * SS, 15 * SS), '輸入', font=font(12), fill='black', anchor='lm')
    d.text((W_ - R, 15 * SS), '棒の数値は国内生産量と輸入量', font=font(11), fill='black', anchor='rm')
    return png(img, 700)


def table4():
    Rw = D['mokuzai_japan']['rows']
    yrs = ['1960', '2000', '2025']
    h = '<table><tr><th colspan="2"></th>' + ''.join(f'<th>{y}年</th>' for y in yrs) + '</tr>'
    for use, ck, dk in (('用材', 'consume_youzai', 'dom_youzai'), ('燃料材', 'consume_fuel', 'dom_fuel')):
        h += f'<tr><th rowspan="2">{use}</th><th>国内消費量（万m³）</th>' + ''.join(f'<td>{man(Rw[y][ck]):,}</td>' for y in yrs) + '</tr>'
        h += '<tr><th>自給率（%）</th>' + ''.join(f'<td>{rnd(Rw[y][dk] / Rw[y][ck] * 100, 1)}</td>' for y in yrs) + '</tr>'
    return h + '</table>'


# ---------------------------------------------------------------- 問5 図・表
def fig5():
    F = D['fisheries_wb']['data']['WLD']
    yrs = list(range(2000, 2023))
    W_, H_ = 660 * SS, 300 * SS
    L, R, T, B = 60 * SS, 110 * SS, 24 * SS, 36 * SS
    img = Image.new('RGB', (W_, H_), 'white')
    d = ImageDraw.Draw(img)
    vmin, vmax = 0, 140

    def X(y):
        return L + (y - 2000) / 22 * (W_ - L - R)

    def Y(v):
        return H_ - B - (v - vmin) / (vmax - vmin) * (H_ - T - B)
    for v in range(0, vmax + 1, 20):
        d.line((L, Y(v), W_ - R, Y(v)), fill=(205, 205, 205), width=SS)
        d.text((L - 6 * SS, Y(v)), str(v), font=font(11), fill='black', anchor='rm')
    for y in range(2000, 2023, 5):
        d.line((X(y), Y(0), X(y), Y(0) + 4 * SS), fill='black', width=SS)
        d.text((X(y), H_ - B + 8 * SS), str(y), font=font(11), fill='black', anchor='mt')
    d.line((X(2022), Y(0), X(2022), Y(0) + 4 * SS), fill='black', width=SS)
    d.text((X(2022) + 2 * SS, H_ - B + 8 * SS), '22', font=font(11), fill='black', anchor='lt')
    d.text((L - 50 * SS, T - 16 * SS), '（百万t）', font=font(11), fill='black', anchor='lm')
    cap = [(X(y), Y(F['CAPT'][str(y)] / 1e6)) for y in yrs]
    aq = [(X(y), Y(F['AQUA'][str(y)] / 1e6)) for y in yrs]
    d.line(cap, fill='black', width=3 * SS)
    # 破線（養殖）
    for (x0, y0), (x1, y1) in zip(aq, aq[1:]):
        n = 4
        for s in range(n):
            if s % 2 == 0:
                a, b = s / n, (s + 1) / n
                d.line((x0 + (x1 - x0) * a, y0 + (y1 - y0) * a, x0 + (x1 - x0) * b, y0 + (y1 - y0) * b), fill='black', width=3 * SS)
    for (x, y) in aq:
        d.ellipse((x - 2 * SS, y - 2 * SS, x + 2 * SS, y + 2 * SS), fill='black')
    d.text((cap[-1][0] + 8 * SS, cap[-1][1]), '漁獲量', font=font(12), fill='black', anchor='lm')
    d.text((aq[-1][0] + 8 * SS, aq[-1][1]), '養殖業生産量', font=font(12), fill='black', anchor='lm')
    d.line((L, Y(0), W_ - R, Y(0)), fill='black', width=SS)
    d.line((L, T, L, Y(0)), fill='black', width=SS)
    return png(img, 660)


def table5():
    S = D['sofia_2024']['stocks_within_sustainable_pct']
    return ('<table><tr><th></th><th>1974年</th><th>2019年</th><th>2021年</th></tr>'
            f'<tr><th>持続可能な水準にある資源の割合（%）</th><td>{S["1974"]:.1f}</td><td>{S["2019"]:.1f}</td><td>{S["2021"]:.1f}</td></tr></table>')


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


F2, VALS2 = fig2()
LS = D['sofia_2024']['landings_from_sustainable_stocks_2021_pct']

html = f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>演習14 第4問 水産業と林業</title>
{STYLE}
<style>u{{text-decoration:none;border-bottom:1.5px solid #000}}</style>
</head><body><main>
<h1>第4問　水産業と林業（配点 17）</h1>
<p class="meta">解答番号 15 〜 19 ／ 目標 10分 ／ 演習14</p>
<p class="lead">水産業と林業に関する次の問い（問1〜5）に答えよ。</p>

<section>
<p><span class="q">問1</span>　世界の水産物の生産では、漁業（漁獲）だけでなく養殖業の役割が大きくなっている。次の図1中のＡ〜Ｃは、いくつかの国を示したものである。また、図2は、Ａ〜Ｃのいずれかであるア〜ウと日本について、漁獲量と養殖業生産量の合計に占める養殖業生産量の割合を示したものであり、表1は、それらの国の漁獲量と養殖業生産量の変化を指数で示したものである。Ａ〜Ｃとア〜ウとの正しい組合せを、後の①〜⑥のうちから一つ選べ。{mark(15)}</p>
<p class="figtitle">図1</p>
{fig1()}
<p class="figtitle">図2</p>
{F2}
<p class="src">漁獲量・養殖業生産量には、内水面（河川・湖沼など）のものを含む。養殖業生産量には海藻類を含む。World Bank資料（FAOの統計）により作成。</p>
<p class="figtitle">表1　2022年の値（2002年＝100）</p>
{table1()}
<p class="src">World Bank資料（FAOの統計）により作成。</p>
{choices(['Ａ', 'Ｂ', 'Ｃ'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問2</span>　森林から伐り出された丸太は、建築材や紙の原料などに用いられる用材と、燃料に用いられる薪炭材に分けられる。用材のうちパルプ用材は、主に紙や板紙の原料となるパルプに加工される。次の表2は、インド、中国、ブラジルのいずれかであるア〜ウと世界について、丸太の生産量と、パルプ用材、薪炭材のいずれかであるＰ・Ｑの生産量を示したものである。ブラジルに該当する記号と、薪炭材に該当する記号との組合せとして最も適当なものを、後の①〜⑥のうちから一つ選べ。{mark(16)}</p>
<p class="figtitle">表2　（単位：百万m³）</p>
{table2()}
<p class="src">丸太の生産量は、用材と薪炭材の合計。パルプ用材には、繊維板や削片板（パーティクルボード）の原料を含む。<br>FAOSTATにより作成（林野庁「森林・林業統計要覧」による）。</p>
{choices(['ブラジル', '薪炭材'], [['ア', 'ア', 'イ', 'イ', 'ウ', 'ウ'], ['Ｐ', 'Ｑ', 'Ｐ', 'Ｑ', 'Ｐ', 'Ｑ']])}
</section>

<section>
<p><span class="q">問3</span>　日本は、多くの水産物を海外から輸入している。次の図3中の記号は、えび、かに、たこのいずれかであるア〜ウについて、日本の2024年の輸入額の上位3か国の位置を示したものであり、表3は、ア〜ウの輸入量と輸入額を示したものである。品目名とア〜ウとの正しい組合せを、後の①〜⑥のうちから一つ選べ。{mark(17)}</p>
<p class="figtitle">図3</p>
{fig3()}
<p class="src">記号は国の位置を示し、生産地や漁獲された海域の位置を示すものではない。いずれも活・生鮮・冷蔵・冷凍のもので、調製品（加工品）は含まない。</p>
<p class="figtitle">表3</p>
{table3()}
<p class="src">統計年次は2024年。財務省「貿易統計」（農林水産省の資料による）により作成。</p>
{choices(['えび', 'かに', 'たこ'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問4</span>　高校生のハルトさんは、日本の木材の需給について調べ、次の図4と表4を作成した。図4と表4をもとにハルトさんと先生が話した会話文中の下線部①〜④のうちから、<b>適当でないもの</b>を一つ選べ。{mark(18)}</p>
<p class="figtitle">図4　日本の木材の国内生産量と輸入量</p>
{fig4()}
<p class="src">丸太に換算した量。用材、燃料材、しいたけ原木の合計。林野庁「木材需給表」により作成。</p>
<p class="figtitle">表4　日本の用途別の木材の国内消費量と自給率</p>
{table4()}
<p class="src">国内消費量は、国内生産量と輸入量の合計から輸出量を除いたもの。自給率は、国内消費量に占める国内生産量の割合。燃料材は、薪、木炭、燃料用の木材チップ・ペレット。林野庁「木材需給表」により作成。</p>
<div class="memo">ハルト：燃料材というと、昔の薪や木炭をイメージしていました。でも表4をみると、①<u>1960年の燃料材の国内消費量は2025年の半分以上あり、その大部分を国内生産でまかなっていた</u>んですね。<br>
先生：その後は、石油やガスへの転換で、燃料材の消費は大きく減りました。用材のほうはどうですか。<br>
ハルト：図4をみると、輸入量は1990年代半ばまで多い状態が続き、木材の自給率は2000年ごろに最も低くなりました。その後、②<u>2000年から2025年にかけて、国内生産量と輸入量の合計は1割以上減少したが、国内生産量は1.8倍以上に増えた</u>ことが読み取れます。<br>
先生：戦後に植えられた人工林が育ち、伐って利用できる時期を迎えていることも背景にあります。用材についても確かめてみましょう。<br>
ハルト：表4から計算すると、③<u>用材の自給率は2000年から2025年にかけて2倍以上に上昇したが、用材の国内消費量が大きく減ったため、用材の国内生産量は2000年より少なくなった</u>ことがわかります。<br>
先生：最近では、燃料材の使われ方が変わってきていますね。<br>
ハルト：発電所で燃やす木材チップやペレットなどが増えたからだと思います。④<u>燃料材の国内消費量は2000年の20倍以上に増え、2025年には用材の国内消費量の半分近くに達した</u>のですね。</div>
</section>

<section>
<p><span class="q">問5</span>　ハルトさんは、世界の水産資源の持続可能性について調べ、次の図5と表5を作成した。図5と表5をもとにハルトさんがまとめた後の文章中の空欄Ｘ・Ｙに当てはまる語句と文の組合せとして最も適当なものを、後の①〜④のうちから一つ選べ。{mark(19)}</p>
<p class="figtitle">図5　世界の漁獲量と養殖業生産量の推移</p>
{fig5()}
<p class="src">漁獲量・養殖業生産量には、内水面のものを含む。養殖業生産量には海藻類を含む。World Bank資料（FAOの統計）により作成。</p>
<p class="figtitle">表5　世界の海洋の水産資源の状態</p>
{table5()}
<p class="src">持続可能な水準にある資源は、漁獲に余裕のある資源と、最大限まで漁獲されているが持続可能な資源の合計であり、残りは過剰に漁獲されている資源である。割合は、評価した資源の数に占めるもの。漁獲量で重みづけた場合、2021年に持続可能な水準にある資源からの漁獲量は、海洋の漁獲量全体の{LS}%であった。FAOの資料などにより作成。</p>
<div class="memo">図5をみると、養殖業生産量は（　Ｘ　）に漁獲量を上回った。一方、漁獲量はほぼ横ばいが続いている。表5からは、（　Ｙ　）。水産資源を持続的に利用するためには、資源の状態を評価し、漁獲量を管理することが必要である。</div>
<p>Ｘ　ａ　2010年代前半　　ｂ　2020年代に入ってから</p>
<p>Ｙ　ｃ　過剰に漁獲されている資源の割合が、1974年から2021年にかけて約4倍になったことがわかる<br>
　　ｄ　2021年には、海洋の漁獲量の4割近くが、過剰に漁獲されている資源からのものであったことがわかる</p>
{choices(['Ｘ', 'Ｙ'], [['ａ', 'ａ', 'ｂ', 'ｂ'], ['ｃ', 'ｄ', 'ｃ', 'ｄ']])}
</section>
<p class="src">統計の出典：World Bank, World Development Indicators（FAOの統計、2026年11月更新）、FAOSTAT（林野庁「森林・林業統計要覧2025」による）、林野庁「令和7年木材需給表」、農林水産省「農林水産物輸出入情報」（財務省「貿易統計」による）、FAO「世界漁業・養殖業白書2024」、国連「持続可能な開発目標報告2024」。地図：Natural Earth。</p>
</main></body></html>
'''
html = compress_text(html)
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(html)
key = {'title': '第4問　水産業と林業', 'dai': 4, 'start': 15, 'keys': [6, 2, 4, 3, 1], 'points': [3, 4, 3, 4, 3], 'n': [6, 6, 6, 4, 4]}
json.dump(key, open(os.path.join(OUT, 'key.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('wrote', OUT, len(html) // 1024, 'KB')
print('fig2 values', {f'{k}{y}': round(v, 1) for (k, y), v in VALS2.items()})
