"""通し演習15 第4問 再生可能エネルギー — practice/m15_q4_renewable/ を作る。
データ: tools/data/m15_q4_renewable.json（World Bank WDI と Our World in Data の値）
--check で解説用の数値を出す。
"""
import sys
from build_m15m16_lib import *

J = load('m15_q4_renewable.json')
FOLDER = 'm15_q4_renewable'
START = 15
FEC, ELC, OW = J['fec'], J['elc'], J['owid']


# ---------- 問1: 図1 発電に占める再エネの割合（横軸）と最終エネルギー消費に占める再エネの割合（縦軸）の変化 ----------
Q1 = [('ア', 'IND'), ('イ', 'CHN'), ('ウ', 'DEU')]  # 正解 ④（中国＝イ、ドイツ＝ウ、インド＝ア）


def fig1():
    W, H, L, R, T, B = 520, 380, 56, 24, 26, 46
    w, h = W - L - R, H - T - B
    o = [svg_open(W, H)]
    o.append('<defs><marker id="ah1" markerWidth="9" markerHeight="9" refX="7" refY="3.5" orient="auto"><path d="M0,0 L7,3.5 L0,7 z" fill="#000"/></marker></defs>')
    X, Y = axes(o, L, T, w, h, 0, 50, 0, 50, range(0, 51, 10), range(0, 51, 10))
    o.append(txt(L + w, T + h + 34, '発電量に占める再生可能エネルギーの割合（%）', size=11, anchor='end'))
    o.append(txt(L - 4, T - 10, '最終エネルギー消費に占める再生可能エネルギーの割合（%）', size=11, anchor='start'))
    pos = {'ア': (10, -4), 'イ': (-14, -6), 'ウ': (14, -8)}
    for s, c in Q1:
        x0, y0 = X(ELC[c]['2000']), Y(FEC[c]['2000'])
        x1, y1 = X(ELC[c]['2021']), Y(FEC[c]['2021'])
        o.append(f'<circle cx="{x0:.1f}" cy="{y0:.1f}" r="3.5" fill="#fff" stroke="#000" stroke-width="1.3"/>')
        o.append(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="#000" stroke-width="1.6" marker-end="url(#ah1)"/>')
        dx, dy = pos[s]
        o.append(lbl(x0 + dx, y0 + dy, s, 15))
    o.append(f'<circle cx="{L + w - 200}" cy="{T + 16}" r="3.5" fill="#fff" stroke="#000" stroke-width="1.3"/>')
    o.append(txt(L + w - 192, T + 20, '2000年　→（矢印の先）2021年', size=11, anchor='start'))
    o.append('</svg>')
    return ''.join(o)


# ---------- 問2: 図2 電源構成（2024年） ----------
Q2 = [('ア', 'CAN'), ('イ', 'BRA'), ('ウ', 'ISL')]  # 正解 ⑥（アイスランド＝ウ、ブラジル＝イ、カナダ＝ア）
KEYS = ['hydro_share_elec', 'other_renewables_share_elec', 'gas_share_elec', 'coal_share_elec', 'nuclear_share_elec']


def mix(c, y='2024'):
    v = OW[c][y]
    vals = [round(v[k], 1) for k in KEYS]
    vals.append(round(100 - sum(vals), 1))
    return vals


fig2 = hbands([(s, mix(c)) for s, c in Q2], ['水力', '地熱・バイオマスなど', '天然ガス', '石炭', '原子力', 'その他（風力・太陽光・石油など）'],
              ['#333', 'url(#dots)', '#bbb', '#777', 'url(#hatch)', '#fff'], width=640, legend_cols=3, label_min=5)
q2rows = [[s, f'{OW[c]["2024"]["electricity_generation"]:,.1f}', f'{OW[c]["2024"]["population"] / 1e4:,.0f}'] for s, c in Q2]

# ---------- 問4: 表1 総発電量と水力の割合 ----------
Q4 = [('中国', 'CHN'), ('ブラジル', 'BRA'), ('日本', 'JPN'), ('ノルウェー', 'NOR')]
q4rows = [[n, f'{OW[c]["2000"]["electricity_generation"]:,.0f}', f'{OW[c]["2000"]["hydro_share_elec"]:.1f}',
           f'{OW[c]["2024"]["electricity_generation"]:,.0f}', f'{OW[c]["2024"]["hydro_share_elec"]:.1f}'] for n, c in Q4]

# ---------- 問5: 図3 発電量に占める再エネの割合（2000年と2021年） ----------
Q5 = [('ア', 'ESP'), ('イ', 'DNK'), ('ウ', 'JPN')]  # 正解 ③（デンマーク＝イ、スペイン＝ア、日本＝ウ）


def fig3():
    W, H, L, R, T, B = 480, 280, 50, 20, 30, 40
    w, h = W - L - R, H - T - B
    o = [svg_open(W, H), PATTERNS]
    X0 = lambda i: L + (i + 0.5) * w / 3
    Y = lambda v: T + h - v / 100 * h
    for v in range(0, 101, 20):
        o.append(f'<line x1="{L}" y1="{Y(v):.1f}" x2="{L + w}" y2="{Y(v):.1f}" stroke="#ddd" stroke-width="0.7"/>' + txt(L - 5, Y(v) + 4, v, size=10, anchor='end'))
    for i, (s, c) in enumerate(Q5):
        for j, (y, f) in enumerate((('2000', '#fff'), ('2021', '#555'))):
            x = X0(i) - 34 + j * 36
            v = ELC[c][y]
            o.append(f'<rect x="{x:.1f}" y="{Y(v):.1f}" width="32" height="{T + h - Y(v):.1f}" fill="{f}" stroke="#000"/>')
            o.append(txt(x + 16, Y(v) - 4, f'{v:.1f}', size=10))
        o.append(txt(X0(i), T + h + 18, s, size=15, bold=True))
    o.append(f'<rect x="{L}" y="{T}" width="{w}" height="{h}" fill="none" stroke="#000"/>')
    o.append(txt(L - 4, T - 10, '（%）', size=10, anchor='start'))
    o.append(f'<rect x="{L + w - 150}" y="{T - 22}" width="14" height="12" fill="#fff" stroke="#000"/>' + txt(L + w - 132, T - 12, '2000年', size=11, anchor='start'))
    o.append(f'<rect x="{L + w - 80}" y="{T - 22}" width="14" height="12" fill="#555" stroke="#000"/>' + txt(L + w - 62, T - 12, '2021年', size=11, anchor='start'))
    o.append('</svg>')
    return ''.join(o)


body = header(4, '再生可能エネルギー', 17, START, 5, 10, 15) + f'''
<p class="lead">再生可能エネルギーの利用に関する次の問い（問1〜5）に答えよ。</p>

<section>
<p><span class="q">問1</span>　次の図1は、中国、ドイツ、インドの3か国について、発電量に占める再生可能エネルギー（水力を含む）の割合と、最終エネルギー消費に占める再生可能エネルギーの割合の、2000年から2021年への変化を示したものであり、ア〜ウはこれら3か国のいずれかである。ア〜ウと国名との正しい組合せを、下の①〜⑥のうちから一つ選べ。{mark(START)}</p>
<p class="figtitle">図1</p>
{fig1()}
<p class="src">最終エネルギー消費には、発電に使われたエネルギーではなく、家庭・産業・運輸などで最終的に使われる燃料・熱・電力が含まれる。再生可能エネルギーには、薪や木炭、家畜のふんなどの伝統的なバイオマス燃料を含む。World Bank, World Development Indicators により作成。</p>
{choices(['中国', 'ドイツ', 'インド'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問2</span>　次の図2は、アイスランド、ブラジル、カナダの3か国の2024年の発電量の電源別の割合を、表1は各国の2024年の総発電量と人口を示したものであり、ア〜ウはこれら3か国のいずれかである。ア〜ウと国名との正しい組合せを、下の①〜⑥のうちから一つ選べ。{mark(START + 1)}</p>
<p class="figtitle">図2</p>
{fig2}
<p class="figtitle">表1</p>
{table(['', '総発電量（億kWh）', '人口（万人）'], [[r[0], f'{float(r[1].replace(",", "")) * 10:,.0f}', r[2]] for r in q2rows])}
<p class="src">Energy Institute, Statistical Review of World Energy、Ember などをもとにした Our World in Data の資料により作成。</p>
{choices(['アイスランド', 'ブラジル', 'カナダ'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問3</span>　再生可能エネルギーによる発電の立地や課題について述べた文として<b>適当でないもの</b>を、次の①〜④のうちから一つ選べ。{mark(START + 2)}</p>
{opts(['地熱発電は、火山活動が活発なプレートの境界付近で行われることが多く、アイスランドやニュージーランドのほか、インドネシアやフィリピンなどでも行われている。',
       'バイオマス発電は、燃料となる植物が成長の過程で二酸化炭素を吸収するため、燃料を国外から輸入して発電しても、輸送や森林の伐採による環境への影響はほとんど生じない。',
       '水力発電は、降水量が多く起伏の大きい地域で有利であり、ノルウェーでは、偏西風がもたらす多量の降水と、氷河に削られた深い谷などの地形が発電に利用されている。',
       '太陽光や風力による発電は、天候や時間帯によって出力が大きく変動するため、蓄電池の導入や、広い範囲を結ぶ送電網の整備などが課題となっている。'])}
</section>

<section>
<p><span class="q">問4</span>　次の表2は、4か国の総発電量と、発電量に占める水力の割合を示したものである。表2から読み取れることがらについて述べた文として最も適当なものを、下の①〜④のうちから一つ選べ。{mark(START + 3)}</p>
<p class="figtitle">表2</p>
{table(['', '2000年<br>総発電量（億kWh）', '2000年<br>水力の割合（%）', '2024年<br>総発電量（億kWh）', '2024年<br>水力の割合（%）'], [[r[0], f'{float(r[1].replace(",", "")) * 10:,.0f}', r[2], f'{float(r[3].replace(",", "")) * 10:,.0f}', r[4]] for r in q4rows])}
<p class="src">Our World in Data の資料により作成。</p>
{opts(['中国では、水力の割合は低下したが、水力による発電量は2000年の5倍以上に増加した。',
       'ブラジルでは、水力の割合が30ポイント以上低下し、水力による発電量も2000年より減少した。',
       '日本では、水力の割合はほぼ変わらないが、総発電量が減ったため、水力による発電量は2000年の8割未満に減少した。',
       'ノルウェーでは、水力の割合が10ポイント以上低下したが、総発電量が増えたため、水力による発電量は2000年より1割以上増加した。'])}
</section>

<section>
<p><span class="q">問5</span>　次の図3は、デンマーク、スペイン、日本の3か国について、発電量に占める再生可能エネルギー（水力を含む）の割合を、2000年と2021年で比べたものであり、ア〜ウはこれら3か国のいずれかである。ア〜ウと国名との正しい組合せを、下の①〜⑥のうちから一つ選べ。{mark(START + 4)}</p>
<p class="figtitle">図3</p>
{fig3()}
<p class="src">World Bank, World Development Indicators により作成。</p>
{choices(['デンマーク', 'スペイン', '日本'], perm3('ア', 'イ', 'ウ'))}
</section>
<p class="src" style="margin-top:32px">統計の出典：World Bank, World Development Indicators（EG.FEC.RNEW.ZS、EG.ELC.RNEW.ZS）、Our World in Data, Energy dataset。</p>
'''

if __name__ == '__main__':
    write_page(FOLDER, '通し演習15 第4問 再生可能エネルギー', body)
    write_key(FOLDER, '第4問　再生可能エネルギー', 4, START, [4, 6, 2, 1, 3], [3, 4, 3, 4, 3], [6, 6, 4, 4, 6])
    preview(fig1(), 'm15q4_fig1'); preview(fig2, 'm15q4_fig2'); preview(fig3(), 'm15q4_fig3')
    if '--check' in sys.argv:
        for s, c in Q1: print(s, c, FEC[c], ELC[c])
        for s, c in Q2: print(s, c, mix(c), OW[c]['2024']['electricity_generation'] * 1e9 / OW[c]['2024']['population'], 'kWh/人')
        for n, c in Q4:
            a = OW[c]['2000']; b = OW[c]['2024']
            ha = a['electricity_generation'] * a['hydro_share_elec'] / 100; hb = b['electricity_generation'] * b['hydro_share_elec'] / 100
            print(n, f'hydro TWh {ha:.1f} -> {hb:.1f} ratio {hb / ha:.3f}; share {a["hydro_share_elec"]:.1f}->{b["hydro_share_elec"]:.1f} ({b["hydro_share_elec"] - a["hydro_share_elec"]:.1f}pt)')
        for s, c in Q5: print(s, c, ELC[c])
