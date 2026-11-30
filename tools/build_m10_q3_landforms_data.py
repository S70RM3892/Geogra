"""通し演習10 第3問（世界の大地形と火山・地震）のデータと画像を作る。
標高: AWS Terrain Tiles (terrarium)。日本の陰影起伏図・標高: 地理院タイル (hillshademap, dem_png)。
出力: tools/data/m10_q3_landforms.json, tools/data/m10_q3/*.png
gsi_tiles.py は読むだけ（mosaic/to_px/deg2num を使う）。
"""
import os, sys, json, math
from collections import deque
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gsi_tiles as g

AWS = 'https://elevation-tiles-prod.s3.amazonaws.com'
IMG = os.path.join(HERE, 'data', 'm10_q3')
os.makedirs(IMG, exist_ok=True)
FONT = '/usr/share/fonts/opentype/ipafont-mincho/ipam.ttf'
if not os.path.exists(FONT):
    FONT = '/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf'
F = lambda s: ImageFont.truetype(FONT, s)
OUT = {'source': {'terrarium': AWS + '/terrarium/{z}/{x}/{y}.png (AWS Terrain Tiles; SRTM, GMTED, ETOPO1 など)',
                  'gsi': 'https://cyberjapandata.gsi.go.jp/xyz/{hillshademap,dem_png}',
                  'borders': 'world-atlas countries-50m (Natural Earth)', 'retrieved': '2026-11-30'}}

def terr(z, w, s, e, n):
    a = np.array(g.mosaic('terrarium', z, w, s, e, n, base=AWS)).astype(np.float64)
    h = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    h[a[..., 3] == 0] = np.nan
    return h

def gsi_dem(z, w, s, e, n):
    a = np.array(g.mosaic('dem_png', z, w, s, e, n).convert('RGBA')).astype(np.int64)
    x = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
    h = np.where(x < 2 ** 23, x, x - 2 ** 24) * 0.01
    return np.where((x == 2 ** 23) | (a[..., 3] == 0), np.nan, h)

def sample_line(h, z, w, n, pts, agg=np.nanmean):
    out = []
    for lon, lat in pts:
        x, y = g.to_px(lon, lat, z, w, n)
        xi, yi = int(round(x)), int(round(y))
        out.append(round(float(agg(h[max(0, yi - 1):yi + 2, max(0, xi - 1):xi + 2])), 1))
    return out

def hillshade(h, cell, zf=1.0, az=315, alt=45):
    h = np.nan_to_num(h, nan=0.0) * zf
    gy, gx = np.gradient(h, cell)          # gy: 画像の下向き（南）への変化
    dzdx, dzdy = gx, -gy                    # 東向き・北向きの傾き
    slope = np.arctan(np.hypot(dzdx, dzdy))
    aspect = np.arctan2(dzdy, -dzdx)
    zen = np.radians(90 - alt); azm = np.radians(360 - az + 90) % (2 * np.pi)
    return np.clip(np.cos(zen) * np.cos(slope) + np.sin(zen) * np.sin(slope) * np.cos(azm - aspect), 0, 1)

def label(d, x, y, t, size=26):
    f = F(size); bb = d.textbbox((x, y), t, font=f)
    d.rectangle((bb[0] - 5, bb[1] - 4, bb[2] + 5, bb[3] + 4), fill='white', outline='black', width=2)
    d.text((x, y), t, font=f, fill='black')

def scalebar(d, x, y, px, text, size=18):
    f = F(size)
    d.rectangle((x - 8, y - 30, x + px + 50, y + 12), fill='white')
    d.line((x, y, x + px, y), fill='black', width=4)
    for xx in (x, x + px):
        d.line((xx, y - 9, xx, y + 5), fill='black', width=3)
    d.text((x - 4, y - 30), '0', font=f, fill='black')
    d.text((x + px - 10, y - 30), text, font=f, fill='black')

