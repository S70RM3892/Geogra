"""通し演習15 第6問 ブラジル — practice/m15_q6_brazil/ を作る。
データ: tools/data/m15_q6_brazil.json（気象庁の世界の平年値、World Bank WDI）
"""
import sys
from build_m15m16_lib import *

J = load('m15_q6_brazil.json')
FOLDER = 'm15_q6_brazil'
START = 26
JM = J['jma']

# ---------- 問1 ----------
Q1 = [('ア', 'フォルタレザ'), ('イ', 'ブラジリア'), ('ウ', 'マナウス')]  # 正解 ⑤（マナウス＝ウ、フォルタレザ＝ア、ブラジリア＝イ）
fig1 = world_map({'width': 420, 'height': 440, 'extent': [[-80, -40], [-34, 8]], 'rotate': [60, 0], 'shaded': [{'id': '076', 'fill': '#bdbdbd'}],
                  'points': [{'lon': JM[k]['lon'], 'lat': JM[k]['lat'], 'label': k, 'dx': dx, 'dy': dy}
                             for k, dx, dy in (('マナウス', 0, -10), ('フォルタレザ', -20, -12), ('ブラジリア', 0, 24))],
                  'lines': [{'coords': [[-85, 0], [-30, 0]], 'label': ''}]})
fig1 = fig1.replace('font-size="16"', 'font-size="13"')
cg = {s: climograph(JM[k]['t'], JM[k]['p'], title=s, width=250, height=230, tmin=0, tmax=40, pmax=400) for s, k in Q1}

# ---------- 問2 ----------
E = J['exports']
KEYS = ['TX.VAL.FOOD.ZS.UN', 'TX.VAL.AGRI.ZS.UN', 'TX.VAL.FUEL.ZS.UN', 'TX.VAL.MMTL.ZS.UN', 'TX.VAL.MANF.ZS.UN']


def exrow(y):
    v = [round(E[k][y], 1) for k in KEYS]
    v.append(round(100 - sum(v), 1))
    return v


fig2 = hbands([(f'{y}年', exrow(y)) for y in ('2000', '2010', '2024')], ['食料品', '農産原材料', '燃料', '鉱石・金属', '工業製品', 'その他'],
              ['url(#dots)', '#ddd', '#333', '#999', 'url(#hatch)', '#fff'], width=640, legend_cols=3, label_min=4)
q2tot = [[f'{y}年', f'{E["TX.VAL.MRCH.CD.WT"][y] / 1e8:,.0f}'] for y in ('2000', '2010', '2024')]

# ---------- 問3 ----------
A = J['agri']


def fig3():
    ys = ['1970', '1980', '1990', '2000', '2010', '2020', '2023']
    base = '1990'
    ser = [('穀物の生産量', [(int(y), A['AG.PRD.CREL.MT'][y] / A['AG.PRD.CREL.MT'][base] * 100) for y in ys]),
           ('穀物の収穫面積', [(int(y), A['AG.LND.CREL.HA'][y] / A['AG.LND.CREL.HA'][base] * 100) for y in ys]),
           ('穀物の単位面積当たり収量', [(int(y), A['AG.YLD.CREL.KG'][y] / A['AG.YLD.CREL.KG'][base] * 100) for y in ys])]
    return line_chart(ser, 1970, 2025, 0, 500, range(1970, 2021, 10), range(0, 501, 100), width=600, height=300, ylabel='（1990年＝100）',
                      labels={'生産量': (2023, 480, -40, -6), '単収': (2023, 304, -30, -10), '収穫面積': (2023, 158, -40, 22)})


q3rows = [['森林面積の割合（%）', f'{A["AG.LND.FRST.ZS"]["1990"]:.1f}', f'{A["AG.LND.FRST.ZS"]["2023"]:.1f}'],
          ['肥料の使用量（kg/ha）', f'{A["AG.CON.FERT.ZS"]["1990"]:.0f}', f'{A["AG.CON.FERT.ZS"]["2023"]:.0f}']]

# ---------- 問4 ----------
C = J['compare']
Q4 = [('ア', 'IDN'), ('イ', 'MEX'), ('ウ', 'BRA')]  # 正解 ⑥（ブラジル＝ウ、メキシコ＝イ、インドネシア＝ア）
q4rows = [[s, f'{C[c]["SP.URB.TOTL.IN.ZS"]["2024"]:.1f}', f'{C[c]["SP.DYN.TFRT.IN"]["1960"]:.2f} → {C[c]["SP.DYN.TFRT.IN"]["2024"]:.2f}',
           f'{C[c]["SP.POP.65UP.TO.ZS"]["2024"]:.1f}', f'{C[c]["SI.POV.GINI"]["2024"]:.1f}'] for s, c in Q4]

