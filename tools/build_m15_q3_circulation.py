"""通し演習15 第3問 大気大循環と降水 — practice/m15_q3_circulation/ を作る。
データ: tools/data/m15_q3_circulation.json（気象庁「世界の地点別平年値」と東京の平年値を WebFetch で読み、手で書き写したもの）
--check で解説用の数値を出す。
"""
import sys
from build_m15m16_lib import *

J = load('m15_q3_circulation.json')['stations']
FOLDER = 'm15_q3_circulation'
START = 9
MON = ['1月', '2月', '3月', '4月', '5月', '6月', '7月', '8月', '9月', '10月', '11月', '12月']


def stats(k):
    v = J[k]
    t = sum(v['t']) / 12
    P = sum(v['p'])
    north = v['lat'] > 0
    summer = sum(v['p'][3:9]) if north else sum(v['p'][:3]) + sum(v['p'][9:])
    sh = summer / P
    r = 20 * (t + 14) if sh >= 0.7 else (20 * t if sh <= 0.3 else 20 * (t + 7))
    cl = 'BW' if P < r / 2 else ('BS' if P < r else '非B')
    return t, P, sh, r, cl


# ---------- 問1: 図1 大気大循環の模式図 ----------
def fig1():
    W, H = 640, 290
    L, R, T, B = 40, 20, 34, 76
    w, h = W - L - R, H - T - B
    X = lambda lat: L + lat / 90 * w
    o = [svg_open(W, H)]
    o.append('<defs><marker id="ah" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6 z" fill="#000"/></marker></defs>')
    ground = T + h
    o.append(f'<line x1="{L}" y1="{ground}" x2="{L + w}" y2="{ground}" stroke="#000" stroke-width="2"/>')
    o.append(f'<line x1="{L}" y1="{T}" x2="{L + w}" y2="{T}" stroke="#888" stroke-width="0.8" stroke-dasharray="4 3"/>')
    o.append(txt(L + w, T - 6, '対流圏の上端（模式）', size=10, anchor='end'))
    # 3つの循環（楕円の輪）
    cells = [(0, 30, '#000', 1), (30, 60, '#000', -1), (60, 90, '#000', 1)]
    for a, b, c, d in cells:
        x0, x1 = X(a) + 8, X(b) - 8
        yt, yb = T + 16, ground - 14
        if d == 1:   # 低緯度側で上昇、高緯度側で下降（地表は高緯度→低緯度）
            path = f'M{x0},{yb} L{x0},{yt} L{x1},{yt} L{x1},{yb} Z'
        else:
            path = f'M{x1},{yb} L{x1},{yt} L{x0},{yt} L{x0},{yb} Z'
        o.append(f'<path d="{path}" fill="none" stroke="#000" stroke-width="1.2" stroke-dasharray="5 3" stroke-linejoin="round"/>')
        # 向きの矢印
        if d == 1:
            o.append(f'<line x1="{x0}" y1="{(yt + yb) / 2 + 14}" x2="{x0}" y2="{(yt + yb) / 2 - 6}" stroke="#000" stroke-width="1.6" marker-end="url(#ah)"/>')
            o.append(f'<line x1="{x1}" y1="{(yt + yb) / 2 - 14}" x2="{x1}" y2="{(yt + yb) / 2 + 6}" stroke="#000" stroke-width="1.6" marker-end="url(#ah)"/>')
        else:
            o.append(f'<line x1="{x1}" y1="{(yt + yb) / 2 + 14}" x2="{x1}" y2="{(yt + yb) / 2 - 6}" stroke="#000" stroke-width="1.6" marker-end="url(#ah)"/>')
            o.append(f'<line x1="{x0}" y1="{(yt + yb) / 2 - 14}" x2="{x0}" y2="{(yt + yb) / 2 + 6}" stroke="#000" stroke-width="1.6" marker-end="url(#ah)"/>')
    # 地表の風（矢印）
    for a, b, d in ((26, 6, 1), (36, 54, 1), (84, 66, 1)):
        o.append(f'<line x1="{X(a)}" y1="{ground - 6}" x2="{X(b)}" y2="{ground - 6}" stroke="#000" stroke-width="2.4" marker-end="url(#ah)"/>')
    # 気圧帯の記号
    for lat, s in ((0, 'Ａ'), (30, 'Ｂ'), (60, 'Ｃ'), (90, 'Ｄ')):
        o.append(lbl(X(lat) if lat < 90 else X(lat) - 12, ground + 22, s, 15))
    for lat in (0, 30, 60, 90):
        o.append(txt(X(lat) if lat < 90 else X(lat) - 4, ground + 42, f'{"赤道" if lat == 0 else f"北緯{lat}度付近" if lat < 90 else "北極"}', size=10))
    o.append(txt(W - 8, H - 6, '模式図。実際の位置や循環の形は季節や地域によって変わる。', size=10, anchor='end'))
    o.append('</svg>')
    return ''.join(o)


