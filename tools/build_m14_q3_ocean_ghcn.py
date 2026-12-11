"""演習14 第3問（世界の海洋と海流・沿岸の自然環境と災害）用：観測所の月平均気温・月降水量（1991〜2020年の平均）を GHCN-Daily（NOAA）から求める。
出力: tools/data/m14_q3_ocean_ghcn.json
- データ: https://noaa-ghcn-pds.s3.amazonaws.com/csv.gz/by_station/<ID>.csv.gz（NOAA GHCN-Daily, AWS Open Data）。2026-12-11 取得。
- 品質フラグ（QFLAG）が付いた値は除く。
- 気温: 日平均気温（TAVG）。TAVG が無い日は (TMAX+TMIN)/2 で補う（TAVG_filled_days_from_TMAX_TMIN に記録）。欠測が3日以下の月だけを使い、暦月ごとに年をまたいで平均する。
- 降水量: 日降水量（PRCP）の月合計。欠測が2日以下の月だけを使い、暦月ごとに平均する。
- 観測所の位置・標高: ghcnd-stations.txt（環境変数 GHCN_STATIONS で場所を指定）。
（tools/build_m14_q6_centralasia_ghcn.py の方法を写して使う。共有ファイルは書き換えない。）
使い方: GHCN_STATIONS=/tmp/m14_q3_ocean/ghcnd-stations.txt python3 tools/build_m14_q3_ocean_ghcn.py
"""
import os, io, gzip, csv, json, calendar, collections, urllib.request, sys

HERE = os.path.dirname(os.path.abspath(__file__))
URL = 'https://noaa-ghcn-pds.s3.amazonaws.com/csv.gz/by_station/{}.csv.gz'
CACHE = '/tmp/m14_q3_ocean/raw'
Y0, Y1 = 1991, 2020


def load(sid):
    p = os.path.join(CACHE, sid + '.csv.gz')
    if not os.path.exists(p):
        os.makedirs(CACHE, exist_ok=True)
        open(p, 'wb').write(urllib.request.urlopen(URL.format(sid), timeout=180).read())
    return open(p, 'rb').read()


def monthly(sid):
    raw = load(sid)
    d = {k: collections.defaultdict(dict) for k in ('PRCP', 'TAVG', 'TMAX', 'TMIN')}
    for r in csv.reader(io.TextIOWrapper(gzip.GzipFile(fileobj=io.BytesIO(raw)), 'utf-8')):
        if r[2] not in d or r[5]:
            continue
        y, m, dd = int(r[1][:4]), int(r[1][4:6]), int(r[1][6:])
        if Y0 <= y <= Y1:
            d[r[2]][(y, m)][dd] = int(r[3]) / 10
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
    for el, maxmiss, agg in (('PRCP', 2, sum), ('TAVG', 3, lambda v: sum(v) / len(v))):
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


# 問2（オーストラリアの3地点）、問3（リマとペンバ）
ST = {
    'カーナーヴォン': 'ASN00006011', 'ロックハンプトン': 'ASN00039083', 'アリススプリングス': 'ASN00015590',
    'リマ': 'PEM00084628', 'ペンバ': 'MZ000067215',
}
# 問4（北緯58〜62.5度の観測所。GSN の観測所を中心に、経度がおよそ5〜15度おきになるよう選ぶ）
BAND = ['USW00026615', 'USW00025503', 'USW00025507', 'USW00025339', 'CAN02101310', 'CAN02101204', 'CAN02202102',
        'CAN02202402', 'CAN02202202', 'CAN02301102', 'CAN02301153', 'CAN05060608', 'CAN07113534', 'GLM00004390',
        'GLE00147281', 'DAM00006011', 'UK000003005', 'NO000050540', 'NOM00001492', 'SWE00138894', 'FIE00142080',
        'RSM00026063', 'RSM00027037', 'RSM00028009', 'RSM00028224', 'RSM00028064', 'RSM00023933', 'RSM00023955',
        'RSM00029231', 'RSM00029263', 'RSM00029282', 'RSM00024908', 'RSM00024817', 'RSM00030054', 'RSM00024738',
        'RSM00031004', 'RSM00024959', 'RSM00024966', 'RSM00031088', 'RSM00025913', 'RSM00025927', 'RSM00032252',
        'RSM00025745']
meta = {}
for line in open(os.environ['GHCN_STATIONS']):
    meta[line[:11]] = {'lat': float(line[12:20]), 'lon': float(line[21:30]), 'elev_m': float(line[31:37]), 'name': line[41:71].strip()}
out = {'source': 'NOAA GHCN-Daily (AWS Open Data) ' + URL.format('<ID>'), 'retrieved': '2026-12-11', 'stations': {}, 'band_58_62N': {}}
for k, sid in ST.items():
    r = monthly(sid)
    r.update(meta.get(sid, {}))
    out['stations'][k] = r
    print(k, sid, r.get('elev_m'), 'T', r.get('TAVG'), 'P', r.get('PRCP'), r.get('PRCP_year'),
          'nT', r.get('TAVG_nyears'), 'nP', r.get('PRCP_nyears'), flush=True)
for sid in BAND:
    r = monthly(sid)
    r.update(meta.get(sid, {}))
    r.pop('PRCP', None)
    out['band_58_62N'][sid] = r
    print(sid, r['name'], r['lat'], r['lon'], 'Jan', (r.get('TAVG') or [None])[0], 'Jul', (r.get('TAVG') or [None] * 7)[6],
          'n', r['TAVG_nyears'][0], r['TAVG_nyears'][6], flush=True)
json.dump(out, open(os.path.join(HERE, 'data', 'm14_q3_ocean_ghcn.json'), 'w'), ensure_ascii=False, indent=1)
