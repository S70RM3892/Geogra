"""演習14 第6問　中央アジアの地誌（大問1つ、解答番号26〜30）を組み立てる。
データ:
  tools/data/m14_q6_centralasia_ghcn.json  NOAA GHCN-Daily の月平均気温・月降水量（tools/build_m14_q6_centralasia_ghcn.py）
  tools/data/m14_q6_centralasia_dem.json   AWS Terrain Tiles の断面と地点の標高（tools/build_m14_q6_centralasia_dem.py）
  tools/data/m14_q6/map_z6.npz  図1の標高の格子と湖の範囲（同上）
  tools/data/m14_q6_centralasia_facts.json  アラル海の湖面の標高、各国の人口・個人送金受取額（ウェブで照合した値と出典）
図はすべて PIL で PNG に描き、base64 で埋め込む（このセッションでは tools/node_modules が無く figs.mjs を使えないため）。
使い方: python3 tools/build_m14_q6_centralasia.py
出力: practice/m14_q6_centralasia/index.html, key.json（kaisetsu.md は手で書く）
"""
import base64, io, json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gsi_tiles as g  # noqa: E402  読むだけ（to_px）
from compress_images import compress_text  # noqa: E402

ROOT = os.path.join(HERE, '..')
OUT = os.path.join(ROOT, 'practice', 'm14_q6_centralasia')
os.makedirs(OUT, exist_ok=True)
STYLE = open(os.path.join(HERE, 'page_style.html'), encoding='utf-8').read()
GH = json.load(open(os.path.join(HERE, 'data', 'm14_q6_centralasia_ghcn.json'), encoding='utf-8'))['stations']
DEM = json.load(open(os.path.join(HERE, 'data', 'm14_q6_centralasia_dem.json'), encoding='utf-8'))
FACTS = json.load(open(os.path.join(HERE, 'data', 'm14_q6_centralasia_facts.json'), encoding='utf-8'))
_Z = np.load(os.path.join(HERE, 'data', 'm14_q6', 'map_z6.npz'))
H = _Z['elev'].astype(np.float32)
LAKES = _Z['lakes']

FONT = '/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf'
SS = 2  # 描くときの倍率（縮小して滑らかにする）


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


# ---------------------------------------------------------------- 図1 地図
MW, MN, MZ = DEM['map']['w'], DEM['map']['n'], DEM['map']['zoom']
BINS = [0, 200, 500, 1000, 2000, 3000]
GRAY = [255, 236, 214, 188, 152, 112, 72]   # 0m未満は白地に点、湖は白（輪郭線）