# ---------- 図2 地図 ----------
PTS = [('コトヌー', 0, 22), ('ワガドゥーグー', -4, 24), ('ニアメ', 20, -12), ('バマコ', -36, 6), ('ダカール', -10, -12),
       ('ダルエスサラーム', -14, 22), ('アンタナナリボ', 10, 24), ('カサブランカ', 0, -12), ('ハルツーム', 0, -12),
       ('ンジャメナ', 4, 24), ('ケープタウン', 50, 2)]
fig2 = world_map({'width': 560, 'height': 560, 'extent': [[-21, -36], [52, 37]], 'rotate': [-15, 0],
                  'points': [{'lon': J[k]['lon'], 'lat': J[k]['lat'], 'label': k, 'dx': dx, 'dy': dy} for k, dx, dy in PTS],
                  'lines': [{'coords': [[-25, 0], [60, 0]], 'label': ''}]})
fig2 = fig2.replace('font-size="16"', 'font-size="12"')

# ---------- 問2: 雨温図 ア〜ウ ----------
Q2 = [('ア', 'コトヌー'), ('イ', 'ニアメ'), ('ウ', 'ワガドゥーグー')]  # 正解 ②（コトヌー＝ア、ワガドゥーグー＝ウ、ニアメ＝イ）
cg = {s: climograph(J[k]['t'], J[k]['p'], title=s, width=250, height=230, tmin=0, tmax=40, pmax=400) for s, k in Q2}

# ---------- 問3: 表3 ----------
Q3 = [('ア', 'アンタナナリボ'), ('イ', 'ダルエスサラーム'), ('ウ', 'バマコ')]  # 正解 ⑥（バマコ＝ウ、ダルエスサラーム＝イ、アンタナナリボ＝ア）
q3rows = [[s] + [f'{J[k]["p"][m]:.1f}' for m in (0, 3, 6, 9)] + [f'{sum(J[k]["p"]):,.0f}'] for s, k in Q3]

# ---------- 問4: 表4 ----------
Q4 = ['ダカール', 'カサブランカ', 'ケープタウン', 'ハルツーム']


def latstr(v):
    return f'{"北緯" if v > 0 else "南緯"}{abs(v):.1f}度'


q4rows = []
for k in Q4:
    v = J[k]
    mx = max(range(12), key=lambda i: v['p'][i])
    q4rows.append([k, latstr(v['lat']), f'{v["t"][0]:.1f}', f'{v["t"][4]:.1f}', f'{v["t"][6]:.1f}', f'{sum(v["p"]):.0f}', f'{MON[mx]}（{v["p"][mx]:.1f}）'])


# ---------- 問5: 図5 東京とカサブランカの月降水量 ----------
def fig5():
    return line_chart([('東京', [(i + 1, J['東京']['p'][i]) for i in range(12)]),
                       ('カサブランカ', [(i + 1, J['カサブランカ']['p'][i]) for i in range(12)])],
                      0.5, 12.5, 0, 250, range(1, 13), range(0, 251, 50), width=560, height=280, ylabel='（mm）', xlabel='（月）',
                      labels={'東京': (9, 225, -30, -8), 'カサブランカ': (7, 0.6, 0, -14)})


# ---------- 問6: 表6 ----------
Q6 = ['ダカール', 'カサブランカ', 'ハルツーム', 'ンジャメナ']
q6rows = []
for k in Q6:
    t, P, sh, r, cl = stats(k)
    q6rows.append([k, f'{t:.1f}', f'{P:.0f}', f'{sh * 100:.0f}'])
Q6CH = ['ダカールのみ', 'ンジャメナのみ', 'ダカールとンジャメナ', 'ダカールとカサブランカ', 'ハルツームとンジャメナ', 'ダカールとハルツームとンジャメナ']

