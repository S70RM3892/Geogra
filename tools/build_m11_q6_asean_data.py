"""通し演習11 第6問（東南アジア・ASEANの地誌）の World Bank データを取得して保存する。
- World Bank, World Development Indicators（API）
出力: tools/data/m11_q6_asean_wb.json （{"data": {国ISO3: {指標: {年: 値}}}, 取得日, WDI更新日}）
標高データ（AWS Terrain Tiles）は build_m11_q6_asean_dem.py で別に作る。
"""
import os, json, time, datetime, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'data', 'm11_q6_asean_wb.json')
WB = 'https://api.worldbank.org/v2'
CTY = ['IDN', 'MYS', 'PHL', 'SGP', 'THA', 'VNM', 'MMR', 'KHM', 'LAO', 'BRN', 'TLS', 'JPN', 'CHN', 'KOR', 'IND', 'BGD',
       'WLD', 'EAP', 'EAS']
IND = [
    'SP.POP.TOTL', 'SP.URB.TOTL.IN.ZS', 'SP.URB.TOTL', 'EN.URB.LCTY', 'EN.URB.LCTY.UR.ZS', 'EN.URB.MCTY.TL.ZS',
    'EN.POP.DNST', 'AG.LND.TOTL.K2', 'AG.LND.EL5M.ZS', 'EN.POP.EL5M.ZS', 'AG.LND.EL5M.RU.ZS', 'EN.POP.EL5M.UR.ZS',
    'EN.POP.EL5M.RU.ZS', 'AG.LND.EL5M.UR.ZS',
    'AG.LND.ARBL.ZS', 'AG.LND.ARBL.HA.PC', 'AG.LND.AGRI.ZS', 'AG.LND.CROP.ZS', 'AG.LND.IRIG.AG.ZS',
    'AG.YLD.CREL.KG', 'AG.PRD.CREL.MT', 'AG.LND.CREL.HA', 'AG.CON.FERT.ZS', 'AG.PRD.LVSK.XD', 'AG.PRD.FOOD.XD',
    'AG.PRD.CROP.XD',
    'NV.AGR.TOTL.ZS', 'NV.IND.MANF.ZS', 'NV.IND.TOTL.ZS', 'NV.SRV.TOTL.ZS', 'NV.IND.MANF.CD', 'NV.AGR.TOTL.CD',
    'SL.AGR.EMPL.ZS', 'SL.IND.EMPL.ZS', 'SL.SRV.EMPL.ZS', 'SL.TLF.TOTL.IN',
    'SL.AGR.EMPL.FE.ZS', 'SL.IND.EMPL.FE.ZS',
    'TX.VAL.MANF.ZS.UN', 'TX.VAL.AGRI.ZS.UN', 'TX.VAL.FOOD.ZS.UN', 'TX.VAL.FUEL.ZS.UN', 'TX.VAL.MMTL.ZS.UN',
    'TX.VAL.TECH.MF.ZS', 'TX.VAL.TECH.CD', 'TX.VAL.MRCH.CD.WT', 'TM.VAL.MRCH.CD.WT',
    'TX.VAL.MRCH.R1.ZS', 'TX.VAL.MRCH.HI.ZS', 'TX.VAL.MRCH.WL.CD', 'TM.VAL.MRCH.R1.ZS', 'TM.VAL.MRCH.HI.ZS',
    'TX.VAL.MRCH.XD.WD', 'TX.QTY.MRCH.XD.WD',
    'BX.KLT.DINV.WD.GD.ZS', 'BX.KLT.DINV.CD.WD', 'NE.EXP.GNFS.ZS', 'NE.TRD.GNFS.ZS',
    'NY.GDP.PCAP.CD', 'NY.GDP.MKTP.CD', 'NY.GDP.PCAP.PP.CD', 'NY.GNP.PCAP.CD',
    'EG.ELC.ACCS.ZS', 'EG.ELC.ACCS.RU.ZS', 'EG.USE.PCAP.KG.OE', 'EG.ELC.HYRO.ZS', 'EG.ELC.COAL.ZS',
    'IT.NET.USER.ZS', 'IT.CEL.SETS.P2',
    'SP.RUR.TOTL.ZS', 'SP.POP.GROW', 'SP.URB.GROW', 'SP.RUR.TOTL.ZG',
    'SI.POV.GINI', 'SI.POV.DDAY', 'SH.STA.ODFC.ZS', 'EN.POP.SLUM.UR.ZS',
    'ER.H2O.FWAG.ZS', 'ER.H2O.INTR.PC', 'SH.ALC.PCAP.LI',
    'SL.UEM.TOTL.ZS',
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


def main(only=None):
    # only: 指標コードのリスト。指定すると、その指標だけを取得して既存のファイルに追加する（他の値は変えない）
    data, upd = {}, {}
    if only:
        with open(OUT) as f:
            old = json.load(f)
        data, upd = old['data'], old['lastupdated']
    cs = ';'.join(CTY)
    for ind in (only or dict.fromkeys(IND)):
        j = json.loads(get(f'{WB}/country/{cs}/indicator/{ind}?format=json&date=1960:2025&per_page=20000'))
        n = 0
        if len(j) < 2:
            print(ind, 'not available', str(j)[:120]); continue
        for r in j[1] or []:
            c = r['countryiso3code'] or r['country']['id']
            if r['value'] is not None:
                data.setdefault(c, {}).setdefault(ind, {})[r['date']] = r['value']
                n += 1
        upd[ind] = j[0].get('lastupdated')
        print(ind, n, upd[ind])
    out = {'source': 'World Bank, World Development Indicators (api.worldbank.org/v2)',
           'retrieved': datetime.date.today().isoformat(), 'lastupdated': upd, 'data': data}
    if only:
        out['retrieved'] = old['retrieved']
        out['added'] = {**old.get('added', {}), **{i: datetime.date.today().isoformat() for i in only}}
    with open(OUT, 'w') as f:
        json.dump(out, f, ensure_ascii=False)
    print('wrote', OUT, os.path.getsize(OUT) // 1024, 'KB')


if __name__ == '__main__':
    import sys
    main(sys.argv[1:] or None)
