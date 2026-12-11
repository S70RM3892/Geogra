"""演習14 第1問　地図と地理情報（図法・統計地図・GIS）のデータを取得してまとめる。

取得するもの（2026-12-11 取得）
  1. Natural Earth（GitHub raw, nvkelso/natural-earth-vector）
       ne_110m_land.geojson               … 問1の世界地図（陸地）
       ne_110m_admin_0_countries.geojson  … 問3の南アメリカの国境
       ne_50m_admin_0_countries.geojson   … 問1の経路の通過国の判定、問2の島（アイスランド・北海道・ジャワ島）
  2. AWS Terrain Tiles（terrarium, z14）… 問4の標高・傾斜（相模川中流の河岸段丘）
  3. World Bank WDI（tools/data/m12_q1_connect.json に取得済みの値を再利用。2026-12-01 取得）… 問3

出力
  tools/data/m14_q1_gis.json         数値（経路・面積・標高格子・統計）
  tools/data/m14_q1_gis_ne.json.gz   描画に使う Natural Earth の座標（必要な部分だけ）
使い方: python3 tools/build_m14_q1_gis_data.py
"""
import gzip, io, json, math, os, urllib.request
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, 'data')
TMP = '/tmp/m14_q1_gis'
os.makedirs(TMP, exist_ok=True)
NE = 'https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/'
R = 6371.0088


def get(url, path):
    if not os.path.exists(path):
        open(path, 'wb').write(urllib.request.urlopen(url, timeout=60).read())
    return path


def ne(name):
    return json.load(open(get(NE + name + '.geojson', os.path.join(TMP, name + '.geojson')), encoding='utf-8'))


def rings_of(g):
    return [g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']


# ------------------------------------------------------------ 1. 大圏航路（問1）
def xyz(lat, lon):
    la, lo = np.radians(lat), np.radians(lon)
    return np.array([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)])


def great_circle(p, q, n=721):
    a, b = xyz(*p), xyz(*q)
    w = np.arccos(np.clip(a @ b, -1, 1))
    t = np.linspace(0, 1, n)
    pts = (np.sin((1 - t) * w)[:, None] * a + np.sin(t * w)[:, None] * b) / np.sin(w)
    return np.degrees(np.arcsin(pts[:, 2])), np.degrees(np.arctan2(pts[:, 1], pts[:, 0])), w * R


def merc_y(lat):
    return np.degrees(np.log(np.tan(np.pi / 4 + np.radians(lat) / 2)))


def inv_merc(y):
    return np.degrees(2 * np.arctan(np.exp(np.radians(y))) - np.pi / 2)


def inside(x, y, poly):
    xs, ys = poly[:, 0], poly[:, 1]
    c = False
    j = len(xs) - 1
    for i in range(len(xs)):
        if ((ys[i] > y) != (ys[j] > y)) and (x < (xs[j] - xs[i]) * (y - ys[i]) / (ys[j] - ys[i] + 1e-12) + xs[i]):
            c = not c
        j = i
    return c


def crossings(lat, lon, polys):
    out, prev = [], None
    for a, b in zip(lat, lon):
        nm = None
        for n, p in polys:
            if p[:, 0].min() <= b <= p[:, 0].max() and p[:, 1].min() <= a <= p[:, 1].max() and inside(b, a, p):
                nm = n
                break
        if nm != prev and nm:
            out.append(nm)
        prev = nm
    res = []
    for n in out:
        if not res or res[-1] != n:
            res.append(n)
    return res


