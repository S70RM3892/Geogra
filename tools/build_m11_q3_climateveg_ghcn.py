"""通し演習11 第3問 問2 用：4〜9月の降水量の割合を GHCN-Daily（NOAA）の日降水量から求める。
出力: tools/data/m11_q3_ghcn.json
- データ: https://noaa-ghcn-pds.s3.amazonaws.com/csv.gz/by_station/<ID>.csv.gz（NOAA GHCN-Daily, AWS Open Data）
- 品質フラグ（QFLAG）が付いた値は除く。欠測日が maxmiss 日以下の月だけを使い、暦月ごとに平均してから割合を出す。
- ケープタウン（空港）は 1991〜2020 年の欠測が多いので、欠測6日以下の月（各月7〜11年分）で求め、
  同じ観測所の 1973〜2025 年と、旧市内観測所（1961〜1990年）の値で確かめる。
"""
import os, io, gzip, csv, json, calendar, collections, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
URL = 'https://noaa-ghcn-pds.s3.amazonaws.com/csv.gz/by_station/{}.csv.gz'

def monthly(sid, y0, y1, maxmiss):
    raw = urllib.request.urlopen(URL.format(sid), timeout=120).read()
    d = collections.defaultdict(dict)
    for r in csv.reader(io.TextIOWrapper(gzip.GzipFile(fileobj=io.BytesIO(raw)), 'utf-8')):
        if r[2] != 'PRCP' or r[5]:
            continue
        y, m, dd = int(r[1][:4]), int(r[1][4:6]), int(r[1][6:])
        if y0 <= y <= y1:
            d[(y, m)][dd] = int(r[3]) / 10
    mon = {m: [] for m in range(1, 13)}
    for (y, m), days in d.items():
        if calendar.monthrange(y, m)[1] - len(days) <= maxmiss:
            mon[m].append(sum(days.values()))
    mean = [sum(mon[m]) / len(mon[m]) for m in range(1, 13)]
    tot = sum(mean)
    return {'station': sid, 'period': [y0, y1], 'maxmiss_days': maxmiss, 'n_years': [len(mon[m]) for m in range(1, 13)],
            'p_month': [round(v, 1) for v in mean], 'p_year': round(tot, 1),
            'share_apr_sep': round(100 * sum(mean[3:9]) / tot, 1)}

CFG = {
    'マドリード': ('SP000003195', 1991, 2020, 2),   # MADRID - RETIRO (08222)
    '北京': ('CHM00054511', 1991, 2020, 2),        # BEIJING (54511)
    'ケープタウン': ('SFM00068816', 1991, 2020, 6),  # CAPE TOWN INTL (68816)
}
CHECK = {'ケープタウン（空港 1973〜2025）': ('SFM00068816', 1973, 2025, 6),
         'ケープタウン（旧市内 1961〜1990）': ('SF000210550', 1961, 1990, 3)}
out = {'source': 'NOAA GHCN-Daily (AWS Open Data) ' + URL.format('<ID>'), 'retrieved': '2026-11-30', 'cities': {}, 'check': {}}
for k, a in CFG.items():
    out['cities'][k] = monthly(*a)
for k, a in CHECK.items():
    out['check'][k] = monthly(*a)
json.dump(out, open(os.path.join(HERE, 'data', 'm11_q3_ghcn.json'), 'w'), ensure_ascii=False, indent=1)
for k, v in {**out['cities'], **out['check']}.items():
    print(k, v['station'], v['period'], 'year', v['p_year'], 'Apr-Sep', v['share_apr_sep'], 'n', v['n_years'])