def north(d, x, y, size=20):
    d.rectangle((x - 16, y - 6, x + 16, y + 52), fill='white', outline='black', width=1)
    d.polygon([(x, y), (x - 9, y + 26), (x, y + 19), (x + 9, y + 26)], fill='black')
    d.text((x - 7, y + 28), 'N', font=F(size), fill='black')

# ---------------- 問1: 700km の東西断面 4本 ----------------
L = 700.0
def eline(lat, lon0):
    return [lon0, lat, lon0 + L / (111.32 * math.cos(math.radians(lat))), lat]
# A: ノルウェー北部の海岸（ボーデー付近）からスウェーデン・フィンランドの内陸へ。東端も内陸になり、線Bと両端の型がそろう。
# C: アルプス山脈（レマン湖付近からスロベニア・オーストリア国境付近まで）。
Q1 = {'A_scandinavia': eline(67.2, 14.0), 'B_deccan': eline(18.0, 72.85),
      'C_alps': eline(46.5, 6.7), 'D_eastaus': eline(-30.3, 145.85)}
OUT['q1'] = {}
for k, (lon0, lat, lon1, _) in Q1.items():
    z = 9
    h = terr(z, lon0 - 0.05, lat - 0.05, lon1 + 0.05, lat + 0.05)
    pts = [(lon0 + (lon1 - lon0) * t, lat) for t in np.linspace(0, 1, 141)]
    OUT['q1'][k] = {'lon0': round(lon0, 3), 'lon1': round(lon1, 3), 'lat': lat, 'km': L,
                    'prof': sample_line(h, z, lon0 - 0.05, lat + 0.05, pts)}
    print('q1', k, round(lon1, 2), max(OUT['q1'][k]['prof']))

# ---------------- 問2: 60km 四方の陰影図 3枚 ----------------
Q2 = {'zagros': (52.85, 28.8, 1.0), 'appalachian': (-77.3, 40.75, 3.0), 'shield': (-75.5, 47.3, 4.0)}
OUT['q2'] = {}
for k, (lon, lat, zf) in Q2.items():
    z, half = 11, 30.0
    dlat = half / 111.0; dlon = half / (111.32 * math.cos(math.radians(lat)))
    h = terr(z, lon - dlon, lat - dlat, lon + dlon, lat + dlat)
    cell = 156543.03 * math.cos(math.radians(lat)) / 2 ** z
    hs = hillshade(h, cell, zf=zf)
    im = Image.fromarray((60 + hs * 195).astype(np.uint8)).resize((300, 300), Image.LANCZOS)
    im.save(os.path.join(IMG, f'q2_{k}.png'))
    OUT['q2'][k] = {'lon': lon, 'lat': lat, 'half_km': half, 'z': z, 'zf': zf,
                    'min': round(float(np.nanmin(h))), 'max': round(float(np.nanmax(h))),
                    'p5': round(float(np.nanpercentile(h, 5))), 'p95': round(float(np.nanpercentile(h, 95)))}
    print('q2', k, OUT['q2'][k])

# ---------------- 問3: 東北日本と伊豆諸島を横切る東西の断面（海底を含む） ----------------
# X–Y: 岩手山の山頂を通る北緯39.852度。V–W: 三宅島（雄山）の山頂を通る北緯34.08度。
# 火山の位置は国土地理院の山岳標高一覧などの山頂の緯度経度。断面の横軸の長さはわざと変えてある（図の注に明記）。
Q3 = {'tohoku': (39.852, 139.5, 145.0, 141.001), 'izu': (34.08, 139.0, 142.3, 139.529)}
OUT['q3'] = {}
for k3, (lat, w, e, vlon) in Q3.items():
    z = 10
    h = terr(z, w - 0.02, lat - 0.04, e + 0.02, lat + 0.04)
    lons = np.linspace(w, e, 221)
    prof = sample_line(h, z, w - 0.02, lat + 0.04, [(lo, lat) for lo in lons], agg=np.nanmax)
    kx = 111.32 * math.cos(math.radians(lat))
    km = [round((lo - w) * kx, 1) for lo in lons]
    iV = int(np.argmin(np.abs(lons - vlon))); iT = int(np.nanargmin(prof))
    OUT['q3'][k3] = {'lat': lat, 'w': w, 'e': e, 'km': km, 'prof': prof,
                     'V': {'i': iV, 'km': km[iV], 'h': max(prof[iV - 2:iV + 3])},
                     'trench': {'i': iT, 'km': km[iT], 'h': prof[iT], 'lon': round(float(lons[iT]), 3)},
                     'dist_trench_volcano_km': round(km[iT] - km[iV], 1)}
    print('q3', k3, OUT['q3'][k3]['V'], OUT['q3'][k3]['trench'], 'dist', OUT['q3'][k3]['dist_trench_volcano_km'], 'len', km[-1])

