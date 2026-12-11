"""演習14 第3問　プレートの動きと地震・火山（解答番号9〜14）のデータを作る。
取得するもの（2026年12月11日取得）:
  - PB2002（Bird, 2003, G-cubed 4(3), 1027）のプレート境界とステップ。
    GitHub の公開データ https://raw.githubusercontent.com/fraxen/tectonicplates/master/GeoJSON/PB2002_steps.json
    （と PB2002_boundaries.json）。ステップごとの境界の種類（STEPCLASS）、長さ、相対速度、標高が入っている。
  - AWS Terrain Tiles（terrarium）https://elevation-tiles-prod.s3.amazonaws.com/terrarium/{z}/{x}/{y}.png
    標高＝R×256＋G＋B/256−32768（m）。海底の地形を含む。
出力:
  tools/data/m14_q3_plate_pb2002.json   境界の種類別の集計（問1）、海嶺P・Qの拡大速度（問2）、地図用の境界線（間引き）
  tools/data/m14_q3_plate_dem.json      断面（問2・問6）と地点の標高
  tools/data/m14_q3_plate_tonga.npz     問3の地図の標高の格子
  tools/data/m14_q3_plate_land110.geojson  Natural Earth 1:110m の陸地（GitHub nvkelso/natural-earth-vector）
地震・噴火・津波の公表値は tools/data/m14_q3_plate_facts.json（ウェブで照合して手で入力、出典つき）。
使い方: python3 tools/build_m14_q3_plate_data.py
"""
import io, json, math, os, re, sys, urllib.request
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, 'data')
TMP = '/tmp/m14_q3_plate'
os.makedirs(os.path.join(TMP, 'tiles'), exist_ok=True)
PB = 'https://raw.githubusercontent.com/fraxen/tectonicplates/master/GeoJSON/'
TT = 'https://elevation-tiles-prod.s3.amazonaws.com/terrarium/{z}/{x}/{y}.png'


def get(url, path):
    if not os.path.exists(path):
        with urllib.request.urlopen(url, timeout=60) as r:
            open(path, 'wb').write(r.read())
    return path


# ---------------------------------------------------------------- PB2002
steps = json.load(open(get(PB + 'PB2002_steps.json', os.path.join(TMP, 'PB2002_steps.json'))))['features']
bounds = json.load(open(get(PB + 'PB2002_boundaries.json', os.path.join(TMP, 'PB2002_boundaries.json'))))['features']
GRP = {'OSR': 'div', 'CRB': 'div', 'OTF': 'tr', 'CTF': 'tr', 'SUB': 'conv', 'OCB': 'conv', 'CCB': 'conv'}
stats = {}
for g in ('div', 'tr', 'conv'):
    P = [f['properties'] for f in steps if GRP[f['properties']['STEPCLASS']] == g]
    L = np.array([p['STEPLENGTH'] for p in P])
    E = np.array([p['ELEVATION'] for p in P])
    V = np.array([p['VELOCITYLE'] for p in P])
    stats[g] = {
        'length_km': round(float(L.sum())),
        'n_steps': len(P),
        'mean_rel_velocity_mm_yr': round(float((L * V).sum() / L.sum()), 1),
        'land_share_pct': round(float(100 * L[E > 0].sum() / L.sum()), 1),
        'deeper4000_share_pct': round(float(100 * L[E < -4000].sum() / L.sum()), 1),
        'mean_elev_m': round(float((L * E).sum() / L.sum())),
    }
total = sum(s['length_km'] for s in stats.values())


def ridge_rate(bound, lat0, lat1):
    P = [f['properties'] for f in steps if f['properties']['PLATEBOUND'] == bound and f['properties']['STEPCLASS'] == 'OSR'
         and lat0 <= f['properties']['STARTLAT'] <= lat1]
    L = np.array([p['STEPLENGTH'] for p in P])
    V = np.array([p['VELOCITYLE'] for p in P])
    D = np.array([p['VELOCITYDI'] for p in P])
    return {'bound': bound, 'lat_range': [lat0, lat1], 'n_steps': len(P),
            'rel_velocity_mm_yr': round(float((L * V).sum() / L.sum()), 1),
            'divergence_mm_yr': round(float((L * D).sum() / L.sum()), 1)}


rates = {'P': ridge_rate('NZ-PA', -19.0, -16.0), 'Q': ridge_rate('NA-AF', 25.0, 28.0)}

