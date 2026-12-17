"""通し演習23 第6問 メキシコと中央アメリカ（解答番号 26〜30）
データ: tools/data/m23_q6_mexico_wb.json（World Bank WDI）、tools/data/m2324_jma_world_normals.json（気象庁）
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m2324lib as L

W = json.load(open(os.path.join(L.HERE, 'data', 'm23_q6_mexico_wb.json'), encoding='utf-8'))
S = json.load(open(os.path.join(L.HERE, 'data', 'm2324_jma_world_normals.json'), encoding='utf-8'))['stations']
JA = {'MEX': 'メキシコ', 'GTM': 'グアテマラ', 'HND': 'ホンジュラス', 'SLV': 'エルサルバドル', 'NIC': 'ニカラグア', 'CRI': 'コスタリカ', 'PAN': 'パナマ'}
ISO_N = {'MEX': '484', 'GTM': '320', 'HND': '340', 'SLV': '222', 'NIC': '558', 'CRI': '188', 'PAN': '591'}

mc, me = S['メキシコシティ'], S['メリダ']
MAP = L.mapsvg({'width': 600, 'height': 380, 'proj': 'mercator', 'detail': 50, 'extent': [[-118, 6], [-76, 33]],
                'points': [{'lon': mc['lon'], 'lat': mc['lat'], 'label': 'ｐ', 'dx': -12, 'dy': -6, 'size': 14},
                           {'lon': me['lon'], 'lat': me['lat'], 'label': 'ｑ', 'dx': 12, 'dy': -6, 'size': 14},
                           {'lon': -102.5, 'lat': 24.0, 'label': 'Ａ', 'mk': 'none', 'size': 15},
                           {'lon': -86.6, 'lat': 14.8, 'label': 'Ｂ', 'mk': 'none', 'size': 15},
                           {'lon': -80.3, 'lat': 8.5, 'label': 'Ｃ', 'mk': 'none', 'size': 15}],
                'graticule': True, 'gstep': [10, 10]})
g1 = (L.hythergraph(mc['temp_c'], mc['prcp_mm'], title='Ｘ', w=250, h=250, tmin=10, tmax=30, pmax=250, tstep=5, pstep=50)
      + L.hythergraph(me['temp_c'], me['prcp_mm'], title='Ｙ', w=250, h=250, tmin=10, tmax=30, pmax=250, tstep=5, pstep=50))

# 問2 送金
ROW2 = {'ア': 'PAN', 'イ': 'MEX', 'ウ': 'HND'}
t2 = L.table(['', '個人送金の受取額<br>（億ドル）', '個人送金の受取額の<br>GDPに対する割合（%）'],
             [[k, f"{W['BX.TRF.PWKR.CD.DT'][c] / 1e8:,.0f}", f"{W['BX.TRF.PWKR.DT.GD.ZS'][c]:.1f}"] for k, c in ROW2.items()])

# 問3 商品輸出の構成
def comp3(c):
    f, m, o = W['TX.VAL.FOOD.ZS.UN'][c], W['TX.VAL.MANF.ZS.UN'][c], W['TX.VAL.MMTL.ZS.UN'][c]
    return L.pct_round([f, m, o, max(0, 100 - f - m - o)])
ROW3 = {'カ': 'MEX', 'キ': 'CRI', 'ク': 'PAN'}
g3 = L.hbars([(k, comp3(c)) for k, c in ROW3.items()], ['食料品', '工業製品', '鉱石・金属', 'その他'], fills=['#999', '#fff', '#222', '#ddd'])

# 問4 散布図
def scatter():
    w, h = 520, 360
    Lm, R, T, B = 60, 20, 24, 46
    pw, ph = w - Lm - R, h - T - B
    X = lambda v: Lm + v / 20000 * pw
    Y = lambda v: T + ph - v / 35 * ph
    o = L.svg_open(w, h)
    o = L.axes(o, Lm, T, pw, ph, [(v, X(v)) for v in range(0, 20001, 5000)], [(v, Y(v)) for v in range(0, 36, 5)],
               xlab='1人当たりGDP（ドル）', ylab='農業就業者の割合（%）', xfmt=lambda v: f'{v:,}')
    off = {'MEX': (0, 16), 'CRI': (-4, 16), 'PAN': (0, -9), 'GTM': (0, -9), 'SLV': (8, 16), 'HND': (0, -9), 'NIC': (6, 16)}
    for c in JA:
        x, y = X(W['NY.GDP.PCAP.CD'][c]), Y(W['SL.AGR.EMPL.ZS'][c])
        o += L.marker('ci', x, y, 4) + L.txt(x + off[c][0], y + off[c][1], JA[c], 12)
    return o + '</svg>'
g4 = scatter()

body = f'''
<h1>第6問　メキシコと中央アメリカ（配点 17）</h1>
<p class="meta">解答番号 26 〜 30 ／ 目標 10分 ／ 通し演習23</p>
<p class="lead">メキシコと中央アメリカに関する次の図1を見て，後の問い（問1〜5）に答えよ。</p>
<p class="figtitle">図1</p>{MAP}

<section>
<p><span class="q">問1</span>　次の図2中のＸとＹは，図1中の地点ｐとｑのいずれかにおける月平均気温と月降水量をハイサーグラフで示したものである。地点ｐに該当するハイサーグラフと，ｐとｑの気温の違いの理由について述べた文との組合せとして最も適当なものを，後の①〜④のうちから一つ選べ。{L.mark(26)}</p>
<p class="figtitle">図2</p><div class="row">{g1}</div>
<p class="src">図中の数字は月を示す。気象庁「世界の地点別平年値」（1991〜2020年）により作成。</p>
<div class="memo">
ｓ　ｐは標高が2,000mを超える高原にあるため，ｑと緯度がほぼ同じでも年間を通して気温が低い。<br>
ｔ　ｐは沖合を流れる寒流の影響を強く受けるため，ｑと緯度がほぼ同じでも年間を通して気温が低い。</div>
{L.choices(['ｐのハイサーグラフ', '理由'], [['Ｘ', 'Ｘ', 'Ｙ', 'Ｙ'], ['ｓ', 'ｔ', 'ｓ', 'ｔ']])}
</section>

<section>
<p><span class="q">問2</span>　メキシコや中央アメリカの国々からは，アメリカ合衆国などに多くの人が働きに出ており，母国の家族に送金している。次の表1中のア〜ウは，図1中のＡ〜Ｃのいずれかの国が国外から受け取った個人送金の額と，その額のGDP（国内総生産）に対する割合を示したものである。Ａ〜Ｃとア〜ウとの正しい組合せを，後の①〜⑥のうちから一つ選べ。{L.mark(27)}</p>
<p class="figtitle">表1</p>{t2}
<p class="src">統計年次は2023年。World Bank, World Development Indicators により作成。</p>
{L.choices(['Ａ', 'Ｂ', 'Ｃ'], L.perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問3</span>　次の図3中のカ〜クは，コスタリカ，パナマ，メキシコのいずれかの国の商品輸出額の品目別の構成を示したものである。国名とカ〜クとの正しい組合せを，後の①〜⑥のうちから一つ選べ。{L.mark(28)}</p>
<p class="figtitle">図3</p>{g3}
<p class="src">統計年次は2023年。工業製品には機械類，化学製品，衣類などを含み，食料品には農産物と水産物を含む。World Bank, World Development Indicators により作成。</p>
{L.choices(['コスタリカ', 'パナマ', 'メキシコ'], L.perm3('カ', 'キ', 'ク'))}
</section>

<section>
<p><span class="q">問4</span>　次の図4は，メキシコと中央アメリカの7か国について，1人当たりGDPと，就業者に占める農業就業者の割合を示したものである。図4について述べた後の文ａとｂの正誤の組合せとして正しいものを，後の①〜④のうちから一つ選べ。{L.mark(29)}</p>
<p class="figtitle">図4</p>{g4}
<p class="src">統計年次は2023年。World Bank, World Development Indicators により作成。</p>
<div class="memo">
ａ　7か国では，1人当たりGDPが高い国ほど農業就業者の割合が低いという関係があり，この関係にあてはまらない国はない。<br>
ｂ　エルサルバドルは，1人当たりGDPがグアテマラとほぼ同じであるが，農業就業者の割合はグアテマラの半分以下である。</div>
{L.choices(['ａ', 'ｂ'], [['正', '正', '誤', '誤'], ['正', '誤', '正', '誤']])}
</section>

<section>
<p><span class="q">問5</span>　メキシコと中央アメリカの自然と社会について述べた文として<b>適当でないもの</b>を，次の①〜④のうちから一つ選べ。{L.mark(30)}</p>
{L.opts(['図1中のｑがあるユカタン半島は石灰岩の台地が広がり，地表を流れる川が少ないため，セノーテと呼ばれる泉が古くから水源として利用されてきた。',
         'メキシコでは，スペイン語が公用語として広く使われ，国民の多くがカトリックを信仰している。',
         '中央アメリカの太平洋側は，安定陸塊が広がるため火山や地震が少なく，大規模な地震の被害を受けたことがない。',
         'メキシコでは，アメリカ合衆国との国境に近い地域に，輸出向けの製品を組み立てる工場が多く立地している。'])}
</section>
<p class="src" style="margin-top:32px">統計の出典：気象庁「世界の地点別平年値」，World Bank, World Development Indicators。地図：Natural Earth（world-atlas）。</p>'''

KEYS = [1, L.perm_index(['イ', 'ウ', 'ア']), L.perm_index(['キ', 'ク', 'カ'], labels=('カ', 'キ', 'ク')), 3, 3]
key = {'title': '第6問　メキシコと中央アメリカ', 'dai': 6, 'start': 26, 'keys': KEYS, 'points': [3, 4, 3, 4, 3], 'n': [4, 6, 6, 4, 4]}
L.write_daimon('m23_q6_mexico', '', body, key, '通し演習23 第6問 メキシコと中央アメリカ')
if '--check' in sys.argv:
    for k, c in ROW3.items():
        print(k, c, comp3(c))
    print(sorted((round(W['NY.GDP.PCAP.CD'][c]), round(W['SL.AGR.EMPL.ZS'][c], 1), c) for c in JA))
