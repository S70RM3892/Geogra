# 通し演習13 第3問 問1の図1（7月と10月の台風の経路）用データ
# 気象庁「台風位置表」（CSV、2001年以降）を取得し、2001〜2020年の7月・10月（日本時間）に
# 台風（階級3〜5）であった間の中心位置を、台風ごとの折れ線にまとめて tools/data/m13_q3/tracks.json に保存する。
# 確認用に、地点から300km以内に中心が入った台風の数（年平均）も計算する。
import csv, datetime, json, math, os, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, 'data', 'm13_q3', 'jma_position_table')
OUT = os.path.join(HERE, 'data', 'm13_q3', 'tracks.json')
URL = 'https://www.data.jma.go.jp/yoho/typhoon/position_table/table{}.csv'
Y0, Y1 = 2001, 2020
MONTHS = (7, 10)
os.makedirs(RAW, exist_ok=True)


def load(y):
    p = os.path.join(RAW, f'table{y}.csv')
    if not os.path.exists(p):
        with urllib.request.urlopen(URL.format(y), timeout=60) as r, open(p, 'wb') as f:
            f.write(r.read())
    raw = open(p, 'rb').read()
    try:
        s = raw.decode('cp932')
    except UnicodeDecodeError:
        s = raw.decode('utf-8')
    rows = list(csv.reader(s.splitlines()))[1:]
    return rows


def hav(lon1, lat1, lon2, lat2):
    r = math.radians
    a = math.sin(r(lat2 - lat1) / 2) ** 2 + math.cos(r(lat1)) * math.cos(r(lat2)) * math.sin(r(lon2 - lon1) / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(a))


# 地方の代表点（確認用。図1の記号の位置と同じ）
REF = {'A_shikoku': (133.5, 33.6), 'B_kanto': (138.9, 36.1), 'C_izu': (139.8, 33.1), 'C_ogasawara': (142.2, 27.1)}

tracks = {m: {} for m in MONTHS}
near = {m: {k: set() for k in REF} for m in MONTHS}
seen = set()
for y in range(Y0, Y1 + 2):  # 年をまたぐ台風に備えて翌年のファイルも読む
    for row in load(y):
        yy, mm, dd, hh = map(int, row[:4])
        tid, g, lat, lon = row[4], int(row[6]), float(row[7]), float(row[8])
        key = (yy, mm, dd, hh, tid)
        if key in seen:
            continue
        seen.add(key)
        t = datetime.datetime(yy, mm, dd, hh) + datetime.timedelta(hours=9)  # 日本時間
        if not (Y0 <= t.year <= Y1) or t.month not in MONTHS:
            continue
        # 台風（階級3〜5）である間だけをつなぐ。途中で階級が下がったら折れ線を切る
        seg = tracks[t.month].setdefault(tid, [[]])
        if g in (3, 4, 5):
            seg[-1].append([t.isoformat(), round(lon, 1), round(lat, 1)])
            for k, (a, b) in REF.items():
                if hav(lon, lat, a, b) <= 300:
                    near[t.month][k].add(tid)
        elif seg[-1]:
            seg.append([])

out = {'source': 'https://www.data.jma.go.jp/yoho/typhoon/position_table/index.html',
       'period': f'{Y0}-{Y1}', 'note': '6時間ごとの中心位置（日本時間の月で区分）。階級3〜5（最大風速17m/s以上）の間のみ',
       'months': {}}
for m in MONTHS:
    segs = []
    for tid, ss in sorted(tracks[m].items()):
        for s in ss:
            if len(s) >= 2:
                segs.append({'id': tid, 'pts': [[p[1], p[2]] for p in s], 't0': s[0][0], 't1': s[-1][0]})
    out['months'][str(m)] = {
        'segments': segs,
        'n_typhoons': len({s['id'] for s in segs}),
        'approach_300km_per_year': {k: round(len(v) / (Y1 - Y0 + 1), 2) for k, v in near[m].items()},
    }
    print(m, out['months'][str(m)]['n_typhoons'], out['months'][str(m)]['approach_300km_per_year'])
json.dump(out, open(OUT, 'w'), ensure_ascii=False)
print('wrote', OUT)