# ---------------- 問4: ハワイ諸島 ----------------
w4, s4, e4, n4 = -160.6, 18.7, -154.6, 22.5
z4 = 10
h = terr(z4, w4, s4, e4, n4)
land = h > 0
lab = np.zeros(h.shape, np.int32); k = 0; isl = []
H, W = h.shape
for y in range(H):
    row = land[y]
    for x in np.nonzero(row & (lab[y] == 0))[0]:
        if lab[y, x]: continue
        k += 1; q = deque([(y, x)]); lab[y, x] = k; cells = []
        while q:
            cy, cx = q.popleft(); cells.append((cy, cx))
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ny, nx = cy + dy, cx + dx
                if 0 <= ny < H and 0 <= nx < W and land[ny, nx] and lab[ny, nx] == 0:
                    lab[ny, nx] = k; q.append((ny, nx))
        if len(cells) > 5000:
            ys, xs = map(np.array, zip(*cells)); hv = h[ys, xs]; i = int(np.argmax(hv))
            lon = w4 + (xs.mean() / W) * (e4 - w4)
            isl.append({'lon_c': round(float(lon), 2), 'max': round(float(hv.max())), 'px': [int(xs.mean()), int(ys.mean())], 'peak_px': [int(xs[i]), int(ys[i])]})
isl.sort(key=lambda r: r['lon_c'])
names = {0: 'kauai', 1: 'oahu', 2: 'molokai', 3: 'lanai', 4: 'maui', 5: 'hawaii'}
for r in isl: print('q4 island', r)
OUT['q4'] = {'islands': isl}
# 地図画像: 陸は陰影（灰色）、海は白に近い濃淡、海岸線は黒
cell = 156543.03 * math.cos(math.radians(20.5)) / 2 ** z4
hs = hillshade(np.where(land, h, 0), cell, zf=1.5)
sea = np.clip(np.nan_to_num(-h, nan=0) / 6000, 0, 1)
rgb = np.where(land, 60 + hs * 140, 255 - sea * 28).astype(np.uint8)
im = Image.fromarray(rgb).convert('RGB')
coast = Image.fromarray((land.astype(np.uint8) * 255)).filter(__import__('PIL.ImageFilter', fromlist=['x']).FIND_EDGES)
im.paste((0, 0, 0), mask=coast.point(lambda v: 255 if v > 0 else 0))
sc = 640 / im.width
im = im.resize((640, int(im.height * sc)), Image.LANCZOS)
d = ImageDraw.Draw(im)
mpp = cell / sc
# 記号（第3版）: 火山の位置を▲で示す。K=キラウエア（現在も噴火、ホットスポットのほぼ真上）、
# J=ワイアナエ火山（オアフ島西部、最高地点カアラ山）、L=カウアイ島の火山（最高地点カワイキニ）。
# 位置は国土地理院・USGSの地形図にある山頂の緯度経度（概数）。標高データ上で山頂に当たることを確かめる。
VOL = {'K': (-155.283, 19.406), 'J': (-158.143, 21.507), 'L': (-159.497, 22.058)}
LOFF = {'K': (16, -16), 'J': (-44, -40), 'L': (14, -44)}
def tri(d, x, y, r=9):
    d.polygon([(x, y - r), (x - r, y + r * 0.8), (x + r, y + r * 0.8)], fill='black', outline='white')
