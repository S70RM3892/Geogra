"""通し演習13 第2問（金沢市の地域調査）の問題ページを作る。
先に build_m13_q2_kanazawa_data.py（統計・ハザード・標高）と build_m13_q2_kanazawa_maps.py（図）を実行しておくこと。
データ: tools/data/m13_q2_kanazawa.json、図: tools/data/m13_q2/*.png
出力: practice/m13_q2_kanazawa/index.html
"""
import os, io, json, base64
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'practice', 'm13_q2_kanazawa')
os.makedirs(OUT, exist_ok=True)
FIG = os.path.join(HERE, 'data', 'm13_q2')
STYLE = open(os.path.join(HERE, 'page_style.html'), encoding='utf-8').read()
D = json.load(open(os.path.join(HERE, 'data', 'm13_q2_kanazawa.json'), encoding='utf-8'))
NUMS = '①②③④⑤⑥⑦⑧'
INFO = json.load(open(os.path.join(FIG, 'info.json'), encoding='utf-8'))
FONT = "font-family=\"'Hiragino Mincho ProN','Yu Mincho','IPAMincho',serif\""


def img(f, jpeg=False, width='100%'):
    if jpeg:
        buf = io.BytesIO()
        Image.open(os.path.join(FIG, f)).convert('RGB').save(buf, 'JPEG', quality=84)
        b, mt = base64.b64encode(buf.getvalue()).decode(), 'jpeg'
    else:
        b, mt = base64.b64encode(open(os.path.join(FIG, f), 'rb').read()).decode(), 'png'
    return f'<img src="data:image/{mt};base64,{b}" style="max-width:100%;width:{width};display:block;margin:6px auto">'


def mark(n):
    return f'<span class="mark">{n}</span>'


def choices(head, rows):
    t = '<table class="ch"><tr><th></th>' + ''.join(f'<th>{NUMS[i]}</th>' for i in range(len(rows[0]))) + '</tr>'
    for h, r in zip(head, rows):
        t += f'<tr><th>{h}</th>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>'
    return t + '</table>'


def perm3(a, b, c):
    return [[a, a, b, b, c, c], [b, c, a, c, a, b], [c, b, c, a, b, a]]


# ── 問2 の表（浸水想定）──
Q2 = D['q2']
ROWS2 = [('ア', 'R'), ('イ', 'Q'), ('ウ', 'P')]  # 正解: Ｐ＝ウ、Ｑ＝イ、Ｒ＝ア
t2 = '<table><tr><th></th><th>想定される浸水の深さ</th><th>浸水が続く時間</th></tr>'
for lab, k in ROWS2:
    t2 += f'<tr><th>{lab}</th><td>{Q2[k]["shin"][0][0]}</td><td>{Q2[k]["kei"][0][0]}</td></tr>'
t2 += '</table>'

# ── 問4 のグラフと表（宿泊旅行統計）──
S = {int(y): v for y, v in D['q4'].items()}
YEARS = list(range(2012, 2019))


def idx(pref, y):
    return S[y][pref][0] / S[2014][pref][0] * 100


