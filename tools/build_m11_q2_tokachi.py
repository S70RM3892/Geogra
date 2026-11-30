"""通し演習11 第2問（十勝平野の地域調査）の問題ページを作る。
先に build_m11_q2_tokachi_data.py（統計）と build_m11_q2_tokachi_maps.py（図）を実行しておくこと。
データ: tools/data/m11_q2_tokachi.json（市町村別農業産出額）、tools/data/m11_q2/（図と断面。市町村界は admin.json）、
        tools/data/m11_q2_dairy.json（畜産統計 乳用牛飼養戸数・頭数 北海道）
出力: practice/m11_q2_tokachi/index.html
"""
import os, io, json, base64
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'practice', 'm11_q2_tokachi')
os.makedirs(OUT, exist_ok=True)
FIG = os.path.join(HERE, 'data', 'm11_q2')
STYLE = open(os.path.join(HERE, 'page_style.html'), encoding='utf-8').read()
D = json.load(open(os.path.join(HERE, 'data', 'm11_q2_tokachi.json'), encoding='utf-8'))
DAIRY = json.load(open(os.path.join(HERE, 'data', 'm11_q2_dairy.json'), encoding='utf-8'))
PROF = json.load(open(os.path.join(FIG, 'profile.json'), encoding='utf-8'))
NUMS = '①②③④⑤⑥⑦⑧'
FONT = "font-family=\"'Hiragino Mincho ProN','Yu Mincho','IPAMincho',serif\""


def img(f, jpeg=False):
    if jpeg:  # 空中写真はJPEGにして埋め込む（ページを軽くするため）
        buf = io.BytesIO()
        Image.open(os.path.join(FIG, f)).convert('RGB').save(buf, 'JPEG', quality=85)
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
def share(town, k, y='y2024'):
    v = D[y][town]
    return v[k] / v['total'] * 100


ROWS1 = [('帯広市', '帯広市'), ('ア', '士幌町'), ('イ', '大樹町'), ('ウ', '更別村')]
t1 = '<table><tr><th></th><th>農業産出額<br>（億円）</th><th>耕種の割合<br>（%）</th><th>乳用牛の割合<br>（%）</th><th>肉用牛の割合<br>（%）</th></tr>'
for lab, town in ROWS1:
    v = D['y2024'][town]
    t1 += (f'<tr><th>{lab}</th><td>{v["total"] / 10:.0f}</td><td>{share(town, "kousaku"):.1f}</td>'
           f'<td>{share(town, "nyugyu"):.1f}</td><td>{share(town, "nikugyu"):.1f}</td></tr>')
t1 += '</table>'


# ── 問2 の断面図 ──
def profile_svg():
    p = PROF['profile']
    L_km = PROF['RS_km']
    w, h, L, R, T, B = 640, 250, 56, 20, 30, 44
    pw, ph = w - L - R, h - T - B
    y0, y1 = 100, 150
    sx = lambda i: L + i / (len(p) - 1) * pw
    sy = lambda v: T + ph - (v - y0) / (y1 - y0) * ph
    o = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><rect width="{w}" height="{h}" fill="#fff"/>'
    for v in range(y0, y1 + 1, 10):
        o += f'<line x1="{L}" y1="{sy(v)}" x2="{L + pw}" y2="{sy(v)}" stroke="{"#000" if v == y0 else "#bbb"}"/>'
        o += f'<text x="{L - 6}" y="{sy(v) + 4}" font-size="12" text-anchor="end" {FONT}>{v}</text>'
    o += f'<text x="{L - 6}" y="{T - 12}" font-size="12" text-anchor="end" {FONT}>(m)</text>'
    for km in range(0, int(L_km) + 1, 2):
        x = L + km / L_km * pw
        o += f'<line x1="{x}" y1="{T + ph}" x2="{x}" y2="{T + ph + 5}" stroke="#000"/><text x="{x}" y="{T + ph + 19}" font-size="12" text-anchor="middle" {FONT}>{km}</text>'
    o += f'<text x="{L + pw}" y="{T + ph + 36}" font-size="12" text-anchor="end" {FONT}>Rからの距離（km）</text>'
    pts = ' '.join(f'{sx(i):.1f},{sy(v):.1f}' for i, v in enumerate(p))
    o += f'<polygon points="{L},{sy(y0)} {pts} {L + pw},{sy(y0)}" fill="#bbb" stroke="#000" stroke-width="1.4"/>'
    o += f'<rect x="{L}" y="{T}" width="{pw}" height="{ph}" fill="none" stroke="#000"/>'
    o += f'<text x="{L + 4}" y="{T + 16}" font-size="15" font-weight="bold" {FONT}>R</text>'
    o += f'<text x="{L + pw - 4}" y="{T + 16}" font-size="15" font-weight="bold" text-anchor="end" {FONT}>S</text>'
    return o + '</svg>'