body = header(3, '大気大循環と降水', 21, START, 6, 12, 15) + f'''
<p class="lead">大気の大循環と世界の降水の分布に関する次の問い（問1〜6）に答えよ。</p>

<section>
<p><span class="q">問1</span>　次の図1は、北半球における大気の大循環を模式的に示したものであり、図1中のＡ〜Ｄは気圧帯を示している。図1に関連することがらについて述べた文として最も適当なものを、下の①〜④のうちから一つ選べ。{mark(START)}</p>
<p class="figtitle">図1</p>
{fig1()}
<p class="src">太い矢印は地表付近を吹く風の南北方向の成分を、破線は大気の循環を示す。</p>
{opts(['Ａの付近では、上昇気流によって積乱雲が発達しやすく、その位置は1年を通じて赤道の上にほぼ固定されている。',
       'Ｂから低緯度側に向かって吹く風は、地球の自転の影響を受けて、北半球では南西から吹く風となる。',
       'Ｂの付近では下降気流が卓越し、その影響を強く受ける回帰線付近の大陸の西部から内陸にかけて、大規模な砂漠が分布する。',
       'Ｃは、高緯度側から吹く寒冷な風と偏西風がぶつかる所にあたり、下降気流が卓越するため、年間を通じて降水が少ない。'])}
</section>

<section>
<p><span class="q">問2</span>　次の図2はアフリカの主な気象観測地点を示したものであり、下の図3中のア〜ウは、図2中のコトヌー、ワガドゥーグー、ニアメのいずれかの地点における月平均気温と月降水量を示したものである。ア〜ウと地点名との正しい組合せを、下の①〜⑥のうちから一つ選べ。{mark(START + 1)}</p>
<p class="figtitle">図2</p>
{fig2}
<p class="src">直線は赤道を示す。</p>
<p class="figtitle">図3</p>
<div class="row">{cg['ア']}{cg['イ']}{cg['ウ']}</div>
<p class="src">棒グラフは月降水量、折れ線グラフは月平均気温。平年値。気象庁の資料により作成。</p>
{choices(['コトヌー', 'ワガドゥーグー', 'ニアメ'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問3</span>　次の表1中のア〜ウは、図2中のバマコ、ダルエスサラーム、アンタナナリボのいずれかの地点における、1月・4月・7月・10月の月降水量と年降水量を示したものである。ア〜ウと地点名との正しい組合せを、下の①〜⑥のうちから一つ選べ。{mark(START + 2)}</p>
<p class="figtitle">表1</p>
{table(['', '1月', '4月', '7月', '10月', '年降水量'], q3rows)}
<p class="src">単位はmm。平年値。気象庁の資料により作成。</p>
{choices(['バマコ', 'ダルエスサラーム', 'アンタナナリボ'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問4</span>　次の表2は、図2中の4地点の気温と降水量を示したものである。表2から読み取れることがらとその背景について述べた文として<b>適当でないもの</b>を、下の①〜④のうちから一つ選べ。{mark(START + 3)}</p>
<p class="figtitle">表2</p>
{table(['', '緯度', '1月の平均<br>気温（℃）', '5月の平均<br>気温（℃）', '7月の平均<br>気温（℃）', '年降水量<br>（mm）', '降水量が最も多い月<br>（mm）'], q4rows)}
<p class="src">平年値。気象庁の資料により作成。</p>
{opts(['カサブランカとケープタウンは、いずれも最も降水量が多い月がその半球の冬にあたる。これは、冬に亜熱帯高圧帯が低緯度側へ移り、偏西風の影響で前線や低気圧が通過しやすくなるためである。',
       'ハルツームでは、年降水量の大部分が7〜9月に集中している。これは、この時期に熱帯収束帯（赤道低圧帯）が北上し、湿った空気が流れ込んで上昇気流が生じるためである。',
       'ダカールは、ほぼ同じ緯度にあるハルツームと比べて、5月の平均気温が10℃以上低い。これには、沖合を寒流が流れ、海岸付近で冷たい海水がわき上がっていることが関係している。',
       'ケープタウンでは、12〜2月の降水量が少ない。これは、この時期に熱帯収束帯（赤道低圧帯）が南下してきて、その影響で下降気流が卓越するためである。'])}
</section>

<section>
<p><span class="q">問5</span>　次の図4は、ほぼ同じ緯度にある東京とカサブランカの月降水量を示したものである。両地点の降水の違いについて述べた下の文章中の空欄ａとｂに当てはまる語句の組合せとして最も適当なものを、下の①〜④のうちから一つ選べ。{mark(START + 4)}</p>
<p class="figtitle">図4</p>
{fig5()}
<p class="src">平年値。気象庁の資料により作成。</p>
<div class="memo">夏には、北大西洋と北太平洋の亜熱帯高圧帯の上に高気圧が発達する。大陸の西岸にあるカサブランカは、北大西洋の高気圧の（　ａ　）にあたり、下降気流と北寄りの乾いた風に覆われるため、夏の降水はほとんどない。これに対して、大陸の東岸にある東京では、夏に北太平洋の高気圧から南寄りの湿った風が吹き込み、梅雨前線の影響もあって降水が多い。さらに、東京の月降水量が9月と10月に特に多いのは、（　ｂ　）ためである。</div>
<p><b>ａ</b>　Ｘ　東の縁　　Ｙ　西の縁</p>
<p><b>ｂ</b>　ｍ　秋雨前線が停滞し、台風が接近・通過することも多い<br>　　ｎ　大陸から北西の季節風が吹き始め、日本海を渡る間に水蒸気を含む</p>
{choices(['ａ', 'ｂ'], grid2(['Ｘ', 'Ｙ'], ['ｍ', 'ｎ']))}
</section>

<section>
<p><span class="q">問6</span>　ケッペンの気候区分では、年平均気温 <i>t</i>（℃）と年降水量の季節配分から乾燥限界 <i>r</i>（mm）を求め、年降水量が <i>r</i> 未満の地点を乾燥帯（Ｂ）とする。そのうち年降水量が <i>r</i> の2分の1未満の地点を砂漠気候（BW）、<i>r</i> の2分の1以上 <i>r</i> 未満の地点をステップ気候（BS）とする。<i>r</i> は次の式で求める。</p>
<div class="memo">夏の半年に年降水量の70%以上が降る地点：<i>r</i>＝20（<i>t</i>＋14）<br>冬の半年に年降水量の70%以上が降る地点：<i>r</i>＝20<i>t</i><br>それ以外の地点：<i>r</i>＝20（<i>t</i>＋7）<br>（夏の半年は北半球では4〜9月、冬の半年は10〜3月）</div>
<p>次の表3は、図2中の4地点について、年平均気温、年降水量、夏の半年の降水量が年降水量に占める割合を示したものである。上の基準でステップ気候（BS）に区分される地点をすべて選んだものとして正しいものを、下の①〜⑥のうちから一つ選べ。{mark(START + 5)}</p>
<p class="figtitle">表3</p>
{table(['', '年平均気温（℃）', '年降水量（mm）', '夏の半年の降水量の割合（%）'], q6rows)}
<p class="src">平年値。気象庁の資料により作成。</p>
{opts(Q6CH)}
</section>
<p class="src" style="margin-top:32px">統計の出典：気象庁「世界の地点別平年値」「過去の気象データ」。地図：Natural Earth（world-atlas）。図1は模式図。</p>
'''

