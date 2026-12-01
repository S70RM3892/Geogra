"""通し演習13 第2問（金沢市の地域調査）のデータを取得して保存する。

- 問1: 国勢調査 地域メッシュ統計（500mメッシュ、世界測地系）e-Stat 統計GIS
    2000年 statsId=T000386（男女別人口総数及び世帯総数）
    2020年 statsId=T001141（人口・年齢・世帯の基本集計。65歳以上人口を含む）
    https://www.e-stat.go.jp/gis/statmap-search/data?statsId=<ID>&code=5436&downloadType=2 （第1次メッシュ5436）
- 問2: 重ねるハザードマップ（disaportaldata.gsi.go.jp）の洪水浸水想定区域（想定最大規模）の浸水深と浸水継続時間、
       国土地理院 標高タイル（dem5a_png、5mメッシュ、ズーム15）の標高を、地点の周りで読み取る。
- 問4: 観光庁「宿泊旅行統計調査」年確定値 第2表（延べ宿泊者数、うち外国人延べ宿泊者数）e-Stat ファイル。
出力: tools/data/m13_q2_kanazawa.json
"""
import os, io, sys, csv, json, math, time, zipfile, urllib.request
from collections import Counter
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gsi_tiles as g  # noqa: E402

OUT = os.path.join(HERE, 'data', 'm13_q2_kanazawa.json')
MESH = 'https://www.e-stat.go.jp/gis/statmap-search/data?statsId={}&code=5436&downloadType=2'
DL = 'https://www.e-stat.go.jp/stat-search/file-download?statInfId={}&fileKind=0'
HZ = 'https://disaportaldata.gsi.go.jp/raster'


def get(url):
    for i in range(4):
        try:
            with urllib.request.urlopen(url, timeout=240) as r:
                return r.read()
        except Exception:  # noqa
            if i == 3:
                raise
            time.sleep(3)


# ───────── 問1: 500mメッシュ ─────────
def mesh_table(sid):
    z = zipfile.ZipFile(io.BytesIO(get(MESH.format(sid))))
    rows = list(csv.reader(io.StringIO(z.read(z.namelist()[0]).decode('cp932'))))
    return rows[0], {r[0]: r for r in rows[2:] if r and r[0]}


def mesh_bounds(c):
    """4次メッシュ（500m）コード → (西, 南, 東, 北)"""
    p, q, r, s = c[:4], c[4:6], c[6:8], int(c[8])
    lat = int(p[:2]) / 1.5 + int(q[0]) / 12 + int(r[0]) / 120 + (1 / 240 if s in (3, 4) else 0)
    lon = int(p[2:]) + 100 + int(q[1]) / 8 + int(r[1]) / 80 + (1 / 160 if s in (2, 4) else 0)
    return lon, lat, lon + 1 / 160, lat + 1 / 240


def num(x):
    try:
        return int(x)
    except ValueError:
        return None


def mesh_data():
    h00, t00 = mesh_table('T000386')
    h20, t20 = mesh_table('T001141')
    assert h00[1] == 'T000386001' and h20[4] == 'T001141001' and h20[22] == 'T001141019'
    W, S, E, N = 136.585, 36.505, 136.725, 36.625
    out = {}
    for k, r in t20.items():
        w, s, e, n = mesh_bounds(k)
        if not (W - 1e-9 <= w and e <= E + 1e-9 and S - 1e-9 <= s and n <= N + 1e-9):
            continue
        p0 = num(t00[k][1]) if k in t00 else 0
        out[k] = {'bbox': [round(w, 6), round(s, 6), round(e, 6), round(n, 6)], 'pop2000': p0,
                  'pop2020': num(r[4]), 'old2020': num(r[22]), 'hh2020': num(r[37]), 'htk': r[1]}
    return {'extent': [W, S, E, N], 'mesh': out}


