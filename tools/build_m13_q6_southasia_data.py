"""通し演習13 第6問（南アジアの地誌）の World Bank 指標を取得して保存する。
- World Bank, World Development Indicators（API）
出力: tools/data/m13_q6_southasia_wb.json （{国ISO3: {指標: {年: 値}}}, 国名, 取得日）
"""
import os, json, time, datetime, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'data', 'm13_q6_southasia_wb.json')
WB = 'https://api.worldbank.org/v2'
C = 'IND;PAK;BGD;NPL;LKA;BTN;MDV;AFG;JPN;CHN;IDN;PHL;VNM;THA;USA;GBR;WLD;SAS'
IND = [
    # 人口と都市
    'SP.POP.TOTL', 'SP.URB.TOTL.IN.ZS', 'SP.URB.TOTL', 'SP.URB.GROW', 'SP.POP.GROW', 'SP.DYN.TFRT.IN',
    'SP.POP.0014.TO.ZS', 'SP.POP.1564.TO.ZS', 'SP.POP.65UP.TO.ZS', 'SP.DYN.LE00.IN', 'SP.DYN.CBRT.IN', 'SP.DYN.CDRT.IN',
    'EN.URB.LCTY', 'EN.URB.LCTY.UR.ZS', 'EN.URB.MCTY.TL.ZS', 'EN.POP.DNST', 'SP.RUR.TOTL',
    # 農業と水
    'AG.LND.PRCP.MM', 'AG.LND.IRIG.AG.ZS', 'AG.LND.ARBL.ZS', 'AG.LND.AGRI.ZS', 'AG.LND.CROP.ZS', 'AG.LND.TOTL.K2',
    'AG.YLD.CREL.KG', 'AG.PRD.CREL.MT', 'AG.LND.CREL.HA', 'AG.CON.FERT.ZS', 'NV.AGR.TOTL.ZS', 'SL.AGR.EMPL.ZS',
    'SL.AGR.EMPL.FE.ZS', 'SL.AGR.EMPL.MA.ZS', 'ER.H2O.FWAG.ZS', 'ER.H2O.FWTL.ZS', 'ER.H2O.INTR.PC', 'ER.H2O.FWST.ZS',
    'AG.PRD.FOOD.XD', 'AG.PRD.CROP.XD', 'AG.PRD.LVSK.XD', 'AG.LND.FRST.ZS',
    # 産業・ICT・サービス
    'BX.GSR.CCIS.ZS', 'BX.GSR.CCIS.CD', 'BX.GSR.NFSV.CD', 'BX.GSR.TRVL.ZS', 'BX.GSR.TRAN.ZS', 'BX.GSR.INSF.ZS',
    'TX.VAL.MRCH.CD.WT', 'TX.VAL.MANF.ZS.UN', 'TX.VAL.ICTG.ZS.UN', 'TX.VAL.FOOD.ZS.UN', 'TX.VAL.AGRI.ZS.UN',
    'IT.NET.USER.ZS', 'IT.CEL.SETS.P2', 'IT.NET.BBND.P2', 'NV.SRV.TOTL.ZS', 'NV.IND.TOTL.ZS', 'NV.IND.MANF.ZS',
    'SL.SRV.EMPL.ZS', 'SL.IND.EMPL.ZS', 'SE.TER.ENRR', 'NY.GDP.PCAP.CD', 'NY.GDP.MKTP.CD', 'NY.GDP.MKTP.KD.ZG',
    'BX.KLT.DINV.CD.WD', 'ST.INT.ARVL', 'ST.INT.RCPT.CD', 'EG.ELC.ACCS.ZS', 'EG.ELC.ACCS.RU.ZS', 'EG.ELC.ACCS.UR.ZS',
    'SL.TLF.CACT.FE.ZS', 'SL.TLF.CACT.MA.ZS', 'SE.ADT.LITR.ZS', 'SE.ADT.LITR.FE.ZS',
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
    data, names, upd = {}, {}, {}
    for ind in IND:
        j = json.loads(get(f'{WB}/country/{C}/indicator/{ind}?format=json&date=1960:2024&per_page=20000'))
        n = 0
        if len(j) < 2 or not j[1]:
            print('NO DATA', ind, j[0] if j else '')
            continue
        upd[ind] = j[0].get('lastupdated')
        for r in j[1]:
            c = r['countryiso3code'] or r['country']['id']
            names[c] = r['country']['value']
            if r['value'] is not None:
                data.setdefault(c, {}).setdefault(ind, {})[r['date']] = r['value']
                n += 1
        print(ind, n, upd[ind])
    out = {'source': 'World Bank, World Development Indicators (api.worldbank.org/v2)',
           'retrieved': datetime.date.today().isoformat(), 'lastupdated': upd, 'names': names, 'data': data}
    with open(OUT, 'w') as f:
        json.dump(out, f, ensure_ascii=False)
    print('wrote', OUT, os.path.getsize(OUT) // 1024, 'KB')


if __name__ == '__main__':
    main()
