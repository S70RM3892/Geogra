"""演習14 第1問（世界の言語・宗教と生活文化）のデータをまとめる。
出力: tools/data/m14_q1_religion.json
- pew2020: Pew Research Center「Religious Composition by Country, 2010-2020」（2025年6月9日公表）の2020年の人数。
  Wikipedia英語版「Religion by country」の表（同調査を転載）を2026-12-11にWebFetchで読み、行をそのまま写した。
  ケニアなどの値は報告書PDF本文の割合（例: ナイジェリア キリスト教43.4%・イスラーム56.1%）と照合して一致を確かめた。
  "<10K" は 1万人未満（ここでは None で表す）。
- wb_urban2020: 都市人口率（SP.URB.TOTL.IN.ZS, 2020年）。tools/data/m12_q1_connect.json（World Bank WDI, 2026-12-01取得）から再利用。
- arab_league: アラブ連盟の加盟国（Wikipedia英語版「Arab League」, 2026-12-11閲覧）。
- ramadan_start: ラマダーン月の初日（ウンム・アル＝クラー暦による計算値）。2024〜2028はWikipedia英語版「Ramadan」、
  2026〜2036は qppstudio.net「Start of Ramadan」（いずれも2026-12-11閲覧）。重なる2026〜2028は両者一致。
- daylength: 各都市のラマダーン月15日目の、日の出から日の入りまでの時間（天文計算。NOAAの太陽位置の近似式、
  太陽の上端が地平線に接する時刻＝天頂角90.833度）。
- ne110_world: Natural Earth 110m 国境（世界地図、問3）。
- ne: Natural Earth 50m 国境（https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_0_countries.geojson）
  を西経25〜東経65度・南緯40〜北緯50度で切り出し、座標を0.05度に丸めて間引いたもの。
"""
import json, math, os, datetime as dt, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
TMP = '/tmp/m14_q1_religion'
os.makedirs(TMP, exist_ok=True)
N = None  # <10K
# 列: Christians, Muslims, Unaffiliated, Hindus, Buddhists, Other religions, Jews, Total
PEW = {
    'ALB': [510000, 2140000, 220000, N, N, N, N, 2870000],
    'BIH': [1470000, 1770000, 30000, N, N, 20000, N, 3300000],
    'KAZ': [3760000, 15180000, 490000, N, 20000, 30000, N, 19480000],
    'LBN': [1590000, 3870000, N, N, N, 240000, N, 5700000],
    'NGA': [92770000, 119980000, 810000, N, N, 430000, N, 214000000],
    'ETH': [73230000, 43100000, 70000, N, N, 2510000, N, 118920000],
    'TZA': [39440000, 18210000, 2120000, N, N, 1190000, N, 60970000],
    'TCD': [6700000, 9710000, 540000, N, N, 270000, N, 17220000],
    'ERI': [1540000, 1700000, 30000, N, N, 20000, N, 3290000],
    'GNB': [440000, 1130000, 230000, N, N, 220000, N, 2010000],
    'CIV': [12990000, 13390000, 1610000, N, N, 930000, N, 28920000],
    'JPN': [2840000, 210000, 72570000, 40000, 46990000, 3640000, N, 126300000],
    'BFA': [6010000, 14480000, 120000, N, N, 860000, N, 21480000],
    'SLE': [1570000, 6340000, N, N, N, N, N, 7910000],
    'GIN': [1570000, 11610000, 180000, N, 10000, 10000, N, 13370000],
    'MLI': [560000, 20440000, 550000, N, N, 170000, N, 21710000],
    'SEN': [400000, 16380000, N, N, N, N, N, 16790000],
    'GMB': [70000, 2440000, N, N, N, N, N, 2520000],
    'NER': [130000, 23270000, 290000, N, N, 20000, N, 23720000],
    'CMR': [18300000, 6590000, 550000, N, N, 760000, N, 26210000],
    'BEN': [6960000, 4100000, 640000, N, N, 1370000, N, 13070000],
    'TGO': [4930000, 1400000, 690000, N, N, 1640000, N, 8670000],
    'GHA': [22730000, 6340000, 340000, N, N, 2480000, N, 31890000],
    'MOZ': [18880000, 5980000, 4400000, N, N, 1510000, N, 30780000],
    'MWI': [17070000, 2260000, 180000, 10000, N, 10000, N, 19530000],
    'KEN': [44730000, 5710000, 840000, 70000, N, 870000, N, 52220000],
    'UGA': [39010000, 5070000, 40000, N, N, 330000, N, 44460000],
    'EGY': [5270000, 104040000, N, N, N, N, N, 109320000],
    'DZA': [130000, 43330000, 560000, N, N, 20000, N, 44040000],
    'MAR': [30000, 36470000, 50000, N, N, 40000, N, 36580000],
    'TUN': [30000, 11890000, 50000, N, N, N, N, 11970000],
    'LBY': [40000, 6970000, N, N, 20000, N, N, 7050000],
    'MRT': [10000, 4560000, N, N, N, 20000, N, 4600000],
    'SDN': [230000, 46250000, 260000, N, N, 40000, N, 46790000],
    'SDS': [6470000, 670000, 50000, N, N, 3510000, N, 10700000],
    'SOM': [N, 16620000, N, N, N, 10000, N, 16650000],
    'DJI': [10000, 1080000, 10000, N, N, N, N, 1110000],
    'COM': [N, 790000, N, N, N, N, N, 800000],
    'SAH': [N, 550000, N, N, N, N, N, 550000],
    'LBR': [4390000, 660000, 50000, N, N, 50000, N, 5150000],
    'CAF': [4560000, 310000, 20000, N, N, 130000, N, 5030000],
    'COG': [5310000, 80000, 300000, N, N, 60000, N, 5750000],
    'COD': [92400000, 1220000, 1130000, N, N, 1240000, N, 95990000],
    'GAB': [1940000, 200000, 130000, N, N, 40000, N, 2320000],
    'GNQ': [1520000, 70000, 90000, N, N, 40000, N, 1720000],
    'AGO': [31120000, 90000, 2050000, N, N, 190000, N, 33450000],
    'ZMB': [18730000, 100000, 10000, N, N, 220000, N, 19060000],
    'ZWE': [13540000, 80000, 1640000, N, N, 260000, N, 15530000],
    'BWA': [1950000, N, 350000, N, N, 50000, N, 2370000],
    'NAM': [2470000, N, 150000, N, N, 100000, N, 2730000],
    'ZAF': [51630000, 970000, 1890000, 640000, 20000, 5360000, 40000, 60560000],
    'LSO': [2180000, N, 40000, N, N, 20000, N, 2240000],
    'SWZ': [1110000, N, 70000, N, N, N, N, 1190000],
    'MDG': [21490000, 340000, 6460000, 20000, N, 650000, N, 28950000],
    'RWA': [12680000, 240000, 130000, N, N, 20000, N, 13070000],
    'BDI': [11980000, 380000, 160000, N, N, 100000, N, 12620000],
    'CPV': [400000, N, 110000, N, N, N, N, 510000],
    'STP': [180000, N, 20000, N, N, 10000, N, 220000],
}
COLS = ['christian', 'muslim', 'unaffiliated', 'hindu', 'buddhist', 'other', 'jewish', 'total']

