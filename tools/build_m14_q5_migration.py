"""演習14 第5問　国際的な人口移動と都市（大問1つ、解答番号20〜25）を組み立てる。
データ:
  tools/data/m14_q5_migration.json      UN DESA International Migrant Stock 2024（地域別・国別）、
                                        サウジアラビア2022年国勢調査、在留外国人統計（2014・2019〜2024年）、
                                        トロント・ロンドン・東京都の人口と外国生まれ（外国籍）の割合。出典は各項目の source。
  tools/data/m14_q5_migration_map.json  Natural Earth 1:50m の国境（西アジアを切り出したもの）
  tools/data/m13_q5_depopulation.json   東京都・全国の住民基本台帳人口（2025年1月1日。取得済みの値を再利用）
図はすべて PIL で PNG に描き、base64 で埋め込む。
使い方: python3 tools/build_m14_q5_migration.py
出力: practice/m14_q5_migration/index.html, key.json（kaisetsu.md は手で書く）
"""
import base64, io, json, math, os, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from compress_images import compress_text  # noqa: E402

ROOT = os.path.join(HERE, '..')
OUT = os.path.join(ROOT, 'practice', 'm14_q5_migration')
os.makedirs(OUT, exist_ok=True)
STYLE = open(os.path.join(HERE, 'page_style.html'), encoding='utf-8').read()
D = json.load(open(os.path.join(HERE, 'data', 'm14_q5_migration.json'), encoding='utf-8'))
MAP = json.load(open(os.path.join(HERE, 'data', 'm14_q5_migration_map.json'), encoding='utf-8'))
M13 = json.load(open(os.path.join(HERE, 'data', 'm13_q5_depopulation.json'), encoding='utf-8'))['q5']

FONT = '/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf'
SS = 2
SAVE = os.environ.get('M14Q5_SAVE')  # 図を PNG で書き出して確認するときのフォルダ


def font(px):
    return ImageFont.truetype(FONT, int(px * SS))


_n = [0]


def png(img, width):
    img = img.resize((width, int(img.height * width / img.width)), Image.LANCZOS)
    _n[0] += 1
    if SAVE:
        os.makedirs(SAVE, exist_ok=True)
        img.save(os.path.join(SAVE, f'fig{_n[0]}.png'))
    buf = io.BytesIO()
    img.save(buf, 'PNG', optimize=True)
    return f'<img src="data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}" style="max-width:100%;height:auto;display:block;margin:8px auto" width="{width}" alt="">'


def T(d, xy, s, size=13, anchor='mm', fill='black', box=False):
    f = font(size)
    if box:
        l, t, r, b = d.textbbox(xy, s, font=f, anchor=anchor)
        d.rectangle((l - 3 * SS, t - 2 * SS, r + 3 * SS, b + 2 * SS), fill='white')
    d.text(xy, s, font=f, fill=fill, anchor=anchor)


def marker(d, x, y, kind, r=5):
    r *= SS
    if kind == 'o':
        d.ellipse((x - r, y - r, x + r, y + r), fill='black')
    elif kind == 's':
        d.rectangle((x - r, y - r, x + r, y + r), fill='white', outline='black', width=2 * SS)
    elif kind == '^':
        d.polygon([(x, y - r * 1.2), (x - r * 1.1, y + r * 0.8), (x + r * 1.1, y + r * 0.8)], fill=(150, 150, 150), outline='black')


# ---------------------------------------------------------------- 問2 人口ピラミッド
SAU = D['q2_saudi']['by_age']
AGES = list(SAU.keys())


