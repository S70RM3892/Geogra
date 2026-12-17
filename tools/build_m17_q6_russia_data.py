"""通し演習17 第6問（ロシア）のデータ → tools/data/m17_q6_russia.json
- 気象庁「世界の地点別平年値」（1991〜2020年）https://www.data.jma.go.jp/cpd/monitor/nrmlist/NrmMonth.php?stn=<WMO番号>
  ムルマンスク22113、モスクワ27612、ヤクーツク24959、ウラジオストク31960（2026年12月16日取得。値はページから写した）
- オビ川サレハルド（Salekhard）の月流量: RivDIS v1.1（元リポジトリ geogra tools/data/m12_q3_rivers.json、観測所835）の1951〜1979年平均
- 人口ピラミッド（2024年）: World Bank WDI SP.POP.xxxx.MA.5Y / FE.5Y（元リポジトリ m11_q5_aging.json、2026-11-30取得、lastupdated 2026-11-11）
- 輸出品目構成: WDI TX.VAL.FUEL/MANF/FOOD/MMTL.ZS.UN（元リポジトリ m11_q4_industry.json、2026-11-30取得）
- 時間帯: https://en.wikipedia.org/wiki/Time_in_Russia（モスクワ UTC+3、ヤクーツク UTC+9、ウラジオストク UTC+10、2014年10月26日以降夏時間なし。2026-12-16閲覧）
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data') + '/'
out = {'normals': {
    'ムルマンスク': {'wmo': 22113, 'lat': 68.96, 'lon': 33.04, 'temp': [-9.6, -9.3, -5.0, -0.3, 4.6, 9.4, 13.2, 11.6, 7.6, 1.6, -4.0, -6.8],
                'prec': [33.7, 24.2, 28.1, 26.8, 37.2, 55.3, 66.1, 65.3, 53.5, 55.1, 34.9, 36.3]},
    'モスクワ': {'wmo': 27612, 'lat': 55.83, 'lon': 37.62, 'temp': [-6.2, -5.9, -0.7, 6.9, 13.6, 17.3, 19.7, 17.6, 11.9, 5.8, -0.5, -4.4],
             'prec': [53.2, 44.0, 39.0, 36.6, 61.2, 77.4, 83.8, 78.3, 66.1, 70.1, 51.9, 51.4]},
    'ヤクーツク': {'wmo': 24959, 'lat': 62.02, 'lon': 129.72, 'temp': [-36.8, -32.9, -19.2, -3.8, 8.0, 17.1, 19.8, 15.6, 6.4, -6.9, -25.9, -36.9],
              'prec': [9.4, 8.7, 6.5, 7.9, 20.4, 29.2, 41.4, 36.7, 29.6, 18.6, 16.9, 8.7]},
    'ウラジオストク': {'wmo': 31960, 'lat': 43.12, 'lon': 131.92, 'temp': [-11.9, -8.1, -1.5, 5.3, 10.0, 13.8, 18.1, 20.0, 16.3, 9.3, -0.7, -9.2],
                'prec': [11.4, 16.0, 24.4, 43.0, 97.2, 101.5, 157.8, 176.0, 103.3, 67.4, 35.9, 22.0]}},
    'utc': {'モスクワ': 3, 'ヤクーツク': 9, 'ウラジオストク': 10}}
r = json.load(open(SRC + 'm12_q3_rivers.json'))['rivdis']['835']
m = [[v for k, v in r['data'].items() if 1951 <= int(k[:4]) <= 1979 and int(k[5:]) == mo and v is not None and v >= 0] for mo in range(1, 13)]
assert all(len(x) == 29 for x in m)
out['ob'] = {'station': 'Salekhard', 'lat': 66.57, 'lon': 66.53, 'area_km2': 2430000, 'period': '1951-1979', 'monthly_m3s': [round(sum(x) / len(x)) for x in m]}
a = json.load(open(SRC + 'm11_q5_aging.json'))['data']
G = ['0004', '0509', '1014', '1519', '2024', '2529', '3034', '3539', '4044', '4549', '5054', '5559', '6064', '6569', '7074', '7579', '80UP']
out['pyramid2024'] = {c: {'male': [a[c][f'SP.POP.{g}.MA.5Y']['2024'] for g in G], 'female': [a[c][f'SP.POP.{g}.FE.5Y']['2024'] for g in G]} for c in ('RUS', 'JPN', 'CHN')}
ind = json.load(open(SRC + 'm11_q4_industry.json'))['data']['RUS']
out['exports'] = {k: {y: ind[k][y] for y in ('2000', '2010', '2021')} for k in ('TX.VAL.FUEL.ZS.UN', 'TX.VAL.MANF.ZS.UN', 'TX.VAL.FOOD.ZS.UN', 'TX.VAL.MMTL.ZS.UN', 'TX.VAL.AGRI.ZS.UN')}
json.dump(out, open(os.path.join(HERE, 'data', 'm17_q6_russia.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print(out['ob'], out['exports'])
