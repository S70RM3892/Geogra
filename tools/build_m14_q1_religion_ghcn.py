"""演習14 第1問（世界の言語・宗教と生活文化）問3の気温データを NOAA GHCN-Daily から作る。
取得: https://noaa-ghcn-pds.s3.amazonaws.com/csv.gz/by_station/<ID>.csv.gz （2026-12-11 取得）
処理: 1991〜2020年。品質フラグ（Q_FLAG）付きの値を除く。日最高気温（TMAX）と日最低気温（TMIN）は別々に、
      値のある日が15日以上ある月を有効な月とする。各月は有効な年の平均。
      月平均気温 =（月平均の日最高＋月平均の日最低）/2、年較差 = 最暖月 − 最寒月、
      日較差 = 12か月の（日最高 − 日最低）の月平均の平均。
出力: tools/data/m14_q1_religion_ghcn.json
"""
import csv, gzip, io, json, os, urllib.request
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ST = {
    'ヤクーツク': 'RSM00024959',
    'リヤド': 'SAM00040437',
    'カイエンヌ': 'FG000081405',
    'ボゴタ': 'CO000080222',
    '東京': 'JA000047662',
}
TMP = '/tmp/m14_q1_religion'
os.makedirs(TMP, exist_ok=True)
out = {'source': 'NOAA GHCN-Daily (AWS Open Data) https://noaa-ghcn-pds.s3.amazonaws.com/csv.gz/by_station/<ID>.csv.gz',
       'retrieved': '2026-12-11', 'period': '1991-2020', 'rule': 'TMAX・TMINそれぞれ、値のある日が15日以上の月のみ。Q_FLAG付きは除外。',
       'stations': {}}
for name, sid in ST.items():
    fn = os.path.join(TMP, sid + '.csv.gz')
    if not os.path.exists(fn):
        urllib.request.urlretrieve(f'https://noaa-ghcn-pds.s3.amazonaws.com/csv.gz/by_station/{sid}.csv.gz', fn)
    day = defaultdict(dict)
    with gzip.open(fn, 'rt') as f:
        for r in csv.reader(f):
            if r[2] not in ('TMAX', 'TMIN') or r[5]:
                continue
            y = int(r[1][:4])
            if not 1991 <= y <= 2020:
                continue
            day[r[1]][r[2]] = int(r[3]) / 10
    mon = {'TMAX': defaultdict(list), 'TMIN': defaultdict(list)}
    for d, v in day.items():
        for e, x in v.items():
            mon[e][(int(d[:4]), int(d[4:6]))].append(x)
    mx = [[] for _ in range(12)]
    mn = [[] for _ in range(12)]
    for e, acc in (('TMAX', mx), ('TMIN', mn)):
        for (y, m), L in mon[e].items():
            if len(L) >= 15:
                acc[m - 1].append(sum(L) / len(L))
    TX = [round(sum(a) / len(a), 2) for a in mx]
    TN = [round(sum(a) / len(a), 2) for a in mn]
    T = [round((a + b) / 2, 2) for a, b in zip(TX, TN)]
    out['stations'][name] = {
        'id': sid, 'TMAX': TX, 'TMIN': TN, 'TMEAN': T, 'years_per_month_tmax': [len(a) for a in mx], 'years_per_month_tmin': [len(a) for a in mn],
        'annual_range': round(max(T) - min(T), 2),
        'daily_range': round(sum(a - b for a, b in zip(TX, TN)) / 12, 2),
        'annual_mean': round(sum(T) / 12, 2),
    }
    s = out['stations'][name]
    print(name, sid, 'years', s['years_per_month_tmax'], s['years_per_month_tmin'], 'annual', s['annual_range'], 'daily', s['daily_range'], 'mean', s['annual_mean'], 'Tmin', min(T), 'Tmax', max(T))
json.dump(out, open(os.path.join(HERE, 'data', 'm14_q1_religion_ghcn.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
