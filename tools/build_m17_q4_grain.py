"""通し演習17 第4問 穀物の生産と貿易（解答番号15〜19）。データ: tools/data/m17_q4_grain.json"""
from m1718_lib import *

D = load('m17_q4_grain.json')

# ---- 問1: 三大穀物の生産上位3か国の割合（2022年）。ア=とうもろこし, イ=小麦, ウ=米 → (小麦イ, 米ウ, とうもろこしア) = ④ ----
P = D['prod2022_mt']
B1 = [('ア', 'maize'), ('イ', 'wheat'), ('ウ', 'rice')]


def fig1():
    W, L, R, rowH, gap, T = 640, 50, 110, 34, 22, 46
    w = W - L - R
    H = T + 3 * (rowH + gap) + 30
    o = svg_open(W, H) + PATTERNS
    fills = ['#333', '#888', '#c8c8c8', '#fff']
    tf = ['#fff', '#fff', '#000', '#000']
    for i, name in enumerate(['1位', '2位', '3位', 'その他']):
        o += rect(L + i * 110, 10, 20, 13, fills[i], '#000', 0.8) + txt(L + i * 110 + 26, 21, name, size=12, anchor='start')
    o += txt(W - 10, T - 6, '世界計（億t）', size=11, anchor='end')
    y = T
    shares = {}
    for a, k in B1:
        tot = P[k]['world']
        vals = [v / tot * 100 for _, v in P[k]['top']]
        vals.append(100 - sum(vals))
        shares[k] = [round(v, 1) for v in vals]
        o += txt(L - 12, y + rowH / 2 + 6, a, size=16, anchor='end', bold=True)
        x = L
        for i, v in enumerate(vals):
            bw = v / 100 * w
            o += rect(x, y, bw, rowH, fills[i], '#000', 0.8)
            lab = (P[k]['top'][i][0] if i < 3 else '')
            if v < 10:
                o += txt(x + bw / 2, y - 3, lab, size=10) + txt(x + bw / 2, y + 22, f'{v:.1f}', size=11, fill=tf[i])
            else:
                o += txt(x + bw / 2, y + 14, lab, size=11, fill=tf[i]) + txt(x + bw / 2, y + 28, f'{v:.1f}', size=11, fill=tf[i])
            x += bw
        o += txt(W - 30, y + rowH / 2 + 5, f'{tot / 100:.1f}', size=13, anchor='end')
        y += rowH + gap
    for v in range(0, 101, 20):
        o += line(L + v / 100 * w, y - 8, L + v / 100 * w, y - 4) + txt(L + v / 100 * w, y + 8, v, size=10)
    o += txt(L + w, y + 22, '（%）', size=10, anchor='end')
    return o + '</svg>', shares


svg1, SH1 = fig1()

# ---- 問2: 小麦（2024年）ア=ロシア, イ=アメリカ, ウ=カナダ → (カナダウ, ロシアア, アメリカイ) = ⑤ ----
W2 = D['wheat2024']
pop = D['pop2024']
R2 = [('ア', 'RUS'), ('イ', 'USA'), ('ウ', 'CAN')]
ex = {c: W2['export_mt'][c] / W2['prod_mt'][c] * 100 for _, c in R2}
pc = {c: W2['prod_mt'][c] * 1e9 / pop[c] for _, c in R2}
assert max(ex['RUS'], ex['USA']) / min(ex['RUS'], ex['USA']) < 1.10
t2 = table(['', '輸出量÷生産量（%）', '1人当たり生産量（kg）'], [[a, f'{ex[c]:.1f}', f'{pc[c]:.0f}'] for a, c in R2], 'num')

# ---- 問3: 穀物の収穫面積と単収（2020〜2022年平均）。ア=カザフスタン, イ=アメリカ, ウ=インド → (アメリカイ, インドウ, カザフスタンア) = ④ ----
C = D['cereal']
avg = lambda d: sum(d.values()) / len(d)
pts = {c: (avg(v['area']) / 1e4, avg(v['yld'])) for c, v in C.items()}
NAME = {'JPN': '日本', 'CHN': '中国', 'RUS': 'ロシア', 'BRA': 'ブラジル'}
HID = {'KAZ': 'ア', 'USA': 'イ', 'IND': 'ウ'}
pl = []
off = {'JPN': (0, -12), 'CHN': (-26, -10), 'RUS': (30, 4), 'BRA': (-34, 4), 'KAZ': (0, -12), 'USA': (16, -10), 'IND': (-16, -10)}
for c, (x, y) in pts.items():
    pl.append((x, y, HID.get(c, NAME.get(c)), 'ci' if c in HID else 'osq', *off[c]))
g3 = scatter(pl, 100, 20000, None, 0, 9000, 1000, width=560, height=400, logx=True,
             xlabel='穀物の収穫面積（万ha、対数目盛）', ylabel='穀物の単位面積当たり収量（kg/ha）', xticks=[100, 200, 500, 1000, 2000, 5000, 10000, 20000])
assert abs(pts['CHN'][0] / pts['IND'][0] - 1) < 0.05

