"""通し演習12 第5問（関西大都市圏の構造と郊外の変化）のデータを e-Stat から取得し、
tools/data/m12_q5_kansai.json に保存する。

使う統計（すべて e-Stat のファイル。https://www.e-stat.go.jp/stat-search/file-download?statInfId=<ID>&fileKind=0）
- 国勢調査 時系列データ「年齢（3区分），男女別人口及び年齢別割合 － 都道府県，市区町村（昭和55年〜令和2年）」
  京都府 000001086000、大阪府 000001086001、兵庫県 000001086002、奈良県 000001086003
- 国勢調査 時系列データ「常住地又は従業地・通学地別人口（夜間人口・昼間人口）－全国，都道府県，市区町村（平成2年〜令和2年）」000001086184
- 令和2年国勢調査 人口等基本集計 第1-1表（人口・2015年の人口（組替）・5年間の人口増減率）000032142402
- 令和2年国勢調査 人口等基本集計（世帯の家族類型，世帯人員の人数別一般世帯数）000032142501
- 令和2年国勢調査 人口等基本集計（住宅の所有の関係，住宅の建て方・世帯が住んでいる階別一般世帯数）000032142552
- 令和2年国勢調査 従業地・通学地集計 第3表（常住地別・従業地・通学地別の就業者・通学者数）
  京都府 000032214239、大阪府 000032214242、兵庫県 000032214245、奈良県 000032214248（常住地の府県ごと）
- 統計GIS 境界データ（令和2年国勢調査 小地域、JGD2011経緯度、府県ごとのシェープファイル）
  https://www.e-stat.go.jp/gis/statmap-search/data?dlserveyId=A002005212020&code=<府県2桁>&coordSys=1&format=shape&downloadType=5&datum=2011
環境変数 ESTAT_CACHE に取得済みファイルの置き場を指定すると、そこにあるファイルは取り直さない（大きいファイルはリポジトリに置かない）。
必要: openpyxl
"""
import os, io, json, time, struct, zipfile, tempfile, urllib.request, datetime
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'data', 'm12_q5_kansai.json')
DL = 'https://www.e-stat.go.jp/stat-search/file-download?statInfId={}&fileKind=0'
GIS = ('https://www.e-stat.go.jp/gis/statmap-search/data?dlserveyId=A002005212020&code={}'
       '&coordSys=1&format=shape&downloadType=5&datum=2011')
CACHE = os.environ.get('ESTAT_CACHE') or os.path.join(tempfile.gettempdir(), 'm12_q5_estat')
os.makedirs(CACHE, exist_ok=True)
PREFS = ('26', '27', '28', '29')
AGE3 = {'26': '000001086000', '27': '000001086001', '28': '000001086002', '29': '000001086003'}
OD = {'26': '000032214239', '27': '000032214242', '28': '000032214245', '29': '000032214248'}
CENTERS = {'27100': '大阪市', '26100': '京都市', '28100': '神戸市'}


def get(url, name):
    p = os.path.join(CACHE, name)
    if os.path.exists(p) and os.path.getsize(p) > 100:
        return p
    for i in range(4):
        try:
            with urllib.request.urlopen(url, timeout=900) as r:
                open(p, 'wb').write(r.read())
            return p
        except Exception:  # noqa
            if i == 3:
                raise
            time.sleep(5)


def num(x):
    return x if isinstance(x, (int, float)) else None


def nz(x):
    return x if isinstance(x, (int, float)) else 0


def book(sid):
    return openpyxl.load_workbook(get(DL.format(sid), sid + '.xlsx'), read_only=True)


def age3(M):
    """1980〜2020年の人口と65歳以上人口の割合（時系列データ。各年の市区町村の境域）。"""
    for p, sid in AGE3.items():
        wb = book(sid)
        for sh in wb.sheetnames:
            if '不詳補完' in sh:
                continue
            for r in wb[sh].iter_rows(values_only=True):
                if r[0] and str(r[0]).endswith('年') and r[2] and num(r[4]) is not None:
                    y = str(r[0])[:4]
                    d = M.setdefault(str(r[2]), {}).setdefault('age3', {})
                    d[y] = {'pop': r[4], 'p65': r[7], 'pct65': round(r[18], 2) if num(r[18]) is not None else None}
                    M[str(r[2])].setdefault('name_ts', str(r[3]))


