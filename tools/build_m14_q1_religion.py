"""演習14 第1問　世界の言語・宗教と生活文化（大問1つ、解答番号1〜4）を組み立てる。
データ:
  tools/data/m14_q1_religion.json       Pew 2020 の宗教別人口、都市人口率、アラブ連盟、ラマダーン月の初日、昼の長さ、国境（tools/build_m14_q1_religion_data.py）
  tools/data/m14_q1_religion_ghcn.json  NOAA GHCN-Daily の月平均の日最高・日最低気温（tools/build_m14_q1_religion_ghcn.py）
図はすべて PIL で PNG に描き、base64 で埋め込む。
使い方: python3 tools/build_m14_q1_religion.py
出力: practice/m14_q1_religion/index.html, key.json（kaisetsu.md は手で書く）
"""
import base64, io, json, math, os, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from compress_images import compress_text  # noqa: E402

ROOT = os.path.join(HERE, '..')
OUT = os.path.join(ROOT, 'practice', 'm14_q1_religion')
os.makedirs(OUT, exist_ok=True)
STYLE = open(os.path.join(HERE, 'page_style.html'), encoding='utf-8').read()
D = json.load(open(os.path.join(HERE, 'data', 'm14_q1_religion.json'), encoding='utf-8'))
GH = json.load(open(os.path.join(HERE, 'data', 'm14_q1_religion_ghcn.json'), encoding='utf-8'))['stations']
PEW = D['pew2020']['rows']
SHAPES = D['ne']['shapes']
DUMP = os.environ.get('DUMP_PNG')  # 図を確かめるとき、PNGを書き出すフォルダ

FONT = '/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf'
SS = 2


def font(px):
    return ImageFont.truetype(FONT, int(px * SS))


_n = [0]


def png(img, width):
    img = img.resize((width, int(img.height * width / img.width)), Image.LANCZOS)
    _n[0] += 1
    if DUMP:
        img.save(os.path.join(DUMP, f'fig{_n[0]}.png'))
    buf = io.BytesIO()
    img.save(buf, 'PNG', optimize=True)
    return f'<img src="data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}" style="max-width:100%;height:auto;display:block;margin:8px auto" width="{width}" alt="">'


def label(d, xy, s, size=15, box=True, anchor='mm'):
    f = font(size)
    if box:
        l, t, r, b = d.textbbox(xy, s, font=f, anchor=anchor)
        d.rectangle((l - 3 * SS, t - 2 * SS, r + 3 * SS, b + 2 * SS), fill='white', outline='black', width=SS)
    d.text(xy, s, font=f, fill='black', anchor=anchor)


def pct(code, col):
    v = PEW[code][col]
    return None if v is None else 100 * v / PEW[code]['total']


# ---------------------------------------------------------------- 地図の基本
class Map:
    def __init__(self, W, E, S, N, width):
        self.W, self.E, self.S, self.N = W, E, S, N
        self.k = math.cos(math.radians((S + N) / 2))
        self.w = width * SS
        self.sx = self.w / ((E - W) * self.k)
        self.h = int((N - S) * self.sx)
        self.img = Image.new('RGB', (self.w, self.h), (255, 255, 255))
        self.d = ImageDraw.Draw(self.img)

    def P(self, lon, lat):
        return ((lon - self.W) * self.k * self.sx, (self.N - lat) * self.sx)

    def poly(self, ring, fill, outline=(90, 90, 90), width=1):
        self.d.polygon([self.P(x, y) for x, y in ring], fill=fill, outline=outline)
        if width > 1:
            pts = [self.P(x, y) for x, y in ring]
            self.d.line(pts + [pts[0]], fill=outline, width=width)

    def frame(self):
        self.d.rectangle((0, 0, self.w - 1, self.h - 1), outline='black', width=2 * SS)


def sea_bg(m):
    m.d.rectangle((0, 0, m.w, m.h), fill=(255, 255, 255))


def centroid(code):
    best = max(SHAPES[code], key=len)
    xs = [p[0] for p in best]; ys = [p[1] for p in best]
    return sum(xs) / len(xs), sum(ys) / len(ys)


