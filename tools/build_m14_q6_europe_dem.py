"""演習14 第6問（ヨーロッパ）の地形データを作る。
標高: AWS Terrain Tiles（terrarium）https://elevation-tiles-prod.s3.amazonaws.com/terrarium/{z}/{x}/{y}.png
  標高＝R×256＋G＋B/256−32768（陸上はSRTMなど、2000年ごろ。海は ETOPO などの水深）。
- 図1の地図用: z5 の標高の格子（西経12度〜東経32度、北緯35〜66度）。
- 問1の断面: 4本の緯線に沿った長さ660kmの断面（z10、1kmごと）。
- 問5の水路の縦断面: Natural Earth 10m の河川の中心線（ライン川・マイン川・ドナウ川）に沿った標高（z9、2kmごと、
  各点は±2画素の最小値）。下流へ向かって標高が上がらないよう、上流側からの累積の最小値をとって水面の近似とする。
  運河の区間は閘門の表（tools/data/m14_q6_europe_facts.json）の値を使う。
タイルは /tmp/m14_q6_europe/cache に保存する（共有のキャッシュは使わない）。Natural Earth の geojson は
https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_rivers_lake_centerlines.geojson と
ne_50m_admin_0_countries.geojson を /tmp/m14_q6_europe/dl に置いて使う（無ければ取得する）。
出力: tools/data/m14_q6_europe_dem.json、tools/data/m14_q6_europe_map.npz（elev int16）、
      tools/data/m14_q6_europe_ne.json（地図に描く国境・河川の線を間引いたもの）
"""
import math, io, os, json, time, urllib.request
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, 'data')
TMP = '/tmp/m14_q6_europe'
CACHE = os.path.join(TMP, 'cache')
DL = os.path.join(TMP, 'dl')
AWS = 'https://elevation-tiles-prod.s3.amazonaws.com/terrarium'
NE = 'https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/'


def deg2num(lon, lat, z):
    n = 2 ** z
    return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n


def fetch(z, x, y):
    p = f'{CACHE}/{z}_{x}_{y}.png'
    if not os.path.exists(p):
        os.makedirs(CACHE, exist_ok=True)
        for i in range(4):
            try:
                open(p, 'wb').write(urllib.request.urlopen(f'{AWS}/{z}/{x}/{y}.png', timeout=30).read())
                break
            except Exception:
                time.sleep(1 + i)
    return Image.open(p).convert('RGB')


def grid(z, w, s, e, n):
    x0, y0 = deg2num(w, n, z); x1, y1 = deg2num(e, s, z)
    tx0, ty0, tx1, ty1 = int(x0), int(y0), int(x1), int(y1)
    img = Image.new('RGB', ((tx1 - tx0 + 1) * 256, (ty1 - ty0 + 1) * 256))
    for tx in range(tx0, tx1 + 1):
        for ty in range(ty0, ty1 + 1):
            img.paste(fetch(z, tx, ty), ((tx - tx0) * 256, (ty - ty0) * 256))
    a = np.array(img).astype(np.float64)
    h = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    return h[int((y0 - ty0) * 256):int((y1 - ty0) * 256), int((x0 - tx0) * 256):int((x1 - tx0) * 256)]


class Grid:
    def __init__(self, z, w, s, e, n):
        self.z, self.w, self.n = z, w, n
        self.h = grid(z, w, s, e, n)
        self.x0, self.y0 = deg2num(w, n, z)

    def at(self, lon, lat, win=0, f=np.min):
        x, y = deg2num(lon, lat, self.z)
        X = int((x - self.x0) * 256); Y = int((y - self.y0) * 256)
        return float(f(self.h[max(0, Y - win):Y + win + 1, max(0, X - win):X + win + 1]))


def hav(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[1], a[0], b[1], b[0]))
    return 2 * 6371 * math.asin(math.sqrt(math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2))


