"""演習14 第6問（アメリカ合衆国）用：アメリカ合衆国の観測所の月平均気温・月降水量（1991〜2020年の平均）を GHCN-Daily（NOAA）から求める。
出力: tools/data/m14_q6_usa_ghcn.json
- データ: https://noaa-ghcn-pds.s3.amazonaws.com/csv.gz/by_station/<ID>.csv.gz（NOAA GHCN-Daily, AWS Open Data）
- 品質フラグ（QFLAG）が付いた値は除く。
- 気温: 日平均気温（TAVG）。TAVG が無い日は (TMAX+TMIN)/2 で補う（TAVG_src に記録）。欠測が3日以下の月だけを使い、暦月ごとに年をまたいで平均する。
- 降水量: 日降水量（PRCP）の月合計。欠測が2日以下の月だけを使い、暦月ごとに平均する。
- 観測所の位置・標高: ghcnd-stations.txt（環境変数 GHCN_STATIONS で場所を指定）。
（tools/build_m14_q6_centralasia_ghcn.py の方法を写して使う。共有ファイルは書き換えない。）
"""
import os, io, gzip, csv, json, calendar, collections, urllib.request, sys

HERE = os.path.dirname(os.path.abspath(__file__))
URL = 'https://noaa-ghcn-pds.s3.amazonaws.com/csv.gz/by_station/{}.csv.gz'
Y0, Y1 = 1991, 2020  # 平年値の期間にそろえる


def monthly(sid):
    raw = urllib.request.urlopen(URL.format(sid), timeout=180).read()
    d = {k: collections.defaultdict(dict) for k in ('PRCP', 'TAVG', 'TMAX', 'TMIN')}
    for r in csv.reader(io.TextIOWrapper(gzip.GzipFile(fileobj=io.BytesIO(raw)), 'utf-8')):
        if r[2] not in d or r[5]:
            continue
        y, m, dd = int(r[1][:4]), int(r[1][4:6]), int(r[1][6:])
        if Y0 <= y <= Y1:
            d[r[2]][(y, m)][dd] = int(r[3]) / 10
    # TAVG が無い日は (TMAX+TMIN)/2 で補う
    tav = collections.defaultdict(dict)
    nfill = 0
    for ym in set(d['TAVG']) | set(d['TMAX']):
        for dd in range(1, 32):
            if dd in d['TAVG'].get(ym, {}):
                tav[ym][dd] = d['TAVG'][ym][dd]
            elif dd in d['TMAX'].get(ym, {}) and dd in d['TMIN'].get(ym, {}):
                tav[ym][dd] = (d['TMAX'][ym][dd] + d['TMIN'][ym][dd]) / 2
                nfill += 1
    d['TAVG'] = tav
    res = {'station': sid, 'period': [Y0, Y1], 'TAVG_filled_days_from_TMAX_TMIN': nfill}
    for el, maxmiss, agg in (('PRCP', 2, sum), ('TAVG', 3, lambda v: sum(v) / len(v)),
                             ('TMAX', 3, lambda v: sum(v) / len(v)), ('TMIN', 3, lambda v: sum(v) / len(v))):
        mon = {m: [] for m in range(1, 13)}
        for (y, m), days in d[el].items():
            if calendar.monthrange(y, m)[1] - len(days) <= maxmiss:
                mon[m].append(agg(list(days.values())))
        res[el + '_nyears'] = [len(mon[m]) for m in range(1, 13)]
        if all(mon[m] for m in range(1, 13)):
            res[el] = [round(sum(mon[m]) / len(mon[m]), 1) for m in range(1, 13)]
    if 'PRCP' in res:
        res['PRCP_year'] = round(sum(res['PRCP']), 0)
    if 'TAVG' in res:
        res['TAVG_year'] = round(sum(res['TAVG']) / 12, 1)
    return res


ST = {
    'サンフランシスコ': 'USW00023234', 'サクラメント': 'USW00023232', 'リノ': 'USW00023185', 'ソルトレークシティ': 'USW00024127',
    'グランドジャンクション': 'USW00023066', 'デンヴァー': 'USW00003017', 'コロラドスプリングズ': 'USW00093037', 'ライモン': 'USW00093010',
    'バーリントン': 'USW00003026', 'グッドランド': 'USW00023065', 'ヒルシティ': 'USW00093990', 'ラッセル': 'USW00093997',
    'サライナ': 'USW00003919', 'トピーカ': 'USW00013996', 'カンザスシティ': 'USW00003947', 'コロンビア': 'USW00003945',
    'セントルイス': 'USW00013994', 'ワシントン': 'USW00013743', 'ダッジシティ': 'USW00013985', '東京': 'JA000047662',
}
if len(sys.argv) > 1:
    ST = {k: v for k, v in ST.items() if k in sys.argv[1:]}
meta = {}
for line in open(os.environ['GHCN_STATIONS']):
    meta[line[:11]] = {'lat': float(line[12:20]), 'lon': float(line[21:30]), 'elev_m': float(line[31:37]), 'name': line[41:71].strip()}
out = {'source': 'NOAA GHCN-Daily (AWS Open Data) ' + URL.format('<ID>'), 'retrieved': '2026-12-11', 'stations': {}}
for k, sid in ST.items():
    r = monthly(sid)
    r.update(meta.get(sid, {}))
    out['stations'][k] = r
    print(k, sid, r.get('elev_m'), 'T', r.get('TAVG'), 'P', r.get('PRCP'), r.get('PRCP_year'),
          'nT', r.get('TAVG_nyears'), 'nP', r.get('PRCP_nyears'), 'fill', r['TAVG_filled_days_from_TMAX_TMIN'], flush=True)
json.dump(out, open(os.path.join(HERE, 'data', 'm14_q6_usa_ghcn.json'), 'w'), ensure_ascii=False, indent=1)