def fig_pyramid():
    W_, H_ = 640 * SS, 400 * SS
    img = Image.new('RGB', (W_, H_), 'white')
    d = ImageDraw.Draw(img)
    cx = W_ / 2
    gap = 34 * SS          # 中央の年齢の帯
    top, bot = 30 * SS, H_ - 44 * SS
    side = cx - gap / 2 - 30 * SS
    vmax = 300  # 万人
    n = len(AGES)
    bh = (bot - top) / n

    def X(v, left):
        return (cx - gap / 2 - v / vmax * side) if left else (cx + gap / 2 + v / vmax * side)
    for v in range(0, vmax + 1, 50):
        for left in (True, False):
            x = X(v, left)
            d.line((x, top, x, bot), fill=(215, 215, 215), width=SS)
            T(d, (x, bot + 12 * SS), f'{v}', 11)
    for i, a in enumerate(AGES):
        r = SAU[a]
        m = (r['saudi_m'] + r['non_m']) / 1e4
        f = (r['saudi_f'] + r['non_f']) / 1e4
        y0 = bot - (i + 1) * bh + 1.5 * SS
        y1 = bot - i * bh - 1.5 * SS
        d.rectangle((X(m, True), y0, X(0, True), y1), fill=(120, 120, 120), outline='black', width=SS)
        d.rectangle((X(0, False), y0, X(f, False), y1), fill=(200, 200, 200), outline='black', width=SS)
        lab = a.replace('80+', '80〜').replace('-', '〜')
        if i % 2 == 0 or a == '80+':
            T(d, (cx, (y0 + y1) / 2), lab, 10)
    T(d, (cx, top - 14 * SS), '（歳）', 11)
    T(d, (X(200, True), top - 12 * SS), '男性', 14)
    T(d, (X(200, False), top - 12 * SS), '女性', 14)
    T(d, (cx, H_ - 14 * SS), '（万人）', 11)
    return png(img, 600)


def sau_band(lo, hi):
    keys = [a for a in AGES if lo <= int(a.split('-')[0].replace('+', '')) <= hi]
    s = {k: sum(SAU[a][k] for a in keys) for k in ('saudi_m', 'saudi_f', 'non_m', 'non_f')}
    return s


BANDS = [('0〜14歳', 0, 14), ('15〜24歳', 15, 24), ('25〜44歳', 25, 44), ('45〜64歳', 45, 64), ('65歳以上', 65, 200)]


def man1(x):
    return f'{x / 1e4:,.1f}'


def table_saudi():
    t = '<table><tr><th rowspan="2"></th><th colspan="2">総人口（万人）</th><th colspan="2">うちサウジアラビア国籍（万人）</th></tr><tr><th>男性</th><th>女性</th><th>男性</th><th>女性</th></tr>'
    for name, lo, hi in BANDS:
        s = sau_band(lo, hi)
        t += f'<tr><th>{name}</th><td>{man1(s["saudi_m"] + s["non_m"])}</td><td>{man1(s["saudi_f"] + s["non_f"])}</td><td>{man1(s["saudi_m"])}</td><td>{man1(s["saudi_f"])}</td></tr>'
    tt = D['q2_saudi']['totals']
    t += f'<tr><th>計</th><td>{man1(tt["saudi_m"] + tt["non_m"])}</td><td>{man1(tt["saudi_f"] + tt["non_f"])}</td><td>{man1(tt["saudi_m"])}</td><td>{man1(tt["saudi_f"])}</td></tr></table>'
    return t


# ---------------------------------------------------------------- 問3 在留外国人の推移
Q3 = D['q3_japan']
Q3_LINES = {'ア': 'ベトナム', 'イ': 'ブラジル', 'ウ': 'フィリピン'}
Q3_TABLE = {'カ': 'フィリピン', 'キ': 'ブラジル', 'ク': 'ベトナム'}
Q3_MK = {'ア': 'o', 'イ': 's', 'ウ': '^'}