# ---------------------------------------------------------------- 図1（問1）
def fig1():
    m = Map(-20, 52, 0, 50, 700)
    sea_bg(m)
    for code, rings in SHAPES.items():
        for r in rings:
            m.poly(r, fill=(232, 232, 232), outline=(120, 120, 120))
    for code in ('ALB', 'LBN', 'BFA'):
        for r in SHAPES[code]:
            m.poly(r, fill=(70, 70, 70), outline=(0, 0, 0))
    for code, key, off in (('ALB', 'Ａ', (-26, -24)), ('LBN', 'Ｂ', (28, -20)), ('BFA', 'Ｃ', (0, -40))):
        x, y = m.P(*centroid(code))
        lx, ly = x + off[0] * SS, y + off[1] * SS
        m.d.line((x, y, lx, ly), fill='black', width=2 * SS)
        label(m.d, (lx, ly), key, 17)
    # 経緯線の目盛り
    for lon in (0, 20, 40):
        x, _ = m.P(lon, 0)
        m.d.line((x, m.h - 8 * SS, x, m.h), fill='black', width=SS)
        label(m.d, (x, m.h - 18 * SS), f'{lon}°{"E" if lon else ""}', 11, box=False)
    for lat in (10, 20, 30, 40):
        _, y = m.P(0, lat)
        m.d.line((0, y, 8 * SS, y), fill='black', width=SS)
        label(m.d, (12 * SS, y), f'{lat}°N', 11, box=False, anchor='lm')
    m.frame()
    return png(m.img, 700)


# ---------------------------------------------------------------- 図2（問2）
MUSLIM_MAJ = [c for c in PEW if PEW[c]['muslim'] and PEW[c]['muslim'] / PEW[c]['total'] > 0.5]
AFRICA = set(PEW) - {'ALB', 'BIH', 'KAZ', 'LBN', 'JPN'}


def hatch_mask(m, rings):
    mask = Image.new('L', (m.w, m.h), 0)
    md = ImageDraw.Draw(mask)
    for r in rings:
        md.polygon([m.P(x, y) for x, y in r], fill=255)
    return mask


def fig2():
    m = Map(-20, 55, -36, 38, 640)
    sea_bg(m)
    league = set(D['arab_league']['members'])
    for code, rings in SHAPES.items():
        cc = 'SOM' if code == 'SOL' else code   # ソマリランドはソマリアに含める
        inside = cc in AFRICA or cc in league or cc in ('SOL',)
        fill = (255, 255, 255)
        if cc in MUSLIM_MAJ and cc in AFRICA:
            fill = (175, 175, 175)
        if cc not in AFRICA and cc != 'SOL':
            fill = (245, 245, 245)   # アフリカ以外（資料の対象外）
        for r in rings:
            m.poly(r, fill=fill, outline=(60, 60, 60))
    # アフリカ以外は薄く、注で対象外とする
    # アラブ連盟（アフリカの国のみ）に斜線
    rings = []
    for code, rs in SHAPES.items():
        cc = 'SOM' if code == 'SOL' else code
        if cc in league and cc in AFRICA:
            rings += rs
    mask = hatch_mask(m, rings)
    hat = Image.new('L', (m.w, m.h), 0)
    hd = ImageDraw.Draw(hat)
    step = 7 * SS
    for x0 in range(-m.h, m.w, step):
        hd.line((x0, m.h, x0 + m.h, 0), fill=255, width=int(1.4 * SS))
    from PIL import ImageChops
    hm = ImageChops.multiply(mask, hat)
    black = Image.new('RGB', (m.w, m.h), (0, 0, 0))
    m.img.paste(black, (0, 0), hm)
    # 境界を引き直す
    for code, rs in SHAPES.items():
        cc = 'SOM' if code == 'SOL' else code
        if cc in AFRICA or cc in league:
            for r in rs:
                pts = [m.P(x, y) for x, y in r]
                m.d.line(pts + [pts[0]], fill=(40, 40, 40), width=SS)
    for lat in (-30, -15, 0, 15, 30):
        _, y = m.P(0, lat)
        m.d.line((0, y, 8 * SS, y), fill='black', width=SS)
        lab = f'{abs(lat)}°{"N" if lat > 0 else ("S" if lat < 0 else "")}'
        l_, t_, r_, b_ = m.d.textbbox((12 * SS, y), lab, font=font(11), anchor='lm')
        m.d.rectangle((l_ - SS, t_ - SS, r_ + SS, b_ + SS), fill='white')
        m.d.text((12 * SS, y), lab, font=font(11), fill='black', anchor='lm')
    m.frame()
    # 凡例
    lg = Image.new('RGB', (m.w, 40 * SS), 'white')
    ld = ImageDraw.Draw(lg)
    x = 14 * SS
    for t, kind in (('ムスリム（イスラームの信者）が人口の過半を占める国', 'gray'), ('アラブ連盟の加盟国', 'hatch')):
        box = (x, 10 * SS, x + 26 * SS, 30 * SS)
        if kind == 'gray':
            ld.rectangle(box, fill=(175, 175, 175), outline='black', width=SS)
        else:
            sw = Image.new('RGB', (box[2] - box[0], box[3] - box[1]), 'white')
            sd = ImageDraw.Draw(sw)
            for xx in range(-sw.height, sw.width, int(step)):
                sd.line((xx, sw.height, xx + sw.height, 0), fill='black', width=int(1.4 * SS))
            lg.paste(sw, (box[0], box[1]))
            ld.rectangle(box, outline='black', width=SS)
        ld.text((x + 32 * SS, 20 * SS), t, font=font(12), fill='black', anchor='lm')
        x += 32 * SS + int(ld.textlength(t, font=font(12))) + 24 * SS
    full = Image.new('RGB', (m.w, m.h + lg.height), 'white')
    full.paste(m.img, (0, 0))
    full.paste(lg, (0, m.h))
    return png(full, 640)