ARAB_LEAGUE = ['DZA', 'BHR', 'COM', 'DJI', 'EGY', 'IRQ', 'JOR', 'KWT', 'LBN', 'LBY', 'MRT', 'MAR', 'OMN', 'PSE', 'QAT',
               'SAU', 'SOM', 'SDN', 'SYR', 'TUN', 'ARE', 'YEM']

RAMADAN = {  # AH: 初日（ウンム・アル＝クラー暦）
    1445: '2024-03-11', 1446: '2025-03-01', 1447: '2026-02-18', 1448: '2027-02-08', 1449: '2028-01-28',
    1450: '2029-01-16', 1451: '2030-01-05', 1452: '2030-12-26', 1453: '2031-12-15', 1454: '2032-12-04',
    1455: '2033-11-23', 1456: '2034-11-12', 1457: '2035-11-01', 1458: '2036-10-20',
}
CITIES = {'イスタンブール': (41.01, 28.98), 'カイロ': (30.04, 31.24), 'ケープタウン': (-33.92, 18.42)}


def daylength(lat, date):
    """NOAAの近似式（General Solar Position Calculations）。日の出〜日の入りの時間（時間）。"""
    n = date.timetuple().tm_yday
    days = 366 if (date.year % 4 == 0 and (date.year % 100 != 0 or date.year % 400 == 0)) else 365
    g = 2 * math.pi / days * (n - 1 + 0.5)  # 正午付近
    decl = (0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g) - 0.006758 * math.cos(2 * g)
            + 0.000907 * math.sin(2 * g) - 0.002697 * math.cos(3 * g) + 0.00148 * math.sin(3 * g))
    phi = math.radians(lat)
    c = math.cos(math.radians(90.833)) / (math.cos(phi) * math.cos(decl)) - math.tan(phi) * math.tan(decl)
    ha = math.degrees(math.acos(max(-1, min(1, c))))
    return 2 * ha / 15


