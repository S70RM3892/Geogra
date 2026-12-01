"""通し演習12 第2問（岡山県南部：児島湾干拓地と倉敷・水島）のデータを取得して保存する。
- 経済産業省「2020年工業統計調査」地域別統計表 3.市区町村別産業中分類別統計表（2019年実績、従業者4人以上）
  e-Stat statInfId=000032115235（xls）。倉敷市（33202）の業種別 事業所数・従業者数・製造品出荷額等・粗付加価値額。
- 国土地理院 標高タイル（dem5a_png、5mメッシュ、ズーム15）から地点の標高。
- 重ねるハザードマップ（disaportaldata.gsi.go.jp）の洪水浸水想定区域（想定最大規模）の浸水深・浸水継続時間、
  津波浸水想定の浸水深を、地点の周り7×7画素（ズーム13）で読み取る。
出力: tools/data/m12_q2_okayama.json
xlrd が必要（pip install xlrd）。
"""
import os, io, sys, json, math, time, urllib.request
from collections import Counter
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gsi_tiles as g  # noqa: E402

OUT = os.path.join(HERE, 'data', 'm12_q2_okayama.json')
DL = 'https://www.e-stat.go.jp/stat-search/file-download?statInfId={}&fileKind={}'
HZ = 'https://disaportaldata.gsi.go.jp/raster'


def get(url):
    for i in range(4):
        try:
            with urllib.request.urlopen(url, timeout=180) as r:
                return r.read()
        except Exception:  # noqa
            if i == 3:
                raise
            time.sleep(3)


def industry():
    import xlrd
    b = xlrd.open_workbook(file_contents=get(DL.format('000032115235', 4)))
    s = b.sheet_by_name('3000')
    out = {}
    for r in range(s.nrows):
        v = s.row_values(r)
        if str(v[1]).strip() == '33202':  # 倉敷市
            num = lambda x: x if isinstance(x, float) else None  # 'X' は秘匿
            out[str(v[3]).strip()] = {'name': v[4], 'year': v[5], 'est': num(v[6]), 'emp': num(v[9]),
                                      'ship': num(v[12]), 'va': num(v[13])}
    return out


# 標高（dem5a, z15）
def dem_point(lon, lat, r=4):
    z = 15
    tx, ty = g.deg2num(lon, lat, z)
    w = (math.floor(tx) - 1) / 2 ** z * 360 - 180
    e = (math.floor(tx) + 2) / 2 ** z * 360 - 180
    n = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * (math.floor(ty) - 1) / 2 ** z))))
    s = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * (math.floor(ty) + 2) / 2 ** z))))
    a = np.array(g.mosaic('dem5a_png', z, w, s, e, n).convert('RGBA')).astype(np.int64)
    x = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
    h = np.where(x < 2 ** 23, x, x - 2 ** 24) * 0.01
    h = np.where((x == 2 ** 23) | (a[..., 3] == 0), np.nan, h)
    px, py = g.to_px(lon, lat, z, w, n)
    px, py = int(px), int(py)
    return round(float(np.nanmedian(h[py - r:py + r + 1, px - r:px + r + 1])), 2)


LEG = {
    'shin': {(247, 245, 169): '0.5m未満', (255, 216, 192): '0.5〜3m', (255, 183, 183): '3〜5m', (255, 145, 145): '5〜10m',
             (242, 133, 201): '10〜20m', (220, 122, 220): '20m以上'},
    'kei': {(160, 210, 255): '12時間未満', (0, 65, 255): '12時間〜1日', (250, 245, 0): '1日〜3日', (255, 153, 0): '3日〜1週間',
            (255, 40, 0): '1週間〜2週間', (180, 0, 104): '2週間〜4週間', (96, 0, 96): '4週間以上'},
    'tsu': {(255, 255, 179): '0.3m未満', (247, 245, 169): '0.3〜0.5m', (248, 225, 166): '0.5〜1m', (255, 216, 192): '1〜3m',
            (255, 183, 183): '3〜5m', (255, 145, 145): '5〜10m', (242, 133, 201): '10〜20m'},
}
LAYER = {'shin': '01_flood_l2_shinsuishin_data', 'kei': '01_flood_l2_keizoku_data', 'tsu': '04_tsunami_newlegend_data'}


def hazard_point(k, lon, lat, r=3):
    z = 13
    w, e, s, n = lon - 0.02, lon + 0.02, lat - 0.02, lat + 0.02
    a = np.array(g.mosaic(LAYER[k], z, w, s, e, n, base=HZ).convert('RGBA'))
    px, py = g.to_px(lon, lat, z, w, n)
    p = a[int(py) - r:int(py) + r + 1, int(px) - r:int(px) + r + 1].reshape(-1, 4)
    c = Counter(LEG[k].get(tuple(int(t) for t in q[:3]), '?') if q[3] > 0 else 'なし' for q in p)
    return c.most_common()


# 問1の地点（児島湾干拓地）と問3の地点（水島）
PTS = {
    # 問1: ア＝西部の干拓地（0〜1m）、イ＝児島湖の北岸の干拓地（−1m未満）、ウ＝児島湖の南東岸の干拓地（東七区、−1〜0m）
    'q1_a': (133.867, 34.583), 'q1_i': (133.912, 34.586), 'q1_u': (133.936, 34.553),
    # 問3（図3にのみ示す。1960年代の写真での土地利用は、空中写真 ort_old10 のズーム17で目視確認）
    'q3_P': (133.7524, 34.5396),  # 1960年代: 耕地（中央北部）
    'q3_Q': (133.7464, 34.5137),  # 1960年代: 建物がほとんどない造成地
    'q3_R': (133.7216, 34.5376),  # 1960年代: 耕地（北西部）
    'q3_S': (133.7125, 34.5050),  # 1960年代: 海
}

if __name__ == '__main__':
    data = {'industry_kurashiki_2019': industry(), 'points': {}}
    for nm, (lon, lat) in PTS.items():
        d = {'lon': lon, 'lat': lat, 'elev': dem_point(lon, lat)}
        if nm.startswith('q1'):
            for k in LAYER:
                d[k] = hazard_point(k, lon, lat)
        data['points'][nm] = d
        print(nm, d)
    json.dump(data, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    k = data['industry_kurashiki_2019']
    T = k['00']
    for code in ['17', '22', '11', '16', '31']:
        v = k[code]
        print(code, v['name'], 'emp%', round(v['emp'] / T['emp'] * 100, 1), 'ship%', round(v['ship'] / T['ship'] * 100, 1),
              'va%', round(v['va'] / T['va'] * 100, 1))
