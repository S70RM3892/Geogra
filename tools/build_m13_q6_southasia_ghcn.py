"""通し演習13 第6問（南アジアの地誌）用：南アジアの観測所の月降水量（1931〜1960年の平均）を GHCN-Daily（NOAA）から求める。
出力: tools/data/m13_q6_southasia_ghcn.json
- データ: https://noaa-ghcn-pds.s3.amazonaws.com/csv.gz/by_station/<ID>.csv.gz（NOAA GHCN-Daily, AWS Open Data）
- 品質フラグ（QFLAG）が付いた値は除く。
- 気温: 日平均気温（TAVG）。TAVG が無い日は (TMAX+TMIN)/2 で補う（TAVG_src に記録）。欠測が3日以下の月だけを使い、暦月ごとに年をまたいで平均する。
- 降水量: 日降水量（PRCP）の月合計。欠測が2日以下の月だけを使い、暦月ごとに平均する。
- 観測所の位置・標高: ghcnd-stations.txt（環境変数 GHCN_STATIONS で場所を指定）。
（tools/build_m12_q6_china_ghcn.py の方法を写して使う。共有ファイルは書き換えない。）
"""
import os, io, gzip, csv, json, calendar, collections, urllib.request, sys

HERE = os.path.dirname(os.path.abspath(__file__))
URL = 'https://noaa-ghcn-pds.s3.amazonaws.com/csv.gz/by_station/{}.csv.gz'
Y0, Y1 = 1931, 1960  # インドの観測所の日降水量が GHCN-Daily にそろっている期間（1971年以降は欠測が多い）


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
    'チェラプンジ': 'IN014020800', 'シロン': 'IN014020300', 'グワハティ': 'IN003040100', 'テズプル': 'IN003020100',
    'ドゥブリ': 'IN003030100', 'シルチャル': 'IN003010600', 'カリムガンジ': 'IN003010100', 'トゥラ': 'IN014010300',
    'ダージリン': 'IN024050100', 'コルカタ': 'IN024140300', 'ニューデリー': 'IN022021900', 'ナーグプル': 'IN012141800',
    'アガルタラ': 'IN021010100', 'ジャルパイグリ': 'IN024080100', 'マウシンラム': 'IN014020701', 'ジョワイ': 'IN014020500',
    'マウプラン': 'IN014029900', 'アッパーシロン': 'IN014020400', 'ハフロン': 'IN003060200',
    'アタリカット': 'IN003021600', 'ビクラムプル': 'IN003010700',
    'オランガジュリ': 'IN003021700',  # r4で追加（問1の参考地点Ｕ、ヒマラヤ山脈の山麓）
}
if len(sys.argv) > 1:
    ST = {k: v for k, v in ST.items() if k in sys.argv[1:]}
meta = {}
for line in open(os.environ['GHCN_STATIONS']):
    meta[line[:11]] = {'lat': float(line[12:20]), 'lon': float(line[21:30]), 'elev_m': float(line[31:37]), 'name': line[41:71].strip()}
out = {'source': 'NOAA GHCN-Daily (AWS Open Data) ' + URL.format('<ID>'), 'retrieved': '2026-12-01', 'stations': {}}
for k, sid in ST.items():
    r = monthly(sid)
    r.update(meta.get(sid, {}))
    out['stations'][k] = r
    print(k, sid, r.get('elev_m'), 'T', r.get('TAVG'), 'P', r.get('PRCP'), r.get('PRCP_year'),
          'nT', r.get('TAVG_nyears'), 'nP', r.get('PRCP_nyears'), 'fill', r['TAVG_filled_days_from_TMAX_TMIN'], flush=True)
json.dump(out, open(os.path.join(HERE, 'data', 'm13_q6_southasia_ghcn.json'), 'w'), ensure_ascii=False, indent=1)
