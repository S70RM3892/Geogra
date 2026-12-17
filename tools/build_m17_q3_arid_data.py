"""通し演習17 第3問（乾燥地形と砂漠化）のデータをまとめる → tools/data/m17_q3_arid.json
- 世界の平年値: 気象庁「世界の地点別平年値」（1991〜2020年）
  https://www.data.jma.go.jp/cpd/monitor/nrmlist/NrmMonth.php?stn=<WMO番号>（2026年12月16日取得。値はページから写した）
- カシュガル: 元リポジトリ geogra tools/data/m12_q6_china_ghcn.json（NOAA GHCN-Daily, 1991-2020, 2026-12-01取得）
- バマコ・トンブクトゥ: 元リポジトリ tools/data/m12_q3_rivers.json の world_normals（気象庁世界平年値, 1991-2020）
- ニジェール川の月流量: 同 m12_q3_rivers.json の rivdis（RivDIS v1.1, Koulikoro=61, Dire=64）。1951〜1979年の各月平均
- ニジェールの WDI: 元リポジトリ tools/data/m10_q6_westafrica_wb.json（World Bank WDI API, 2026-11-30取得）
- ニジェール川の河道: 元リポジトリ tools/data/m10_q6_westafrica_rivers.json（Natural Earth 1:50m）
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data') + '/'

JMA = {  # WMO番号, 月平均気温（℃）, 月降水量（mm）
    'マドリード': (8221, [5.8, 7.1, 10.4, 12.9, 17.0, 22.3, 25.6, 25.2, 20.6, 15.2, 9.6, 6.4],
                  [30.2, 28.8, 34.9, 40.6, 40.2, 19.6, 9.2, 10.0, 25.7, 54.4, 51.2, 36.3]),
    'ウランバートル': (44292, [-21.4, -16.2, -6.1, 3.1, 10.3, 16.3, 19.1, 16.8, 10.2, 1.1, -10.4, -19.0],
                      [1.8, 2.8, 4.0, 9.1, 21.4, 44.9, 79.8, 66.2, 28.3, 9.6, 6.6, 3.2]),
    'リマ': (84628, [22.8, 23.6, 23.1, 21.1, 19.2, 17.9, 17.3, 16.5, 16.7, 17.6, 19.0, 20.8],
            [0.1, 0.5, 0.3, 0.1, 0.1, 0.0, 0.1, 0.1, 0.5, 0.0, 0.1, 0.2]),
    'リヤド': (40438, [14.6, 17.6, 21.6, 27.3, 33.1, 35.9, 36.9, 37.0, 33.7, 28.4, 21.4, 16.5],
              [15.1, 8.1, 24.2, 36.1, 6.5, 0.0, 0.1, 0.4, 0.0, 0.9, 15.1, 20.8]),
    'ニアメ': (61052, [24.6, 27.8, 31.8, 34.7, 34.5, 32.2, 29.5, 28.1, 29.6, 31.3, 29.0, 25.6],
              [0.0, 0.0, 0.5, 11.6, 24.9, 81.2, 141.7, 192.3, 85.8, 18.2, 0.0, 0.0]),
    'テヘラン': (40754, [4.9, 7.2, 11.9, 17.6, 23.2, 28.8, 31.3, 30.3, 26.4, 19.8, 11.8, 6.7],
                [29.7, 29.2, 31.4, 49.4, 15.9, 2.4, 2.5, 0.6, 1.2, 13.8, 32.9, 34.8]),
}
out = {'normals': {}, 'sources': {
    'jma': 'https://www.data.jma.go.jp/cpd/monitor/nrmlist/NrmMonth.php?stn=<WMO番号> （1991-2020, 2026-12-16取得）',
    'ghcn': 'NOAA GHCN-Daily CHM00051709（元リポジトリ m12_q6_china_ghcn.json, 2026-12-01取得）',
    'rivdis': 'RivDIS v1.1 (Vorosmarty et al. 1998, doi:10.3334/ORNLDAAC/199)（元リポジトリ m12_q3_rivers.json）',
    'wdi': 'World Bank WDI API（元リポジトリ m10_q6_westafrica_wb.json, 2026-11-30取得）'}}
for k, (wmo, t, p) in JMA.items():
    out['normals'][k] = {'wmo': wmo, 'temp': t, 'prec': p, 'src': 'jma'}
g = json.load(open(SRC + 'm12_q6_china_ghcn.json'))['stations']['カシュガル']
out['normals']['カシュガル'] = {'station': g['station'], 'temp': g['TAVG'], 'prec': g['PRCP'], 'src': 'ghcn'}
r = json.load(open(SRC + 'm12_q3_rivers.json'))
for k in ('バマコ', 'トンブクトゥ'):
    v = r['world_normals'][k]
    out['normals'][k] = {'wmo': v['wmo'], 'temp': [m['temp_c'] for m in v['months']], 'prec': [m['prcp_mm'] for m in v['months']], 'src': 'jma'}
out['flow'] = {}
for sid in ('61', '64'):
    d = r['rivdis'][sid]
    m = [[v for kk, v in d['data'].items() if 1951 <= int(kk[:4]) <= 1979 and int(kk[5:]) == mo and v is not None and v >= 0] for mo in range(1, 13)]
    assert all(len(x) == 29 for x in m)
    out['flow'][d['STATION']] = {'lat': float(d['LAT']), 'lon': float(d['LON']), 'period': '1951-1979',
                                 'monthly_m3s': [round(sum(x) / len(x)) for x in m]}
out['niger_line'] = json.load(open(SRC + 'm10_q6_westafrica_rivers.json'))['rivers']['niger']['coords']
wb = json.load(open(SRC + 'm10_q6_westafrica_wb.json'))
out['wdi_ner'] = {k: {y: v for y, v in wb[k]['NER'].items() if v is not None}
                  for k in ('SP.POP.TOTL', 'AG.LND.CREL.HA', 'AG.YLD.CREL.KG', 'AG.LND.FRST.ZS', 'AG.LND.ARBL.ZS')}
json.dump(out, open(os.path.join(HERE, 'data', 'm17_q3_arid.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('ok', list(out['normals']), {k: v['monthly_m3s'] for k, v in out['flow'].items()})
