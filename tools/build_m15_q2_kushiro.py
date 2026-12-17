"""通し演習15 第2問 釧路市の地域調査 — practice/m15_q2_kushiro/ を作る。
データ: tools/data/m15_q2_kushiro.json（気象庁の平年値、釧路市の市場取扱高・統計書を WebFetch で読み、手で書き写したもの）
--check で解説用の数値を出す。
"""
import sys
from build_m15m16_lib import *

J = load('m15_q2_kushiro.json')
FOLDER = 'm15_q2_kushiro'
START = 5
CITY = {'釧路': (144.376, 42.985), '帯広': (143.212, 42.922), '網走': (144.279, 44.017), '苫小牧': (141.605, 42.634)}

# ---------- 問1: 図1 地図と表1（気候） ----------
fig1 = world_map({'width': 420, 'height': 300, 'extent': [[140.0, 41.4], [146.0, 45.6]], 'rotate': [-143, 0], 'detail': 10,
                  'points': [{'lon': CITY[k][0], 'lat': CITY[k][1], 'label': k, 'dx': dx, 'dy': dy}
                             for k, dx, dy in (('釧路', 18, 20), ('帯広', -6, 24), ('網走', 0, -10))]})
fig1 = fig1.replace('stroke="#777" stroke-width="0.4"', 'stroke="#555" stroke-width="0.6"')
Q1 = [('ア', '網走'), ('イ', '釧路'), ('ウ', '帯広')]  # 正解 ④（釧路＝イ、帯広＝ウ、網走＝ア）
jm = J['jma']
q1rows = [[s, f'{jm[c]["t"][12]:.1f}', f'{jm[c]["tmax"][7]:.1f}', f'{jm[c]["sun"][0]:.1f}', f'{jm[c]["sun"][6]:.1f}', f'{jm[c]["snow"]}'] for s, c in Q1]

# ---------- 問2: 図2 釧路市場の取扱量・取扱金額 ----------
P = J['port_total_kg_yen']


def fig2():
    W, H, L, R, T, B = 640, 340, 58, 62, 30, 42
    w, h = W - L - R, H - T - B
    o = [svg_open(W, H)]
    X, Y = axes(o, L, T, w, h, 1955, 2025, 0, 140, range(1960, 2026, 10), range(0, 141, 20))
    Y2 = lambda v: T + h - v / 1000 * h
    for v in range(0, 1001, 200):
        o.append(txt(L + w + 5, Y2(v) + 4, v, size=10, anchor='start'))
    o.append(txt(L - 5, T - 10, '取扱量（万t）', size=10, anchor='start'))
    o.append(txt(L + w + 4, T - 10, '取扱金額（億円）', size=10, anchor='end'))
    o.append(txt(L + w, T + h + 32, '（年）', size=10, anchor='end'))
    ys = sorted(int(y) for y in P)
    q = [(y, P[str(y)][0] / 1e7) for y in ys]
    m = [(y, P[str(y)][1] / 1e8) for y in ys]
    o.append('<polyline points="' + ' '.join(f'{X(a):.1f},{Y(b):.1f}' for a, b in q) + '" fill="none" stroke="#000" stroke-width="2.2"/>')
    o.append('<polyline points="' + ' '.join(f'{X(a):.1f},{Y2(b):.1f}' for a, b in m) + '" fill="none" stroke="#000" stroke-width="1.6" stroke-dasharray="6 3"/>')
    # 凡例
    o.append(f'<line x1="{L + 14}" y1="{T + 14}" x2="{L + 50}" y2="{T + 14}" stroke="#000" stroke-width="2.2"/>' + txt(L + 56, T + 18, '取扱量（左目盛り）', size=11, anchor='start'))
    o.append(f'<line x1="{L + 14}" y1="{T + 32}" x2="{L + 50}" y2="{T + 32}" stroke="#000" stroke-width="1.6" stroke-dasharray="6 3"/>' + txt(L + 56, T + 36, '取扱金額（右目盛り）', size=11, anchor='start'))
    o.append('</svg>')
    return ''.join(o)


SP = J['port_species_kg']
q2rows = [[k, f'{SP["2021"][k] / 1000:,.0f}', f'{SP["2025"][k] / 1000:,.0f}'] for k in ('いわし', 'すけとうだら', 'まだら', 'さんま', 'いか')]
q2rows.append(['合計（その他を含む）', f'{P["2021"][0] / 1000:,.0f}', f'{P["2025"][0] / 1000:,.0f}'])

# ---------- 問3: 表3 3市の統計 ----------
Q3 = [('ア', '苫小牧'), ('イ', '帯広'), ('ウ', '釧路')]  # 正解 ⑤（釧路＝ウ、苫小牧＝ア、帯広＝イ）
C = J['cities']
pct = lambda a, b: (b - a) / a * 100
q3rows = [[s, f'{pct(C[c]["pop2021"], C[c]["pop2025"]):.1f}', f'{C[c]["a65"] / C[c]["pop2025"] * 100:.1f}',
           f'{C[c]["mfg_ship2021_man"] / 1e4:,.0f}', f'{C[c]["sales2020_man"] / 1e4:,.0f}'] for s, c in Q3]


