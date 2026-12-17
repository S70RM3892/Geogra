"""通し演習17 第3問 乾燥地形と砂漠化（解答番号9〜14）。データ: tools/data/m17_q3_arid.json"""
import math
from m1718_lib import *

D = load('m17_q3_arid.json')
N = D['normals']


# ---- 問1: 乾燥地形の模式図（Ａ=メサ, Ｂ=ワジ, Ｃ=扇状地, Ｄ=塩湖）。適当でないもの ③ ----
def fig1():
    W, H = 640, 300
    o = svg_open(W, H) + PATTERNS
    base = 250
    # 遠景の山地（右）
    o += '<path d="M440,250 L470,140 L500,110 L530,70 L560,95 L600,60 L640,80 L640,250 Z" fill="#bbb" stroke="#000" stroke-width="1"/>'
    # 扇状地（山麓）
    o += '<path d="M380,250 Q420,236 450,200 L470,190 L490,250 Z" fill="url(#dots)" stroke="#000" stroke-width="0.9"/>'
    o += '<path d="M470,190 Q520,200 540,250 L480,250 Z" fill="url(#dots)" stroke="#000" stroke-width="0.9"/>'
    # 盆地の塩湖
    o += '<ellipse cx="330" cy="248" rx="52" ry="7" fill="#fff" stroke="#000" stroke-width="1.2"/>'
    for x in range(290, 372, 9):
        o += f'<path d="M{x},246 l3,-3 l3,3" fill="none" stroke="#000" stroke-width="0.7"/>'
    # メサ（硬い岩層が上にのる卓状の台地）とビュート
    o += '<path d="M20,250 L40,150 L170,150 L190,250 Z" fill="#ddd" stroke="#000" stroke-width="1"/>'
    o += rect(40, 140, 130, 12, '#444', '#000', 1)
    o += '<path d="M220,250 L232,190 L258,190 L270,250 Z" fill="#ddd" stroke="#000" stroke-width="1"/>' + rect(232, 182, 26, 9, '#444', '#000', 1)
    for y in (175, 200, 225):
        o += line(30 + (250 - y) * 0.0, y, 182, y, '#888', 0.5, '4 3')
    o += line(0, base, W, base, '#000', 1.2)
    o += '<path d="M0,250 L640,250 L640,300 L0,300 Z" fill="url(#hatch)" opacity="0.35"/>'
    # ワジ（涸れ谷）：地表を刻む谷
    o += '<path d="M192,250 L203,268 L218,268 L228,250 Z" fill="#fff" stroke="#000" stroke-width="1"/>'
    o += line(205, 266, 216, 266, '#000', 1.4, '4 3')
    o += lbl(105, 128, 'Ａ', 15) + lbl(210, 290, 'Ｂ', 15) + lbl(455, 182, 'Ｃ', 15) + lbl(330, 232, 'Ｄ', 15)
    o += txt(560, 285, '模式図（架空の地形）', size=11)
    o += rect(40, 14, 210, 46, '#fff', '#000', 0.8) + rect(50, 24, 22, 10, '#444', '#000', 0.8) + txt(80, 33, '侵食に強い硬い岩層', size=11, anchor='start')
    o += line(50, 50, 72, 50, '#000', 1.4, '6 4') + txt(80, 54, 'ふだん水のない谷', size=11, anchor='start')
    return o + '</svg>'


Q1 = ['Ａは、上部の硬い岩層が侵食から残されてできた、頂上が平らなテーブル状の台地で、メサとよばれる。Ａがさらに侵食されて小さくなると、その右にあるようなビュートになる。',
      'Ｂはワジとよばれる涸れ谷で、ふだんは水が流れないが、まれな豪雨の際には急な出水が起こるため、そこにテントを張ったり宿営したりするのは危険である。',
      'Ｄの塩湖は、周囲の山地から流れ込んだ水が川となって海へ流れ出し続けるため、湖水の塩分が濃くなりにくい。',
      'Ｃの扇状地は山地から運ばれた砂礫が山麓に堆積してできたもので、その末端付近では地下水が得やすく、オアシスの集落が立地することがある。']

