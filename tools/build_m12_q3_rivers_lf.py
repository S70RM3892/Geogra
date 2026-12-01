"""国土地理院の地形分類ベクトルタイル（experimental_landformclassification1、z14、GeoJSON）を取得して保存する。
治水地形分類図（更新版）の範囲では、図式コード30xxxxx・40xxxxx・50xxxxxなどが入っている。
コードと分類名・色の対応は、同じサーバーの style.js（https://cyberjapandata.gsi.go.jp/xyz/experimental_landformclassification1/style.js）による。
build_m12_q3_rivers_maps.py は tile() でタイルを読む（キャッシュ: tools/gsi/cache/experimental_landformclassification1/14/）。
下の main は範囲内の地形分類をまとめて見るための補助（出力は大きいのでスクラッチに置く）。
使い方: python3 build_m12_q3_rivers_lf.py NAME W S E N OUTDIR
"""
import os, sys, json, math, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'data', 'm12_q3')
CACHE = os.path.join(HERE, 'gsi', 'cache', 'experimental_landformclassification1', '14')
os.makedirs(OUT, exist_ok=True)
os.makedirs(CACHE, exist_ok=True)
URL = 'https://cyberjapandata.gsi.go.jp/xyz/experimental_landformclassification1/14/{x}/{y}.geojson'


def deg2num(lon, lat, z):
    n = 2 ** z
    return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n


def tile(x, y):
    f = os.path.join(CACHE, f'{x}_{y}.geojson')
    if not os.path.exists(f):
        for i in range(3):
            try:
                data = urllib.request.urlopen(URL.format(x=x, y=y), timeout=40).read()
                break
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    data = b'{"type":"FeatureCollection","features":[]}'
                    break
                time.sleep(1 + i)
            except Exception:
                time.sleep(1 + i)
        else:
            raise RuntimeError((x, y))
        open(f, 'wb').write(data)
    return json.load(open(f, encoding='utf-8'))


if __name__ == '__main__':
    name = sys.argv[1]
    w, s, e, n = map(float, sys.argv[2:6])
    x0, y0 = deg2num(w, n, 14)
    x1, y1 = deg2num(e, s, 14)
    feats = []
    for x in range(int(x0), int(x1) + 1):
        for y in range(int(y0), int(y1) + 1):
            for f in tile(x, y)['features']:
                feats.append({'code': f['properties'].get('code'), 'geometry': f['geometry']})
    out = sys.argv[6] if len(sys.argv) > 6 else OUT
    json.dump({'bbox': [w, s, e, n], 'z': 14, 'source': URL, 'features': feats},
              open(os.path.join(out, f'lf_{name}.json'), 'w', encoding='utf-8'), separators=(',', ':'))
    print(name, len(feats))