# ---------- 問4: 図3 釧路湿原周辺の模式断面図 ----------
def fig3():
    W, H = 640, 250
    o = [svg_open(W, H)]
    base = 190
    # 地表（左＝北の台地、右＝南の海）
    pts = [(20, 70), (110, 72), (150, 90), (175, 150), (205, 160), (470, 162), (500, 150), (520, 146), (545, 160), (560, 182), (620, 186)]
    o.append('<path d="M20,240 L' + ' L'.join(f'{x},{y}' for x, y in pts) + ' L620,240 Z" fill="#e2e2e2" stroke="#000" stroke-width="1.2"/>')
    # 泥炭層
    o.append('<path d="M200,160 L470,162 L470,176 L200,174 Z" fill="url(#dots)" stroke="#000" stroke-width="0.8"/>')
    # 海
    o.append('<path d="M556,180 L620,184 L620,240 L556,240 Z" fill="#fff" stroke="none"/>')
    o.append('<line x1="556" y1="184" x2="620" y2="184" stroke="#000" stroke-width="1"/>')
    for x in range(564, 620, 14):
        o.append(f'<path d="M{x},196 q4,-4 8,0" fill="none" stroke="#000" stroke-width="0.8"/>')
    # 川（湿原内の蛇行）
    for x in (250, 330, 410):
        o.append(f'<ellipse cx="{x}" cy="161" rx="9" ry="3" fill="#fff" stroke="#000" stroke-width="0.8"/>')
    o.append(PATTERNS)
    o.append(txt(65, 60, '台地', size=13, bold=True))
    o.append(txt(335, 145, '湿原（ヨシ・スゲなど）', size=12))
    o.append(txt(335, 196, '泥炭層', size=11))
    o.append(txt(522, 136, '砂丘', size=12))
    o.append(txt(590, 172, '太平洋', size=12))
    o.append(txt(250, 150, '川', size=10))
    o.append(lbl(214, 148, 'Ｐ', 14))
    o.append(txt(30, 232, '北', size=11, bold=True) + txt(610, 232, '南', size=11, bold=True))
    o.append(txt(W - 8, 16, '模式図。縦の長さは強調してある。', size=10, anchor='end'))
    o.append('</svg>')
    return ''.join(o).replace(PATTERNS, '', 0)


fig3svg = fig3()
fig3svg = fig3svg.replace('<rect width="640" height="250" fill="#fff"/>', '<rect width="640" height="250" fill="#fff"/>' + PATTERNS, 1)