# ---- 問2: 地図 Ａ=リマ, Ｂ=カシュガル, Ｃ=リヤド。雨温図 ア=リヤド, イ=リマ, ウ=カシュガル。Ｂ＝ウ・Ｙ → ⑧ ----
map2 = world_maps([{
    'width': 640, 'height': 330, 'detail': 110, 'rotate': [-10, 0],
    'points': [{'lon': -77.03, 'lat': -12.05, 'label': 'Ａ', 'dx': -16, 'dy': -4}, {'lon': 75.98, 'lat': 39.47, 'label': 'Ｂ', 'dx': 0, 'dy': -11},
               {'lon': 46.72, 'lat': 24.69, 'label': 'Ｃ', 'dx': -14, 'dy': -6}]}])[0]
C2 = [('ア', 'リヤド'), ('イ', 'リマ'), ('ウ', 'カシュガル')]
cl2 = ''.join(climograph(N[k]['temp'], N[k]['prec'], title=a, width=250, height=230, tmin=-10, tmax=40, pmax=100) for a, k in C2)
X2 = ['Ｘ　沖合を流れる寒流によって下層の大気が冷やされ、上昇気流が生じにくい。',
      'Ｙ　海から遠く、周囲を高い山脈に囲まれていて、湿った空気が届きにくい。',
      'Ｚ　亜熱帯高圧帯（中緯度高圧帯）の下降気流の影響を一年中受けやすい。']

# ---- 問3: ニジェール川 Ｐ=クリコロ（バマコ付近）, Ｑ=ディレ（トンブクトゥ付近）。正解 ① ----
F = D['flow']
fP, fQ = F['Koulikoro']['monthly_m3s'], F['Dire']['monthly_m3s']
meanP, meanQ = sum(fP) / 12, sum(fQ) / 12
pB, pT = sum(N['バマコ']['prec']), sum(N['トンブクトゥ']['prec'])
assert meanQ < meanP and fP.index(max(fP)) == 8 and fQ.index(max(fQ)) in (10, 11) and fP.index(min(fP)) == 3
assert pT < 200 < 900 < pB
map3 = world_maps([{
    'width': 520, 'height': 330, 'projection': 'mercator', 'extent': [[-13.0, 8.5], [4.0, 19.5]], 'detail': 10,
    'lines': [{'coords': D['niger_line'], 'label': ''}],
    'points': [{'lon': F['Koulikoro']['lon'], 'lat': F['Koulikoro']['lat'], 'label': 'Ｐ', 'dx': -14, 'dy': -6},
               {'lon': F['Dire']['lon'], 'lat': F['Dire']['lat'], 'label': 'Ｑ', 'dx': 0, 'dy': -11}]}])[0]
mon = list(range(1, 13))
g3 = line_chart(mon, [{'name': 'Ｐ', 'values': fP, 'mk': 'ci'}, {'name': 'Ｑ', 'values': fQ, 'mk': 'osq', 'dash': '6 3'}],
                0, 6000, 1000, width=420, height=290, ylabel='（m³/秒）', xlabel='（月）', xticks=mon,
                labels=[('Ｐ', 9, 5130, 18, -2), ('Ｑ', 12, 2056, -6, -12)])
t3 = table(['地点', '年降水量（mm）', '最も降水の多い月'],
           [['バマコ（Ｐ付近）', f'{pB:,.0f}', f"{N['バマコ']['prec'].index(max(N['バマコ']['prec'])) + 1}月"],
            ['トンブクトゥ（Ｑ付近）', f'{pT:,.0f}', f"{N['トンブクトゥ']['prec'].index(max(N['トンブクトゥ']['prec'])) + 1}月"]], 'num')
