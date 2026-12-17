"""通し演習17 第5問（首位都市）のデータ → tools/data/m17_q5_primate.json
- World Bank WDI: EN.URB.LCTY.UR.ZS（最大都市の人口が都市人口に占める割合）, EN.URB.LCTY, SP.URB.TOTL.IN.ZS
  元リポジトリ geogra: tools/data/m13_q6_southasia_wb.json（2026-12-01取得, 2024年値）,
  m11_q6_asean_wb.json（2026-11-30取得, lastupdated 2026-11-11, 1960〜2025年）, m10_q6_westafrica_wb.json（2026-11-30取得, 2024年値）
- 首都移転の年: 英語版Wikipedia Brasília / Abuja / Planned capital（2026-12-16閲覧）
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data') + '/'
sa = json.load(open(SRC + 'm13_q6_southasia_wb.json'))['data']
asean = json.load(open(SRC + 'm11_q6_asean_wb.json'))['data']
wa = json.load(open(SRC + 'm10_q6_westafrica_wb.json'))
out = {'asia2024': {}, 'series': {}, 'westafrica2024': {}}
for c in ('JPN', 'THA', 'BGD', 'CHN', 'IND', 'USA', 'GBR', 'PHL', 'VNM', 'IDN', 'PAK'):
    out['asia2024'][c] = {k: sa[c][k]['2024'] for k in ('SP.URB.TOTL.IN.ZS', 'EN.URB.LCTY.UR.ZS', 'EN.URB.LCTY')}
for c in ('KOR', 'BGD'):
    out['series'][c] = {y: v for y, v in asean[c]['EN.URB.LCTY.UR.ZS'].items() if v is not None}
for c in ('NGA', 'BFA', 'CIV'):
    out['westafrica2024'][c] = {k: wa[k][c]['2024'] for k in ('SP.URB.TOTL.IN.ZS', 'EN.URB.LCTY.UR.ZS', 'EN.URB.LCTY', 'SP.POP.TOTL')}
out['capitals'] = {'BRA': 'Brasília officially inaugurated 21 April 1960, replacing Rio de Janeiro; third-largest city',
                   'NGA': 'Abuja replaced Lagos (the most populous city in Nigeria) as the capital on 12 December 1991; site deemed neutral',
                   'KAZ': 'Astana restructured to become the planned capital city of Kazakhstan in 1997'}
json.dump(out, open(os.path.join(HERE, 'data', 'm17_q5_primate.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print(json.dumps(out, ensure_ascii=False)[:1500])
