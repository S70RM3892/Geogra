"""通し演習12 第1問（交通・通信と国際的な結びつき）のデータを取得して保存する。
- World Bank, World Development Indicators（API）: 航空旅客数・航空貨物、コンテナ取扱量、
  定期船の接続度、インターネット利用率、携帯電話・固定電話・固定ブロードバンド契約数、
  鉄道、人口、面積、GDP、商品貿易額 など
出力: tools/data/m12_q1_connect.json （{国ISO3: {指標: {年: 値}}}, 国名, 地域, 取得日）
"""
import os, json, time, datetime, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'data', 'm12_q1_connect.json')
WB = 'https://api.worldbank.org/v2'
IND = [
    'IS.AIR.PSGR',         # 航空旅客数（その国に登録された航空会社が運んだ旅客、国内線・国際線）
    'IS.AIR.DPRT',         # 航空会社の出発便数
    'IS.AIR.GOOD.MT.K1',   # 航空貨物（百万トンキロ）
    'IS.SHP.GOOD.TU',      # コンテナ取扱量（TEU）
    'IS.SHP.GCNW.XQ',      # 定期船の接続度指数
    'IS.RRS.PASG.KM',      # 鉄道旅客（百万人キロ）
    'IS.RRS.GOOD.MT.K6',   # 鉄道貨物（百万トンキロ）
    'IS.RRS.TOTL.KM',      # 鉄道路線長
    'IT.NET.USER.ZS',      # インターネット利用者の割合
    'IT.CEL.SETS.P2',      # 携帯電話契約数（100人当たり）
    'IT.CEL.SETS',         # 携帯電話契約数（件数。問3の表3）
    'IT.MLT.MAIN.P2',      # 固定電話契約数（100人当たり）
    'IT.NET.BBND.P2',      # 固定ブロードバンド契約数（100人当たり）
    'IT.NET.SECR.P6',      # セキュアサーバー数（100万人当たり）
    'BX.GSR.CCIS.ZS',      # ICTサービス輸出（サービス輸出に占める%）
    'BX.GSR.CCIS.CD',      # ICTサービス輸出額
    'SP.POP.TOTL', 'AG.LND.TOTL.K2', 'EN.POP.DNST', 'SP.URB.TOTL.IN.ZS',
    'NY.GDP.MKTP.CD', 'NY.GDP.PCAP.CD', 'NY.GNP.PCAP.CD',
    'TX.VAL.MRCH.CD.WT', 'TM.VAL.MRCH.CD.WT', 'NE.TRD.GNFS.ZS',
    'ST.INT.ARVL',
]


def get(url):
    for i in range(5):
        try:
            with urllib.request.urlopen(url, timeout=180) as r:
                return r.read()
        except Exception:  # noqa
            if i == 4:
                raise
            time.sleep(4)


def main():
    meta = json.loads(get(f'{WB}/country?format=json&per_page=400'))[1]
    real = {c['id']: c['name'] for c in meta if c['region']['id'] != 'NA'}
    region = {c['id']: c['region']['value'] for c in meta if c['region']['id'] != 'NA'}
    real['WLD'] = 'World'
    data = {}
    for ind in IND:
        j = json.loads(get(f'{WB}/country/all/indicator/{ind}?format=json&date=1995:2024&per_page=20000'))
        n = 0
        for r in j[1] or []:
            c = r['countryiso3code']
            if c in real and r['value'] is not None:
                data.setdefault(c, {}).setdefault(ind, {})[r['date']] = r['value']
                n += 1
        print(ind, n, j[0].get('lastupdated'))
    out = {'source': 'World Bank, World Development Indicators (api.worldbank.org/v2)',
           'retrieved': datetime.date.today().isoformat(),
           'names': real, 'regions': region, 'data': data}
    with open(OUT, 'w') as f:
        json.dump(out, f, ensure_ascii=False)
    print('wrote', OUT, os.path.getsize(OUT) // 1024, 'KB')


if __name__ == '__main__':
    main()
