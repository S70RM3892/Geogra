"""通し演習17・18 の大問ページを作るための共通部品（m17_* / m18_* のビルドスクリプトだけが使う）。
- SVG の図（折れ線・棒・帯・散布図・雨温図・人口ピラミッド・模式図用の部品）
- 世界地図は元リポジトリの figs.mjs を node で呼んで作る（tools/m1718_maps.mjs）
- 問題ページ（index.html）と key.json の書き出し、確認用 PNG（IPAGothic）の作成
"""
import json, math, os, re, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
STYLE = open(os.path.join(HERE, 'page_style.html'), encoding='utf-8').read()
FONTNAME = "'Hiragino Mincho ProN','Yu Mincho','IPAMincho',serif"
FONT = f'font-family="{FONTNAME}"'
NUMS = '①②③④⑤⑥⑦⑧⑨'
KANA = 'アイウエオカ'


def esc(s):
    return str(s).replace('&', '&amp;').replace('<', '&lt;')


def load(name):
    return json.load(open(os.path.join(HERE, 'data', name), encoding='utf-8'))


# ---------------- HTML の部品 ----------------
def mark(n):
    return f'<span class="mark">{n}</span>'


def choices(head, rows):
    """横に並べる組合せの選択肢。head = 行の見出し、rows[r][i] = 選択肢 i の値"""
    t = '<table class="ch"><tr><th></th>' + ''.join(f'<th>{NUMS[i]}</th>' for i in range(len(rows[0]))) + '</tr>'
    for h, r in zip(head, rows):
        t += f'<tr><th>{h}</th>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>'
    return t + '</table>'


def vchoices(head, rows):
    """縦に並べる選択肢（8択・9択など）。rows[i] = 選択肢 i の各列"""
    t = '<table class="ch vch"><tr><th></th>' + ''.join(f'<th>{h}</th>' for h in head) + '</tr>'
    for i, r in enumerate(rows):
        t += f'<tr><th>{NUMS[i]}</th>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>'
    return t + '</table>'


def opts(items):
    """文の選択肢 ①〜④"""
    return '<ol class="opts">' + ''.join(f'<li>{NUMS[i]}　{s}</li>' for i, s in enumerate(items)) + '</ol>'


def perm3(a, b, c):
    """3×3 対応の6択（行 = 正解を問う3項目、列 = 選択肢①〜⑥）"""
    return [[a, a, b, b, c, c], [b, c, a, c, a, b], [c, b, c, a, b, a]]


def table(head, rows, cls=''):
    t = f'<table{" class=" + chr(34) + cls + chr(34) if cls else ""}><tr>' + ''.join(f'<th>{h}</th>' for h in head) + '</tr>'
    for r in rows:
        t += '<tr>' + ''.join((f'<th>{c}</th>' if i == 0 else f'<td>{c}</td>') for i, c in enumerate(r)) + '</tr>'
    return t + '</table>'


def figtitle(s):
    return f'<p class="figtitle">{s}</p>'


def src(s):
    return f'<p class="src">{s}</p>'


