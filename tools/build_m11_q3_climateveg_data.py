"""通し演習11 第3問（気候と植生・土壌）のデータと画像を作る。
出力: tools/data/m11_q3_climateveg.json, tools/data/m11_q3/fuji_map.png
- World Bank API（WDI）: 年降水量、耕地率、樹園地率、農地率、灌漑率、森林率、人口密度
- 総務省統計局『世界の統計2026』表1-4（世界の主な都市の気象、1991〜2020年平均値）
- 総務省統計局『日本統計年鑑 令和8年（第76回）』表1-10（気象官署別の平年値 1991〜2020年。資料は気象庁）
  表8-6（都道府県別耕地面積 令和6年。資料は農林水産省）
- 大気上端の日射量: 天文計算（Spencer 1971 の赤緯・離心率の式、太陽定数 1361 W/m2）
- 地理院タイル dem_png（標高）・hillshademap（陰影起伏図）
gsi_tiles.py は読むだけ（mosaic/to_px を使う）。
"""
import os, sys, json, math, io, urllib.request
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gsi_tiles as g

IMG = os.path.join(HERE, 'data', 'm11_q3')
os.makedirs(IMG, exist_ok=True)
FONT = '/usr/share/fonts/opentype/ipafont-mincho/ipam.ttf'
if not os.path.exists(FONT):
    FONT = '/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf'
F = lambda s: ImageFont.truetype(FONT, s)
OUT = {'source': {
    'wb': 'https://api.worldbank.org/v2/country/{ISO3}/indicator/{code}?format=json&date=1990:2023',
    'nenkan_1_10': 'https://www.stat.go.jp/data/nenkan/76nenkan/zuhyou/y760110000.xlsx',
    'nenkan_8_6': 'https://www.stat.go.jp/data/nenkan/76nenkan/zuhyou/y760806000.xlsx',
    'sekai_1_4': 'https://www.stat.go.jp/data/sekai/zuhyou/01.xlsx',
    'gsi': 'https://cyberjapandata.gsi.go.jp/xyz/{dem_png,hillshademap}',
    'insolation': 'computed: Spencer (1971) declination & eccentricity, S0=1361 W/m2',
    'retrieved': '2026-11-30'}}

# ---------- World Bank ----------
WB_IND = {'prcp': 'AG.LND.PRCP.MM', 'arable': 'AG.LND.ARBL.ZS', 'perm': 'AG.LND.CROP.ZS', 'agri': 'AG.LND.AGRI.ZS',
          'irrig': 'AG.LND.IRIG.AG.ZS', 'forest': 'AG.LND.FRST.ZS', 'dens': 'EN.POP.DNST'}
WB_C = ['UKR', 'PAK', 'AUS', 'BGD', 'IDN', 'MYS']
wb = {c: {} for c in WB_C}
for k, code in WB_IND.items():
    url = f'https://api.worldbank.org/v2/country/{";".join(WB_C)}/indicator/{code}?format=json&date=1990:2023&per_page=2000'
    j = json.loads(urllib.request.urlopen(url, timeout=60).read())
    for r in j[1]:
        if r['value'] is not None:
            wb[r['countryiso3code']].setdefault(k, {})[r['date']] = r['value']
OUT['wb'] = wb

# ---------- 日本統計年鑑 ----------
def xlsx(url):
    return openpyxl.load_workbook(io.BytesIO(urllib.request.urlopen(url, timeout=60).read()), data_only=True).worksheets[0]

ws = xlsx(OUT['source']['nenkan_1_10'])
normals = {}
for r in ws.iter_rows(min_row=11, max_row=ws.max_row, values_only=True):
    r = list(r)
    if not isinstance(r[0], int):
        continue
    t = r[4:16]; p = r[22:34]
    wi = sum(x - 5 for x in t if x > 5)
    ci = -sum(5 - x for x in t if x < 5)
    normals[r[1]] = {'t_year': r[3], 't': t, 'p_year': r[21], 'p': p, 'wi': round(wi, 1), 'ci': round(ci, 1)}
OUT['normals_1991_2020'] = normals

ws = xlsx(OUT['source']['nenkan_8_6'])
land = {}
for r in ws.iter_rows(min_row=10, max_row=60, values_only=True):
    r = [c for c in r if c is not None]
    if len(r) >= 8 and isinstance(r[2], (int, float)):
        land[r[0]] = {'total_ha': r[2], 'paddy_ha': r[5], 'field_ha': r[6], 'rate_pct': r[7]}
OUT['cultivated_2024'] = land

