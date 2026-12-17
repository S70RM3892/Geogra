"""通し演習23 第3問 気候区分とハイサーグラフ（解答番号 9〜14）
データ: tools/data/m2324_jma_world_normals.json（気象庁「世界の地点別平年値」1991〜2020年、build_m2324_jma_data.py）
出力: practice/m23_q3_climate/{index.html,key.json}（kaisetsu.md は手で書いた）
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m2324lib as L

S = json.load(open(os.path.join(L.HERE, 'data', 'm2324_jma_world_normals.json'), encoding='utf-8'))['stations']
T = lambda k: S[k]['temp_c']
P = lambda k: S[k]['prcp_mm']
mean = lambda v: sum(v) / len(v)
f1 = lambda x: f'{x:.1f}'

# ---- 問1 ハイサーグラフ（リスボン・パース・ブエノスアイレス）----
Q1 = {'ア': 'ブエノスアイレス（エセイサ）', 'イ': 'リスボン', 'ウ': 'パース'}
Q1MAP = L.mapsvg({'width': 600, 'height': 310, 'rotate': [-20, 0], 'points': [
    {'lon': S['リスボン']['lon'], 'lat': S['リスボン']['lat'], 'label': 'Ａ', 'dx': -12, 'dy': -8},
    {'lon': S['パース']['lon'], 'lat': S['パース']['lat'], 'label': 'Ｂ', 'dx': -14, 'dy': -6},
    {'lon': S['ブエノスアイレス（エセイサ）']['lon'], 'lat': S['ブエノスアイレス（エセイサ）']['lat'], 'label': 'Ｃ', 'dx': 14, 'dy': -6}],
    'graticule': True, 'gstep': [180, 30], 'sphere': True})
q1g = ''.join(L.hythergraph(T(v), P(v), title=k, w=240, h=240, tmin=0, tmax=30, pmax=160, tstep=5, pstep=40) for k, v in Q1.items())

# ---- 問2 乾燥限界（マドリード・ウランバートル・テヘラン）----
Q2 = ['マドリード', 'ウランバートル', 'テヘラン']
def summer(k):
    return sum(P(k)[3:9])
q2t = L.table(['', '年平均気温（℃）', '年降水量（mm）', '4〜9月の降水量の合計（mm）'],
              [[k, f1(mean(T(k))), f1(sum(P(k))), f1(summer(k))] for k in Q2])
Q2MAP = L.mapsvg({'width': 600, 'height': 230, 'extent': [[-12, 28], [112, 56]], 'proj': 'eqr', 'points': [
    {'lon': S[k]['lon'], 'lat': S[k]['lat'], 'label': k, 'size': 13, 'dy': -9, 'dx': (-34 if k == 'ウランバートル' else 0)} for k in Q2]})
Q2CH = [(a, b, c) for a in ('Cs', 'BS') for b in ('Dw', 'BS') for c in ('BS', 'BW')]

# ---- 問3 ソウル・シェンヤン・ウラジオストク ----
Q3 = {'ア': 'シェンヤン', 'イ': 'ウラジオストク', 'ウ': 'ソウル'}
Q3MAP = L.mapsvg({'width': 420, 'height': 300, 'extent': [[112, 30], [142, 48]], 'proj': 'mercator', 'detail': 50, 'points': [
    {'lon': S['ソウル']['lon'], 'lat': S['ソウル']['lat'], 'label': 'Ａ', 'dx': -14, 'dy': 4},
    {'lon': S['シェンヤン']['lon'], 'lat': S['シェンヤン']['lat'], 'label': 'Ｂ', 'dx': -14, 'dy': -4},
    {'lon': S['ウラジオストク']['lon'], 'lat': S['ウラジオストク']['lat'], 'label': 'Ｃ', 'dx': 14, 'dy': -6}]})
q3g = ''.join(L.hythergraph(T(v), P(v), title=k, w=240, h=250, tmin=-15, tmax=30, pmax=450, tstep=5, pstep=150) for k, v in Q3.items())

# ---- 問4 熱帯の気候区（マナウス・ヤンゴン・ダーウィン）----
Q4 = {'ア': 'ダーウィン', 'イ': 'ヤンゴン', 'ウ': 'マナウス'}
Q4MAP = L.mapsvg({'width': 620, 'height': 260, 'extent': [[-80, -22], [150, 25]], 'proj': 'eqr', 'points': [
    {'lon': S['マナウス']['lon'], 'lat': S['マナウス']['lat'], 'label': 'Ａ', 'dy': -9},
    {'lon': S['ヤンゴン']['lon'], 'lat': S['ヤンゴン']['lat'], 'label': 'Ｂ', 'dy': -9},
    {'lon': S['ダーウィン']['lon'], 'lat': S['ダーウィン']['lat'], 'label': 'Ｃ', 'dy': 22}], 'graticule': True, 'gstep': [360, 23.44]})
def mm(k):
    p = P(k)
    i, j = p.index(max(p)), p.index(min(p))
    return f'{i + 1}月　{max(p):.1f}', f'{j + 1}月　{min(p):.1f}'
q4t = L.table(['', '年降水量（mm）', '降水量が最も多い月（mm）', '降水量が最も少ない月（mm）'],
              [[k, f1(sum(P(v))), *mm(v)] for k, v in Q4.items()])

# ---- 問5 アンデス（ボゴタ・リマ・ラパス）----
Q5 = {'ア': 'リマ', 'イ': 'ラパス', 'ウ': 'ボゴタ'}
Q5MAP = L.mapsvg({'width': 300, 'height': 360, 'extent': [[-84, -24], [-60, 10]], 'proj': 'mercator', 'detail': 50, 'points': [
    {'lon': S['ボゴタ']['lon'], 'lat': S['ボゴタ']['lat'], 'label': 'Ａ', 'dx': 14, 'dy': -4},
    {'lon': S['リマ']['lon'], 'lat': S['リマ']['lat'], 'label': 'Ｂ', 'dx': -14, 'dy': -4},
    {'lon': S['ラパス']['lon'], 'lat': S['ラパス']['lat'], 'label': 'Ｃ', 'dx': 14, 'dy': -4}]})
q5g = ''.join(L.hythergraph(T(v), P(v), title=k, w=240, h=240, tmin=0, tmax=30, pmax=160, tstep=5, pstep=40) for k, v in Q5.items())

# ---- 問6 北緯50度前後の5都市 ----
Q6 = ['バンクーバー', 'ウィニペグ', 'ロンドン（ヒースロー）', 'モスクワ', 'イルクーツク']
def ll(k):
    la, lo = S[k]['lat'], S[k]['lon']
    return f'{abs(la):.1f}°{"N" if la > 0 else "S"}　{abs(lo):.1f}°{"E" if lo > 0 else "W"}'
q6t = L.table(['', '緯度・経度', '最寒月の<br>平均気温（℃）', '最暖月の<br>平均気温（℃）', '年降水量<br>（mm）'],
              [[k.replace('（ヒースロー）', ''), ll(k), f1(min(T(k))), f1(max(T(k))), f1(sum(P(k)))] for k in Q6])
q6g = (L.climograph(T('バンクーバー'), P('バンクーバー'), title='バンクーバー', w=280, h=230, tmin=-20, tmax=30, pmax=200, pstep=50)
       + L.climograph(T('ウィニペグ'), P('ウィニペグ'), title='ウィニペグ', w=280, h=230, tmin=-20, tmax=30, pmax=200, pstep=50))

SRC = '気象庁「世界の地点別平年値」（1991〜2020年の平年値）により作成。'
body = f'''
<h1>第3問　気候区分とハイサーグラフ（配点 21）</h1>
<p class="meta">解答番号 9 〜 14 ／ 目標 13分 ／ 通し演習23</p>
<p class="lead">世界の気候区分と気候の特徴に関する次の問い（問1〜6）に答えよ。</p>

<section>
<p><span class="q">問1</span>　次の図1中のＡ〜Ｃは，年平均気温が17〜19℃の三つの都市の位置を示したものであり，図2中のア〜ウは，Ａ〜Ｃのいずれかの都市における月平均気温と月降水量をハイサーグラフで示したものである。Ａ〜Ｃとア〜ウとの正しい組合せを，後の①〜⑥のうちから一つ選べ。{L.mark(9)}</p>
<p class="figtitle">図1</p>{Q1MAP}
<p class="figtitle">図2</p><div class="row">{q1g}</div>
<p class="src">ハイサーグラフは，1月から12月までの各月の値を順に結んだもの。図中の数字は月を示す。{SRC}</p>
{L.choices(['Ａ', 'Ｂ', 'Ｃ'], L.perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問2</span>　ケッペンの気候区分では，まず乾燥帯（Ｂ）であるかどうかを判定し，乾燥帯でない場合に，気温によって他の気候帯を判定する。次の資料1は乾燥帯の判定のしかたを示したものであり，表1は，図3中の三つの都市の気候の値を示したものである。資料1と表1から判定される三つの都市の気候区の組合せとして最も適当なものを，後の①〜⑧のうちから一つ選べ。{L.mark(10)}</p>
<div class="memo"><b>資料1</b>　年平均気温を <i>t</i>（℃），年降水量を <i>r</i>（mm）とし，乾燥限界 <i>R</i>（mm）を次のように定める。<br>
・夏の半年（北半球では4〜9月）の降水量が年降水量の70%以上のとき　<i>R</i>＝20<i>t</i>＋280<br>
・冬の半年（北半球では10〜3月）の降水量が年降水量の70%以上のとき　<i>R</i>＝20<i>t</i><br>
・どちらにもあてはまらないとき　<i>R</i>＝20<i>t</i>＋140<br>
<i>r</i> が <i>R</i> 未満であれば乾燥帯とし，そのうち <i>r</i> が <i>R</i> の2分の1未満であれば砂漠気候（BW），2分の1以上であればステップ気候（BS）とする。</div>
<p class="figtitle">図3</p>{Q2MAP}
<p class="figtitle">表1</p>{q2t}
<p class="src">{SRC}</p>
{L.vchoices(['マドリード', 'ウランバートル', 'テヘラン'], [list(c) for c in Q2CH])}
<p class="src" style="text-align:left">Ｃｓ：地中海性気候　Ｄｗ：亜寒帯冬季少雨気候　ＢＳ：ステップ気候　ＢＷ：砂漠気候</p>
</section>

<section>
<p><span class="q">問3</span>　次の図4中のＡ〜Ｃは東アジアの三つの都市の位置を示したものであり，図5中のア〜ウは，Ａ〜Ｃのいずれかの都市のハイサーグラフである。また，資料2は，ケッペンの気候区分の一部の基準を示したものである。Ｃに該当するハイサーグラフと，Ｃの気候区との組合せとして最も適当なものを，後の①〜⑥のうちから一つ選べ。{L.mark(11)}</p>
<p class="figtitle">図4</p>{Q3MAP}
<p class="figtitle">図5</p><div class="row">{q3g}</div>
<p class="src">図中の数字は月を示す。{SRC}</p>
<div class="memo"><b>資料2</b>　最寒月の平均気温が－3℃以上であれば温帯（Ｃ），－3℃未満で最暖月の平均気温が10℃以上であれば亜寒帯（Ｄ）とする。冬の最少雨月の降水量が夏の最多雨月の10分の1未満であれば冬季少雨（ｗ）とする。最暖月の平均気温が22℃以上であれば ａ，22℃未満で月平均気温10℃以上の月が4か月以上あれば ｂ とする。</div>
{L.choices(['ハイサーグラフ', '気候区'], [['ア', 'ア', 'イ', 'イ', 'ウ', 'ウ'], ['Ｄｗａ', 'Ｄｗｂ', 'Ｄｗａ', 'Ｄｗｂ', 'Ｄｗａ', 'Ｄｗｂ']])}
</section>

<section>
<p><span class="q">問4</span>　熱帯（Ａ）は，最少雨月の降水量によって細かく区分される。次の資料3はその基準を示したものである。また，図6中のＡ〜Ｃは熱帯の三つの都市の位置を示したものであり，表2中のア〜ウは，Ａ〜Ｃのいずれかの都市の降水量を示したものである。Ｂに該当するものと，Ｂの気候区との組合せとして最も適当なものを，後の①〜⑥のうちから一つ選べ。{L.mark(12)}</p>
<div class="memo"><b>資料3</b>　年降水量を <i>r</i>（mm）とする。最少雨月の降水量が60mm以上であれば熱帯雨林気候（Ａｆ）とする。60mm未満のときは，最少雨月の降水量が（100－<i>r</i>／25）mm以上であれば熱帯モンスーン気候（Ａｍ），未満であればサバナ気候（Ａｗ）とする。</div>
<p class="figtitle">図6</p>{Q4MAP}
<p class="src">図中の緯線は，北緯23.4度，赤道，南緯23.4度を示す。</p>
<p class="figtitle">表2</p>{q4t}
<p class="src">{SRC}</p>
{L.choices(['Ｂに該当するもの', 'Ｂの気候区'], [['ア', 'ア', 'イ', 'イ', 'ウ', 'ウ'], ['Ａｍ', 'Ａｗ', 'Ａｍ', 'Ａｗ', 'Ａｍ', 'Ａｗ']])}
</section>

<section>
<p><span class="q">問5</span>　次の図7中のＡ〜Ｃは南アメリカの三つの都市の位置を示したものであり，図8中のア〜ウは，Ａ〜Ｃのいずれかの都市のハイサーグラフである。Ａ〜Ｃとア〜ウとの正しい組合せを，後の①〜⑥のうちから一つ選べ。{L.mark(13)}</p>
<p class="figtitle">図7</p>{Q5MAP}
<p class="figtitle">図8</p><div class="row">{q5g}</div>
<p class="src">図中の数字は月を示す。{SRC}</p>
{L.choices(['Ａ', 'Ｂ', 'Ｃ'], L.perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問6</span>　次の表3は，北緯50度前後にある五つの都市の気温と降水量を示したものであり，図9は，そのうちの二つの都市の雨温図である。表3と図9について述べた後の会話文中の下線部①〜④のうちから，<b>適当でないもの</b>を一つ選べ。{L.mark(14)}</p>
<p class="figtitle">表3</p>{q6t}
<p class="figtitle">図9</p><div class="row">{q6g}</div>
<p class="src">{SRC}</p>
<div class="memo">
ミオ：バンクーバーとウィニペグは緯度がほぼ同じだね。表3から気温の年較差を計算すると，①<u>ウィニペグの年較差はバンクーバーの2倍以上になる</u>よ。<br>
ケン：バンクーバーは，冬に雨が多いね。図9を見ると，②<u>11月から翌年1月までの3か月の降水量が，年降水量の半分以上を占めている</u>よ。偏西風が運ぶ湿った空気が，海岸に沿った山脈にぶつかるからだね。<br>
ミオ：ヨーロッパでも，③<u>ロンドンとモスクワの最寒月の平均気温の差は10℃以上あるのに，最暖月の平均気温の差は1℃未満</u>だね。<br>
ケン：ユーラシア大陸の内陸のイルクーツクと，北アメリカ大陸の内陸のウィニペグを比べると，④<u>気温の年較差はイルクーツクの方がわずかに大きいが，その差は1℃未満で，最寒月の平均気温の差も1℃未満</u>だよ。
</div>
</section>
<p class="src" style="margin-top:32px">統計の出典：気象庁「世界の地点別平年値」（1991〜2020年）。地図：Natural Earth（world-atlas）。</p>'''

KEYS = [L.perm_index(['イ', 'ウ', 'ア']), Q2CH.index(('BS', 'BS', 'BS')) + 1, 4, 3, L.perm_index(['ウ', 'ア', 'イ']), 2]
key = {'title': '第3問　気候区分とハイサーグラフ', 'dai': 3, 'start': 9, 'keys': KEYS, 'points': [3, 4, 3, 4, 3, 4], 'n': [6, 8, 6, 6, 6, 4]}
L.write_daimon('m23_q3_climate', '', body, key, '通し演習23 第3問 気候区分とハイサーグラフ')

if '--check' in sys.argv:
    for k in Q2:
        t, p = mean(T(k)), sum(P(k)); s = summer(k) / p
        R = 20 * round(t, 1) + (280 if s >= .7 else 0 if s <= .3 else 140)
        print(k, round(t, 1), p, f'{s*100:.1f}%', R, 'B' if p < R else '-', 'BW' if p < R / 2 else 'BS')
    for k in Q4.values():
        p = P(k); r = sum(p); print(k, r, min(p), 100 - r / 25)
    for k in Q6:
        print(k, max(T(k)) - min(T(k)))
    v = P('バンクーバー'); print('Van NDJ', (v[10] + v[11] + v[0]) / sum(v))
