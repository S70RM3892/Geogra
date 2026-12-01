"""通し演習12 第4問（商業・サービス業の立地と情報化）の e-Stat のデータを取得し、
tools/data/m12_q4_services.json に 'estat' として追記する（World Bank 分は build_m12_q4_services_data.py）。

使う統計（すべて e-Stat のファイル。https://www.e-stat.go.jp/stat-search/file-download?statInfId=<ID>&fileKind=0）
- 商業動態統計調査 時系列データ（経済産業省）: 百貨店・スーパー 000031387994、コンビニエンスストア 000031387995、
  家電大型専門店 000031387996、ドラッグストア 000031387997、ホームセンター 000031387998（年＝暦年の販売額・店舗数）
- 令和3年経済センサス‐活動調査 第9-2表 産業(小分類)別 事業所数・従業者数（全国、都道府県、市区町村）
  000040067888（三重県〜沖縄県。熊本県の市町村を使う）。2021年6月1日現在。
- 令和2年国勢調査 第1-1表 人口・5年間の人口増減率・面積・人口密度 000032142402、
  従業地・通学地集計 第1-1表 昼夜間人口比率 000032214141
- 統計GIS 境界データ（令和2年国勢調査 小地域、JGD2011経緯度、市区町村ごとのシェープファイル）
  https://www.e-stat.go.jp/gis/statmap-search/data?dlserveyId=A002005212020&code=<5桁>&coordSys=1&format=shape&downloadType=5&datum=2011
環境変数 ESTAT_CACHE に取得済みファイルの置き場を指定すると、そこにあるファイルは取り直さない。
必要: openpyxl
"""
import os, io, sys, json, time, struct, zipfile, tempfile, urllib.request, datetime
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'data', 'm12_q4_services.json')
DL = 'https://www.e-stat.go.jp/stat-search/file-download?statInfId={}&fileKind=0'
GIS = ('https://www.e-stat.go.jp/gis/statmap-search/data?dlserveyId=A002005212020&code={}'
       '&coordSys=1&format=shape&downloadType=5&datum=2011')
CACHE = os.environ.get('ESTAT_CACHE') or os.path.join(tempfile.gettempdir(), 'm12_q4_estat')  # 大きいファイルはリポジトリに置かない
os.makedirs(CACHE, exist_ok=True)

# 図4の地図に描く市町村（熊本市は区ごと）と、宮崎県の隣接町
MUNI = {'43101': '熊本市中央区', '43102': '熊本市東区', '43103': '熊本市西区', '43104': '熊本市南区', '43105': '熊本市北区',
        '43202': '八代市', '43206': '玉名市', '43208': '山鹿市', '43210': '菊池市', '43211': '宇土市', '43212': '上天草市',
        '43213': '宇城市', '43214': '阿蘇市', '43216': '合志市', '43348': '美里町', '43364': '玉東町', '43403': '大津町',
        '43404': '菊陽町', '43428': '高森町', '43432': '西原村', '43433': '南阿蘇村', '43441': '御船町', '43442': '嘉島町',
        '43443': '益城町', '43444': '甲佐町', '43447': '山都町', '43468': '氷川町',
        '43204': '荒尾市', '43367': '南関町', '43368': '長洲町', '43369': '和水町', '43423': '南小国町', '43425': '産山村', '43511': '五木村', '43507': '水上村', '43514': 'あさぎり町',
        '45441': '五ヶ瀬町', '45442': '高千穂町', '45430': '椎葉村', '45429': '諸塚村', '45443': '日之影町',
        '44208': '竹田市'}
TABLE = ['43100', '43442', '43216', '43447', '43404', '43403', '43443']  # 表に使う候補（熊本市と周辺）


def get(url, name):
    p = os.path.join(CACHE, name)
    if os.path.exists(p) and os.path.getsize(p) > 100:
        return p
    for i in range(4):
        try:
            with urllib.request.urlopen(url, timeout=600) as r:
                open(p, 'wb').write(r.read())
            return p
        except Exception:  # noqa
            if i == 3:
                raise
            time.sleep(5)