def ne(name):
    p = os.path.join(DL, name + '.geojson')
    if not os.path.exists(p):
        os.makedirs(DL, exist_ok=True)
        open(p, 'wb').write(urllib.request.urlopen(NE + name + '.geojson', timeout=120).read())
    return json.load(open(p, encoding='utf-8'))


# ------------------------------------------------ 地図（z5）
MAP = dict(z=5, w=-12.0, s=35.0, e=32.0, n=66.0)
hm = grid(MAP['z'], MAP['w'], MAP['s'], MAP['e'], MAP['n'])
np.savez_compressed(os.path.join(DATA, 'm14_q6_europe_map.npz'), elev=np.round(hm).astype(np.int16))
print('map', hm.shape)

# ------------------------------------------------ 問1の断面
LINES = {  # 記号: (緯度, 西端の経度)。長さはいずれも660km
    'ア': (47.0, 6.0),     # アルプス
    'イ': (44.0, 15.25),   # ディナルアルプス
    'ウ': (61.2, 4.9),     # スカンディナヴィア山脈（ソグネフィヨルドの北岸付近）
    'エ': (46.5, 21.0),    # カルパティア山脈
}
KM = 660
profiles = {}
for k, (lat, lon0) in LINES.items():
    dl = KM / (111.32 * math.cos(math.radians(lat)))
    G = Grid(10, lon0 - 0.05, lat - 0.05, lon0 + dl + 0.05, lat + 0.05)
    v = [G.at(lon0 + d / KM * dl, lat) for d in range(0, KM + 1)]
    profiles[k] = {'lat': lat, 'lon0': lon0, 'lon1': round(lon0 + dl, 3), 'elev_m': [round(x) for x in v]}
    a = np.array(v)
    print(k, lat, lon0, round(lon0 + dl, 2), 'max', int(a.max()), 'end', int(a[-1]), 'n0', int(((a[:200] <= 2) & (np.arange(200) > 5)).sum()))

# ------------------------------------------------ 問5の水路の縦断面
rv = ne('ne_10m_rivers_lake_centerlines')


def pts(names):
    P = set()
    for f in rv['features']:
        if f['properties'].get('name') in names and f['properties'].get('featurecla') == 'River':
            g = f['geometry']
            for l in (g['coordinates'] if g['type'] == 'MultiLineString' else [g['coordinates']]):
                P |= {tuple(p[:2]) for p in l}
    return sorted(P)


def walk(P, start, end, maxstep):
    cur = min(P, key=lambda p: (p[0] - start[0]) ** 2 + (p[1] - start[1]) ** 2)
    used = {cur}; path = [cur]
    while (cur[0] - end[0]) ** 2 + (cur[1] - end[1]) ** 2 > 0.05 ** 2:
        cand = [p for p in P if p not in used and (p[0] - cur[0]) ** 2 + (p[1] - cur[1]) ** 2 < maxstep ** 2]
        if not cand:
            break
        cur = min(cand, key=lambda p: (p[0] - cur[0]) ** 2 + (p[1] - cur[1]) ** 2)
        used.add(cur); path.append(cur)
    return path


def cut(path, lon, lat):
    i = min(range(len(path)), key=lambda i: (path[i][0] - lon) ** 2 + (path[i][1] - lat) ** 2)
    return path[:i + 1]


MAINZ, BAMBERG, KELHEIM = (8.28, 50.0), (10.89, 49.89), (11.88, 48.92)
R = pts(('Rhine', 'Rhein', 'Rhin'))
rhine = cut(walk(R, min(R), MAINZ, 0.25), *MAINZ)              # 河口（最も西の点）→マインツ
main = walk(pts(('Main',)), MAINZ, BAMBERG, 0.25)                # マインツ→バンベルク
D = pts(('Danube', 'Donau'))
dmouth = max(D)
danube = cut(walk(D, dmouth, KELHEIM, 0.6), *KELHEIM)[::-1]      # ケルハイム→河口付近