for t, (lo, la) in VOL.items():
    px, py = g.to_px(lo, la, z4, w4, n4)
    tri(d, px * sc, py * sc)
    label(d, px * sc + LOFF[t][0], py * sc + LOFF[t][1], t, 26)
scalebar(d, 24, im.height - 22, int(100000 / mpp), '100km')
north(d, im.width - 34, 12)
d.rectangle((0, 0, im.width - 1, im.height - 1), outline='black', width=2)
im.save(os.path.join(IMG, 'q4_map.png'))
def gc(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[1], a[0], b[1], b[0]))
    return 2 * 6371 * math.asin(math.sqrt(math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2))
vh = {}
for t, (lo, la) in VOL.items():
    px, py = g.to_px(lo, la, z4, w4, n4); xi, yi = int(round(px)), int(round(py))
    vh[t] = round(float(np.nanmax(h[yi - 3:yi + 4, xi - 3:xi + 4])))
dKL, dKJ, dJL = gc(VOL['K'], VOL['L']), gc(VOL['K'], VOL['J']), gc(VOL['J'], VOL['L'])
proj = (dKJ ** 2 + dKL ** 2 - dJL ** 2) / (2 * dKL)
OUT['q4']['volcano_lonlat'] = VOL
OUT['q4']['volcano_h_dem'] = vh
OUT['q4']['dist_km'] = {'KL': round(dKL), 'KJ': round(dKJ), 'JL': round(dJL), 'J_proj_on_KL': round(proj), 'J_offset': round(math.sqrt(max(0, dKJ ** 2 - proj ** 2)))}
OUT['q4']['scale_px_100km'] = int(100000 / mpp)
OUT['q4']['ages_used'] = {'L_shield_Ma': [5.6, 5.0], 'K': 'active (Kilauea)', 'J_waianae_shield_Ma_ref': [3.9, 3.5]}
OUT['q4']['speed_cm_per_yr'] = [round(dKL * 1e5 / 5.6e6, 1), round(dKL * 1e5 / 5.0e6, 1)]
OUT['q4']['J_pred_Ma'] = [round(proj / dKL * 5.0, 2), round(proj / dKL * 5.6, 2)]
print('q4', OUT['q4']['volcano_h_dem'], OUT['q4']['dist_km'], OUT['q4']['speed_cm_per_yr'], OUT['q4']['J_pred_Ma'])

