"""演習10 第2問（牧之原台地と大井川下流）の問題ページを作る。
先に build_m10_q2_makinohara_maps.py で図（PNG）を作っておくこと。
データ: tools/data/m10_q2.json（e-Stat の作物統計・市町村別農業産出額）
"""
import os, json, base64

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'practice', 'm10_q2_makinohara')
STYLE = open(os.path.join(HERE, 'page_style.html'), encoding='utf-8').read()
D = json.load(open(os.path.join(HERE, 'data', 'm10_q2.json'), encoding='utf-8'))
NUMS = '①②③④⑤⑥'
FONT = "font-family=\"'Hiragino Mincho ProN','Yu Mincho','IPAMincho',serif\""


def img(f, w='100%'):
    b = base64.b64encode(open(os.path.join(OUT, f), 'rb').read()).decode()
    return f'<img src="data:image/png;base64,{b}" style="max-width:{w};width:100%;display:block;margin:8px auto">'


def mark(n):
    return f'<span class="mark">{n}</span>'


def choices(head, rows):
    t = '<table class="ch"><tr><th></th>' + ''.join(f'<th>{NUMS[i]}</th>' for i in range(len(rows[0]))) + '</tr>'
    for h, r in zip(head, rows):
        t += f'<tr><th>{h}</th>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>'
    return t + '</table>'


def two2(h1, a, h2, b):
    return choices([h1, h2], [[a[0], a[0], a[1], a[1]], [b[0], b[1], b[0], b[1]]])


def three2(h1, a, h2, b):
    """6択（a は3つ、b は2つ）"""
    return choices([h1, h2], [[x for x in a for _ in range(2)], [b[0], b[1]] * 3])


# ── 問3 の模式図（舟形屋敷の平面図。方位は示さない） ──
def funagata():
    w, h = 420, 210
    o = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><rect width="{w}" height="{h}" fill="#fff"/>'
    # 外周の石積み・土手（とがった側を左に描く）
    o += '<path d="M40,105 L130,45 L330,45 Q370,45 370,105 Q370,165 330,165 L130,165 Z" fill="#e6e6e6" stroke="#000" stroke-width="7" stroke-linejoin="round"/>'
    o += '<path d="M40,105 L130,45 L330,45 Q370,45 370,105 Q370,165 330,165 L130,165 Z" fill="none" stroke="#fff" stroke-width="2" stroke-dasharray="4 5"/>'
    # 屋敷林と建物
    for cx, cy in [(120, 80), (110, 125), (150, 62), (150, 148), (190, 60), (190, 150)]:
        o += f'<circle cx="{cx}" cy="{cy}" r="11" fill="#fff" stroke="#000" stroke-width="1.5"/>'
    o += '<rect x="230" y="78" width="80" height="54" fill="#fff" stroke="#000" stroke-width="2"/>'
    o += f'<text x="270" y="111" font-size="14" text-anchor="middle" {FONT}>母屋</text>'
    o += f'<text x="40" y="30" font-size="13" {FONT}>とがった側</text><line x1="58" y1="36" x2="52" y2="92" stroke="#000" stroke-width="1.2"/>'
    o += f'<text x="250" y="198" font-size="13" {FONT}>石積みや土手で囲む</text><line x1="300" y1="186" x2="300" y2="168" stroke="#000" stroke-width="1.2"/>'
    o += f'<text x="80" y="198" font-size="13" {FONT}>○ 屋敷林</text>'
    return o + '</svg>'