def main():
    c50 = ne('ne_50m_admin_0_countries')
    c110 = ne('ne_110m_admin_0_countries')
    land = ne('ne_110m_land')
    polys50 = []
    for f in c50['features']:
        for r in rings_of(f['geometry']):
            polys50.append((f['properties']['NAME'], np.array(r[0])))

    P = (55.7558, 37.6173)    # 地点P（モスクワ）
    Q = (40.7128, -74.0060)   # 地点Q（ニューヨーク）
    la, lo, dist = great_circle(P, Q)
    L = np.linspace(P[1], Q[1], 721)
    lag = np.interp(L, lo[::-1], la[::-1])
    yr = np.linspace(merc_y(P[0]), merc_y(Q[0]), 721)
    yg = merc_y(lag)
    routes = {}
    # メルカトル図法上の4本の線: k=1 が大圏航路、k=0 が等角航路（直線）、他は形をまねたダミー
    for key, k in (('gc', 1.0), ('rhumb', 0.0), ('north', 1.8), ('south', -1.0)):
        lat_k = inv_merc(yr + k * (yg - yr))
        routes[key] = {'k': k, 'lat': [round(float(v), 3) for v in lat_k], 'max_lat': round(float(lat_k.max()), 1),
                       'crosses': crossings(lat_k, L, polys50)}
    route_lon = [round(float(v), 3) for v in L]
    # 初期方位（真北から時計回り）
    p1, p2 = np.radians(P), np.radians(Q)
    dl = p2[1] - p1[1]
    az = math.degrees(math.atan2(math.sin(dl) * math.cos(p2[0]), math.cos(p1[0]) * math.sin(p2[0]) - math.sin(p1[0]) * math.cos(p2[0]) * math.cos(dl))) % 360

    # ------------------------------------------------------------ 2. 島の面積（問2）
    def area_sph(ring):
        lon, lat = np.radians(ring[:, 0]), np.radians(ring[:, 1])
        y = np.sin(lat)
        return abs(0.5 * np.sum(lon * np.roll(y, -1) - np.roll(lon, -1) * y)) * R * R

    def area_merc(ring):  # 赤道での縮尺を実際と同じにしたメルカトル図法上の面積
        lon, lat = np.radians(ring[:, 0]), np.radians(ring[:, 1])
        y = np.log(np.tan(np.pi / 4 + lat / 2))
        return abs(0.5 * np.sum(lon * np.roll(y, -1) - np.roll(lon, -1) * y)) * R * R

    def pick(name, test):
        for f in c50['features']:
            if f['properties']['NAME'] == name:
                cand = [np.array(r[0]) for r in rings_of(f['geometry']) if test(np.array(r[0]))]
                return max(cand, key=len)
    isl = {
        'iceland': pick('Iceland', lambda a: len(a) > 100),
        'hokkaido': pick('Japan', lambda a: a[:, 1].min() > 41 and a[:, 1].max() < 46 and a[:, 0].min() > 139),
        'java': pick('Indonesia', lambda a: a[:, 0].min() > 105 and a[:, 0].max() < 115 and a[:, 1].max() < -5),
    }
    islands = {}
    for k, a in isl.items():
        islands[k] = {'lat_min': round(float(a[:, 1].min()), 2), 'lat_max': round(float(a[:, 1].max()), 2),
                      'lon_min': round(float(a[:, 0].min()), 2), 'lon_max': round(float(a[:, 0].max()), 2),
                      'area_sphere_km2': round(float(area_sph(a))), 'area_mercator_km2': round(float(area_merc(a)))}
    ref = islands['iceland']['area_mercator_km2']
    for k in islands:
        islands[k]['merc_rel_iceland100'] = round(islands[k]['area_mercator_km2'] / ref * 100, 1)

    # ------------------------------------------------------------ 3. 南アメリカの統計（問3）
    wb = json.load(open(os.path.join(DATA, 'm12_q1_connect.json'), encoding='utf-8'))
    SA = ['ARG', 'BOL', 'BRA', 'CHL', 'COL', 'ECU', 'GUY', 'PRY', 'PER', 'SUR', 'URY', 'VEN']
    stats = {}
    for c in SA:
        d = wb['data'][c]
        stats[c] = {k: d[k]['2024'] for k in ('SP.POP.TOTL', 'EN.POP.DNST', 'SP.URB.TOTL.IN.ZS', 'AG.LND.TOTL.K2')}

    # ------------------------------------------------------------ 4. 標高・傾斜（問4）
    z, W, S, E, N = 14, 139.27, 35.52, 139.39, 35.59

    def deg2num(lon, lat):
        n = 2 ** z
        return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
    x0, y0 = deg2num(W, N)
    x1, y1 = deg2num(E, S)
    tx0, ty0, tx1, ty1 = int(x0), int(y0), int(x1), int(y1)
    A = np.zeros(((ty1 - ty0 + 1) * 256, (tx1 - tx0 + 1) * 256))
    tdir = os.path.join(TMP, 'tiles')
    os.makedirs(tdir, exist_ok=True)
    for tx in range(tx0, tx1 + 1):
        for ty in range(ty0, ty1 + 1):
            p = get(f'https://elevation-tiles-prod.s3.amazonaws.com/terrarium/{z}/{tx}/{ty}.png', os.path.join(tdir, f'{z}_{tx}_{ty}.png'))
            a = np.array(Image.open(p).convert('RGB')).astype(np.float64)
            A[(ty - ty0) * 256:(ty - ty0 + 1) * 256, (tx - tx0) * 256:(tx - tx0 + 1) * 256] = a[:, :, 0] * 256 + a[:, :, 1] + a[:, :, 2] / 256 - 32768
    cx, cy = int((x0 - tx0) * 256), int((y0 - ty0) * 256)
    A = A[cy:int((y1 - ty0) * 256), cx:int((x1 - tx0) * 256)]
    bad = A < 0   # タイルのごく一部にある異常値（-5000m台）を近傍の中央値で置き換える
    for yy, xx in np.argwhere(bad):
        w = A[max(0, yy - 3):yy + 4, max(0, xx - 3):xx + 4]
        A[yy, xx] = np.median(w[w > 0])
    mpp = 40075016.686 / 2 ** z / 256 * math.cos(math.radians((S + N) / 2))
    k, r0, c0, nr, nc = 13, 250, 450, 46, 54
    C = A[r0:r0 + nr * k, c0:c0 + nc * k]
    B = C.reshape(nr, k, nc, k).mean(axis=(1, 3))
    cell = k * mpp
    gy, gx = np.gradient(B, cell)
    SL = np.degrees(np.arctan(np.hypot(gx, gy)))

    def cell_ll(r, c):
        X = x0 + (c0 + (c + 0.5) * k) / 256
        Y = y0 + (r0 + (r + 0.5) * k) / 256
        n = 2 ** z
        return round(X / n * 360 - 180, 5), round(math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * Y / n)))), 5)
    dem = {'zoom': z, 'bbox_tiles': [W, S, E, N], 'm_per_px': round(mpp, 4), 'block_px': k, 'cell_m': round(cell, 2),
           'rows': nr, 'cols': nc, 'origin_px': [r0, c0],
           'nw_cell_center_lonlat': cell_ll(0, 0), 'se_cell_center_lonlat': cell_ll(nr - 1, nc - 1),
           'elev_m': np.round(B, 1).tolist(), 'slope_deg': np.round(SL, 2).tolist()}

    out = {
        'retrieved': '2026-12-11',
        'source': {
            'natural_earth': NE + '{ne_110m_land, ne_110m_admin_0_countries, ne_50m_admin_0_countries}.geojson',
            'terrain': 'https://elevation-tiles-prod.s3.amazonaws.com/terrarium/{z}/{x}/{y}.png (AWS Terrain Tiles, Mapzen terrarium encoding)',
            'worldbank': 'World Bank WDI 2024年値（tools/data/m12_q1_connect.json、2026-12-01 取得）: SP.POP.TOTL, EN.POP.DNST, SP.URB.TOTL.IN.ZS, AG.LND.TOTL.K2',
            'island_areas_check': 'https://en.wikipedia.org/wiki/List_of_islands_by_area （Java 127,467.41 / Iceland main island 100,260.91 / Hokkaido 77,658.66 km2、2026-12-11 閲覧）',
        },
        'q1': {'P': P, 'Q': Q, 'gc_km': round(float(dist)), 'initial_azimuth_deg': round(az, 1),
               'route_lon': route_lon, 'routes': routes},
        'q2': {'islands': islands,
               'island_areas_wikipedia_km2': {'java': 127467.41, 'iceland': 100260.91, 'hokkaido': 77658.66}},
        'q3': {'stats_2024': stats},
        'q4': dem,
    }
    json.dump(out, open(os.path.join(DATA, 'm14_q1_gis.json'), 'w', encoding='utf-8'), ensure_ascii=False)

    # 描画用の座標（間引かずに必要な部分だけ）
    sa_iso = set(SA) | {'FRA', 'FLK'}
    sa = []
    for f in c110['features']:
        iso = f['properties']['ADM0_A3']
        if iso in sa_iso:
            for r in rings_of(f['geometry']):
                a = np.array(r[0])
                if -90 < a[:, 0].mean() < -30 and a[:, 1].mean() < 15:
                    sa.append({'iso': iso, 'ring': np.round(a, 3).tolist()})
    geo = {'land110': [np.round(np.array(r[0]), 3).tolist() for f in land['features'] for r in rings_of(f['geometry'])],
           'sa110': sa,
           'islands50': {k: np.round(v, 4).tolist() for k, v in isl.items()}}
    with gzip.open(os.path.join(DATA, 'm14_q1_gis_ne.json.gz'), 'wt', encoding='utf-8') as fp:
        json.dump(geo, fp)
    print('gc', round(float(dist)), 'az', round(az, 1))
    for kk, v in routes.items():
        print(kk, v['max_lat'], v['crosses'])
    print(json.dumps(islands, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