# ---------------- 問5: 大陸の高度分布（累積） ----------------
import subprocess
cont = json.loads(subprocess.check_output(['node', '-e', r'''
const t=require('./node_modules/world-atlas/countries-50m.json');const {feature}=require('topojson-client');
const f=feature(t,t.objects.countries);
const AF="Algeria,Angola,Benin,Botswana,Burkina Faso,Burundi,Cameroon,Cabo Verde,Central African Rep.,Chad,Comoros,Congo,Dem. Rep. Congo,Côte d'Ivoire,Djibouti,Egypt,Eq. Guinea,Eritrea,eSwatini,Ethiopia,Gabon,Gambia,Ghana,Guinea,Guinea-Bissau,Kenya,Lesotho,Liberia,Libya,Madagascar,Malawi,Mali,Mauritania,Mauritius,Morocco,W. Sahara,Mozambique,Namibia,Niger,Nigeria,Rwanda,São Tomé and Principe,Senegal,Seychelles,Sierra Leone,Somalia,Somaliland,South Africa,S. Sudan,Sudan,Tanzania,Togo,Tunisia,Uganda,Zambia,Zimbabwe".split(',');
const SA='Argentina,Bolivia,Brazil,Chile,Colombia,Ecuador,Guyana,Paraguay,Peru,Suriname,Uruguay,Venezuela,Falkland Is.'.split(',');
const NA=['Canada','United States of America','Mexico','Guatemala','Belize','Honduras','El Salvador','Nicaragua','Costa Rica','Panama'];
const sets={africa:AF,samerica:SA,namerica:NA,japan:['Japan']};const out={};
for(const [k,names] of Object.entries(sets)){out[k]=[];for(const n of names){const ft=f.features.find(x=>x.properties.name===n);
 const polys=ft.geometry.type==='Polygon'?[ft.geometry.coordinates]:ft.geometry.coordinates;
 for(const p of polys){const r=p[0];const cx=r.reduce((a,b)=>a+b[0],0)/r.length,cy=r.reduce((a,b)=>a+b[1],0)/r.length;
  if(k==='namerica'&&((n==='United States of America'&&cx<-150&&cy<30)||cx>0))continue; /* ハワイ州と日付変更線の西の島を除く */
  out[k].push(p);}}}
const fr=f.features.find(x=>x.properties.name==='France');for(const p of fr.geometry.coordinates){const r=p[0];
 const cx=r.reduce((a,b)=>a+b[0],0)/r.length,cy=r.reduce((a,b)=>a+b[1],0)/r.length;if(cx>-56&&cx<-50&&cy>1&&cy<7)out.samerica.push(p);}
process.stdout.write(JSON.stringify(out));'''], cwd=HERE))
OUT['q5'] = {}
for key, z in [('africa', 6), ('samerica', 6), ('namerica', 6), ('japan', 8)]:
    polys = cont[key]
    lons = [p[0] for poly in polys for p in poly[0]]; lats = [p[1] for poly in polys for p in poly[0]]
    w, s, e, n = min(lons), min(lats), max(lons), max(lats)
    h = terr(z, w, s, e, n)
    mask = Image.new('L', (h.shape[1], h.shape[0]), 0); dm = ImageDraw.Draw(mask)
    for poly in polys:
        for ri, ring in enumerate(poly):
            pp = [g.to_px(lo, la, z, w, n) for lo, la in ring if lo >= w - 1]
            if len(pp) > 2: dm.polygon(pp, fill=255 if ri == 0 else 0)
    m = np.array(mask) > 0
    _, y0 = g.deg2num(w, n, z)
    ys = np.arange(h.shape[0])
    lat_row = np.degrees(np.arctan(np.sinh(np.pi * (1 - 2 * (y0 * 256 + ys + 0.5) / (256 * 2 ** z)))))
    wt = np.repeat((np.cos(np.radians(lat_row)) ** 2)[:, None], h.shape[1], axis=1)
    hv, wv = h[m], wt[m]; ok = ~np.isnan(hv); hv, wv = hv[ok], wv[ok]
    order = np.argsort(-hv); hsrt, cum = hv[order], np.cumsum(wv[order]) / wv.sum() * 100
    curve = [round(float(np.interp(p, cum, hsrt))) for p in np.arange(0.5, 100.01, 0.5)]
    cls = {}
    for lo, hi in [(-1e9, 200), (200, 500), (500, 1000), (1000, 2000), (2000, 3000), (3000, 1e9)]:
        cls[f'{int(max(lo, -1))}-{int(min(hi, 99999))}'] = round(float(wv[(hv >= lo) & (hv < hi)].sum() / wv.sum() * 100), 1)
    OUT['q5'][key] = {'z': z, 'area_km2': round(float(wv.sum() * (156543.03 / 2 ** z) ** 2 / 1e6)),
                      'mean': round(float((hv * wv).sum() / wv.sum())), 'pct': list(np.arange(0.5, 100.01, 0.5).round(1).tolist()),
                      'curve': curve, 'classes': cls, 'max': round(float(hsrt[0])),
                      'at': {str(p): round(float(np.interp(p, cum, hsrt))) for p in (0.1, 0.5, 1, 2, 5, 10, 20, 30, 40, 50, 60, 70, 80, 90, 95)}}
    print('q5', key, OUT['q5'][key]['area_km2'], OUT['q5'][key]['mean'], cls)