# ── 問1 の地形断面図（図1中の線Ｔ—Ｕ。5m標高） ──
def profile():
    PR = D['profile_TU']
    pts = PR['points']
    Lm = PR['length_m']
    w, h, L, R, T, B = 620, 300, 58, 24, 22, 46
    pw, ph = w - L - R, h - T - B
    ymin, ymax = 0, 200
    sx = lambda d: L + d / Lm * pw
    sy = lambda v: T + ph - (v - ymin) / (ymax - ymin) * ph
    ve = (ph / (ymax - ymin)) / (pw / Lm)
    o = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><rect width="{w}" height="{h}" fill="#fff"/>'
    for v in range(ymin, ymax + 1, 50):
        o += f'<line x1="{L}" y1="{sy(v)}" x2="{L + pw}" y2="{sy(v)}" stroke="#bbb"/>'
        o += f'<text x="{L - 6}" y="{sy(v) + 4}" font-size="12" text-anchor="end" {FONT}>{v}</text>'
    o += f'<text x="{L - 6}" y="{T - 8}" font-size="12" text-anchor="end" {FONT}>(m)</text>'
    for dk in range(0, 4):
        o += f'<line x1="{sx(dk * 1000)}" y1="{T + ph}" x2="{sx(dk * 1000)}" y2="{T + ph + 5}" stroke="#000"/><text x="{sx(dk * 1000)}" y="{T + ph + 19}" font-size="12" text-anchor="middle" {FONT}>{dk}</text>'
    o += f'<text x="{L + pw}" y="{T + ph + 36}" font-size="12" text-anchor="end" {FONT}>Ｔからの距離（km）</text>'
    # 地面（塗り）
    ground = ' '.join(f'{sx(d_):.1f},{sy(v):.1f}' for d_, v, _ in pts)
    o += f'<polygon points="{sx(0)},{sy(0)} {ground} {sx(Lm):.1f},{sy(0)}" fill="#d9d9d9" stroke="none"/>'
    o += f'<polyline points="{ground}" fill="none" stroke="#000" stroke-width="1.6"/>'
    # ため池の水面
    wi = [i for i, p_ in enumerate(pts) if p_[2]]
    x0, x1, yw = sx(pts[wi[0]][0]), sx(pts[wi[-1]][0]), sy(pts[wi[0]][1])
    o += f'<line x1="{x0}" y1="{yw}" x2="{x1}" y2="{yw}" stroke="#000" stroke-width="4"/>'
    xm = (x0 + x1) / 2
    o += f'<line x1="{xm}" y1="{yw - 4}" x2="{xm}" y2="{sy(180)}" stroke="#000" stroke-width="1"/>'
    o += f'<text x="{xm}" y="{sy(180) - 4}" font-size="13" text-anchor="middle" {FONT}>ため池</text>'
    o += f'<text x="{sx(0) + 4}" y="{T + 14}" font-size="14" {FONT}>Ｔ</text><text x="{sx(Lm) - 4}" y="{T + 14}" font-size="14" text-anchor="end" {FONT}>Ｕ</text>'
    o += f'<rect x="{L}" y="{T}" width="{pw}" height="{ph}" fill="none" stroke="#000"/>'
    return o + '</svg>', ve


A16, A24 = D['agri2016']['牧之原市'], D['agri2024']['牧之原市']
tot16, tot24 = A16['total'] / 10, A24['total'] / 10           # 億円
sh16, sh24 = A16['kogei'] / A16['total'] * 100, A24['kogei'] / A24['total'] * 100
X, Y = D['tea']['静岡'], D['tea']['鹿児島']
pr = lambda S: S['2024']['pluck_area_ha'] / S['2024']['area_ha']           # 摘採延べ面積÷栽培面積
PSVG, VE = profile()

