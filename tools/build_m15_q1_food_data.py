"""通し演習15 第1問（食料問題）のデータを作る。
- World Bank WDI の値は、元リポジトリの tools/data/m12_q6_china_wb.json（2026-11-30 取得）と
  tools/data/m13_q1_globalissues.json（2026-12-01 取得）に保存済みのものを読み出して使う（どちらも api.worldbank.org/v2 から取得したもの）。
- 農林水産省「令和7年度 食料自給率について」(https://www.maff.go.jp/j/zyukyu/zikyu_ritu/attach/pdf/012-20.pdf) の
  畜産物の表（本文に印字された数値）を WebFetch で読み、手で書き写した（2026-12-16 確認）。
"""
import json, os
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data') + '/'
HERE = os.path.dirname(os.path.abspath(__file__))
a = json.load(open(O + 'm12_q6_china_wb.json'))['data']
b = json.load(open(O + 'm13_q1_globalissues.json'))['data']
out = {'source': {
    'wb': 'World Bank, World Development Indicators（api.worldbank.org/v2）。元リポジトリ tools/data/m12_q6_china_wb.json（2026-11-30取得、各指標の最終更新2026-11-11）と m13_q1_globalissues.json（2026-12-01取得）から読み出した値',
    'maff': '農林水産省「令和7年度 食料自給率について」 https://www.maff.go.jp/j/zyukyu/zikyu_ritu/attach/pdf/012-20.pdf （2026-12-16 WebFetch で確認。表「飼料自給率・食料国産率」の本文の数値）'},
    'q1': {}, 'q3': {}, 'q4': {}}
for c in ['IND', 'NGA', 'BRA']:
    d = a[c]
    out['q1'][c] = {k: {y: d[k][y] for y in ('2000', '2022')} for k in ('AG.PRD.CREL.MT', 'AG.LND.CREL.HA', 'SP.POP.TOTL', 'AG.YLD.CREL.KG')}
for c in a:
    if c == 'WLD':
        continue
    f, y = a[c].get('AG.CON.FERT.ZS', {}).get('2021'), a[c].get('AG.YLD.CREL.KG', {}).get('2021')
    if f is not None and y is not None:
        out['q3'][c] = {'fert_2021': f, 'yield_2021': y}
for r in ['SSF', 'SAS', 'EAS', 'LCN', 'MEA', 'WLD']:
    out['q4'][r] = {k: {y: b[r][k][y] for y in ('2005', '2022')} for k in ('SN.ITK.DEFC.ZS', 'SP.POP.TOTL')}
# 農林水産省（令和7年度、カロリーベース）: [食料自給率, 食料国産率] %
out['q2'] = {'畜産物': [17, 66], '牛肉': [13, 50], '豚肉': [5, 49], '鶏肉': [7, 65], '鶏卵': [11, 97], '牛乳・乳製品': [30, 66],
             'total_calorie': 37, 'total_value': 66, 'feed': 24}
json.dump(out, open(os.path.join(HERE, 'data', 'm15_q1_food.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok', sorted(out['q3']))
