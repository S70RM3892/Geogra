"""通し演習23・24の大問ページを作るための共通の部品（build_m23_* / build_m24_* から読み込む）。
図は白黒のSVG文字列で作り、問題ページにインラインで埋め込む。
確認用PNG: python3 tools/m2324lib.py png <svgファイル> <pngファイル>（IPAGothicを先頭にして変換する）
"""
import os, sys, json, re, html

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
STYLE = open(os.path.join(HERE, 'page_style.html'), encoding='utf-8').read()
NUMS = '①②③④⑤⑥⑦⑧⑨'
FONT = "font-family=\"'Hiragino Mincho ProN','Yu Mincho','IPAMincho',serif\""
FILLS = ['#222', '#fff', '#999', 'url(#hatch)', '#ddd', 'url(#dots)']


def esc(s):
    return html.escape(str(s), quote=False)


def mark(n):
    return f'<span class="mark">{n}</span>'


def svg_open(w, h):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<rect width="{w}" height="{h}" fill="#fff"/>')


def defs():
    return ('<defs><pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            '<rect width="6" height="6" fill="#fff"/><line x1="0" y1="0" x2="0" y2="6" stroke="#000" stroke-width="1.6"/></pattern>'
            '<pattern id="dots" width="5" height="5" patternUnits="userSpaceOnUse"><rect width="5" height="5" fill="#fff"/>'
            '<circle cx="2.5" cy="2.5" r="1" fill="#000"/></pattern>'
            '<pattern id="hatch2" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)">'
            '<rect width="6" height="6" fill="#fff"/><line x1="0" y1="0" x2="0" y2="6" stroke="#000" stroke-width="1"/></pattern></defs>')


def txt(x, y, s, size=12, anchor='middle', bold=False, fill='#000', rotate=None):
    tr = f' transform="rotate({rotate} {x} {y})"' if rotate is not None else ''
    b = ' font-weight="bold"' if bold else ''
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" {FONT}{b} fill="{fill}"{tr}>{esc(s)}</text>'


def lbl(x, y, s, size=15):
    w = len(s) * size * 0.95 + 6
    return f'<rect x="{x - w / 2:.1f}" y="{y - size:.1f}" width="{w:.1f}" height="{size + 4}" fill="#fff" opacity="0.9"/>' + txt(x, y, s, size, bold=True)


def marker(kind, x, y, r=3.4):
    if kind == 'sq':
        return f'<rect x="{x - r:.1f}" y="{y - r:.1f}" width="{2 * r:.1f}" height="{2 * r:.1f}" fill="#000"/>'
    if kind == 'ci':
        return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#000"/>'
    if kind == 'tri':
        return f'<path d="M{x:.1f},{y - r - 1:.1f} L{x + r + 1:.1f},{y + r:.1f} L{x - r - 1:.1f},{y + r:.1f} z" fill="#fff" stroke="#000" stroke-width="1.2"/>'
    if kind == 'osq':
        return f'<rect x="{x - r:.1f}" y="{y - r:.1f}" width="{2 * r:.1f}" height="{2 * r:.1f}" fill="#fff" stroke="#000" stroke-width="1.2"/>'
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#fff" stroke="#000" stroke-width="1.2"/>'


def table(head, rows, cls=''):
    c = f' class="{cls}"' if cls else ''
    t = f'<table{c}><tr>' + ''.join(f'<th>{h}</th>' for h in head) + '</tr>'
    for r in rows:
        t += '<tr>' + ''.join((f'<th>{v}</th>' if i == 0 else f'<td>{v}</td>') for i, v in enumerate(r)) + '</tr>'
    return t + '</table>'


def choices(head, rows):
    t = '<table class="ch"><tr><th></th>' + ''.join(f'<th>{NUMS[i]}</th>' for i in range(len(rows[0]))) + '</tr>'
    for h, r in zip(head, rows):
        t += f'<tr><th>{h}</th>' + ''.join(f'<td>{v}</td>' for v in r) + '</tr>'
    return t + '</table>'


def vchoices(head, rows):
    return ('<table class="ch vch"><tr><th></th>' + ''.join(f'<th>{h}</th>' for h in head) + '</tr>'
            + ''.join(f'<tr><th>{NUMS[i]}</th>' + ''.join(f'<td>{v}</td>' for v in r) + '</tr>' for i, r in enumerate(rows)) + '</table>')