def fig1():
    h = H
    TW = 760 * SS                      # 描く画像の幅（縮小前）
    K = TW / h.shape[1]                # 標高の格子1画素あたりの描画の画素数
    idx = np.digitize(h, BINS)
    a = np.zeros(h.shape, np.uint8)
    for i, c in enumerate(GRAY):
        a[idx == i] = c
    lake = LAKES > 0
    a[lake] = 255
    img = Image.fromarray(a, 'L').resize((TW, int(h.shape[0] * K)), Image.NEAREST)
    big_lake = np.array(Image.fromarray(lake.astype(np.uint8) * 255).resize(img.size, Image.NEAREST)) > 0
    big_below = np.array(Image.fromarray(((idx == 0) & ~lake).astype(np.uint8) * 255).resize(img.size, Image.NEAREST)) > 0
    A = np.array(img)
    yy, xx = np.mgrid[0:A.shape[0], 0:A.shape[1]]
    A[big_below & (yy % (5 * SS) < SS) & (xx % (5 * SS) < SS)] = 60   # 0m未満の陸地: 点
    edge = big_lake & ~(np.roll(big_lake, SS, 0) & np.roll(big_lake, -SS, 0) & np.roll(big_lake, SS, 1) & np.roll(big_lake, -SS, 1))
    A[edge] = 0
    img = Image.fromarray(A, 'L').convert('RGB')
    d = ImageDraw.Draw(img)

    def P(lon, lat):
        x, y = g.to_px(lon, lat, MZ, MW, MN)
        return x * K, y * K

    # 経緯線の目盛り
    W_, H_ = img.size
    for lon in (50, 60, 70, 80):
        x, _ = P(lon, MN)
        d.line((x, 0, x, 8 * SS), fill='black', width=SS)
        d.line((x, H_ - 8 * SS, x, H_), fill='black', width=SS)
        label(d, (x, H_ - 16 * SS), f'{lon}°E', 12, box=True)
    for lat in (35, 40, 45):
        _, y = P(MW, lat)
        d.line((0, y, 8 * SS, y), fill='black', width=SS)
        d.line((W_ - 8 * SS, y, W_, y), fill='black', width=SS)
        label(d, (W_ - 12 * SS, y - 10 * SS), f'{lat}°N', 12, anchor='rm')
    # 線ア〜エ（東経55〜80度の緯線）
    for lat, k in ((45.5, 'ウ'), (42.5, 'イ'), (39.5, 'ア'), (37.0, 'エ')):
        x0, y = P(55.0, lat)
        x1, _ = P(80.0, lat)
        d.line((x0, y, x1, y), fill='black', width=3 * SS)
        for x in (x0, x1):
            d.line((x, y - 6 * SS, x, y + 6 * SS), fill='black', width=3 * SS)
        label(d, (x0 - 14 * SS, y), k, 17)
    # 地点Ａ〜Ｄ
    for k, off in (('A', (0, -18)), ('B', (-17, -12)), ('C', (16, 16)), ('D', (-17, -12))):
        s = DEM['stations'][k]
        x, y = P(s['lon'], s['lat'])
        r = 6 * SS
        d.ellipse((x - r, y - r, x + r, y + r), fill='white', outline='black', width=2 * SS)
        d.ellipse((x - 2 * SS, y - 2 * SS, x + 2 * SS, y + 2 * SS), fill='black')
        label(d, (x + off[0] * SS, y + off[1] * SS), {'A': 'Ａ', 'B': 'Ｂ', 'C': 'Ｃ', 'D': 'Ｄ'}[k], 17)
    # 湖の名前
    label(d, P(50.6, 42.3), 'カスピ海', 13)
    label(d, P(60.4, 44.2), 'アラル海', 13)
    # 縮尺（北緯42度付近）
    km = 500
    dlon = km / (111.32 * np.cos(np.radians(42)))
    x0, y0 = P(49.0, 35.0)
    x1, _ = P(49.0 + dlon, 35.0)
    d.rectangle((x0 - 6 * SS, y0 - 26 * SS, x1 + 30 * SS, y0 + 6 * SS), fill='white')
    d.line((x0, y0, x1, y0), fill='black', width=2 * SS)
    for x in (x0, x1):
        d.line((x, y0 - 5 * SS, x, y0), fill='black', width=2 * SS)
    label(d, ((x0 + x1) / 2, y0 - 14 * SS), '500km（北緯42度付近）', 11, box=False)
    # 凡例
    lg = Image.new('RGB', (W_, 46 * SS), 'white')
    ld = ImageDraw.Draw(lg)
    items = [('0m未満', None)] + [(t, c) for t, c in zip(['0〜200', '200〜500', '500〜1000', '1000〜2000', '2000〜3000', '3000m以上'], GRAY[1:])] + [('湖', 'lake')]
    x = 10 * SS
    for t, c in items:
        box = (x, 12 * SS, x + 22 * SS, 30 * SS)
        if c is None:
            ld.rectangle(box, fill='white', outline='black', width=SS)
            for yy_ in range(box[1] + 3 * SS, box[3] - SS, 5 * SS):
                for xx_ in range(box[0] + 3 * SS, box[2] - SS, 5 * SS):
                    ld.rectangle((xx_, yy_, xx_ + SS - 1, yy_ + SS - 1), fill=(60, 60, 60))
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