def main():
    out = {'retrieved': '2026-12-11'}
    out['pew2020'] = {'source': 'Pew Research Center, Religious Composition by Country, 2010-2020 (2025-06-09). Wikipedia英語版「Religion by country」の転載表（2026-12-11 WebFetch）。None は1万人未満。',
                      'columns': COLS, 'rows': {k: dict(zip(COLS, v)) for k, v in PEW.items()}}
    wb = json.load(open(os.path.join(HERE, 'data', 'm12_q1_connect.json'), encoding='utf-8'))
    out['wb_urban2020'] = {'source': 'World Bank WDI SP.URB.TOTL.IN.ZS（tools/data/m12_q1_connect.json, 2026-12-01取得を再利用）',
                           'values': {c: round(wb['data'][c]['SP.URB.TOTL.IN.ZS']['2020'], 2) for c in ('ALB', 'LBN', 'BFA', 'JPN')}}
    out['arab_league'] = {'source': 'Wikipedia英語版「Arab League」（2026-12-11閲覧）。シリアは2023年5月に復帰。', 'members': ARAB_LEAGUE}
    out['ramadan_start'] = {'source': 'ウンム・アル＝クラー暦。2024-2028: Wikipedia英語版「Ramadan」、2026-2036: https://www.qppstudio.net/global-holidays-observances/start-of-ramadan.htm（2026-12-11閲覧）',
                            'dates': RAMADAN}
    dl = {}
    for name, (lat, lon) in CITIES.items():
        dl[name] = {'lat': lat, 'lon': lon, 'hours': {}}
        for ah, d in RAMADAN.items():
            day15 = dt.date.fromisoformat(d) + dt.timedelta(days=14)
            dl[name]['hours'][ah] = round(daylength(lat, day15), 3)
    out['daylength'] = {'method': 'NOAA General Solar Position Calculations の赤緯の近似式、天頂角90.833度。ラマダーン月15日目（初日+14日）。',
                        'cities': dl}
    # 照合: 東京の夏至・冬至の昼の長さ（国立天文台の値 約14時間35分・約9時間45分）
    out['daylength']['check_tokyo'] = {'2025-06-21': round(daylength(35.69, dt.date(2025, 6, 21)), 3),
                                       '2025-12-22': round(daylength(35.69, dt.date(2025, 12, 22)), 3)}
    # 国境
    fn = os.path.join(TMP, 'ne50.geojson')
    if not os.path.exists(fn):
        urllib.request.urlretrieve('https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_0_countries.geojson', fn)
    ne = json.load(open(fn, encoding='utf-8'))
    W, E, S, Nn = -25, 65, -40, 50
    shapes = {}
    for f in ne['features']:
        a3 = f['properties']['ADM0_A3']
        geom = f['geometry']
        polys = geom['coordinates'] if geom['type'] == 'MultiPolygon' else [geom['coordinates']]
        keep = []
        for poly in polys:
            ring = poly[0]
            xs = [p[0] for p in ring]; ys = [p[1] for p in ring]
            if max(xs) < W or min(xs) > E or max(ys) < S or min(ys) > Nn:
                continue
            r = []
            for x, y in ring:
                q = [round(x / 0.05) * 0.05, round(y / 0.05) * 0.05]
                q = [round(q[0], 2), round(q[1], 2)]
                if not r or q != r[-1]:
                    r.append(q)
            if len(r) >= 4:
                keep.append(r)
        if keep:
            shapes[a3] = keep
    fn110 = os.path.join(TMP, 'ne110.geojson')
    if not os.path.exists(fn110):
        urllib.request.urlretrieve('https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_admin_0_countries.geojson', fn110)
    w = []
    for f in json.load(open(fn110, encoding='utf-8'))['features']:
        geom = f['geometry']
        for poly in (geom['coordinates'] if geom['type'] == 'MultiPolygon' else [geom['coordinates']]):
            r = []
            for x, y in poly[0]:
                q = [round(round(x / 0.25) * 0.25, 2), round(round(y / 0.25) * 0.25, 2)]
                if not r or q != r[-1]:
                    r.append(q)
            if len(r) >= 4:
                w.append(r)
    out['ne110_world'] = {'source': 'Natural Earth 110m admin 0 countries（座標を0.25度に丸めた）, 2026-12-11取得', 'rings': w}
    out['ne'] = {'source': 'Natural Earth 50m admin 0 countries (GitHub nvkelso/natural-earth-vector), 2026-12-11取得', 'shapes': shapes}
    json.dump(out, open(os.path.join(HERE, 'data', 'm14_q1_religion.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    for k in ('ALB', 'LBN', 'BFA', 'JPN', 'EGY', 'NGA', 'ETH'):
        v = PEW[k]; t = v[-1]
        print(k, [None if x is None else round(100 * x / t, 2) for x in v[:-1]], t)
    for c, v in dl.items():
        print(c, v['hours'])
    print(out['daylength']['check_tokyo'], out['wb_urban2020'])


if __name__ == '__main__':
    main()