def num(x):
    return x if isinstance(x, (int, float)) else None


def cy_rows(path, sheet_prefix, ncol):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    ws = wb[next(s for s in wb.sheetnames if s.startswith(sheet_prefix))]
    out, head = {}, None
    for row in ws.iter_rows(values_only=True):
        cells = list(row)
        for j, c in enumerate(cells[:3]):
            s = str(c or '')
            if s.endswith('年') and s[:4].isdigit() and len(s) == 5:
                out[s[:4]] = [num(v) for v in cells[j + 1:j + 1 + ncol]]
                break
            if s in ('合計', '商品販売額') and head is None:
                head = [str(v) for v in cells[j:j + ncol]]
    return head, out


def formats():
    f = {}
    h, r = cy_rows(get(DL.format('000031387994'), 'dept.xlsx'), '百貨店　販売額　年', 13)
    f['百貨店'] = {'unit': '百万円', 'cols': h, 'rows': r}
    h, r = cy_rows(get(DL.format('000031387995'), 'cvs.xlsx'), '販売額(value)年(CY)', 7)
    h = ['合計', '商品販売額', 'FF・日配食品', '加工食品', '非食品', 'サービス売上高', '店舗数']  # 表頭が4列目から始まるため固定
    f['コンビニエンスストア'] = {'unit': '百万円（店舗数は年末）', 'cols': h, 'rows': r}
    h, r = cy_rows(get(DL.format('000031387996'), 'elec.xlsx'), '販売額(value)年(CY)', 18)
    f['家電大型専門店'] = {'unit': '百万円', 'cols': h, 'rows': r}
    h, r = cy_rows(get(DL.format('000031387997'), 'drug.xlsx'), '販売額(value)年(CY)', 11)
    f['ドラッグストア'] = {'unit': '百万円（店舗数は年末）', 'cols': h, 'rows': r}
    h, r = cy_rows(get(DL.format('000031387998'), 'hc.xlsx'), '販売額(value)年(CY)', 11)
    f['ホームセンター'] = {'unit': '百万円（店舗数は年末）', 'cols': h, 'rows': r}
    return f


def census():
    """経済センサス（熊本県の市町村）: 全産業・卸売業・小売業・百貨店，総合スーパーの事業所数と従業者数。"""
    want = {'AS_全産業', 'I1_卸売業', 'I2_小売業', '561_百貨店，総合スーパー'}
    wb = openpyxl.load_workbook(get(DL.format('000040067888'), 'ec_b1_009_2_3.xlsx'), read_only=True)
    ws = wb[wb.sheetnames[0]]
    out = {}
    for row in ws.iter_rows(min_row=10, values_only=True):
        if row[0] is None or not str(row[1]).startswith('43') or row[4] not in want:
            continue
        out.setdefault(str(row[1]).split('_')[0], {})[row[4]] = {'name': str(row[1]).split('_', 1)[1], 'est': num(row[5]), 'emp': num(row[6])}
    return out


def population():
    wb = openpyxl.load_workbook(get(DL.format('000032142402'), 'pop2020.xlsx'), read_only=True)
    ws = wb[wb.sheetnames[0]]
    out = {}
    for row in ws.iter_rows(min_row=16, values_only=True):
        if row[0] is None or '旧：' in str(row[6]) or not str(row[5])[:2] in ('43', '44', '45'):
            continue
        out[str(row[5])] = {'name': str(row[6]).split('_', 1)[1], 'pop2020': num(row[7]), 'pop2015': num(row[10]),
                            'change_pct': num(row[12]), 'area_km2': num(row[14]), 'density': num(row[15])}
    wb = openpyxl.load_workbook(get(DL.format('000032214141'), 'daynight2020.xlsx'), read_only=True)
    ws = wb[wb.sheetnames[0]]
    for row in ws.iter_rows(min_row=11, values_only=True):
        if row[3] == '0_総数' and row[4] == '00_総数' and str(row[2])[:5] in out:
            out[str(row[2])[:5]].update({'night': num(row[5]), 'day': num(row[17]), 'day_night_ratio': num(row[24])})
    return out