def daynight(M):
    """1990〜2020年の夜間人口・昼間人口・流出人口・流入人口（2020年は原数値と不詳補完値）。"""
    wb = book('000001086184')
    for sh in wb.sheetnames:
        hdr = None
        key = sh.replace('_原数値', '').replace('_不詳補完値', '_補完')
        for r in wb[sh].iter_rows(values_only=True):
            if r[4] == '総数(夜間人口)':
                hdr = [str(x) for x in r]
                continue
            if not (hdr and r[0] and str(r[0]).endswith('年') and r[3] and str(r[3])[:2] in PREFS):
                continue
            rec = dict(zip(hdr[4:], r[4:]))
            n, d = num(rec['総数(夜間人口)']), num(rec['総数(昼間人口)'])
            if n is None:
                continue
            if rec.get('他市区町村で従業・通学') is not None:  # 2015・2020年の様式
                out, inn = nz(rec['他市区町村で従業・通学']), nz(rec.get('うち他市区町村に常住'))
                if inn == 0:
                    inn = sum(nz(rec.get(k)) for k in ('うち自市内他区に常住', 'うち県内他市区町村に常住', 'うち他県に常住'))
            else:
                out = sum(nz(rec.get(k)) for k in ('自市内他区で従業・通学', '県内他市区町村で従業・通学', '他県で従業・通学'))
                inn = sum(nz(rec.get(k)) for k in ('うち自市内他区に常住', 'うち県内他市区町村に常住', 'うち他県に常住'))
            y = str(r[0])[:4] + ('_補完' if '補完' in key else '')
            c = str(r[3])[:5]
            M.setdefault(c, {}).setdefault('dn', {})[y] = {'night': n, 'day': d, 'out': out, 'in': inn,
                                                           'ratio': round(100 * d / n, 1)}
            M[c].setdefault('name_dn', str(r[3])[6:])


def pop2020(M):
    ws = book('000032142402').worksheets[0]
    for r in ws.iter_rows(min_row=16, values_only=True):
        if r[5] and str(r[5])[:2] in PREFS and r[6] and '旧：' not in str(r[6]):
            c = str(r[5])
            M.setdefault(c, {}).update({'name': str(r[6]).split('_', 1)[1], 'pop2020': r[7], 'pop2015': r[10],
                                        'chg1520': round(r[12], 2) if num(r[12]) is not None else None,
                                        'area': r[14]})


def households(M):
    ws = book('000032142501').worksheets[0]
    for r in ws.iter_rows(values_only=True):
        if r[2] and str(r[2])[:2] in PREFS and r[3] == '0_総数':
            M.setdefault(str(r[2])[:5], {})['hh'] = {'total': r[4], 'single': nz(r[23]), 'couple_kids': nz(r[8])}
    ws = book('000032142552').worksheets[0]
    for r in ws.iter_rows(values_only=True):
        if r[2] and str(r[2])[:2] in PREFS and r[3] == '0_総数':
            h = M.setdefault(str(r[2])[:5], {}).setdefault('hh', {})
            h.update({'total_b': r[4], 'detached': nz(r[6]), 'apt11_14': nz(r[12]), 'apt15': nz(r[13])})


def commuting(M):
    """15歳以上就業者の従業地（自市区町村・大阪市・京都市・神戸市）。従業地「不詳」は含まない。"""
    for p, sid in OD.items():
        ws = book(sid).worksheets[0]
        for i, r in enumerate(ws.iter_rows(values_only=True)):
            if i < 10 or r[0] != '0_総数':
                continue
            c, kind, dest = str(r[3])[:5], str(r[5]), str(r[8])[:5]
            v = nz(r[11])  # 15歳以上就業者
            d = M.setdefault(c, {}).setdefault('od', {})
            if kind.startswith('0_'):
                d['resident_total'] = v
            elif kind.startswith('01_'):
                d['self'] = v
            elif kind.startswith('02_'):
                if dest == '00000':
                    d['other'] = v
                elif dest in CENTERS:
                    d[CENTERS[dest]] = v


def dbf_records(b):
    n, hl, rl = struct.unpack('<IHH', b[4:12])
    f, i = [], 32
    while b[i] != 0x0d:
        f.append((b[i:i + 11].split(b'\0')[0].decode(), b[i + 16]))
        i += 32
    out = []
    for k in range(n):
        rec, p, row = b[hl + k * rl + 1:hl + (k + 1) * rl], 0, {}
        for nm, ln in f:
            row[nm] = rec[p:p + ln].decode('cp932', 'replace').strip()
            p += ln
        out.append(row)
    return out


def shp_polys(b):
    """レコードごとのリングの一覧（ヌルシェイプは空）。"""
    out, i = [], 100
    while i < len(b):
        _, clen = struct.unpack('>ii', b[i:i + 8])
        rec = b[i + 8:i + 8 + clen * 2]
        i += 8 + clen * 2
        if struct.unpack('<i', rec[:4])[0] != 5:
            out.append([])
            continue
        nparts, npts = struct.unpack('<ii', rec[36:44])
        parts = list(struct.unpack(f'<{nparts}i', rec[44:44 + 4 * nparts])) + [npts]
        off = 44 + 4 * nparts
        pts = [struct.unpack('<2d', rec[off + 16 * k:off + 16 * k + 16]) for k in range(npts)]
        out.append([[(round(x, 6), round(y, 6)) for x, y in pts[a:c]] for a, c in zip(parts[:-1], parts[1:])])
    return out