body = header(6, 'ブラジルの地誌', 17, START, 5, 10, 15) + f'''
<p class="lead">ブラジルに関する次の問い（問1〜5）に答えよ。</p>

<section>
<p><span class="q">問1</span>　次の図1中に示したブラジルの3地点について、下の図2中のア〜ウは、いずれかの地点の月平均気温と月降水量を示したものである。ア〜ウと地点名との正しい組合せを、下の①〜⑥のうちから一つ選べ。{mark(START)}</p>
<p class="figtitle">図1</p>
{fig1}
<p class="src">濃い灰色の範囲がブラジル。直線は赤道を示す。</p>
<p class="figtitle">図2</p>
<div class="row">{cg['ア']}{cg['イ']}{cg['ウ']}</div>
<p class="src">棒グラフは月降水量、折れ線グラフは月平均気温。平年値。気象庁の資料により作成。</p>
{choices(['マナウス', 'フォルタレザ', 'ブラジリア'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問2</span>　次の図3はブラジルの商品輸出額の品目別の割合を、表1は商品輸出の総額を示したものである。図3と表1から読み取れることがらとその背景について述べた文として<b>適当でないもの</b>を、下の①〜④のうちから一つ選べ。{mark(START + 1)}</p>
<p class="figtitle">図3</p>
{fig2}
<p class="figtitle">表1</p>
{table(['', '商品輸出の総額（億ドル）'], q2tot)}
<p class="src">World Bank, World Development Indicators により作成。</p>
{opts(['2000年から2024年にかけて、工業製品の割合は半分以下に低下したが、工業製品の輸出額は2倍以上に増加した。',
       '燃料の割合が上昇した背景には、大西洋の沖合の深い海底で油田の開発が進み、原油の生産と輸出が増えたことがある。',
       '食料品の割合が上昇した背景には、中国などの経済成長によって、大豆や肉類の輸入需要が大きく増えたことがある。',
       '鉱石・金属の割合が2010年に最も高くなったのは、国内の鉄鋼業が衰退して、国内で使われなくなった鉄鉱石が輸出に回されたためである。'])}
</section>

<section>
<p><span class="q">問3</span>　次の図4はブラジルの穀物の生産量、収穫面積、単位面積当たり収量の推移を、表2は森林面積の割合と肥料の使用量を示したものである。図4と表2に関して述べた下の文ａとｂの正誤の組合せとして正しいものを、下の①〜④のうちから一つ選べ。{mark(START + 2)}</p>
<p class="figtitle">図4</p>
{fig3()}
<p class="figtitle">表2</p>
{table(['', '1990年', '2023年'], q3rows)}
<p class="src">森林面積の割合は国土面積に対する割合。肥料の使用量は耕地1ha当たり。World Bank, World Development Indicators（FAO の資料による）により作成。</p>
<p>ａ　森林面積の割合は1990年から2023年にかけて約15ポイント低下した。その主な原因は、アマゾン川流域などで、牧場や農地の造成のために森林が伐採されたことである。</p>
<p>ｂ　1990年から2023年にかけての穀物の生産量の増加は、単位面積当たり収量の向上よりも、主に収穫面積の拡大によるものである。</p>
{choices(['ａ', 'ｂ'], grid2(['正', '誤'], ['正', '誤']))}
</section>

<section>
<p><span class="q">問4</span>　次の表3中のア〜ウは、ブラジル、メキシコ、インドネシアのいずれかについて、都市人口の割合、合計特殊出生率の変化、65歳以上人口の割合、所得の不平等の度合いを示すジニ係数を示したものである。ア〜ウと国名との正しい組合せを、下の①〜⑥のうちから一つ選べ。{mark(START + 3)}</p>
<p class="figtitle">表3</p>
{table(['', '都市人口の<br>割合（%）', '合計特殊出生率<br>1960年 → 2024年', '65歳以上人口<br>の割合（%）', 'ジニ係数'], q4rows)}
<p class="src">都市人口の割合、65歳以上人口の割合、ジニ係数は2024年。ジニ係数は0〜100で示し、値が大きいほど所得の不平等が大きい。<br>World Bank, World Development Indicators により作成。</p>
{choices(['ブラジル', 'メキシコ', 'インドネシア'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問5</span>　ブラジルの社会と地域について述べた文として<b>適当でないもの</b>を、次の①〜④のうちから一つ選べ。{mark(START + 4)}</p>
{opts(['首都ブラジリアは、内陸部の開発を進める拠点として高原上に建設された計画都市であり、1960年に沿岸部のリオデジャネイロから首都が移された。',
       '日本からの移民は20世紀の初めに始まり、サンパウロ州などのコーヒー農園の労働者として渡った人々が多く、現在も日系人が多く暮らしている。',
       '北東部は、植民地時代にさとうきびのプランテーションで栄え、現在は南東部と比べて1人当たりの所得が高く、国内の人口移動の主な流入先となっている。',
       'リオデジャネイロやサンパウロなどの大都市には、農村から流入した人々が住むファベーラとよばれる不良住宅地区が、丘の斜面などに形成されている。'])}
</section>
<p class="src" style="margin-top:32px">統計の出典：気象庁「世界の地点別平年値」、World Bank, World Development Indicators。地図：Natural Earth（world-atlas）。</p>
'''

if __name__ == '__main__':
    write_page(FOLDER, '通し演習15 第6問 ブラジルの地誌', body, extra_style='.row{display:flex;flex-wrap:wrap;gap:6px}')
    write_key(FOLDER, '第6問　ブラジルの地誌', 6, START, [5, 4, 2, 6, 3], [3, 4, 3, 4, 3], [6, 4, 4, 6, 4])
    preview(fig1, 'm15q6_fig1'); preview(fig2, 'm15q6_fig2'); preview(fig3(), 'm15q6_fig3')
    for s in 'アイウ':
        preview(cg[s], 'm15q6_cg' + s)
    if '--check' in sys.argv:
        for y in ('2000', '2010', '2024'): print(y, exrow(y), E['TX.VAL.MRCH.CD.WT'][y] / 1e8, 'manf', E['TX.VAL.MANF.ZS.UN'][y] * E['TX.VAL.MRCH.CD.WT'][y] / 1e10)
        for k in ('AG.PRD.CREL.MT', 'AG.LND.CREL.HA', 'AG.YLD.CREL.KG'): print(k, A[k]['2023'] / A[k]['1990'])
        print('forest', A['AG.LND.FRST.ZS']['1990'] - A['AG.LND.FRST.ZS']['2023'])
        for r in q4rows: print(r)
        for k, v in JM.items(): print(k, sum(v['p']), min(v['p']), v['p'].index(min(v['p'])) + 1, max(v['t']) - min(v['t']), sum(v['t']) / 12)