# ---------------------------------------------------------------- 図2 断面
def fig2():
    p = DEM['profiles']
    lon = np.array(p['lon'])
    v = np.array(p['elev_m']['42.5'])
    W_, H_ = 720 * SS, 260 * SS
    L, R, T, B = 60 * SS, 20 * SS, 20 * SS, 40 * SS
    img = Image.new('RGB', (W_, H_), 'white')
    d = ImageDraw.Draw(img)
    ymax = 5000

    def X(lo):
        return L + (lo - 55.0) / 25.0 * (W_ - L - R)

    def Y(e):
        return H_ - B - e / ymax * (H_ - T - B)
    for e in range(0, ymax + 1, 1000):
        d.line((L, Y(e), W_ - R, Y(e)), fill=(200, 200, 200), width=SS)
        d.text((L - 8 * SS, Y(e)), f'{e:,}', font=font(12), fill='black', anchor='rm')
    poly = [(X(lon[0]), Y(0))] + [(X(a), Y(max(b, 0))) for a, b in zip(lon, v)] + [(X(lon[-1]), Y(0))]
    d.polygon(poly, fill=(170, 170, 170))
    d.line([(X(a), Y(max(b, 0))) for a, b in zip(lon, v)], fill='black', width=2 * SS)
    d.line((L, Y(0), W_ - R, Y(0)), fill='black', width=SS)
    d.line((L, T, L, H_ - B), fill='black', width=SS)
    d.text((L - 50 * SS, T - 14 * SS), '（m）', font=font(12), fill='black')
    label(d, (X(55.0) + 8 * SS, H_ - B + 18 * SS), '西端', 12, box=False, anchor='lm')
    label(d, (X(80.0) - 8 * SS, H_ - B + 18 * SS), '東端', 12, box=False, anchor='rm')
    return png(img, 720)


# ---------------------------------------------------------------- 雨温図
def climograph(st, title, w=230):
    T = GH[st]['TAVG']
    Pp = GH[st]['PRCP']
    W_, H_ = w * SS, 250 * SS
    L, R, Tp, B = 38 * SS, 38 * SS, 34 * SS, 30 * SS
    img = Image.new('RGB', (W_, H_), 'white')
    d = ImageDraw.Draw(img)
    tmin, tmax, pmax = -10, 35, 135
    ph = H_ - Tp - B

    def YT(t):
        return Tp + (tmax - t) / (tmax - tmin) * ph

    def YP(p):
        return Tp + (pmax - p) / pmax * ph
    cw = (W_ - L - R) / 12
    for t in range(-10, 36, 5):
        d.line((L, YT(t), W_ - R, YT(t)), fill=(215, 215, 215), width=SS)
        d.text((L - 4 * SS, YT(t)), str(t), font=font(10), fill='black', anchor='rm')
    for p in range(0, 121, 30):
        d.text((W_ - R + 4 * SS, YP(p)), str(p), font=font(10), fill='black', anchor='lm')
    for i in range(12):
        x0 = L + i * cw + cw * 0.15
        d.rectangle((x0, YP(Pp[i]), x0 + cw * 0.7, YP(0)), fill=(150, 150, 150), outline='black', width=SS)
        if i in (0, 3, 6, 9):
            d.text((L + (i + 0.5) * cw, H_ - B + 4 * SS), str(i + 1), font=font(10), fill='black', anchor='mt')
    d.text((L + 11.5 * cw, H_ - B + 4 * SS), '12', font=font(10), fill='black', anchor='mt')
    d.text(((W_) / 2, H_ - 8 * SS), '（月）', font=font(10), fill='black', anchor='mm')
    pts = [(L + (i + 0.5) * cw, YT(T[i])) for i in range(12)]
    d.line(pts, fill='black', width=2 * SS)
    for x, y in pts:
        d.ellipse((x - 3 * SS, y - 3 * SS, x + 3 * SS, y + 3 * SS), fill='black')
    d.rectangle((L, Tp, W_ - R, H_ - B), outline='black', width=SS)
    d.text((L - 4 * SS, Tp - 6 * SS), '（℃）', font=font(10), fill='black', anchor='rb')
    d.text((W_ - R + 2 * SS, Tp - 6 * SS), '（mm）', font=font(10), fill='black', anchor='lb')
    d.text((W_ / 2, 12 * SS), title, font=font(15), fill='black', anchor='mm')
    return img