# ---------------------------------------------------------------- 図3・図4（問3）
ST3 = [('Ａ', 'ヤクーツク', 129.72, 62.02), ('Ｂ', 'リヤド', 46.70, 24.96), ('Ｃ', 'カイエンヌ', -52.37, 4.83), ('Ｄ', 'ボゴタ', -74.15, 4.70)]


def fig3():
    W_, H_ = 720 * SS, 330 * SS
    img = Image.new('RGB', (W_, H_), 'white')
    d = ImageDraw.Draw(img)

    def P(lon, lat):
        return ((lon + 180) / 360 * W_, (85 - lat) / 145 * H_)
    for r in D['ne110_world']['rings']:
        if max(p[1] for p in r) < -60:
            continue
        d.polygon([P(x, y) for x, y in r], fill=(225, 225, 225), outline=(120, 120, 120))
    for k, name, lon, lat in ST3:
        x, y = P(lon, lat)
        rr = 5 * SS
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill='white', outline='black', width=2 * SS)
        d.ellipse((x - 2 * SS, y - 2 * SS, x + 2 * SS, y + 2 * SS), fill='black')
        off = {'Ａ': (0, -20), 'Ｂ': (0, -20), 'Ｃ': (18, -14), 'Ｄ': (-18, -14)}[k]
        label(d, (x + off[0] * SS, y + off[1] * SS), k, 15)
    for lat in (-30, 0, 30, 60):
        _, y = P(0, lat)
        d.line((0, y, 8 * SS, y), fill='black', width=SS)
        d.text((10 * SS, y), f'{abs(lat)}°{"N" if lat > 0 else ("S" if lat < 0 else "")}', font=font(10), fill='black', anchor='lm')
    d.rectangle((0, 0, W_ - 1, H_ - 1), outline='black', width=2 * SS)
    return png(img, 720)


def fig4():
    W_, H_ = 600 * SS, 400 * SS
    L, R, T, B = 70 * SS, 30 * SS, 30 * SS, 60 * SS
    img = Image.new('RGB', (W_, H_), 'white')
    d = ImageDraw.Draw(img)
    xmax, ymax = 60, 18

    def X(v):
        return L + v / xmax * (W_ - L - R)

    def Y(v):
        return H_ - B - v / ymax * (H_ - T - B)
    for v in range(0, xmax + 1, 10):
        d.line((X(v), T, X(v), H_ - B), fill=(215, 215, 215), width=SS)
        d.text((X(v), H_ - B + 6 * SS), str(v), font=font(12), fill='black', anchor='mt')
    for v in range(0, ymax + 1, 3):
        d.line((L, Y(v), W_ - R, Y(v)), fill=(215, 215, 215), width=SS)
        d.text((L - 6 * SS, Y(v)), str(v), font=font(12), fill='black', anchor='rm')
    d.rectangle((L, T, W_ - R, H_ - B), outline='black', width=SS)
    d.text(((L + W_ - R) / 2, H_ - 22 * SS), '年較差（℃）', font=font(13), fill='black', anchor='mm')
    yl = Image.new('RGB', (160 * SS, 22 * SS), 'white')
    ImageDraw.Draw(yl).text((80 * SS, 11 * SS), '日較差（℃）', font=font(13), fill='black', anchor='mm')
    yl = yl.rotate(90, expand=True)
    img.paste(yl, (6 * SS, int((T + H_ - B) / 2 - yl.height / 2)))
    pts = [(k, GH[n]) for k, n, _, _ in ST3] + [('東京', GH['東京'])]
    offs = {'Ａ': (16, -14), 'Ｂ': (16, -14), 'Ｃ': (18, 14), 'Ｄ': (18, -14), '東京': (0, 20)}
    for k, s in pts:
        x, y = X(s['annual_range']), Y(s['daily_range'])
        rr = 5 * SS
        if k == '東京':
            d.rectangle((x - rr, y - rr, x + rr, y + rr), fill='white', outline='black', width=2 * SS)
        else:
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill='black')
        o = offs[k]
        d.text((x + o[0] * SS, y + o[1] * SS), k, font=font(14), fill='black', anchor='mm')
    return png(img, 600)


