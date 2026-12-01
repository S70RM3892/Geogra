"""通し演習13 第3問（気象と災害）の図を作る。
- 問4: 佐賀平野の高潮浸水想定区域（重ねるハザードマップ 03_hightide_l2_shinsuishin_data）を淡色地図に重ねた図
- 問2: 酒田—山形—仙台を結ぶ線に沿った地形断面（地理院 標高タイル dem_png）
出力: tools/data/m13_q3/saga.png, tools/data/m13_q3/maps.json
"""
import os, sys, math, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gsi_tiles as g  # noqa: E402

OUT = os.path.join(HERE, 'data', 'm13_q3')
os.makedirs(OUT, exist_ok=True)
DISA = 'https://disaportaldata.gsi.go.jp/raster'
FP = '/usr/share/fonts/opentype/ipafont-mincho/ipam.ttf'
if not os.path.exists(FP):
    FP = '/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf'
F = ImageFont.truetype(FP, 40)
FS = ImageFont.truetype(FP, 30)


def dem_grid(z, w, s, e, n):
    a = np.array(g.mosaic('dem_png', z, w, s, e, n).convert('RGBA')).astype(np.int64)
    x = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
    h = np.where(x < 2 ** 23, x, x - 2 ** 24) * 0.01
    return np.where((x == 2 ** 23) | (a[..., 3] == 0), np.nan, h)


def dem_at(lon, lat, z=14, r=0.0015):
    h = dem_grid(z, lon - r, lat - r, lon + r, lat + r)
    return float(np.nanmedian(h))


# ---------------- 問4 佐賀平野 ----------------
W, S, E, N = 130.14, 33.12, 130.46, 33.37
Z = 13
# 浸水深の区分（凡例の色 → 区分）。3m未満=0、3〜5m=1、5m以上=2
LEG = {(255, 255, 179): 0, (247, 245, 169): 0, (248, 225, 166): 0, (255, 216, 192): 0,
       (255, 183, 183): 1, (255, 145, 145): 2, (242, 133, 201): 2, (220, 122, 220): 2}
PTS = {'カ': (130.2975, 33.2640), 'キ': (130.2400, 33.2250), 'ク': (130.3200, 33.1550)}


def classify(hz):
    H, Wd, _ = hz.shape
    out = np.full((H, Wd), -1, int)
    cols = np.array(list(LEG.keys())); vals = np.array(list(LEG.values()))
    m = hz[..., 3] > 60
    d = ((hz[..., None, :3] - cols[None, None, :, :]) ** 2).sum(-1)
    out[m] = vals[d.argmin(-1)][m]
    return out


