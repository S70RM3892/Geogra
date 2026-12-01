"""通し演習12 第6問（中国の地誌）の World Bank データを取得して保存する。
- World Bank, World Development Indicators（API）
出力: tools/data/m12_q6_china_wb.json （{"data": {国ISO3: {指標: {年: 値}}}, 取得日, WDI更新日}）
気候（NOAA GHCN-Daily）は build_m12_q6_china_ghcn.py、標高（AWS Terrain Tiles）と省の境界は build_m12_q6_china_dem.py で別に作る。
"""
import os, json, time, datetime, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'data', 'm12_q6_china_wb.json')
WB = 'https://api.worldbank.org/v2'
CTY = ['CHN', 'JPN', 'KOR', 'IND', 'IDN', 'VNM', 'MNG', 'USA', 'BRA', 'RUS', 'KAZ', 'WLD', 'MYS', 'THA', 'PHL', 'BGD', 'PAK', 'NGA', 'MEX', 'TUR']
IND = [
    'SP.POP.TOTL', 'SP.URB.TOTL.IN.ZS', 'SP.POP.65UP.TO.ZS', 'SP.DYN.TFRT.IN', 'SP.POP.1564.TO.ZS', 'SP.POP.0014.TO.ZS',
    'AG.LND.ARBL.ZS', 'AG.LND.ARBL.HA.PC', 'AG.LND.IRIG.AG.ZS', 'AG.YLD.CREL.KG', 'AG.PRD.CREL.MT', 'AG.LND.CREL.HA',
    'AG.CON.FERT.ZS', 'AG.PRD.LVSK.XD', 'AG.PRD.FOOD.XD', 'AG.PRD.CROP.XD', 'AG.LND.AGRI.ZS', 'AG.LND.FRST.ZS',
    'NV.AGR.TOTL.ZS', 'NV.IND.MANF.ZS', 'NV.IND.TOTL.ZS', 'NV.SRV.TOTL.ZS', 'NV.IND.MANF.CD',
    'SL.AGR.EMPL.ZS', 'SL.IND.EMPL.ZS', 'SL.SRV.EMPL.ZS',
    'TX.VAL.MANF.ZS.UN', 'TX.VAL.FOOD.ZS.UN', 'TM.VAL.FOOD.ZS.UN', 'TX.VAL.TECH.MF.ZS', 'TX.VAL.MRCH.CD.WT', 'TM.VAL.MRCH.CD.WT',
    'BX.KLT.DINV.WD.GD.ZS', 'BX.KLT.DINV.CD.WD', 'NE.EXP.GNFS.ZS',
    'NY.GDP.PCAP.CD', 'NY.GDP.MKTP.CD', 'NY.GDP.PCAP.PP.CD', 'NY.GDP.PCAP.KD',
    'SI.POV.GINI', 'SI.POV.DDAY', 'ER.H2O.INTR.PC', 'ER.H2O.FWTL.ZS', 'ER.H2O.FWAG.ZS', 'EG.ELC.COAL.ZS', 'EG.ELC.HYRO.ZS',
    'EN.POP.DNST', 'AG.LND.TOTL.K2',
]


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
    for ind in IND:
        j = json.loads(get(f'{WB}/country/{cs}/indicator/{ind}?format=json&date=1960:2025&per_page=20000'))
        if len(j) < 2:
            print(ind, 'not available', str(j)[:120]); continue
        n = 0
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