# ───────── 問2: 浸水想定と標高 ─────────
LEG = {'shin': {(247, 245, 169): '0.5m未満', (255, 216, 192): '0.5〜3m', (255, 183, 183): '3〜5m', (255, 145, 145): '5〜10m',
                (242, 133, 201): '10〜20m', (220, 122, 220): '20m以上'},
       'kei': {(160, 210, 255): '12時間未満', (0, 65, 255): '12時間〜1日', (250, 245, 0): '1日〜3日', (255, 153, 0): '3日〜1週間',
               (255, 40, 0): '1週間〜2週間', (180, 0, 104): '2週間〜4週間', (96, 0, 96): '4週間以上'}}
LAY = {'shin': '01_flood_l2_shinsuishin_data', 'kei': '01_flood_l2_keizoku_data'}


def hazard(k, lon, lat, r=3, z=16):
    d = 0.004
    a = np.array(g.mosaic(LAY[k], z, lon - d, lat - d, lon + d, lat + d, base=HZ))
    px, py = g.to_px(lon, lat, z, lon - d, lat + d)
    p = a[int(py) - r:int(py) + r + 1, int(px) - r:int(px) + r + 1].reshape(-1, 4)
    return Counter(LEG[k].get(tuple(int(t) for t in q[:3]), '?') if q[3] > 0 else 'なし' for q in p).most_common()


def elev(lon, lat, r=1):
    z, d = 15, 0.004
    a = np.array(g.mosaic('dem5a_png', z, lon - d, lat - d, lon + d, lat + d).convert('RGBA')).astype(np.int64)
    x = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
    h = np.where(x < 2 ** 23, x, x - 2 ** 24) * 0.01
    h = np.where((x == 2 ** 23) | (a[..., 3] == 0), np.nan, h)
    px, py = g.to_px(lon, lat, z, lon - d, lat + d)
    return round(float(np.nanmedian(h[int(py) - r:int(py) + r + 1, int(px) - r:int(px) + r + 1])), 1)


Q2PTS = {'P': (136.6660, 36.5722), 'Q': (136.6500, 36.6195), 'R': (136.6440, 36.5800),
         # 参考（解説用）
         'kohrinbo': (136.6555, 36.5617), 'omicho': (136.6563, 36.5718), 'kenrokuen': (136.6626, 36.5620),
         'station': (136.6483, 36.5781)}


# ───────── 問4: 宿泊旅行統計 ─────────
SHUKU = {2012: '000031366564', 2013: '000031366563', 2014: '000031366518', 2015: '000031598485', 2016: '000031598486',
         2017: '000031958573', 2018: '000031958574', 2019: '000031962970'}


def shukuhaku():
    import pandas as pd
    out = {}
    for y, sid in SHUKU.items():
        b = get(DL.format(sid))
        eng = 'xlrd' if b[:4] == b'\xd0\xcf\x11\xe0' else 'openpyxl'
        d = pd.read_excel(io.BytesIO(b), sheet_name='第2表(年計)', header=None, engine=eng)
        fc = [c for c in range(d.shape[1]) if any('外国人' in str(d.iat[r, c]) for r in range(3, 6))][0]
        row = {}
        for r in range(d.shape[0]):
            nm = str(d.iat[r, 0]).strip()
            if nm.endswith('計') and ('月' in nm or '年' in nm):
                row['全国'] = [int(d.iat[r, 1]), int(d.iat[r, fc])]
            for k in ('石川県', '富山県', '福井県'):
                if nm.endswith(k):
                    row[k] = [int(d.iat[r, 1]), int(d.iat[r, fc])]
        out[y] = row
        print(y, row)
    return out


if __name__ == '__main__':
    data = {'q1': mesh_data()}
    print('meshes', len(data['q1']['mesh']))
    pts = {}
    for k, (lon, lat) in Q2PTS.items():
        pts[k] = {'lon': lon, 'lat': lat, 'elev': elev(lon, lat), 'shin': hazard('shin', lon, lat), 'kei': hazard('kei', lon, lat)}
        print(k, pts[k])
    data['q2'] = pts
    data['q4'] = shukuhaku()
    json.dump(data, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('wrote', OUT)