# 世界の統計2026 表1-4（気象、1991〜2020年平均値）
wb14 = openpyxl.load_workbook(io.BytesIO(urllib.request.urlopen(OUT['source']['sekai_1_4'], timeout=60).read()), data_only=True)['1-4']
world = {}
for r in wb14.iter_rows(min_row=7, values_only=True):
    r = list(r)
    if isinstance(r[1], str) and isinstance(r[7], (int, float)):
        world[r[1].strip()] = {'country': (r[0] or '').strip(), 't_max': r[2], 'm_max': r[3], 't_min': r[4], 'm_min': r[5],
                               't_year_8110': r[6], 't_year': r[7], 'p_year': r[8]}
OUT['world_cities_1991_2020'] = world

# ---------- 大気上端の日射量（日平均, W/m2） ----------
def insol(lat, doy, S0=1361.0):
    G = 2 * math.pi * (doy - 1) / 365
    dec = (0.006918 - 0.399912 * math.cos(G) + 0.070257 * math.sin(G) - 0.006758 * math.cos(2 * G)
           + 0.000907 * math.sin(2 * G) - 0.002697 * math.cos(3 * G) + 0.00148 * math.sin(3 * G))
    e0 = (1.000110 + 0.034221 * math.cos(G) + 0.001280 * math.sin(G) + 0.000719 * math.cos(2 * G)
          + 0.000077 * math.sin(2 * G))
    phi = math.radians(lat)
    x = -math.tan(phi) * math.tan(dec)
    h0 = math.pi if x <= -1 else (0.0 if x >= 1 else math.acos(x))
    return S0 / math.pi * e0 * (h0 * math.sin(phi) * math.sin(dec) + math.cos(phi) * math.cos(dec) * math.sin(h0))

OUT['insolation'] = {str(lat): [round(insol(lat, d), 1) for d in range(1, 366)] for lat in (0, 35, 70, 80, -80)}

# ---------- 富士山の南斜面の断面（地理院 dem_png z14） ----------
def gsi_dem(z, w, s, e, n):
    a = np.array(g.mosaic('dem_png', z, w, s, e, n).convert('RGBA')).astype(np.int64)
    x = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
    h = np.where(x < 2 ** 23, x, x - 2 ** 24) * 0.01
    return np.where((x == 2 ** 23) | (a[..., 3] == 0), np.nan, h)

W, S, E, N = 138.55, 35.08, 138.85, 35.42
Z = 14
H = gsi_dem(Z, W, S, E, N)
iy, ix = np.unravel_index(np.nanargmax(H), H.shape)
# 画素位置を経緯度に戻す
def px2ll(px, py, z=Z):
    x0, y0 = g.deg2num(W, N, z)
    n = 2 ** z
    X, Y = x0 + px / 256, y0 + py / 256
    lon = X / n * 360 - 180
    lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * Y / n))))
    return lon, lat
top = tuple(float(v) for v in px2ll(ix + 0.5, iy + 0.5))
OUT['fuji_top'] = {'lon': round(top[0], 5), 'lat': round(top[1], 5), 'h': round(float(H[iy, ix]), 1)}
# 山頂から南南西へ海岸まで（方位 200度）
az = math.radians(200)
pts = []
for i in range(0, 801):
    dkm = i * 0.05
    lat = top[1] + (dkm * math.cos(az)) / 111.0
    lon = top[0] + (dkm * math.sin(az)) / (111.0 * math.cos(math.radians(top[1])))
    x, y = g.to_px(lon, lat, Z, W, N)
    v = H[int(round(y)) - 1:int(round(y)) + 2, int(round(x)) - 1:int(round(x)) + 2]
    hv = float(np.nanmean(v)) if np.isfinite(v).any() else float('nan')
    if not math.isfinite(hv):
        break
    pts.append({'d': round(dkm, 2), 'lon': round(lon, 5), 'lat': round(lat, 5), 'h': round(hv, 1)})
    if i > 20 and hv <= 0.5:
        break
OUT['fuji_profile'] = pts  # d は山頂からの距離（km）

# 陰影起伏図と線
Zm = 12
mw, ms, me, mn = 138.55, 35.08, 138.90, 35.45
im = g.mosaic('hillshademap', Zm, mw, ms, me, mn).convert('RGB').convert('L').convert('RGB')
sc = 330 / im.size[0]
im = im.resize((330, round(im.size[1] * sc)), Image.LANCZOS)
OUT['fuji_map'] = {'z': Zm, 'w': mw, 's': ms, 'e': me, 'n': mn, 'size': im.size, 'scale': sc}  # 線と記号はページ側で重ねる
im.save(os.path.join(IMG, 'fuji_map.png'))

json.dump(OUT, open(os.path.join(HERE, 'data', 'm11_q3_climateveg.json'), 'w'), ensure_ascii=False, indent=1)
print('top', OUT['fuji_top'], 'profile len', len(pts), pts[-1], 'map', im.size)
