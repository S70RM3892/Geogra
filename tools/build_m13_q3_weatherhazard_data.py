"""通し演習13 第3問（気象と災害）のデータを取得して tools/data/m13_q3_weatherhazard.json に保存する。
取得先:
  - 気象庁「過去の気象データ検索」平年値（1991〜2020年）: 酒田・新庄・山形
  - 気象庁「台風の平年値」（月別の発生数・接近数、地方別の接近数。1991〜2020年の平均）
  - 気象庁「過去の気象データ検索」1時間ごとの値（2018年9月4日、台風第21号の通過時）
  - 気象庁「潮位表」（大浦・大阪・東京、2025年の満潮・干潮の推算値、標高表示）
  - World Bank WDI（標高5m以下の土地・人口の割合、ニジェールの人口・耕地・森林・家畜生産指数）
  - NOAA GHCN-Daily（ニアメの日降水量。AWS Open Data）
使い方: python3 tools/build_m13_q3_weatherhazard_data.py
"""
import os, re, html, json, time, gzip, io, csv, collections
import urllib.request, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'data', 'm13_q3_weatherhazard.json')
UA = {'User-Agent': 'Mozilla/5.0 (geography practice builder)'}


def fetch(url, data=None, timeout=60):
    for i in range(4):
        try:
            req = urllib.request.Request(url, data=data, headers=UA)
            return urllib.request.urlopen(req, timeout=timeout).read()
        except Exception as e:  # noqa: BLE001
            err = e
            time.sleep(2 + 2 * i)
    raise RuntimeError(f'{url}: {err}')


def rows_of(t):
    t = re.sub(r'<script.*?</script>', '', t, flags=re.S)
    out = []
    for r in re.findall(r'<tr.*?</tr>', t, flags=re.S):
        c = [html.unescape(re.sub('<.*?>', '', x)).strip() for x in re.findall(r'<t[hd].*?</t[hd]>', r, flags=re.S)]
        if c:
            out.append(c)
    return out


def num(s):
    s = s.replace(')', '').replace(']', '').strip()
    try:
        return float(s)
    except ValueError:
        return None


# ---------- 1. 平年値（月・年） ----------
NML = {'酒田': (35, 47587), '新庄': (35, 47520), '山形': (35, 47588)}
COLS = ['現地気圧', '海面気圧', '降水量', '平均気温', '日最高気温', '日最低気温', '蒸気圧', '相対湿度', '平均風速', '最多風向',
        '日照時間', '全天日射量', '降雪の深さ合計', '降雪の深さ日合計の最大', '最深積雪', '雲量', '雪日数', '霧日数', '雷日数']


def normals():
    out = {}
    for name, (p, b) in NML.items():
        u = f'https://www.data.jma.go.jp/stats/etrn/view/nml_sfc_ym.php?prec_no={p}&block_no={b}&year=&month=&day=&view='
        rows = [r for r in rows_of(fetch(u).decode('utf-8')) if r[0].endswith('月') or r[0] == '年']
        d = {}
        for r in rows:
            d[r[0]] = {k: (num(v) if k != '最多風向' else v) for k, v in zip(COLS, r[1:])}
        out[name] = {'url': u, 'period': '1991-2020', 'values': d}
        time.sleep(0.5)
    return out


# ---------- 2. 台風の平年値 ----------
def typhoon():
    u = 'https://www.data.jma.go.jp/yoho/typhoon/statistics/average/average.html'
    rows = rows_of(fetch(u).decode('utf-8'))
    out = {'url': u, 'period': '1991-2020', 'rows': {}}
    for r in rows:
        if r[0] in ('', '時'):
            continue
        name = r[0]
        vals = r[-13:]
        if len(vals) == 13 and all(re.match(r'^[\d.]*$', v) for v in vals):
            out['rows'][name] = [float(v) if v else 0.0 for v in vals]  # 1〜12月と年間。空欄は0.0（平年値が0.05未満）
    return out


# ---------- 3. 1時間ごとの値（2018年9月4日） ----------
HOURLY = {'大阪': (62, 47772), '姫路': (63, 47769), '神戸': (63, 47770), '洲本': (63, 47776), '和歌山': (65, 47777),
          '徳島': (71, 47895), '京都': (61, 47759), '舞鶴': (61, 47750), '豊岡': (63, 47747), '室戸岬': (74, 47899)}


def hourly(date=(2018, 9, 4)):
    y, m, d = date
    out = {}
    for name, (p, b) in HOURLY.items():
        u = f'https://www.data.jma.go.jp/stats/etrn/view/hourly_s1.php?prec_no={p}&block_no={b}&year={y}&month={m}&day={d}&view='
        rows = [r for r in rows_of(fetch(u).decode('utf-8')) if r[0].isdigit()]
        hrs = []
        for r in rows:
            hrs.append({'hour': int(r[0]), 'p_stn': num(r[1]), 'p_sea': num(r[2]), 'prec': num(r[3]), 'temp': num(r[4]),
                        'wind': num(r[8]), 'dir': r[9]})
        out[name] = {'url': u, 'hours': hrs}
        time.sleep(0.4)
    return out


