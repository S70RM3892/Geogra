"""通し演習17 第1問 水資源（解答番号1〜4）。データ: tools/data/m17_q1_water.json（build_m17_q1_water_data.py）"""
import sys
from m1718_lib import *

D = load('m17_q1_water.json')
POP = D['SP.POP.TOTL']['2021']


def shares(c):
    ind, dom = D['ER.H2O.FWIN.ZS'][c], D['ER.H2O.FWDM.ZS'][c]
    agr = D['ER.H2O.FWAG.ZS'].get(c, 100 - ind - dom)
    return ints100([agr, ind, dom])


def percap(c):
    return D['ER.H2O.FWTL.K3'][c] * 1e9 / POP[c]


# ---- 問1: 部門別の取水割合（ア=フランス, イ=オーストラリア, ウ=アメリカ。正解⑤）----
Q1 = [('日本', 'JPN'), ('ア', 'FRA'), ('イ', 'AUS'), ('ウ', 'USA')]
fig1 = bands([(n, shares(c)) for n, c in Q1], ['農業用水', '工業用水', '生活用水'], width=600, L=70, legend_cols=3)
t1 = table(['', '1人当たり淡水取水量<br>（m³／年）'], [[n, f'{percap(c):,.0f}'] for n, c in Q1], 'num')

# ---- 問2: 国際河川（地図 A〜D、文の下線部の誤り。正解④）----
map2 = world_maps([{
    'width': 620, 'height': 330, 'extent': [[20, 5], [112, 40]], 'rotate': [-65, 0], 'detail': 110,
    'points': [{'lon': 31.2, 'lat': 22.5, 'label': 'Ａ', 'dx': 14, 'dy': -8}, {'lon': 42.5, 'lat': 35.5, 'label': 'Ｂ', 'dx': 0, 'dy': -10},
               {'lon': 70.0, 'lat': 28.0, 'label': 'Ｃ', 'dx': -14, 'dy': -8}, {'lon': 105.8, 'lat': 15.5, 'label': 'Ｄ', 'dx': 14, 'dy': -6}],
}])[0]

# ---- 問3: 1人当たり水資源量（ア=インド, イ=中国, ウ=ナイジェリア。正解③）----
Q3 = [('ア', 'IND'), ('イ', 'CHN'), ('ウ', 'NGA'), ('日本', 'JPN')]
PC = D['ER.H2O.INTR.PC']


def fig3():
    W, H, L, R, T, B = 560, 330, 60, 120, 30, 36
    w, h = W - L - R, H - T - B
    vmax = 3600
    Y = lambda v: T + h - v / vmax * h
    o = svg_open(W, H)
    for v in range(0, vmax + 1, 500):
        o += line(L, Y(v), L + w, Y(v), '#000' if v == 0 else '#ddd', 0.8) + txt(L - 6, Y(v) + 4, f'{v:,}', size=11, anchor='end')
    o += txt(L - 6, T - 10, '（m³）', size=11, anchor='end')
    cw = w / len(Q3)
    for i, (n, c) in enumerate(Q3):
        x0 = L + i * cw + cw * 0.18
        bw = cw * 0.3
        for j, (yr, fill) in enumerate([('2002', '#fff'), ('2021', '#333')]):
            v = PC[yr][c]
            o += rect(x0 + j * bw, Y(v), bw, Y(0) - Y(v), fill, '#000', 0.9)
            o += txt(x0 + j * bw + bw / 2, Y(v) - 4, f'{v:,.0f}', size=10)
        o += txt(L + i * cw + cw / 2, T + h + 20, n, size=15, bold=True)
    for v, s in [(1700, '1,700'), (1000, '1,000')]:
        o += line(L, Y(v), L + w, Y(v), '#000', 1.3, '6 4') + txt(L + w + 6, Y(v) + 4, s, size=11, anchor='start')
    o += rect(L, T, w, h, 'none', '#000', 1)
    o += rect(L + w + 10, T + 10, 14, 10, '#fff', '#000', 0.9) + txt(L + w + 30, T + 19, '2002年', size=11, anchor='start')
    o += rect(L + w + 10, T + 30, 14, 10, '#333', '#000', 0.9) + txt(L + w + 30, T + 39, '2021年', size=11, anchor='start')
    return o + '</svg>'


# ---- 問4: Ｐ・Ｑ（伏せた指標）とエジプト（ア=パキスタン, イ=エジプト, ウ=サウジアラビア。正解②）----
Q4 = [('日本', 'JPN'), ('ア', 'PAK'), ('イ', 'EGY'), ('ウ', 'SAU')]


def f4(v):
    return f'{v:.1f}' if v < 100 else f'{v:,.0f}'


t4 = table(['', 'Ｐ（%）', 'Ｑ（%）'], [[n, f4(D['ER.H2O.FWTL.ZS'][c]), f4(D['ER.H2O.FWST.ZS'][c])] for n, c in Q4], 'num')