def fig3():
    ims = [climograph('カシュガル', 'ア'), climograph('タシケント', 'イ'), climograph('ヌクス', 'ウ')]
    W_ = sum(i.width for i in ims) + 20 * SS * 2
    full = Image.new('RGB', (W_, ims[0].height + 30 * SS), 'white')
    x = 0
    for im in ims:
        full.paste(im, (x, 0))
        x += im.width + 20 * SS
    d = ImageDraw.Draw(full)
    d.text((W_ / 2, ims[0].height + 14 * SS), '折れ線は月平均気温（左の目盛り）、棒は月降水量（右の目盛り）', font=font(11), fill='black', anchor='mm')
    return png(full, 730)


def fig4():
    im = climograph('アルマトイ', 'Ｄ', w=300)
    return png(im, 300)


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


AR = FACTS['aral_level_m']
CO = FACTS['countries']


def man(x):
    return f'{round(x / 10000):,}'


html = f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>演習14 第6問 中央アジアの地誌</title>
{STYLE}
<style>u{{text-decoration:none;border-bottom:1.5px solid #000}}</style>
</head><body><main>
<h1>第6問　中央アジアの地誌（配点 17）</h1>
<p class="meta">解答番号 26 〜 30 ／ 目標 10分 ／ 演習14</p>
<p class="lead">中央アジアとその周辺に関する次の問い（問1〜5）に答えよ。</p>

<section>
<p><span class="q">問1</span>　中央アジアには、海面より低い土地から標高7000mを超える山地まで、大きな高低差がある。次の図1は、中央アジアとその周辺を示したものであり、図2は、図1中の線ア〜エのいずれかに沿った地形の断面を示したものである。図2に該当する線を、後の①〜④のうちから一つ選べ。{mark(26)}</p>
<p class="figtitle">図1</p>
{fig1()}
<p class="src">線ア〜エは、いずれも東経55度から東経80度までの緯線に沿っている。湖の範囲は2000年ごろのもの。AWS Terrain Tilesにより作成。</p>
<p class="figtitle">図2</p>
{fig2()}
<p class="src">高さは強調して表現している。西端は東経55度、東端は東経80度。AWS Terrain Tilesにより作成。</p>
<ol class="opts"><li>①　ア</li><li>②　イ</li><li>③　ウ</li><li>④　エ</li></ol>
</section>

<section>
<p><span class="q">問2</span>　中央アジアの乾燥地域でも、地点によって気温や降水の季節は異なる。次の図3中のア〜ウは、図1中の地点Ａ〜Ｃのいずれかにおける月平均気温と月降水量を示したものである。Ａ〜Ｃとア〜ウとの正しい組合せを、後の①〜⑥のうちから一つ選べ。{mark(27)}</p>
<p class="figtitle">図3</p>
{fig3()}
<p class="src">気温は1991〜2020年の平均値。降水量は同じ期間のうち、各月の欠測が2日以下の年（地点によって16〜23年）の平均値。NOAA（アメリカ海洋大気庁）の資料により作成。</p>
{choices(['Ａ', 'Ｂ', 'Ｃ'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問3</span>　高校生のサキさんは、図1中の地点Ｄとその周辺の水について調べ、次の図4と会話文を用意した。会話文中の空欄Ｘ・Ｙに当てはまる文と語の組合せとして最も適当なものを、後の①〜④のうちから一つ選べ。{mark(28)}</p>
<p class="figtitle">図4</p>
{fig4()}
<p class="src">気温・降水量とも、1991〜2020年のうち欠測の少ない年（気温25〜26年、降水量14〜15年）の平均値。NOAAの資料により作成。</p>
<div class="memo">サキ：Ｄでは、降水量が最も多いのは4〜5月なのに、近くの山地から流れ出る川の水量が最も多くなるのは7月ごろなんだって。<br>
先生：中央アジアの大きな川では、年間の流量の大部分が山地の雪や氷河の融けた水によるという研究があります。Ｄの川の水量が7月ごろに最も多くなるのは、（　Ｘ　）からだと考えられますね。<br>
サキ：Ｄは山地のふもとにあります。山から流れ出た川が平地に出るところにできた（　Ｙ　）では、川の水や地下水を使いやすく、古くから都市や畑が開かれてきたそうです。</div>
<p>Ｘ　ａ　山地に積もった雪や氷河が、気温の上がる夏に融ける<br>
　　ｂ　夏に南から湿った季節風が吹き込み、山地で雨が増える</p>
<p>Ｙ　扇状地　　三角州</p>
{choices(['Ｘ', 'Ｙ'], [['ａ', 'ａ', 'ｂ', 'ｂ'], ['扇状地', '三角州', '扇状地', '三角州']])}
</section>

<section>
<p><span class="q">問4</span>　中央アジアのアラル海は、20世紀後半から急速に縮小した。次の表1は、アラル海の湖面の標高を示したものである。表1をもとに、アラル海の縮小について述べた下の文章中の下線部①〜④のうちから、<b>適当でないもの</b>を一つ選べ。{mark(29)}</p>
<p class="figtitle">表1</p>
<table><tr><th></th><th>1960年</th><th>2010年</th></tr>
<tr><th>大アラル海（南部）</th><td rowspan="2">{AR['1960']}m<br>（一つの湖）</td><td>{AR['2010_large']}m</td></tr>
<tr><th>小アラル海（北部）</th><td>{AR['2010_small']}m</td></tr></table>
<p class="src">湖の縮小によって、アラル海は北部の小アラル海と南部の大アラル海に分かれた。各種資料により作成。</p>
<div class="memo">アラル海に流れ込むアムダリア川とシルダリア川の流域では、①<u>ソ連の時代に、川の水を砂漠の灌漑に使って、綿花などの栽培が大規模に広げられた</u>。そのため湖に流れ込む水が減り、湖は縮小した。②<u>干上がった湖底からは、塩分を含んだ砂じんが風で運ばれるようになり、周辺の住民の健康や農業に被害が出ている</u>。表1をみると、③<u>1960年から2010年までの湖面の低下は、北部の小アラル海の方が南部の大アラル海より大きかった</u>。北部では、④<u>2005年に南部との間を仕切る堤防が完成し、その後は湖面が上昇した</u>。</div>
</section>

<section>
<p><span class="q">問5</span>　中央アジアの国々の中には、国外で働く人からの送金が経済の中で大きな役割をもつ国がある。次の表2中のア〜ウは、ウズベキスタン、カザフスタン、キルギスのいずれかについて、人口と、個人送金受取額の国内総生産（GDP）に対する割合を示したものである。国名とア〜ウとの正しい組合せを、後の①〜⑥のうちから一つ選べ。{mark(30)}</p>
<p class="figtitle">表2</p>
<table><tr><th></th><th>人口（万人）</th><th>個人送金受取額の<br>GDPに対する割合（%）</th></tr>
<tr><th>ア</th><td>{man(CO['KGZ']['pop'])}</td><td>{CO['KGZ']['remit_gdp']:.1f}</td></tr>
<tr><th>イ</th><td>{man(CO['UZB']['pop'])}</td><td>{CO['UZB']['remit_gdp']:.1f}</td></tr>
<tr><th>ウ</th><td>{man(CO['KAZ']['pop'])}</td><td>{CO['KAZ']['remit_gdp']:.1f}</td></tr>
<tr><th>日本（参考）</th><td>{man(CO['JPN']['pop'])}</td><td>{CO['JPN']['remit_gdp']:.1f}</td></tr></table>
<p class="src">人口は2026年の各国の公式の値（推計を含む）。個人送金受取額は、国外で働く人などから国内の家計に送られたお金で、2023年の値。World Bank資料などにより作成。</p>
{choices(['ウズベキスタン', 'カザフスタン', 'キルギス'], perm3('ア', 'イ', 'ウ'))}
</section>
</main></body></html>
'''
html = compress_text(html)
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(html)
key = {'title': '第6問　中央アジアの地誌', 'dai': 6, 'start': 26, 'keys': [2, 6, 1, 3, 4], 'points': [3, 4, 3, 4, 3], 'n': [4, 6, 4, 4, 6]}
json.dump(key, open(os.path.join(OUT, 'key.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('wrote', OUT, len(html) // 1024, 'KB')
