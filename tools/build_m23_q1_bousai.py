"""通し演習23 第1問 防災と地図（解答番号 1〜4）
出典は kaisetsu.md に記載（チリ地震津波・インド洋大津波：Wikipedia 日本語版・英語版、2026年12月閲覧）。
問2の断面図は作問用の模式図（架空）。
"""
import os, sys
from math import radians, sin, cos, acos
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m2324lib as L

def gc(a, b, c, e):
    a, b, c, e = map(radians, (a, b, c, e))
    return 6371 * acos(sin(a) * sin(c) + cos(a) * cos(c) * cos(b - e))

EPI60 = (-38.24, -73.05)          # 1960年チリ地震の震央（en.wikipedia）
HILO = (19.72, -155.08); OFU = (39.07, 141.72)
D_HILO, D_OFU = gc(*EPI60, *HILO), gc(*EPI60, *OFU)
EPI04 = (3.316, 95.854)           # 2004年スマトラ島沖地震の震央（en.wikipedia）
SITES = {'タイ（プーケット）': (7.88, 98.39), 'スリランカ（ゴール）': (6.03, 80.22), 'ソマリア（ハフン）': (10.42, 51.27)}
DEATHS = {'タイ（プーケット）': 5395, 'スリランカ（ゴール）': 35322, 'ソマリア（ハフン）': 78}

# ---- 問1 ----
from math import log, tan, atan, exp, pi, degrees
_y = lambda la: log(tan(pi / 4 + radians(la) / 2))
_la = lambda y: degrees(2 * atan(exp(y)) - pi / 2)
RHUMB = [[OFU[1] + (EPI60[1] + 360 - OFU[1]) * i / 100, _la(_y(OFU[0]) + (_y(EPI60[0]) - _y(OFU[0])) * i / 100)] for i in range(101)]
pts = [{'lon': EPI60[1], 'lat': EPI60[0], 'mk': 'star', 'label': '震源', 'dx': 22, 'dy': 4, 'size': 13},
       {'lon': HILO[1], 'lat': HILO[0], 'label': 'ヒロ', 'dx': 0, 'dy': -9, 'size': 13},
       {'lon': OFU[1], 'lat': OFU[0], 'label': '大船渡', 'dx': -2, 'dy': -9, 'size': 13}]
MAP1 = L.mapsvg({'width': 600, 'height': 330, 'proj': 'mercator', 'rotate': [-200, 0], 'extent': [[110, -58], [290, 62]], 'points': pts,
                 'graticule': True, 'gstep': [30, 30], 'lines': [{'coords': RHUMB, 'dash': '6 4', 'width': 1.2}]})
MAP2 = L.mapsvg({'width': 420, 'height': 420, 'proj': 'azeq', 'center': [EPI60[1], EPI60[0]], 'sphere': True, 'points': pts,
                 'circles': [{'km': k} for k in (5000, 10000, 15000)]})

# ---- 問2 断面の模式図（架空） ----
def section():
    w, h = 640, 270
    o = L.svg_open(w, h) + L.defs()
    # 地表面（x, 標高m）: 0〜120 台地(段丘)、120〜140 段丘崖、140〜300 後背湿地、300〜360 旧河道（埋立）、360〜430 自然堤防、430〜520 河川、520〜600 自然堤防、600〜640 後背湿地
    prof = [(0, 14), (110, 14), (140, 4), (200, 3.2), (290, 3.4), (300, 3.6), (310, 3.9), (350, 3.9), (365, 5.6), (420, 5.8), (440, 3.0), (455, 0.6), (500, 0.6), (515, 3.0), (535, 5.6), (585, 5.4), (610, 3.6), (640, 3.4)]
    X = lambda v: 40 + v * 0.92
    Y = lambda e: 200 - e * 10
    poly = ' '.join(f'{X(a):.1f},{Y(b):.1f}' for a, b in prof)
    o += f'<polygon points="{X(0):.1f},{Y(-4):.1f} {poly} {X(640):.1f},{Y(-4):.1f}" fill="#e6e6e6" stroke="#000" stroke-width="1.4"/>'
    # 旧河道の砂の層
    o += f'<path d="M{X(300):.1f},{Y(3.6):.1f} Q{X(330):.1f},{Y(-2.5):.1f} {X(358):.1f},{Y(3.9):.1f} Z" fill="url(#dots)" stroke="#000" stroke-width="0.8"/>'
    o += f'<rect x="{X(455):.1f}" y="{Y(2.2):.1f}" width="{X(500) - X(455):.1f}" height="{Y(0.6) - Y(2.2):.1f}" fill="#fff" stroke="#000" stroke-width="0.6"/>'
    o += L.txt(X(477), Y(2.6), '河川', 11)
    # 標高目盛
    for e in (0, 5, 10, 15):
        o += f'<line x1="34" y1="{Y(e):.1f}" x2="40" y2="{Y(e):.1f}" stroke="#000"/>' + L.txt(30, Y(e) + 4, e, 10, 'end')
    o += L.txt(30, Y(17.5), '標高（m）', 10, 'start')
    for lab, x, e in [('Ａ', 55, 14), ('Ｂ', 220, 3.2), ('Ｃ', 330, 3.9), ('Ｄ', 390, 5.7)]:
        o += f'<line x1="{X(x):.1f}" y1="{Y(e) - 4:.1f}" x2="{X(x):.1f}" y2="{Y(e) - 22:.1f}" stroke="#000"/>' + L.lbl(X(x), Y(e) - 26, lab, 14)
    o += f'<rect x="520" y="14" width="10" height="10" fill="url(#dots)" stroke="#000" stroke-width="0.6"/>' + L.txt(536, 23, '砂の層', 11, 'start')
    o += L.txt(320, 258, '水平方向の距離は約2km。高さは大きく誇張してある。', 11)
    return o + '</svg>'

