"""通し演習15 第5問 欧米の都市の内部構造 — practice/m15_q5_city/ を作る。
データ: tools/data/m15_q5_city.json（Wikipedia の表を WebFetch で読み、手で書き写したもの）
"""
import sys, math
from build_m15m16_lib import *

J = load('m15_q5_city.json')
FOLDER = 'm15_q5_city'
START = 20


# ---------- 問1: 図1 都市の内部構造のモデル（模式図） ----------
def fig1():
    W, H = 660, 300
    o = [svg_open(W, H), PATTERNS]
    fills = {1: '#333', 2: '#999', 3: 'url(#hatch)', 4: 'url(#dots)', 5: '#fff', 6: '#ccc'}
    # 同心円
    cx, cy = 110, 140
    for r, z in ((100, 5), (78, 4), (56, 3), (34, 2), (14, 1)):
        o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fills[z]}" stroke="#000"/>')
    o.append(txt(cx, 268, '同心円地帯モデル', size=13, bold=True))
    # 扇形（セクター）
    cx2 = 330
    sectors = [(0, 40, 3), (40, 80, 4), (80, 130, 5), (130, 160, 4), (160, 200, 2), (200, 250, 3), (250, 300, 4), (300, 360, 5)]
    for a0, a1, z in sectors:
        p = []
        for a in (a0, a1):
            p.append((cx2 + 100 * math.cos(math.radians(a)), cy - 100 * math.sin(math.radians(a))))
        large = 1 if a1 - a0 > 180 else 0
        o.append(f'<path d="M{cx2},{cy} L{p[0][0]:.1f},{p[0][1]:.1f} A100,100 0 {large},0 {p[1][0]:.1f},{p[1][1]:.1f} Z" fill="{fills[z]}" stroke="#000"/>')
    o.append(f'<circle cx="{cx2}" cy="{cy}" r="16" fill="{fills[1]}" stroke="#000"/>')
    # 鉄道（扇形の工業地区に沿う）
    o.append(f'<line x1="{cx2}" y1="{cy}" x2="{cx2 + 100 * math.cos(math.radians(20)):.1f}" y2="{cy - 100 * math.sin(math.radians(20)):.1f}" stroke="#000" stroke-width="2.4" stroke-dasharray="8 3"/>')
    o.append(txt(cx2, 268, '扇形モデル', size=13, bold=True))
    # 多核心
    cx3 = 550
    o.append(f'<circle cx="{cx3}" cy="{cy}" r="100" fill="{fills[5]}" stroke="#000"/>')
    o.append(f'<path d="M{cx3 - 70},{cy - 60} L{cx3 + 10},{cy - 72} L{cx3 + 40},{cy - 20} L{cx3 - 30},{cy + 10} Z" fill="{fills[4]}" stroke="#000"/>')
    o.append(f'<path d="M{cx3 + 10},{cy + 10} L{cx3 + 80},{cy - 10} L{cx3 + 70},{cy + 60} L{cx3 + 20},{cy + 70} Z" fill="{fills[3]}" stroke="#000"/>')
    o.append(f'<path d="M{cx3 - 80},{cy + 20} L{cx3 - 20},{cy + 30} L{cx3 - 30},{cy + 80} L{cx3 - 70},{cy + 60} Z" fill="{fills[2]}" stroke="#000"/>')
    for x, y, z in ((cx3 - 10, cy - 30, 1), (cx3 + 55, cy + 30, 6), (cx3 - 50, cy + 50, 6), (cx3 + 40, cy - 70, 6)):
        o.append(f'<rect x="{x - 9}" y="{y - 9}" width="18" height="18" fill="{fills[z]}" stroke="#000"/>')
    o.append(txt(cx3, 268, '多核心モデル', size=13, bold=True))
    # 凡例
    leg = [(1, '中心業務地区'), (2, '漸移地帯（卸売・軽工業と老朽住宅）'), (3, '工業地区・労働者住宅地区'), (4, '中流階級住宅地区'), (5, '高級住宅地区・通勤者住宅地区'), (6, '副次的な商業・業務の核')]
    o.append('</svg>')
    svg = ''.join(o)
    # 凡例は別の帯に描く
    W2, H2 = 660, 76
    g = [svg_open(W2, H2), PATTERNS]
    for i, (z, s) in enumerate(leg):
        x = 10 + (i % 3) * 218
        y = 10 + (i // 3) * 26
        g.append(f'<rect x="{x}" y="{y}" width="20" height="14" fill="{fills[z]}" stroke="#000"/>' + txt(x + 26, y + 12, s, size=11, anchor='start'))
    g.append(txt(W2 - 6, H2 - 4, '模式図。破線は鉄道などの主要な交通路。', size=10, anchor='end'))
    g.append('</svg>')
    return svg + '<br>' + ''.join(g)


# ---------- 問2: 図2 パリの区（模式図）と表1 ----------
POS = {1: (-0.12, 0.06), 2: (0.0, 0.17), 3: (0.15, 0.12), 4: (0.14, -0.03), 5: (0.04, -0.19), 6: (-0.14, -0.12), 7: (-0.32, -0.02), 8: (-0.3, 0.22),
       9: (-0.05, 0.31), 10: (0.18, 0.32), 11: (0.38, 0.08), 12: (0.5, -0.27), 13: (0.12, -0.46), 14: (-0.16, -0.43), 15: (-0.46, -0.3), 16: (-0.68, 0.05),
       17: (-0.4, 0.46), 18: (0.0, 0.56), 19: (0.4, 0.43), 20: (0.64, 0.12)}


def fig2():
    W, H = 520, 340
    cx, cy, sx, sy = 260, 170, 230, 230
    P = lambda x, y: (cx + x * sx, cy - y * sy)
    o = [svg_open(W, H), PATTERNS]
    o.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{0.86 * sx:.0f}" ry="{0.68 * sy:.0f}" fill="#f2f2f2" stroke="#000" stroke-width="1.4"/>')
    o.append(f'<ellipse cx="{cx + 0.05 * sx:.0f}" cy="{cy - 0.04 * sy:.0f}" rx="{0.56 * sx:.0f}" ry="{0.4 * sy:.0f}" fill="none" stroke="#000" stroke-width="0.9" stroke-dasharray="4 3"/>')
    o.append(f'<ellipse cx="{cx + 0.04 * sx:.0f}" cy="{cy - 0.07 * sy:.0f}" rx="{0.23 * sx:.0f}" ry="{0.16 * sy:.0f}" fill="none" stroke="#000" stroke-width="0.9" stroke-dasharray="4 3"/>')
    # 森林公園
    for (x, y, s) in ((-0.95, 0.02, 'ブローニュの森'), (0.83, -0.33, 'ヴァンセンヌの森')):
        X, Y = P(x, y)
        o.append(f'<ellipse cx="{X:.0f}" cy="{Y:.0f}" rx="30" ry="22" fill="url(#dots)" stroke="#000"/>')
        o.append(txt(X, Y + (36 if x < 0 else -28), s, size=10))
    # セーヌ川
    pts = [P(*p) for p in ((0.95, -0.6), (0.4, -0.2), (0.1, 0.0), (-0.25, 0.08), (-0.55, -0.08), (-0.9, -0.42))]
    o.append('<path d="M' + ' Q'.join([f'{pts[0][0]:.0f},{pts[0][1]:.0f}'] + [f'{a[0]:.0f},{a[1]:.0f} {(a[0] + b[0]) / 2:.0f},{(a[1] + b[1]) / 2:.0f}' for a, b in zip(pts[1:-1], pts[2:])]) + f' L{pts[-1][0]:.0f},{pts[-1][1]:.0f}" fill="none" stroke="#000" stroke-width="3"/>')
    o.append(txt(42, 218, 'セーヌ川', size=10))
    for n, (x, y) in POS.items():
        X, Y = P(x, y)
        o.append(f'<circle cx="{X:.0f}" cy="{Y:.0f}" r="10" fill="#fff" stroke="#000" stroke-width="0.8"/>' + txt(X, Y + 4, n, size=11, bold=True))
    o.append(txt(W - 6, H - 6, '模式図。数字は区の番号。破線はおおよその区の配置の帯を示す。', size=10, anchor='end'))
    o.append('</svg>')
    return ''.join(o)


PA = J['paris']
Q2 = ['パリ中心区（1〜4区）', '8区', '11区', '15区', '16区', '20区']
q2rows = []
for k in Q2:
    v = PA[k]
    peak = v['peak'] if '以前' in v['peak'] else v['peak'] + '年'
    area = f'{v["area"]:.2f}' + ('*' if k == '16区' else '')
    q2rows.append([k, area, f'{v["pop2017"] / 1e4:.1f}', f'{v["dens"]:,}', peak])


# ---------- 問3: 図3 デトロイトの人口 ----------
D = J['detroit']


def fig3():
    return line_chart([('デトロイト市', [(int(y), D[y] / 1e4) for y in D])], 1900, 2020, 0, 200, range(1900, 2021, 20), range(0, 201, 50),
                      width=560, height=280, ylabel='（万人）')


# ---------- 問4: 表2 ----------
US = J['us']
Q4 = [('ア', 'ヒューストン'), ('イ', 'フェニックス'), ('ウ', 'クリーブランド')]  # 正解 ①
q4rows = [[s, f'{US[c]["p2020"] / US[c]["p1950"]:.2f}', f'{US[c]["land2020_km2"]:,.0f}', f'{US[c]["dens2020"]:,}'] for s, c in Q4]

body = header(5, '欧米の都市の内部構造', 20, START, 6, 12, 15) + f'''
<p class="lead">欧米の都市の内部構造とその変化に関する次の問い（問1〜6）に答えよ。</p>

<section>
<p><span class="q">問1</span>　次の図1は、20世紀前半のアメリカ合衆国の都市をもとに考えられた、都市の内部構造の三つのモデルを模式的に示したものである。図1から読み取れることがらについて述べた文として最も適当なものを、下の①〜④のうちから一つ選べ。{mark(START)}</p>
<p class="figtitle">図1</p>
{fig1()}
{opts(['同心円地帯モデルでは、中心業務地区のすぐ外側に高級住宅地区が接し、最も外側に工業地区・労働者住宅地区が広がる。',
       '扇形モデルでは、都市の機能が交通路とは関係なく中心から同心円状に配置され、各地区の幅はほぼ等しい。',
       '扇形モデルでは、工業地区や住宅地区が、鉄道などの交通路に沿って中心から外側へくさび形に伸びている。',
       '多核心モデルでは、中心業務地区は一つで、そのほかに核をもつのは工業地区だけであり、商業・業務の核は郊外に形成されない。'])}
</section>

<section>
<p><span class="q">問2</span>　次の図2はパリ市の区の配置を模式的に示したものであり、表1はパリ市のいくつかの区の面積、人口、人口密度と、人口が最も多かった年を示したものである。図2と表1に関して述べた下の文ａとｂの正誤の組合せとして正しいものを、下の①〜④のうちから一つ選べ。{mark(START + 1)}</p>
<p class="figtitle">図2</p>
{fig2()}
<p class="figtitle">表1</p>
{table(['', '面積（km²）', '人口（万人）', '人口密度（人/km²）', '人口が最も多かった年'], q2rows)}
<p class="src">人口と人口密度は2017年の推計。人口が最も多かった年は1861年以降の国勢調査による。*16区の面積はブローニュの森を含む（森を除くと7.85km²）。Wikipedia（英語版）「Arrondissements of Paris」（INSEE などの資料による）により作成。</p>
<p>ａ　人口が最も多かった年は、中心に近い区ほど早く、外側の区ほど遅い傾向がある。中心部では19世紀後半以降、商業・業務機能が集まり、住宅がオフィスなどに置き換えられたことがその背景にある。</p>
<p>ｂ　8区と16区は、人口密度がほかの区よりも低い。これは、いずれの区も区域の大部分を広い森林公園が占めているためである。</p>
{choices(['ａ', 'ｂ'], grid2(['正', '誤'], ['正', '誤']))}
</section>

<section>
<p><span class="q">問3</span>　次の図3は、アメリカ合衆国のデトロイト市の人口の推移を示したものである。図3から読み取れることがらとその背景について述べた文として<b>適当でないもの</b>を、下の①〜④のうちから一つ選べ。{mark(START + 2)}</p>
<p class="figtitle">図3</p>
{fig3()}
<p class="src">市域の人口。アメリカ合衆国の国勢調査による。</p>
{opts(['1910年から1930年にかけて人口は3倍以上に増えた。これは、自動車工業の発展にともない、国内のほかの地域や国外から多くの労働者が流入したためである。',
       '人口が最も多かったのは1950年であり、2020年の人口はその半分にも満たない。',
       '1950年以降の人口の減少には、自動車工場の郊外や南部などへの移転と、中・高所得層の郊外への転出が関係している。',
       '2010年から2020年にかけては、都心部の再開発が進んだことで人口の減少が止まり、人口は増加に転じた。'])}
</section>

<section>
<p><span class="q">問4</span>　次の表2中のア〜ウは、アメリカ合衆国のヒューストン市、フェニックス市、クリーブランド市のいずれかについて、1950年から2020年にかけての人口の増加倍率、2020年の市の陸地面積と人口密度を示したものである。ア〜ウと都市名との正しい組合せを、下の①〜⑥のうちから一つ選べ。{mark(START + 3)}</p>
<p class="figtitle">表2</p>
{table(['', '人口の増加倍率<br>（2020年÷1950年）', '陸地面積<br>（km²、2020年）', '人口密度<br>（人/km²、2020年）'], q4rows)}
<p class="src">いずれも市域の値。アメリカ合衆国の国勢調査による。</p>
{choices(['ヒューストン', 'フェニックス', 'クリーブランド'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問5</span>　都市の内部の変化について述べた次の文ａとｂの正誤の組合せとして正しいものを、下の①〜④のうちから一つ選べ。{mark(START + 4)}</p>
<p>ａ　ジェントリフィケーションとは、都心周辺の老朽化した住宅地区に、所得の低い移民などが多く移り住むことで、その地区の家賃や地価が下がる現象である。</p>
<p>ｂ　アメリカ合衆国の大都市では、第二次世界大戦後、高速道路網の整備や自動車の普及を背景に、主に所得の低い人々が郊外に移り住んだため、中心都市の周辺部には富裕層の住宅地区が残った。</p>
{choices(['ａ', 'ｂ'], grid2(['正', '誤'], ['正', '誤']))}
</section>

<section>
<p><span class="q">問6</span>　ヨーロッパの都市の整備や再開発について述べた文として<b>適当でないもの</b>を、次の①〜④のうちから一つ選べ。{mark(START + 5)}</p>
{opts(['ロンドンでは、市街地の無秩序な拡大を防ぐために周囲にグリーンベルトが設けられ、その外側に職場と住宅を備えたニュータウンが建設された。',
       'ロンドンのドックランズでは、港湾機能が下流へ移ったあとの跡地に工場が誘致され、重化学工業の工業地区として再開発された。',
       'パリでは、歴史的な景観を守るために旧市街での高層建築が規制され、西郊のラ・デファンス地区に高層のオフィスビルが集められた。',
       'ヨーロッパの多くの都市では、中心部の旧市街に歩行者専用の通りや路面電車が整備され、自動車の乗り入れを制限する取り組みが進められている。'])}
</section>
<p class="src" style="margin-top:32px">統計の出典：Wikipedia（英語版）の各記事（INSEE、U.S. Census Bureau の資料による）。図1・図2は模式図。</p>
'''

if __name__ == '__main__':
    write_page(FOLDER, '通し演習15 第5問 欧米の都市の内部構造', body)
    write_key(FOLDER, '第5問　欧米の都市の内部構造', 5, START, [3, 2, 4, 1, 4, 2], [3, 4, 3, 4, 3, 3], [4, 4, 4, 6, 4, 4])
    a, b = fig1().split('<br>'); preview(a, 'm15q5_fig1'); preview(b, 'm15q5_fig1leg'); preview(fig2(), 'm15q5_fig2'); preview(fig3(), 'm15q5_fig3')
    if '--check' in sys.argv:
        for r in q2rows: print(r)
        for r in q4rows: print(r)
        print('Detroit 1930/1910', D['1930'] / D['1910'], '2020/1950', D['2020'] / D['1950'], '2020/2010', D['2020'] / D['2010'])