def line_svg():
    w, h, L, R, T, B = 640, 330, 60, 130, 24, 46
    pw, ph = w - L - R, h - T - B
    y0, y1 = 80, 130
    sx = lambda i: L + i / (len(YEARS) - 1) * pw
    sy = lambda v: T + ph - (v - y0) / (y1 - y0) * ph
    o = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><rect width="{w}" height="{h}" fill="#fff"/>'
    for v in range(y0 + 5, y1, 10):
        o += f'<line x1="{L}" y1="{sy(v)}" x2="{L + pw}" y2="{sy(v)}" stroke="#ccc" stroke-dasharray="2,3"/>'
    for v in range(y0, y1 + 1, 10):
        o += f'<line x1="{L}" y1="{sy(v)}" x2="{L + pw}" y2="{sy(v)}" stroke="{"#000" if v == y0 else "#bbb"}"/>'
        o += f'<text x="{L - 8}" y="{sy(v) + 5}" font-size="13" text-anchor="end" {FONT}>{v}</text>'
    for i, y in enumerate(YEARS):
        o += f'<line x1="{sx(i)}" y1="{T + ph}" x2="{sx(i)}" y2="{T + ph + 5}" stroke="#000"/>'
        o += f'<text x="{sx(i)}" y="{T + ph + 21}" font-size="13" text-anchor="middle" {FONT}>{y}</text>'
    o += f'<text x="{L + pw}" y="{T + ph + 40}" font-size="13" text-anchor="end" {FONT}>（年）</text>'
    o += f'<rect x="{L}" y="{T}" width="{pw}" height="{ph}" fill="none" stroke="#000"/>'
    for pref, dash, mk in [('全国', '6,4', 'sq'), ('石川県', '', 'ci')]:
        pts = [(sx(i), sy(idx(pref, y))) for i, y in enumerate(YEARS)]
        o += f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="none" stroke="#000" stroke-width="2" stroke-dasharray="{dash}"/>'
        for x, y in pts:
            if mk == 'ci':
                o += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="#000"/>'
            else:
                o += f'<rect x="{x - 4.5:.1f}" y="{y - 4.5:.1f}" width="9" height="9" fill="#fff" stroke="#000" stroke-width="1.6"/>'
    # 凡例
    lx, ly = L + pw + 16, T + 30
    o += f'<line x1="{lx}" y1="{ly}" x2="{lx + 34}" y2="{ly}" stroke="#000" stroke-width="2"/><circle cx="{lx + 17}" cy="{ly}" r="4.5" fill="#000"/>'
    o += f'<text x="{lx + 42}" y="{ly + 5}" font-size="14" {FONT}>石川県</text>'
    ly += 30
    o += f'<line x1="{lx}" y1="{ly}" x2="{lx + 34}" y2="{ly}" stroke="#000" stroke-width="2" stroke-dasharray="6,4"/><rect x="{lx + 12.5}" y="{ly - 4.5}" width="9" height="9" fill="#fff" stroke="#000" stroke-width="1.6"/>'
    o += f'<text x="{lx + 42}" y="{ly + 5}" font-size="14" {FONT}>全国</text>'
    o += f'<text x="{L - 8}" y="{T - 8}" font-size="12" text-anchor="end" {FONT}>（指数）</text>'
    return o + '</svg>'


def man(v):
    return f'{v / 10000:.1f}'


t4 = '<table><tr><th></th><th>延べ宿泊者数<br>（万人泊）</th><th>うち外国人<br>（万人泊）</th></tr>'
for y in (2014, 2015, 2018):
    a, f = S[y]['石川県']
    t4 += f'<tr><th>{y}年</th><td>{man(a)}</td><td>{man(f)}</td></tr>'
t4 += '</table>'

