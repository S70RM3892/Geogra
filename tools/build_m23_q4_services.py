"""通し演習23 第4問 第3次産業と情報通信（解答番号 15〜19）
データ（元リポジトリの取得済みデータを読むだけ。取得日・出典は kaisetsu.md）:
  tools/data/m12_q4_services.json（World Bank WDI、商業動態統計）
  tools/data/m12_q1_connect.json（World Bank WDI）
問5の図は模式図。
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m2324lib as L

ORIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data') + '/'
SV = json.load(open(ORIG + 'm12_q4_services.json', encoding='utf-8'))
CN = json.load(open(ORIG + 'm12_q1_connect.json', encoding='utf-8'))['data']
WB = SV['wb']
DEP = SV['estat']['formats']['百貨店']

# 問1 百貨店の品目別割合
YEARS1 = ['1991', '2000', '2008', '2015', '2019', '2020', '2025']
cols = DEP['cols']
def share(y, c):
    r = DEP['rows'][y]
    return r[cols.index(c)] / r[0] * 100
CAT1 = {'ア': '身の回り品', 'イ': '飲食料品', 'ウ': '衣料品'}
ser1 = [(k, [(int(y), share(y, c)) for y in YEARS1], d, m) for (k, c), d, m in zip(CAT1.items(), ['', '5 3', '2 2'], ['ci', 'sq', 'tri'])]
lab1 = {k: (2025, share('2025', c), -14, -8, k) for k, c in CAT1.items()}
g1 = L.line_chart(ser1, (1991, 2025), 0, 60, 10, w=600, h=300, ylab='（%）', xticks=[1991, 2000, 2008, 2015, 2020, 2025], labels=lab1)

# 問2 サービス輸出の構成（2023年）
IND = [('BX.GSR.TRVL.ZS', '旅行'), ('BX.GSR.TRAN.ZS', '輸送'), ('BX.GSR.INSF.ZS', '保険・金融'), ('BX.GSR.CCIS.ZS', '通信・コンピュータ・情報')]
def comp(c, y='2023'):
    v = [WB[c][i][y] for i, _ in IND]
    return v + [100 - sum(v)]
ROW2 = {'ア': 'SGP', 'イ': 'EGY', 'ウ': 'CHE'}
NAME2 = {'SGP': 'シンガポール', 'EGY': 'エジプト', 'CHE': 'スイス'}
g2 = L.hbars([(k, L.pct_round(comp(c))) for k, c in ROW2.items()] + [('日本', L.pct_round(comp('JPN')))],
             [n for _, n in IND] + ['その他'], fills=['#222', '#fff', '#999', 'url(#hatch)', '#ddd'])
MAP2 = L.mapsvg({'width': 600, 'height': 270, 'extent': [[-8, -8], [112, 57]], 'proj': 'eqr', 'points': [
    {'lon': 8.2, 'lat': 46.8, 'label': 'Ａ', 'dy': -9}, {'lon': 30.8, 'lat': 26.8, 'label': 'Ｂ', 'dy': -9}, {'lon': 103.82, 'lat': 1.35, 'label': 'Ｃ', 'dy': -9}]})

# 問3 旅行の割合の推移
C3 = {'日本': 'JPN', 'スペイン': 'ESP', 'タイ': 'THA'}
ser3 = [(k, [(y, WB[c]['BX.GSR.TRVL.ZS'][str(y)]) for y in range(2010, 2025)], d, m) for (k, c), d, m in zip(C3.items(), ['', '5 3', '2 2'], ['ci', 'sq', 'tri'])]
lab3 = {'日本': (2013, 11.1, 0, -10, '日本'), 'スペイン': (2013, 52.8, 0, -10, 'スペイン'), 'タイ': (2016, 70.2, 0, -12, 'タイ')}
g3 = L.line_chart(ser3, (2010, 2024), 0, 80, 10, w=600, h=300, ylab='（%）', xticks=list(range(2010, 2025, 2)), labels=lab3)

# 問4 情報通信の指標（2024年）
def v4(c, i):
    return CN[c][i]['2024'] if CN[c][i].get('2024') is not None else CN[c][i]['2023']
ROW4 = {'ア': 'QAT', 'イ': 'KEN', 'ウ': 'EST', '日本': 'JPN'}
t4 = L.table(['', 'インターネット<br>利用者の割合（%）', '携帯電話契約数<br>（人口100人当たり）', '固定ブロードバンド<br>契約数（人口100人当たり）', '安全なサーバーの数<br>（人口100万人当たり）'],
             [[k, f"{v4(c, 'IT.NET.USER.ZS'):.1f}", f"{v4(c, 'IT.CEL.SETS.P2'):.1f}", f"{v4(c, 'IT.NET.BBND.P2'):.1f}", f"{v4(c, 'IT.NET.SECR.P6'):,.0f}"] for k, c in ROW4.items()])

# 問5 模式図
def central():
    import math
    w, h = 560, 330
    o = L.svg_open(w, h)
    def hexa(cx, cy, r, sw, dash=''):
        pts = ' '.join(f'{cx + r * math.cos(math.radians(60 * i + 30)):.1f},{cy + r * math.sin(math.radians(60 * i + 30)):.1f}' for i in range(6))
        d = f' stroke-dasharray="{dash}"' if dash else ''
        return f'<polygon points="{pts}" fill="none" stroke="#000" stroke-width="{sw}"{d}/>'
    cx, cy = 280, 165
    o += hexa(cx, cy, 150, 2.2)
    s3 = 150 / math.sqrt(3)
    for i in range(6):
        a = math.radians(60 * i)
        x, y = cx + 150 * math.cos(a) * 0.0 + s3 * math.sqrt(3) * math.cos(a + math.radians(30)) * 0, cy
    # 中位の中心地（6か所）
    mids = [(cx + 86.6 * math.cos(math.radians(60 * i)), cy + 86.6 * math.sin(math.radians(60 * i))) for i in range(6)]
    o += hexa(cx, cy, 50, 1.2, '5 3')
    for x, y in mids:
        o += hexa(x, y, 50, 1.2, '5 3')
    for x, y in mids:
        o += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="#fff" stroke="#000" stroke-width="1.5"/>'
    o += f'<circle cx="{cx}" cy="{cy}" r="9" fill="#000"/>' + L.lbl(cx, cy - 14, 'Ｐ', 14)
    o += L.lbl(mids[0][0] + 14, mids[0][1] - 10, 'Ｑ', 14)
    o += '<circle cx="40" cy="20" r="7" fill="#000"/>' + L.txt(54, 25, '高次の中心地', 11, 'start')
    o += '<circle cx="40" cy="42" r="5" fill="#fff" stroke="#000" stroke-width="1.5"/>' + L.txt(54, 47, '低次の中心地', 11, 'start')
    o += '<line x1="400" y1="20" x2="430" y2="20" stroke="#000" stroke-width="2.2"/>' + L.txt(436, 25, 'ｘの商圏', 11, 'start')
    o += '<line x1="400" y1="42" x2="430" y2="42" stroke="#000" stroke-width="1.2" stroke-dasharray="5 3"/>' + L.txt(436, 47, 'ｙの商圏', 11, 'start')
    return o + '</svg>'

body = f'''
<h1>第4問　第3次産業と情報通信（配点 17）</h1>
<p class="meta">解答番号 15 〜 19 ／ 目標 11分 ／ 通し演習23</p>
<p class="lead">商業・サービス業と情報通信に関する次の問い（問1〜5）に答えよ。</p>

<section>
<p><span class="q">問1</span>　日本の百貨店の年間販売額は，1991年の約12.1兆円から2025年には約6.2兆円に減少し，販売される商品の構成も変化した。次の図1は，日本の百貨店の販売額に占める衣料品，身の回り品（かばん・アクセサリー・時計など），飲食料品の割合の推移を示したものであり，ア〜ウはこれらのいずれかである。品目名とア〜ウとの正しい組合せを，後の①〜⑥のうちから一つ選べ。{L.mark(15)}</p>
<p class="figtitle">図1</p>{g1}
<p class="src">1991，2000，2008，2015，2019，2020，2025年の値を示した。経済産業省「商業動態統計」により作成。</p>
{L.choices(['衣料品', '身の回り品', '飲食料品'], L.perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問2</span>　次の図2中のＡ〜Ｃは三つの国の位置を示したものであり，図3中のア〜ウは，Ａ〜Ｃのいずれかの国のサービス輸出額の内訳を，日本と比較して示したものである。Ａ〜Ｃとア〜ウとの正しい組合せを，後の①〜⑥のうちから一つ選べ。{L.mark(16)}</p>
<p class="figtitle">図2</p>{MAP2}
<p class="figtitle">図3</p>{g2}
<p class="src">統計年次は2023年。財の輸送や旅客の運賃などは「輸送」，外国人旅行者が国内で支払う宿泊費や飲食費などは「旅行」に含まれる。World Bank, World Development Indicators により作成。</p>
{L.choices(['Ａ', 'Ｂ', 'Ｃ'], L.perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問3</span>　次の図4は，日本，スペイン，タイの3か国について，サービス輸出額に占める旅行の割合の推移を示したものである。図4から読み取れることを述べた文として<b>適当でないもの</b>を，次の①〜④のうちから一つ選べ。{L.mark(17)}</p>
<p class="figtitle">図4</p>{g3}
<p class="src">World Bank, World Development Indicators により作成。</p>
{L.opts(['2019年には，タイのサービス輸出額の7割以上を旅行が占めていた。',
         '日本の旅行の割合は，2010年から2019年にかけて2倍以上になった。',
         '2021年には，3か国のいずれも，旅行の割合が2019年の半分以下に低下した。',
         '2024年には，日本の旅行の割合が2019年の水準を上回った。'])}
</section>

<section>
<p><span class="q">問4</span>　次の表1中のア〜ウは，エストニア，カタール，ケニアのいずれかについて，情報通信に関する指標を日本と比較して示したものである。なお，安全なサーバーとは，インターネット上の取引などで使われる，暗号化した通信に対応したサーバーである。エストニアに該当するものと，エストニアについて述べた文との組合せとして最も適当なものを，後の①〜⑥のうちから一つ選べ。{L.mark(18)}</p>
<p class="figtitle">表1</p>{t4}
<p class="src">統計年次は2024年（日本の固定ブロードバンド契約数と携帯電話契約数は2023年）。World Bank, World Development Indicators により作成。</p>
<div class="memo"><b>エストニアについて述べた文</b><br>
ｍ　ソ連から独立した後，行政手続きや選挙の投票をインターネットで行える仕組みを整え，情報通信技術を用いた企業の起業が盛んになった。<br>
ｎ　携帯電話を使った送金や決済のサービスが早くから普及し，銀行の支店が少ない農村部でも，現金を持たずに買い物ができるようになった。</div>
{L.choices(['エストニア', '述べた文'], [['ア', 'ア', 'イ', 'イ', 'ウ', 'ウ'], ['ｍ', 'ｎ', 'ｍ', 'ｎ', 'ｍ', 'ｎ']])}
</section>

<section>
<p><span class="q">問5</span>　次の図5は，商業施設が立地する中心地と，その商圏（施設を利用する人が住む範囲）の関係を模式的に示したものである。図5中のｘとｙは，百貨店とコンビニエンスストアのいずれかの商圏である。百貨店の商圏と，近年の変化について述べた文との組合せとして最も適当なものを，後の①〜④のうちから一つ選べ。{L.mark(19)}</p>
<p class="figtitle">図5（模式図）</p>{central()}
<div class="memo"><b>近年の変化について述べた文</b><br>
Ｅ　自動車の普及やインターネット通販の拡大により，Ｑのような中心地の商店街から客が離れる一方で，Ｐでも地方都市の中心部では百貨店の閉店が相次いだ。<br>
Ｆ　インターネット通販の拡大により，Ｐの百貨店はＱの商店から客を奪うようになり，Ｐの百貨店の数は全国的に増加した。</div>
{L.choices(['百貨店の商圏', '述べた文'], [['ｘ', 'ｘ', 'ｙ', 'ｙ'], ['Ｅ', 'Ｆ', 'Ｅ', 'Ｆ']])}
</section>
<p class="src" style="margin-top:32px">統計の出典：経済産業省「商業動態統計」（e-Stat），World Bank, World Development Indicators。地図：Natural Earth（world-atlas）。図5は模式図。</p>'''

KEYS = [L.perm_index(['ウ', 'ア', 'イ']), L.perm_index(['ウ', 'イ', 'ア']), 3, 5, 1]
key = {'title': '第4問　第3次産業と情報通信', 'dai': 4, 'start': 15, 'keys': KEYS, 'points': [3, 4, 3, 4, 3], 'n': [6, 6, 4, 6, 4]}
L.write_daimon('m23_q4_services', '', body, key, '通し演習23 第4問 第3次産業と情報通信')
if '--check' in sys.argv:
    for y in YEARS1:
        print(y, [round(share(y, c), 1) for c in CAT1.values()])
    for k, c in ROW2.items():
        print(k, c, [round(x, 1) for x in comp(c)], L.pct_round(comp(c)))
    for k, c in ROW4.items():
        print(k, c, [v4(c, i) for i in ['IT.NET.USER.ZS', 'IT.CEL.SETS.P2', 'IT.NET.BBND.P2', 'IT.NET.SECR.P6']])
    print('JPN cel/bbnd years', {k: max(y for y, v in CN['JPN'][k].items() if v is not None) for k in ['IT.CEL.SETS.P2', 'IT.NET.BBND.P2', 'IT.NET.USER.ZS', 'IT.NET.SECR.P6']})
