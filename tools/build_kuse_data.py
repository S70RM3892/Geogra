"""クセグラフ判別ページ（docs/kuse/）用のデータを1つの JSON にまとめる。
出力: tools/data/kuse/kuse.json

入力と出典
- 人口ピラミッド・出生率・死亡率・合計特殊出生率: 国連「World Population Prospects 2024」
  （R パッケージ wpp2024 のデータ。https://github.com/PPgp/wpp2024 の data/*.rda を読む）。2023年の推計値。
- 発電の電源構成・一次エネルギー構成・化石燃料の生産量: Our World in Data の energy-data
  （https://github.com/owid/energy-data。元は Energy Institute「Statistical Review of World Energy」と Ember）。
- 都市人口率・1人当たりGNI・産業別就業者・輸出品目構成ほか: 世界銀行 WDI（tools/data/kuse/wb.json。
  2026-12-13 に api.worldbank.org/v2 から取得。この環境のシェルから API に届かないため、取得値を JSON で保存した）。
- 農畜産物の生産上位国: FAOSTAT（tools/data/kuse/fao.json。Our World in Data が載せている FAOSTAT の値を 2026-12-13 に取得）。
- 雨温図: 気象庁「世界の地点別平年値」1991〜2020年（tools/data/kuse/jma.json）。
  気象庁に平年値がない地点は NOAA GHCN-Daily から 1991〜2020 年の平均を計算した（ウェリントン）。
使い方: python3 tools/build_kuse_data.py   （wpp2024 の .rda を読むため `pip install rdata pandas` が要る）
"""
import os, io, gzip, csv, json, calendar, collections, urllib.request, warnings

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, 'data', 'kuse')
CACHE = '/tmp/kuse_cache'
os.makedirs(CACHE, exist_ok=True)

# 対象国（ISO3: 日本語名, 国連M49コード, 地域）
COUNTRIES = [
    ('JPN', '日本', 392, 'アジア'), ('CHN', '中国', 156, 'アジア'), ('KOR', '韓国', 410, 'アジア'),
    ('IND', 'インド', 356, 'アジア'), ('BGD', 'バングラデシュ', 50, 'アジア'), ('IDN', 'インドネシア', 360, 'アジア'),
    ('THA', 'タイ', 764, 'アジア'), ('MYS', 'マレーシア', 458, 'アジア'), ('VNM', 'ベトナム', 704, 'アジア'),
    ('PHL', 'フィリピン', 608, 'アジア'), ('SGP', 'シンガポール', 702, 'アジア'),
    ('SAU', 'サウジアラビア', 682, '西アジア・アフリカ'), ('ARE', 'アラブ首長国連邦', 784, '西アジア・アフリカ'),
    ('TUR', 'トルコ', 792, '西アジア・アフリカ'), ('EGY', 'エジプト', 818, '西アジア・アフリカ'),
    ('NGA', 'ナイジェリア', 566, '西アジア・アフリカ'), ('KEN', 'ケニア', 404, '西アジア・アフリカ'),
    ('ZAF', '南アフリカ', 710, '西アジア・アフリカ'),
    ('GBR', 'イギリス', 826, 'ヨーロッパ・ロシア'), ('FRA', 'フランス', 250, 'ヨーロッパ・ロシア'),
    ('DEU', 'ドイツ', 276, 'ヨーロッパ・ロシア'), ('ITA', 'イタリア', 380, 'ヨーロッパ・ロシア'),
    ('ESP', 'スペイン', 724, 'ヨーロッパ・ロシア'), ('NLD', 'オランダ', 528, 'ヨーロッパ・ロシア'),
    ('NOR', 'ノルウェー', 578, 'ヨーロッパ・ロシア'), ('SWE', 'スウェーデン', 752, 'ヨーロッパ・ロシア'),
    ('FIN', 'フィンランド', 246, 'ヨーロッパ・ロシア'), ('POL', 'ポーランド', 616, 'ヨーロッパ・ロシア'),
    ('RUS', 'ロシア', 643, 'ヨーロッパ・ロシア'),
    ('USA', 'アメリカ合衆国', 840, '南北アメリカ'), ('CAN', 'カナダ', 124, '南北アメリカ'),
    ('MEX', 'メキシコ', 484, '南北アメリカ'), ('BRA', 'ブラジル', 76, '南北アメリカ'),
    ('ARG', 'アルゼンチン', 32, '南北アメリカ'), ('CHL', 'チリ', 152, '南北アメリカ'),
    ('AUS', 'オーストラリア', 36, 'オセアニア'), ('NZL', 'ニュージーランド', 554, 'オセアニア'),
    # 2026-12-13 追加（過去問で出た国のうち、上の37か国にないもの）
    ('PAK', 'パキスタン', 586, 'アジア'), ('LKA', 'スリランカ', 144, 'アジア'), ('MMR', 'ミャンマー', 104, 'アジア'),
    ('MNG', 'モンゴル', 496, 'アジア'), ('KAZ', 'カザフスタン', 398, 'アジア'),
    ('IRN', 'イラン', 364, '西アジア・アフリカ'), ('QAT', 'カタール', 634, '西アジア・アフリカ'),
    ('ETH', 'エチオピア', 231, '西アジア・アフリカ'), ('GHA', 'ガーナ', 288, '西アジア・アフリカ'),
    ('CIV', 'コートジボワール', 384, '西アジア・アフリカ'), ('DZA', 'アルジェリア', 12, '西アジア・アフリカ'),
    ('MAR', 'モロッコ', 504, '西アジア・アフリカ'),
    ('CHE', 'スイス', 756, 'ヨーロッパ・ロシア'), ('DNK', 'デンマーク', 208, 'ヨーロッパ・ロシア'),
    ('GRC', 'ギリシャ', 300, 'ヨーロッパ・ロシア'), ('UKR', 'ウクライナ', 804, 'ヨーロッパ・ロシア'),
    ('PER', 'ペルー', 604, '南北アメリカ'), ('COL', 'コロンビア', 170, '南北アメリカ'),
]
ISO = [c[0] for c in COUNTRIES]