# 地図用の境界線（ステップを種類つきで、座標を小数2桁に丸めて保存）
lines = []
for f in steps:
    p = f['properties']
    c = f['geometry']['coordinates']
    lines.append([p['STEPCLASS'], round(c[0][0], 2), round(c[0][1], 2), round(c[-1][0], 2), round(c[-1][1], 2)])
json.dump({'source': 'PB2002 (Bird 2003, G-cubed 4(3):1027), GeoJSON by fraxen/tectonicplates: ' + PB + 'PB2002_steps.json',
           'retrieved': '2026-12-11',
           'groups': {'div': 'OSR（海嶺）+CRB（大陸の地溝）', 'tr': 'OTF（海洋の変換断層）+CTF（大陸の変換断層）',
                      'conv': 'SUB（沈み込み帯）+OCB（海洋の収束境界）+CCB（大陸の収束境界）'},
           'stats': stats, 'total_km': total, 'ridge_rates': rates, 'steps': lines},
          open(os.path.join(DATA, 'm14_q3_plate_pb2002.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
print(json.dumps(stats, ensure_ascii=False), total)
print(rates)

# Natural Earth 1:110m の陸地（図1）
get('https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_land.geojson', os.path.join(DATA, 'm14_q3_plate_land110.geojson'))

# ---------------------------------------------------------------- 標高タイル
_cache = {}


def tile(z, x, y):
    x %= 2 ** z
    k = (z, x, y)
    if k not in _cache:
        p = get(TT.format(z=z, x=x, y=y), os.path.join(TMP, 'tiles', f'{z}_{x}_{y}.png'))
        a = np.array(Image.open(p).convert('RGB')).astype(np.float64)
        _cache[k] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    return _cache[k]


def elev(lon, lat, z):
    n = 2 ** z
    xf = (lon + 180) / 360 * n
    yf = (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n
    x, y = int(math.floor(xf)), int(math.floor(yf))
    px, py = int((xf - x) * 256), int((yf - y) * 256)
    return float(tile(z, x, y)[py, px])


def elev_med(lon, lat, z, r=0.02):
    v = [elev(lon + dx, lat + dy, z) for dx in (-r, 0, r) for dy in (-r, 0, r)]
    return float(np.median(v))


def gc_points(lon1, lat1, lon2, lat2, n):
    p1 = np.array([math.cos(math.radians(lat1)) * math.cos(math.radians(lon1)), math.cos(math.radians(lat1)) * math.sin(math.radians(lon1)), math.sin(math.radians(lat1))])
    p2 = np.array([math.cos(math.radians(lat2)) * math.cos(math.radians(lon2)), math.cos(math.radians(lat2)) * math.sin(math.radians(lon2)), math.sin(math.radians(lat2))])
    om = math.acos(float(np.clip(p1 @ p2, -1, 1)))
    out = []
    for t in np.linspace(0, 1, n):
        v = (math.sin((1 - t) * om) * p1 + math.sin(t * om) * p2) / math.sin(om)
        out.append((math.degrees(math.atan2(v[1], v[0])), math.degrees(math.asin(v[2]))))
    return out, om * 6371.0


dem = {'source': 'AWS Terrain Tiles (terrarium) ' + TT, 'retrieved': '2026-12-11'}

# 問2　海嶺を横切る東西の断面（中心から東西に各1000km、5kmごと）
prof = {}
for k, (lon0, lat0) in {'P': (-113.25, -17.5), 'Q': (-44.80, 26.5)}.items():
    dlon = 1000 / (111.32 * math.cos(math.radians(lat0)))
    xs = np.arange(-1000, 1001, 4)
    lons = lon0 + xs / 1000 * dlon
    prof[k] = {'center': [lon0, lat0], 'x_km': xs.tolist(), 'elev_m': [round(elev_med(lo, lat0, 8, 0.01)) for lo in lons]}
dem['ridge_profiles'] = prof

# 問6　トンガの海底火山から奄美（小湊）までの大円に沿った断面
HT = (-175.39, -20.55)      # Hunga Tonga-Hunga Ha'apai（GVP: 20.536°S, 175.382°W）
AM = (129.55, 28.32)        # 奄美市小湊の付近の沖（潮位観測点の付近）
pts, dist = gc_points(HT[0], HT[1], AM[0], AM[1], 801)
ev = [round(elev_med(lo, la, 6, 0.03)) for lo, la in pts]
dem['tonga_amami'] = {'from': HT, 'to': AM, 'distance_km': round(dist), 'lonlat': [[round(a, 3), round(b, 3)] for a, b in pts], 'elev_m': ev}
sea = np.array([e for e in ev if e < 0])
dem['tonga_amami']['mean_depth_sea_m'] = round(float(-sea.mean()))
dem['tonga_amami']['max_depth_m'] = round(float(-sea.min()))
# 速さ√(gh) を点ごとに積分した到達時間（水深が浅い所は50mで打ち切り）
seg = dist / (len(ev) - 1) * 1000
tt = sum(seg / math.sqrt(9.8 * max(-e, 50)) for e in ev[1:])
dem['tonga_amami']['travel_time_h_integrated'] = round(tt / 3600, 2)
print('tonga-amami', dist, dem['tonga_amami']['mean_depth_sea_m'], dem['tonga_amami']['max_depth_m'], tt / 3600)

# チリ（1960年の震央）から伊豆大島までの大円に沿った断面
CH = (-73.05, -38.24)
IZ = (139.40, 34.73)
pts, dist = gc_points(CH[0], CH[1], IZ[0], IZ[1], 1601)
ev = [round(elev_med(lo, la, 6, 0.03)) for lo, la in pts]
seg = dist / (len(ev) - 1) * 1000
tt = sum(seg / math.sqrt(9.8 * max(-e, 50)) for e in ev[1:])
sea = np.array([e for e in ev if e < 0])
dem['chile_izu'] = {'from': CH, 'to': IZ, 'distance_km': round(dist), 'lonlat': [[round(a, 3), round(b, 3)] for a, b in pts], 'elev_m': ev,
                    'mean_depth_sea_m': round(float(-sea.mean())), 'max_depth_m': round(float(-sea.min())), 'travel_time_h_integrated': round(tt / 3600, 2)}
print('chile-izu', dist, dem['chile_izu']['mean_depth_sea_m'], tt / 3600)

# ---------------------------------------------------------------- 問3の地図（トンガ・フィジー付近）z6
Z = 6
W, E_, S, N = 172.0, 194.0, -25.0, -11.0   # 経度は0〜360で表す（194 = 西経166度）


def deg2px(lon, lat, z):
    n = 2 ** z * 256
    return (lon + 180) / 360 * n, (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n


x0, y0 = deg2px(W, N, Z)
x1, y1 = deg2px(E_, S, Z)
X0, Y0, X1, Y1 = int(x0), int(y0), int(x1), int(y1)
grid = np.zeros((Y1 - Y0, X1 - X0), np.float32)
for ty in range(Y0 // 256, Y1 // 256 + 1):
    for tx in range(X0 // 256, X1 // 256 + 1):
        a = tile(Z, tx, ty)
        gx0, gy0 = tx * 256, ty * 256
        sx0, sy0 = max(X0, gx0), max(Y0, gy0)
        sx1, sy1 = min(X1, gx0 + 256), min(Y1, gy0 + 256)
        if sx1 > sx0 and sy1 > sy0:
            grid[sy0 - Y0:sy1 - Y0, sx0 - X0:sx1 - X0] = a[sy0 - gy0:sy1 - gy0, sx0 - gx0:sx1 - gx0]
np.savez_compressed(os.path.join(DATA, 'm14_q3_plate_tonga.npz'), elev=grid.astype(np.int16), meta=np.array([Z, X0, Y0, W, N, E_, S]))
# 地点（震央）の標高と、震央を通る東西線上で最も深い所（海溝の軸）
EQ = {'samoa2009': (-171.87, -15.53), 'tonga2006': (-174.27, -19.97), 'fiji2018': (-178.173, -18.113)}
dem['epicenters'] = {}
for k, (lo, la) in EQ.items():
    xs = np.arange(-179.9, -166.0, 0.02)
    e = [elev(x, la, 7) for x in xs]
    dem['epicenters'][k] = {'lonlat': [lo, la], 'elev_m': round(elev(lo, la, 7)), 'trench_axis_lon_on_same_lat': round(float(xs[int(np.argmin(e))]), 2), 'trench_depth_m': round(float(min(e)))}
print(dem['epicenters'])
json.dump(dem, open(os.path.join(DATA, 'm14_q3_plate_dem.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
print('ok')
