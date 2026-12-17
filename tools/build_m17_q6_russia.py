"""通し演習17 第6問 ロシア（解答番号26〜30）。データ: tools/data/m17_q6_russia.json"""
from m1718_lib import *

D = load('m17_q6_russia.json')
N = D['normals']

# ---- 問1: 地図 Ａ=ムルマンスク, Ｂ=モスクワ, Ｃ=ヤクーツク, Ｄ=ウラジオストク。表 ア=ヤクーツク, イ=ムルマンスク, ウ=ウラジオストク
#      → (ムルマンスクイ, ヤクーツクア, ウラジオストクウ) = ③ ----
map1 = world_maps([{
    'width': 640, 'height': 330, 'extent': [[25, 40], [175, 75]], 'rotate': [-100, 0], 'detail': 110,
    'shaded': [{'id': '643', 'fill': '#d0d0d0'}],
    'points': [{'lon': N[k]['lon'], 'lat': N[k]['lat'], 'label': l, 'dx': dx, 'dy': dy} for k, l, dx, dy in
               [('ムルマンスク', 'Ａ', -14, -8), ('モスクワ', 'Ｂ', -14, -6), ('ヤクーツク', 'Ｃ', 0, -11), ('ウラジオストク', 'Ｄ', 14, -6)]]}])[0]
R1 = [('ア', 'ヤクーツク'), ('イ', 'ムルマンスク'), ('ウ', 'ウラジオストク'), ('Ｂ（モスクワ）', 'モスクワ')]
t1 = table(['', '1月の平均気温（℃）', '7月の平均気温（℃）', '年降水量（mm）', '降水量の最も多い月'],
           [[a, N[k]['temp'][0], N[k]['temp'][6], f"{sum(N[k]['prec']):.0f}", f"{N[k]['prec'].index(max(N[k]['prec'])) + 1}月"] for a, k in R1], 'num')
assert N['ムルマンスク']['temp'][0] > N['ウラジオストク']['temp'][0]

# ---- 問2: オビ川サレハルドの月流量。Ｘ正・Ｙ誤 → ② ----
ob = D['ob']['monthly_m3s']
mon = list(range(1, 13))
g2 = bar_chart([f'{m}' for m in mon], [[v / 1000 for v in ob]], 0, 35, 5, width=520, height=280, ylabel='（千m³/秒）', fills=['#888'], L=60, T=30, B=48)
g2 = g2.replace('</svg>', txt(504, 274, '（月）', size=11, anchor='end') + '</svg>')
assert ob.index(max(ob)) == 5 and ob.index(min(ob)) == 2 and 9 <= max(ob) / min(ob) <= 10
X2 = 'Ｘ　6月の流量は3月の約10倍である。この川では、春から初夏に南の上流部から先に雪や氷がとけ、まだ凍っている下流部で水がせき止められて、洪水が起こりやすい。'
Y2 = 'Ｙ　流量が最も少ない月は、流域の気温が最も低くなる1月である。冬は降水の大部分が雪として地表にたまるため、川に流れ込む水が少なくなる。'

# ---- 問3: 人口ピラミッド（2024年）ア=中国, イ=ロシア, ウ=日本 → (日本ウ, ロシアイ, 中国ア) = ⑥ ----
PY = D['pyramid2024']
pyr = ''.join(pyramid(PY[c]['male'], PY[c]['female'], a, width=220, height=270, vmax=14, step=7) for a, c in [('ア', 'CHN'), ('イ', 'RUS'), ('ウ', 'JPN')])

# ---- 問4: 輸出品目の構成 ア=燃料, イ=食料品, ウ=工業製品 → ① ----
E = D['exports']
cats = [('TX.VAL.FUEL.ZS.UN', 'ア'), ('TX.VAL.FOOD.ZS.UN', 'イ'), ('TX.VAL.MANF.ZS.UN', 'ウ'), ('TX.VAL.MMTL.ZS.UN', '鉱石・金属'), ('TX.VAL.AGRI.ZS.UN', '農産原料')]
rows4 = []
for y in ('2000', '2010', '2021'):
    v = [E[k][y] for k, _ in cats]
    v.append(100 - sum(v))
    rows4.append((f'{y}年', ints100(v)))
