"""通し演習11 第2問（十勝平野）問1の図1（下）に使う、十勝の19市町村の範囲と役場の位置を取り出す。
- 市町村の範囲: e-Stat 統計GIS「境界データ」令和2年国勢調査 小地域（町丁・字等）、世界測地系(JGD2011)経緯度、
  シェープファイル（市町村ごと）。小地域のポリゴンをすべて集めて、その市町村の範囲とする。
  https://www.e-stat.go.jp/gis/statmap-search/data?dlserveyId=A002005212020&code=<5桁コード>&coordSys=1&format=shape&downloadType=5&datum=2011
- 役場の位置: 国土地理院 地理院地図Vector（ベクトルタイル experimental_bvmap、ズーム10）の symbol レイヤー
  （ftCode 1402＝市役所、1403＝町村役場）。必要: mapbox-vector-tile（pip install mapbox-vector-tile）。
出力: tools/data/m11_q2/admin.json
"""
import os, sys, io, json, math, time, struct, zipfile, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'data', 'm11_q2', 'admin.json')
GIS = ('https://www.e-stat.go.jp/gis/statmap-search/data?dlserveyId=A002005212020&code={}'
       '&coordSys=1&format=shape&downloadType=5&datum=2011')
VT = 'https://cyberjapandata.gsi.go.jp/xyz/experimental_bvmap/{}/{}/{}.pbf'
CACHE = os.environ.get('MVT_CACHE')  # 取得済みベクトルタイルの置き場（任意）
TOKACHI = {207: '帯広市', 631: '音更町', 632: '士幌町', 633: '上士幌町', 634: '鹿追町', 635: '新得町', 636: '清水町',
           637: '芽室町', 638: '中札内村', 639: '更別村', 641: '大樹町', 642: '広尾町', 643: '幕別町', 644: '池田町',
           645: '豊頃町', 646: '本別町', 647: '足寄町', 648: '陸別町', 649: '浦幌町'}


def get(url):
    for i in range(4):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                return r.read()
        except Exception:  # noqa
            if i == 3:
                raise
            time.sleep(3)


def shp_rings(b):
    """シェープファイル（ポリゴン）の各リングを経緯度の列で返す。"""
    rings, i = [], 100
    while i < len(b):
        _, clen = struct.unpack('>ii', b[i:i + 8])
        rec = b[i + 8:i + 8 + clen * 2]
        i += 8 + clen * 2
        if struct.unpack('<i', rec[:4])[0] != 5:
            continue
        nparts, npts = struct.unpack('<ii', rec[36:44])
        parts = list(struct.unpack(f'<{nparts}i', rec[44:44 + 4 * nparts])) + [npts]
        off = 44 + 4 * nparts
        pts = [struct.unpack('<2d', rec[off + 16 * k:off + 16 * k + 16]) for k in range(npts)]
        for a, c in zip(parts[:-1], parts[1:]):
            rings.append([(round(x, 5), round(y, 5)) for x, y in pts[a:c]])
    return rings


areas = {}
for code, nm in TOKACHI.items():
    z = zipfile.ZipFile(io.BytesIO(get(GIS.format(f'01{code}'))))
    shp = next(n for n in z.namelist() if n.endswith('.shp'))
    areas[nm] = shp_rings(z.read(shp))
    time.sleep(0.5)

# 役場の位置（ズーム10のベクトルタイル）
try:
    import mapbox_vector_tile as mvt
except ImportError:  # 作業用に別の場所へ入れた場合
    sys.path.insert(0, os.environ.get('MVT_PATH', ''))
    import mapbox_vector_tile as mvt


def tile(lon, lat, z):
    n = 2 ** z
    return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n


def unproj(xf, yf, z):
    n = 2 ** z
    return round(xf / n * 360 - 180, 6), round(math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * yf / n)))), 6)


ZS = 10
xa, ya = map(int, tile(142.45, 43.66, ZS))
xb, yb = map(int, tile(143.98, 42.05, ZS))
offices = {}
for x in range(xa, xb + 1):
    for y in range(ya, yb + 1):
        p = CACHE and os.path.join(CACHE, f'{ZS}_{x}_{y}.pbf')
        raw = open(p, 'rb').read() if p and os.path.exists(p) else get(VT.format(ZS, x, y))
        d = mvt.decode(raw, default_options={'y_coord_down': True})
        for f in d.get('symbol', {'features': []})['features']:
            pr = f['properties']
            if pr.get('ftCode') in (1402, 1403) and f['geometry']['type'] == 'Point':
                px, py = f['geometry']['coordinates']
                offices[pr.get('name')] = unproj(x + px / 4096, y + py / 4096, ZS)
SUF = {'帯広': '帯広市', '中札内': '中札内村', '更別': '更別村'}
offices = {SUF.get(k, k + '町'): v for k, v in offices.items() if SUF.get(k, k + '町') in areas}
assert len(offices) == 19, offices
json.dump({'source': 'e-Stat 統計GIS 境界データ（令和2年国勢調査 小地域、JGD2011経緯度）を市町村ごとに集めたもの。'
                     '役場の位置は国土地理院 地理院地図Vector（ズーム10、symbol ftCode 1402・1403）。',
           'areas': areas, 'offices': offices}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
print({k: (len(v), sum(len(r) for r in v)) for k, v in areas.items()})
print(offices)