body = header(2, '釧路市とその周辺の地域調査', 12, START, 4, 8, 15) + f'''
<p class="lead">北海道の釧路市に住む高校生のカイトさんは、地域調査の授業で、釧路市とその周辺の自然や産業について調べた。この地域調査に関する次の問い（問1〜4）に答えよ。</p>

<section>
<p><span class="q">問1</span>　カイトさんは、北海道東部の気候の特徴を調べるため、図1に示した釧路、帯広、網走の3地点の気候を比べた。次の表1中のア〜ウは、3地点のいずれかの気候の平年値を示したものである。ア〜ウと地点名との正しい組合せを、下の①〜⑥のうちから一つ選べ。{mark(START)}</p>
<p class="figtitle">図1</p>
{fig1}
<p class="figtitle">表1</p>
{table(['', '年平均気温<br>（℃）', '8月の日最高<br>気温の平均（℃）', '1月の<br>日照時間（時間）', '7月の<br>日照時間（時間）', '降雪の深さの<br>年合計（cm）'], q1rows)}
<p class="src">1991〜2020年の平年値。気象庁の資料により作成。</p>
{choices(['釧路', '帯広', '網走'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問2</span>　カイトさんは、釧路港に水揚げされた水産物が取り引きされる釧路市の魚市場の統計を調べ、次の図2と表2を作成した。図2・表2をもとにカイトさんがまとめた下の文章中の下線部①〜④のうちから、<b>適当でないもの</b>を一つ選べ。{mark(START + 1)}</p>
<p class="figtitle">図2</p>
{fig2()}
<p class="src">釧路市内の魚市場の取扱高の合計。金額は名目値。釧路市の資料により作成。</p>
<p class="figtitle">表2</p>
{table(['', '2021年（t）', '2025年（t）'], q2rows)}
<p class="src">主な魚種の取扱量。釧路市の資料により作成。</p>
<div class="memo">釧路の魚市場の取扱量は、1960年代後半から1970年代前半にかけて、北洋でのさけ・ます漁やすけとうだら漁などの拡大を背景に急増した。しかし、①<u>1977年にアメリカ合衆国やソ連などが200海里の漁業水域を設定すると、翌年の取扱量は前年より2割以上減少した</u>。その後、取扱量は1980年代に再び増加して最も多くなったが、②<u>取扱量が最も多かった1987年には、1kg当たりの平均の取扱金額が1977年の半分以下に下がっており、取扱金額も1977年を下回っていた</u>。1990年代に入ると取扱量は急減した。2010年代末からは取扱量が再び増え、釧路港は2023年と2024年に水揚げ量が全国の漁港で1位となったが、③<u>これはさんまの水揚げが回復したことによるものである</u>。また、④<u>取扱金額は1990年代以降減少傾向にあり、2010年代以降は最も多かった時期の5分の1以下の水準にとどまっている</u>。</div>
</section>

<section>
<p><span class="q">問3</span>　カイトさんは、釧路市と、人口規模が近い北海道の苫小牧市、帯広市の3市を比べた。次の表3中のア〜ウは、3市のいずれかについて、人口増減率、65歳以上人口の割合、製造品出荷額等、年間商品販売額を示したものである。ア〜ウと市名との正しい組合せを、下の①〜⑥のうちから一つ選べ。{mark(START + 2)}</p>
<p class="figtitle">表3</p>
{table(['', '人口増減率<br>2021〜2025年（%）', '65歳以上人口<br>の割合（%）', '製造品出荷額等<br>（億円）', '年間商品販売額<br>（億円）'], q3rows)}
<p class="src">人口は各年12月末現在の住民基本台帳による。65歳以上人口の割合は2025年。製造品出荷額等は2021年、年間商品販売額（卸売業・小売業）は2020年。<br>釧路市の資料により作成。</p>
{choices(['釧路市', '苫小牧市', '帯広市'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問4</span>　カイトさんは、釧路市の北に広がる釧路湿原について調べ、図3を作成し、次の文章にまとめた。文章中の空欄ａとｂに当てはまる語句の組合せとして最も適当なものを、下の①〜④のうちから一つ選べ。{mark(START + 3)}</p>
<p class="figtitle">図3</p>
{fig3svg}
<div class="memo">釧路湿原が広がる低地は、（　ａ　）であり、その後、海岸に砂丘ができて海と隔てられ、川が運ぶ土砂と、枯れた植物が分解されきらずに積もった泥炭によって埋められていった。釧路湿原は、1980年に日本で最初にラムサール条約に登録された。近年、図3中のＰのような湿原の周縁部では、ヨシやスゲの湿原がハンノキの林に変わる範囲が広がっている。これは、（　ｂ　）ことで、湿原が乾燥化したためと考えられている。</div>
<p><b>ａ</b>　Ｘ　約6,000年前に海面が現在より高かった時期に海が入り込んでいた所<br>　　Ｙ　最終氷期に発達した氷河が削ってできた谷</p>
<p><b>ｂ</b>　ｍ　周辺の丘陵や台地で森林の伐採や農地の開発が進み、また川の流路が直線化され、土砂が湿原に流れ込みやすくなった<br>　　ｎ　上流にダムが建設されて、川から湿原に流れ込む土砂がほとんどなくなった</p>
{choices(['ａ', 'ｂ'], grid2(['Ｘ', 'Ｙ'], ['ｍ', 'ｎ']))}
</section>
<p class="src" style="margin-top:32px">統計の出典：気象庁「過去の気象データ」、釧路市「釧路市の水産」「釧路市統計書（令和7年）」。地図：Natural Earth（world-atlas）。図3は模式図。</p>
'''

if __name__ == '__main__':
    write_page(FOLDER, '通し演習15 第2問 釧路市とその周辺の地域調査', body)
    write_key(FOLDER, '第2問　釧路市とその周辺の地域調査', 2, START, [4, 3, 5, 1], [3, 3, 3, 3], [6, 4, 6, 4])
    preview(fig1, 'm15q2_fig1'); preview(fig2(), 'm15q2_fig2'); preview(fig3svg, 'm15q2_fig3')
    if '--check' in sys.argv:
        for y in ('1973', '1977', '1978', '1983', '1987', '1991', '1992', '2010', '2015', '2018', '2021', '2025'):
            q, m = P[y]
            print(y, f'{q / 1e7:.1f}万t', f'{m / 1e8:.0f}億円', f'{m / q:.1f}円/kg')
        print('1978/1977', P['1978'][0] / P['1977'][0])
        mx = max(P, key=lambda y: P[y][1]); print('max value', mx, P[mx][1] / 1e8, 'max/5', P[mx][1] / 5e8)
        print('max qty', max(P, key=lambda y: P[y][0]))
        print('after 2010 max value', max(P[y][1] for y in P if int(y) >= 2010) / 1e8)
        print('iwashi share 2021', SP['2021']['いわし'] / P['2021'][0], '2025', SP['2025']['いわし'] / P['2025'][0])
        for r in q3rows: print(r)
        for c in C: print(c, 'natural', C[c]['birth2024'] - C[c]['death2024'], 'social', C[c]['in2025'] - C[c]['out2025'])
        for r in q1rows: print(r)
