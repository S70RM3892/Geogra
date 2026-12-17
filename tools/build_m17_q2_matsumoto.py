"""通し演習17 第2問 松本市の地域調査（解答番号5〜8）。データ: tools/data/m17_q2_matsumoto.json"""
import math, sys, os
from m1718_lib import *

D = load('m17_q2_matsumoto.json')
N = D['normals']

# ---- 問1: 地図（Ａ=長野, Ｂ=軽井沢, Ｃ=飯田）と表（ア=飯田, イ=長野, ウ=軽井沢）。正解④ ----
map1 = world_maps([{
    'width': 520, 'height': 400, 'projection': 'mercator', 'extent': [[136.6, 35.0], [139.4, 37.3]], 'detail': 10,
    'points': [{'lon': 137.97, 'lat': 36.245, 'label': '松本', 'dx': -26, 'dy': -6}, {'lon': 138.19, 'lat': 36.66, 'label': 'Ａ', 'dx': 0, 'dy': -10},
               {'lon': 138.55, 'lat': 36.34, 'label': 'Ｂ', 'dx': 12, 'dy': -8}, {'lon': 137.82, 'lat': 35.52, 'label': 'Ｃ', 'dx': -14, 'dy': -6}],
}])[0]
Q1 = [('松本', '松本'), ('ア', '飯田'), ('イ', '長野'), ('ウ', '軽井沢')]
t1 = table(['', '年平均気温<br>（℃）', '年降水量<br>（mm）', '1月の<br>日照時間<br>（時間）', '1月の<br>日最低気温<br>（℃）', '8月の<br>日最高気温<br>（℃）'],
           [[n, N[k]['t_year'], f"{N[k]['p_year']:,.0f}", N[k]['sun'][0], N[k]['tmin'][0], N[k]['tmax'][7]] for n, k in Q1], 'num')

# ---- 問2: 地形断面（北緯36.23度）。区間Ｐの平均勾配 約1/70 と文Ｘ。正解① ----
P = D['profile']
lat = D['profile_lat']
KM = lambda lon: (lon - P[0][0]) * math.cos(math.radians(lat)) * 111.32
P1, P2 = 137.85, 137.94
e = dict(P)
grad = (e[P1] - e[P2]) / ((KM(P2) - KM(P1)) * 1000)


def fig2():
    W, H, L, R, T, B = 640, 300, 60, 20, 30, 46
    w, h = W - L - R, H - T - B
    x1 = KM(P[-1][0])
    X = lambda km: L + km / x1 * w
    Y = lambda v: T + h - (v - 400) / (2000 - 400) * h
    o = svg_open(W, H)
    for v in range(400, 2001, 200):
        o += line(L, Y(v), L + w, Y(v), '#ddd', 0.7) + txt(L - 6, Y(v) + 4, v, size=11, anchor='end')
    o += txt(L - 6, T - 10, '（m）', size=11, anchor='end')
    for km in range(0, 33, 4):
        o += line(X(km), T + h, X(km), T + h + 4) + txt(X(km), T + h + 17, km, size=11)
    o += txt(L + w, T + h + 34, '（km）', size=11, anchor='end')
    pts = [(X(KM(lon)), Y(v)) for lon, v in P]
    o += f'<polygon points="{X(0):.1f},{Y(400):.1f} {" ".join(f"{a:.1f},{b:.1f}" for a, b in pts)} {X(x1):.1f},{Y(400):.1f}" fill="#ccc" stroke="none"/>'
    o += f'<polyline points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in pts)}" fill="none" stroke="#000" stroke-width="1.6"/>'
    o += rect(L, T, w, h, 'none', '#000', 1)
    # 区間Ｐ
    a, b = X(KM(P1)), X(KM(P2))
    yy = Y(e[P1]) - 46
    o += line(a, yy, b, yy, '#000', 1.2) + line(a, yy - 5, a, yy + 5) + line(b, yy - 5, b, yy + 5)
    o += line(a, yy + 5, a, Y(e[P1]) - 3, '#000', 0.8, '3 3') + line(b, yy + 5, b, Y(e[P2]) - 3, '#000', 0.8, '3 3')
    o += lbl((a + b) / 2, yy - 6, 'Ｐ', 15)
    o += txt(L + 6, T + 16, '西', size=13, anchor='start', bold=True) + txt(L + w - 6, T + 16, '東', size=13, anchor='end', bold=True)
    return o + '</svg>'