def chain(edges):
    adj = {}
    for a, b in edges:
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    used, rings = set(), []
    for a, b in edges:
        if (a, b) in used or (b, a) in used:
            continue
        ring, cur = [a], b
        used.add((a, b))
        while cur != a:
            ring.append(cur)
            nxt = next((n for n in adj[cur] if (cur, n) not in used and (n, cur) not in used), None)
            if nxt is None:
                break
            used.add((cur, nxt))
            cur = nxt
        rings.append(ring + [a])
    return rings


def simplify(pts, tol):
    if len(pts) < 5:
        return pts
    keep = {0, len(pts) - 1, len(pts) // 2}
    stack = [(0, len(pts) // 2), (len(pts) // 2, len(pts) - 1)]
    while stack:
        lo, hi = stack.pop()
        ax, ay = pts[lo]
        bx, by = pts[hi]
        dx, dy = bx - ax, by - ay
        L = (dx * dx + dy * dy) ** 0.5
        best, bi = 0, None
        for i in range(lo + 1, hi):
            px, py = pts[i]
            d = abs(dy * px - dx * py + bx * ay - by * ax) / L if L else ((px - ax) ** 2 + (py - ay) ** 2) ** 0.5
            if d > best:
                best, bi = d, i
        if bi is not None and best > tol:
            keep.add(bi)
            stack += [(lo, bi), (bi, hi)]
    return [pts[i] for i in sorted(keep)]


def dissolve(rings, tol):
    cnt = {}
    for r in rings:
        for a, b in zip(r[:-1], r[1:]):
            if a != b:
                k = (a, b) if a < b else (b, a)
                cnt[k] = cnt.get(k, 0) + 1
    loops = [simplify(r, tol) for r in chain([k for k, n in cnt.items() if n == 1])]
    return [[[round(x, 4), round(y, 4)] for x, y in r] for r in loops if len(r) >= 4]


def shapes():
    """市区町村（政令指定都市は区）ごとの境界と、大阪市・京都市・神戸市・堺市をまとめた境界。水面調査区は除く。"""
    groups, prefs = {}, {}
    for p in PREFS + ('30',):  # 和歌山県は地図の縁取りだけに使う
        z = zipfile.ZipFile(get(GIS.format(p), f'gis_{p}.zip'))
        shp = next(n for n in z.namelist() if n.endswith('.shp'))
        dbf = next(n for n in z.namelist() if n.endswith('.dbf'))
        recs, polys = dbf_records(z.read(dbf)), shp_polys(z.read(shp))
        for rec, poly in zip(recs, polys):
            if rec.get('HCODE') == '8154':  # 水面調査区（海面など）は描かない（尼崎市の沖などが陸に見えるため）
                continue
            c = rec['PREF'] + rec['CITY']
            groups.setdefault(c, []).extend(poly)
            prefs.setdefault('pref' + rec['PREF'], []).extend(poly)
    inbox = lambda rings: any(134.8 < x < 136.1 and 34.2 < y < 35.2 for r in rings for x, y in r[::20])
    out = {}
    for c, rings in groups.items():
        if inbox(rings):
            out[c] = dissolve(rings, 0.0003)
    for c, rings in prefs.items():
        out[c] = dissolve(rings, 0.0005)
    for city, lo, hi in (('27100', 27102, 27128), ('26100', 26101, 26111), ('28100', 28101, 28111), ('27140', 27141, 27147)):
        rr = []
        for c in groups:
            if lo <= int(c) <= hi:
                rr.extend(groups[c])
        out[city] = dissolve(rr, 0.0003)
    return out


def main():
    M = {}
    pop2020(M)
    age3(M)
    daynight(M)
    households(M)
    commuting(M)
    d = {'retrieved': datetime.date.today().isoformat(), 'muni': M, 'shapes': shapes(),
         'note': '国勢調査（総務省統計局）。昼夜間人口の2020年は原数値（"2020"）と不詳補完値（"2020_補完"）。'
                 '通勤の od は15歳以上就業者（従業地「不詳」を除く）。'}
    json.dump(d, open(OUT, 'w'), ensure_ascii=False)
    print('wrote', OUT, os.path.getsize(OUT) // 1024, 'KB')


if __name__ == '__main__':
    main()