def opts(items):
    return '<ol class="opts">' + ''.join(f'<li>{NUMS[i]}　{s}</li>' for i, s in enumerate(items)) + '</ol>'


def perm3(a, b, c):
    return [[a, a, b, b, c, c], [b, c, a, c, a, b], [c, b, c, a, b, a]]


def perm_index(assign, labels=('ア', 'イ', 'ウ')):
    """perm3 の列で assign（行ごとの正しい記号）に一致する番号（1始まり）"""
    rows = perm3(*labels)
    for j in range(6):
        if all(rows[i][j] == assign[i] for i in range(3)):
            return j + 1
    raise ValueError(assign)


def axes(o, L, T, pw, ph, xs, ys, xlab=None, ylab=None, xfmt=str, yfmt=str, grid=True, size=11):
    """xs: [(値, 画素x)], ys: [(値, 画素y)]"""
    for v, y in ys:
        if grid:
            o += f'<line x1="{L}" y1="{y:.1f}" x2="{L + pw}" y2="{y:.1f}" stroke="#ccc" stroke-width="0.7"/>'
        o += txt(L - 5, y + 4, yfmt(v), size, 'end')
    for v, x in xs:
        o += f'<line x1="{x:.1f}" y1="{T + ph}" x2="{x:.1f}" y2="{T + ph + 4}" stroke="#000"/>' + txt(x, T + ph + 16, xfmt(v), size)
    o += f'<rect x="{L}" y="{T}" width="{pw}" height="{ph}" fill="none" stroke="#000"/>'
    if xlab:
        o += txt(L + pw, T + ph + 32, xlab, size, 'end')
    if ylab:
        o += txt(L - 4, T - 8, ylab, size, 'start')
    return o


def hythergraph(t, p, title='', w=260, h=250, tmin=-30, tmax=35, pmax=400, tstep=10, pstep=100, label_months=(1, 7), mk='ci'):
    """ハイサーグラフ（縦軸 気温、横軸 降水量。1月から12月を順に結び、12月から1月に戻す）"""
    L, R, T, B = 40, 12, 26 + (18 if title else 0), 40
    pw, ph = w - L - R, h - T - B
    X = lambda v: L + v / pmax * pw
    Y = lambda v: T + ph - (v - tmin) / (tmax - tmin) * ph
    o = svg_open(w, h)
    o = axes(o, L, T, pw, ph, [(v, X(v)) for v in range(0, pmax + 1, pstep)], [(v, Y(v)) for v in range(tmin, tmax + 1, tstep)],
             xlab='降水量（mm）', ylab='気温（℃）', size=10)
    pts = [(X(min(p[i], pmax)), Y(t[i])) for i in range(12)]
    o += f'<polygon points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in pts)}" fill="none" stroke="#000" stroke-width="1.4"/>'
    for i, (a, b) in enumerate(pts):
        o += marker(mk, a, b, 2.6)
        if i + 1 in label_months:
            o += txt(a + 9, b + 4, f'{i + 1}', 10, 'start')
    if title:
        o += txt(L + pw / 2, 16, title, 15, 'middle', bold=True)
    return o + '</svg>'