def get(url, name):
    p = os.path.join(CACHE, name)
    if not os.path.exists(p):
        open(p, 'wb').write(urllib.request.urlopen(url, timeout=300).read())
    return p


# ---------- 人口（WPP 2024） ----------
def wpp():
    import rdata
    warnings.filterwarnings('ignore')
    base = 'https://raw.githubusercontent.com/PPgp/wpp2024/master/data/'
    pop = rdata.read_rda(get(base + 'popAge1dt.rda', 'popAge1dt.rda'))['popAge1dt']
    misc = rdata.read_rda(get(base + 'misc1dt.rda', 'misc1dt.rda'))['misc1dt']
    tfr = rdata.read_rda(get(base + 'tfr1dt.rda', 'tfr1dt.rda'))['tfr1dt']
    out = {}
    for iso, _, m49, _ in COUNTRIES:
        d = pop[(pop.country_code == m49) & (pop.year == 2023)]
        tot = float(d['pop'].sum())
        g = d.assign(g=(d.age // 5).clip(upper=20)).groupby('g')[['popM', 'popF']].sum()
        a3 = {'0-14': d[d.age < 15]['pop'].sum(), '15-64': d[(d.age >= 15) & (d.age < 65)]['pop'].sum(), '65+': d[d.age >= 65]['pop'].sum()}
        mm = misc[misc.country_code == m49].set_index('year')
        tt = tfr[tfr.country_code == m49].set_index('year')
        yrs = list(range(1950, 2021, 5)) + [2023]
        out[iso] = {
            'pop_thousand': round(tot),
            'pyramid': {'m': [round(float(x) / tot * 100, 2) for x in g.popM], 'f': [round(float(x) / tot * 100, 2) for x in g.popF]},
            'age3': {k: round(float(v) / tot * 100, 1) for k, v in a3.items()},
            'cbr': round(float(mm.loc[2023, 'cbr']), 1), 'cdr': round(float(mm.loc[2023, 'cdr']), 1),
            'tfr': round(float(tt.loc[2023, 'tfr']), 2),
            'mig': round(float(mm.loc[2023, 'cnmr']), 1), 'growth': round(float(mm.loc[2023, 'growthrate']), 2),
            'trend': {str(y): [round(float(mm.loc[y, 'cbr']), 1), round(float(mm.loc[y, 'cdr']), 1)] for y in yrs},
        }
    return out


# ---------- エネルギー（OWID energy-data） ----------
ELEC = [('coal', '石炭'), ('gas', '天然ガス'), ('oil', '石油'), ('nuclear', '原子力'), ('hydro', '水力'),
        ('wind', '風力'), ('solar', '太陽光'), ('other_renewable_exc_biofuel', '地熱など'), ('biofuel', 'バイオマス')]
PRIM = [('coal', '石炭'), ('oil', '石油'), ('gas', '天然ガス'), ('nuclear', '原子力'), ('hydro', '水力'),
        ('wind', '風力'), ('solar', '太陽光'), ('other_renewable', 'その他再エネ')]


def energy():
    p = get('https://raw.githubusercontent.com/owid/energy-data/master/owid-energy-data.csv', 'owid-energy.csv')
    rows = list(csv.DictReader(open(p, encoding='utf-8')))
    f = lambda r, k: float(r[k]) if r.get(k) not in (None, '') else None
    by = collections.defaultdict(dict)
    for r in rows:
        by[r['iso_code'] or r['country']][int(r['year'])] = r
    out = {}
    for iso in ISO:
        ys = by[iso]
        # 発電: 発電量(TWh)から割合を計算する。発電量と火力の内訳がある最新の年（空欄の電源は0とみなす）
        ey = max(y for y, r in ys.items() if f(r, 'electricity_generation') and (f(r, 'gas_electricity') is not None or f(r, 'coal_electricity') is not None))
        r = ys[ey]
        tot = f(r, 'electricity_generation')
        el = {}
        for k, _ in ELEC:
            col = 'other_renewable_exc_biofuel_electricity' if k == 'other_renewable_exc_biofuel' else k + '_electricity'
            el[k] = round((f(r, col) or 0) / tot * 100, 1)
        # 一次エネルギー: 割合の列（EI）をそのまま使う
        out[iso] = {'elec_year': ey, 'elec_twh': round(tot, 1), 'elec': el}
        # EI の国別表にない国（ケニアなど）は一次エネルギーを載せない
        pys = [y for y, r in ys.items() if f(r, 'oil_share_energy') is not None and f(r, 'gas_share_energy') is not None]
        if pys:
            py = max(pys)
            r2 = ys[py]
            pr = {}
            for k, _ in PRIM:
                col = 'other_renewables_share_energy' if k == 'other_renewable' else k + '_share_energy'
                pr[k] = round(f(r2, col) or 0, 1)
            out[iso].update(prim_year=py, prim=pr, prim_twh=round(f(r2, 'primary_energy_consumption') or 0, 1))
    # 化石燃料の生産上位国（TWh換算、EI）
    prod = {}
    for fuel, ja in [('oil', '原油'), ('gas', '天然ガス'), ('coal', '石炭')]:
        col = fuel + '_production'
        yr = max(y for y, r in by['World'].items() if f(r, col))
        world = f(by['World'][yr], col)
        lst = []
        for code, ys in by.items():
            if len(code) == 3 and not code.startswith('OWID') and yr in ys and f(ys[yr], col):
                lst.append((f(ys[yr], col), code, ys[yr]['country']))
        lst.sort(reverse=True)
        prod[fuel] = {'label_ja': ja, 'year': yr, 'unit': 'TWh', 'world': round(world),
                      'top': [{'iso3': c, 'name': n, 'value': round(v), 'share': round(v / world * 100, 1)} for v, c, n in lst[:10]]}
    return out, prod


# ---------- 気候 ----------
GHCN_URL = 'https://noaa-ghcn-pds.s3.amazonaws.com/csv.gz/by_station/{}.csv.gz'


def ghcn_normals(sid, y0=1991, y1=2020, maxmiss=6):
    raw = open(get(GHCN_URL.format(sid), sid + '.csv.gz'), 'rb').read()
    d = collections.defaultdict(lambda: collections.defaultdict(dict))
    for r in csv.reader(io.TextIOWrapper(gzip.GzipFile(fileobj=io.BytesIO(raw)), 'utf-8')):
        if r[2] in ('PRCP', 'TAVG') and not r[5]:
            y, m, dd = int(r[1][:4]), int(r[1][4:6]), int(r[1][6:])
            if y0 <= y <= y1:
                d[r[2]][(y, m)][dd] = int(r[3]) / 10
    res = {}
    for el, agg in [('PRCP', sum), ('TAVG', lambda v: sum(v) / len(v))]:
        mon = {m: [] for m in range(1, 13)}
        for (y, m), days in d[el].items():
            if calendar.monthrange(y, m)[1] - len(days) <= maxmiss:
                mon[m].append(agg(list(days.values())))
        res[el] = ([round(sum(v) / len(v), 1) for v in mon.values()], [len(v) for v in mon.values()])
    return res


NAME_FIX = {
    '62378': 'ヘルワン（カイロ南郊）',
    '48840': 'タインホア（ハノイの南約130km）',
    '41217': 'アブダビ',
    '06260': 'デビルト（アムステルダムの南東約40km）',
    '71624': 'トロント',
}


def climate():
    j = json.load(open(os.path.join(D, 'jma.json'), encoding='utf-8'))
    st = {}
    for wmo, s in list(j['stations'].items()) + list(j.get('alternates', {}).items()):
        if s.get('p') and s.get('t') and None not in s['p']:
            st.setdefault(s['iso3'], []).append({'wmo': wmo, 'name': NAME_FIX.get(wmo, s['name_ja']), 't': s['t'], 'p': s['p'],
                                                 'src': '気象庁 世界の地点別平年値（1991〜2020年）'})
    # 気象庁に平年値がないウェリントンは GHCN-Daily（93439 WELLINGTON AERO AWS）から計算
    g = ghcn_normals('NZM00093439')
    st['NZL'] = [{'wmo': '93439', 'name': 'ウェリントン', 't': g['TAVG'][0], 'p': g['PRCP'][0],
                  'src': f"NOAA GHCN-Daily から計算（1991〜2020年、各月 気温{min(g['TAVG'][1])}年以上・降水{min(g['PRCP'][1])}年以上の平均）"}]
    # 南米は首都と、アマゾンの代表としてマナウスを残す。ナイジェリアはラゴスに降水平年値がないため中部のミナ
    return st


# ---------- 2026-12-13 追加: CIA World Factbook（宗教・貿易相手国・主な輸出品・家計の食費割合） ----------
# 出典: CIA「The World Factbook」（パブリックドメイン）。https://github.com/factbook/factbook.json の国別 JSON を読む。
FB = {
    'JPN': 'east-n-southeast-asia/ja', 'CHN': 'east-n-southeast-asia/ch', 'KOR': 'east-n-southeast-asia/ks',
    'IND': 'south-asia/in', 'BGD': 'south-asia/bg', 'IDN': 'east-n-southeast-asia/id', 'THA': 'east-n-southeast-asia/th',
    'MYS': 'east-n-southeast-asia/my', 'VNM': 'east-n-southeast-asia/vm', 'PHL': 'east-n-southeast-asia/rp',
    'SGP': 'east-n-southeast-asia/sn', 'SAU': 'middle-east/sa', 'ARE': 'middle-east/ae', 'TUR': 'middle-east/tu',
    'EGY': 'africa/eg', 'NGA': 'africa/ni', 'KEN': 'africa/ke', 'ZAF': 'africa/sf', 'GBR': 'europe/uk', 'FRA': 'europe/fr',
    'DEU': 'europe/gm', 'ITA': 'europe/it', 'ESP': 'europe/sp', 'NLD': 'europe/nl', 'NOR': 'europe/no', 'SWE': 'europe/sw',
    'FIN': 'europe/fi', 'POL': 'europe/pl', 'RUS': 'central-asia/rs', 'USA': 'north-america/us', 'CAN': 'north-america/ca',
    'MEX': 'north-america/mx', 'BRA': 'south-america/br', 'ARG': 'south-america/ar', 'CHL': 'south-america/ci',
    'AUS': 'australia-oceania/as', 'NZL': 'australia-oceania/nz', 'PAK': 'south-asia/pk', 'LKA': 'south-asia/ce',
    'MMR': 'east-n-southeast-asia/bm', 'MNG': 'east-n-southeast-asia/mg', 'KAZ': 'central-asia/kz', 'IRN': 'middle-east/ir',
    'QAT': 'middle-east/qa', 'ETH': 'africa/et', 'GHA': 'africa/gh', 'CIV': 'africa/iv', 'DZA': 'africa/ag', 'MAR': 'africa/mo',
    'CHE': 'europe/sz', 'DNK': 'europe/da', 'GRC': 'europe/gr', 'UKR': 'europe/up', 'PER': 'south-america/pe',
    'COL': 'south-america/co',
}
PARTNER_JA = {
    'Argentina': 'アルゼンチン', 'Armenia': 'アルメニア', 'Australia': 'オーストラリア', 'Belgium': 'ベルギー', 'Brazil': 'ブラジル',
    'Bulgaria': 'ブルガリア', 'Canada': 'カナダ', 'Chile': 'チリ', 'China': '中国', 'Cyprus': 'キプロス', 'Czechia': 'チェコ',
    'Denmark': 'デンマーク', 'Djibouti': 'ジブチ', 'France': 'フランス', 'Germany': 'ドイツ', 'Hong Kong': 'ホンコン',
    'India': 'インド', 'Indonesia': 'インドネシア', 'Iraq': 'イラク', 'Ireland': 'アイルランド', 'Italy': 'イタリア', 'Japan': '日本',
    'Kazakhstan': 'カザフスタン', 'Kuwait': 'クウェート', 'Malaysia': 'マレーシア', 'Mali': 'マリ', 'Mexico': 'メキシコ',
    'Netherlands': 'オランダ', 'The Netherlands': 'オランダ', 'Nigeria': 'ナイジェリア', 'Norway': 'ノルウェー', 'Pakistan': 'パキスタン',
    'Panama': 'パナマ', 'Paraguay': 'パラグアイ', 'Poland': 'ポーランド', 'Portugal': 'ポルトガル', 'Qatar': 'カタール',
    'Romania': 'ルーマニア', 'Russia': 'ロシア', 'S. Korea': '韓国', 'Saudi Arabia': 'サウジアラビア', 'Singapore': 'シンガポール',
    'South Africa': '南アフリカ', 'Spain': 'スペイン', 'Sweden': 'スウェーデン', 'Switzerland': 'スイス', 'Taiwan': '台湾',
    'Thailand': 'タイ', 'Turkey': 'トルコ', 'UAE': 'アラブ首長国連邦', 'UK': 'イギリス', 'USA': 'アメリカ合衆国', 'Uganda': 'ウガンダ',
    'Vietnam': 'ベトナム',
}
GOODS_JA = {
    'aircraft': '航空機', 'alcohols': 'アルコール類', 'aluminum': 'アルミニウム', 'base metal watches': '時計',
    'beef': '牛肉', 'broadcasting equipment': '通信機器', 'butter': 'バター', 'carbonates': '炭酸塩（炭酸リチウムなど）',
    'cars': '自動車', 'coal': '石炭', 'cocoa beans': 'カカオ豆', 'cocoa paste': 'カカオペースト',
    'coconuts/brazil nuts/cashews': 'カシューナッツなど', 'coffee': 'コーヒー', 'computers': 'コンピュータ',
    'construction vehicles': '建設機械', 'copper ore': '銅鉱', 'corn': 'とうもろこし', 'cotton fabric': '綿織物',
    'crude petroleum': '原油', 'cut flowers': '切り花', 'diamonds': 'ダイヤモンド', 'dried legumes': '乾燥豆',
    'electric batteries': '電池', 'fabric': '織物', 'fertilizers': '肥料', 'fish': '魚介類', 'footwear': '履物',
    'garments': '衣類', 'gas turbines': 'ガスタービン', 'gold': '金', 'grapes': 'ぶどう', 'insulated wire': '電線',
    'integrated circuits': '集積回路', 'iron alloys': '合金鉄', 'iron bars': '鉄鋼の棒', 'iron ore': '鉄鉱石', 'lignite': '褐炭',
    'machine parts': '機械部品', 'machinery': '機械類', 'manganese ore': 'マンガン鉱', 'milk': '乳製品（粉乳など）',
    'minerals': '鉱物', 'natural gas': '天然ガス', 'nitrogen compounds': '窒素化合物（医薬品原料など）',
    'oil seeds': '油用種子（ごまなど）', 'olive oil': 'オリーブ油', 'packaged medicine': '医薬品', 'palm oil': 'パーム油',
    'paper': '紙', 'pitted fruits': '核果（さくらんぼなど）', 'plastic products': 'プラスチック製品', 'plastics': 'プラスチック',
    'platinum': '白金', 'pork': '豚肉', 'precious stones': '宝石', 'radioactive chemicals': '放射性化学品（ウラン）',
    'rare-earth metal compounds': 'レアアース化合物', 'raw sugar': '粗糖', 'refined copper': '精製銅', 'refined petroleum': '石油製品',
    'rice': '米', 'rubber': '天然ゴム', 'rubber products': 'ゴム製品', 'seats': '座席', 'seed oils': '植物油',
    'semiconductors': '半導体', 'sheep and goat meat': '羊・山羊肉', 'ships': '船舶', 'soybean meal': '大豆かす',
    'soybean oil': '大豆油', 'soybeans': '大豆', 'steel': '鉄鋼', 'tea': '茶', 'textiles': '繊維品', 'tobacco': 'たばこ',
    'tomatoes': 'トマト', 'tropical fruits': '熱帯果実', 'trucks': 'トラック', 'trunks and cases': 'かばん類',
    'used rubber tires': '中古タイヤ', 'vaccines': 'ワクチン', 'vehicle parts/accessories': '自動車部品', 'wheat': '小麦',
    'wood': '木材', 'wood pulp': 'パルプ',
}
REL_CATS = [('chr', 'キリスト教'), ('isl', 'イスラーム'), ('hin', 'ヒンドゥー教'), ('bud', '仏教'), ('shi', '神道'),
            ('folk', '民間信仰など'), ('none', '無宗教'), ('oth', 'その他・不明')]
REL_KEYS = [
    ('none', ['none', 'unaffiliated', 'atheist', 'agnostic', 'non-believer', 'no religion', 'nothing in particular']),
    ('oth', ['unspecified', 'refused', "don't know", 'undeclared', 'spirtism', 'umbanda', 'sikh', 'jewish', "baha'i"]),
    ('shi', ['shinto']), ('isl', ['muslim', 'islam']), ('hin', ['hindu']), ('bud', ['buddh']),
    ('folk', ['folk', 'taoist', 'daoist', 'shaman', 'animist', 'traditional', 'ancestral', 'maori', 'indigenous']),
    ('chr', ['christ', 'catholic', 'protestant', 'orthodox', 'evangelical', 'lutheran', 'church', 'anglican', 'jehovah',
             'iglesia', 'pentecostal', 'methodist']),
    ('oth', ['other']),
]
# 割合が書かれていない・幅のある国は、本文の要点を日本語で載せる（割合のグラフは描かない）
REL_TEXT = {
    'SAU': 'イスラーム（国教。国民の85〜90%がスンナ派、10〜12%がシーア派）。そのほか外国人労働者のキリスト教・ヒンドゥー教など（2020年推計）',
    'UKR': '正教会が中心。ほかにウクライナ東方カトリック、カトリック、プロテスタント、イスラーム、ユダヤ教（2013年推計、割合の記載なし）',
    'RUS': 'ロシア正教15〜20%、イスラーム10〜15%、その他のキリスト教2%（2006年推計。残りは無宗教・不明）',
    'GRC': 'ギリシャ正教81〜90%、イスラーム2%、その他3%、無宗教4〜15%（2015年推計）',
}


def _clean(t):
    import html, re
    return re.sub(r'<[^>]+>', '', html.unescape(t or '')).replace('\xa0', ' ')


def religion(text):
    import re
    t = _clean(text)
    t = re.sub(r'\((?:[^()]|\([^()]*\))*\)', '', t)  # 括弧内（内訳など）は数えない
    year = (re.search(r'\((\d{4})(?: est\.)?\)\s*$', _clean(text)) or [None, None])[1]
    o = {k: 0.0 for k, _ in REL_CATS}
    for part in re.split(r'[,;]', t):
        m = re.search(r'([<]?\s*\d*\.?\d+)\s*%', part)
        if not m:
            continue
        v = float(m.group(1).replace('<', '').strip() or 0)
        name = part[:m.start()].lower()
        cat = 'oth' if ('other' in name and 'none' in name) else next((c for c, ks in REL_KEYS if any(k in name for k in ks)), 'oth')
        o[cat] += v
    s = sum(o.values())
    if s < 98:
        o['oth'] += 100 - s
    return {k: round(v, 1) for k, v in o.items()}, year


def factbook():
    import re
    out = {}
    for iso in ISO:
        d = json.load(open(get(f'https://raw.githubusercontent.com/factbook/factbook.json/master/{FB[iso]}.json', f'fb_{iso}.json'), encoding='utf-8'))
        ps, ec = d.get('People and Society', {}), d.get('Economy', {})
        rtxt = _clean(ps.get('Religions', {}).get('text', ''))
        r = {'rel_src': rtxt}
        if iso in REL_TEXT:
            r['rel_text'] = REL_TEXT[iso]
        else:
            r['rel'], r['rel_year'] = religion(rtxt)
        for key, k in [('Exports - partners', 'exp_partners'), ('Imports - partners', 'imp_partners')]:
            t = _clean(ec.get(key, {}).get('text', ''))
            r[k] = [{'name': PARTNER_JA.get(m.group(1).strip(), m.group(1).strip()), 'share': float(m.group(2))}
                    for m in re.finditer(r"([A-Za-z][A-Za-z .']*?)\s+(\d+(?:\.\d+)?)%", t)]
            r[k + '_year'] = (re.search(r'\((\d{4})\)', t) or [None, None])[1]
        t = _clean(ec.get('Exports - commodities', {}).get('text', ''))
        r['exp_goods'] = [GOODS_JA.get(x.strip(), x.strip()) for x in re.sub(r'\(\d{4}\)', '', t).split(',') if x.strip()]
        r['exp_goods_year'] = (re.search(r'\((\d{4})\)', t) or [None, None])[1]
        hh = ec.get('Average household expenditures', {})
        m = re.search(r'([\d.]+)%', _clean(hh.get('on food', {}).get('text', '')))
        if m:
            r['food_share'] = float(m.group(1))
            r['food_share_year'] = (re.search(r'\((\d{4})', _clean(hh['on food']['text'])) or [None, None])[1]
        out[iso] = r
    return out


# ---------- CO2（OWID co2-data。元は Global Carbon Budget） ----------
def co2():
    p = get('https://raw.githubusercontent.com/owid/co2-data/master/owid-co2-data.csv', 'owid-co2.csv')
    f = lambda r, k: float(r[k]) if r.get(k) not in (None, '') else None
    by = collections.defaultdict(dict)
    for r in csv.DictReader(open(p, encoding='utf-8')):
        by[r['iso_code'] or r['country']][int(r['year'])] = r
    yr = max(y for y, r in by['World'].items() if f(r, 'co2'))
    world = f(by['World'][yr], 'co2')
    out = {'year': yr, 'world': round(world), 'c': {}}
    for iso in ISO:
        r, r0 = by[iso][yr], by[iso].get(1990, {})
        out['c'][iso] = {'co2': round(f(r, 'co2'), 1), 'pc': round(f(r, 'co2_per_capita'), 2),
                         'co2_1990': round(f(r0, 'co2'), 1) if f(r0, 'co2') else None}
    lst = sorted(((f(ys[yr], 'co2'), c, ys[yr]['country']) for c, ys in by.items()
                  if len(c) == 3 and not c.startswith('OWID') and yr in ys and f(ys[yr], 'co2')), reverse=True)
    out['top'] = [{'iso3': c, 'name': n, 'value': round(v), 'share': round(v / world * 100, 1)} for v, c, n in lst[:10]]
    return out


# ---------- 化石燃料の生産と消費（OWID energy-data。元は Energy Institute） ----------
def fuelbal():
    rows = list(csv.DictReader(open(get('https://raw.githubusercontent.com/owid/energy-data/master/owid-energy-data.csv', 'owid-energy.csv'), encoding='utf-8')))
    f = lambda r, k: float(r[k]) if r.get(k) not in (None, '') else None
    by = collections.defaultdict(dict)
    for r in rows:
        by[r['iso_code']][int(r['year'])] = r
    out = {}
    for iso in ISO:
        o = {}
        for fuel in ('oil', 'gas', 'coal'):
            # 消費が載っている最新の年。生産の欄が空の国（日本の原油など）は生産がごく少ないので0として印を付ける
            ys = [y for y, r in by[iso].items() if f(r, fuel + '_consumption') is not None]
            if ys:
                y = max(ys); r = by[iso][y]; pv = f(r, fuel + '_production')
                o[fuel] = {'year': y, 'prod': round(pv or 0, 1), 'cons': round(f(r, fuel + '_consumption'), 1)}
                if pv is None:
                    o[fuel]['prod_na'] = True
        out[iso] = o
    return out


# ---------- 世界地図（Natural Earth 1:110m、パブリックドメイン）。Equal Earth 図法で SVG のパスにする ----------
def worldmap(width=1000):
    import math
    p = get('https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_admin_0_countries.geojson', 'ne110.geojson')
    g = json.load(open(p, encoding='utf-8'))
    A1, A2, A3, A4, M = 1.340264, -0.081106, 0.000893, 0.003796, math.sqrt(3) / 2

    def proj(lon, lat):
        th = math.asin(M * math.sin(math.radians(lat)))
        t2 = th * th; t6 = t2 ** 3
        x = 2 * math.sqrt(3) * math.radians(lon) * math.cos(th) / (3 * (9 * A4 * t6 * t2 + 7 * A3 * t6 + 3 * A2 * t2 + A1))
        y = th * (A4 * t6 * t2 + A3 * t6 + A2 * t2 + A1)
        return x, y
    X = proj(180, 0)[0]
    s = width / (2 * X)
    top, bot = proj(0, 84)[1], proj(0, -58)[1]
    H = round((top - bot) * s)
    feats = []
    for ft in g['features']:
        q = ft['properties']
        iso = q['ISO_A3_EH'] if q['ISO_A3_EH'] != '-99' else q['ADM0_A3']
        if iso == 'ATA':
            continue
        geom = ft['geometry']
        polys = geom['coordinates'] if geom['type'] == 'MultiPolygon' else [geom['coordinates']]
        d = []
        for poly in polys:
            for ring in poly:
                pts = []
                for lon, lat in ring:
                    x, y = proj(lon, max(min(lat, 84), -58))
                    pt = (round((x + X) * s, 1), round((top - y) * s, 1))
                    if not pts or pt != pts[-1]:
                        pts.append(pt)
                if len(pts) > 2:
                    d.append('M' + 'L'.join(f'{a:g},{b:g}' for a, b in pts) + 'Z')
        feats.append({'iso': iso, 'name': q['NAME_JA'] if q.get('NAME_JA') else q['NAME'], 'd': ''.join(d)})
    # 緯線（赤道・回帰線・北緯60度）
    lat_lines = {}
    for lat in (0, 23.4, -23.4, 60, -40, 40):
        pts = [proj(lon, lat) for lon in range(-180, 181, 10)]
        lat_lines[str(lat)] = 'M' + 'L'.join(f'{round((x + X) * s, 1):g},{round((top - y) * s, 1):g}' for x, y in pts)
    outline = []
    for lat in range(-58, 85, 2):
        outline.append(proj(-180, lat))
    for lat in range(84, -59, -2):
        outline.append(proj(180, lat))
    frame = 'M' + 'L'.join(f'{round((x + X) * s, 1):g},{round((top - y) * s, 1):g}' for x, y in outline) + 'Z'
    # 1:110m に形がない小さな国は点で示す（シンガポール）
    dots = {}
    for iso, lon, lat in [('SGP', 103.82, 1.35)]:
        x, y = proj(lon, lat)
        dots[iso] = [round((x + X) * s, 1), round((top - y) * s, 1)]
    return {'w': width, 'h': H, 'features': feats, 'dots': dots, 'lat': lat_lines, 'frame': frame,
            'src': 'Natural Earth 1:110m Admin 0 – Countries（パブリックドメイン）'}


FARM_EXTRA = ('barley', 'potatoes', 'cassava', 'dates')  # minerals.json に入れた FAOSTAT の4品目


def main():
    names = {c[0]: {'name': c[1], 'region': c[3]} for c in COUNTRIES}
    wb = json.load(open(os.path.join(D, 'wb.json'), encoding='utf-8'))
    fao = json.load(open(os.path.join(D, 'fao.json'), encoding='utf-8'))
    mn = json.load(open(os.path.join(D, 'minerals.json'), encoding='utf-8'))
    en, prod = energy()
    out = {
        'built': '2026-12-13',
        'countries': names,
        'order': ISO,
        'pop': wpp(),
        'energy': en,
        'fossil': prod,
        'wb': {k: {iso: v for iso, v in d.items() if iso in names} for k, d in wb['data'].items()},
        'wb_meta': {'source': wb['source'], 'lastupdated': wb.get('lastupdated')},
        'fao': {k: {kk: vv for kk, vv in v.items() if kk != 'top10_share'} for k, v in fao['items'].items()},
        'fao_notes': fao.get('notes', {}),
        'climate': climate(),
        'fb': factbook(),
        'co2': co2(),
        'fuelbal': fuelbal(),
        'minerals': {k: v for k, v in mn['items'].items() if k not in FARM_EXTRA},
        'minerals_omitted': mn.get('omitted', {}),
        'map': worldmap(),
    }
    for k in FARM_EXTRA:
        if k in mn['items']:
            out['fao'][k] = mn['items'][k]
    json.dump(out, open(os.path.join(D, 'kuse.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('wrote kuse.json', {k: len(v) for k, v in out.items() if isinstance(v, dict)})


if __name__ == '__main__':
    main()
