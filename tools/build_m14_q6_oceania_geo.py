"""演習14 第6問（オセアニアの地誌）の地図の線データを Natural Earth から取り出す。
入力（/tmp/m14_q6_oceania に置いた Natural Earth の GeoJSON。GitHub の nvkelso/natural-earth-vector から取得）:
  ne_50m_admin_0_countries.geojson（図1の陸地）、ne_50m_lakes.geojson（エーア湖・トレンズ湖）、
  ne_10m_admin_0_countries.geojson（図6の島々）、ne_10m_admin_1_states_provinces.geojson（図4のニュージーランドのリージョン）
出力: tools/data/m14_q6_oceania_geo.json（座標は小数4桁に丸め、近すぎる点は間引く）
"""
import json, os, sys
SRC = sys.argv[1] if len(sys.argv) > 1 else '/tmp/m14_q6_oceania'
HERE = os.path.dirname(os.path.abspath(__file__))


def rings(geom):
    polys = geom['coordinates'] if geom['type'] == 'MultiPolygon' else [geom['coordinates']]
    out = []
    for p in polys:
        r = p[0]
        keep = [r[0]]
        for x, y in r[1:]:
            if abs(x - keep[-1][0]) + abs(y - keep[-1][1]) > 0.004:
                keep.append([x, y])
        if len(keep) < 4:
            keep = r
        out.append([[round(x, 4), round(y, 4)] for x, y in keep])
    return out


def load(name):
    return json.load(open(os.path.join(SRC, name + '.geojson'), encoding='utf-8'))['features']


out = {'source': 'Natural Earth (public domain) https://github.com/nvkelso/natural-earth-vector geojson, retrieved 2026-12-11', 'land50': {}, 'lakes50': {}, 'pacific10': {}, 'nzregions10': {}}
for f in load('ne_50m_admin_0_countries'):
    a = f['properties']['ADM0_A3']
    if a in ('AUS', 'PNG', 'IDN', 'TLS', 'NZL', 'NCL', 'SLB', 'VUT', 'FJI'):
        out['land50'][a] = rings(f['geometry'])
for f in load('ne_50m_lakes'):
    n = f['properties'].get('name')
    if n in ('Lake Eyre North', 'Lake Eyre South', 'Lake Torrens'):
        out['lakes50'][n] = rings(f['geometry'])
for f in load('ne_10m_admin_0_countries'):
    a = f['properties']['ADM0_A3']
    if a in ('KIR', 'TON', 'WSM', 'ASM', 'FJI', 'TUV', 'NZL', 'COK', 'NIU', 'WLF', 'VUT', 'SLB', 'PNG', 'NCL', 'PYF', 'FSM', 'MHL', 'NRU', 'PLW', 'AUS', 'IDN', 'TKL', 'UMI', 'PHL', 'JPN', 'GUM', 'MNP'):
        out['pacific10'][a] = rings(f['geometry'])
for f in load('ne_10m_admin_1_states_provinces'):
    p = f['properties']
    if p.get('adm0_a3') == 'NZL' and p.get('type_en') not in (None,) and p['name'] not in ('Chatham Islands',):
        out['nzregions10'][p['name']] = rings(f['geometry'])
json.dump(out, open(os.path.join(HERE, 'data', 'm14_q6_oceania_geo.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
print({k: len(v) for k, v in out.items() if isinstance(v, dict)}, list(out['nzregions10']))