def saga():
    base_rgb = np.array(g.mosaic('pale', Z, W, S, E, N).convert('RGB')).astype(int)
    base = Image.fromarray(base_rgb.astype(np.uint8)).convert('L')
    hz = np.array(g.mosaic('03_hightide_l2_shinsuishin_data', Z, W, S, E, N, base=DISA).convert('RGBA')).astype(int)
    c = classify(hz)
    b = np.array(base).astype(float)
    b = 255 - (255 - b) * 0.55  # 下図を薄くする
    # 区分の濃さ。下図の線は区分の中では弱めに重ねて、区分どうしの差をはっきりさせる
    fills = {0: 212, 1: 150, 2: 70}
    img = b.copy()
    for k, f in fills.items():
        img[c == k] = np.minimum(img[c == k], f + (b[c == k] - 255) * 0.12)
    # 海・河川（淡色地図の水部の青）で浸水区分のないところは、白地に斜線にして「3m未満」と区別する
    water = (base_rgb[..., 2] - base_rgb[..., 0] > 30) & (c < 0)
    # 細い水路は斜線にしない（15×15画素の窓の半分以上が水部のところだけ）
    k = 7
    cs = np.pad(water.astype(int), ((k + 1, k), (k + 1, k))).cumsum(0).cumsum(1)
    box = cs[2 * k + 1:, 2 * k + 1:] - cs[:-2 * k - 1, 2 * k + 1:] - cs[2 * k + 1:, :-2 * k - 1] + cs[:-2 * k - 1, :-2 * k - 1]
    water = water & (box >= (2 * k + 1) ** 2 // 2)
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    hatch = ((xx + yy) % 14) < 2
    img[water] = 255
    img[water & hatch] = 120
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGB')
    d = ImageDraw.Draw(im)
    info = {}
    for lab, (lon, lat) in PTS.items():
        x, y = g.to_px(lon, lat, Z, W, N)
        blk = c[int(y) - 3:int(y) + 4, int(x) - 3:int(x) + 4].ravel()
        blk = blk[blk >= 0]
        info[lab] = {'lon': lon, 'lat': lat, 'class': int(np.bincount(blk).argmax()) if len(blk) else -1,
                     'elev_m': round(dem_at(lon, lat), 1)}
        d.ellipse((x - 12, y - 12, x + 12, y + 12), fill='black', outline='white', width=4)
        bb = d.textbbox((x + 18, y - 46), lab, font=F)
        d.rectangle((bb[0] - 5, bb[1] - 4, bb[2] + 5, bb[3] + 4), fill='white', outline='black', width=2)
        d.text((x + 18, y - 46), lab, font=F, fill='black')
    # 内陸への広がり: 経度130.30の線に沿って、海岸線（海の北端）から浸水想定区域の北端までの距離
    xcol = int(g.to_px(130.30, 33.2, Z, W, N)[0])
    col = c[:, xcol]
    sea = np.array(base)[:, xcol]
    land_inund = np.where(col >= 0)[0]
    north_px = int(land_inund.min())
    # 海岸線: 区分なし（-1）が続く下端の手前で、浸水想定区域が最後に現れる行
    south_px = int(land_inund.max())
    mpp = 156543.03 * math.cos(math.radians(33.2)) / 2 ** Z
    info['extent_km_along_130.30'] = round((south_px - north_px) * mpp / 1000, 1)
    info['mpp'] = mpp
    # 縮尺（5km）と方位
    px5 = 5000 / mpp
    x0, y0 = 30, im.height - 30
    d.rectangle((x0 - 10, y0 - 34, x0 + px5 + 70, y0 + 14), fill='white')
    d.line((x0, y0, x0 + px5, y0), fill='black', width=5)
    for xx in (x0, x0 + px5):
        d.line((xx, y0 - 10, xx, y0 + 6), fill='black', width=3)
    d.text((x0 - 5, y0 - 34), '0', font=FS, fill='black')
    d.text((x0 + px5 - 10, y0 - 34), '5km', font=FS, fill='black')
    xn, yn = im.width - 40, 20
    d.rectangle((xn - 22, yn - 6, xn + 22, yn + 62), fill='white', outline='black', width=2)
    d.polygon([(xn, yn), (xn - 11, yn + 30), (xn + 11, yn + 30)], fill='black')
    d.text((xn - 8, yn + 32), 'N', font=FS, fill='black')
    lx, ly = im.width - 330, im.height - 308
    d.rectangle((lx, ly, im.width - 14, im.height - 14), fill='white', outline='black', width=2)
    d.text((lx + 16, ly + 12), '想定される浸水深', font=FS, fill='black')
    for i, (k, t) in enumerate([(2, '5m以上'), (1, '3〜5m'), (0, '3m未満')]):
        yy = ly + 58 + i * 58
        d.rectangle((lx + 18, yy, lx + 88, yy + 40), fill=(fills[k],) * 3, outline='black', width=2)
        d.text((lx + 104, yy + 4), t, font=FS, fill='black')
    yy = ly + 58 + 3 * 58
    d.rectangle((lx + 18, yy, lx + 88, yy + 40), fill='white', outline='black', width=2)
    py, px = np.mgrid[0:41, 0:71]
    patch = np.where(((px + py) % 14) < 2, 120, 255).astype(np.uint8)
    im.paste(Image.fromarray(patch).convert('RGB'), (lx + 18, yy))
    d.rectangle((lx + 18, yy, lx + 88, yy + 40), outline='black', width=2)
    d.text((lx + 104, yy + 4), '海・河川', font=FS, fill='black')
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline='black', width=3)
    im.save(os.path.join(OUT, 'saga.png'), optimize=True)
    # ページに埋め込む縮小版（幅1100px、JPEG）
    im.resize((1100, round(im.height * 1100 / im.width)), Image.LANCZOS).convert('L').save(os.path.join(OUT, 'saga_web.jpg'), quality=82)
    info['size'] = im.size
    info['fills'] = fills
    return info


# ---------------- 問2 東北地方の断面 ----------------
ST = {'酒田': (139.8433, 38.9083), '山形': (140.3450, 38.2550), '仙台': (140.8967, 38.2617)}


def profile():
    pts = [ST['酒田'], ST['山形'], ST['仙台']]
    w, e = 139.6, 141.1
    s, n = 38.1, 39.05
    z = 11
    h = dem_grid(z, w, s, e, n)
    def at(lon, lat):
        x, y = g.to_px(lon, lat, z, w, n)
        return float(h[int(y), int(x)])
    R = 6371.0
    out = []
    dist = 0.0
    seg_marks = [0.0]
    for (lo0, la0), (lo1, la1) in zip(pts[:-1], pts[1:]):
        L = math.hypot((lo1 - lo0) * math.cos(math.radians((la0 + la1) / 2)), la1 - la0) * math.pi / 180 * R
        k = int(L / 0.25)
        for i in range(k):
            t = i / k
            lon, lat = lo0 + (lo1 - lo0) * t, la0 + (la1 - la0) * t
            v = at(lon, lat)
            out.append([round(dist + L * t, 2), round(v if not math.isnan(v) else 0.0, 1)])
        dist += L
        seg_marks.append(round(dist, 2))
    out.append([round(dist, 2), round(at(*pts[-1]), 1)])
    return {'profile': out, 'marks_km': seg_marks, 'stations': ST, 'z': z,
            'station_elev_m': {k: round(dem_at(*v), 1) for k, v in ST.items()}}


if __name__ == '__main__':
    info = {'saga': saga(), 'tohoku': profile()}
    json.dump(info, open(os.path.join(OUT, 'maps.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(info['saga'], ensure_ascii=False))
    p = info['tohoku']['profile']
    print('profile pts', len(p), 'max', max(v for _, v in p), 'marks', info['tohoku']['marks_km'], info['tohoku']['station_elev_m'])
