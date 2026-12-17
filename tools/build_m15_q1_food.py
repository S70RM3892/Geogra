"""通し演習15 第1問 食料問題 — practice/m15_q1_food/ を作る。
データ: tools/data/m15_q1_food.json（tools/build_m15_q1_food_data.py が作成）
--check を付けると解説用の数値を出力する。
"""
import sys
from build_m15m16_lib import *

J = load('m15_q1_food.json')
FOLDER = 'm15_q1_food'
START = 1

# ---------- 問1 ----------
Q1 = [('ア', 'NGA'), ('イ', 'BRA'), ('ウ', 'IND')]  # 正解 ⑤（インド＝ウ、ナイジェリア＝ア、ブラジル＝イ）


def idx(c, k):
    d = J['q1'][c][k]
    return d['2022'] / d['2000'] * 100


q1rows = [[s, f'{idx(c, "AG.PRD.CREL.MT"):.0f}', f'{idx(c, "AG.LND.CREL.HA"):.0f}', f'{idx(c, "SP.POP.TOTL"):.0f}',
           f'{J["q1"][c]["AG.YLD.CREL.KG"]["2022"]:,.0f}'] for s, c in Q1]

# ---------- 問2 ----------
Q2 = [('ア', '牛肉'), ('イ', '鶏卵'), ('ウ', '豚肉')]  # 正解 ②（牛肉＝ア、豚肉＝ウ、鶏卵＝イ）
q2 = J['q2']
q2rows = [[s, f'{q2[k][0]}', f'{q2[k][1]}'] for s, k in Q2] + [[k, f'{q2[k][0]}', f'{q2[k][1]}'] for k in ('鶏肉', '牛乳・乳製品')]

# ---------- 問3 ----------
Q3 = {'USA': 'ア', 'JPN': 'イ', 'THA': 'ウ', 'VNM': 'エ'}  # 正解 ①（アメリカ＝ア、タイ＝ウ）
Q3LBL = {'USA': (16, -2), 'JPN': (16, -2), 'THA': (14, -10), 'VNM': (0, -14)}


def fig3():
    W, H, L, R, T, B = 560, 380, 62, 22, 24, 46
    w, h = W - L - R, H - T - B
    o = [svg_open(W, H)]
    X, Y = axes(o, L, T, w, h, 0, 500, 0, 9000, range(0, 501, 100), range(0, 9001, 1500), yfmt=lambda v: f'{v:,}')
    o.append(txt(L + w / 2, H - 8, '耕地1ha当たりの化学肥料の使用量（kg）', size=11))
    o.append(txt(L - 6, T - 9, '（kg/ha）', size=10, anchor='end'))
    o.append(txt(14, T + h / 2, '穀物の単収', size=11, rotate=-90))
    for c, v in J['q3'].items():
        if c == 'MYS':
            continue  # 油やし農園が中心で肥料の使用量が図の範囲外（約1,900kg）
        x, y = X(v['fert_2021']), Y(v['yield_2021'])
        if c in Q3:
            o.append(marker('circle', x, y, 4.5))
            dx, dy = Q3LBL[c]
            o.append(lbl(x + dx, y + dy, Q3[c], 15))
        else:
            o.append(marker('open', x, y, 3.2))
    o.append('</svg>')
    return ''.join(o)


# ---------- 問4 ----------
REG = [('SAS', '南アジア'), ('SSF', 'サハラ以南アフリカ'), ('EAS', '東アジア・太平洋'), ('MEA', '中東・北アフリカ'), ('LCN', 'ラテンアメリカ・カリブ')]
g4 = lambda r, k, y: J['q4'][r][k][y]
share = lambda r, y: round(g4(r, 'SN.ITK.DEFC.ZS', y), 1)
popm = lambda r, y: round(g4(r, 'SP.POP.TOTL', y) / 1e6)
cnt = lambda r, y: share(r, y) * popm(r, y) / 100  # 表に示した数値から計算（百万人）
t4a = [[n, f'{share(r, "2005"):.1f}', f'{share(r, "2022"):.1f}', f'{popm(r, "2005"):,}', f'{popm(r, "2022"):,}'] for r, n in REG]

