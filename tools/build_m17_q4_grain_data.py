"""通し演習17 第4問（穀物の生産と貿易）のデータ → tools/data/m17_q4_grain.json
- 三大穀物の国別生産量（2022年、FAOSTAT）: 英語版Wikipedia（2026年12月16日閲覧）
  https://en.wikipedia.org/wiki/List_of_countries_by_wheat_production
  https://en.wikipedia.org/wiki/List_of_countries_by_rice_production
  https://en.wikipedia.org/wiki/List_of_countries_by_corn_production
- 小麦の生産量（2024年、FAOSTAT）と輸出量・輸入量（2024年）: https://en.wikipedia.org/wiki/Wheat
- 人口（2024年）: World Bank WDI SP.POP.TOTL（元リポジトリ geogra tools/data/m12_q1_connect.json, 2026-12-01取得）
- 穀物の単収・収穫面積（2020〜2022年）: WDI AG.YLD.CREL.KG / AG.LND.CREL.HA（元リポジトリ m12_q6_china_wb.json, 2026-12-01取得）
- 輸出の品目構成: WDI TX.VAL.MRCH.CD.WT / TX.VAL.FOOD.ZS.UN / TX.VAL.MANF.ZS.UN（元リポジトリ m10_q4_agrifood.json, 2026-11-30取得）
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data') + '/'
out = {
    'prod2022_mt': {  # 百万t
        'wheat': {'world': 808.4, 'top': [('中国', 137.7), ('インド', 107.7), ('ロシア', 104.2)]},
        'rice': {'world': 776.461457, 'top': [('インド', 265.098885), ('中国', 255.245235), ('バングラデシュ', 57.189193)]},
        'maize': {'world': 1163.5, 'top': [('アメリカ', 348.8), ('中国', 277.2), ('ブラジル', 109.4)]},
    },
    'wheat2024': {'prod_mt': {'CHN': 140.1, 'IND': 113.3, 'RUS': 82.5, 'USA': 53.7, 'CAN': 35.9, 'AUS': 34.1, 'PAK': 31.8, 'WLD': 798.5},
                  'export_mt': {'RUS': 32.7, 'CAN': 25.5, 'USA': 21.8, 'UKR': 20.7},
                  'import_mt': {'EGY': 13.1, 'IDN': 12.1, 'CHN': 11.0}},
    'facts': {'rice_traded': 'Only some 8% of rice is traded internationally.（en.wikipedia.org/wiki/Rice）',
              'china_rice': 'China, an exporter of rice in the early 2000s, had become the world\'s largest importer of rice by 2013.（同）',
              'india_rice': 'by 2012, India was the largest exporter of rice, with Thailand and Vietnam the other largest exporters.（同）',
              'us_maize_feed': 'In the United States, feed is around 40% of total domestic maize use（en.wikipedia.org/wiki/Maize）',
              'maize_ethanol': 'Maize is used as a feedstock for the production of ethanol fuel.（同）'},
}
pop = json.load(open(SRC + 'm12_q1_connect.json'))['data']
out['pop2024'] = {c: pop[c]['SP.POP.TOTL']['2024'] for c in ('CAN', 'RUS', 'USA')}
wb = json.load(open(SRC + 'm12_q6_china_wb.json'))['data']
out['cereal'] = {c: {'yld': {y: wb[c]['AG.YLD.CREL.KG'][y] for y in ('2020', '2021', '2022')},
                     'area': {y: wb[c]['AG.LND.CREL.HA'][y] for y in ('2020', '2021', '2022')}}
                 for c in ('USA', 'IND', 'KAZ', 'JPN', 'CHN', 'RUS', 'BRA')}
af = json.load(open(SRC + 'm10_q4_agrifood.json'))['q5']
out['exports'] = {c: {k: {y: af[c][k][y] for y in ('2005', '2013', '2021')} for k in ('TX.VAL.MRCH.CD.WT', 'TX.VAL.FOOD.ZS.UN', 'TX.VAL.MANF.ZS.UN')} for c in ('UKR', 'ARG')}
json.dump(out, open(os.path.join(HERE, 'data', 'm17_q4_grain.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('ok')
