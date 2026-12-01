"""通し演習12 第3問（河川と平野の地形・水害）の地図と断面を作る。
地理院タイル: 地形分類（experimental_landformclassification1、治水地形分類図 更新版のデータ）、標高（dem_png）、
淡色地図（pale）、陰影起伏図（hillshademap）、重ねるハザードマップ（洪水浸水想定区域 想定最大規模の浸水深・浸水継続時間）。
地形分類の色と分類名は、地理院の style.js（https://cyberjapandata.gsi.go.jp/xyz/experimental_landformclassification1/style.js）による。
出力: tools/data/m12_q3/*.png、tools/data/m12_q3/q4_profiles.json、tools/data/m12_q3/q6_points.json
"""
import os, sys, math, json, re, urllib.request, collections
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gsi_tiles as g  # noqa: E402
import build_m12_q3_rivers_lf as lf  # noqa: E402

OUT = os.path.join(HERE, 'data', 'm12_q3')
os.makedirs(OUT, exist_ok=True)
FP = '/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf'
FONT = lambda s: ImageFont.truetype(FP, s)
DISA = 'https://disaportaldata.gsi.go.jp/raster'

# ── 地形分類の色（地理院 style.js）と分類名 ──
STYLE_URL = 'https://cyberjapandata.gsi.go.jp/xyz/experimental_landformclassification1/style.js'
_sty_path = os.path.join(HERE, 'gsi', 'cache', 'lf_style.js')
if not os.path.exists(_sty_path):
    open(_sty_path, 'wb').write(urllib.request.urlopen(STYLE_URL, timeout=40).read())
_sty = open(_sty_path, encoding='utf-8').read()
CODE_COL = {int(a): b for a, b in re.findall(r'\[(\d+),"(#[0-9a-fA-F]{6})"\]', _sty)}
CODE_NAME = {int(a): b for a, b in re.findall(r'\[(\d+),"([^"]+)","', _sty)}


def deg2px(lon, lat, z, w, n):
    k = 2 ** z * 256
    f = lambda lo, la: ((lo + 180) / 360 * k, (1 - math.asinh(math.tan(math.radians(la))) / math.pi) / 2 * k)
    x, y = f(lon, lat)
    x0, y0 = f(w, n)
    return x - x0, y - y0


def lf_features(w, s, e, n):
    x0, y0 = lf.deg2num(w, n, 14)
    x1, y1 = lf.deg2num(e, s, 14)
    out = []
    for x in range(int(x0), int(x1) + 1):
        for y in range(int(y0), int(y1) + 1):
            out += lf.tile(x, y)['features']
    return out


def render_lf(z, w, s, e, n):
    W, H = [int(round(v)) for v in deg2px(e, s, z, w, n)]
    im = Image.new('RGB', (W, H), 'white')
    d = ImageDraw.Draw(im)
    codes = np.zeros((H, W), dtype=np.int64)
    cim = Image.new('I', (W, H), 0)
    cd = ImageDraw.Draw(cim)
    for f in lf_features(w, s, e, n):
        code = int(f['properties']['code'])
        col = CODE_COL.get(code, '#ffffff')
        geo = f['geometry']
        polys = [geo['coordinates']] if geo['type'] == 'Polygon' else geo['coordinates']
        for P in polys:
            for i, ring in enumerate(P):
                pts = [deg2px(x, y, z, w, n) for x, y in ring]
                if len(pts) > 2 and i == 0:
                    d.polygon(pts, fill=col)
                    cd.polygon(pts, fill=code)
    return im, np.array(cim)


def dem(z, w, s, e, n, layer='dem_png'):
    m = g.mosaic(layer, z, w, s, e, n).convert('RGBA')
    a = np.array(m).astype(np.int64)
    x = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
    h = np.where(x < 2 ** 23, x, x - 2 ** 24) * 0.01
    return np.where((x == 2 ** 23) | (a[..., 3] == 0), np.nan, h)


def label(d, x, y, t, f, anchor='mm'):
    bb = d.textbbox((x, y), t, font=f, anchor=anchor)
    d.rectangle((bb[0] - 4, bb[1] - 3, bb[2] + 4, bb[3] + 3), fill='white', outline='black', width=2)
    d.text((x, y), t, font=f, fill='black', anchor=anchor)


def scalebar(d, x, y, px, text, f):
    d.rectangle((x - 8, y - 26, x + px + 12, y + 10), fill='white')
    d.line((x, y, x + px, y), fill='black', width=4)
    for xx in (x, x + px):
        d.line((xx, y - 8, xx, y + 4), fill='black', width=3)
    d.text((x - 3, y - 25), '0', font=f, fill='black')
    d.text((x + px - 6, y - 25), text, font=f, fill='black')