if __name__ == '__main__':
    write_page(FOLDER, '通し演習15 第3問 大気大循環と降水', body, extra_style='.row{display:flex;flex-wrap:wrap;gap:6px}')
    write_key(FOLDER, '第3問　大気大循環と降水', 3, START, [3, 2, 6, 4, 1, 3], [3, 4, 3, 4, 3, 4], [4, 6, 6, 4, 4, 6])
    preview(fig1(), 'm15q3_fig1'); preview(fig2, 'm15q3_fig2'); preview(fig5(), 'm15q3_fig5')
    preview(cg['ア'] , 'm15q3_cgA'); preview(cg['イ'], 'm15q3_cgB'); preview(cg['ウ'], 'm15q3_cgC')
    if '--check' in sys.argv:
        for k in J:
            if k == '東京':
                continue
            t, P, sh, r, cl = stats(k)
            print(k, f't={t:.2f} P={P:.1f} summer={sh * 100:.1f}% r={r:.1f} r/2={r / 2:.1f} {cl}')
        for r in q3rows: print(r)
        for r in q4rows: print(r)
        for k in ('ハルツーム',):
            print('Jul-Sep share', sum(J[k]['p'][6:9]) / sum(J[k]['p']))
        print('Dakar-Khartoum May', J['ハルツーム']['t'][4] - J['ダカール']['t'][4])
        for k in ('コトヌー', 'ワガドゥーグー', 'ニアメ'):
            p = J[k]['p']; print(k, 'months>=50', sum(1 for x in p if x >= 50), 'annual', sum(p), 'max T', max(J[k]['t']), MON[J[k]['t'].index(max(J[k]['t']))])
        print('Tokyo Sep+Oct', J['東京']['p'][8] + J['東京']['p'][9], 'Casa JJA', sum(J['カサブランカ']['p'][5:8]))