body = head(1, '水資源', 13, 1, 4, 7, 17) + f'''
<p class="lead">水資源の利用と課題に関する次の問い（問1〜4）に答えよ。</p>

<section>
<p><span class="q">問1</span>　水の使い道は国によって異なる。次の図1は、日本と、アメリカ合衆国、オーストラリア、フランスのいずれかであるア〜ウについて、淡水取水量の部門別の割合を示したものであり、表1は、それらの国の1人当たり淡水取水量を示したものである。ア〜ウと国名との正しい組合せを、下の①〜⑥のうちから一つ選べ。{mark(1)}</p>
{figtitle('図1')}
{fig1}
{src('2021年。工業用水には発電所の冷却水を含む。生活用水は家庭や都市の上水道などに供給される水。<br>FAO（AQUASTAT）の統計をもとにしたWorld Bank資料により作成。')}
{figtitle('表1')}
{t1}
{src('2021年。FAO（AQUASTAT）の統計をもとにしたWorld Bank資料により作成。')}
{choices(['アメリカ合衆国', 'オーストラリア', 'フランス'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問2</span>　複数の国を流れる河川では、上流の国と下流の国との間で水の利用をめぐる対立が起こることがある。次の図2中のＡ〜Ｄは、いくつかの国際河川の流域の位置を示したものである。Ａ〜Ｄについて述べた下の文章中の下線部①〜④のうちから、<b>適当でないもの</b>を一つ選べ。{mark(2)}</p>
{figtitle('図2')}
{map2}
<div class="memo">Ａの河川では、①<u>上流の国が支流に大規模なダムを建設して発電を始め、最下流の国は灌漑用水の減少を懸念している</u>。Ｂの河川では、②<u>最上流の国が灌漑と発電を目的とする大規模なダム群を建設し、下流の2か国との間で水の配分が問題となってきた</u>。Ｃの河川では、③<u>国際機関の仲介で結ばれた条約によって、本流と2つの支流の水を下流の国が、別の3つの支流の水を上流側の国が利用すると定められた</u>。Ｄの河川では、④<u>流域のすべての国が加盟する国際機関が設けられ、上流の国がダムを建設する際にも、下流の国々の合意が必要とされている</u>。</div>
</section>

<section>
<p><span class="q">問3</span>　人口が増え続ける国では、1人当たりの水資源量が減少する。次の図3は、日本と、中国、インド、ナイジェリアのいずれかであるア〜ウについて、国内で生成される再生可能な水資源量を人口で割った値を、2002年と2021年について示したものである。ア〜ウと国名との正しい組合せを、下の①〜⑥のうちから一つ選べ。{mark(3)}</p>
{figtitle('図3')}
{fig3()}
{src('国内で生成される再生可能な水資源量は、国内に降った降水から生じる河川水と地下水の量（長期の平均値）で、国外から流入する量を含まない。<br>図中の破線は、1人当たりの水資源量が1,700m³を下回ると「水ストレス」、1,000m³を下回ると「水不足」の状態にあるとする目安を示す。<br>FAO（AQUASTAT）の統計をもとにしたWorld Bank資料により作成。')}
{choices(['中国', 'インド', 'ナイジェリア'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問4</span>　水資源にどれだけの余裕があるかを示す指標には、いくつかの考え方がある。次の表2中のＰとＱは、日本と、エジプト、サウジアラビア、パキスタンのいずれかであるア〜ウについて、下の指標Ｘ・Ｙのいずれかを示したものである。Ｐに該当する指標と、エジプトに該当する国との組合せとして最も適当なものを、下の①〜⑥のうちから一つ選べ。{mark(4)}</p>
<div class="memo">指標Ｘ：国内で生成される再生可能な水資源量（国外から流入する量を含まない）に対する、淡水取水量の割合<br>
指標Ｙ：利用できる淡水資源量に対する、淡水取水量の割合。利用できる淡水資源量は、国外から流入する量を含む再生可能な水資源の総量から、河川の生態系などを保つために必要な流量を差し引いた量</div>
{figtitle('表2')}
{t4}
{src('2021年。値が100%を超えるのは、再生可能な水資源量を上回る取水が行われていることを示す。<br>FAO（AQUASTAT）の統計をもとにしたWorld Bank資料により作成。')}
{choices(['Ｐに該当する指標', 'エジプト'], [['指標Ｘ'] * 3 + ['指標Ｙ'] * 3, ['ア', 'イ', 'ウ'] * 2])}
</section>
<p class="src" style="margin-top:32px">統計の出典：World Bank, World Development Indicators（2026年12月取得、最終更新2026年11月11日）。地図：Natural Earth（world-atlas）。</p>'''

out = write_daimon('m17_q1_water', '通し演習17 第1問 水資源', body,
                   {'title': '第1問　水資源', 'dai': 1, 'start': 1, 'keys': [5, 4, 3, 2], 'points': [3, 3, 3, 4], 'n': [6, 4, 6, 6]})
if '--check' in sys.argv:
    for n, c in Q1:
        print(n, c, shares(c), round(percap(c)))
    for n, c in Q3:
        print(n, c, round(PC['2002'][c]), round(PC['2021'][c]), round(PC['2021'][c] / PC['2002'][c], 3),
              'pop x', round(D['SP.POP.TOTL']['2021'][c] / D['SP.POP.TOTL']['2002'][c], 3))
    import os
    for i, s in enumerate(svgs_in(open(os.path.join(out, 'index.html'), encoding='utf-8').read())):
        check_png(s, f'/tmp/m17q1_{i}.png')