def north(d, x, y, f):
    d.rectangle((x - 16, y - 6, x + 16, y + 50), fill='white', outline='black', width=2)
    d.polygon([(x, y), (x - 8, y + 24), (x + 8, y + 24)], fill='black')
    d.text((x, y + 36), 'N', font=f, fill='black', anchor='mm')


def mpp(z, lat):
    return 156543.03 * math.cos(math.radians(lat)) / 2 ** z


# ───────── 問4 筑後川：地形分類図と3本の断面 ─────────
def q4():
    w, s, e, n = 130.40, 33.21, 130.76, 33.42
    z = 13
    im, _ = render_lf(z, w, s, e, n)
    # 断面は z14 の標高タイル（約9m間隔）で取る
    H = dem(14, w, s, e, n)
    LINES = {'J': (130.62, 33.308), 'K': (130.69, 33.322), 'L': (130.46, 33.240)}
    LEN_DEG = 0.085  # 北へ約9.4km
    prof = {}
    for k, (lon, lat0) in LINES.items():
        pts = []
        for i in range(0, 95):
            lat = lat0 + LEN_DEG * i / 94
            x, y = deg2px(lon, lat, 14, w, n)
            x, y = int(x), int(y)
            hh = float(np.nanmedian(H[y - 2:y + 3, x - 2:x + 3]))
            pts.append(round(hh, 1))
        dist_km = LEN_DEG * 111.0
        prof[k] = {'lon': lon, 'lat0': lat0, 'lat1': round(lat0 + LEN_DEG, 4), 'km': round(dist_km, 2), 'h': pts}
    json.dump(prof, open(os.path.join(OUT, 'q4_profiles.json'), 'w'), indent=0)
    # 図を縮小して記号を入れる
    S = 0.42
    im = im.resize((int(im.width * S), int(im.height * S)), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    for k, (lon, lat0) in LINES.items():
        xa, ya = [v * S for v in deg2px(lon, lat0, z, w, n)]
        xb, yb = [v * S for v in deg2px(lon, lat0 + LEN_DEG, z, w, n)]
        d.line((xa, ya, xb, yb), fill='black', width=4)
        for (xx, yy) in ((xa, ya), (xb, yb)):
            d.ellipse((xx - 5, yy - 5, xx + 5, yy + 5), fill='white', outline='black', width=2)
        label(d, xb + 20, yb - 4, k, FONT(22))
    km = 2000 / (mpp(z, 33.3) / S)
    scalebar(d, 16, im.height - 16, km, '2km', FONT(15))
    north(d, im.width - 30, 12, FONT(15))
    im.save(os.path.join(OUT, 'q4_map.png'))
    # 図に出てくる分類だけの凡例
    used = collections.Counter()
    arr = np.array(im)
    for code, col in CODE_COL.items():
        rgb = tuple(int(col[i:i + 2], 16) for i in (1, 3, 5))
        used[(CODE_NAME.get(code), col)] = int(((arr[..., 0] == rgb[0]) & (arr[..., 1] == rgb[1]) & (arr[..., 2] == rgb[2])).sum())
    leg = {}
    for (nm, col), c in used.items():
        if nm and c > 200:
            leg[nm] = col
    json.dump(leg, open(os.path.join(OUT, 'q4_legend.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print('q4', im.size, leg)
    for k, v in prof.items():
        print(k, v['km'], v['h'][::6])


# ───────── 問5 位置図（鬼怒川流域） ─────────
def q5():
    w, s, e, n = 139.40, 35.98, 140.25, 36.98
    z = 10
    base = g.mosaic('pale', z, w, s, e, n).convert('RGBA')
    hs = g.mosaic('hillshademap', z, w, s, e, n).convert('L').resize(base.size)
    hs = Image.merge('RGBA', (hs, hs, hs, Image.new('L', base.size, 90)))
    im = Image.alpha_composite(base, hs).convert('RGB')
    S = 0.8
    im = im.resize((int(im.width * S), int(im.height * S)), Image.LANCZOS)
    # 凡例は地図の右に置く（地図の上に重ねると下流側の観測所が隠れる）
    LW = 190
    canvas = Image.new('RGB', (im.width + LW, im.height), 'white')
    canvas.paste(im, (0, 0))
    mapw = im.width
    im = canvas
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, mapw - 1, im.height - 1), outline='black', width=1)
    # 気象庁の観測所の位置と、2015年9月9〜10日の2日間の降水量（日降水量の和）を3階級の円で示す。
    # 位置は気象庁の観測所の選択ページ、降水量は日別値（build_m12_q3_rivers_data.py の stations2015・daily2015_09）。
    # 欠測（///）の観測所（日光東町・常総）は描かない。地名を書くのは今市・宇都宮・下妻だけ。
    D = json.load(open(os.path.join(HERE, 'data', 'm12_q3_rivers.json'), encoding='utf-8'))
    CLS = [(450, 15, (0, 0, 0)), (250, 10, (150, 150, 150)), (0, 6, (255, 255, 255))]
    NAMED = {'今市': (16, -2), '宇都宮': (16, 0), '下妻': (16, 0)}
    tot = {}
    for nm, st in D['stations2015'].items():
        p = D['daily2015_09'][nm]['prcp_total_mm']
        try:
            t = float(p['9']) + float(p['10'])
        except ValueError:
            continue
        tot[nm] = t
        r, col = next((r, c) for lo, r, c in CLS if t >= lo)
        x, y = [v * S for v in deg2px(st['lon'], st['lat'], z, w, n)]
        d.ellipse((x - r - 2, y - r - 2, x + r + 2, y + r + 2), fill='white')
        d.ellipse((x - r, y - r, x + r, y + r), fill=col, outline='black', width=2)
        if nm in NAMED:
            dx, dy = NAMED[nm]
            label(d, x + r + dx - 6, y + dy, nm, FONT(20), anchor='lm')
    json.dump(tot, open(os.path.join(OUT, 'q5_totals.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print('q5 totals', tot)
    # 凡例（右下）
    lx, ly = mapw + 10, 20
    d.text((lx, ly), '9月9〜10日の', font=FONT(16), fill='black')
    d.text((lx, ly + 20), '降水量の合計', font=FONT(16), fill='black')
    ly += 22
    for i, (txt_, (lo, r, col)) in enumerate(zip(['450mm以上', '250〜450mm', '250mm未満'], CLS)):
        cy = ly + 40 + i * 26
        d.ellipse((lx + 20 - r, cy - r, lx + 20 + r, cy + r), fill=col, outline='black', width=2)
        d.text((lx + 50, cy - 9), txt_, font=FONT(16), fill='black')
    # 2015年に堤防が決壊した常総市の位置（市域のおよその中心）
    x, y = [v * S for v in deg2px(139.975, 36.09, z, w, n)]
    d.line((x - 9, y - 9, x + 9, y + 9), fill='black', width=4)
    d.line((x - 9, y + 9, x + 9, y - 9), fill='black', width=4)
    label(d, x + 14, y + 4, '常総市', FONT(18), anchor='lm')
    km = 20000 / (mpp(z, 36.5) / S)
    scalebar(d, 16, im.height - 16, km, '20km', FONT(15))
    north(d, mapw - 30, 12, FONT(15))
    im.save(os.path.join(OUT, 'q5_map.png'))
    print('q5', im.size)


# ───────── 問6 常総市付近：地形分類図と標高 ─────────
DEPTH = {(247, 245, 169): '0.5m未満', (255, 216, 192): '0.5〜3m', (255, 183, 183): '3〜5m',
         (255, 145, 145): '5〜10m', (242, 133, 201): '10〜20m'}
DUR = {(160, 210, 255): '12時間未満', (0, 65, 255): '12時間〜1日', (250, 245, 0): '1日〜3日',
       (255, 153, 0): '3日〜1週間', (255, 40, 0): '1週間〜2週間', (180, 0, 104): '2週間〜4週間'}


def q6():
    w, s, e, n = 139.957, 36.074, 140.007, 36.140
    z = 14
    im, codes = render_lf(z, w, s, e, n)
    # 標高は 5mメッシュ（dem5a、z15）を z14 の画素に合わせて平均する
    H5 = dem(15, w, s, e, n, 'dem5a_png')
    hh, ww = codes.shape
    H5 = H5[:min(hh * 2, H5.shape[0] // 2 * 2), :min(ww * 2, H5.shape[1] // 2 * 2)]
    H = np.nanmean(H5.reshape(H5.shape[0] // 2, 2, H5.shape[1] // 2, 2), axis=(1, 3))
    if H.shape != codes.shape:
        H = np.pad(H, ((0, hh - H.shape[0]), (0, ww - H.shape[1])), mode='edge')
    dep = np.array(g.mosaic('01_flood_l2_shinsuishin_data', z, w, s, e, n, base=DISA).convert('RGBA'))
    dur = np.array(g.mosaic('01_flood_l2_keizoku_data', z, w, s, e, n, base=DISA).convert('RGBA'))
    # カ=氾濫平野（低い）、キ=後背低地、ク=自然堤防。キとクは標高がほぼ同じ（同じ2m階級）で、
    # 浸水深はカだけが深く（標高で決まる）、浸水継続時間はクだけが短い（地形で決まる）。
    # クは自然堤防の内側（分類の境界から約40画素＝約300m、標高14〜16mの階級の境界からも約35画素）に置く
    P = {'カ': (139.9836, 36.0878), 'キ': (139.9803, 36.1285), 'ク': (139.9797, 36.1014)}
    LABEL_DX = {'カ': 30, 'キ': -30, 'ク': -30}
    info = {}
    for k, (lon, lat) in P.items():
        x, y = [int(v) for v in deg2px(lon, lat, z, w, n)]
        r = 4
        cc = collections.Counter(codes[y - r:y + r + 1, x - r:x + r + 1].ravel().tolist())
        dc = collections.Counter(DEPTH.get(tuple(v[:3]), 'なし' if v[3] == 0 else '?') for v in dep[y - r:y + r + 1, x - r:x + r + 1].reshape(-1, 4))
        uc = collections.Counter(DUR.get(tuple(v[:3]), 'なし' if v[3] == 0 else '?') for v in dur[y - r:y + r + 1, x - r:x + r + 1].reshape(-1, 4))
        info[k] = {'lon': lon, 'lat': lat, 'landform': {CODE_NAME.get(c, str(c)): m for c, m in cc.items()},
                   'depth': dict(dc), 'duration': dict(uc), 'elev_m': round(float(np.nanmedian(H[y - r:y + r + 1, x - r:x + r + 1])), 1),
                   'elev_range': [round(float(np.nanmin(H[y - r:y + r + 1, x - r:x + r + 1])), 1), round(float(np.nanmax(H[y - r:y + r + 1, x - r:x + r + 1])), 1)],
                   # 半径約600mの平均との差（＋なら周囲より高い）
                   'local_relief_m': round(float(np.nanmedian(H[y - r:y + r + 1, x - r:x + r + 1]) - np.nanmean(H[max(0, y - 40):y + 41, max(0, x - 40):x + 41])), 1)}
    json.dump(info, open(os.path.join(OUT, 'q6_points.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(info, ensure_ascii=False, indent=1))
    S = 0.62
    # 地形分類図
    a = im.resize((int(im.width * S), int(im.height * S)), Image.LANCZOS)
    # 標高（段彩）
    # 改訂3: 灰色の6段階は見分けにくいと指摘されたため、色相の異なる段彩にした（色は build_m12_q3_rivers.mjs の凡例と同じ）
    bins = [(-99, 12, '#2b5d8c'), (12, 14, '#79acd6'), (14, 16, '#b5dba0'), (16, 18, '#f2e38a'), (18, 20, '#e8a95b'), (20, 999, '#a8653a')]
    rgb = np.zeros(H.shape + (3,), dtype=np.uint8) + 255
    for lo, hi, col in bins:
        m = (H >= lo) & (H < hi)
        rgb[m] = [int(col[i:i + 2], 16) for i in (1, 3, 5)]
    b = Image.fromarray(rgb).resize(a.size, Image.LANCZOS)
    for im2 in (a, b):
        d = ImageDraw.Draw(im2)
        for k, (lon, lat) in P.items():
            x, y = [v * S for v in deg2px(lon, lat, z, w, n)]
            # 中を塗らない輪にして、地点の色（地形・標高の階級）が見えるようにする
            d.ellipse((x - 9, y - 9, x + 9, y + 9), outline='white', width=5)
            d.ellipse((x - 8, y - 8, x + 8, y + 8), outline='black', width=3)
            dx = LABEL_DX.get(k, 26)
            d.line((x + (9 if dx > 0 else -9), y, x + dx - (12 if dx > 0 else -12), y), fill='black', width=2)
            label(d, x + dx, y, k, FONT(20))
        km = 1000 / (mpp(z, 36.08) / S)
        scalebar(d, 14, im2.height - 14, km, '1km', FONT(14))
        north(d, im2.width - 26, 10, FONT(14))
    a.save(os.path.join(OUT, 'q6_lf.png'))
    b.save(os.path.join(OUT, 'q6_dem.png'))
    used = collections.Counter(int(c) for c in np.unique(codes) if c)
    leg = {}
    for c in used:
        nm = CODE_NAME.get(c)
        if nm and (codes == c).sum() > 3000:
            leg[nm] = CODE_COL[c]
    json.dump(leg, open(os.path.join(OUT, 'q6_legend.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print('q6', a.size, leg)


if __name__ == '__main__':
    which = sys.argv[1:] or ['q4', 'q5', 'q6']
    for q in which:
        globals()[q]()
