"""通し演習12 第2問（岡山県南部の地域調査：児島湾干拓地と倉敷・水島）の図と問題ページを作る。
先に build_m12_q2_okayama_data.py を実行して tools/data/m12_q2_okayama.json を作っておくこと。
図: 地理院タイル（標高 dem5a_png、写真 ort_old10・gazo1・seamlessphoto、標準地図 std）を使い、tools/data/m12_q2/ に保存する。
出力: practice/m12_q2_okayama/index.html
"""
import os, io, sys, json, math, base64
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gsi_tiles as g  # noqa: E402

OUT = os.path.join(HERE, '..', 'practice', 'm12_q2_okayama')
FIG = os.path.join(HERE, 'data', 'm12_q2')
os.makedirs(OUT, exist_ok=True)
os.makedirs(FIG, exist_ok=True)
STYLE = open(os.path.join(HERE, 'page_style.html'), encoding='utf-8').read()
D = json.load(open(os.path.join(HERE, 'data', 'm12_q2_okayama.json'), encoding='utf-8'))
NUMS = '①②③④⑤⑥⑦⑧'
FONTF = "font-family=\"'Hiragino Mincho ProN','Yu Mincho','IPAMincho',serif\""
FP = '/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf'
F = ImageFont.truetype(FP, 24)
FS = ImageFont.truetype(FP, 18)
FT = ImageFont.truetype(FP, 15)
WATER = (214, 226, 238)


# ───────── 描画の部品 ─────────
def label(d, x, y, t, f=FS, box=True):
    bb = d.textbbox((x, y), t, font=f)
    if box:
        d.rectangle((bb[0] - 4, bb[1] - 3, bb[2] + 4, bb[3] + 3), fill='white', outline='black', width=2)
    d.text((x, y), t, font=f, fill='black')


def scalebar(d, x, y, px, text):
    d.rectangle((x - 8, y - 28, x + px + 50, y + 12), fill='white')
    d.line((x, y, x + px, y), fill='black', width=4)
    for xx in (x, x + px):
        d.line((xx, y - 9, xx, y + 5), fill='black', width=3)
    d.text((x - 4, y - 27), '0', font=FS, fill='black')
    d.text((x + px - 14, y - 27), text, font=FS, fill='black')


def north(d, x, y):
    d.rectangle((x - 18, y - 6, x + 18, y + 54), fill='white', outline='black', width=2)
    d.polygon([(x, y), (x - 9, y + 26), (x + 9, y + 26)], fill='black')
    d.text((x - 6, y + 28), 'N', font=FS, fill='black')


def dot(d, x, y, r=7):
    d.ellipse((x - r, y - r, x + r, y + r), fill='white', outline='black', width=3)
    d.ellipse((x - 2, y - 2, x + 2, y + 2), fill='black')


def mpp_at(z, lat):
    return 156543.03 * math.cos(math.radians(lat)) / 2 ** z


def dem(z, w, s, e, n):
    a = np.array(g.mosaic('dem5a_png', z, w, s, e, n).convert('RGBA')).astype(np.int64)
    x = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
    h = np.where(x < 2 ** 23, x, x - 2 ** 24) * 0.01
    return np.where((x == 2 ** 23) | (a[..., 3] == 0), np.nan, h)


def water_mask(z, w, s, e, n, shape):
    """標準地図の水部の色（190,210,255 付近）を水面とみなす。"""
    m = np.array(g.mosaic('std', z, w, s, e, n).convert('RGB')).astype(int)
    wm = (abs(m[..., 0] - 190) < 16) & (abs(m[..., 1] - 210) < 16) & (m[..., 2] > 238)
    im = Image.fromarray((wm * 255).astype(np.uint8)).resize((shape[1], shape[0]), Image.BOX)
    return np.array(im) > 127


def classify(h, classes):
    img = np.full(h.shape + (3,), 255, np.uint8)
    for lo, hi, col, _ in classes:
        img[(h >= lo) & (h < hi)] = col
    return img