Q3 = ['Ｑ付近は年降水量が200mmに満たない乾燥地域であるが、上流の降水の多い地域から水が流れてくるため、ニジェール川は一年中涸れることがない。',
      'ＱでＰより流量の最も多い月が遅いのは、Ｑ付近の雨季がＰ付近の雨季より遅い時期に訪れるためである。',
      'ＰとＱの間では支流が合流するため、Ｑの年平均流量はＰの年平均流量より多い。',
      'Ｐで流量が最も少ない月は、Ｐ付近で降水量が最も少ない12〜2月の中にある。']

# ---- 問4: ニジェールの指数（1990年＝100）ア=穀物収穫面積, イ=人口, ウ=穀物生産量 → 人口イ・生産量ウ・面積ア = ④ ----
W4 = D['wdi_ner']
yrs = list(range(1990, 2025))
pop = [W4['SP.POP.TOTL'][str(y)] for y in yrs]
area = [W4['AG.LND.CREL.HA'][str(y)] for y in yrs]
prod = [W4['AG.LND.CREL.HA'][str(y)] * W4['AG.YLD.CREL.KG'][str(y)] / 1000 for y in yrs]
idx = lambda s: [v / s[0] * 100 for v in s]
I = {'人口': idx(pop), '生産量': idx(prod), '面積': idx(area)}
S4 = [('ア', '面積', '', 'tri'), ('イ', '人口', '', 'ci'), ('ウ', '生産量', '5 3', 'osq')]
g4 = line_chart(yrs, [{'name': a, 'values': I[k], 'dash': d, 'mk': m, 'every': 5} for a, k, d, m in S4], 0, 350, 50,
                width=600, height=330, ylabel='（指数）', xticks=[1990, 1995, 2000, 2005, 2010, 2015, 2020, 2024],
                labels=[('ア', 2024, I['面積'][-1], 14, 5), ('イ', 2024, I['人口'][-1], 14, 5), ('ウ', 2024, I['生産量'][-1], 14, 12)])
end = {k: round(v[-1]) for k, v in I.items()}
assert end['人口'] > end['生産量'] > end['面積']

# ---- 問5: 塩類集積の模式図。最も適当なもの ② ----
def fig5():
    W, H = 640, 260
    o = svg_open(W, H) + PATTERNS
    for i, (ttl, wt) in enumerate([('灌漑を始める前', 205), ('排水路のないまま灌漑を続けた後', 120)]):
        x0 = 20 + i * 320
        o += txt(x0 + 140, 20, ttl, size=13, bold=True)
        o += rect(x0, 60, 280, 180, '#f2f2f2', '#000', 1)
        o += f'<rect x="{x0}" y="{wt}" width="280" height="{240 - wt}" fill="url(#hatch)" opacity="0.5"/>'
        o += line(x0, wt, x0 + 280, wt, '#000', 1.6, '8 4') + txt(x0 + 276, wt - 5, '地下水面', size=11, anchor='end')
        o += line(x0, 60, x0 + 280, 60, '#000', 1.6)
        if i == 1:
            o += rect(x0, 54, 280, 6, '#fff', '#000', 1) + txt(x0 + 60, 50, '塩類がたまった層', size=11)
            for xx in range(x0 + 40, x0 + 260, 50):
                o += f'<path d="M{xx},{wt - 4} L{xx},68" stroke="#000" stroke-width="1.1" marker-end="url(#ar5)"/>'
                o += f'<path d="M{xx + 18},52 L{xx + 18},30" stroke="#000" stroke-width="1.1" stroke-dasharray="3 2" marker-end="url(#ar5)"/>'
            o += txt(x0 + 210, 40, '蒸発', size=11) + txt(x0 + 140, 100, '土壌中の水が毛管現象で上昇', size=11)
        else:
            o += txt(x0 + 140, 150, '（地表から深い）', size=11)
    o = o.replace('<rect width="640"', '<defs><marker id="ar5" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#000"/></marker></defs><rect width="640"', 1)
    return o + txt(560, 256, '模式図', size=10) + '</svg>'