# ---- 問3: 扇状地の模式図（Ｒ=扇頂付近、Ｐ=扇央、Ｑ=扇端。ア=扇頂, イ=扇端, ウ=扇央。正解⑥）----
def fig3():
    W, H = 600, 380
    o = svg_open(W, H) + PATTERNS
    cx, cy = 90, 70  # 扇頂
    # 山地
    # 扇状地の等高線（同心円弧）
    for k, r in enumerate([80, 150, 220, 290]):
        o += f'<path d="M{cx + r * math.cos(math.radians(-5)):.1f},{cy + r * math.sin(math.radians(-5)):.1f} A{r},{r} 0 0 1 {cx + r * math.cos(math.radians(100)):.1f},{cy + r * math.sin(math.radians(100)):.1f}" fill="none" stroke="#000" stroke-width="0.8" stroke-dasharray="5 3"/>'
    # 扇端の線（湧水帯）
    r = 330
    o += f'<path d="M{cx + r * math.cos(math.radians(-8)):.1f},{cy + r * math.sin(math.radians(-8)):.1f} A{r},{r} 0 0 1 {cx + r * math.cos(math.radians(100)):.1f},{cy + r * math.sin(math.radians(100)):.1f}" fill="none" stroke="#000" stroke-width="1.6"/>'
    for ang in range(0, 96, 8):
        x, y = cx + (r + 8) * math.cos(math.radians(ang)), cy + (r + 8) * math.sin(math.radians(ang))
        o += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="#fff" stroke="#000" stroke-width="1"/>'
    # 河川（扇面を流れる川は伏流して細くなる）
    o += f'<path d="M20,0 Q60,40 {cx},{cy} Q200,170 330,250 Q420,300 600,320" fill="none" stroke="#000" stroke-width="2.4"/>'
    o += f'<path d="M330,250 L330,250" stroke="#000"/>'
    # 用水路（堰）
    o += f'<path d="M{cx + 6},{cy + 10} Q240,140 {cx + 260 * math.cos(math.radians(20)):.1f},{cy + 260 * math.sin(math.radians(20)):.1f} Q420,120 520,140" fill="none" stroke="#000" stroke-width="1.2" stroke-dasharray="8 3 2 3"/>'
    o += f'<path d="M0,0 L250,0 L190,40 L120,60 L60,120 L30,200 L0,230 Z" fill="url(#hatch)" stroke="#000" stroke-width="1"/>'
    o += lbl(60, 32, '山地', 13)
    o += lbl(cx + 14, cy - 8, 'Ｒ', 15) + lbl(cx + 150, cy + 120, 'Ｐ', 15) + lbl(cx + 300, cy + 210, 'Ｑ', 15)
    # 凡例
    lx, ly = 400, 18
    o += rect(lx - 8, ly - 12, 200, 92, '#fff', '#000', 0.8)
    o += line(lx, ly, lx + 30, ly, '#000', 2.4) + txt(lx + 38, ly + 4, '河川', size=11, anchor='start')
    o += line(lx, ly + 20, lx + 30, ly + 20, '#000', 1.2, '8 3 2 3') + txt(lx + 38, ly + 24, '用水路', size=11, anchor='start')
    o += line(lx, ly + 40, lx + 30, ly + 40, '#000', 0.8, '5 3') + txt(lx + 38, ly + 44, '等高線', size=11, anchor='start')
    o += f'<circle cx="{lx + 15}" cy="{ly + 60}" r="3" fill="#fff" stroke="#000"/>' + txt(lx + 38, ly + 64, '湧水', size=11, anchor='start')
    o += txt(W - 8, H - 8, '模式図', size=12, anchor='end')
    return o + '</svg>'


# ---- 問4: 月別降水量（松本・東京）と会話文。正解③ ----
fig4 = bar_chart([f'{m}' for m in range(1, 13)], [N['松本']['p'], N['東京']['p']], 0, 250, 50, width=600, height=290,
                 ylabel='（mm）', legend=['松本', '東京'], fills=['#333', '#fff'])