def legend(d, x, y, title, classes, w=170):
    d.rectangle((x, y, x + w, y + 32 + 26 * len(classes)), fill='white', outline='black', width=2)
    d.text((x + 8, y + 6), title, font=FS, fill='black')
    for i, (_, _, col, t) in enumerate(classes[::-1]):
        yy = y + 32 + i * 26
        d.rectangle((x + 8, yy, x + 38, yy + 20), fill=tuple(col), outline='black')
        if t == '5m以上':  # 山地・丘陵の斜線（地図と同じ）
            sw = np.full((19, 29, 3), 255, np.uint8)
            sy, sx = np.mgrid[0:19, 0:29]
            sw[((sx + sy) % 7) < 1] = (120, 120, 120)
            d._image.paste(Image.fromarray(sw), (x + 9, yy + 1))
        d.text((x + 46, yy + 1), t, font=FT, fill='black')


# ───────── 図1（問1）児島湾干拓地の標高 ─────────
W1, S1, E1, N1 = 133.845, 34.548, 133.985, 34.640
z1 = 15
CL1 = [(-99, -1, (40, 40, 40), '−1m未満'), (-1, 0, (105, 105, 105), '−1〜0m'), (0, 1, (165, 165, 165), '0〜1m'),
       (1, 2, (210, 210, 210), '1〜2m'), (2, 5, (238, 238, 238), '2〜5m'), (5, 9999, (255, 255, 255), '5m以上')]
h1 = dem(z1, W1, S1, E1, N1)
wat1 = np.isnan(h1) | water_mask(z1, W1, S1, E1, N1, h1.shape)
img = classify(np.where(wat1, np.nan, h1), CL1)
img[wat1] = WATER
im = Image.fromarray(img)
# 5m以上（山地・丘陵）にはハッチをかける（白と区別するため）
hill = (~wat1) & (h1 >= 5)
yy, xx = np.mgrid[0:h1.shape[0], 0:h1.shape[1]]
hatch = hill & (((xx + yy) % 14) < 2)
a = np.array(im)
a[hatch] = (120, 120, 120)
im = Image.fromarray(a)
sc1 = 760 / im.width
im = im.resize((760, int(im.height * sc1)), Image.LANCZOS)
d = ImageDraw.Draw(im)


def px1(lon, lat):
    x, y = g.to_px(lon, lat, z1, W1, N1)
    return x * sc1, y * sc1


for t, key in [('ア', 'q1_a'), ('イ', 'q1_i'), ('ウ', 'q1_u')]:
    p = D['points'][key]
    x, y = px1(p['lon'], p['lat'])
    dot(d, x, y)
    label(d, x + 11, y - 30, t, FS)
for t, (lon, lat) in [('児島湖', (133.938, 34.578)), ('児島湾', (133.962, 34.603))]:
    x, y = px1(lon, lat)
    d.text((x, y), t, font=FS, fill='black')
north(d, im.width - 34, 12)
scalebar(d, 22, im.height - 22, int(2000 / (mpp_at(z1, 34.59) / sc1)), '2km')
legend(d, im.width - 160, im.height - 200, '標高', CL1, w=148)
d.rectangle((0, 0, im.width - 1, im.height - 1), outline='black', width=2)
im.save(os.path.join(FIG, 'fig1_dem.png'))
print('fig1', im.size)

# ───────── 図2（問2）水島の新旧の空中写真と地図 ─────────
W2, S2, E2, N2 = 133.705, 34.499, 133.775, 34.552
z2 = 15
PTS2 = {'Ｗ': (133.7315, 34.5030), 'Ｘ': (133.7160, 34.5180), 'Ｙ': (133.7570, 34.5165), 'Ｚ': (133.7563, 34.5025)}