Q5 = ['図の右のように地下水面が上昇したのは、灌漑を始めた後に地域の降水量が増えたためと考えられる。',
      '塩類集積は、蒸発量が降水量を上回る乾燥・半乾燥地域で、排水を十分に行わずに灌漑を続けた農地で起こりやすい。',
      '塩類が集積した農地では、灌漑をやめて数年間放置すれば、蒸発によって塩類が地表から取り除かれる。',
      '塩類集積は、地表の塩類が風で運ばれる現象なので、防風林を植えることが最も効果的な対策である。']

# ---- 問6: ケッペンの乾燥限界の計算。ア=ウランバートル, イ=テヘラン, ウ=リヤド → (BS, BS, BW) = ⑤ ----
def koppen(t, p, south=False):
    T, P = sum(t) / 12, sum(p)
    summer = sum(p[3:9]) if not south else sum(p[:3]) + sum(p[9:])
    sh = summer / P
    lim = 20 * (T + 14) if sh >= 0.7 else (20 * T if sh <= 0.3 else 20 * (T + 7))
    cls = '非Ｂ' if P >= lim else ('ＢＳ' if P >= lim / 2 else 'ＢＷ')
    return T, P, sh, lim, cls


S6 = [('ア', 'ウランバートル'), ('イ', 'テヘラン'), ('ウ', 'リヤド')]
K6 = {a: koppen(N[k]['temp'], N[k]['prec']) for a, k in S6}
assert [K6[a][4] for a in 'アイウ'] == ['ＢＳ', 'ＢＳ', 'ＢＷ']
# 規則を一つ忘れたときの判定（誤答の根拠）
assert 20 * (K6['ア'][0] + 7) < K6['ア'][1]                      # 夏雨の規則を使わないとアは非Ｂ
assert K6['イ'][1] < 20 * (K6['イ'][0] + 7) / 2                  # 冬雨の規則を使わないとイはＢＷ
t6 = table(['地点', '年平均気温（℃）', '年降水量（mm）', '4〜9月の降水量の割合（%）'],
           [[a, f'{K6[a][0]:.1f}', f'{K6[a][1]:.1f}', f'{K6[a][2] * 100:.1f}'] for a, _ in S6], 'num')
OPT6 = [('非Ｂ', 'ＢＳ', 'ＢＷ'), ('ＢＳ', 'ＢＷ', 'ＢＷ'), ('非Ｂ', 'ＢＷ', 'ＢＷ'), ('ＢＷ', 'ＢＳ', 'ＢＷ'), ('ＢＳ', 'ＢＳ', 'ＢＷ'), ('ＢＳ', 'ＢＳ', 'ＢＳ')]
assert OPT6.index(('ＢＳ', 'ＢＳ', 'ＢＷ')) == 4