# ── 問4 の帯グラフ ──
CATS = [('nyugyu', '乳用牛', '#3a3a3a'), ('nikugyu', '肉用牛', '#6e6e6e'), ('veg', '野菜', '#ffffff'),
        ('imo', 'いも類', '#d6d6d6'), ('mame', '豆類', 'url(#dots)'), ('mugi', '麦類', '#efefef'),
        ('kogei', '工芸農作物', '#8c8c8c'), (None, 'その他', 'url(#hatch)')]


def tk_share(y):
    T = sum(v['total'] for v in D[y].values())
    out = []
    for k, nm, col in CATS[:-1]:
        out.append(round(sum(v[k] or 0 for v in D[y].values()) / T * 100, 1))
    out.append(round(100 - sum(out), 1))
    return T, out


def band_svg():
    w, h, L, R = 680, 250, 64, 16
    bw = w - L - R
    o = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><rect width="{w}" height="{h}" fill="#fff"/>'
    o += '<defs><pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="6" height="6" fill="#fff"/><line x1="0" y1="0" x2="0" y2="6" stroke="#000" stroke-width="1.2"/></pattern>'
    o += '<pattern id="dots" width="6" height="6" patternUnits="userSpaceOnUse"><rect width="6" height="6" fill="#e2e2e2"/><circle cx="3" cy="3" r="1.3" fill="#000"/></pattern></defs>'
    for row, y in enumerate(['y2014', 'y2024']):
        _, s = tk_share(y)
        top = 16 + row * 74
        o += f'<text x="{L - 8}" y="{top + 27}" font-size="14" text-anchor="end" {FONT}>{y[1:]}年</text>'
        x = L
        for (k, nm, col), v in zip(CATS, s):
            ww = v / 100 * bw
            o += f'<rect x="{x:.1f}" y="{top}" width="{ww:.1f}" height="40" fill="{col}" stroke="#000" stroke-width="1"/>'
            if ww > 26:
                dark = col in ('#3a3a3a', '#6e6e6e', '#8c8c8c')
                if col.startswith('url'):
                    o += f'<rect x="{x + ww / 2 - 15:.1f}" y="{top + 13}" width="30" height="16" fill="#fff"/>'
                o += f'<text x="{x + ww / 2:.1f}" y="{top + 25}" font-size="12" text-anchor="middle" fill="{"#fff" if dark else "#000"}" {FONT}>{v:.1f}</text>'
            else:
                o += f'<text x="{x + ww / 2:.1f}" y="{top + 54}" font-size="11" text-anchor="middle" {FONT}>{v:.1f}</text>'
            x += ww
    # 凡例
    ly = 178
    for i, (k, nm, col) in enumerate(CATS):
        cx = L + (i % 4) * 150
        cy = ly + (i // 4) * 28
        o += f'<rect x="{cx}" y="{cy}" width="22" height="16" fill="{col}" stroke="#000"/><text x="{cx + 30}" y="{cy + 13}" font-size="13" {FONT}>{nm}</text>'
    o += f'<text x="{w - R}" y="{ly - 10}" font-size="12" text-anchor="end" {FONT}>（単位：%）</text>'
    return o + '</svg>'


T14, S14 = tk_share('y2014')
T24, S24 = tk_share('y2024')
H14, H24 = DAIRY['2014'], DAIRY['2024']

P = f'''
<h1>第2問　十勝平野の地域調査（配点 12）</h1>
<p class="meta">解答番号 5 〜 8 ／ 目標 10分 ／ 通し演習11</p>
<p class="lead">北海道の高校に通うハルさんたちは、北海道東部に広がる十勝平野とその周辺で地域調査を行った。この地域調査に関する次の問い（問1〜4）に答えよ。</p>

<section>
<p><span class="q">問1</span>　ハルさんたちは、十勝地方の農業の地域差を調べるため、次の図1を作成し、図1中に示した市町村について、農業産出額とその内訳を下の表1にまとめた。図1の上の図は地形と市役所・町村役場の位置を、下の図は十勝地方の市町村別に、農業産出額に占める畜産の割合を示したものである。表1中のア〜ウは、図1中の芽室町、更別村、士幌町、大樹町のうちのいずれかであり、このうちの一つは表1に含まれない。ア〜ウに当てはまる市町村名の組合せとして最も適当なものを、下の①〜④のうちから一つ選べ。{mark(5)}</p>
<p class="figtitle">図1</p>{img('fig1_overview.png')}
<p class="src">陰影をつけて地形の起伏を表現している。◉は市役所・町村役場の位置。図中の黒い線は河川などの水部。<br>枠は問2の図2、問3の図4の範囲を示す。地理院タイル（標高タイル、標準地図）により作成。</p>
<div style="max-width:560px;margin:0 auto">{img('fig1b_share.png')}</div>
<p class="src">統計年次は2024年。太線は十勝地方（十勝総合振興局）の範囲、細線は市町村の境界。◉は市役所・町村役場の位置。<br>農林水産省「市町村別農業産出額（推計）」、総務省統計局の境界データ（e-Stat）、地理院地図Vectorにより作成。</p>
<p class="figtitle">表1</p>
{t1}
<p class="src">統計年次は2024年。割合は農業産出額に占める割合。耕種は米・麦類・豆類・いも類・野菜・工芸農作物などの合計で、<br>耕種以外はすべて畜産（乳用牛、肉用牛、豚、鶏など）である。農林水産省「市町村別農業産出額（推計）」により作成。</p>
{choices(['ア', 'イ', 'ウ'], [['士幌町', '大樹町', '士幌町', '大樹町'], ['大樹町', '士幌町', '大樹町', '士幌町'], ['芽室町', '芽室町', '更別村', '更別村']])}
</section>

<section>
<p><span class="q">問2</span>　ハルさんたちは、十勝平野の南西部を流れる札内川の流域の地形を調べた。次の図2は、この地域の標高を示したものであり、図3は、図2中の線R−Sに沿った地形の断面図である。図2・図3をもとにハルさんたちがまとめた下の文章中の空欄Ａ・Ｂに当てはまるものの組合せとして最も適当なものを、下の①〜④のうちから一つ選べ。{mark(6)}</p>
<p class="figtitle">図2</p>{img('fig2_fan.png')}
<p class="src">陰影をつけて地形の起伏を表現している。図中の黒い線は河川などの水部。（　）内の数値は地点の標高。<br>地理院タイル（標高タイル、標準地図）により作成。</p>
<p class="figtitle">図3</p>{profile_svg()}
<p class="src">高さを強調して表現している。地理院タイル（標高タイル）により作成。</p>
<div class="memo">
札内川は、日高山脈から十勝平野に流れ出て、北東へ向かって流れる。図2の地点Ｐから地点Ｑまでの間では、土地はほぼ一様に北東へ低くなっており、その平均の傾きは、水平距離1kmにつき約（　Ａ　）である。また、図3から、（　Ｂ　）と考えられる。
</div>
<p>Ａ　カ　6m　　キ　4m<br>
Ｂ　ｆ　札内川の西側には、川沿いの低い所との間に高さ10m余りの急な崖があり、崖の上の平坦な面は、かつて川が土砂を堆積させてつくった面が、その後の川の侵食によって一段高くなった段丘面である<br>
　　ｇ　札内川の東側には、川沿いの低い所との間に、西側の崖よりも高い高さ20m前後の急な崖があり、崖の上の平坦な面は、かつて川が土砂を堆積させてつくった面が、その後の川の侵食によって一段高くなった段丘面である</p>
{two2('Ａ', ['カ', 'キ'], 'Ｂ', ['ｆ', 'ｇ'])}
</section>

<section>
<p><span class="q">問3</span>　ハルさんたちは、帯広市の市街地の南西部について、1970年代後半と現在の空中写真を比べた。次の図4は、同じ範囲の1970年代後半と現在の空中写真、および現在の地図である。図4をみながらハルさんとユウさんが話し合った下の会話文中の下線部①〜④のうちから、<b>誤りを含むもの</b>を一つ選べ。{mark(7)}</p>
<p class="figtitle">図4</p>
{img('fig4_1970s.png', True)}{img('fig4_now.png', True)}{img('fig4_map.png')}
<p class="src">いずれも同じ範囲・同じ縮尺。地点Ｘ〜Ｚは、現在の写真と現在の地図にのみ示した。<br>国土地理院の空中写真（1974〜78年撮影）、地理院タイル（写真、標準地図）により作成。</p>
<div class="memo">
<b>ハル</b>：現在の写真の上部中央には飛行場があるね。その西側で競技場などの運動施設がみられる範囲は、①<u>1970年代後半には耕地として利用されていた</u>ことがわかるね。<br>
<b>ユウ</b>：地点Ｘを含む五角形の住宅団地は、②<u>1970年代後半の写真にすでにみられ、その後、団地の北東側にあった耕地も住宅地に変わった</u>ね。<br>
<b>ハル</b>：地点Ｙ付近は、1970年代後半の写真では樹林がみられないのに、現在は森林になっているね。<br>
<b>ユウ</b>：現在の地図では、地点Ｙのすぐ北に「帯広の森」と書かれているよ。帯広市では、1970年代から、市街地の外縁を緑地帯で囲む「帯広の森」の計画にもとづいて、市民の参加による植樹が続けられてきたんだって。地点Ｙ付近の森林は、③<u>この計画によって植えられた木が育ったもの</u>だよ。<br>
<b>ハル</b>：地点Ｚ付近にも、南北に細長くのびる森林があるね。この森林も、④<u>地点Ｙ付近と同じく、1970年代後半の写真では耕地だった所に、その後木が植えられて育ったもの</u>だね。
</div>
</section>

<section>
<p><span class="q">問4</span>　ハルさんたちは、十勝地方の農業の変化について、地元の農業協同組合の職員から話を聞いた。次の図5は、十勝地方の農業産出額の品目別の割合を2時点で示したものであり、表2は、北海道の乳用牛の飼養戸数と飼養頭数を示したものである。職員とハルさんたちの会話文中の空欄サ・シに当てはまるものの組合せとして最も適当なものを、下の①〜⑧のうちから一つ選べ。{mark(8)}</p>
<p class="figtitle">図5</p>{band_svg()}
<p class="src">十勝地方は十勝総合振興局の19市町村。工芸農作物の大部分はてんさい。四捨五入のため、合計が100%にならない場合がある。<br>農林水産省「市町村別農業産出額（推計）」により作成。</p>
<p class="figtitle">表2</p>
<table><tr><th></th><th>飼養戸数（戸）</th><th>飼養頭数（頭）</th></tr>
<tr><th>2014年</th><td>{H14["farms"]:,}</td><td>{H14["head"]:,}</td></tr>
<tr><th>2024年</th><td>{H24["farms"]:,}</td><td>{H24["head"]:,}</td></tr></table>
<p class="src">各年2月1日現在。2020年から集計方法が変更された。2019年について新旧両方の方法で集計した値の差は、<br>飼養戸数・飼養頭数とも0.5%未満である。農林水産省「畜産統計」により作成。</p>
<div class="memo">
<b>職員</b>：十勝地方の農業産出額は、2014年の約{round(T14 / 100) * 10:,}億円から、2024年には約{round(T24 / 100) * 10:,}億円に増えました。<br>
<b>ハル</b>：図5から計算すると、豆類の産出額は、2014年から2024年にかけて（　サ　）ことになりますね。<br>
<b>職員</b>：十勝地方では、乳用牛の産出額も増えています。表2は、北海道全体の乳用牛の飼養戸数と飼養頭数です。<br>
<b>ユウ</b>：表2をみると、北海道では、乳用牛の飼養戸数が約4分の3に減る一方で、（　シ　）ことがわかりますね。酪農の経営の規模が拡大したといえそうです。
</div>
<p>サ　カ　約2割減少した　　キ　ほとんど変わらなかった<br>
シ　ｆ　飼養頭数はわずかに増え、1戸当たりの飼養頭数は約1.4倍になった<br>
　　ｇ　飼養頭数はわずかに増え、1戸当たりの飼養頭数は約1.2倍になった<br>
　　ｈ　飼養頭数はわずかに減り、1戸当たりの飼養頭数は約1.4倍になった<br>
　　ｉ　飼養頭数はわずかに減り、1戸当たりの飼養頭数は約1.2倍になった</p>
{choices(['サ', 'シ'], [['カ'] * 4 + ['キ'] * 4, ['ｆ', 'ｇ', 'ｈ', 'ｉ'] * 2])}
</section>
<p class="src" style="margin-top:32px">出典：国土地理院（地理院タイル、空中写真）、農林水産省「市町村別農業産出額（推計）」「畜産統計」（e-Statにより2026年11月取得）。</p>'''

html = f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>通し演習11 第2問 十勝平野</title>
{STYLE}
<style>u{{text-decoration:none;border-bottom:1.5px solid #000}}</style>
</head><body><main>{P}</main></body></html>'''
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(html)
print('wrote', len(html) // 1024, 'KB')
print('tokachi total', T14, T24, 'shares14', S14, 'shares24', S24)
print('mame ratio', round(S24[4] * T24 / (S14[4] * T14), 3), 'mame ratio (rounded figures)', round(S24[4] * round(T24 / 100) * 10 / (S14[4] * round(T14 / 100) * 10), 3), 'dairy ratio', round(sum(v['nyugyu'] for v in D['y2024'].values()) / sum(v['nyugyu'] for v in D['y2014'].values()), 3))
print('slope m/km', round((PROF['P'] - PROF['Q']) / PROF['PQ_km'], 2))
print('head/farm', round(H14['head'] / H14['farms'], 1), round(H24['head'] / H24['farms'], 1),
      'ratio', round(H24['head'] / H24['farms'] / (H14['head'] / H14['farms']), 3), 'farms ratio', round(H24['farms'] / H14['farms'], 3))