P = f'''
<h1>第2問　金沢市の地域調査（配点 12）</h1>
<p class="meta">解答番号 5 〜 8 ／ 目標 11分 ／ 通し演習13</p>
<p class="lead">石川県の高校に通うハルさんたちは、金沢市とその周辺で地域調査を行った。この地域調査に関する次の問い（問1〜4）に答えよ。</p>

<section>
<p><span class="q">問1</span>　ハルさんたちは、城下町として発展した金沢市の中心部とその周辺について、人口の分布と変化を調べた。次の図1のア〜ウは、500mごとの方眼（メッシュ）単位で、人口密度（2020年）、人口増減率（2000〜2020年）、65歳以上人口の割合（2020年）のいずれかを示したものである。指標名とア〜ウとの正しい組合せを、下の①〜⑥のうちから一つ選べ。{mark(5)}</p>
<p class="figtitle">図1</p>{img('fig1_mesh.png')}
<p class="src">2000年と2020年のいずれかの人口が100人未満のメッシュ（山地や農地など）、および秘匿処理により値が他のメッシュに合算されたメッシュは示していない。<br>
各指標とも、図に示したメッシュ（{json.load(open(os.path.join(FIG, 'info.json')))['q1']['n_mesh']}）を値の大きい順に並べて、3等分した。国勢調査の地域メッシュ統計（e-Stat）、地理院タイルにより作成。</p>
{choices(['人口増減率', '65歳以上人口の割合', '人口密度'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問2</span>　ハルさんたちは、金沢市の中心部を流れる浅野川と犀川の流域の地形と、洪水時に想定される浸水について調べた。次の図2は、金沢市の中心部から北部にかけての標高と、河川が氾濫した場合に想定される浸水の深さを、同じ範囲について示したものであり、下の表1中のア〜ウは、図2中の地点Ｐ〜Ｒのいずれかについて、想定される浸水の深さと、浸水が続く時間を示したものである。地点Ｐ〜Ｒとア〜ウとの正しい組合せを、下の①〜⑥のうちから一つ選べ。{mark(6)}</p>
<p class="figtitle">図2</p>{img('fig2_relief.png', True)}
<p class="src">（a）・（b）は同じ範囲・同じ縮尺。（a）は陰影をつけて地形の起伏を表現している。斜線部は海。<br>（b）は表1の注と同じ想定による。<br>地理院タイル（標高タイル、標準地図）、国土交通省・石川県の洪水浸水想定区域（重ねるハザードマップ）により作成。</p>
<p class="figtitle">表1</p>
{t2}
<p class="src">想定しうる最大規模の降雨によって、浅野川・犀川などが氾濫した場合の想定。浸水が続く時間は、浸水の深さが0.5mに達してから<br>0.5mを下回るまでの時間。国土交通省・石川県の洪水浸水想定区域（重ねるハザードマップ）により作成。</p>
{choices(['Ｐ', 'Ｑ', 'Ｒ'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問3</span>　ハルさんたちは、金沢駅の北西側の地域について、1960年代、1970年代後半、現在の空中写真と現在の地図を比べた。次の図3はそれらを示したものである。図3をみながらハルさんとユウさんが話し合った下の会話文中の下線部①〜④のうちから、<b>誤りを含むもの</b>を一つ選べ。{mark(7)}</p>
<p class="figtitle">図3</p>
<div class="row" style="gap:8px">
<div style="flex:1 1 360px;max-width:372px">{img('fig3_1960s.png', True)}</div>
<div style="flex:1 1 360px;max-width:372px">{img('fig3_1970s.png', True)}</div>
<div style="flex:1 1 360px;max-width:372px">{img('fig3_now.png', True)}</div>
<div style="flex:1 1 360px;max-width:372px">{img('fig3_map.png', True)}</div>
</div>
{img('fig3_inset.png', True)}
<p class="src">上の4枚はいずれも同じ範囲・同じ縮尺。図の右下の端付近に金沢駅がある。<br>地点Ｘ・Ｙは、現在の写真と現在の地図（拡大図を含む）にのみ示した。<br>
国土地理院の空中写真（1961〜69年撮影、1974〜78年撮影）、地理院タイル（写真、標準地図）により作成。</p>
<div class="memo">
<b>ハル</b>：地点Ｘには、現在、市の中央卸売市場がある。①<u>現在の地図で地点Ｘの西側にある学校の位置には、1960年代の写真ですでに運動場のある施設がみられるけれど、地点Ｘの位置はまだ水田</u>だね。<br>
<b>ユウ</b>：②<u>1960年代の写真で地点Ｘの東側にみられる、樹木に囲まれた集落の位置では、現在の地図でも、周りと比べて細く曲がった道路が多い</u>よ。<br>
<b>ハル</b>：③<u>現在の地図で、図の西端から地点Ｘの南西側を通って南東へ延びる道路は、1960年代の写真にすでに、周りの農道より幅の広い道路としてみられる</u>ね。<br>
<b>ユウ</b>：地点Ｙには、2003年に市の中心部から移転してきた県庁がある。現在の地図で、県庁の東側を通って金沢駅の方へ延びる幅の広い道路は、④<u>1960年代の写真にはみられず、1970年代後半の写真では、高速道路より北西側の区間はすでにできているが、南東側の区間はまだみられない</u>ね。
</div>
</section>

<section>
<p><span class="q">問4</span>　ハルさんたちは、金沢市を訪れる観光客について、石川県の観光担当の職員から話を聞いた。次の図4は、石川県と全国の延べ宿泊者数の推移を、2014年を100とした指数で示したものであり、表2は、石川県の延べ宿泊者数とそのうちの外国人の延べ宿泊者数を示したものである。職員とハルさんたちとの会話文中の空欄サ・シに当てはまるものの組合せとして最も適当なものを、下の①〜⑧のうちから一つ選べ。{mark(8)}</p>
<p class="figtitle">図4</p>{line_svg()}
<p class="src">延べ宿泊者数は、宿泊者数に宿泊数を掛けたもの（例：1人が2泊すると2人泊）。観光庁「宿泊旅行統計調査」により作成。</p>
<p class="figtitle">表2</p>
{t4}
<p class="src">外国人は、日本国内に住所をもたない宿泊者。観光庁「宿泊旅行統計調査」により作成。</p>
<div class="memo">
<b>職員</b>：2015年3月に北陸新幹線が長野から金沢まで延伸されて、首都圏から金沢まで乗り換えなしで来られるようになりました。<br>
<b>ハル</b>：表2をみると、2014年から2015年にかけての石川県では、（　サ　）ことがわかります。<br>
<b>職員</b>：その後、2015年から2018年にかけては、どうなったと思いますか。<br>
<b>ユウ</b>：2015年から2018年にかけての石川県の延べ宿泊者数の伸び率は、（　シ　）ことがわかります。
</div>
<p>サ　カ　外国人の延べ宿泊者数は増加したが、延べ宿泊者数に占める外国人の割合は低下した<br>
　　キ　外国人の延べ宿泊者数が増加し、延べ宿泊者数に占める外国人の割合も上昇した<br>
シ　ｆ　全国の伸び率を下回り、外国人以外の宿泊者の延べ宿泊者数は減少した<br>
　　ｇ　全国の伸び率を下回り、外国人以外の宿泊者の延べ宿泊者数も増加した<br>
　　ｈ　全国の伸び率を上回り、外国人以外の宿泊者の延べ宿泊者数は減少した<br>
　　ｉ　全国の伸び率を上回り、外国人以外の宿泊者の延べ宿泊者数も増加した</p>
{choices(['サ', 'シ'], [['カ'] * 4 + ['キ'] * 4, ['ｆ', 'ｇ', 'ｈ', 'ｉ'] * 2])}
</section>
<p class="src" style="margin-top:32px">出典：国土地理院（地理院タイル、空中写真）、総務省統計局「国勢調査」地域メッシュ統計、国土交通省・石川県「洪水浸水想定区域」（重ねるハザードマップ）、<br>観光庁「宿泊旅行統計調査」（いずれも2026年12月取得）。</p>'''

html = f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>通し演習13 第2問 金沢市</title>
{STYLE}
<style>u{{text-decoration:none;border-bottom:1.5px solid #000}}</style>
</head><body><main>{P}</main></body></html>'''
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(html)
print('wrote', len(html) // 1024, 'KB')
for y in YEARS:
    print(y, 'ishikawa', round(idx('石川県', y), 1), 'zenkoku', round(idx('全国', y), 1))
a14, f14 = S[2014]['石川県']; a15, f15 = S[2015]['石川県']; a18, f18 = S[2018]['石川県']
print('14->15 total', a15 - a14, 'foreign', f15 - f14, 'domestic', (a15 - f15) - (a14 - f14))
print('15->18 total', a18 - a15, 'foreign', f18 - f15, 'domestic', (a18 - f18) - (a15 - f15))
print('growth 15->18 ishikawa', round(a18 / a15, 4), 'zenkoku', round(S[2018]['全国'][0] / S[2015]['全国'][0], 4))