# ---- 問4: ウクライナの輸出（2005・2013・2021年）。Ｘ正・Ｙ誤 → ② ----
E = D['exports']['UKR']
yrs = ['2005', '2013', '2021']
t4 = table(['', '輸出総額（億ドル）', '食料品の割合（%）', '工業製品の割合（%）'],
           [[f'{y}年', f"{E['TX.VAL.MRCH.CD.WT'][y] / 1e8:,.0f}", f"{E['TX.VAL.FOOD.ZS.UN'][y]:.1f}", f"{E['TX.VAL.MANF.ZS.UN'][y]:.1f}"] for y in yrs], 'num')
food = {y: E['TX.VAL.MRCH.CD.WT'][y] * E['TX.VAL.FOOD.ZS.UN'][y] / 100 / 1e8 for y in yrs}
assert E['TX.VAL.FOOD.ZS.UN']['2021'] / E['TX.VAL.FOOD.ZS.UN']['2005'] > 3 and food['2021'] > food['2005'] * 5
X4 = 'Ｘ　輸出に占める食料品の割合は2005年から2021年にかけて3倍以上になり、2021年には工業製品の割合とほぼ並んだ。黒土（チェルノーゼム）の広がる平原で生産された小麦やとうもろこしが、黒海の港から輸出されている。'
Y4 = 'Ｙ　食料品の割合が高まったのは、輸出総額が減少する中で工業製品の輸出が落ち込んだためで、食料品の輸出額そのものは2005年から2021年にかけて減少した。'

# ---- 問5: 穀物の用途と貿易。最も適当なもの ① ----
Q5 = ['アメリカ合衆国では、国内で消費されるとうもろこしの約4割が家畜の飼料に向けられており、とうもろこしはバイオエタノールの原料としても利用されている。',
      '米は主食として多くの国で消費されるため、生産量の約半分が国境を越えて取引されており、三大穀物の中で国際的に取引される割合が最も高い。',
      '中国は人口が多いため、2000年代初めから一貫して世界最大の米の輸入国であり、近年では米の輸出国に転じている。',
      '小麦の生産量が世界最大の中国は、国内の需要を大きく上回る量を生産しており、2024年には小麦の輸出量が世界最大となった。']

body = head(4, '穀物の生産と貿易', 17, 15, 5, 10, 17)
body += '<p>穀物の生産と貿易に関する次の問い（問１〜５）に答えよ。</p>'
body += f'<h3>問１</h3><p>次の図１は、小麦、米、とうもろこしのいずれかについて、2022年の生産量の上位3か国が世界の生産量に占める割合と、世界の生産量を示したものである。小麦、米、とうもろこしと図１中のア〜ウとの正しい組合せを、下の①〜⑥のうちから一つ選べ。{mark(15)}</p>'
body += figtitle('図１') + svg1 + src('FAOSTAT により作成。米は籾の重量。')
body += choices(['小麦', '米', 'とうもろこし'], perm3('ア', 'イ', 'ウ'))
body += f'<h3>問２</h3><p>次の表１は、小麦の輸出量が世界の上位4位までに入る国のうち、アメリカ合衆国、カナダ、ロシアについて、2024年の小麦の輸出量を生産量で割った値と、国民1人当たりの小麦の生産量を示したものである。表１中のア〜ウと国名との正しい組合せを、下の①〜⑥のうちから一つ選べ。{mark(16)}</p>'
body += figtitle('表１') + t2 + src('FAOSTAT、World Bank, World Development Indicators により作成。')
body += choices(['カナダ', 'ロシア', 'アメリカ合衆国'], perm3('ア', 'イ', 'ウ'))
body += f'<h3>問３</h3><p>次の図２は、いくつかの国について、穀物の収穫面積と単位面積当たり収量を示したものであり、ア〜ウはアメリカ合衆国、インド、カザフスタンのいずれかである。国名とア〜ウとの正しい組合せを、下の①〜⑥のうちから一つ選べ。{mark(17)}</p>'
body += figtitle('図２') + g3 + src('2020〜2022年の平均。World Bank, World Development Indicators により作成。')
body += choices(['アメリカ合衆国', 'インド', 'カザフスタン'], perm3('ア', 'イ', 'ウ'))
body += f'<h3>問４</h3><p>次の表２は、ウクライナの輸出総額と、輸出額に占める食料品と工業製品の割合の推移を示したものである。表２から読み取れることやその背景について述べた下の文ＸとＹの正誤の組合せとして正しいものを、下の①〜④のうちから一つ選べ。{mark(18)}</p>'
body += figtitle('表２') + t4 + src('World Bank, World Development Indicators により作成。') + f'<p>{X4}<br>{Y4}</p>'
body += choices(['Ｘ', 'Ｙ'], [['正', '正', '誤', '誤'], ['正', '誤', '正', '誤']])
body += f'<h3>問５</h3><p>穀物の利用や貿易について述べた文として最も適当なものを、次の①〜④のうちから一つ選べ。{mark(19)}</p>' + opts(Q5)

key = {"title": "第4問　穀物の生産と貿易", "dai": 4, "start": 15, "keys": [4, 5, 4, 2, 1], "points": [3, 4, 3, 4, 3], "n": [6, 6, 6, 4, 4]}
write_daimon('m17_q4_grain', '第4問　穀物の生産と貿易', body, key)
check_png([svg1, g3], '/tmp/m17/q4.png')
print(SH1, {c: (round(ex[c], 1), round(pc[c])) for c in ex}, {c: (round(a), round(b)) for c, (a, b) in pts.items()}, {y: round(v) for y, v in food.items()})
