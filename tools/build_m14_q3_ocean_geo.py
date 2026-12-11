"""演習14 第3問の地図の海岸線：Natural Earth 1:50m の陸地（ne_50m_land）から、図に使う範囲の多角形だけを取り出して保存する。
出典: https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_land.geojson（Natural Earth、パブリックドメイン）2026-12-11 取得
出力: tools/data/m14_q3_ocean/ne_50m_land_subset.json（範囲名 → 多角形の外周のリスト。座標は小数3桁）
"""
import json, os, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = 'https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_land.geojson'
p = '/tmp/m14_q3_ocean/ne_50m_land.geojson'
if not os.path.exists(p):
    open(p, 'wb').write(urllib.request.urlopen(SRC, timeout=120).read())
d = json.load(open(p))
BOX = {'australia': (108, -46, 158, -8), 'europe': (-14, 34, 24, 66), 'tropics': (-95, -35, 55, 12)}
out = {'source': SRC, 'retrieved': '2026-12-11', 'boxes': BOX, 'rings': {}}
for k, (w, s, e, n) in BOX.items():
    rings = []
    for f in d['features']:
        g = f['geometry']
        polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        for poly in polys:
            ring = poly[0]
            xs = [c[0] for c in ring]; ys = [c[1] for c in ring]
            if max(xs) < w or min(xs) > e or max(ys) < s or min(ys) > n or len(ring) < 4:
                continue
            rings.append([[round(x, 3), round(y, 3)] for x, y in ring])
    out['rings'][k] = rings
    print(k, len(rings), sum(len(r) for r in rings))
json.dump(out, open(os.path.join(HERE, 'data', 'm14_q3_ocean', 'ne_50m_land_subset.json'), 'w'), separators=(',', ':'))