P = f'''
<h1>第2問　牧之原台地と大井川下流の地域調査（配点 12）</h1>
<p class="meta">解答番号 5 〜 8 ／ 目標 10分 ／ 演習10</p>
<p class="lead">静岡県の高校に通うミナミさんたちは、大井川の下流域と、その西側に広がる牧之原台地について地域調査を行った。この地域調査に関する次の問い（問1〜4）に答えよ。</p>

<section>
<p><span class="q">問1</span>　ミナミさんたちは、次の図1と図2をみながら牧之原台地の成り立ちと土地利用について調べ、下の資料1にまとめた。図2は、図1中の線Ｔ—Ｕに沿った地形の断面である。資料1中の空欄Ａには下の文ア〜ウのいずれか、空欄Ｂには下の文ｘ・ｙのいずれかが当てはまる。空欄Ａ・Ｂに当てはまるものの組合せとして最も適当なものを、下の①〜⑥のうちから一つ選べ。{mark(5)}</p>
<p class="figtitle">図1</p>{img('fig1_relief.png')}
<p class="src">陰影をつけて地形の起伏を表現している。図中の黒い線や点は河川・池などの水部。地理院タイル（標高タイル、標準地図）により作成。</p>
<p class="figtitle">図2</p><div style="text-align:center">{PSVG}</div>
<p class="src">図1中の線Ｔ—Ｕに沿った断面。高さは約{VE:.0f}倍に強調してある。地理院タイル（5mメッシュ標高）により作成。</p>
<p class="figtitle">資料1</p>
<div class="memo">
【台地の崖の観察】図1中の地点Ｐ・Ｑなど、台地の各地の崖を観察した。台地をつくる地層には、丸みを帯びた礫が厚く積み重なっている。礫の大きさは場所によって異なり、台地面が高い所ほど大きな礫がみられる傾向がある（最も大きい所では、大きな礫10個の平均で直径約70cm）。<br>
【考察】礫の大きさの変化と、図1から読み取れる台地面の高さの変化をあわせて考えると、この台地は、（　Ａ　）と考えられる。<br>
【土地利用】台地の上には茶畑が広がる。茶の栽培では、霜の害を防いだり、肥料や農薬をまいたりするために多くの水を使う。台地の縁に入り込んだ谷の奥には、図2中のものをはじめ、ため池が多くみられる。台地の上の茶畑で使う水の多くは、（　Ｂ　）。
</div>
<p>Ａ　ア　かつての大井川が、山地から平野に出た所を起点に礫を広げて積もらせた土地が、その後隆起し、川に削られて台地になった<br>
　　イ　かつての川が、台地の南の方から北へ向かって流れ、礫を積もらせた土地が、その後隆起し、川に削られて台地になった<br>
　　ウ　かつての大井川が海に注ぐ所に土砂を積もらせた三角州が、その後隆起し、川に削られて台地になった<br>
Ｂ　ｘ　大井川から取り入れた水を、ポンプで台地の上までくみ上げ、管水路で各地に送っている<br>
　　ｙ　台地の縁に入り込んだ谷の奥でわき出す水をため池にため、ポンプを使わずに水路で台地の上の茶畑に流している</p>
{three2('Ａ', ['ア', 'イ', 'ウ'], 'Ｂ', ['ｘ', 'ｙ'])}
</section>

<section>
<p><span class="q">問2</span>　ミナミさんたちは、牧之原台地の北部につくられた空港の周辺について、新旧の空中写真と現在の地図を比べた。次の図3は、同じ範囲の1970年代後半と現在の空中写真、および現在の地図である。図3をみながらミナミさんとケイさんが話し合った下の会話文中の下線部①〜④のうちから、<b>誤りを含むもの</b>を一つ選べ。{mark(6)}</p>
<p class="figtitle">図3</p>
{img('fig2_1970s.png')}{img('fig2_now.png')}{img('fig2_map.png')}
<p class="src">空中写真は白黒にして示した。いずれも同じ範囲・同じ縮尺。国土地理院の空中写真（1974〜78年撮影）、地理院タイル（写真、標準地図）により作成。</p>
<div class="memo">
<b>ミナミ</b>：現在の写真の中央にある滑走路は、1970年代後半の写真をみると、①<u>谷が深く入り組み、森林が広く分布していた範囲</u>につくられているね。<br>
<b>ケイ</b>：滑走路の東側にあるゴルフ場は、②<u>1970年代後半の写真にもほぼ同じ位置に写っていて、空港ができる前からあった</u>とわかるよ。<br>
<b>ミナミ</b>：現在の地図で滑走路の南側にある工業団地の範囲は、1970年代後半の写真でも、③<u>すでに工場とみられる大きな建物が立ち並んでいる</u>ね。<br>
<b>ケイ</b>：現在の地図の縮尺を使って測ると、滑走路の長さは④<u>約2.5km</u>だね。
</div>
</section>

<section>
<p><span class="q">問3</span>　ミナミさんたちは、大井川の下流の平野で、洪水への備えについて調べた。次の図4は、この地域の等高線と、想定される最大規模の降雨によって大井川が氾濫した場合の浸水の深さを示したものである。図5は、この平野に残る舟形屋敷を模式的に示したものである。ミナミさんたちがまとめた下の文章中の空欄カ・キに当てはまる語と文の組合せとして最も適当なものを、下の①〜⑥のうちから一つ選べ。{mark(7)}</p>
<p class="figtitle">図4</p>{img('fig3_fan.png')}
<p class="src">等高線は標高100m以下のみ示した。図中の黒い線は河川などの水部。地理院タイル（標高タイル、標準地図）、重ねるハザードマップ（国管理河川の洪水浸水想定区域）により作成。</p>
<p class="figtitle">図5</p>{funagata()}
<p class="src">平面図。方位は示していない。</p>
<div class="memo">
舟形屋敷は、屋敷の周りを石積みや土手で囲み、その一端を舟のへさきのようにとがらせたものである。とがった側は、氾濫した水が流れて来る方向に向けて、水の流れを左右に分けるようにつくる。図4中の地点Ｓに舟形屋敷をつくるとすれば、とがった側を（　カ　）に向けると考えられる。また、図4で大井川の左岸（北東側）について、浸水が想定される範囲の北の縁と等高線とを比べると、（　キ　）ことがわかる。
</div>
<p>カ　北　　西　　南<br>
キ　ｓ　北の縁はほぼ1本の等高線に沿っていて、その等高線より標高の低い土地が浸水し、高い土地は浸水しない<br>
　　ｔ　北の縁はいくつもの等高線を横切っていて、浸水しない土地にも、浸水する土地と同じくらいの標高の所がある</p>
{three2('カ', ['北', '西', '南'], 'キ', ['ｓ', 'ｔ'])}
</section>

<section>
<p><span class="q">問4</span>　ミナミさんたちは、牧之原市の職員から茶の生産について話を聞いた。次の表1は、牧之原市の農業産出額と、それに占める工芸農作物の割合を示したものである。また、表2は、茶の主な産地である静岡県と鹿児島県について、茶の生産に関する指標を示したものであり、ＸとＹは静岡県と鹿児島県のいずれかである。ミナミさんたちと職員の会話文中の空欄サに当てはまる語句と、空欄シに当てはまる記号との組合せとして最も適当なものを、下の①〜④のうちから一つ選べ。{mark(8)}</p>
<p class="figtitle">表1</p>
<table><tr><th></th><th>農業産出額（億円）</th><th>工芸農作物の割合（%）</th></tr>
<tr><th>2016年</th><td>{tot16:.1f}</td><td>{sh16:.1f}</td></tr>
<tr><th>2024年</th><td>{tot24:.1f}</td><td>{sh24:.1f}</td></tr></table>
<p class="src">工芸農作物には茶（生葉）が含まれ、2024年はそのほとんどが茶である。農家が荒茶に加工したものは含まない。推計値。<br>農林水産省「市町村別農業産出額（推計）」により作成。</p>
<p class="figtitle">表2</p>
<table><tr><th></th><th>荒茶生産量<br>（t）</th><th>摘採延べ面積<br>（ha）</th><th>摘採延べ面積÷栽培面積</th></tr>
<tr><th>Ｘ</th><td>{X['2024']['aracha_t']:,}</td><td>{X['2024']['pluck_area_ha']:,}</td><td>{pr(X):.1f}</td></tr>
<tr><th>Ｙ</th><td>{Y['2024']['aracha_t']:,}</td><td>{Y['2024']['pluck_area_ha']:,}</td><td>{pr(Y):.1f}</td></tr></table>
<p class="src">2024年。荒茶は、摘み取った茶の生葉を蒸して乾燥させるなどの加工をしたもの。摘採延べ面積は、1年間に茶を摘み取った面積を、摘み取りの回ごとに合計したもの。作物統計により作成。</p>
<div class="memo">
<b>職員</b>：表1は、市の農業産出額の変化を示したものです。<br>
<b>ミナミ</b>：表1をみると、工芸農作物の産出額は、2016年から2024年にかけて（　サ　）ことがわかりますね。<br>
<b>職員</b>：茶の大きな産地には、静岡県のほかに鹿児島県があります。表2をみてください。<br>
<b>ケイ</b>：鹿児島県は静岡県より温暖で、春には新芽が早くから伸び始め、秋遅くまで芽が伸びると聞きました。そうすると、鹿児島県は（　シ　）ですね。
</div>
{two2('サ', ['3割以上減少した', '約1割減少した'], 'シ', ['Ｘ', 'Ｙ'])}
</section>
<p class="src" style="margin-top:32px">出典：国土地理院（地理院タイル、空中写真）、重ねるハザードマップ、農林水産省「作物統計」「市町村別農業産出額（推計）」（いずれもe-Statにより2026年11月取得）、橋本隆夫（1996）『静岡地学』74号。</p>'''

html = f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>演習10 第2問 牧之原台地</title>
{STYLE}
<style>u{{text-decoration:none;border-bottom:1.5px solid #000}}</style>
</head><body><main>{P}</main></body></html>'''
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(html)
print('wrote', len(html) // 1024, 'KB', 'share', round(sh16, 2), round(sh24, 2), 'kogei', A16['kogei'], A24['kogei'], 'ratio', round(A24['kogei'] / A16['kogei'], 3), 'tbl1calc', round(tot24 * round(sh24, 1) / (tot16 * round(sh16, 1)), 3))
print('VE', round(VE, 2), 'pluck ratio', round(pr(X), 2), round(pr(Y), 2))
