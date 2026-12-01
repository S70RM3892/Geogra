"""通し演習12 第4問 問4の地図（図4）に描く高速道路・鉄道・インターチェンジ・熊本市役所の位置を、
国土地理院のベクトルタイル（最適化ベクトルタイル optimal_bvmap-v1）から取り出して
tools/data/m12_q4_services.json に 'gsi' として追記する。

- 道路中心線（RdCL）のうち vt_rdctg が「高速自動車国道等」のもの（ズーム11）
- 鉄道中心線（RailCL）のうち vt_rtcode が「JR」「JR以外」のもの（路面電車・索道は除く。ズーム11）
- 注記（Anno）のうち vt_code 2941（IC）・2942（JCT）・2945（スマートIC）（ズーム11）
- 注記「熊本市役所」（vt_code 881。ズーム16）
出典: 国土地理院 ベクトルタイル https://cyberjapandata.gsi.go.jp/xyz/optimal_bvmap-v1/{z}/{x}/{y}.pbf
（Mapbox Vector Tile 形式。復号は下の最小限の実装で行う。外部ライブラリは使わない）
"""
import os, json, math, struct, time, datetime, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'data', 'm12_q4_services.json')
URL = 'https://cyberjapandata.gsi.go.jp/xyz/optimal_bvmap-v1/{}/{}/{}.pbf'
EXT = {'w': 130.50, 'e': 131.26, 's': 32.50, 'n': 33.06}   # 図4の範囲（build_m12_q4_services.mjs と同じ）


# ---------- Mapbox Vector Tile の最小限の復号 ----------
def _varint(b, i):
    r = s = 0
    while True:
        c = b[i]; i += 1
        r |= (c & 0x7f) << s; s += 7
        if c < 0x80:
            return r, i


def _fields(b):
    i, n = 0, len(b)
    while i < n:
        k, i = _varint(b, i)
        f, w = k >> 3, k & 7
        if w == 0:
            v, i = _varint(b, i)
        elif w == 2:
            l, i = _varint(b, i); v = b[i:i + l]; i += l
        elif w == 5:
            v = b[i:i + 4]; i += 4
        elif w == 1:
            v = b[i:i + 8]; i += 8
        else:
            raise ValueError(w)
        yield f, v


def _packed(b):
    out, i = [], 0
    while i < len(b):
        v, i = _varint(b, i); out.append(v)
    return out


def _value(b):
    for f, v in _fields(b):
        if f == 1: return v.decode()
        if f == 2: return struct.unpack('<f', v)[0]
        if f == 3: return struct.unpack('<d', v)[0]
        if f in (4, 5): return v
        if f == 6: return (v >> 1) ^ -(v & 1)
        if f == 7: return bool(v)


def _geom(cmds):
    zz = lambda n: (n >> 1) ^ -(n & 1)
    i = x = y = 0; parts = []; cur = None
    while i < len(cmds):
        c = cmds[i]; i += 1
        cid, cnt = c & 7, c >> 3
        if cid in (1, 2):
            for _ in range(cnt):
                x += zz(cmds[i]); y += zz(cmds[i + 1]); i += 2
                if cid == 1:
                    cur = [(x, y)]; parts.append(cur)
                else:
                    cur.append((x, y))
        elif cid == 7:
            cur.append(cur[0])
    return parts


def decode(b):
    layers = {}
    for f, v in _fields(b):
        if f != 3:
            continue
        name, keys, vals, feats, extent = None, [], [], [], 4096
        for f2, v2 in _fields(v):
            if f2 == 1: name = v2.decode()
            elif f2 == 3: keys.append(v2.decode())
            elif f2 == 4: vals.append(_value(v2))
            elif f2 == 5: extent = v2
            elif f2 == 2: feats.append(v2)
        out = []
        for fb in feats:
            tags, g = [], []
            for f3, v3 in _fields(fb):
                if f3 == 2: tags = _packed(v3)
                elif f3 == 4: g = _packed(v3)
            props = {keys[tags[j]]: vals[tags[j + 1]] for j in range(0, len(tags), 2)}
            out.append({'props': props, 'parts': _geom(g)})
        layers[name] = {'extent': extent, 'features': out}
    return layers


# ---------- タイル座標 ----------
def tile(lon, lat, z):
    n = 2 ** z
    x = int((lon + 180) / 360 * n)
    y = int((1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n)
    return x, y


def lonlat(z, tx, ty, px, py, extent):
    n = 2 ** z
    lon = (tx + px / extent) / n * 360 - 180
    lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * (ty + py / extent) / n))))
    return round(lon, 5), round(lat, 5)


def get(z, x, y):
    for i in range(4):
        try:
            with urllib.request.urlopen(URL.format(z, x, y), timeout=60) as r:
                return r.read()
        except Exception:  # noqa
            if i == 3:
                raise
            time.sleep(3)


def main():
    z = 11
    x0, y0 = tile(EXT['w'], EXT['n'], z)
    x1, y1 = tile(EXT['e'], EXT['s'], z)
    motorway, rail, ic = [], [], {}
    for tx in range(x0, x1 + 1):
        for ty in range(y0, y1 + 1):
            L = decode(get(z, tx, ty))
            for f in L.get('RdCL', {'features': []})['features']:
                if f['props'].get('vt_rdctg') == '高速自動車国道等':
                    for p in f['parts']:
                        motorway.append([lonlat(z, tx, ty, a, b, L['RdCL']['extent']) for a, b in p])
            for f in L.get('RailCL', {'features': []})['features']:
                rt = f['props'].get('vt_rtcode')
                if rt in ('JR', 'JR以外'):
                    for p in f['parts']:
                        rail.append({'rt': rt, 'line': [lonlat(z, tx, ty, a, b, L['RailCL']['extent']) for a, b in p]})
            for f in L.get('Anno', {'features': []})['features']:
                if f['props'].get('vt_code') in (2941, 2942, 2945):
                    a, b = f['parts'][0][0]
                    lo, la = lonlat(z, tx, ty, a, b, L['Anno']['extent'])
                    if EXT['w'] <= lo <= EXT['e'] and EXT['s'] <= la <= EXT['n']:
                        ic[f['props']['vt_text']] = {'code': f['props']['vt_code'], 'lonlat': [lo, la]}
    # 熊本市役所（ズーム16の注記）
    zc = 16
    tx, ty = tile(130.708, 32.803, zc)
    L = decode(get(zc, tx, ty))
    hall = None
    for f in L['Anno']['features']:
        if f['props'].get('vt_text') == '熊本市役所':
            a, b = f['parts'][0][0]
            hall = lonlat(zc, tx, ty, a, b, L['Anno']['extent'])
    d = json.load(open(OUT))
    d['gsi'] = {'source': '国土地理院 ベクトルタイル（optimal_bvmap-v1）', 'retrieved': datetime.date.today().isoformat(),
                'motorway': motorway, 'rail': rail, 'ic': ic, 'city_hall': hall}
    with open(OUT, 'w') as f:
        json.dump(d, f, ensure_ascii=False)
    print('motorway parts', len(motorway), 'rail parts', len(rail), 'ic', list(ic), 'hall', hall)


if __name__ == '__main__':
    main()