body = header(1, '食料問題', 13, START, 4, 7, 15) + f'''
<p class="lead">世界の食料問題に関する次の問い（問1〜4）に答えよ。</p>

<section>
<p><span class="q">問1</span>　穀物の生産量の増加は、収穫面積の拡大と、単位面積当たりの収穫量（単収）の向上によってもたらされる。次の表1は、インド、ナイジェリア、ブラジルのいずれかであるア〜ウについて、穀物の生産量と収穫面積、人口の変化と、穀物の単収を示したものである。ア〜ウと国名との正しい組合せを、下の①〜⑥のうちから一つ選べ。{mark(START)}</p>
<p class="figtitle">表1</p>
{table(['', '穀物の生産量', '穀物の収穫面積', '人口', '穀物の単収<br>2022年（kg/ha）'], q1rows)}
<p class="src">穀物の生産量・収穫面積・人口は、2000年の値を100としたときの2022年の値。穀物は米（もみ）、小麦、とうもろこしなど。<br>World Bank資料（元はFAOSTATなど）により作成。</p>
{choices(['インド', 'ナイジェリア', 'ブラジル'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問2</span>　日本の畜産物の多くは、国内で飼育された家畜から生産されているが、家畜の飼料の多くは輸入されている。飼料には、牧草や稲わらなどの粗飼料と、とうもろこしなどの穀物を主とする濃厚飼料がある。次の表2は、いくつかの畜産物について、カロリーベースの食料自給率と食料国産率を示したものであり、ア〜ウは、牛肉、豚肉、鶏卵のいずれかである。ア〜ウと品目名との正しい組合せを、下の①〜⑥のうちから一つ選べ。{mark(START + 1)}</p>
<p class="figtitle">表2</p>
{table(['', 'カロリーベースの<br>食料自給率（%）', 'カロリーベースの<br>食料国産率（%）'], q2rows)}
<p class="src">令和7年度（2025年度）。食料自給率は、輸入した飼料で国内生産された分を国産に含めずに計算したもの。食料国産率は、飼料が輸入か国産かを問わずに計算したもの。<br>農林水産省資料により作成。</p>
{choices(['牛肉', '豚肉', '鶏卵'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問3</span>　穀物の単収は、栽培される作物の種類や、灌漑・肥料などの投入の程度によって異なる。次の図1は、いくつかの国について、耕地1ha当たりの化学肥料の使用量と、穀物の単収を示したものであり、ア〜エは、アメリカ合衆国、タイ、日本、ベトナムのいずれかである。アメリカ合衆国とタイに該当するものの組合せとして最も適当なものを、下の①〜④のうちから一つ選べ。{mark(START + 2)}</p>
<p class="figtitle">図1</p>
{fig3()}
<p class="src">2021年。化学肥料は窒素・りん酸・カリの合計。○はア〜エ以外のアジア・南北アメリカ・アフリカ・ヨーロッパの国。<br>World Bank資料（元はFAOSTAT）により作成。</p>
{choices(['アメリカ合衆国', 'タイ'], grid2(['ア', 'イ'], ['ウ', 'エ']))}
</section>

<section>
<p><span class="q">問4</span>　食料問題について探究しているリナさんは、世界の地域別に栄養不足人口の割合と人口を調べ、次の表3を作成した。表3をもとにリナさんがまとめた下の文章中の下線部①〜④のうちから、<b>適当でないもの</b>を一つ選べ。{mark(START + 3)}</p>
<p class="figtitle">表3</p>
{table(['', '栄養不足人口の割合<br>2005年（%）', '栄養不足人口の割合<br>2022年（%）', '人口<br>2005年（百万人）', '人口<br>2022年（百万人）'], t4a)}
<p class="src">栄養不足人口の割合は、必要な熱量を継続して摂取できていない人の割合で、前後の年を含む3年間の平均値。地域区分は世界銀行による。東アジア・太平洋には日本やオーストラリアなどの高所得国を含む。<br>World Bank資料（元はFAO）により作成。</p>
<div class="memo">2005年から2022年にかけて、南アジアでは、①<u>栄養不足人口の割合が大きく低下し、栄養不足の人の数も6,000万人以上減少した</u>。サハラ以南アフリカでは、②<u>割合はほとんど変わらなかったが、人口が1.5倍以上に増えたため、栄養不足の人の数は9,000万人以上増加した</u>。東アジア・太平洋では、③<u>割合は半分以下に低下したが、人口が増加したため、栄養不足の人の数は半分までは減らなかった</u>。中東・北アフリカでは、紛争や食料価格の上昇などの影響を受け、④<u>割合が上昇し、2022年の栄養不足の人の数はラテンアメリカ・カリブの2.5倍以上になった</u>。</div>
</section>
<p class="src" style="margin-top:32px">統計の出典：World Bank, World Development Indicators（2026年11月取得）、農林水産省「令和7年度 食料自給率について」。</p>
'''

if __name__ == '__main__':
    write_page(FOLDER, '通し演習15 第1問 食料問題', body)
    write_key(FOLDER, '第1問　食料問題', 1, START, [5, 2, 1, 3], [3, 3, 3, 4], [6, 6, 4, 4])
    preview(fig3(), 'm15q1_fig1')
    if '--check' in sys.argv:
        for s, c in Q1:
            d = J['q1'][c]
            print('Q1', s, c, [f'{idx(c, k):.1f}' for k in ('AG.PRD.CREL.MT', 'AG.LND.CREL.HA', 'SP.POP.TOTL')],
                  'yield', d['AG.YLD.CREL.KG'], 'percap2022', d['AG.PRD.CREL.MT']['2022'] / d['SP.POP.TOTL']['2022'] * 1000,
                  'percap2000', d['AG.PRD.CREL.MT']['2000'] / d['SP.POP.TOTL']['2000'] * 1000)
        for c, v in sorted(J['q3'].items(), key=lambda kv: kv[1]['fert_2021']):
            print('Q3', c, round(v['fert_2021'], 1), round(v['yield_2021']))
        for r, n in REG + [('WLD', '世界')]:
            print('Q4', n, share(r, '2005'), share(r, '2022'), popm(r, '2005'), popm(r, '2022'),
                  f'count {cnt(r, "2005"):.1f} -> {cnt(r, "2022"):.1f} ratio {cnt(r, "2022") / cnt(r, "2005"):.3f} diff {cnt(r, "2022") - cnt(r, "2005"):.1f}',
                  f'share ratio {share(r, "2022") / share(r, "2005"):.3f} pop ratio {popm(r, "2022") / popm(r, "2005"):.3f}')
        print('MEA/LCN 2022', cnt('MEA', '2022') / cnt('LCN', '2022'))
        print('SSF+SAS share of world 2022', (cnt('SSF', '2022') + cnt('SAS', '2022')) / cnt('WLD', '2022'))