def fig_japan():
    W_, H_ = 620 * SS, 330 * SS
    L, R, Tp, B = 60 * SS, 70 * SS, 24 * SS, 40 * SS
    img = Image.new('RGB', (W_, H_), 'white')
    d = ImageDraw.Draw(img)
    years = [2014, 2019, 2020, 2021, 2022, 2023, 2024]
    y0, y1 = 2013.5, 2024.5
    vmax = 70

    def X(y):
        return L + (y - y0) / (y1 - y0) * (W_ - L - R)

    def Y(v):
        return H_ - B - v / vmax * (H_ - Tp - B)
    for v in range(0, vmax + 1, 10):
        d.line((L, Y(v), W_ - R, Y(v)), fill=(215, 215, 215), width=SS)
        T(d, (L - 8 * SS, Y(v)), str(v), 11, 'rm')
    for y in years:
        d.line((X(y), H_ - B, X(y), H_ - B + 5 * SS), fill='black', width=SS)
        T(d, (X(y), H_ - B + 16 * SS), str(y), 11)
    d.rectangle((L, Tp, W_ - R, H_ - B), outline='black', width=SS)
    T(d, (L - 8 * SS, Tp - 12 * SS), '（万人）', 11, 'rm')
    T(d, (W_ - R + 4 * SS, H_ - B + 16 * SS), '（年）', 11, 'lm')
    for k, name in Q3_LINES.items():
        pts = [(X(y), Y(Q3['counts'][name][str(y)] / 1e4)) for y in years]
        # 2014〜2019年は値を示さないので破線
        x0, yy0 = pts[0]
        x1, yy1 = pts[1]
        nseg = 18
        for i in range(nseg):
            if i % 2 == 0:
                a, b = i / nseg, (i + 1) / nseg
                d.line((x0 + (x1 - x0) * a, yy0 + (yy1 - yy0) * a, x0 + (x1 - x0) * b, yy0 + (yy1 - yy0) * b), fill='black', width=2 * SS)
        d.line(pts[1:], fill='black', width=2 * SS)
        for x, y in pts:
            marker(d, x, y, Q3_MK[k])
        T(d, (pts[-1][0] + 14 * SS, pts[-1][1]), k, 15, 'lm', box=True)
    return png(img, 600)


def table_japan():
    t = '<table><tr><th></th><th>永住者</th><th>定住者</th><th>日本人の配偶者等</th></tr>'
    for k, name in Q3_TABLE.items():
        st = Q3['status_2024'][name]
        tot = Q3['counts'][name]['2024']
        t += f'<tr><th>{k}</th>' + ''.join(f'<td>{st[s] / tot * 100:.1f}</td>' for s in ('永住者', '定住者', '日本人の配偶者等')) + '</tr>'
    return t + '</table>'


# ---------------------------------------------------------------- 問4 都市
C = D['q4_cities']
TK = M13['東京都']
JP = M13['合計']
assert TK['fr_pop2025'] == C['tokyo']['fr_pop'] and JP['fr_pop2025'] == C['tokyo']['japan_fr_pop']


def table_cities():
    to, lo = C['toronto'], C['london']
    tk_pop = TK['jp_pop2025'] + TK['fr_pop2025']
    jp_pop = JP['jp_pop2025'] + JP['fr_pop2025']
    rows = [('トロント（都市圏）', to['cma_pop_2021'], to['canada_pop_2021'], to['immigrant_pct_cma'], to['immigrant_pct_canada']),
            ('ロンドン', lo['pop_2021'], lo['ew_pop_2021'], lo['nonuk_pct_london'], lo['nonuk_pct_ew']),
            ('東京都', tk_pop, jp_pop, round(TK['fr_pop2025'] / tk_pop * 100, 1), round(JP['fr_pop2025'] / jp_pop * 100, 1))]
    t = '<table><tr><th rowspan="2"></th><th colspan="2">人口（万人）</th><th colspan="2">外国生まれの人の割合（%）</th></tr><tr><th>都市</th><th>国全体</th><th>都市</th><th>国全体</th></tr>'
    for r in rows:
        t += f'<tr><th>{r[0]}</th><td>{r[1] / 1e4:,.1f}</td><td>{r[2] / 1e4:,.1f}</td><td>{r[3]:.1f}</td><td>{r[4]:.1f}</td></tr>'
    return t + '</table>', rows