# ---------- 4. 潮位表（推算値、標高表示） ----------
def tide(stn, year=2025):
    days = []
    start = (year, 1, 1)
    import datetime as dt
    d0 = dt.date(*start)
    while d0.year == year:
        d1 = min(d0 + dt.timedelta(days=30), dt.date(year, 12, 31))
        data = urllib.parse.urlencode({'stn': stn, 'ys': d0.year, 'ms': f'{d0.month:02d}', 'ds': f'{d0.day:02d}',
                                       'ye': d1.year, 'me': f'{d1.month:02d}', 'de': f'{d1.day:02d}', 'LV': 'TP', 'S_HILO': 'on'}).encode()
        t = fetch('https://www.data.jma.go.jp/kaiyou/db/tide/suisan/suisan.php', data=data).decode('utf-8')
        for r in rows_of(t):
            if re.match(r'\d{4}/\d\d/\d\d', r[0]):
                v = [x for x in r[1:] if x != '']
                hi = [int(v[i + 1]) for i in range(0, 8, 2) if v[i] != '*']
                lo = [int(v[i + 1]) for i in range(8, 16, 2) if v[i] != '*']
                days.append({'date': r[0][:10], 'high': hi, 'low': lo})
        d0 = d1 + dt.timedelta(days=1)
        time.sleep(0.5)
    seen, uniq = set(), []
    for x in days:
        if x['date'] not in seen:
            seen.add(x['date']); uniq.append(x)
    hi = [h for x in uniq for h in x['high']]
    lo = [h for x in uniq for h in x['low']]
    rng = [max(x['high']) - min(x['low']) for x in uniq if x['high'] and x['low']]
    return {'stn': stn, 'year': year, 'n_days': len(uniq), 'max_high_cm_TP': max(hi), 'min_low_cm_TP': min(lo),
            'mean_high_cm_TP': round(sum(hi) / len(hi), 1), 'mean_low_cm_TP': round(sum(lo) / len(lo), 1),
            'max_daily_range_cm': max(rng), 'mean_daily_range_cm': round(sum(rng) / len(rng), 1)}


# ---------- 5. World Bank ----------
def wb(countries, ind, date):
    u = f'https://api.worldbank.org/v2/country/{";".join(countries)}/indicator/{ind}?format=json&per_page=5000&date={date}'
    d = json.loads(fetch(u, timeout=120))
    out = {}
    for x in d[1] or []:
        if x['value'] is not None:
            out.setdefault(x['countryiso3code'], {})[x['date']] = x['value']
    return out


# ---------- 6. GHCN-Daily ----------
def ghcn_annual(sid, y0=1950, y1=1981):
    raw = gzip.decompress(fetch(f'https://noaa-ghcn-pds.s3.amazonaws.com/csv.gz/by_station/{sid}.csv.gz', timeout=180)).decode()
    days = collections.Counter(); tot = collections.defaultdict(float)
    for r in csv.reader(io.StringIO(raw)):
        if r[2] != 'PRCP' or r[5]:  # 品質フラグ付きの値は使わない
            continue
        y = int(r[1][:4])
        if y0 <= y <= y1:
            days[y] += 1; tot[y] += int(r[3]) / 10
    return {str(y): {'mm': round(tot[y], 1), 'days': days[y]} for y in sorted(days)}


if __name__ == '__main__':
    D = {'fetched': time.strftime('%Y-%m-%d')}
    D['normals'] = normals(); print('normals ok')
    D['typhoon'] = typhoon(); print('typhoon ok', list(D['typhoon']['rows'])[:6])
    D['hourly_20180904'] = hourly(); print('hourly ok')
    D['tide'] = {s: tide(s) for s in ('OU', 'OS', 'TK')}; print('tide ok', D['tide'])
    D['wb_el5m'] = {ind: wb(['BGD', 'EGY', 'VNM', 'JPN', 'NLD'], ind, '1990:2015') for ind in ('EN.POP.EL5M.ZS', 'AG.LND.EL5M.ZS')}
    D['wb_ner'] = {ind: wb(['NER'], ind, '1961:2023') for ind in ('SP.POP.TOTL', 'AG.LND.ARBL.HA', 'AG.LND.FRST.ZS', 'AG.PRD.LVSK.XD')}
    print('wb ok')
    D['ghcn_niamey'] = {'id': 'NG000001052', 'name': 'NIAMEY AERO', 'annual': ghcn_annual('NG000001052')}
    print('ghcn ok')
    json.dump(D, open(OUT, 'w'), ensure_ascii=False, indent=1)
    print('wrote', OUT)
