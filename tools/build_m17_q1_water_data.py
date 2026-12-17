"""通し演習17 第1問（水資源）の統計を tools/data/m17_q1_water.json に書き出す。
数値は World Bank WDI API（https://api.worldbank.org/v2/country/<ISO3;...>/indicator/<code>?format=json&date=2021）を
WebFetch で読み、手で書き写したもの（2026-12-16 取得、各指標の lastupdated 2026-11-11）。元の統計は FAO AQUASTAT。
人口と1人当たり水資源量は、元リポジトリ geogra の tools/data/m12_q1_connect.json・m13_q1_globalissues.json
（同じ WDI API から 2026-12-01 に取得）から写した。
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
D = {
    'source': 'World Bank, World Development Indicators (FAO AQUASTAT). https://api.worldbank.org/v2/country/{ISO3}/indicator/{code}?format=json&date=2021',
    'retrieved': '2026-12-16（人口・1人当たり水資源量は 2026-12-01）', 'lastupdated': '2026-11-11',
    # 淡水取水量の部門別割合（%、2021）
    'ER.H2O.FWAG.ZS': {'CHN': 62.14454059, 'EGY': 79.16129032, 'FRA': 10.29637556, 'IND': 90.40735874, 'JPN': 66.66666667, 'USA': 39.65878143},
    'ER.H2O.FWIN.ZS': {'AUS': 19.46308725, 'BGD': 2.146640647, 'CAN': 75.72243136, 'CHN': 17.72609197, 'DEU': 54.2996667, 'EGY': 6.967741936,
                       'ESP': 18.95244659, 'ETH': 0.484447436, 'FRA': 68.12522285, 'IND': 2.23390276, 'IRN': 1.178992497, 'JPN': 16.35220126,
                       'KOR': 16.43157817, 'MEX': 9.545939696, 'NGA': 15.75150301, 'NLD': 73.00445859, 'PAK': 0.763150722, 'SAU': 5.386272699,
                       'USA': 47.19890162, 'UZB': 4.118993135},
    'ER.H2O.FWDM.ZS': {'AUS': 14.3990238, 'BGD': 10.03624198, 'CAN': 13.47708149, 'CHN': 20.12936744, 'DEU': 41.53374175, 'EGY': 13.87096774,
                       'ESP': 15.71330117, 'ETH': 7.679108086, 'FRA': 21.57840156, 'IND': 7.358738502, 'IRN': 6.645230439, 'JPN': 16.98113208,
                       'KOR': 24.63628979, 'MEX': 14.77363693, 'NGA': 40.08016032, 'NLD': 25.94061307, 'PAK': 5.260288907, 'SAU': 13.05016928,
                       'USA': 13.14231696, 'UZB': 5.034324943},
    # 淡水取水量（10億m3、2021）
    'ER.H2O.FWTL.K3': {'AUS': 11.06, 'BGD': 35.87, 'CAN': 36.128, 'CHN': 568.48, 'DEU': 25.792569, 'EGY': 77.5, 'ESP': 29.02, 'ETH': 10.5481,
                       'FRA': 24.4276596, 'IND': 647.5, 'IRN': 92.95, 'JPN': 79.7, 'KOR': 29.197, 'MEX': 89.944, 'NGA': 12.472, 'NLD': 7.9462,
                       'PAK': 184.16, 'SAU': 23.38, 'USA': 444.29, 'UZB': 42.5},
    # 淡水取水量の、国内で生成される再生可能な水資源量に対する割合（%、2021）
    'ER.H2O.FWTL.ZS': {'AUS': 2.2479674796748, 'BGD': 34.1619047619048, 'CAN': 1.26764912280702, 'CHN': 20.2097479469587, 'DEU': 24.1052046728972,
                       'EGY': 7750, 'ESP': 26.0971223021583, 'ETH': 8.64598360655738, 'FRA': 12.2138298, 'IND': 44.7786998616874, 'IRN': 72.3346303501945,
                       'JPN': 18.5348837209302, 'KOR': 45.0223592906708, 'MEX': 21.9911980440098, 'NGA': 5.64343891402715, 'NLD': 72.2381818181818,
                       'PAK': 334.836363636364, 'SAU': 974.166666666667, 'USA': 15.7661462029808, 'UZB': 260.097919216646},
    # 水ストレス度（SDG 6.4.2、%、2021）
    'ER.H2O.FWST.ZS': {'AUS': 4.44712505, 'BGD': 5.723339482, 'CAN': 3.720700309, 'CHN': 41.5185288, 'DEU': 35.35165707, 'EGY': 141.1657559,
                       'ESP': 43.25403923, 'ETH': 32.25718654, 'FRA': 21.38462716, 'IND': 66.49209283, 'IRN': 81.28908129, 'JPN': 36.64367816,
                       'KOR': 85.22183304, 'MEX': 45.01521461, 'NGA': 9.668217054, 'NLD': 16.07566255, 'PAK': 112.9746641, 'SAU': 974.1666667,
                       'USA': 28.15525982, 'UZB': 121.8812733},
    # 人口（人）
    'SP.POP.TOTL': {'2021': {'AUS': 25685412, 'USA': 332100166, 'FRA': 67842811, 'JPN': 125681593, 'EGY': 110957008, 'SAU': 30784383,
                             'PAK': 239477801, 'CHN': 1412360000, 'IND': 1414203896, 'NGA': 218529286},
                    '2002': {'AUS': 19495210, 'USA': 287625193, 'FRA': 61812142, 'JPN': 127445000, 'EGY': 76239137, 'SAU': 17910910,
                             'PAK': 163222549, 'CHN': 1280400000, 'IND': 1097600380, 'NGA': 133471989}},
    # 国内で生成される再生可能な水資源量（1人当たり、m3）
    'ER.H2O.INTR.PC': {'2002': {'CHN': 2196.89159637613, 'IND': 1317.41936896924, 'NGA': 1655.77812734925, 'JPN': 3374.00447251756, 'ETH': 1703.06581301005},
                       '2021': {'CHN': 1991.63102891614, 'IND': 1022.48339443127, 'NGA': 1011.30610018101, 'JPN': 3421.34428547544, 'ETH': 998.865321744181}},
    # 問2（国際河川）の文の裏づけ（Wikipedia の記事、2026-12-16 閲覧）
    'rivers': {
        'GERD': 'Blue Nile, Ethiopia; construction from 2011; inaugurated 9 Sep 2025; Egypt objects (https://en.wikipedia.org/wiki/Grand_Ethiopian_Renaissance_Dam)',
        'Ataturk': 'Euphrates, Turkey; completed 1990; hydropower and irrigation; part of GAP; downstream Syria, Iraq (https://en.wikipedia.org/wiki/Atat%C3%BCrk_Dam)',
        'IWT': '1960, India-Pakistan, World Bank mediation; eastern rivers (Beas, Ravi, Sutlej) to India, western (Indus, Chenab, Jhelum) to Pakistan; India suspended 23 Apr 2025 (https://en.wikipedia.org/wiki/Indus_Waters_Treaty)',
        'MRC': 'members Cambodia, Laos, Thailand, Vietnam (1995); China and Myanmar dialogue partners since 1996 (https://en.wikipedia.org/wiki/Mekong_River_Commission)',
    },
}
json.dump(D, open(os.path.join(HERE, 'data', 'm17_q1_water.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok')
