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
        ey = max(y for y, r in ys.items() if f(r, 'electricity_generation') and f(r, 'gas_electricity') is not None)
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


def main():
    names = {c[0]: {'name': c[1], 'region': c[3]} for c in COUNTRIES}
    wb = json.load(open(os.path.join(D, 'wb.json'), encoding='utf-8'))
    fao = json.load(open(os.path.join(D, 'fao.json'), encoding='utf-8'))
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
    }
    json.dump(out, open(os.path.join(D, 'kuse.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('wrote kuse.json', {k: len(v) for k, v in out.items() if isinstance(v, dict)})


if __name__ == '__main__':
    main()
