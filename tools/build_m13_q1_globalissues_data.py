"""通し演習13 第1問（地球的課題と国際協力）のデータを取得して保存する。
- World Bank, World Development Indicators（API）
  ODA（受取額・1人当たり・対GNI比）、DAC諸国からの二国間援助（純額、援助国別）、
  難民（庇護国別・出身国別）、栄養不足人口の割合、安全な水、人口、GNI など
出力: tools/data/m13_q1_globalissues.json （{ISO3: {指標: {年: 値}}}, 国名, 取得日）
"""
import os, json, time, datetime, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'data', 'm13_q1_globalissues.json')
WB = 'https://api.worldbank.org/v2'
DONORS = 'USA GBR FRA DEU JPN NLD SWE NOR KOR AUS CAN ITA ESP CHE DNK BEL'.split()
IND = [
    'DT.ODA.ODAT.CD',      # 純ODA受取額（名目ドル）
    'DT.ODA.ODAT.PC.ZS',   # 1人当たり純ODA受取額（ドル）
    'DT.ODA.ODAT.GN.ZS',   # 純ODA受取額の対GNI比（%）
    'SM.POP.RHCR.EA',      # UNHCRの保護下にある難民（庇護国別）
    'SM.POP.RHCR.EO',      # UNHCRの保護下にある難民（出身国別）
    'SM.POP.IDPC',         # 国内避難民
    'SM.POP.OPIP.EA',      # 国際的な保護を必要とするその他の人々（庇護国別）
    'SM.POP.ASYS.EA',      # 庇護申請者（庇護国別）
    'SN.ITK.DEFC.ZS',      # 栄養不足人口の割合（%）
    'SN.ITK.SVFI.ZS',      # 深刻な食料不安の割合（%）
    'SH.STA.STNT.ZS',      # 5歳未満の発育阻害の割合（%）
    'SH.H2O.BASW.ZS', 'SH.H2O.BASW.RU.ZS', 'SH.H2O.BASW.UR.ZS',  # 基本的な飲料水
    'SH.H2O.SMDW.ZS', 'SH.H2O.SMDW.RU.ZS', 'SH.H2O.SMDW.UR.ZS',  # 安全に管理された飲料水
    'SH.STA.BASS.ZS',      # 基本的な衛生施設
    'SH.DYN.MORT',         # 5歳未満死亡率
    'SP.POP.TOTL', 'SP.URB.TOTL.IN.ZS', 'NY.GNP.PCAP.CD', 'NY.GNP.MKTP.CD', 'NY.GDP.MKTP.CD',
    'EG.FEC.RNEW.ZS', 'EG.ELC.RNEW.ZS', 'ER.H2O.FWST.ZS', 'ER.H2O.INTR.PC',
    'SI.POV.DDAY',
] + [f'DC.DAC.{d}L.CD' for d in DONORS] + ['DC.DAC.TOTL.CD', 'DC.DAC.CECL.CD']
AGG = 'WLD SSF EAS SAS MEA LCN ECA ECS LMY LIC LMC UMC HIC'.split()
# 保存する国・地域（問題で使うものと、作問時に比べたもの）
KEEP = set(AGG + ('USA GBR FRA DEU JPN NLD SWE NOR KOR AUS CAN ITA ESP CHE DNK BEL '
                  'CHN IDN VNM IND BGD PHL THA MYS PAK LKA MMR KHM LAO NPL AFG '
                  'SYR IRQ JOR TUR LBN IRN EGY YEM UKR POL '
                  'NGA ETH COD KEN UGA TZA MOZ MDG SOM SDN SSD TCD NER MLI BFA CAF HTI').split())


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
    names = {c['id']: c['name'] for c in meta}
    region = {c['id']: c['region']['id'] for c in meta}
    data = {}
    upd = {}
    for ind in IND:
        j = json.loads(get(f'{WB}/country/all/indicator/{ind}?format=json&date=1995:2024&per_page=20000'))
        if len(j) < 2:
            print('NOT FOUND', ind, j)
            continue
        n = 0
        for r in j[1] or []:
            c = r['countryiso3code']
            if c in KEEP and r['value'] is not None:
                data.setdefault(c, {}).setdefault(ind, {})[r['date']] = r['value']
                n += 1
        upd[ind] = j[0].get('lastupdated')
        print(ind, n, upd[ind])
    out = {'source': 'World Bank, World Development Indicators (api.worldbank.org/v2)',
           'retrieved': datetime.date.today().isoformat(), 'lastupdated': upd,
           'names': {c: names.get(c, c) for c in sorted(KEEP)}, 'region': {c: region.get(c) for c in sorted(KEEP)}, 'data': data}
    with open(OUT, 'w') as f:
        json.dump(out, f, ensure_ascii=False)
    print('wrote', OUT, os.path.getsize(OUT) // 1024, 'KB')


if __name__ == '__main__':
    main()