# ---------------------------------------------------------------- 図5（問4）
LINES4 = [('ア', 'カイロ', 'solid', 'circle'), ('イ', 'ケープタウン', 'dash', 'square'), ('ウ', 'イスタンブール', 'solid', 'tri')]


def fig5():
    DL = D['daylength']['cities']
    ahs = sorted(D['ramadan_start']['dates'], key=int)
    W_, H_ = 680 * SS, 420 * SS
    L, R, T, B = 64 * SS, 56 * SS, 24 * SS, 100 * SS
    img = Image.new('RGB', (W_, H_), 'white')
    d = ImageDraw.Draw(img)
    ymin, ymax = 8, 16
    n = len(ahs)

    def X(i):
        return L + (i + 0.5) / n * (W_ - L - R)

    def Y(v):
        return H_ - B - (v - ymin) / (ymax - ymin) * (H_ - T - B)
    for v in range(ymin, ymax + 1):
        d.line((L, Y(v), W_ - R, Y(v)), fill=(215, 215, 215), width=SS)
        d.text((L - 6 * SS, Y(v)), str(v), font=font(12), fill='black', anchor='rm')
    d.rectangle((L, T, W_ - R, H_ - B), outline='black', width=SS)
    d.text((L - 6 * SS, T - 12 * SS), '（時間）', font=font(11), fill='black', anchor='rm')
    for i, ah in enumerate(ahs):
        s = D['ramadan_start']['dates'][ah]
        y_, mo, dd = s.split('-')
        t = f'{y_}.{int(mo)}.{int(dd)}'
        lab = Image.new('L', (80 * SS, 16 * SS), 0)
        ImageDraw.Draw(lab).text((78 * SS, 8 * SS), t, font=font(11), fill=255, anchor='rm')
        lab = lab.rotate(55, expand=True, resample=Image.BICUBIC)
        img.paste((0, 0, 0), (int(X(i) - lab.width + 4 * SS), int(H_ - B + 2 * SS)), lab)
        d.line((X(i), H_ - B, X(i), H_ - B + 4 * SS), fill='black', width=SS)
    for key, city, style, mk in LINES4:
        pts = [(X(i), Y(DL[city]['hours'][ah])) for i, ah in enumerate(ahs)]
        if style == 'solid':
            d.line(pts, fill='black', width=2 * SS)
        else:
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                for t0 in (0, 0.5):
                    a = (x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0)
                    b = (x0 + (x1 - x0) * (t0 + 0.3), y0 + (y1 - y0) * (t0 + 0.3))
                    d.line((a, b), fill='black', width=2 * SS)
        for x, y in pts:
            r = 4 * SS
            if mk == 'circle':
                d.ellipse((x - r, y - r, x + r, y + r), fill='black')
            elif mk == 'square':
                d.rectangle((x - r, y - r, x + r, y + r), fill='white', outline='black', width=2 * SS)
            else:
                d.polygon([(x, y - r - SS), (x - r, y + r), (x + r, y + r)], fill='white', outline='black')
                d.line([(x, y - r - SS), (x - r, y + r), (x + r, y + r), (x, y - r - SS)], fill='black', width=SS * 2)
        lx, ly = pts[-1]
        bb = d.textbbox((W_ - R + 8 * SS, ly), key, font=font(15), anchor='lm')
        d.rectangle((bb[0] - 2 * SS, bb[1] - 2 * SS, bb[2] + 2 * SS, bb[3] + 2 * SS), fill='white')
        d.text((W_ - R + 8 * SS, ly), key, font=font(15), fill='black', anchor='lm')
    d.text(((L + W_ - R) / 2, H_ - 10 * SS), 'ラマダーン月の初日（年.月.日）', font=font(12), fill='black', anchor='mm')
    return png(img, 680)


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