# ---------------- 問6: 阿蘇（地理院タイル） ----------------
w6, s6, e6, n6 = 130.78, 32.74, 131.32, 33.10
z6 = 12
hs6 = g.mosaic('hillshademap', z6, w6, s6, e6, n6).convert('L')
h6 = gsi_dem(z6, w6, s6, e6, n6)
lat6, X6, Y6 = 32.95, 130.80, 131.30
pts6 = [(X6 + (Y6 - X6) * t, lat6) for t in np.linspace(0, 1, 121)]
prof6 = sample_line(h6, z6, w6, n6, pts6)
km6 = (Y6 - X6) * 111.32 * math.cos(math.radians(lat6))
mpp6 = 156543.03 * math.cos(math.radians(32.92)) / 2 ** z6
sc6 = 640 / hs6.width
im6 = hs6.resize((640, int(hs6.height * sc6)), Image.LANCZOS).convert('RGB')
d6 = ImageDraw.Draw(im6)
xa, ya = g.to_px(X6, lat6, z6, w6, n6); xb, yb = g.to_px(Y6, lat6, z6, w6, n6)
xa, ya, xb, yb = xa * sc6, ya * sc6, xb * sc6, yb * sc6
d6.line((xa, ya, xb, yb), fill='black', width=3)
label(d6, xa + 4, ya - 40, 'X'); label(d6, xb - 30, yb - 40, 'Y')
scalebar(d6, 24, im6.height - 22, int(5000 / (mpp6 / sc6)), '5km')
north(d6, im6.width - 34, 12)
d6.rectangle((0, 0, im6.width - 1, im6.height - 1), outline='black', width=2)
im6.convert('L').save(os.path.join(IMG, 'q6_aso.png'), optimize=True)
# カルデラ底（線上で 131.00〜131.14 の範囲）の標高
floor = [v for (lo, _), v in zip(pts6, prof6) if 131.01 <= lo <= 131.14]
OUT['q6'] = {'lat': lat6, 'X': X6, 'Y': Y6, 'km': round(km6, 1), 'prof': prof6, 'mpp': mpp6,
             'floor_min': min(floor), 'floor_max': max(floor), 'X_h': prof6[0], 'Y_h': prof6[-1],
             'rim_w': max(v for (lo, _), v in zip(pts6, prof6) if lo < 131.0), 'rim_e': max(v for (lo, _), v in zip(pts6, prof6) if lo > 131.14),
             'img_px': [im6.width, im6.height], 'scale_px_5km': int(5000 / (mpp6 / sc6))}
# カルデラの南北の長さ（東経131.05度に沿って、南北の外輪山の稜線の間）: 文①の確認用
lats6 = np.linspace(32.75, 33.09, 341)
ns6 = sample_line(h6, z6, w6, n6, [(131.05, la) for la in lats6])
s_rim = max(range(len(lats6)), key=lambda i: ns6[i] if lats6[i] < 32.85 else -1)
n_rim = max(range(len(lats6)), key=lambda i: ns6[i] if 32.99 < lats6[i] < 33.04 else -1)
OUT['q6']['ns_131_05'] = {'s_rim_lat': round(float(lats6[s_rim]), 3), 'n_rim_lat': round(float(lats6[n_rim]), 3),
                          'rim_to_rim_km': round(float((lats6[n_rim] - lats6[s_rim]) * 111.0), 1)}
print('q6', {k: v for k, v in OUT['q6'].items() if k != 'prof'})
json.dump(OUT, open(os.path.join(HERE, 'data', 'm10_q3_landforms.json'), 'w'), ensure_ascii=False)
print('done')
