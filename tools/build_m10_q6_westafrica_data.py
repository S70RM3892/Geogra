"""通し演習10 第6問（西アフリカとサヘル）の標高データを作る。
標高: AWS Terrain Tiles (terrarium; SRTM・GMTED などの合成)。
河道・湖: Natural Earth 1:50m (ne_50m_rivers_lake_centerlines, ne_50m_lakes)。
使い方: python3 build_m10_q6_westafrica_data.py <ne_50m_rivers_lake_centerlines.geojson> <ne_50m_lakes.geojson>
出力: tools/data/m10_q6_westafrica_rivers.json（河道・湖・縦断面）, tools/data/m10_q6/relief.png（標高段彩の地図の下絵）
gsi_tiles.py は読むだけ（mosaic/fetch/deg2num を使う）。
"""
import os, sys, json, math
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gsi_tiles as g

AWS = 'https://elevation-tiles-prod.s3.amazonaws.com'
IMG = os.path.join(HERE, 'data', 'm10_q6')
os.makedirs(IMG, exist_ok=True)
rivers_path, lakes_path = sys.argv[1], sys.argv[2]

def hav(a, b):
    R = 6371.0
    la1, la2 = math.radians(a[1]), math.radians(b[1])
    dla, dlo = la2 - la1, math.radians(b[0] - a[0])
    x = math.sin(dla / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin(dlo / 2) ** 2
    return 2 * R * math.asin(math.sqrt(x))

# ---------- 河道をつなぐ（源流から河口へ） ----------
RJ = json.load(open(rivers_path))
def segs(names):
    out = []
    for ft in RJ['features']:
        if ft['properties'].get('name') not in names:
            continue
        gm = ft['geometry']
        for l in ([gm['coordinates']] if gm['type'] == 'LineString' else gm['coordinates']):
            if all(-18 < c[0] < 16 and 3 < c[1] < 25 for c in l):
                out.append([tuple(c[:2]) for c in l])
    return out

def chain(names, start, end):
    """start に最も近い端点から、端点どうしをつないで end に向かう1本の線にする。"""
    """端点を節点、線分を辺とするグラフで、start から end への最短経路をたどる（分流は短い方を通る）。"""
    import heapq
    S = segs(names)
    nodes = []
    def key(p):  # 0.02°以内の端点は同じ節点とみなす
        for q in nodes:
            if abs(q[0] - p[0]) < 0.02 and abs(q[1] - p[1]) < 0.02:
                return q
        nodes.append((p[0], p[1])); return nodes[-1]
    adj = {}
    for i, l in enumerate(S):
        L = sum(hav(a, b) for a, b in zip(l, l[1:]))
        adj.setdefault(key(l[0]), []).append((key(l[-1]), L, i, False))
        adj.setdefault(key(l[-1]), []).append((key(l[0]), L, i, True))
    s = min(adj, key=lambda p: hav(p, start)); e = min(adj, key=lambda p: hav(p, end))
    dist, prev, pq = {s: 0.0}, {}, [(0.0, s)]
    while pq:
        d, u = heapq.heappop(pq)
        if u == e:
            break
        if d > dist[u]:
            continue
        for v, L, i, rev in adj[u]:
            if d + L < dist.get(v, 1e18):
                dist[v] = d + L; prev[v] = (u, i, rev); heapq.heappush(pq, (d + L, v))
    if e not in prev:
        raise RuntimeError(f'途切れ {names}')
    parts, v = [], e
    while v != s:
        u, i, rev = prev[v]
        parts.append(S[i][::-1] if rev else S[i]); v = u
    line = []
    for p in reversed(parts):
        line += p if not line else p[1:]
    return line

RIVERS = {
    # ニジェール川: ギニア高地の源流 → 内陸三角州 → トンブクトゥ付近の大屈曲 → カインジ湖 → ニジェールデルタ（ヌン川）
    'niger': chain(['Niger'], (-10.73, 9.09), (6.08, 4.29)),
    # セネガル川: 源流のバフィン川（フータジャロン山地） → バフラベで合流 → サンルイ付近の河口
    'senegal': chain(['Bafing', 'Sénégal'], (-12.09, 10.59), (-16.54, 15.84)),
    # ボルタ川: 本流とされる黒ボルタ（ムフン）川 → ボルタ湖 → アコソンボダム → 河口
    'volta': chain(['Mouhoun', 'Volta'], (-5.26, 11.14), (0.67, 5.76)),
}

# ---------- 河道に沿って標高を取る ----------
Z = 9
_tiles = {}
def tile(tx, ty):
    k = (tx, ty)
    if k not in _tiles:
        cdir = os.path.join(HERE, 'gsi', 'cache', 'terrarium', str(Z))
        os.makedirs(cdir, exist_ok=True)
        a = np.array(g.fetch(f'{AWS}/terrarium/{Z}/{tx}/{ty}.png', os.path.join(cdir, f'{tx}_{ty}.png'))).astype(np.float64)
        h = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
        h[a[..., 3] == 0] = np.nan
        _tiles[k] = h
    return _tiles[k]

def elev(lon, lat):
    x, y = g.deg2num(lon, lat, Z)
    tx, ty = int(x), int(y)
    px, py = int((x - tx) * 256), int((y - ty) * 256)
    h = tile(tx, ty)
    win = h[max(0, py - 1):py + 2, max(0, px - 1):px + 2]
    return float(np.nanmin(win))  # 河道は谷底なので、3×3画素の最小値をとる

def resample(line, step=1.0):
    pts, d = [line[0]], [0.0]
    acc = 0.0
    for a, b in zip(line, line[1:]):
        L = hav(a, b)
        n = max(1, int(L / step))
        for i in range(1, n + 1):
            t = i / n
            p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            pts.append(p); d.append(acc + L * t)
        acc += L
    return pts, d

OUT = {'source': {'terrarium': AWS + '/terrarium/{z}/{x}/{y}.png (AWS Terrain Tiles)',
                  'rivers': 'Natural Earth 1:50m rivers_lake_centerlines / lakes (v5, github.com/nvkelso/natural-earth-vector)',
                  'retrieved': '2026-11-30',
                  'method': '河道の線を1kmごとに区切り、各点の周囲3×3画素（z9、約300m/画素）の最小標高をとる。'
                            '線のずれで谷壁の標高を拾うため、源流側からの累積最小値（下流へ向かって標高が上がらないようにした値）を縦断面とする。'},
       'rivers': {}, 'lakes': {}}
for k, line in RIVERS.items():
    pts, d = resample(line, 1.0)
    raw = [elev(*p) for p in pts]
    # 欠測・異常値（周囲±15kmの中央値より30m以上低い点や負の値）は、その中央値で置き換える
    arr = np.array(raw)
    med = np.array([np.nanmedian(arr[max(0, i - 15):i + 16]) for i in range(len(arr))])
    clean = np.where(np.isnan(arr) | (arr < med - 30) | (arr < 0), med, arr)
    mono, m = [], 1e9
    for v in clean:
        m = min(m, max(float(v), 0.0)); mono.append(m)
    total = d[-1]
    prof = [[round(d[i], 1), round(mono[i], 1), round(raw[i], 1)] for i in range(0, len(d), 5)]
    if prof[-1][0] != round(total, 1):
        prof.append([round(total, 1), round(mono[-1], 1), round(raw[-1], 1)])
    OUT['rivers'][k] = {'coords': [[round(a, 4), round(b, 4)] for a, b in line], 'length_km': round(total, 1),
                        'source_elev': round(raw[0], 1), 'profile': prof}
    print(k, 'length', round(total), 'km  source', round(raw[0]), 'm  max(raw)', round(max(raw)))

LJ = json.load(open(lakes_path))
for ft in LJ['features']:
    nm = ft['properties'].get('name')
    if nm in ('Lake Volta', 'Lake Chad', 'Kainji Reservoir'):
        gm = ft['geometry']
        polys = gm['coordinates'] if gm['type'] == 'MultiPolygon' else [gm['coordinates']]
        OUT['lakes'].setdefault(nm, []).extend([[[round(x, 4), round(y, 4)] for x, y, *_ in ring] for poly in polys for ring in poly[:1]])

# ---------- 問5: チャド湖からティベスティ高原への断面（線M–N） ----------
M, N = (14.1, 12.5), (19.4, 20.3)
pts, d = resample([M, N], 1.0)
def elev_mean(lon, lat):
    x, y = g.deg2num(lon, lat, Z)
    tx, ty = int(x), int(y)
    px, py = int((x - tx) * 256), int((y - ty) * 256)
    return float(np.nanmean(tile(tx, ty)[max(0, py - 1):py + 2, max(0, px - 1):px + 2]))
raw = np.array([elev_mean(*p) for p in pts])
sm = np.array([np.median(raw[max(0, i - 2):i + 3]) for i in range(len(raw))])  # 5kmの移動中央値
OUT['chad'] = {'M': M, 'N': N, 'length_km': round(d[-1], 1),
               'profile': [[round(d[i], 1), round(float(sm[i]), 1)] for i in range(0, len(d), 2)],
               'note': '線M–Nを1kmごとに区切り、周囲3×3画素（z9）の平均標高をとって5kmの移動中央値でならした。'}
lake = [(round(d[i], 1)) for i in range(len(d)) if 14.3 <= pts[i][0] <= 14.75 and 12.9 <= pts[i][1] <= 13.25]
OUT['chad']['lake_km'] = [min(lake), max(lake)] if lake else None
imin = int(np.argmin(sm[50:])) + 50
OUT['chad']['min_after_lake'] = {'km': round(d[imin], 1), 'elev': round(float(sm[imin]), 1), 'lonlat': [round(pts[imin][0], 3), round(pts[imin][1], 3)]}
print('chad length', round(d[-1]), 'lake km', OUT['chad']['lake_km'], 'lake elev', [round(float(sm[i])) for i in range(len(d)) if 14.3 <= pts[i][0] <= 14.75 and 12.9 <= pts[i][1] <= 13.25][:3], 'min', OUT['chad']['min_after_lake'], 'max', round(float(sm.max())))

# ---------- 標高段彩の下絵（Webメルカトル、z6） ----------
W_, S_, E_, N_ = -18.0, 3.5, 20.0, 24.0
a = np.array(g.mosaic('terrarium', 6, W_, S_, E_, N_, base=AWS)).astype(np.float64)
h = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
rgb = np.zeros(h.shape + (3,), dtype=np.uint8)
classes = [(-1e9, 0.5, (214, 224, 230)),   # 海（湖も含む。陸の0m未満はほぼない）
           (0.5, 100, (255, 255, 255)), (100, 300, (222, 222, 222)),
           (300, 600, (165, 165, 165)), (600, 1e9, (85, 85, 85))]
for lo, hi, c in classes:
    rgb[(h >= lo) & (h < hi)] = c
Image.fromarray(rgb).save(os.path.join(IMG, 'relief.png'))
OUT['relief'] = {'file': 'data/m10_q6/relief.png', 'bbox': [W_, S_, E_, N_], 'z': 6,
                 'classes_m': [0, 100, 300, 600], 'size': list(rgb.shape[1::-1])}
json.dump(OUT, open(os.path.join(HERE, 'data', 'm10_q6_westafrica_rivers.json'), 'w'), ensure_ascii=False)
print('relief', rgb.shape)