def climograph(t, p, title='', w=260, h=230, tmin=-20, tmax=40, pmax=400, tstep=10, pstep=100):
    """雨温図（棒＝降水量、折れ線＝気温）"""
    L, R, T, B = 36, 40, 26 + (18 if title else 0), 30
    pw, ph = w - L - R, h - T - B
    o = svg_open(w, h)
    bw = pw / 12
    Yt = lambda v: T + ph - (v - tmin) / (tmax - tmin) * ph
    Yp = lambda v: T + ph - v / pmax * ph
    for v in range(tmin, tmax + 1, tstep):
        o += f'<line x1="{L}" y1="{Yt(v):.1f}" x2="{L + pw}" y2="{Yt(v):.1f}" stroke="#ccc" stroke-width="0.6"/>' + txt(L - 4, Yt(v) + 4, v, 10, 'end')
    for v in range(0, pmax + 1, pstep):
        o += txt(L + pw + 4, Yp(v) + 4, v, 10, 'start')
    for i in range(12):
        pv = min(p[i], pmax)
        o += f'<rect x="{L + i * bw + 2:.1f}" y="{Yp(pv):.1f}" width="{bw - 4:.1f}" height="{T + ph - Yp(pv):.1f}" fill="#bbb" stroke="#000" stroke-width="0.5"/>'
        if i % 2 == 0:
            o += txt(L + (i + 0.5) * bw, T + ph + 14, i + 1, 10)
    pts = ' '.join(f'{L + (i + 0.5) * bw:.1f},{Yt(t[i]):.1f}' for i in range(12))
    o += f'<polyline points="{pts}" fill="none" stroke="#000" stroke-width="1.6"/>'
    for i in range(12):
        o += marker('ci', L + (i + 0.5) * bw, Yt(t[i]), 2.4)
    o += f'<rect x="{L}" y="{T}" width="{pw}" height="{ph}" fill="none" stroke="#000"/>'
    o += txt(L - 4, T - 8, '（℃）', 10, 'start') + txt(L + pw + 2, T - 8, '（mm）', 10, 'start') + txt(L + pw / 2, T + ph + 27, '（月）', 10)
    if title:
        o += txt(L + pw / 2, 16, title, 15, 'middle', bold=True)
    return o + '</svg>'


def line_chart(series, xs, ymin, ymax, ystep, w=600, h=320, xlab='（年）', ylab='', xticks=None, labels=None, log=False, yfmt=str):
    """series: [(名前, [(x, y)], dash, marker)]、labels: {名前: (x, y, dx, dy, 表示文字)}"""
    import math
    L, R, T, B = 58, 22, 26, 42
    pw, ph = w - L - R, h - T - B
    x0, x1 = xs
    X = lambda v: L + (v - x0) / (x1 - x0) * pw
    if log:
        Y = lambda v: T + ph - (math.log10(v) - math.log10(ymin)) / (math.log10(ymax) - math.log10(ymin)) * ph
        yt = []
        v = ymin
        while v <= ymax * 1.0001:
            yt.append(v)
            v *= 10
    else:
        Y = lambda v: T + ph - (v - ymin) / (ymax - ymin) * ph
        yt = []
        v = ymin
        while v <= ymax + 1e-9:
            yt.append(round(v, 6))
            v += ystep
    o = svg_open(w, h)
    o = axes(o, L, T, pw, ph, [(v, X(v)) for v in (xticks or [])], [(v, Y(v)) for v in yt], xlab=xlab, ylab=ylab, yfmt=yfmt)
    for name, pts, dash, mk in series:
        pp = [(X(a), Y(b)) for a, b in pts if b is not None]
        d = f' stroke-dasharray="{dash}"' if dash else ''
        o += f'<polyline points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in pp)}" fill="none" stroke="#000" stroke-width="1.6"{d}/>'
        if mk:
            for a, b in pp:
                o += marker(mk, a, b, 2.8)
    for name, (a, b, dx, dy, s) in (labels or {}).items():
        o += lbl(X(a) + dx, Y(b) + dy, s, 14)
    return o + '</svg>'