def along(path, step=2.0):
    dens = [path[0]]
    for a, b in zip(path, path[1:]):
        n = max(1, int(hav(a, b) / step))
        dens += [(a[0] + (b[0] - a[0]) * t / n, a[1] + (b[1] - a[1]) * t / n) for t in range(1, n + 1)]
    lons = [p[0] for p in dens]; lats = [p[1] for p in dens]
    G = Grid(9, min(lons) - 0.1, min(lats) - 0.1, max(lons) + 0.1, max(lats) + 0.1)
    cum = [0.0]
    for a, b in zip(dens, dens[1:]):
        cum.append(cum[-1] + hav(a, b))
    return dens, np.array(cum), np.array([G.at(lo, la, win=2) for lo, la in dens])


# 北海側: 河口から上流へ。水面は下流へ向かって上がらない → 上流から見た累積の最小値
d_r, c_r, v_r = along(rhine)
d_m, c_m, v_m = along(main)
north_lon = [p[0] for p in d_r] + [p[0] for p in d_m[1:]]
north_lat = [p[1] for p in d_r] + [p[1] for p in d_m[1:]]
north_c = list(c_r) + list(c_r[-1] + c_m[1:])
north_v = np.array(list(v_r) + list(v_m[1:]))
north_v = np.minimum.accumulate(north_v[::-1])[::-1]
north_v = np.maximum(north_v, 0)
d_d, c_d, v_d = along(danube)
v_d = np.maximum(np.minimum.accumulate(v_d), 0)
FA = json.load(open(os.path.join(DATA, 'm14_q6_europe_facts.json'), encoding='utf-8'))['main_danube_canal']
print('rhine km', round(c_r[-1]), 'main km', round(c_m[-1]), 'danube km', round(c_d[-1]), 'Mainz', round(v_r[-1]), 'Bamberg', round(north_v[-1]), 'Kelheim', round(v_d[0]))
out = {
    'map': MAP,
    'lines_km': KM,
    'profiles': profiles,
    'waterway': {
        'note': '距離はNatural Earth 10mの河川の中心線に沿って測った値（実際の航路の距離より短い）。標高はz9、±2画素の最小値を下流へ累積最小にしたもの',
        'north': {'km': [round(x, 1) for x in north_c], 'elev_m': [round(float(x), 1) for x in north_v],
                  'lon': [round(x, 3) for x in north_lon], 'lat': [round(x, 3) for x in north_lat],
                  'rhine_km': round(c_r[-1], 1), 'main_km': round(c_m[-1], 1)},
        'canal_km': FA['length_km'],
        'danube': {'km': [round(x, 1) for x in c_d], 'elev_m': [round(float(x), 1) for x in v_d],
                   'lon': [round(p[0], 3) for p in d_d], 'lat': [round(p[1], 3) for p in d_d]},
    },
}
json.dump(out, open(os.path.join(DATA, 'm14_q6_europe_dem.json'), 'w', encoding='utf-8'), ensure_ascii=False)

# ------------------------------------------------ 地図に描く国境（間引き）
co = ne('ne_50m_admin_0_countries')
polys = []
for f in co['features']:
    iso = f['properties'].get('ADM0_A3') or f['properties'].get('ISO_A3')
    g = f['geometry']
    for poly in (g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]):
        ring = poly[0]
        xs = [p[0] for p in ring]; ys = [p[1] for p in ring]
        if max(xs) < -25 or min(xs) > 45 or max(ys) < 30 or min(ys) > 72:
            continue
        polys.append({'iso': iso, 'ring': [[round(p[0], 3), round(p[1], 3)] for p in ring]})
json.dump({'source': NE + 'ne_50m_admin_0_countries.geojson', 'polys': polys}, open(os.path.join(DATA, 'm14_q6_europe_ne.json'), 'w'), separators=(',', ':'))
print('polys', len(polys))
