"""通し演習12 第6問（中国の地誌）用：中国の観測所の月平均気温と月降水量（1991〜2020年）を GHCN-Daily（NOAA）から求める。
出力: tools/data/m12_q6_china_ghcn.json
- データ: https://noaa-ghcn-pds.s3.amazonaws.com/csv.gz/by_station/<ID>.csv.gz（NOAA GHCN-Daily, AWS Open Data）
- 品質フラグ（QFLAG）が付いた値は除く。
- 気温: 日平均気温（TAVG）。TAVG が欠けた日は使わない。欠測が3日以下の月だけを使い、暦月ごとに年をまたいで平均する。
- 降水量: 日降水量（PRCP）の月合計。欠測が2日以下の月だけを使い、暦月ごとに平均する。
"""
import os, io, gzip, csv, json, calendar, collections, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
URL = 'https://noaa-ghcn-pds.s3.amazonaws.com/csv.gz/by_station/{}.csv.gz'
Y0, Y1 = 1991, 2020

def monthly(sid):
    raw = urllib.request.urlopen(URL.format(sid), timeout=180).read()
    d = {'PRCP': collections.defaultdict(dict), 'TAVG': collections.defaultdict(dict),
         'TMAX': collections.defaultdict(dict), 'TMIN': collections.defaultdict(dict)}
    for r in csv.reader(io.TextIOWrapper(gzip.GzipFile(fileobj=io.BytesIO(raw)), 'utf-8')):
        if r[2] not in d or r[5]:
            continue
        y, m, dd = int(r[1][:4]), int(r[1][4:6]), int(r[1][6:])
        if Y0 <= y <= Y1:
            d[r[2]][(y, m)][dd] = int(r[3]) / 10
    res = {'station': sid, 'period': [Y0, Y1]}
    for el, maxmiss, agg in (('PRCP', 2, sum), ('TAVG', 3, lambda v: sum(v) / len(v)),
                             ('TMAX', 3, lambda v: sum(v) / len(v)), ('TMIN', 3, lambda v: sum(v) / len(v))):
        mon = {m: [] for m in range(1, 13)}
        for (y, m), days in d[el].items():
            if calendar.monthrange(y, m)[1] - len(days) <= maxmiss:
                mon[m].append(agg(list(days.values())))
        if all(mon[m] for m in range(1, 13)):
            res[el] = [round(sum(mon[m]) / len(mon[m]), 1) for m in range(1, 13)]
            res[el + '_nyears'] = [len(mon[m]) for m in range(1, 13)]
    if 'PRCP' in res:
        res['PRCP_year'] = round(sum(res['PRCP']), 0)
    if 'TAVG' in res:
        res['TAVG_year'] = round(sum(res['TAVG']) / 12, 1)
    return res

ST = {
    'ウルムチ': 'CHM00051463', 'ラサ': 'CHM00055591', 'ハルビン': 'CHM00050953', 'カシュガル': 'CHM00051709',
    'チョントゥー': 'CHM00056294', 'シャンハイ': 'CHM00058362', 'チョンチョウ': 'CHM00057083', 'ウーハン': 'CHM00057494',
    'コワンチョウ': 'CHM00059287', 'ランチョウ': 'CHM00052889', 'クンミン': 'CHM00056778', 'フフホト': 'CHM00053463',
    'シーニン': 'CHM00052866', 'チャンチュン': 'CHM00054161', 'シェンヤン': 'CHM00054342', 'ナンニン': 'CHM00059431',
    'シーアン': 'CHM00057036', 'チンナン': 'CHM00054823', 'ナンキン': 'CHM00058238', 'コルムド': 'CHM00052818',
}
meta = {}
for line in open(os.environ['GHCN_STATIONS']):
    meta[line[:11]] = {'lat': float(line[12:20]), 'lon': float(line[21:30]), 'elev_m': float(line[31:37]), 'name': line[41:71].strip()}
out = {'source': 'NOAA GHCN-Daily (AWS Open Data) ' + URL.format('<ID>'), 'retrieved': '2026-12-01', 'stations': {}}
for k, sid in ST.items():
    r = monthly(sid)
    r.update(meta.get(sid, {}))
    out['stations'][k] = r
    print(k, sid, r.get('elev_m'), 'T', r.get('TAVG'), 'P', r.get('PRCP'), r.get('PRCP_year'), 'n', min(r.get('TAVG_nyears', [0])), min(r.get('PRCP_nyears', [0])))
json.dump(out, open(os.path.join(HERE, 'data', 'm12_q6_china_ghcn.json'), 'w'), ensure_ascii=False, indent=1)