def shp_rings(b):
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


def chain(edges):
    """向きのない辺の集合を、閉じた線（リング）につなぐ。"""
    adj = {}
    for a, b in edges:
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    used, rings = set(), []
    for a, b in edges:
        if (a, b) in used or (b, a) in used:
            continue
        ring, prev, cur = [a], a, b
        used.add((a, b))
        while cur != a:
            ring.append(cur)
            nxt = next((n for n in adj[cur] if (cur, n) not in used and (n, cur) not in used), None)
            if nxt is None:
                break
            used.add((cur, nxt))
            prev, cur = cur, nxt
        rings.append(ring + [a])
    return rings


def simplify(pts, tol):
    """Douglas-Peucker 法で点を間引く（経緯度のまま。tol は度）。"""
    if len(pts) < 4:
        return pts
    def dp(lo, hi, keep):
        ax, ay = pts[lo]; bx, by = pts[hi]
        dx, dy = bx - ax, by - ay
        L = (dx * dx + dy * dy) ** 0.5 or 1e-12
        best, bi = 0, None
        for i in range(lo + 1, hi):
            px, py = pts[i]
            d = abs(dy * px - dx * py + bx * ay - by * ax) / L if (dx or dy) else ((px - ax) ** 2 + (py - ay) ** 2) ** 0.5
            if d > best:
                best, bi = d, i
        if bi is not None and best > tol:
            keep.add(bi)
            dp(lo, bi, keep)
            dp(bi, hi, keep)
    keep = {0, len(pts) - 1, len(pts) // 2}
    dp(0, len(pts) // 2, keep)
    dp(len(pts) // 2, len(pts) - 1, keep)
    return [pts[i] for i in sorted(keep)]


def shapes():
    """市町村（熊本市は5区をまとめる）ごとに、小地域のポリゴンの外周だけをつないで間引いたリング。"""
    groups = {}
    for code, nm in MUNI.items():
        z = zipfile.ZipFile(get(GIS.format(code), f'gis_{code}.zip'))
        shp = next(n for n in z.namelist() if n.endswith('.shp'))
        gc = '43100' if code.startswith('431') else code
        groups.setdefault(gc, []).extend(shp_rings(z.read(shp)))
    out = {}
    for gc, rings in groups.items():
        cnt = {}
        for r in rings:
            for a, b in zip(r[:-1], r[1:]):
                if a != b:
                    k = (a, b) if a < b else (b, a)
                    cnt[k] = cnt.get(k, 0) + 1
        edges = [k for k, n in cnt.items() if n == 1]
        loops = [simplify(r, 0.0004) for r in chain(edges)]
        out[gc] = {'name': '熊本市' if gc == '43100' else MUNI[gc],
                   'rings': [[[round(x, 4), round(y, 4)] for x, y in r] for r in loops if len(r) >= 4]}
    return out


def main():
    d = json.load(open(OUT)) if os.path.exists(OUT) else {}
    quick = '--shapes-only' in sys.argv and 'estat' in d  # 経済センサス・商業動態は保存済みのものを使う
    d['estat'] = {'retrieved': datetime.date.today().isoformat(),
                  'formats': formats(),
                  'census2021': d['estat']['census2021'] if quick else census(),
                  'pop2020': population(), 'shapes': shapes(),
                  'note': '商業動態統計は暦年の販売額（百万円）と年末の店舗数。経済センサスは2021年6月1日現在の従業者数。'}
    json.dump(d, open(OUT, 'w'), ensure_ascii=False)
    print('wrote', OUT, os.path.getsize(OUT) // 1024, 'KB')


if __name__ == '__main__':
    main()