# ---------------------------------------------------------------- 問5 西アジアの地図と推移
SER = D['ims_by_destination']['series']
Q5_MAP = {'Ａ': 'Kuwait', 'Ｂ': 'Bahrain', 'Ｃ': 'Lebanon'}
Q5_LINES = {'ア': 'Bahrain', 'イ': 'Lebanon', 'ウ': 'Kuwait'}
Q5_MK = {'ア': 's', 'イ': '^', 'ウ': 'o'}
CENT = {'Kuwait': (47.6, 29.3), 'Bahrain': (50.55, 26.05), 'Lebanon': (35.85, 33.9)}


def fig_map():
    w, s, e, n = 31.0, 20.0, 60.0, 40.0
    W_ = 600 * SS
    kx = W_ / (e - w)
    # 正距円筒（緯度30度で経線を縮める）
    cosr = math.cos(math.radians(30))
    H_ = int((n - s) * kx / cosr * cosr * 1.15)

    def P(lon, lat):
        return (lon - w) * kx, (n - lat) * kx * 1.15

    img = Image.new('RGB', (W_, H_), (235, 235, 235))  # 海は薄い灰色
    d = ImageDraw.Draw(img)
    for c in MAP['countries']:
        for poly in c['polys']:
            ring = [P(x, y) for x, y in poly[0]]
            if len(ring) >= 3:
                d.polygon(ring, fill='white', outline=(90, 90, 90))
                d.line(ring + [ring[0]], fill=(90, 90, 90), width=SS)
    for lon in (35, 40, 45, 50, 55):
        x, _ = P(lon, n)
        d.line((x, 0, x, 7 * SS), fill='black', width=SS)
        T(d, (x, H_ - 12 * SS), f'{lon}°E', 11, box=True)
    for lat in (25, 30, 35):
        _, y = P(w, lat)
        d.line((W_ - 7 * SS, y, W_, y), fill='black', width=SS)
        T(d, (W_ - 10 * SS, y - 10 * SS), f'{lat}°N', 11, 'rm', box=True)
    off = {'Ａ': (-18, -14), 'Ｂ': (20, -8), 'Ｃ': (-18, -12)}
    for k, cn in Q5_MAP.items():
        x, y = P(*CENT[cn])
        r = 6 * SS
        d.ellipse((x - r, y - r, x + r, y + r), fill='white', outline='black', width=3 * SS)
        d.ellipse((x - 2 * SS, y - 2 * SS, x + 2 * SS, y + 2 * SS), fill='black')
        T(d, (x + off[k][0] * SS, y + off[k][1] * SS), k, 16, box=True)
    # 縮尺
    km = 500
    dlon = km / (111.32 * math.cos(math.radians(25)))
    x0, y0 = P(33.0, 22.0)
    x1, _ = P(33.0 + dlon, 22.0)
    d.rectangle((x0 - 6 * SS, y0 - 22 * SS, x1 + 10 * SS, y0 + 6 * SS), fill='white')
    d.line((x0, y0, x1, y0), fill='black', width=2 * SS)
    for x in (x0, x1):
        d.line((x, y0 - 5 * SS, x, y0), fill='black', width=2 * SS)
    T(d, ((x0 + x1) / 2, y0 - 12 * SS), '500km', 11)
    d.rectangle((0, 0, W_ - 1, H_ - 1), outline='black', width=2 * SS)
    return png(img, 520)


