"""通し演習11 第5問（少子高齢化と国際人口移動）のデータを取得して保存する。
- World Bank, World Development Indicators（API）: 年齢構成、出生率、死亡率、純移動数、
  外国生まれの人口、年齢5歳階級別人口の割合、女性の労働力率 など
出力: tools/data/m11_q5_aging.json （{"data": {国ISO3: {指標: {年: 値}}}, 国名, 取得日, WDI更新日}）
"""
import os, json, time, datetime, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'data', 'm11_q5_aging.json')
WB = 'https://api.worldbank.org/v2'
CTY = ['JPN', 'KOR', 'CHN', 'HKG', 'SGP', 'MNG', 'DEU', 'FRA', 'ITA', 'ESP', 'PRT', 'GRC', 'SWE', 'NOR', 'FIN', 'DNK',
       'GBR', 'IRL', 'NLD', 'BEL', 'AUT', 'CHE', 'POL', 'ROU', 'BGR', 'HUN', 'CZE', 'SVK', 'LTU', 'LVA', 'EST', 'HRV',
       'UKR', 'RUS', 'USA', 'CAN', 'AUS', 'THA', 'VNM', 'PHL', 'IND', 'WLD', 'EUU']
IND = [
    'SP.POP.TOTL', 'SP.POP.65UP.TO.ZS', 'SP.POP.0014.TO.ZS', 'SP.POP.1564.TO.ZS', 'SP.POP.80UP.FE.5Y',
    'SP.POP.DPND', 'SP.POP.DPND.OL', 'SP.POP.DPND.YG',
    'SP.DYN.TFRT.IN', 'SP.DYN.CBRT.IN', 'SP.DYN.CDRT.IN', 'SP.DYN.LE00.IN', 'SP.POP.BRTH.MF',
    'SM.POP.NETM', 'SM.POP.TOTL', 'SM.POP.TOTL.ZS', 'SP.POP.GROW',
    'SL.TLF.CACT.FE.ZS', 'SL.TLF.ACTI.1564.FE.ZS', 'NY.GDP.PCAP.CD', 'BX.TRF.PWKR.DT.GD.ZS',
    'SP.POP.TOTL.MA.ZS', 'SP.POP.TOTL.FE.ZS', 'SP.URB.TOTL.IN.ZS',
]
AGES = ['0004', '0509', '1014', '1519', '2024', '2529', '3034', '3539', '4044', '4549', '5054', '5559', '6064',
        '6569', '7074', '7579']
for a in AGES:
    IND += [f'SP.POP.{a}.MA.5Y', f'SP.POP.{a}.FE.5Y']
IND += ['SP.POP.80UP.MA.5Y']


def get(url):
    for i in range(5):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                return r.read()
        except Exception:  # noqa
            if i == 4:
                raise
            time.sleep(4)


def main():
    data, upd = {}, {}
    cs = ';'.join(CTY)
    for ind in dict.fromkeys(IND):
        j = json.loads(get(f'{WB}/country/{cs}/indicator/{ind}?format=json&date=1960:2024&per_page=20000'))
        n = 0
        if len(j) < 2:
            print(ind, "not available", j); continue
        for r in j[1] or []:
            c = r['countryiso3code'] or r['country']['id']
            if r['value'] is not None:
                data.setdefault(c, {}).setdefault(ind, {})[r['date']] = r['value']
                n += 1
        upd[ind] = j[0].get('lastupdated')
        print(ind, n, upd[ind])
    out = {'source': 'World Bank, World Development Indicators (api.worldbank.org/v2)',
           'retrieved': datetime.date.today().isoformat(), 'lastupdated': upd, 'data': data}
    with open(OUT, 'w') as f:
        json.dump(out, f, ensure_ascii=False)
    print('wrote', OUT, os.path.getsize(OUT) // 1024, 'KB')


if __name__ == '__main__':
    main()
