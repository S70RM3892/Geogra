"""通し演習12 第4問（商業・サービス業の立地と情報化）のデータを取得して保存する。
- World Bank, World Development Indicators（API）: サービス輸出の内訳（ICTサービスなど）、
  産業別の就業者割合・GDP構成、人口、GDP など
出力: tools/data/m12_q4_services.json （{'wb': {国ISO3: {指標: {年: 値}}}, ...}）
e-Stat の統計（経済センサスなど）は tools/build_m12_q4_services_estat.py が同じJSONに追記する。
"""
import os, json, time, datetime, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'data', 'm12_q4_services.json')
WB = 'https://api.worldbank.org/v2'
IND = [
    'BX.GSR.CCIS.CD',   # ICTサービス輸出額（BoP, 名目ドル）
    'BX.GSR.CCIS.ZS',   # サービス輸出額に占めるICTサービスの割合
    'BX.GSR.CMCP.ZS',   # サービス輸出額に占める通信・コンピュータ・その他のサービス（保険・金融・業務サービスなど）
    'BX.GSR.TRVL.ZS',   # サービス輸出額に占める旅行の割合
    'BX.GSR.TRAN.ZS',   # サービス輸出額に占める輸送の割合
    'BX.GSR.INSF.ZS',   # サービス輸出額に占める保険・金融の割合
    'BX.GSR.NFSV.CD',   # サービス輸出額（BoP）
    'BM.GSR.NFSV.CD',   # サービス輸入額（BoP）
    'BM.GSR.CCIS.ZS',   # サービス輸入額に占めるICTサービスの割合
    'BM.GSR.CMCP.ZS',
    'BX.GSR.MRCH.CD',   # 商品輸出額（BoP）
    'TX.VAL.MRCH.CD.WT',
    'SL.SRV.EMPL.ZS', 'SL.IND.EMPL.ZS', 'SL.AGR.EMPL.ZS',   # 就業者の産業別割合（ILO推計）
    'NV.SRV.TOTL.ZS', 'NV.IND.TOTL.ZS', 'NV.AGR.TOTL.ZS',   # GDPの産業別構成
    'NY.GDP.PCAP.CD', 'NY.GDP.MKTP.CD', 'SP.POP.TOTL', 'SL.TLF.TOTL.IN',
    'SP.URB.TOTL.IN.ZS',
]


# 保存する国（問題で使う国と、作問時に比べた国）
KEEP = ('JPN USA GBR DEU FRA ITA ESP IRL ISR FIN SWE NLD CHE EST POL ROU UKR CHN KOR IND PHL MYS IDN THA VNM SGP '
        'BGD PAK LKA SAU ARE QAT KWT OMN EGY MAR TUN NGA ZAF KEN ETH MEX BRA ARG CHL COL PER CRI URY CAN AUS NZL '
        'RUS TUR IRN KAZ MNG DZA WLD HIC UMC LMC LIC').split()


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
    meta = json.loads(get(f'{WB}/country?format=json&per_page=400'))[1]
    real = {c['id']: c['name'] for c in meta if c['region']['id'] != 'NA'}
    for agg in ('WLD', 'HIC', 'LMC', 'UMC', 'LIC'):
        real[agg] = agg
    keep = set(KEEP)
    real = {c: n for c, n in real.items() if c in keep}
    old = json.load(open(OUT)) if os.path.exists(OUT) else {}
    data, upd = {}, {}
    for ind in IND:
        j = json.loads(get(f'{WB}/country/all/indicator/{ind}?format=json&date=1995:2024&per_page=20000'))
        n = 0
        if len(j) < 2:
            print(ind, 'not available'); continue
        for r in j[1] or []:
            c = r['countryiso3code']
            if c in real and r['value'] is not None:
                data.setdefault(c, {}).setdefault(ind, {})[r['date']] = r['value']
                n += 1
        upd[ind] = j[0].get('lastupdated')
        print(ind, n, j[0].get('lastupdated'))
    old.update({'wb_source': 'World Bank, World Development Indicators (api.worldbank.org/v2)',
                'wb_retrieved': datetime.date.today().isoformat(), 'wb_lastupdated': upd,
                'names': {c: real[c] for c in data}, 'wb': data})
    with open(OUT, 'w') as f:
        json.dump(old, f, ensure_ascii=False)
    print('wrote', OUT, os.path.getsize(OUT) // 1024, 'KB')


if __name__ == '__main__':
    main()