body = head(2, '松本市の地域調査', 12, 5, 4, 8, 17) + f'''
<p class="lead">長野県松本市に住む高校生のユイさんは、地域の自然と人々の暮らしについて調査を行った。この調査に関する次の問い（問1〜4）に答えよ。</p>

<section>
<p><span class="q">問1</span>　ユイさんは、松本市の気候の特徴を、長野県内のほかの地点と比べることにした。次の図1中のＡ〜Ｃは、長野県内の3地点を示したものであり、下の表1中のア〜ウは、Ａ〜Ｃのいずれかの地点における気候の平年値を、松本とともに示したものである。Ａ〜Ｃとア〜ウとの正しい組合せを、下の①〜⑥のうちから一つ選べ。{mark(5)}</p>
{figtitle('図1')}
{map1}
{figtitle('表1')}
{t1}
{src('統計期間は1991〜2020年。気象庁の資料により作成。')}
{choices(['Ａ', 'Ｂ', 'Ｃ'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問2</span>　ユイさんは、松本盆地の地形を調べるため、松本市の中心部を通る東西方向の地形断面図を作成した。次の図2は、北緯36.23度に沿った地形断面を示したものである。図2中の区間Ｐの平均勾配と、区間Ｐについて説明した下の文Ｘ・Ｙとの組合せとして最も適当なものを、下の①〜④のうちから一つ選べ。{mark(6)}</p>
{figtitle('図2')}
{fig2()}
{src('高さは水平方向に比べて強調してある。国土地理院の標高データにより作成。')}
<div class="memo">Ｘ　区間Ｐは、山地から流れ出る河川が運んだ砂礫が堆積してできた緩やかな斜面で、河川の水が地下にしみこみやすい。<br>
Ｙ　区間Ｐは、河川がはんらんして運んだ細かい土砂が堆積してできた低湿な土地で、地下水位が高い。</div>
{vchoices(['区間Ｐの平均勾配', '文'], [['約70分の1', 'Ｘ'], ['約70分の1', 'Ｙ'], ['約700分の1', 'Ｘ'], ['約700分の1', 'Ｙ']])}
</section>

<section>
<p><span class="q">問3</span>　ユイさんは、松本盆地の北部に広がる安曇野を訪れ、扇状地の土地利用について調べた。次の図3は、扇状地の地形と水の流れを模式的に示したものであり、下の文ア〜ウは、図3中の地点Ｐ〜Ｒのいずれかの付近の土地利用や景観について述べたものである。Ｐ〜Ｒとア〜ウとの正しい組合せを、下の①〜⑥のうちから一つ選べ。{mark(7)}</p>
{figtitle('図3')}
{fig3()}
<div class="memo">ア　河川が山地から平地に出る地点にあたり、扇状地の各地に水を配る用水路の取水口が設けられている。<br>
イ　地下を流れてきた水が地表に湧き出し、水温が年間を通じてほぼ一定な湧水を利用したわさび田や、ニジマスの養殖池がみられる。<br>
ウ　河川の水が地下にしみこんで地表の水が得にくいため、用水路が引かれて水田が開かれる以前は、畑や桑畑が広がっていた。</div>
{choices(['Ｐ', 'Ｑ', 'Ｒ'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問4</span>　ユイさんは、調査の結果を先生と話し合った。次の図4は、松本と東京の月別降水量の平年値を示したものである。図1〜4をもとにした二人の会話文中の下線部①〜④のうちから、<b>適当でないもの</b>を一つ選べ。{mark(8)}</p>
{figtitle('図4')}
{fig4}
{src('統計期間は1991〜2020年。気象庁の資料により作成。')}
<div class="memo">ユイ：「松本の市街地は、いくつもの扇状地が重なった複合扇状地の上にあって、①<u>図2をみると、市街地のある盆地の底の標高はおよそ600mです</u>。」<br>
先生：「盆地の西の縁には、日本列島を横断する大きな断層帯が通っています。②<u>盆地の東西の山地が急な斜面で盆地と接しているのは、断層の活動と関係があります</u>。」<br>
ユイ：「松本は年降水量が少ないのが特徴です。③<u>図4をみると、松本の降水量が東京より特に少ないのは冬の季節で、夏から秋にかけての降水量は東京と同じくらいです</u>。」<br>
先生：「松本市は周辺の市町村から通勤・通学してくる人が多く、④<u>2020年の昼夜間人口比率は100を上回っています</u>。」</div>
</section>
<p class="src" style="margin-top:32px">気候：気象庁「過去の気象データ」平年値（1991〜2020年）。標高：国土地理院 標高API（2026年12月取得）。地図：Natural Earth（world-atlas）。</p>'''

out = write_daimon('m17_q2_matsumoto', '通し演習17 第2問 松本市の地域調査', body,
                   {'title': '第2問　松本市の地域調査', 'dai': 2, 'start': 5, 'keys': [4, 1, 6, 3], 'points': [3, 3, 3, 3], 'n': [6, 4, 6, 4]})
if '--check' in sys.argv:
    print('grad', grad, '1/', 1 / grad, 'dist km', KM(P2) - KM(P1), 'total km', KM(P[-1][0]))
    for i, s in enumerate(svgs_in(open(os.path.join(out, 'index.html'), encoding='utf-8').read())):
        check_png(s, f'/tmp/m17q2_{i}.png')