def smooth(a, k):
    """列方向の移動平均（端は端の値で延長）。"""
    p = np.pad(a, ((0, 0), (k // 2, k - 1 - k // 2)), mode='edge') if a.ndim == 2 else np.pad(a, (k // 2, k - 1 - k // 2), mode='edge')
    c = np.cumsum(p, axis=-1, dtype=float)
    c = np.concatenate([np.zeros(c.shape[:-1] + (1,)), c], axis=-1)
    return (c[..., k:] - c[..., :-k]) / k


def fix_seam(img):
    """1974〜78年の写真（gazo1）は、この範囲の南半分が色味の違う別の写真で、境目に橙色の段差が出る。
    境目の行を列ごとに求め（赤−青の差が最も大きく増える行）、境目より下の各色の平均・標準偏差を、
    境目のすぐ上の帯に合わせる。写っている地物は変えない（色の一次変換だけ）。"""
    m = np.array(img).astype(float)
    H, Wd = m.shape[:2]
    d = smooth(m[..., 0] - m[..., 2], 64)
    rows = np.arange(825, 875)
    jump = np.array([d[y + 3] - d[y - 3] for y in rows])
    seam = np.round(smooth(rows[jump.argmax(axis=0)].astype(float), 101)).astype(int)
    low = np.arange(H)[:, None] >= seam[None, :]
    for c in range(3):
        up = np.concatenate([m[seam[x] - 60:seam[x] - 6, x, c] for x in range(Wd)])
        dn = np.concatenate([m[seam[x] + 6:seam[x] + 60, x, c] for x in range(Wd)])
        a = up.std() / dn.std()
        ch = m[..., c]
        ch[low] = ch[low] * a + (up.mean() - a * dn.mean())
    return Image.fromarray(np.clip(m, 0, 255).astype(np.uint8))


for layer, name, title in [('ort_old10', 'fig2_1960s.png', '1960年代の写真'), ('gazo1', 'fig2_1970s.png', '1970年代後半の写真'),
                           ('seamlessphoto', 'fig2_now.png', '現在の写真'), ('std', 'fig2_map.png', '現在の地図')]:
    m = g.mosaic(layer, z2, W2, S2, E2, N2).convert('RGB')
    if layer == 'gazo1':
        m = fix_seam(m)
    sc2 = 760 / m.width
    m = m.resize((760, int(m.height * sc2)), Image.LANCZOS)
    if layer == 'std':
        m = ImageOps.autocontrast(ImageOps.grayscale(m), cutoff=1).convert('RGB')
    d = ImageDraw.Draw(m)
    label(d, 10, 10, title, FS)
    if layer in ('seamlessphoto', 'std'):  # 古い写真には地点の記号を付けない
        for t, (lon, lat) in PTS2.items():
            x, y = g.to_px(lon, lat, z2, W2, N2)
            x, y = x * sc2, y * sc2
            dot(d, x, y, 6)
            label(d, x + 9, y - 28, t, FS)
    scalebar(d, 24, m.height - 20, int(1000 / (mpp_at(z2, 34.525) / sc2)), '1km')
    north(d, m.width - 34, 10)
    d.rectangle((0, 0, m.width - 1, m.height - 1), outline='black', width=2)
    m.save(os.path.join(FIG, name))
print('fig2', m.size)

# ───────── 図3（問3）水島の標高 ─────────
CL3 = [(-99, 0, (40, 40, 40), '0m未満'), (0, 1, (110, 110, 110), '0〜1m'), (1, 2, (165, 165, 165), '1〜2m'),
       (2, 3, (205, 205, 205), '2〜3m'), (3, 5, (235, 235, 235), '3〜5m'), (5, 9999, (255, 255, 255), '5m以上')]
h3 = dem(z2, W2, S2, E2, N2)
wat3 = np.isnan(h3) | water_mask(z2, W2, S2, E2, N2, h3.shape)
img = classify(np.where(wat3, np.nan, h3), CL3)
img[wat3] = WATER
hill = (~wat3) & (h3 >= 5)
yy, xx = np.mgrid[0:h3.shape[0], 0:h3.shape[1]]
img[hill & (((xx + yy) % 14) < 2)] = (120, 120, 120)
im = Image.fromarray(img)
sc3 = 760 / im.width
im = im.resize((760, int(im.height * sc3)), Image.LANCZOS)
d = ImageDraw.Draw(im)
for t, key in [('Ｐ', 'q3_P'), ('Ｑ', 'q3_Q'), ('Ｒ', 'q3_R'), ('Ｓ', 'q3_S')]:
    p = D['points'][key]
    x, y = g.to_px(p['lon'], p['lat'], z2, W2, N2)
    x, y = x * sc3, y * sc3
    dot(d, x, y)
    label(d, x + 11, y - 30, t, FS)
north(d, im.width - 34, 12)
scalebar(d, 24, im.height - 20, int(1000 / (mpp_at(z2, 34.525) / sc3)), '1km')
legend(d, im.width - 150, im.height - 230, '標高', CL3, w=138)
d.rectangle((0, 0, im.width - 1, im.height - 1), outline='black', width=2)
im.save(os.path.join(FIG, 'fig3_dem.png'))
print('fig3', im.size)


# ───────── HTML の部品 ─────────
def img(f, jpeg=False):
    if jpeg:
        buf = io.BytesIO()
        Image.open(os.path.join(FIG, f)).convert('RGB').save(buf, 'JPEG', quality=82)
        b, mt = base64.b64encode(buf.getvalue()).decode(), 'jpeg'
    else:
        b, mt = base64.b64encode(open(os.path.join(FIG, f), 'rb').read()).decode(), 'png'
    return f'<img src="data:image/{mt};base64,{b}" style="max-width:100%;width:100%;display:block;margin:8px auto">'


def mark(n):
    return f'<span class="mark">{n}</span>'


def choices(head, rows):
    t = '<table class="ch"><tr><th></th>' + ''.join(f'<th>{NUMS[i]}</th>' for i in range(len(rows[0]))) + '</tr>'
    for h, r in zip(head, rows):
        t += f'<tr><th>{h}</th>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>'
    return t + '</table>'


def two2(h1, a, h2, b):
    return choices([h1, h2], [[a[0], a[0], a[1], a[1]], [b[0], b[1], b[0], b[1]]])


def perm3(a, b, c):
    return [[a, a, b, b, c, c], [b, c, a, c, a, b], [c, b, c, a, b, a]]


# ── 問1 の表 ──
def top(key, k):
    return D['points'][key][k][0][0]


ROWS1 = [('Ｘ', 'q1_i'), ('Ｙ', 'q1_u'), ('Ｚ', 'q1_a')]  # 正解: ア＝Ｚ、イ＝Ｘ、ウ＝Ｙ
t1 = ('<table><tr><th rowspan="2"></th><th colspan="2">洪水（想定最大規模）</th><th>津波</th></tr>'
      '<tr><th>浸水深</th><th>浸水継続時間</th><th>浸水深</th></tr>')
for lab, key in ROWS1:
    t1 += (f'<tr><th>{lab}</th><td>{top(key, "shin")}</td><td>{top(key, "kei")}</td>'
           f'<td>{"浸水しない" if top(key, "tsu") == "なし" else top(key, "tsu")}</td></tr>')
t1 += '</table>'

# ── 問4 の帯グラフ ──
IND = D['industry_kurashiki_2019']
TOT = IND['00']
CATS4 = [('16', '化学工業', '#ffffff'), ('31', '輸送用機械', '#d6d6d6'), ('22', 'ア', '#3a3a3a'), ('11', 'イ', 'url(#dots)'),
         ('17', 'ウ', '#8c8c8c'), (None, 'その他', 'url(#hatch)')]


def shares(col):
    out = [round(IND[c][col] / TOT[col] * 100, 1) for c, _, _ in CATS4[:-1]]
    return out + [round(100 - sum(out), 1)]


def band_svg():
    w, h, L, R = 700, 330, 124, 16
    bw = w - L - R
    o = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><rect width="{w}" height="{h}" fill="#fff"/>'
    o += '<defs><pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="6" height="6" fill="#fff"/><line x1="0" y1="0" x2="0" y2="6" stroke="#000" stroke-width="1.2"/></pattern>'
    o += '<pattern id="dots" width="6" height="6" patternUnits="userSpaceOnUse"><rect width="6" height="6" fill="#e2e2e2"/><circle cx="3" cy="3" r="1.3" fill="#000"/></pattern></defs>'
    for row, (col, nm) in enumerate([('emp', '従業者数'), ('ship', '製造品出荷額等'), ('va', '粗付加価値額')]):
        s = shares(col)
        top_ = 14 + row * 78
        o += f'<text x="{L - 8}" y="{top_ + 26}" font-size="14" text-anchor="end" {FONTF}>{nm}</text>'
        x = L
        for (c, lab, fill), v in zip(CATS4, s):
            ww = v / 100 * bw
            o += f'<rect x="{x:.1f}" y="{top_}" width="{ww:.1f}" height="40" fill="{fill}" stroke="#000" stroke-width="1"/>'
            dark = fill in ('#3a3a3a', '#8c8c8c')
            if ww > 30:
                if fill.startswith('url'):
                    o += f'<rect x="{x + ww / 2 - 16:.1f}" y="{top_ + 13}" width="32" height="16" fill="#fff"/>'
                o += f'<text x="{x + ww / 2:.1f}" y="{top_ + 25}" font-size="12" text-anchor="middle" fill="{"#fff" if dark else "#000"}" {FONTF}>{v:.1f}</text>'
            else:
                o += f'<text x="{x + ww / 2:.1f}" y="{top_ + 55}" font-size="11" text-anchor="middle" {FONTF}>{v:.1f}</text>'
            x += ww
    ly = 252
    for i, (c, lab, fill) in enumerate(CATS4):
        cx = L + (i % 3) * 180
        cy = ly + (i // 3) * 30
        o += f'<rect x="{cx}" y="{cy}" width="22" height="16" fill="{fill}" stroke="#000"/><text x="{cx + 30}" y="{cy + 13}" font-size="13" {FONTF}>{lab}</text>'
    o += f'<text x="{w - R}" y="{ly - 12}" font-size="12" text-anchor="end" {FONTF}>（単位：%）</text>'
    return o + '</svg>'


ship_oku = TOT['ship'] / 1e4  # 万円 → 億円
va_oku = TOT['va'] / 1e4

P = f'''
<h1>第2問　岡山県南部の地域調査（配点 12）</h1>
<p class="meta">解答番号 5 〜 8 ／ 目標 10分 ／ 通し演習12</p>
<p class="lead">岡山市の高校に通うミナトさんたちは、児島湾の干拓地と、倉敷市の水島地区を中心に、岡山県南部の地域調査を行った。この地域調査に関する次の問い（問1〜4）に答えよ。</p>

<section>
<p><span class="q">問1</span>　ミナトさんたちは、岡山市南部に広がる児島湾の干拓地について調べた。この地域の干拓は江戸時代に始まり、明治時代以降も続けられ、最後の工区は1963年に完成した。次の図1は、この地域の標高を示したものであり、下の表1は、図1中の地点ア〜ウについて、ハザードマップで想定されている浸水の程度を示したものである。表1中のＸ〜Ｚは、地点ア〜ウのいずれかである。ア〜ウとＸ〜Ｚとの組合せとして最も適当なものを、下の①〜⑥のうちから一つ選べ。{mark(5)}</p>
<p class="figtitle">図1</p>{img('fig1_dem.png')}
<p class="src">斜線は標高5m以上の山地・丘陵。河川・湖・海などの水面は、標高によらず同じ色で示した。<br>地理院タイル（標高タイル5mメッシュ、標準地図）により作成。</p>
<p class="figtitle">表1</p>
{t1}
<p class="src">洪水は、国・県が公表した想定最大規模の降雨による洪水浸水想定区域を重ねたもの。<br>浸水継続時間は、浸水深が0.5m以上の状態が続く時間。津波は、岡山県が公表した津波浸水想定による。<br>国土地理院「重ねるハザードマップ」により作成。</p>
{choices(['ア', 'イ', 'ウ'], perm3('Ｘ', 'Ｙ', 'Ｚ'))}
</section>

<section>
<p><span class="q">問2</span>　ミナトさんたちは、倉敷市の水島地区に移動し、臨海部の土地利用の変化を調べた。次の図2は、同じ範囲の1960年代、1970年代後半、現在の空中写真と、現在の地図である。図2をみながらミナトさんとアオイさんが話し合った下の会話文中の下線部①〜④のうちから、<b>誤りを含むもの</b>を一つ選べ。{mark(6)}</p>
<p class="figtitle">図2</p>
{img('fig2_1960s.png', True)}{img('fig2_1970s.png', True)}{img('fig2_now.png', True)}{img('fig2_map.png')}
<p class="src">いずれも同じ範囲・同じ縮尺。地点Ｗ〜Ｚは、現在の写真と現在の地図にのみ示した。<br>1960年代の写真は1961〜69年、1970年代後半の写真は1974〜78年に撮影された写真をつないだもので、<br>撮影年は場所によって異なる場合がある。会話文の下線部の正誤は、示した写真に写っているもので判断すること。<br>国土地理院の空中写真、地理院タイル（写真、標準地図）により作成。</p>
<div class="memo">
<b>ミナト</b>：現在の写真の西側にある製鉄所の中の地点Ｘ付近は、①<u>1960年代の写真では、周りを堤防で囲まれた土地になっているけれど、工場の建物はほとんどみられず、1970年代後半の写真では大きな工場の建物が並んでいる</u>ね。<br>
<b>アオイ</b>：中央の水路の東側にある地点Ｙ付近は、②<u>1960年代の写真では一面の耕地だけれど、1970年代後半の写真では、すでに工場や住宅などの建物で埋め尽くされていて、耕地はほとんどみられない</u>よ。<br>
<b>ミナト</b>：南東部の地点Ｚ付近は、③<u>1960年代の写真では、堤防で囲まれた中に水面や干潟が広がっていて、1970年代後半の写真では化学工場などが建ち並んでいる</u>ね。<br>
<b>アオイ</b>：水路の西側の地点Ｗ付近には、④<u>1960年代の写真ですでに円形のタンクが並んでいて、原油を船で受け入れる製油所が早い時期から操業していた</u>ことがわかるね。
</div>
</section>

<section>
<p><span class="q">問3</span>　ミナトさんたちは、水島地区の土地の高さと、その土地がいつ、どのように陸地や耕地になったかとの関係を調べた。次の図3は、問2の図2と同じ範囲の標高を示したものである。ミナトさんたちは、図3中の地点Ｐ〜Ｓの位置を図2の写真に移して見比べ、下の文カ〜クにまとめた。文カ〜クの正誤の組合せとして最も適当なものを、下の①〜⑧のうちから一つ選べ。{mark(7)}</p>
<p class="figtitle">図3</p>{img('fig3_dem.png')}
<p class="src">地点Ｐ〜Ｓは図3にのみ示した。斜線は標高5m以上の山地・丘陵。水面は、標高によらず同じ色で示した。<br>地理院タイル（標高タイル5mメッシュ、標準地図）により作成。</p>
<div class="memo">
カ　地点Ｐ〜Ｓのうち、1960年代の写真で耕地として利用されている地点は、いずれも現在の標高が1m未満である。<br>
キ　地点Ｐ〜Ｓのうち、1960年代の写真で海である地点や、建物がほとんどみられない造成地である地点は、いずれも、1960年代の写真で耕地として利用されている地点より、現在の標高が高い。<br>
ク　地点Ｐ〜Ｓのうち、現在の標高が最も低い地点は、1960年代の写真ではまだ海や干潟であり、その後に堤防で締め切って排水する干拓によって陸地になった。
</div>
{choices(['カ', 'キ', 'ク'], [['正', '正', '正', '正', '誤', '誤', '誤', '誤'], ['正', '正', '誤', '誤', '正', '正', '誤', '誤'], ['正', '誤', '正', '誤', '正', '誤', '正', '誤']])}
</section>

<section>
<p><span class="q">問4</span>　最後にミナトさんたちは、倉敷市の工業について市役所の職員から話を聞いた。次の図4は、倉敷市の製造業の従業者数、製造品出荷額等、粗付加価値額について、業種別の割合を示したものであり、図4中のア〜ウは、鉄鋼業、石油製品・石炭製品製造業、繊維工業のいずれかである。職員の説明を読み、ア〜ウと業種名との組合せとして最も適当なものを、下の①〜⑥のうちから一つ選べ。{mark(8)}</p>
<div class="memo">
<b>職員</b>：倉敷市は岡山県で最大の工業都市です。2019年の製造業の製造品出荷額等は約{round(ship_oku / 100) * 100:,}億円、粗付加価値額は約{round(va_oku / 100) * 100:,}億円でした。水島地区には製鉄所や石油化学コンビナートがあり、市の南東部の児島地区は、学生服やジーンズなどの衣料品の産地として知られています。
</div>
<p class="figtitle">図4</p>{band_svg()}
<p class="src">統計年次は2019年。従業者4人以上の事業所。輸送用機械は輸送用機械器具製造業。<br>製造品出荷額等には、揮発油税などの内国消費税の額を含む。粗付加価値額は、製造品出荷額等から、<br>原材料使用額等と内国消費税額などを差し引いたもの。四捨五入のため、合計が100%にならない場合がある。<br>経済産業省「工業統計調査」により作成。</p>
{choices(['鉄鋼業', '石油製品・石炭製品製造業', '繊維工業'], perm3('ア', 'イ', 'ウ'))}
</section>
<p class="src" style="margin-top:32px">出典：国土地理院（地理院タイル、空中写真、重ねるハザードマップ）、経済産業省「2020年工業統計調査」（e-Statにより2026年12月取得）。</p>'''

html = f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>通し演習12 第2問 岡山県南部</title>
{STYLE}
<style>u{{text-decoration:none;border-bottom:1.5px solid #000}}</style>
</head><body><main>{P}</main></body></html>'''
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(html)
print('wrote', len(html) // 1024, 'KB')
for col in ('emp', 'ship', 'va'):
    print(col, list(zip([c[1] for c in CATS4], shares(col))))
print('totals 億円', round(ship_oku), round(va_oku), 'emp', TOT['emp'])
for key in D['points']:
    print(key, D['points'][key])