def page(title, body, extra_css=''):
    css = 'u{text-decoration:none;border-bottom:1.5px solid #000}table.vch td{text-align:left;padding:2px 12px}' \
          'table.num td{text-align:right}.small{font-size:13px}' + extra_css
    return f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
{STYLE}
<style>{css}</style>
</head><body><main>{body}</main></body></html>'''


def write_daimon(folder, title, body, key, extra_css=''):
    out = os.path.join(ROOT, 'practice', folder)
    os.makedirs(out, exist_ok=True)
    html = page(title, body, extra_css)
    open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(html)
    assert len(key['keys']) == len(key['points']) == len(key['n'])
    for k, n in zip(key['keys'], key['n']):
        assert 1 <= k <= n
    json.dump(key, open(os.path.join(out, 'key.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print('wrote', folder, len(html) // 1024, 'KB')
    return out


# ---------------- 確認用 PNG ----------------
def check_png(svg_or_html_svgs, path):
    """SVG 文字列（またはそのリスト）を縦に並べて PNG にする。フォントは IPAGothic を先頭に置き換える。"""
    import cairosvg
    svgs = svg_or_html_svgs if isinstance(svg_or_html_svgs, list) else [svg_or_html_svgs]
    for i, s in enumerate(svgs):
        s = s.replace(FONTNAME, "IPAGothic,'IPAMincho',serif")
        p = path if len(svgs) == 1 else path.replace('.png', f'_{i}.png')
        cairosvg.svg2png(bytestring=s.encode('utf-8'), write_to=p)


def svgs_in(html):
    return re.findall(r'<svg.*?</svg>', html, flags=re.S)


# ---------------- SVG の部品 ----------------
def svg_open(w, h):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><rect width="{w}" height="{h}" fill="#fff"/>'


def txt(x, y, s, size=11, anchor='middle', bold=False, fill='#000', rotate=None, extra=''):
    tr = f' transform="rotate({rotate} {x:.1f} {y:.1f})"' if rotate is not None else ''
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" {FONT}{" font-weight=" + chr(34) + "bold" + chr(34) if bold else ""} fill="{fill}"{tr}{extra}>{esc(s)}</text>'


def lbl(x, y, s, size=15):
    """白い下地つきの記号（ア、Ａ など）"""
    w, hh = len(str(s)) * size * 0.95 + 6, size + 4
    return f'<rect x="{x - w / 2:.1f}" y="{y - hh + 4:.1f}" width="{w:.1f}" height="{hh}" fill="#fff" opacity="0.92"/>' + txt(x, y, s, size=size, bold=True)


def line(x1, y1, x2, y2, stroke='#000', w=1, dash=''):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{w}"{d}/>'


def rect(x, y, w, h, fill='#fff', stroke='#000', sw=0.8):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'


def marker(kind, x, y, r=3.4):
    if kind == 'sq':
        return f'<rect x="{x - r:.1f}" y="{y - r:.1f}" width="{2 * r:.1f}" height="{2 * r:.1f}" fill="#000"/>'
    if kind == 'ci':
        return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#000"/>'
    if kind == 'tri':
        return f'<path d="M{x:.1f},{y - r - 1:.1f} L{x + r + 0.5:.1f},{y + r:.1f} L{x - r - 0.5:.1f},{y + r:.1f} z" fill="#fff" stroke="#000" stroke-width="1.2"/>'
    if kind == 'osq':
        return f'<rect x="{x - r:.1f}" y="{y - r:.1f}" width="{2 * r:.1f}" height="{2 * r:.1f}" fill="#fff" stroke="#000" stroke-width="1.2"/>'
    if kind == 'dia':
        return f'<path d="M{x:.1f},{y - r - 1:.1f} L{x + r + 1:.1f},{y:.1f} L{x:.1f},{y + r + 1:.1f} L{x - r - 1:.1f},{y:.1f} z" fill="#000"/>'
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#fff" stroke="#000" stroke-width="1.2"/>'


PATTERNS = ('<defs><pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            '<rect width="6" height="6" fill="#fff"/><line x1="0" y1="0" x2="0" y2="6" stroke="#000" stroke-width="2"/></pattern>'
            '<pattern id="dots" width="5" height="5" patternUnits="userSpaceOnUse"><rect width="5" height="5" fill="#fff"/>'
            '<circle cx="2.5" cy="2.5" r="1" fill="#000"/></pattern>'
            '<pattern id="cross" width="6" height="6" patternUnits="userSpaceOnUse"><rect width="6" height="6" fill="#fff"/>'
            '<path d="M0,0 L6,6 M6,0 L0,6" stroke="#000" stroke-width="0.8"/></pattern></defs>')
FILLS = ['#222', '#888', 'url(#hatch)', '#fff', '#c8c8c8', 'url(#dots)', 'url(#cross)']
TEXTFILL = ['#fff', '#fff', '#000', '#000', '#000', '#000', '#000']


def nice_ticks(lo, hi, step):
    v = math.ceil(lo / step) * step
    out = []
    while v <= hi + 1e-9:
        out.append(round(v, 6))
        v += step
    return out


def fmt(v):
    return str(int(v)) if abs(v - round(v)) < 1e-9 else f'{v:g}'


def line_chart(xs, series, y0, y1, ystep, width=600, height=330, ylabel='', xlabel='（年）', xticks=None,
               L=56, R=24, T=22, B=44, title='', grid=True, labels=None, ystepminor=None, zero_line=True):
    """series = [dict(name, values, dash, mk)]。labels = [(name, x, y, dx, dy)] で記号を置く（x はデータ座標）"""
    w, h = width - L - R, height - T - B
    X = lambda v: L + (v - xs[0]) / (xs[-1] - xs[0]) * w
    Y = lambda v: T + h - (v - y0) / (y1 - y0) * h
    o = svg_open(width, height)
    if title:
        o += txt(L + w / 2, 15, title, size=13, bold=True)
    for v in nice_ticks(y0, y1, ystep):
        is0 = abs(v) < 1e-9 and zero_line
        if grid or is0:
            o += line(L, Y(v), L + w, Y(v), '#000' if is0 else '#ccc', 1.1 if is0 else 0.7)
        o += txt(L - 6, Y(v) + 4, fmt(v), size=11, anchor='end')
    for v in (xticks or [x for x in xs if x % 10 == 0]):
        o += line(X(v), T + h, X(v), T + h + 4) + txt(X(v), T + h + 17, v, size=11)
    o += rect(L, T, w, h, 'none', '#000', 1)
    if xlabel:
        o += txt(L + w, T + h + 34, xlabel, size=11, anchor='end')
    if ylabel:
        o += txt(L - 6, T - 7, ylabel, size=11, anchor='end')
    for s in series:
        pts = [(X(x), Y(v)) for x, v in zip(xs, s['values']) if v is not None]
        d = f' stroke-dasharray="{s["dash"]}"' if s.get('dash') else ''
        o += f'<polyline points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in pts)}" fill="none" stroke="#000" stroke-width="{s.get("w", 1.8)}"{d}/>'
        if s.get('mk'):
            every = s.get('every', 1)
            for i, (a, b) in enumerate(pts):
                if i % every == 0 or i == len(pts) - 1:
                    o += marker(s['mk'], a, b, 3)
    for (name, x, y, dx, dy) in (labels or []):
        o += lbl(X(x) + dx, Y(y) + dy, name, 14)
    return o + '</svg>'


def bar_chart(cats, groups, y0, y1, ystep, width=600, height=320, ylabel='', L=56, R=16, T=34, B=40, legend=None,
              fills=None, values_on=False, decimals=0, cat_size=12):
    """groups[g][c] = 値（グループ g の、カテゴリ c）。legend = グループ名"""
    w, h = width - L - R, height - T - B
    Y = lambda v: T + h - (v - y0) / (y1 - y0) * h
    fills = fills or ['#333', '#fff', '#999', 'url(#hatch)']
    o = svg_open(width, height) + PATTERNS
    for v in nice_ticks(y0, y1, ystep):
        o += line(L, Y(v), L + w, Y(v), '#000' if abs(v) < 1e-9 else '#ddd', 0.8)
        o += txt(L - 6, Y(v) + 4, fmt(v), size=11, anchor='end')
    if ylabel:
        o += txt(L - 6, T - 8, ylabel, size=11, anchor='end')
    ng, nc = len(groups), len(cats)
    cw = w / nc
    bw = cw * 0.7 / ng
    for c in range(nc):
        cx = L + cw * c + cw * 0.15
        for g in range(ng):
            v = groups[g][c]
            if v is None:
                continue
            x = cx + g * bw
            o += rect(x, min(Y(v), Y(0)), bw, abs(Y(v) - Y(0)), fills[g % len(fills)], '#000', 0.8)
            if values_on:
                o += txt(x + bw / 2, Y(v) - 3, f'{v:.{decimals}f}', size=9)
        o += txt(L + cw * c + cw / 2, T + h + 16, cats[c], size=cat_size)
    o += rect(L, T, w, h, 'none', '#000', 1)
    if legend:
        for g, name in enumerate(legend):
            x = L + 8 + g * 120
            o += rect(x, 8, 16, 11, fills[g % len(fills)], '#000', 0.8) + txt(x + 22, 18, name, size=11, anchor='start')
    return o + '</svg>'


def bands(rows, legend, width=620, L=96, R=20, rowH=26, gap=10, legend_cols=3, min_label=4, note_unit='（%）',
          group_gap=None, label_size=13):
    """100% 帯グラフ。rows = [(name, values)]（values は合計100の整数）。name が '' の行は前の行と同じ組"""
    w = width - L - R
    nleg = math.ceil(len(legend) / legend_cols)
    T = 10 + nleg * 22 + 6
    height = T + len(rows) * (rowH + gap) + 34
    o = svg_open(width, height) + PATTERNS
    colw = (width - 20) / legend_cols
    for i, name in enumerate(legend):
        x, y = 14 + (i % legend_cols) * colw, 8 + (i // legend_cols) * 22
        o += rect(x, y, 22, 14, FILLS[i], '#000', 0.8) + txt(x + 28, y + 12, name, size=12, anchor='start')
    y = T
    for name, vals in rows:
        o += txt(L - 8, y + rowH / 2 + 5, name, size=label_size, anchor='end', bold=True)
        x = L
        for i, v in enumerate(vals):
            bw = v / 100 * w
            o += rect(x, y, bw, rowH, FILLS[i], '#000', 0.8)
            if v >= min_label:
                if FILLS[i].startswith('url'):
                    o += rect(x + bw / 2 - 10, y + rowH / 2 - 8, 20, 15, '#fff', 'none', 0)
                o += txt(x + bw / 2, y + rowH / 2 + 4, v, size=11, fill=TEXTFILL[i])
            x += bw
        y += rowH + gap
    yb = y - gap + 8
    for v in range(0, 101, 20):
        o += line(L + v / 100 * w, yb - 4, L + v / 100 * w, yb) + txt(L + v / 100 * w, yb + 13, v, size=10)
    o += line(L, yb, L + w, yb) + txt(L + w, yb + 26, note_unit, size=10, anchor='end')
    return o + '</svg>'


def scatter(points, x0, x1, xstep, y0, y1, ystep, width=520, height=400, xlabel='', ylabel='', logx=False, logy=False,
            L=62, R=20, T=24, B=48, xticks=None, yticks=None, lines=None):
    """points = [(x, y, label, mk, dx, dy)]。logx/logy のときは x0..x1 を値で与え、ticks を明示する"""
    w, h = width - L - R, height - T - B
    tx = (lambda v: math.log10(v)) if logx else (lambda v: v)
    ty = (lambda v: math.log10(v)) if logy else (lambda v: v)
    X = lambda v: L + (tx(v) - tx(x0)) / (tx(x1) - tx(x0)) * w
    Y = lambda v: T + h - (ty(v) - ty(y0)) / (ty(y1) - ty(y0)) * h
    o = svg_open(width, height)
    for v in (yticks or nice_ticks(y0, y1, ystep)):
        o += line(L, Y(v), L + w, Y(v), '#ddd', 0.7) + txt(L - 6, Y(v) + 4, fmt(v), size=11, anchor='end')
    for v in (xticks or nice_ticks(x0, x1, xstep)):
        o += line(X(v), T, X(v), T + h, '#ddd', 0.7) + txt(X(v), T + h + 16, fmt(v), size=11)
    o += rect(L, T, w, h, 'none', '#000', 1)
    for ln in (lines or []):
        pts = ' '.join(f'{X(a):.1f},{Y(b):.1f}' for a, b in ln['pts'])
        o += f'<polyline points="{pts}" fill="none" stroke="#000" stroke-width="{ln.get("w", 1.3)}" stroke-dasharray="{ln.get("dash", "")}"/>'
    for (x, y, label, mk, dx, dy) in points:
        o += marker(mk, X(x), Y(y), 3.6)
        if label:
            o += lbl(X(x) + dx, Y(y) + dy, label, 13)
    o += txt(L + w / 2, T + h + 36, xlabel, size=12)
    o += txt(16, T + h / 2, ylabel, size=12, rotate=-90)
    return o + '</svg>'


def climograph(temp, prec, title='', width=300, height=250, tmin=-30, tmax=30, pmax=300, tstep=10, L=40, R=40, T=30, B=30):
    w, h = width - L - R, height - T - B
    xm = lambda i: L + (i + 0.5) * w / 12
    yt = lambda v: T + h - (v - tmin) / (tmax - tmin) * h
    yp = lambda v: T + h - v / pmax * h
    o = svg_open(width, height)
    if title:
        o += txt(width / 2, 19, title, size=16, bold=True)
    n = round((tmax - tmin) / tstep)
    for k in range(n + 1):
        v = tmin + k * tstep
        o += line(L, yt(v), L + w, yt(v), '#ccc', 0.6)
        o += txt(L - 4, yt(v) + 4, fmt(v), size=10, anchor='end')
        o += txt(L + w + 4, yt(v) + 4, fmt(pmax * k / n), size=10, anchor='start')
    o += txt(L - 4, T - 6, '（℃）', size=9, anchor='end') + txt(L + w + 2, T - 6, '（mm）', size=9, anchor='start')
    bw = w / 12 * 0.62
    for i, p in enumerate(prec):
        o += rect(xm(i) - bw / 2, yp(min(p, pmax)), bw, T + h - yp(min(p, pmax)), '#aaa', '#000', 0.6)
    o += f'<polyline points="{" ".join(f"{xm(i):.1f},{yt(t):.1f}" for i, t in enumerate(temp))}" fill="none" stroke="#000" stroke-width="1.8"/>'
    for i, t in enumerate(temp):
        o += marker('ci', xm(i), yt(t), 2.3)
    o += rect(L, T, w, h, 'none', '#000', 1)
    for i in range(12):
        o += txt(xm(i), T + h + 13, i + 1, size=9)
    o += txt(L + w, T + h + 25, '（月）', size=9, anchor='end')
    return o + '</svg>'


def pyramid(male, female, title, width=250, height=280, vmax=6, step=2, ages_label=('0', '20', '40', '60', '80')):
    """male/female: 0-4 歳から 5 歳刻み、最後は「80歳以上」などの値（割合 %）"""
    n = len(male)
    T, B, mid, gap = 28, 34, width / 2, 18
    bh = (height - T - B) / n
    sc = (mid - gap / 2 - 8) / vmax
    o = svg_open(width, height)
    o += txt(mid, 18, title, size=15, bold=True)
    o += txt(mid - gap / 2 - 4, T + 10, '男', size=10, anchor='end') + txt(mid + gap / 2 + 4, T + 10, '女', size=10, anchor='start')
    for i in range(n):
        y = height - B - (i + 1) * bh
        o += rect(mid - gap / 2 - male[i] * sc, y, male[i] * sc, bh - 0.6, '#444', 'none', 0)
        o += rect(mid + gap / 2, y, female[i] * sc, bh - 0.6, '#999', 'none', 0)
        if i % 4 == 0:
            o += txt(mid, y + bh - 1, i * 5, size=8)
    yb = height - B
    o += line(6, yb, width - 6, yb, '#000', 0.8)
    for v in range(0, vmax + 1, step):
        for d in (-1, 1):
            x = mid + d * (gap / 2 + v * sc)
            o += line(x, yb, x, yb + 4) + txt(x, yb + 14, v, size=9)
    o += txt(mid, height - 4, '（%）', size=9)
    return o + '</svg>'


# ---------------- 世界地図（node で figs.mjs を呼ぶ） ----------------
def world_maps(specs):
    """specs = [figs.map の引数(dict)]。SVG 文字列のリストを返す。"""
    p = subprocess.run(['node', os.path.join(HERE, 'm1718_maps.mjs')], input=json.dumps(specs), capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(p.stderr)
    return json.loads(p.stdout)


def ints100(vals):
    """合計100の整数に丸める（最大剰余法）"""
    s = sum(vals)
    raw = [v / s * 100 for v in vals]
    fl = [math.floor(x) for x in raw]
    rest = 100 - sum(fl)
    for _, i in sorted(((x - math.floor(x), i) for i, x in enumerate(raw)), reverse=True)[:rest]:
        fl[i] += 1
    return fl


def head(dai, title, pts, start, n, minutes, mock):
    return (f'<h1>第{dai}問　{title}（配点 {pts}）</h1>\n'
            f'<p class="meta">解答番号 {start} 〜 {start + n - 1} ／ 目標 {minutes}分 ／ 通し演習{mock}</p>\n')
