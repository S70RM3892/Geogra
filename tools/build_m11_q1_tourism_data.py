"""通し演習11 第1問（国際観光と生活文化）のデータを取得して保存する。
- World Bank, World Development Indicators（API）: 国際観光の指標（UN Tourism の統計）、人口、1人当たりGNI
- 出入国管理統計（法務省、e-Stat）: 2024年の月別・国籍別の入国外国人（在留資格「短期滞在」）
出力: tools/data/m11_q1_tourism.json
"""
import os, re, io, json, time, urllib.request
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'data', 'm11_q1_tourism.json')
WB = 'https://api.worldbank.org/v2'
IND = ['ST.INT.ARVL', 'ST.INT.DPRT', 'ST.INT.RCPT.CD', 'ST.INT.XPND.CD', 'ST.INT.RCPT.XP.ZS',
       'SP.POP.TOTL', 'NY.GNP.PCAP.CD']
ESTAT = 'https://www.e-stat.go.jp/stat-search'
MONTHS = ['11010301', '11010302', '11010303', '12040604', '12040605', '12040606',
          '23070907', '23070908', '23070909', '24101210', '24101211', '24101212']
NATS = ['総数', 'オーストラリア', 'インドネシア', 'タイ', 'マレーシア', '中国', '韓国', '台湾', '米国']


def get(url):
    for i in range(4):
        try:
            with urllib.request.urlopen(url, timeout=90) as r:
                return r.read()
        except Exception as e:  # noqa
            if i == 3:
                raise
            time.sleep(3)


def worldbank():
    meta = json.loads(get(f'{WB}/country?format=json&per_page=400'))[1]
    real = {c['id']: c['name'] for c in meta if c['region']['id'] != 'NA'}
    data = {}
    for ind in IND:
        j = json.loads(get(f'{WB}/country/all/indicator/{ind}?format=json&date=2010:2020&per_page=20000'))
        for r in j[1]:
            c = r['countryiso3code']
            if c in real and r['value'] is not None:
                data.setdefault(c, {}).setdefault(ind, {})[r['date']] = r['value']
    return real, data


def moj(year=2024):
    out = {n: [None] * 12 for n in NATS}
    for m, code in enumerate(MONTHS):
        page = get(f'{ESTAT}/files?page=1&layout=datalist&toukei=00250011&tstat=000001012480&cycle=1'
                   f'&tclass1=000001012481&tclass2val=0&year={year}0&month={code}&result_back=1').decode('utf-8')
        sid = kind = None
        for b in re.split(r'stat-dataset_list-item', page)[1:]:
            title = re.sub(r'(\s|&nbsp;)+', ' ', re.sub('<[^>]+>', ' ', b))
            ids = re.findall(r'statInfId=(\d+)&fileKind=(\d)', b)
            if '国籍・地域別 入国外国人の在留資格' in title and ids:
                sid, kind = ids[0]
                break
        wb = openpyxl.load_workbook(io.BytesIO(get(f'{ESTAT}/file-download?statInfId={sid}&fileKind={kind}')), read_only=True)
        rows = list(wb.worksheets[0].iter_rows(values_only=True))
        hi = [i for i, r in enumerate(rows[:15]) if any(x and '短' in str(x) and '滞' in str(x) for x in r)][0]
        ci = [i for i, x in enumerate(rows[hi]) if x and '短' in str(x) and '滞' in str(x)][0]
        for r in rows[hi + 1:]:
            name = None
            for x in r[:4]:
                if isinstance(x, str) and x.strip():
                    name = x
            if not name:
                continue
            name = name.strip().replace(' ', '').replace('　', '')
            if name in out and out[name][m] is None and isinstance(r[ci], (int, float)):
                out[name][m] = int(r[ci])
        print('moj', year, m + 1, sid)
    return out


if __name__ == '__main__':
    names, wbdata = worldbank()
    res = {
        'source': {
            'worldbank': WB + '/country/all/indicator/<code>?format=json&date=2010:2020 (World Development Indicators; 観光の指標は UN Tourism)',
            'moj': '出入国管理統計 月報「国籍・地域別 入国外国人の在留資格」の「短期滞在」列（法務省、e-Stat 政府統計コード00250011）',
            'retrieved': '2026-11-30',
        },
        'names': names,
        'wb': wbdata,
        'moj2024_short_stay': moj(2024),
    }
    json.dump(res, open(OUT, 'w'), ensure_ascii=False)
    print('wrote', OUT)
