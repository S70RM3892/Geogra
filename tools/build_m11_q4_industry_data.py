"""通し演習11 第4問（工業の立地と国際分業）のデータを取得して保存する。
- World Bank, World Development Indicators（API）: 製造業付加価値、ハイテク製品輸出、
  工業製品・ICT財の輸出入の割合、商品輸出入額、GDP など
出力: tools/data/m11_q4_industry.json （{国ISO3: {指標: {年: 値}}}, 国名, 取得日）
"""
import os, json, time, datetime, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'data', 'm11_q4_industry.json')
WB = 'https://api.worldbank.org/v2'
IND = [
    'NV.IND.MANF.ZS',      # 製造業付加価値（GDP比, %）
    'NV.IND.MANF.CD',      # 製造業付加価値（名目ドル）
    'NV.IND.MANF.KD',      # 製造業付加価値（2015年価格ドル）
    'TX.VAL.TECH.MF.ZS',   # ハイテク製品輸出（工業製品輸出に占める%）
    'TX.VAL.TECH.CD',      # ハイテク製品輸出額（名目ドル）
    'TX.VAL.MANF.ZS.UN',   # 工業製品輸出（商品輸出に占める%）
    'TM.VAL.MANF.ZS.UN',   # 工業製品輸入（商品輸入に占める%）
    'TX.VAL.MRCH.CD.WT',   # 商品輸出額
    'TM.VAL.MRCH.CD.WT',   # 商品輸入額
    'TX.VAL.ICTG.ZS.UN',   # ICT財輸出（商品輸出に占める%）
    'TM.VAL.ICTG.ZS.UN',   # ICT財輸入（商品輸入に占める%）
    'TX.VAL.FUEL.ZS.UN', 'TX.VAL.MMTL.ZS.UN', 'TX.VAL.FOOD.ZS.UN', 'TX.VAL.AGRI.ZS.UN',
    'NV.MNF.TECH.ZS.UN',   # 中・高技術製造業の付加価値（製造業付加価値に占める%）
    'NV.MNF.TXTL.ZS.UN',   # 繊維・衣類（製造業付加価値に占める%）
    'NV.MNF.MTRN.ZS.UN',   # 機械・輸送機械
    'NV.MNF.FBTO.ZS.UN',   # 食品・飲料・たばこ
    'NV.MNF.CHEM.ZS.UN',   # 化学
    'SL.IND.EMPL.ZS', 'NY.GDP.MKTP.CD',
    'NY.GDP.MKTP.KD',      # GDP（2015年価格ドル）: 問3の実質GDPの指数（2026-11-30 追加） 'NY.GDP.PCAP.CD', 'SP.POP.TOTL',
    'BX.KLT.DINV.WD.GD.ZS', 'GB.XPD.RSDV.GD.ZS', 'SL.EMP.TOTL.SP.ZS',
]


# 保存する国（問題で使う国と、作問時に比べた国）
KEEP = ('JPN CHN KOR USA DEU GBR FRA ITA ESP NLD BEL CHE IRL POL CZE HUN SVK ROU '
        'IND IDN VNM THA MYS PHL SGP KHM BGD LKA PAK MEX BRA ARG CAN AUS NZL CHL PER '
        'TUR ISR ZAF MAR EGY ETH NGA RUS NOR SAU CRI WLD').split()


def get(url):
    for i in range(5):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                return r.read()
        except Exception:  # noqa
            if i == 4:
                raise
            time.sleep(4)


def main(add_only=False):
    """add_only=True のときは、保存済みのJSONにない指標だけを取得して追記する（既存の値は取り直さない）。"""
    meta = json.loads(get(f'{WB}/country?format=json&per_page=400'))[1]
    real = {c['id']: c['name'] for c in meta if c['region']['id'] != 'NA'}
    real['WLD'] = 'World'
    data, old = {}, None
    if add_only and os.path.exists(OUT):
        old = json.load(open(OUT))
        data = old['data']
    have = {k for v in data.values() for k in v}
    for ind in IND:
        if add_only and ind in have:
            continue
        j = json.loads(get(f'{WB}/country/all/indicator/{ind}?format=json&date=1995:2024&per_page=20000'))
        n = 0
        for r in j[1] or []:
            c = r['countryiso3code']
            if c in real and c in KEEP and r['value'] is not None:
                data.setdefault(c, {}).setdefault(ind, {})[r['date']] = r['value']
                n += 1
        print(ind, n, j[0].get('lastupdated'))
    out = {'source': 'World Bank, World Development Indicators (api.worldbank.org/v2)',
           'retrieved': old['retrieved'] if old else datetime.date.today().isoformat(),
           'names': {c: real[c] for c in KEEP}, 'data': data}
    if old:
        out['added'] = {**old.get('added', {}), datetime.date.today().isoformat(): [i for i in IND if i not in have]}
    with open(OUT, 'w') as f:
        json.dump(out, f, ensure_ascii=False)
    print('wrote', OUT, os.path.getsize(OUT) // 1024, 'KB')


if __name__ == '__main__':
    import sys
    main(add_only='--add' in sys.argv)