def fig_westasia():
    W_, H_ = 620 * SS, 320 * SS
    L, R, Tp, B = 56 * SS, 60 * SS, 22 * SS, 40 * SS
    img = Image.new('RGB', (W_, H_), 'white')
    d = ImageDraw.Draw(img)
    years = [1990, 1995, 2000, 2005, 2010, 2015, 2020, 2024]

    def X(y):
        return L + (y - 1988) / (2026 - 1988) * (W_ - L - R)

    def Y(v):
        return H_ - B - v / 80 * (H_ - Tp - B)
    for v in range(0, 81, 10):
        d.line((L, Y(v), W_ - R, Y(v)), fill=(215, 215, 215), width=SS)
        T(d, (L - 8 * SS, Y(v)), str(v), 11, 'rm')
    for y in years:
        d.line((X(y), H_ - B, X(y), H_ - B + 5 * SS), fill='black', width=SS)
        T(d, (X(y), H_ - B + 16 * SS), str(y), 11)
    d.rectangle((L, Tp, W_ - R, H_ - B), outline='black', width=SS)
    T(d, (L - 8 * SS, Tp - 12 * SS), '（%）', 11, 'rm')
    T(d, (W_ - R + 6 * SS, H_ - B + 16 * SS), '（年）', 11, 'lm')
    for k, cn in Q5_LINES.items():
        pts = [(X(y), Y(SER[cn][str(y)]['pct'])) for y in years]
        d.line(pts, fill='black', width=2 * SS)
        for x, y in pts:
            marker(d, x, y, Q5_MK[k])
        T(d, (pts[-1][0] + 14 * SS, pts[-1][1]), k, 15, 'lm', box=True)
    return png(img, 600)


# ---------------------------------------------------------------- 問6 散布図
Y24 = D['ims_by_destination']['y2024']
SC = [('赤道ギニア', 'Equatorial Guinea', (8, -9), 'lm'), ('ガボン', 'Gabon', (8, 0), 'lm'), ('リビア', 'Libya', (6, 11), 'lm'),
      ('南アフリカ共和国', 'South Africa', (-8, 0), 'rm'), ('コートジボワール', "Côte d'Ivoire", (8, 0), 'lm'),
      ('ウガンダ', 'Uganda', (-8, 0), 'rm'), ('チャド', 'Chad', (8, 0), 'lm'), ('セーシェル', 'Seychelles', (8, 2), 'lm'),
      ('ホンコン', 'China, Hong Kong SAR', (-8, 0), 'rm'), ('マカオ', 'China, Macao SAR', (8, 0), 'lm'),
      ('台湾', 'China, Taiwan Province of China', (8, 0), 'lm'), ('日本', 'Japan', (-8, 0), 'rm'),
      ('韓国', 'Republic of Korea', (8, 0), 'lm'), ('モンゴル', 'Mongolia', (8, 0), 'lm'),
      ('モルディブ', 'Maldives', (8, 0), 'lm'), ('ブータン', 'Bhutan', (-8, 0), 'rm')]


def fig_scatter():
    W_, H_ = 660 * SS, 440 * SS
    L, R, Tp, B = 60 * SS, 24 * SS, 44 * SS, 50 * SS
    img = Image.new('RGB', (W_, H_), 'white')
    d = ImageDraw.Draw(img)
    lx0, lx1 = math.log10(0.4), math.log10(100)

    def X(v):
        return L + (math.log10(v) - lx0) / (lx1 - lx0) * (W_ - L - R)

    def Y(v):
        return H_ - B - (v - 10) / 60 * (H_ - Tp - B)
    for v in (0.5, 1, 2, 5, 10, 20, 50, 100):
        d.line((X(v), Tp, X(v), H_ - B), fill=(205, 205, 205), width=SS)
        T(d, (X(v), H_ - B + 14 * SS), f'{v:g}', 11)
    for v in range(10, 71, 10):
        d.line((L, Y(v), W_ - R, Y(v)), fill=(205, 205, 205) if v != 50 else (120, 120, 120), width=SS)
        T(d, (L - 8 * SS, Y(v)), str(v), 11, 'rm')
    d.rectangle((L, Tp, W_ - R, H_ - B), outline='black', width=SS)
    T(d, ((L + W_ - R) / 2, H_ - 14 * SS), '総人口に占める国際移民の割合（%、対数目盛り）', 12)
    d.text((10 * SS, 6 * SS), '国際移民に占める女性の割合（%）', font=font(11), fill='black')
    for jp, en, off, anc in SC:
        r = Y24[en]
        x, y = X(r['pct']), Y(r['female'] / r['migrants'] * 100)
        d.ellipse((x - 4 * SS, y - 4 * SS, x + 4 * SS, y + 4 * SS), fill='black')
        T(d, (x + off[0] * SS, y + off[1] * SS), jp, 11, anc, box=True)
    return png(img, 640)