def f1(v):
    return '＊' if v is None else f'{v:.1f}'


URB = D['wb_urban2020']['values']


def row1(head, code):
    other = sum(PEW[code][c] or 0 for c in ('hindu', 'other', 'jewish'))
    other = None if other == 0 else 100 * other / PEW[code]['total']
    cells = [pct(code, 'christian'), pct(code, 'muslim'), pct(code, 'buddhist'), pct(code, 'unaffiliated'), other]
    return f'<tr><th>{head}</th>' + ''.join(f'<td>{f1(v)}</td>' for v in cells) + f'<td>{URB[code]:.1f}</td></tr>'


T1 = ('<table><tr><th rowspan="2"></th><th colspan="5">宗教別人口の割合（%）</th><th rowspan="2">都市人口率<br>（%）</th></tr>'
      '<tr><th>キリスト教</th><th>イスラーム</th><th>仏教</th><th>無宗教</th><th>その他</th></tr>'
      + row1('ア', 'LBN') + row1('イ', 'BFA') + row1('ウ', 'ALB') + row1('日本', 'JPN') + '</table>')


def man(x):
    return f'{round(x / 10000):,}'


T2 = '<table><tr><th></th><th>総人口（万人）</th><th>ムスリムの割合（%）</th></tr>'
for nm, c in (('エジプト', 'EGY'), ('エチオピア', 'ETH'), ('ナイジェリア', 'NGA')):
    T2 += f'<tr><th>{nm}</th><td>{man(PEW[c]["total"])}</td><td>{pct(c, "muslim"):.1f}</td></tr>'
T2 += '</table>'