# ---- 問4 ----
MAP4 = L.mapsvg({'width': 600, 'height': 300, 'proj': 'eqr', 'extent': [[38, -12], [112, 24]], 'detail': 50, 'points':
                 [{'lon': EPI04[1], 'lat': EPI04[0], 'mk': 'star', 'label': '震源', 'dx': 24, 'dy': 6, 'size': 13}]
                 + [{'lon': v[1], 'lat': v[0], 'label': lab, 'dy': -9, 'size': 14} for lab, v in zip(['Ｘ', 'Ｙ', 'Ｚ'], SITES.values())],
                 'lines': [{'coords': [[94.0, 2.0], [92.6, 7.0], [92.8, 10.0], [93.2, 13.5]], 'width': 3}]})
ROWS4 = {'ア': 'スリランカ（ゴール）', 'イ': 'ソマリア（ハフン）', 'ウ': 'タイ（プーケット）'}
t4 = L.table(['', '震源から図中の地点<br>までの距離（km）', '確認された死者数（人）'],
             [[k, f'約{round(gc(*EPI04, *SITES[v]), -1):,.0f}', f'{DEATHS[v]:,}'] for k, v in ROWS4.items()])

body = f'''
<h1>第1問　防災と地図（配点 13）</h1>
<p class="meta">解答番号 1 〜 4 ／ 目標 9分 ／ 通し演習23</p>
<p class="lead">自然災害と防災に関する次の問い（問1〜4）に答えよ。</p>

<section>
<p><span class="q">問1</span>　1960年5月に南アメリカのチリ沖で発生した巨大地震による津波は，太平洋を横断して，地震の約15時間後にハワイ島のヒロに到達し，大きな被害をもたらした。次の図1はメルカトル図法，図2は震源を中心とした正距方位図法で描いた地図であり，図2中の破線は震源から5,000kmごとの距離を示している。津波が太平洋を一定の速さで進んだとした場合の，日本の三陸海岸（図中の大船渡）への到達時刻の推定と，図から読み取れることについて述べた文との組合せとして最も適当なものを，後の①〜④のうちから一つ選べ。{L.mark(1)}</p>
<p class="figtitle">図1</p>{MAP1}
<p class="src">図1中の点線は，大船渡と震源を地図上で結んだ直線。</p>
<p class="figtitle">図2</p><div style="text-align:center">{MAP2}</div>
<div class="memo"><b>到達時刻の推定</b>　Ｐ　地震の約1日後　　Ｑ　地震の約2日後<br>
<b>図から読み取れること</b><br>
ｘ　図2から，震源から見た大船渡の方位はヒロの方位とほぼ同じで，大船渡はヒロより遠い延長上にあることがわかる。<br>
ｙ　図1の点線は震源から大船渡への最短経路を示しており，津波はこの線に沿って日本に向かったことがわかる。</div>
{L.choices(['到達時刻', '読み取れること'], [['Ｐ', 'Ｐ', 'Ｑ', 'Ｑ'], ['ｘ', 'ｙ', 'ｘ', 'ｙ']])}
</section>

<section>
<p><span class="q">問2</span>　次の図3は，ある河川の下流部の平野を横切る地形断面を模式的に示したものであり，Ａ〜Ｄは断面上の地点である。Ｃは，かつて河川が流れていた旧河道を埋め立てた土地である。この河川があふれて洪水が起きたとき，最も深く浸水すると考えられる地点と，地震のときに液状化が最も起こりやすいと考えられる地点との組合せとして最も適当なものを，後の①〜⑥のうちから一つ選べ。{L.mark(2)}</p>
<p class="figtitle">図3（模式図）</p>{section()}
{L.choices(['最も深く浸水する地点', '液状化が最も起こりやすい地点'], [['Ａ', 'Ｂ', 'Ｂ', 'Ｃ', 'Ｃ', 'Ｄ'], ['Ｂ', 'Ｃ', 'Ｄ', 'Ｂ', 'Ｄ', 'Ｃ']])}
</section>

<section>
<p><span class="q">問3</span>　防災に関する次の資料1中の下線部①〜④のうちから，<b>適当でないもの</b>を一つ選べ。{L.mark(3)}</p>
<div class="memo"><b>資料1　地域の防災マップづくりで調べたこと</b><br>
・国土地理院は，過去の災害の教訓を伝える石碑やモニュメントを地図に示すため，①<u>2019年に「自然災害伝承碑」の地図記号を定め，地理院地図や2万5千分の1地形図に載せ始めた</u>。<br>
・台風が接近すると，②<u>気圧が下がって海面が吸い上げられることに加えて，強い風が海水を岸に吹き寄せるため，湾の奥ほど高潮が高くなりやすい</u>。<br>
・津波は，③<u>水深が浅いところほど速く進むため，海岸に近づくにつれて速さが増し，沖合で見るよりも短い時間で陸に達する</u>。<br>
・大雨のとき，都市部では，④<u>下水道や水路が雨水を排水しきれずにあふれ，河川の堤防が切れていなくても地下街や低い道路が浸水することがある</u>。</div>
</section>

<section>
<p><span class="q">問4</span>　2004年12月にスマトラ島沖で発生した巨大地震による津波は，インド洋沿岸の各地に大きな被害をもたらした。次の図4中のＸ〜Ｚはインド洋沿岸の三つの地点を，太線は地震で大きくずれ動いた断層のおよその位置を示している。また，表1中のア〜ウは，Ｘ〜Ｚのいずれかの地点が属する国の死者数と，震源からその地点までの距離を示したものである。スリランカに該当するものと，その被害の大きさの理由について述べた文との組合せとして最も適当なものを，後の①〜⑥のうちから一つ選べ。{L.mark(4)}</p>
<p class="figtitle">図4</p>{MAP4}
<p class="figtitle">表1</p>{t4}
<p class="src">死者数は国全体の確認された死者数（行方不明者を除く）。距離は大圏距離を概数で示した。</p>
<div class="memo"><b>理由</b><br>
ｍ　断層が南北方向に長くのびて海底が東西方向に動いたため，津波は東西方向に強く伝わり，震源から離れた西方の島国にも高い波が押し寄せた。<br>
ｎ　断層のずれがスリランカの近くまで続いていたため，スリランカは震源に近い国と同じように，地震の揺れと津波の両方で被害を受けた。</div>
{L.choices(['スリランカ', '理由'], [['ア', 'ア', 'イ', 'イ', 'ウ', 'ウ'], ['ｍ', 'ｎ', 'ｍ', 'ｎ', 'ｍ', 'ｎ']])}
</section>
<p class="src" style="margin-top:32px">統計の出典：Wikipedia「チリ地震 (1960年)」「1960 Valdivia earthquake」「2004 Indian Ocean earthquake and tsunami」（2026年12月閲覧）。地図：Natural Earth（world-atlas）。図3は作問用の模式図。</p>'''

key = {'title': '第1問　防災と地図', 'dai': 1, 'start': 1, 'keys': [1, 2, 3, 1], 'points': [3, 3, 3, 4], 'n': [4, 6, 4, 6]}
L.write_daimon('m23_q1_bousai', '', body, key, '通し演習23 第1問 防災と地図')
if '--check' in sys.argv:
    print('Hilo', round(D_HILO), 'Ofunato', round(D_OFU), 'est h', 15 * D_OFU / D_HILO, 'speed km/h', D_HILO / 15)
    for k, v in SITES.items():
        print(k, round(gc(*EPI04, *v)))