# ---------------------------------------------------------------- ページ
nums = ['①', '②', '③', '④', '⑤', '⑥', '⑦', '⑧', '⑨']


def choices(head, rows):
    t = '<table class="ch"><tr><th></th>' + ''.join(f'<th>{nums[i]}</th>' for i in range(len(rows[0]))) + '</tr>'
    for h_, r in zip(head, rows):
        t += f'<tr><th>{h_}</th>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>'
    return t + '</table>'


def perm3(a, b, c):
    return [[a, a, b, b, c, c], [b, c, a, c, a, b], [c, b, c, a, b, a]]


def mark(n):
    return f'<span class="mark">{n}</span>'


# 問1 の表
Q1 = D['q1_regions']
Q1_ROWS = {'ア': 'Central and Southern Asia', 'イ': 'Europe', 'ウ': 'Sub-Saharan Africa'}


def q1_row(name, label):
    v = Q1[name]
    return f'<tr><th>{label}</th><td>{v[2] / v[0]:.2f}</td><td>{v[5]:.1f}</td><td>{v[6]:.1f}</td><td>{v[7]}</td></tr>'


q1_table = ('<table><tr><th></th><th>2024年の国際移民の数<br>（1990年＝1）</th><th>総人口に占める<br>国際移民の割合（%）</th><th>国際移民に占める<br>女性の割合（%）</th><th>その地域で生まれた移民のうち<br>同じ地域の中に住む人の割合（%）</th></tr>'
            + ''.join(q1_row(n, k) for k, n in Q1_ROWS.items())
            + q1_row('Northern America', '北アメリカ') + q1_row('World', '世界全体') + '</table>')

cities_html, CITY_ROWS = table_cities()