html = f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>演習14 第1問 世界の言語・宗教と生活文化</title>
{STYLE}
<style>u{{text-decoration:none;border-bottom:1.5px solid #000}}</style>
</head><body><main>
<h1>第1問　世界の言語・宗教と生活文化（配点 13）</h1>
<p class="meta">解答番号 1 〜 4 ／ 目標 8分 ／ 演習14</p>
<p class="lead">世界の言語・宗教と生活文化に関する次の問い（問1〜4）に答えよ。</p>

<section>
<p><span class="q">問1</span>　次の図1中のＡ〜Ｃは、いくつかの国の位置を示したものである。また、後の表1は、日本と、Ａ〜Ｃのいずれかであるア〜ウについて、宗教別人口の割合と都市人口率を示したものである。Ａ〜Ｃとア〜ウとの正しい組合せを、後の①〜⑥のうちから一つ選べ。{mark(1)}</p>
<p class="figtitle">図1</p>
{fig1()}
<p class="figtitle">表1</p>
{T1}
<p class="src">宗教別人口の割合は2020年の推計値で、「無宗教」は特定の宗教に属さない人。「その他」はヒンドゥー教、ユダヤ教、民族宗教などの合計。＊は1万人未満。都市人口率は2020年。Pew Research Center、World Bankの資料により作成。</p>
{choices(['Ａ', 'Ｂ', 'Ｃ'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問2</span>　アフリカの北部では、7世紀以降、アラビア語を話すアラブ人の進出とともにイスラームが広まった。次の図2は、アフリカの国々について、ムスリム（イスラームの信者）が人口の過半を占める国と、アラビア語を公用語とする国々でつくる地域機構であるアラブ連盟の加盟国を示したものであり、表2は、アフリカの3か国の総人口とムスリムの割合を示したものである。図2・表2に関して述べた後の文章中の空欄Ｘ・Ｙに当てはまる語句の組合せとして最も適当なものを、後の①〜④のうちから一つ選べ。{mark(2)}</p>
<p class="figtitle">図2</p>
{fig2()}
<p class="src">ムスリムの割合は2020年の推計値。西サハラは一つの地域として示した。アフリカ以外の国は塗り分けていない。Pew Research Centerの資料などにより作成。</p>
<p class="figtitle">表2</p>
{T2}
<p class="src">2020年の推計値。Pew Research Centerの資料により作成。</p>
<div class="memo">表2の3か国のうち、ムスリムの人数が最も多いのは（　Ｘ　）である。また、図2をみると、ムスリムが人口の過半を占めるが、アラブ連盟には加盟していない国は、（　Ｙ　）に多い。</div>
<p>Ｘ　エジプト　　ナイジェリア</p>
<p>Ｙ　ｆ　サハラ砂漠の南縁から大西洋岸にかけての西アフリカ<br>
　　ｇ　赤道付近からその南のインド洋沿岸にかけての東アフリカ</p>
{choices(['Ｘ', 'Ｙ'], [['エジプト', 'エジプト', 'ナイジェリア', 'ナイジェリア'], ['ｆ', 'ｇ', 'ｆ', 'ｇ']])}
</section>

<section>
<p><span class="q">問3</span>　衣服や住居には、その土地の気温の特徴に合わせた工夫がみられる。次の図3中のＡ〜Ｄは、いくつかの地点を示したものであり、図4は、Ａ〜Ｄと東京の気温の年較差と日較差を示したものである。図3・図4に関して述べた後の文章中の下線部①〜④のうちから、<b>適当でないもの</b>を一つ選べ。{mark(3)}</p>
<p class="figtitle">図3</p>
{fig3()}
<p class="figtitle">図4</p>
{fig4()}
<p class="src">年較差は、月平均気温の最高月と最低月の差。日較差は、日最高気温と日最低気温の差を月ごとに平均し、さらに12か月で平均したもの。月平均気温は、月平均の日最高気温と日最低気温の平均とした。1991〜2020年の観測値（欠測の多い月を除く）。NOAA（アメリカ海洋大気庁）の資料により作成。</p>
<div class="memo">①<u>Ａは年較差が4地点のなかで最も大きく、冬の寒さが厳しい。地中には一年中凍ったままの層があり、建物の熱でそれが融けて地盤が沈むのを防ぐため、くいの上に床を地面から離して建てた建物が多い</u>。②<u>Ｂは日較差が4地点のなかで最も大きいが、年較差は東京とほぼ同じである。日中の強い日差しや乾いた風から肌を守るため、全身をゆったりとおおう衣服が着られてきた</u>。③<u>Ｃは年較差がきわめて小さく、日較差は東京と同じくらいである。一年中高温で湿度も高いこの地域では、床を高くし、風通しをよくした住居が伝統的にみられる</u>。④<u>Ｄは年較差がＣと同じくらい小さいだけでなく、日較差もＣと同じくらい小さい。そのため、季節や時刻によって衣服を調節する必要がほとんどない</u>。</div>
</section>

<section>
<p><span class="q">問4</span>　高校生のマヤさんは、イスラームの断食について調べ、先生と話した。次の図5は、マヤさんが用意した資料であり、後の会話文はそのときのものである。図5中のア〜ウは、イスタンブール、カイロ、ケープタウンのいずれかである。イスタンブールに該当するものと、会話文中の空欄ｘに当てはまる数値との組合せとして最も適当なものを、後の①〜⑥のうちから一つ選べ。{mark(4)}</p>
<p class="figtitle">図5　ラマダーン月の15日目の、日の出から日の入りまでの時間</p>
{fig5()}
<p class="src">横軸は、2024年から2036年までに始まるラマダーン月の初日（サウジアラビアなどで使われる暦による）。日の出から日の入りまでの時間は天文計算により求めた。</p>
<div class="memo">マヤ：イスラームでは、ラマダーン月（断食月）の間、夜明けから日没まで飲食をしないそうです。<br>
先生：そうですね。イスラームの暦（ヒジュラ暦）は月の満ち欠けにもとづく暦で、1年はおよそ354日です。そのため、ラマダーン月の時期は、私たちが使う暦の上で毎年少しずつ移り変わります。<br>
マヤ：図5をみると、2024年はどの都市も12時間前後ですが、その後の変わり方は都市によって違いますね。<br>
先生：このまま移り変わっていくと、ラマダーン月が2024年と同じ3月ごろに再びめぐってくるのは、2024年からおよそ（　ｘ　）年後になります。</div>
{choices(['イスタンブール', 'ｘ'], [['ア', 'ア', 'イ', 'イ', 'ウ', 'ウ'], ['11', '33', '11', '33', '11', '33']])}
</section>
</main></body></html>
'''
html = compress_text(html)
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(html)
key = {'title': '第1問　世界の言語・宗教と生活文化', 'dai': 1, 'start': 1, 'keys': [5, 3, 4, 6], 'points': [3, 3, 3, 4], 'n': [6, 4, 4, 6]}
json.dump(key, open(os.path.join(OUT, 'key.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('wrote', OUT, len(html) // 1024, 'KB', 'muslim-majority:', sorted(MUSLIM_MAJ))
