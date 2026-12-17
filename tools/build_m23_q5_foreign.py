"""通し演習23 第5問 日本の外国人住民（解答番号 20〜25）
データ: tools/data/m23_q5_moj.json（在留外国人統計の公表PDF）、
        tools/data/m13_q5_depopulation.json（住民基本台帳人口2025年1月1日、在留外国人統計2024年12月末の都道府県・在留資格別。読むだけ）
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m2324lib as L

M = json.load(open(os.path.join(L.HERE, 'data', 'm23_q5_moj.json'), encoding='utf-8'))
D13 = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'm13_q5_depopulation.json'), encoding='utf-8'))
JK = D13['q5']; ST = D13['q5_status']; NAT = ST['_全国_2023_2024']

# 問1 タイル地図（外国人住民の割合、2025年1月1日）
def c1(v):
    return 0 if v >= 3.0 else 1 if v >= 2.0 else 2 if v >= 1.5 else 3
cls1 = {p: c1(JK[p]['fr_share2025']) for p in L.PREF_TILES}
g1 = L.tilemap(cls1, ['3.0%以上', '2.0%以上3.0%未満', '1.5%以上2.0%未満', '1.5%未満'])

# 問2 在留資格（全国、2023年末・2024年末）
ROW2 = {'ア': '特定技能合計', 'イ': '永住者', 'ウ': '特別永住者'}
t2 = L.table(['', '2023年末（人）', '2024年末（人）', '増減率（%）'],
             [[k, f"{NAT[v]['2023']:,}", f"{NAT[v]['2024']:,}", f"{(NAT[v]['2024'] / NAT[v]['2023'] - 1) * 100:+.1f}"] for k, v in ROW2.items()])

# 問3 国籍別（2024年末）
N24 = M['2024']['nationality']
LAB3 = {'ネパール': 'ア', '韓国': 'イ', 'ベトナム': 'ウ'}
rows3 = [(LAB3.get(k, k), v[0], v[1]) for k, v in N24.items()]
def bars3():
    w, h = 690, 40 + 30 * len(rows3) + 30
    L0, pw = 110, 330
    o = L.svg_open(w, h)
    o += L.txt(L0 + pw / 2, 22, '在留外国人数（万人）', 12) + L.txt(L0 + pw + 40 + 80, 22, '前年からの増減（万人）', 12)
    for i, (n, a, d) in enumerate(rows3):
        y = 34 + i * 30
        o += L.txt(L0 - 8, y + 15, n, 13, 'end', bold=len(n) == 1)
        o += f'<rect x="{L0}" y="{y}" width="{a / 900000 * pw:.1f}" height="20" fill="#999" stroke="#000" stroke-width="0.6"/>' + L.txt(L0 + a / 900000 * pw + 4, y + 15, f'{a / 1e4:.1f}', 11, 'start')
        z = L0 + pw + 60
        bw = d / 80000 * 140
        x = z if bw >= 0 else z + bw
        o += f'<rect x="{x:.1f}" y="{y}" width="{abs(bw):.1f}" height="20" fill="#222"/>' + L.txt(z + max(bw, 0) + 4, y + 15, f'{d / 1e4:+.1f}', 11, 'start')
    y1 = 34 + len(rows3) * 30
    o += f'<line x1="{L0 + pw + 60}" y1="28" x2="{L0 + pw + 60}" y2="{y1}" stroke="#000"/>'
    for v in range(0, 91, 30):
        x = L0 + v * 1e4 / 900000 * pw
        o += f'<line x1="{x:.1f}" y1="{y1}" x2="{x:.1f}" y2="{y1 + 4}" stroke="#000"/>' + L.txt(x, y1 + 16, v, 10)
    return o + '</svg>'
g3 = bars3()

# 問4 都道府県の在留資格の構成（2024年末）
def grp(p):
    b = ST[p]['by_status']; t = ST[p]['total']
    g = {'永住者・定住者など': 0, '技術・人文知識・国際業務': 0, '留学': 0, '技能実習・特定技能': 0}
    for k, v in b.items():
        n = k.split('：')[1]
        if n in ('永住者', '定住者', '日本人の配偶者等', '永住者の配偶者等', '特別永住者'):
            g['永住者・定住者など'] += v
        elif n == '技術・人文知識・国際業務':
            g['技術・人文知識・国際業務'] += v
        elif n == '留学':
            g['留学'] += v
        elif n.startswith('技能実習') or n.startswith('特定技能'):
            g['技能実習・特定技能'] += v
    vals = list(g.values()) + [t - sum(g.values())]
    return t, vals
PREF4 = {'Ａ': '東京都', 'Ｂ': '愛知県', 'Ｃ': '宮崎県'}
ROW4 = {'ア': '宮崎県', 'イ': '東京都', 'ウ': '愛知県'}
g4map = L.tilemap({p: 3 for p in L.PREF_TILES}, [], marks={v: k for k, v in PREF4.items()}, size=30)
g4 = L.hbars([(k, L.pct_round(grp(v)[1])) for k, v in ROW4.items()],
             ['永住者・定住者など', '技術・人文知識・国際業務', '留学', '技能実習・特定技能', 'その他'], fills=['#222', '#fff', '#999', 'url(#hatch)', '#ddd'])

# 問5 都道府県別の在留外国人数（2014年末・2024年末）
P14, P24 = M['2014']['prefecture'], M['2024']['prefecture']
ROW5 = {'ア': '兵庫県', 'イ': '埼玉県', 'ウ': '静岡県'}
t5 = L.table(['', '2014年末（人）', '2024年末（人）', '2024年末／2014年末'],
             [[k, f'{P14[v]:,}', f'{P24[v]:,}', f'{P24[v] / P14[v]:.2f}倍'] for k, v in ROW5.items()]
             + [['全国', f"{M['2014']['total']:,}", f"{M['2024']['total']:,}", f"{M['2024']['total'] / M['2014']['total']:.2f}倍"]])

# 問6
T = JK['合計']
t6 = L.table(['', '2014年末', '2024年末'],
             [['在留外国人の総数（人）', f"{M['2014']['total']:,}", f"{M['2024']['total']:,}"],
              ['うち中国籍（人）', f"{M['2014']['nationality']['中国']:,}", f"{N24['中国'][0]:,}"]])
t6b = L.table(['', '2025年1月1日の人口（人）', '前年からの増減（人）'],
              [['日本人住民', f"{T['jp_pop2025']:,}", f"{T['jp_change']:,}"], ['外国人住民', f"{T['fr_pop2025']:,}", f"{T['fr_change']:+,}"]])

SRC_MOJ = '出入国在留管理庁「在留外国人統計」により作成。'
body = f'''
<h1>第5問　日本の外国人住民（配点 20）</h1>
<p class="meta">解答番号 20 〜 25 ／ 目標 12分 ／ 通し演習23</p>
<p class="lead">日本に住む外国人に関する次の問い（問1〜6）に答えよ。</p>

<section>
<p><span class="q">問1</span>　次の図1は，都道府県別に，人口に占める外国人住民の割合を示したものである。図1について述べた文として<b>適当でないもの</b>を，後の①〜④のうちから一つ選べ。{L.mark(20)}</p>
<p class="figtitle">図1</p>{g1}
<p class="src">各都道府県を同じ大きさの正方形で示し，およその位置関係を保って並べた模式的な地図。2025年1月1日現在。総務省「住民基本台帳に基づく人口，人口動態及び世帯数」により作成。</p>
{L.opts(['割合が3.0%以上の都府県は，関東地方，中部地方，近畿地方にあり，東北地方と九州地方には一つもない。',
         '東北地方の6県は，いずれも割合が1.5%未満である。',
         '群馬県や岐阜県，三重県で割合が高いのは，大学が多く，留学生が全国から集まっているためである。',
         '北海道は，外国人住民の数は少なくないが，人口が多いため割合は1.5%未満となっている。'])}
</section>

<section>
<p><span class="q">問2</span>　次の表1中のア〜ウは，在留外国人のうち，永住者，特定技能，特別永住者のいずれかの在留資格をもつ人の数を示したものである。また，後の文ｍとｎは，特別永住者の人数の変化について述べたものである。特別永住者に該当するものと，その変化について正しく述べた文との組合せとして最も適当なものを，後の①〜⑥のうちから一つ選べ。{L.mark(21)}</p>
<p class="figtitle">表1</p>{t2}
<p class="src">{SRC_MOJ}</p>
<div class="memo">
ｍ　第二次世界大戦の前から日本に住む朝鮮半島や台湾出身の人とその子孫が中心で，高齢化による死亡や，日本国籍を取得する人が多いため，人数が減り続けている。<br>
ｎ　人手不足の分野で働く外国人を受け入れるために新しく設けられた在留資格であり，制度の対象となる分野が広がったため，人数が減っている。</div>
{L.choices(['特別永住者', '述べた文'], [['ア', 'ア', 'イ', 'イ', 'ウ', 'ウ'], ['ｍ', 'ｎ', 'ｍ', 'ｎ', 'ｍ', 'ｎ']])}
</section>

<section>
<p><span class="q">問3</span>　次の図2は，2024年末の在留外国人数が多い上位10の国籍・地域について，人数と前年からの増減を示したものであり，ア〜ウは，韓国，ネパール，ベトナムのいずれかである。国籍名とア〜ウとの正しい組合せを，後の①〜⑥のうちから一つ選べ。{L.mark(22)}</p>
<p class="figtitle">図2</p>{g3}
<p class="src">2024年末現在。{SRC_MOJ}</p>
{L.choices(['韓国', 'ネパール', 'ベトナム'], L.perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問4</span>　次の図3中のＡ〜Ｃは，東京都，愛知県，宮崎県のいずれかを示したものであり，図4中のア〜ウは，Ａ〜Ｃのいずれかについて，在留外国人の在留資格別の構成を示したものである。Ａ〜Ｃとア〜ウとの正しい組合せを，後の①〜⑥のうちから一つ選べ。{L.mark(23)}</p>
<p class="figtitle">図3</p>{g4map}
<p class="src">図3は図1と同じ模式的な地図。</p>
<p class="figtitle">図4</p>{g4}
<p class="src">2024年末現在。永住者・定住者などには，日本人の配偶者等，永住者の配偶者等，特別永住者を含む。{SRC_MOJ}</p>
{L.choices(['Ａ', 'Ｂ', 'Ｃ'], L.perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問5</span>　次の表2中のア〜ウは，埼玉県，静岡県，兵庫県のいずれかについて，在留外国人の数を示したものである。県名とア〜ウとの正しい組合せを，後の①〜⑥のうちから一つ選べ。{L.mark(24)}</p>
<p class="figtitle">表2</p>{t5}
<p class="src">{SRC_MOJ}</p>
{L.choices(['埼玉県', '静岡県', '兵庫県'], L.perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問6</span>　次の表3と表4は，日本の外国人に関する統計である。表3と表4から読み取れることを述べた文として<b>適当でないもの</b>を，後の①〜④のうちから一つ選べ。{L.mark(25)}</p>
<p class="figtitle">表3</p>{t6}
<p class="src">{SRC_MOJ}</p>
<p class="figtitle">表4</p>{t6b}
<p class="src">住民基本台帳による。総務省「住民基本台帳に基づく人口，人口動態及び世帯数」により作成。</p>
{L.opts(['在留外国人の総数は，2014年末から2024年末までの10年間で1.7倍以上になった。',
         '2024年の1年間の外国人住民の増加数は，日本人住民の減少数の3分の1以上にあたる。',
         '在留外国人に占める中国籍の人の割合は，2014年末から2024年末にかけて上昇した。',
         '2025年1月1日現在，外国人住民の数は日本人住民の数の3%程度である。'])}
</section>
<p class="src" style="margin-top:32px">統計の出典：出入国在留管理庁（法務省）「在留外国人統計」，総務省「住民基本台帳に基づく人口，人口動態及び世帯数」。</p>'''

KEYS = [3, 5, L.perm_index(['イ', 'ア', 'ウ']), L.perm_index(['イ', 'ウ', 'ア']), L.perm_index(['イ', 'ウ', 'ア']), 3]
key = {'title': '第5問　日本の外国人住民', 'dai': 5, 'start': 20, 'keys': KEYS, 'points': [3, 4, 3, 4, 3, 3], 'n': [4, 6, 6, 6, 6, 4]}
L.write_daimon('m23_q5_foreign', '', body, key, '通し演習23 第5問 日本の外国人住民')
if '--check' in sys.argv:
    for k in ['東北']:
        pass
    print({p: JK[p]['fr_share2025'] for p, c in cls1.items() if c == 0})
    print({p: JK[p]['fr_share2025'] for p in ['青森県', '岩手県', '宮城県', '秋田県', '山形県', '福島県', '北海道', '群馬県', '岐阜県', '三重県']})
    print('北海道 foreign', JK['北海道']['fr_pop2025'])
    for k, v in ROW2.items():
        print(k, v, NAT[v])
    for k, v in ROW4.items():
        t, vals = grp(v); print(k, v, t, [round(x / t * 100, 1) for x in vals])
    print('Q6', M['2024']['total'] / M['2014']['total'], T['fr_change'] / -T['jp_change'], M['2014']['nationality']['中国'] / M['2014']['total'], N24['中国'][0] / M['2024']['total'], T['fr_pop2025'] / T['jp_pop2025'])
    print('nat sum check', sum(v[0] for v in N24.values()))