g4 = bands(rows4, [n for _, n in cats] + ['その他'], width=620, legend_cols=6)

# ---- 問5: 時差の計算（ウラジオストク13時発、飛行9時間 → モスクワ15時）④ ----
U = D['utc']
arr = (13 + 9 - (U['ウラジオストク'] - U['モスクワ'])) % 24
assert arr == 15
O5 = ['同じ日の22時', '翌日の5時', '同じ日の6時', '同じ日の15時']

body = head(6, 'ロシア', 17, 26, 5, 10, 17)
body += '<p>ロシアに関する次の問い（問１〜５）に答えよ。</p>'
body += f'<h3>問１</h3><p>次の図１中のＡ〜Ｄはロシアの都市を示したものであり、下の表１中のア〜ウは、Ａ、Ｃ、Ｄのいずれかの都市の気候に関する統計である。Ａ、Ｃ、Ｄとア〜ウとの正しい組合せを、下の①〜⑥のうちから一つ選べ。{mark(26)}</p>'
body += figtitle('図１') + map1 + figtitle('表１') + t1 + src('1991〜2020年の平年値。気象庁「世界の地点別平年値」により作成。')
body += choices(['Ａ', 'Ｃ', 'Ｄ'], perm3('ア', 'イ', 'ウ'))
body += f'<h3>問２</h3><p>次の図２は、西シベリアを北へ流れて北極海に注ぐオビ川の、河口に近い観測地点における月平均流量を示したものである。図２から読み取れることやその背景について述べた下の文ＸとＹの正誤の組合せとして正しいものを、下の①〜④のうちから一つ選べ。{mark(27)}</p>'
body += figtitle('図２') + g2 + src('サレハルド地点、1951〜1979年の平均。RivDIS により作成。') + f'<p>{X2}<br>{Y2}</p>'
body += choices(['Ｘ', 'Ｙ'], [['正', '正', '誤', '誤'], ['正', '誤', '正', '誤']])
body += f'<h3>問３</h3><p>次の図３のア〜ウは、日本、ロシア、中国のいずれかの国の2024年の人口ピラミッドである。国名とア〜ウとの正しい組合せを、下の①〜⑥のうちから一つ選べ。{mark(28)}</p>'
body += figtitle('図３') + '<div class="row">' + pyr + '</div>' + src('男女それぞれの人口に占める各年齢階級の割合。最上段は80歳以上。World Bank, World Development Indicators により作成。')
body += choices(['日本', 'ロシア', '中国'], perm3('ア', 'イ', 'ウ'))
body += f'<h3>問４</h3><p>次の図４は、ロシアの輸出額の品目別構成を示したものであり、ア〜ウは燃料、食料品、工業製品のいずれかである。品目名とア〜ウとの正しい組合せを、下の①〜⑥のうちから一つ選べ。{mark(29)}</p>'
body += figtitle('図４') + g4 + src('World Bank, World Development Indicators により作成。')
body += choices(['燃料', '食料品', '工業製品'], perm3('ア', 'イ', 'ウ'))
body += f'<h3>問５</h3><p>ロシアは国土が東西に長く、国内に11の時間帯（標準時）がある。図１中のＤ（ウラジオストク）の標準時は協定世界時（UTC）より10時間、Ｂ（モスクワ）の標準時はUTCより3時間進んでいる。ある日、Ｄを現地時間の13時に出発した航空機が、9時間飛行してＢに到着したとする。到着したときのＢの現地時間として正しいものを、次の①〜④のうちから一つ選べ。ただし、夏時間は考えないものとする。{mark(30)}</p>'
body += opts(O5)

key = {"title": "第6問　ロシア", "dai": 6, "start": 26, "keys": [3, 2, 6, 1, 4], "points": [3, 4, 3, 4, 3], "n": [6, 4, 6, 6, 4]}
write_daimon('m17_q6_russia', '第6問　ロシア', body, key, '.row{display:flex;flex-wrap:wrap;gap:8px;align-items:flex-start}')
check_png([map1, g2, pyr.split('</svg>')[1] + '</svg>', g4], '/tmp/m17/q6.png')
print(rows4, [round(max(PY[c]['male'] + PY[c]['female']), 1) for c in PY])