body = head(3, '乾燥地形と砂漠化', 21, 9, 6, 12, 17)
body += '<p>乾燥地域の自然環境と人々の生活に関する次の問い（問１〜６）に答えよ。</p>'
body += f'<h3>問１</h3><p>次の図１は、乾燥地域にみられる地形を模式的に示したものである。図１中のＡ〜Ｄについて述べた文として<u>適当でないもの</u>を、次の①〜④のうちから一つ選べ。{mark(9)}</p>'
body += figtitle('図１') + fig1() + opts(Q1)
body += f'<h3>問２</h3><p>次の図２中のＡ〜Ｃは乾燥気候がみられる地点を示したものであり、下のア〜ウの図はＡ〜Ｃのいずれかの地点の月平均気温と月降水量を示したものである。また、下の文Ｘ〜Ｚは、Ａ〜Ｃのいずれかの地点で降水が少ない主な理由を述べたものである。Ｂに該当する図と文との組合せとして最も適当なものを、下の①〜⑨のうちから一つ選べ。{mark(10)}</p>'
body += figtitle('図２') + map2 + '<div class="row">' + cl2 + '</div>' + src('気象庁「世界の地点別平年値」、NOAA GHCN-Daily により作成。1991〜2020年の平年値。')
body += '<p>' + '<br>'.join(X2) + '</p>'
body += vchoices(['図', '文'], [[a, x] for a in 'アイウ' for x in 'ＸＹＺ'])
body += f'<h3>問３</h3><p>次の図３は、西アフリカを流れるニジェール川と、川沿いの観測地点Ｐ・Ｑを示したものである。図４はＰとＱにおける月平均流量を、表１はＰ・Ｑ付近の都市の降水量を示したものである。図３・図４と表１から読み取れることやその背景について述べた文として最も適当なものを、下の①〜④のうちから一つ選べ。{mark(11)}</p>'
body += '<div class="row"><div>' + figtitle('図３') + map3 + '</div><div>' + figtitle('図４') + g3 + '</div></div>'
body += src('図４は1951〜1979年の各月の平均。RivDIS により作成。') + figtitle('表１') + t3 + src('気象庁「世界の地点別平年値」（1991〜2020年）により作成。')
body += opts(Q3)
body += f'<h3>問４</h3><p>サハラ砂漠の南縁に広がるサヘル地域では、人口の増加と砂漠化の関係が注目されている。次の図５は、サヘル地域に位置するニジェールにおける人口、穀物生産量、穀物の収穫面積の推移を、1990年を100とした指数で示したものである。人口、穀物生産量、穀物の収穫面積と図５中のア〜ウとの正しい組合せを、下の①〜⑥のうちから一つ選べ。{mark(12)}</p>'
body += figtitle('図５') + g4 + src('World Bank, World Development Indicators により作成。1990年の値を100とした指数。穀物生産量は収穫面積と単位面積当たり収量の積。')
body += choices(['人口', '穀物生産量', '穀物の収穫面積'], perm3('ア', 'イ', 'ウ'))
body += f'<h3>問５</h3><p>乾燥地域の灌漑農地では、土壌の塩類集積が問題になることがある。次の図６は、その仕組みを模式的に示したものである。図６に関連することがらについて述べた文として最も適当なものを、次の①〜④のうちから一つ選べ。{mark(13)}</p>'
body += figtitle('図６') + fig5() + opts(Q5)
body += f'<h3>問６</h3><p>ケッペンの気候区分では、年降水量が下の注に示す乾燥限界より少ない地点を乾燥帯（Ｂ）とし、そのうち年降水量が乾燥限界の半分以上の地点をステップ気候（ＢＳ）、半分未満の地点を砂漠気候（ＢＷ）とする。次の表２は、北半球の3地点ア〜ウの気候の統計を示したものである。ア〜ウの気候区分の正しい組合せを、下の①〜⑥のうちから一つ選べ。{mark(14)}</p>'
body += figtitle('表２') + t6 + src('気象庁「世界の地点別平年値」（1991〜2020年）により作成。')
body += ('<p class="small">注）年平均気温を <i>t</i>（℃）とすると、乾燥限界（mm）は次のとおり。<br>'
         '・夏の半年（北半球では4〜9月）の降水量が年降水量の70%以上の地点：20（<i>t</i>＋14）<br>'
         '・夏の半年の降水量が年降水量の30%以下の地点（冬に雨が多い地点）：20<i>t</i><br>'
         '・それ以外の地点：20（<i>t</i>＋7）</p>')
body += vchoices(['ア', 'イ', 'ウ'], [list(r) for r in OPT6])

key = {"title": "第3問　乾燥地形と砂漠化", "dai": 3, "start": 9, "keys": [3, 8, 1, 4, 2, 5], "points": [3, 4, 3, 4, 3, 4], "n": [4, 9, 4, 6, 4, 6]}
html_body = body
out = write_daimon('m17_q3_arid', '第3問　乾燥地形と砂漠化', body, key, '.row{display:flex;flex-wrap:wrap;gap:8px;align-items:flex-start}')
check_png([fig1(), map2, cl2.split('</svg>')[0] + '</svg>', map3, g3, g4, fig5()], '/tmp/m17/q3.png')
print({a: [round(x, 1) if isinstance(x, float) else x for x in v] for a, v in K6.items()}, end, round(meanP), round(meanQ), pB, pT)