html = f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>演習14 第5問 国際的な人口移動と都市</title>
{STYLE}
<style>u{{text-decoration:none;border-bottom:1.5px solid #000}}</style>
</head><body><main>
<h1>第5問　国際的な人口移動と都市（配点 20）</h1>
<p class="meta">解答番号 20 〜 25 ／ 目標 12分 ／ 演習14</p>
<p class="lead">生まれた国を離れて暮らす人（国際移民）は、2024年には世界で約3億人に達した。国際的な人口移動と都市に関する次の問い（問1〜6）に答えよ。</p>

<section>
<p><span class="q">問1</span>　国際移民の受け入れや送り出しのようすは、地域によって異なる。次の表1中のア〜ウは、ヨーロッパ、サハラ以南アフリカ、中央・南アジアのいずれかの地域について、国際移民に関する指標を、北アメリカと世界全体の値とともに示したものである。地域名とア〜ウとの正しい組合せを、後の①〜⑥のうちから一つ選べ。{mark(20)}</p>
<p class="figtitle">表1</p>
{q1_table}
<p class="src">国際移民は、生まれた国（統計がない国では国籍）と異なる国に住む人で、難民を含む。左から3列目までは、その地域に住む国際移民についての値。右端の列は、その地域で生まれ、国外に住む移民についての値で、2024年。中央・南アジアには、中央アジアの国々とイランを含む。国連資料により作成。</p>
{choices(['ヨーロッパ', 'サハラ以南アフリカ', '中央・南アジア'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問2</span>　西アジアの産油国には、国外から多くの人々が働きに来ている。次の図1は、サウジアラビアの人口ピラミッドであり、表2は、同国の年齢階級別・男女別の人口を、総人口とサウジアラビア国籍の人口に分けて示したものである。図1と表2について話し合った後の会話文中の空欄Ｘに当てはまる数値と、空欄Ｙに当てはまる文との組合せとして最も適当なものを、後の①〜④のうちから一つ選べ。{mark(21)}</p>
<p class="figtitle">図1</p>
{fig_pyramid()}
<p class="figtitle">表2</p>
{table_saudi()}
<p class="src">統計年次は2022年（国勢調査）。総人口からサウジアラビア国籍の人口を引いた残りが、外国籍の人口である。サウジアラビア統計総局の資料により作成。</p>
<div class="memo">ナギ：図1をみると、25〜44歳の男性が女性に比べてとても多いね。<br>
リン：表2で計算してみると、25〜44歳の男性のうち、外国籍の人は約（　Ｘ　）を占めているよ。<br>
ナギ：その一方で、65歳以上では外国籍の人はとても少ないね。<br>
リン：それは、（　Ｙ　）からだと考えられるね。</div>
<p>Ｘ　　4割　　7割</p>
<p>Ｙ　ｆ　外国籍の人の多くは、長く住むうちにサウジアラビアの国籍を取得する<br>
　　ｇ　外国籍の人の多くは、働く期間を終えると出身国に帰る</p>
{choices(['Ｘ', 'Ｙ'], [['7割', '7割', '4割', '4割'], ['ｆ', 'ｇ', 'ｆ', 'ｇ']])}
</section>

<section>
<p><span class="q">問3</span>　日本に住む外国人の国籍の構成は、時期によって変化してきた。次の図2中のア〜ウは、在留外国人のうち、ブラジル、フィリピン、ベトナムのいずれかの国籍の人数の推移を示したものである。また、表3中のカ〜クは、同じ3か国のいずれかの国籍の在留外国人について、在留資格別の割合を示したものである。フィリピンに該当するものを、図2中のア〜ウと表3中のカ〜クからそれぞれ選び、その組合せとして最も適当なものを、後の①〜⑨のうちから一つ選べ。{mark(22)}</p>
<p class="figtitle">図2</p>
{fig_japan()}
<p class="src">各年末現在。2015〜2018年の値は示していない（破線）。在留外国人は、中長期在留者と特別永住者。出入国在留管理庁の資料により作成。</p>
<p class="figtitle">表3</p>
{table_japan()}
<p class="src">単位は%。2024年末現在。各国籍の在留外国人の総数に占める割合。永住者は、日本での永住が認められた人。定住者は、法務大臣が個別に一定の期間の居住を認めた人で、日系人の3世などを含む。出入国在留管理庁の資料により作成。</p>
{choices(['図2', '表3'], [['ア', 'ア', 'ア', 'イ', 'イ', 'イ', 'ウ', 'ウ', 'ウ'], ['カ', 'キ', 'ク', 'カ', 'キ', 'ク', 'カ', 'キ', 'ク']])}
</section>

<section>
<p><span class="q">問4</span>　国際移民は、国内のどこにでも均等に住むわけではない。次の表4は、トロント（カナダ）、ロンドン（イギリス）、東京都について、人口と外国生まれの人の割合を、それぞれの国全体の値とともに示したものである。表4をもとに話し合った後の会話文中の空欄Ｘに当てはまる都市名と、空欄Ｙに当てはまる文との組合せとして最も適当なものを、後の①〜④のうちから一つ選べ。{mark(23)}</p>
<p class="figtitle">表4</p>
{cities_html}
<p class="src">トロントとカナダは2021年の国勢調査で、外国生まれの人は移民として永住が認められた人（国籍を取得した人を含む）。ロンドンとイングランドおよびウェールズ（表の「国全体」）は2021年の国勢調査で、イギリス以外で生まれた人。東京都と日本は2025年1月1日の住民基本台帳による値で、外国生まれの人の代わりに外国籍の人の割合を示した。各国の統計機関の資料などにより作成。</p>
<div class="memo">ハル：都市の人口に占める外国生まれの人の割合は、トロントが最も高いね。<br>
ソラ：国全体に住む外国生まれの人のうち、その都市に住む人の割合を計算してみよう。トロントとロンドンを比べると、この割合が高いのは（　Ｘ　）になるよ。<br>
ハル：東京都についても同じように計算すると、（　Ｙ　）。</div>
<p>Ｘ　　トロント　　ロンドン</p>
<p>Ｙ　ｆ　日本に住む外国籍の人の約2割が東京都に住んでいて、その割合は、日本の人口に占める東京都の人口の割合の2倍に満たない<br>
　　ｇ　日本に住む外国籍の人の約2割が東京都に住んでいて、その割合は、日本の人口に占める東京都の人口の割合の2倍を超える</p>
{choices(['Ｘ', 'Ｙ'], [['トロント', 'トロント', 'ロンドン', 'ロンドン'], ['ｆ', 'ｇ', 'ｆ', 'ｇ']])}
</section>

<section>
<p><span class="q">問5</span>　国際移民の数は、戦争や紛争、経済の動きによって大きく変わることがある。次の図3中のＡ〜Ｃは、西アジアの3か国を示したものであり、図4中のア〜ウは、Ａ〜Ｃのいずれかの国について、総人口に占める国際移民の割合の推移を示したものである。Ａ〜Ｃとア〜ウとの正しい組合せを、後の①〜⑥のうちから一つ選べ。{mark(24)}</p>
<p class="figtitle">図3</p>
{fig_map()}
<p class="src">白は陸地、灰色は海。Natural Earthにより作成。</p>
<p class="figtitle">図4</p>
{fig_westasia()}
<p class="src">各年7月1日の推計値。国際移民には、国内に住む難民を含む。国連資料により作成。</p>
{choices(['Ａ', 'Ｂ', 'Ｃ'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問6</span>　国際移民の男女の構成は、国や地域によって大きく異なる。次の図5は、いくつかの国・地域について、総人口に占める国際移民の割合と、国際移民に占める女性の割合を示したものである。図5について先生と生徒が話し合った後の会話文中の下線部①〜④のうちから、<b>適当でないもの</b>を一つ選べ。{mark(25)}</p>
<p class="figtitle">図5</p>
{fig_scatter()}
<p class="src">統計年次は2024年。国際移民には、国内に住む難民を含む。国連資料により作成。</p>
<div class="memo">先生：図5から、どのようなことが読み取れますか。<br>
ミオ：①<u>国際移民の割合が10%を超える国・地域のうち、国際移民に占める女性の割合が50%を超えるのは、東アジアの2地域だけです</u>。<br>
ケン：②<u>ウガンダとチャドは、国際移民の割合がいずれも5%未満ですが、女性の割合は50%を超えています</u>。隣の国の紛争から逃れてきた難民に、女性や子どもが多いためだと思います。<br>
ミオ：③<u>国際移民に占める女性の割合が25%未満の国には、石油の輸出が多い国のほかに、観光業がさかんな島国も含まれます</u>。建設業やホテルなどで働くために、男性が多く来ているのでしょう。<br>
ケン：④<u>台湾は、国際移民の割合が日本や韓国と同じく10%未満ですが、国際移民に占める女性の割合は55%を超えています</u>。介護や家事の仕事に就く人や、結婚して移り住む人に、女性が多いことが関係しているのかな。</div>
</section>
</main></body></html>
'''
html = compress_text(html)
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(html)
key = {'title': '第5問　国際的な人口移動と都市', 'dai': 5, 'start': 20, 'keys': [4, 2, 7, 3, 5, 2], 'points': [3, 4, 3, 4, 3, 3], 'n': [6, 4, 9, 4, 6, 4]}
json.dump(key, open(os.path.join(OUT, 'key.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('wrote', OUT, len(html) // 1024, 'KB')
for r in CITY_ROWS:
    print(r[0], 'share of national foreign-born in city = %.1f%%' % (r[1] * r[3] / (r[2] * r[4]) * 100), 'pop share %.1f%%' % (r[1] / r[2] * 100), 'ratio %.2f' % (r[3] / r[4]))