def hbars(rows, legend, w=640, rowh=24, L=80, fills=None, minlabel=4, title_w=None):
    """横の帯グラフ（割合）。rows: [(行の見出し, [値...])]（合計100）。"""
    fills = fills or FILLS
    R, T = 16, 40 + 22 * ((len(legend) - 1) // 3)
    pw = w - L - R
    h = T + len(rows) * (rowh + 10) + 30
    o = svg_open(w, h) + defs()
    for i, name in enumerate(legend):
        col, row = i % 3, i // 3
        x, y = 16 + col * 205, 10 + row * 22
        o += f'<rect x="{x}" y="{y}" width="22" height="14" fill="{fills[i]}" stroke="#000" stroke-width="0.8"/>' + txt(x + 28, y + 12, name, 12, 'start')
    y = T
    for head, vals in rows:
        o += txt(L - 8, y + rowh / 2 + 5, head, 13, 'end', bold=len(head) <= 2)
        x = L
        for i, v in enumerate(vals):
            bw = v / 100 * pw
            o += f'<rect x="{x:.1f}" y="{y}" width="{bw:.1f}" height="{rowh}" fill="{fills[i]}" stroke="#000" stroke-width="0.8"/>'
            if v >= minlabel:
                dark = fills[i] in ('#222', '#555')
                if fills[i].startswith('url'):
                    o += f'<rect x="{x + bw / 2 - 10:.1f}" y="{y + rowh / 2 - 8}" width="20" height="15" fill="#fff"/>'
                o += txt(x + bw / 2, y + rowh / 2 + 4, f'{v:.0f}', 11, fill='#fff' if dark else '#000')
            x += bw
        y += rowh + 10
    for v in range(0, 101, 20):
        xx = L + v / 100 * pw
        o += f'<line x1="{xx:.1f}" y1="{y - 6}" x2="{xx:.1f}" y2="{y - 2}" stroke="#000"/>' + txt(xx, y + 10, v, 10)
    o += txt(L + pw, y + 24, '（%）', 10, 'end')
    return o + '</svg>'


def pct_round(vals):
    """合計100の整数にそろえる（最大剰余法）"""
    s = sum(vals)
    raw = [v / s * 100 for v in vals]
    fl = [int(x) for x in raw]
    rest = 100 - sum(fl)
    for _, i in sorted([(raw[i] - fl[i], i) for i in range(len(raw))], reverse=True)[:rest]:
        fl[i] += 1
    return fl


def page(title, body, extra_style=''):
    return (f'<!doctype html>\n<html lang="ja"><head><meta charset="utf-8">\n'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">\n<title>{title}</title>\n{STYLE}\n'
            f'<style>u{{text-decoration:none;border-bottom:1.5px solid #000}}table.vch td{{text-align:left;padding:2px 12px}}{extra_style}</style>\n'
            f'</head><body><main>{body}</main></body></html>')


def write_daimon(folder, title_html, body, key, page_title):
    out = os.path.join(ROOT, 'practice', folder)
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(page(page_title, body))
    json.dump(key, open(os.path.join(out, 'key.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    # 確認用: 各SVGをPNGにする（IPAGothicを先頭に）
    chk = os.path.join('/tmp', 'm2324chk', folder)
    os.makedirs(chk, exist_ok=True)
    for i, s in enumerate(re.findall(r'<svg.*?</svg>', body, flags=re.S)):
        open(os.path.join(chk, f'fig{i:02d}.svg'), 'w').write(s)
    print('wrote', folder, len(body) // 1024, 'KB', key)


def png(svg_path, png_path):
    import cairosvg
    s = open(svg_path, encoding='utf-8').read().replace("font-family=\"'Hiragino", "font-family=\"'IPAGothic','Hiragino")
    s = s.replace('font-family="\'Hiragino', 'font-family="\'IPAGothic\',\'Hiragino')
    cairosvg.svg2png(bytestring=s.encode('utf-8'), write_to=png_path, scale=1.0)


def contact(folder, cols=2, scale=1.0):
    """確認用: その大問のSVGをすべて縦に並べた1枚のPNGを作る"""
    import cairosvg, glob
    from PIL import Image
    import io
    chk = os.path.join('/tmp', 'm2324chk', folder)
    ims = []
    for f in sorted(glob.glob(os.path.join(chk, 'fig*.svg'))):
        s = open(f, encoding='utf-8').read().replace("'Hiragino Mincho ProN'", "'IPAGothic','Hiragino Mincho ProN'")
        ims.append(Image.open(io.BytesIO(cairosvg.svg2png(bytestring=s.encode('utf-8'), scale=scale))).convert('RGB'))
    out = []
    for k in range(0, len(ims), 6):
        part = ims[k:k + 6]
        rows = [part[i:i + cols] for i in range(0, len(part), cols)]
        W = max(sum(im.width for im in r) + 10 * len(r) for r in rows)
        H = sum(max(im.height for im in r) + 10 for r in rows)
        sheet = Image.new('RGB', (W, H), 'white')
        y = 0
        for r in rows:
            x = 0
            for im in r:
                sheet.paste(im, (x, y))
                x += im.width + 10
            y += max(im.height for im in r) + 10
        p = os.path.join(chk, f'sheet{k // 6}.png')
        sheet.save(p)
        out.append(p)
    print('\n'.join(out))


if __name__ == '__main__':
    if sys.argv[1] == 'png':
        png(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == 'contact':
        contact(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 2)


def mapsvg(spec, idsuffix=''):
    """m2324_map.mjs で地図のSVGを作る（clipPath・patternのidは呼び出しごとに変える）"""
    import subprocess
    s = subprocess.run(['node', os.path.join(HERE, 'm2324_map.mjs'), json.dumps(spec)], capture_output=True, text=True, check=True).stdout
    mapsvg.n = getattr(mapsvg, 'n', 0) + 1
    k = f'{mapsvg.n}{idsuffix}'
    return s.replace('id="mclip"', f'id="mclip{k}"').replace('url(#mclip)', f'url(#mclip{k})').replace('id="mhatch"', f'id="mhatch{k}"').replace('url(#mhatch)', f'url(#mhatch{k})')


# ---- 都道府県のタイル地図（各都道府県を同じ大きさの正方形で表した模式的な地図） ----
PREF_TILES = {
    '北海道': (0, 12), '青森県': (2, 12), '秋田県': (3, 11), '岩手県': (3, 12), '山形県': (4, 11), '宮城県': (4, 12),
    '福井県': (5, 7), '石川県': (5, 8), '富山県': (5, 9), '新潟県': (5, 10), '福島県': (5, 11),
    '山口県': (6, 1), '島根県': (6, 2), '鳥取県': (6, 3), '兵庫県': (6, 4), '京都府': (6, 5), '滋賀県': (6, 6), '岐阜県': (6, 7),
    '長野県': (6, 8), '群馬県': (6, 9), '栃木県': (6, 10), '茨城県': (6, 11),
    '佐賀県': (7, 0), '福岡県': (7, 1), '広島県': (7, 2), '岡山県': (7, 3), '大阪府': (7, 4), '奈良県': (7, 5), '三重県': (7, 6),
    '愛知県': (7, 7), '山梨県': (7, 8), '埼玉県': (7, 9), '東京都': (7, 10), '千葉県': (7, 11),
    '長崎県': (8, 0), '熊本県': (8, 1), '大分県': (8, 2), '愛媛県': (8, 3), '香川県': (8, 4), '和歌山県': (8, 5),
    '静岡県': (8, 8), '神奈川県': (8, 10),
    '鹿児島県': (9, 1), '宮崎県': (9, 2), '高知県': (9, 3), '徳島県': (9, 4), '沖縄県': (10, 0),
}


def tilemap(cls, legend, fills=None, size=34, marks=None, show_names=False):
    """cls: {都道府県名: 階級番号(0..)}、legend: 階級の説明、marks: {都道府県名: 記号}"""
    fills = fills or ['#222', '#888', 'url(#hatch)', '#fff']
    w, h = 13 * size + 20, 11 * size + 40 + 22 * len(legend)
    o = svg_open(w, h) + defs()
    for p, (r, c) in PREF_TILES.items():
        x, y = 10 + c * size, 10 + r * size
        f = fills[cls[p]]
        o += f'<rect x="{x}" y="{y}" width="{size - 2}" height="{size - 2}" fill="{f}" stroke="#000" stroke-width="0.8"/>'
        if marks and p in marks:
            o += f'<rect x="{x + size / 2 - 10:.1f}" y="{y + size / 2 - 10:.1f}" width="18" height="18" fill="#fff" stroke="#000" stroke-width="0.6"/>' + txt(x + size / 2 - 1, y + size / 2 + 4, marks[p], 13, bold=True)
        elif show_names:
            o += txt(x + size / 2 - 1, y + size / 2 + 4, p[:2] if p != '北海道' else '北海', 10, fill='#fff' if f in ('#222',) else '#000')
    y0 = 10 + 11 * size + 10
    for i, s in enumerate(legend):
        o += f'<rect x="10" y="{y0 + i * 22}" width="22" height="15" fill="{fills[i]}" stroke="#000" stroke-width="0.8"/>' + txt(40, y0 + i * 22 + 12, s, 12, 'start')
    return o + '</svg>'
