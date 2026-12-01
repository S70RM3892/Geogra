"""通し演習13 第5問（日本の人口減少と地域の変化）のデータを e-Stat から取得し、
tools/data/m13_q5_depopulation.json に保存する。

使う統計（すべて e-Stat のファイル。https://www.e-stat.go.jp/stat-search/file-download?statInfId=<ID>&fileKind=<k>）
- 問1: 住民基本台帳人口移動報告 2024年 年報 第8-3表「年齢（５歳階級）、男女、住所地別転入超過数－都道府県、３大都市圏、21大都市」000040243458
- 問2: 国勢調査 時系列データ 第6表「年齢（3区分），男女別人口及び年齢別割合－都道府県，市区町村」北海道 000001085975
- 問3: 令和2年国勢調査 人口等基本集計 第44-1表「男女，国籍別人口－全国，都道府県，市区町村」000032142708
       住民基本台帳に基づく人口 令和3年1月1日【外国人住民】市区町村別人口 000040306693、市区町村別年齢階級別人口 000040306694
- 問4: 令和5年住宅・土地統計調査 時系列 第1-2表「居住世帯の有無(7区分)別住宅数…」000040354028（fileKind=4）、
       第4表「空き家の種類(4区分)、建て方(4区分)別空き家数」000040354032（fileKind=4）
- 問5: 住民基本台帳に基づく人口 令和7年1月1日【日本人住民】都道府県別人口、人口動態 000040306656、【外国人住民】000040306664
       在留外国人統計 2023年12月末 23-12-01 000040186952、2024年12月末 24-12-01-1 000040292366（全国の在留資格別。解説用）
       在留外国人統計 2024年12月末 都道府県・国籍・在留資格・年齢別の元データ（シート「令和6年12月末」）000040292372
- 問6: 令和2年国勢調査 人口等基本集計 第1-1表（人口・2015年の人口（組替）・5年間の人口増減率）000032142402
- 地図: 統計GIS 境界データ（令和2年国勢調査 小地域、JGD2011経緯度）北海道・宮城県・群馬県・長野県
環境変数 ESTAT_CACHE に取得済みファイルの置き場を指定すると、そこにあるファイルは取り直さない。
必要: openpyxl
"""
import os, json, time, struct, zipfile, tempfile, urllib.request, datetime
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'data', 'm13_q5_depopulation.json')
DL = 'https://www.e-stat.go.jp/stat-search/file-download?statInfId={}&fileKind={}'
GIS = ('https://www.e-stat.go.jp/gis/statmap-search/data?dlserveyId=A002005212020&code={}'
       '&coordSys=1&format=shape&downloadType=5&datum=2011')
CACHE = os.environ.get('ESTAT_CACHE') or os.path.join(tempfile.gettempdir(), 'm13_q5_estat')
os.makedirs(CACHE, exist_ok=True)


def get(url, name):
    p = os.path.join(CACHE, name)
    if os.path.exists(p) and os.path.getsize(p) > 20000:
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


def book(sid, kind=0):
    name = sid + ('_k4' if kind == 4 else '') + '.xlsx'
    return openpyxl.load_workbook(get(DL.format(sid, kind), name), read_only=True)


def num(x):
    return x if isinstance(x, (int, float)) else None


# ---------------- 問1 地方中枢都市の転入超過（2024年） ----------------
CITIES = {'01100': '札幌市', '04100': '仙台市', '34100': '広島市', '40130': '福岡市'}
REGION = {  # 同じ地方の他県（道県自身は除く）
    '04100': ['青森県', '岩手県', '秋田県', '山形県', '福島県'],
    '34100': ['鳥取県', '島根県', '岡山県', '山口県'],
    '40130': ['佐賀県', '長崎県', '熊本県', '大分県', '宮崎県', '鹿児島県', '沖縄県'],
    '01100': [],
}
OWN = {'01100': '北海道', '04100': '宮城県', '34100': '広島県', '40130': '福岡県'}


def q1():
    ws = book('000040243458').worksheets[0]
    ages = None
    raw = {}
    for i, r in enumerate(ws.iter_rows(values_only=True)):
        if i == 5:
            ages = list(r[9:29])
        if i < 7 or r[0] != '転入超過数' or r[4] != '移動者':
            continue
        c = str(r[1]).zfill(5)
        if c not in CITIES:
            continue
        raw.setdefault(c, {})[r[8]] = {'total': r[9], 'by_age': dict(zip(ages[1:], r[10:29]))}
    out = {}
    for c, d in raw.items():
        reg = sum(d[p]['total'] for p in REGION[c])
        out[CITIES[c]] = {'all': d['全国']['total'], 'own_pref': d[OWN[c]]['total'], 'region_others': reg if REGION[c] else None,
                          'region_list': REGION[c], 'tokyo_area': d['東京圏']['total'], 'osaka_area': d['大阪圏']['total'],
                          'nagoya_area': d['名古屋圏']['total'],
                          'tokyo_area_20_24': d['東京圏']['by_age']['20歳～24歳'],
                          'by_origin': {k: v['total'] for k, v in d.items()}}
    return out


# ---------------- 問2 北海道の3市町の人口と65歳以上人口（2000・2010・2020年） ----------------
Q2 = {'01204': '旭川市', '01234': '北広島市', '01563': '雄武町', '01100': '札幌市'}


def q2():
    wb = book('000001085975')
    out = {}
    for sh, y in (('平成12年', 2000), ('平成22年', 2010), ('令和2年_原数値', 2020)):
        for r in wb[sh].iter_rows(values_only=True):
            if r[2] and str(r[2]) in Q2 and num(r[4]) is not None:
                out.setdefault(Q2[str(r[2])], {})[y] = {'pop': r[4], 'p65': r[7], 'pct65': round(r[18], 2)}
    return out


# ---------------- 問3 外国人住民（川上村・女川町・大泉町） ----------------
Q3 = {'20304': '川上村', '04581': '女川町', '10524': '大泉町'}
Q3J = {'203041': '川上村', '045811': '女川町', '105244': '大泉町'}  # 住民基本台帳の団体コード（検査数字つき）


def q3():
    out = {v: {} for v in Q3.values()}
    ws = book('000032142708').worksheets[0]
    hdr = None
    for i, r in enumerate(ws.iter_rows(values_only=True)):
        if i == 7:
            hdr = list(r)
        if i >= 10 and r[0] == '0_総数' and str(r[3])[:5] in Q3:
            d = dict(zip(hdr[4:], r[4:]))
            out[Q3[str(r[3])[:5]]]['census2020'] = {'total': d['0_総数'], 'foreign': d['1_外国人'],
                                                   'unknown': d['3_日本人・外国人の別「不詳」'],
                                                   'nationality': {k.split('_', 1)[1]: v for k, v in d.items()
                                                                   if k and k[:3].isdigit() and len(k.split('_')[0]) == 3}}
    ws = book('000040306693').worksheets[0]
    for r in ws.iter_rows(values_only=True):
        if r[0] in Q3J:
            out[Q3J[r[0]]]['jumin2021'] = {'male': r[3], 'female': r[4], 'total': r[5]}
    ws = book('000040306694').worksheets[0]
    ages = None
    for i, r in enumerate(ws.iter_rows(values_only=True)):
        if i == 1:
            ages = list(r[5:26])
        if r[0] in Q3J and r[3] in ('男', '女', '計'):
            out[Q3J[r[0]]].setdefault('jumin2021_age', {})[r[3]] = {'total': r[4], 'ages': ages, 'v': list(r[5:26])}
    return out


# ---------------- 問4 空き家（山口県・鹿児島県・大阪市・全国） ----------------
Q4 = ('全国', '山口県', '鹿児島県', '大阪市')


def clean(s):
    return ''.join(ch for ch in str(s) if not ch.isascii() and ch != '\u3000')


def q4():
    wb = book('000040354028', 4)
    out = {k: {} for k in Q4}
    # 平成15年の表は列の並びが違う（二次的住宅が先）
    for sh, y, cols in (('平成15年', 2003, {'dw': 4, 'vac': 8, 'second': 9, 'rent': 11, 'sale': 12, 'other': 13}),
                        ('平成25年', 2013, None),
                        ('令和5年', 2023, {'dw': 5, 'vac': 9, 'other': 10, 'rent': 11, 'sale': 12, 'second': 13})):
        ws = wb[sh]
        rows = list(ws.iter_rows(values_only=True))
        if cols is None:  # 平成25年は見出しから判断
            continue
        for r in rows:
            name = clean(''.join(str(x) for x in r[1:4] if x))
            if name in Q4 and num(r[cols['dw']]) is not None:
                out[name][y] = {k: r[v] for k, v in cols.items()}
    wb = book('000040354032', 4)
    for sh in ('総数', '一戸建', '共同住宅'):
        rows = list(wb[sh].iter_rows(values_only=True))
        years = rows[12]
        for r in rows[13:]:
            if r[2] in Q4 and sh not in out[r[2]].get('by_type_of_building', {}):  # 全国は注つきの2行目（旧集計）を使わない
                # 空き家総数の列は5列目から、年が初めて戻るまで（総数の表は1958〜2023年、建て方別の表は1998〜2023年）
                v, c = {}, 5
                while c < len(years) and isinstance(years[c], int) and str(years[c]) not in v:
                    if num(r[c]) is not None:
                        v[str(years[c])] = r[c]
                    c += 1
                out[r[2]].setdefault('by_type_of_building', {})[sh] = v
    for k, d in out.items():
        for y in (2003, 2023):
            v = d[y]
            d[y]['rates'] = {t: round(100 * v[t] / v['dw'], 2) for t in ('vac', 'other', 'rent', 'sale', 'second')}
        b = d['by_type_of_building']
        d['detached_share'] = {y: round(100 * b['一戸建'][y] / b['総数'][y], 1) for y in ('2003', '2023')}
    return out


# ---------------- 問5 日本人と外国人の人口の増減（2024年、都道府県） ----------------
def q5():
    def load(sid):
        ws = book(sid).worksheets[0]
        D = {}
        for i, r in enumerate(ws.iter_rows(values_only=True)):
            if i >= 6 and r[1] and num(r[4]) is not None:
                D[r[1]] = r
        return D
    J, F = load('000040306656'), load('000040306664')
    out = {}
    for p in J:
        j, f = J[p], F[p]
        out[p] = {'jp_pop2025': j[4], 'jp_change': j[24], 'jp_rate': round(j[25], 3), 'jp_nat_rate': round(j[27], 3),
                  'jp_soc_rate': round(j[29], 3),
                  'fr_pop2025': f[4], 'fr_change': f[22], 'fr_rate': round(f[23], 2), 'fr_soc': f[26],
                  'fr_share2025': round(100 * f[4] / (j[4] + f[4]), 2)}
    return out


# 在留資格を表6の区分にまとめる（身分・地位に基づく在留資格＝永住者・特別永住者・日本人の配偶者等・永住者の配偶者等・定住者）
def status_group(st):
    c = int(st[:2])
    if c in (35, 36, 37, 38, 39):
        return 'mibun'
    if 23 <= c <= 28:
        return 'jisshu'
    if c in (21, 22):
        return 'tokutei'
    if c == 31:
        return 'ryugaku'
    if c == 16:
        return 'gijinkoku'
    return 'other'


def q5_status():
    ws = book('000040292372')['令和6年12月末']
    out = {}
    for i, r in enumerate(ws.iter_rows(values_only=True)):
        if i == 0 or not isinstance(r[6], (int, float)):
            continue
        pref = r[5].split('：', 1)[1]
        d = out.setdefault(pref, {'total': 0, 'by_status': {}, 'groups': {}})
        d['total'] += r[6]
        d['by_status'][r[1]] = d['by_status'].get(r[1], 0) + r[6]
        g = status_group(r[1])
        d['groups'][g] = d['groups'].get(g, 0) + r[6]
    # 全国の在留資格別の人数（2023年末・2024年末）。解説で在留資格ごとの増加率を示すのに使う
    nat = {}
    for y, sid in ((2023, '000040186952'), (2024, '000040292366')):
        for r in book(sid).worksheets[0].iter_rows(values_only=True):
            if r[1] == '総数' and r[2] == '総数' and isinstance(r[4], (int, float)):
                nat.setdefault(r[3], {})[str(y)] = r[4]
    out['_全国_2023_2024'] = nat
    return out


# ---------------- 問6 人口規模別の市町村の人口増減（2015→2020年） ----------------
def q6():
    ws = book('000032142402').worksheets[0]
    M = []
    for i, r in enumerate(ws.iter_rows(values_only=True)):
        if i < 15 or '旧：' in str(r[6]):
            continue
        kind, code = r[0], str(r[5])
        ok = kind in ('2', '3') or (kind == '1' and code != '13100') or (kind == '0' and code.startswith('131') and int(code) <= 13123)
        if ok:
            M.append({'code': code, 'name': str(r[6]).split('_', 1)[1], 'p20': r[7], 'p15': r[10], 'rate': r[12]})
    # 年齢3区分の割合（2020年、年齢不詳を除いて計算）: 第2-7表（5歳階級及び3区分）
    age = {}
    for r in book('000032142410').worksheets[0].iter_rows(min_row=13, values_only=True):
        if r[0] == '0_国籍総数' and r[1] == '0_総数' and '旧：' not in str(r[8]):
            v = [x if isinstance(x, int) else 0 for x in r[9:35]]
            age[str(r[7])] = {'known': v[0] - v[22], 'u15': v[23], 'o65': v[25]}
    for m in M:
        m.update(age[m['code']])
    excluded = [m['name'] for m in M if num(m['p15']) is None]
    M = [m for m in M if num(m['p15']) is not None]
    tot15, tot20 = sum(m['p15'] for m in M), sum(m['p20'] for m in M)
    cls = [(0, 5000), (5000, 10000), (10000, 30000), (30000, 100000), (100000, 300000), (300000, 10 ** 9)]
    rows = []
    for lo, hi in cls:
        S = [m for m in M if lo <= m['p15'] < hi]
        p15, p20 = sum(m['p15'] for m in S), sum(m['p20'] for m in S)
        rows.append({'lo': lo, 'hi': hi, 'n': len(S), 'n_inc': sum(1 for m in S if m['p20'] > m['p15']),
                     'n_dec10': sum(1 for m in S if m['rate'] <= -10), 'p15': p15, 'p20': p20,
                     'rate': round(100 * (p20 / p15 - 1), 2), 'share20': round(100 * p20 / tot20, 1),
                     'u15_pct': round(100 * sum(m['u15'] for m in S) / sum(m['known'] for m in S), 1),
                     'o65_pct': round(100 * sum(m['o65'] for m in S) / sum(m['known'] for m in S), 1),
                     'inc_list': [m['name'] for m in S if m['p20'] > m['p15']] if lo == 0 else None})
    return {'classes': rows, 'n_total': len(M), 'excluded_no2015': excluded, 'tot15': tot15, 'tot20': tot20}


# ---------------- 地図用の境界 ----------------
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


SHAPES = {'01': {'01204', '01234', '01563', '01101', '01102', '01103', '01104', '01105', '01106', '01107', '01108', '01109', '01110'},
          '04': {'04581'}, '10': {'10524'}, '20': {'20304'}}


def shapes():
    out = {}
    for p, want in SHAPES.items():
        z = zipfile.ZipFile(get(GIS.format(p), f'gis_{p}.zip'))
        shp = next(n for n in z.namelist() if n.endswith('.shp'))
        dbf = next(n for n in z.namelist() if n.endswith('.dbf'))
        recs, polys = dbf_records(z.read(dbf)), shp_polys(z.read(shp))
        groups = {}
        for rec, poly in zip(recs, polys):
            c = rec['PREF'] + rec['CITY']
            if c in want:
                groups.setdefault('01100' if c.startswith('011') else c, []).extend(poly)
        for c, rings in groups.items():
            d = dissolve(rings, 0.002)
            pts = [pt for r in d for pt in r]
            # 重心の代わりに外接矩形の中心ではなく頂点の平均（記号を置く位置の目安）
            out[c] = {'rings': d, 'center': [round(sum(x for x, _ in pts) / len(pts), 4), round(sum(y for _, y in pts) / len(pts), 4)]}
    return out


def main():
    import sys
    if sys.argv[1:] == ['q4']:  # 問4（空き家）だけを取り直して、既存の JSON に加える
        d = json.load(open(OUT))
        d['q4'] = q4()
        json.dump(d, open(OUT, 'w'), ensure_ascii=False)
        print('wrote', OUT, os.path.getsize(OUT) // 1024, 'KB')
        return
    if sys.argv[1:] == ['q5_status']:  # 在留資格別の構成だけを取り直して、既存の JSON に加える
        d = json.load(open(OUT))
        d['q5_status'] = q5_status()
        d['note'] = d['note'].split(' 問5の表6')[0] + ' 問5の表6は在留外国人統計（2024年12月末、中長期在留者と特別永住者）。'
        json.dump(d, open(OUT, 'w'), ensure_ascii=False)
        print('wrote', OUT, os.path.getsize(OUT) // 1024, 'KB')
        return
    d = {'retrieved': datetime.date.today().isoformat(),
         'q1': q1(), 'q2': q2(), 'q3': q3(), 'q4': q4(), 'q5': q5(), 'q5_status': q5_status(), 'q6': q6(), 'shapes': shapes(),
         'note': '問1は住民基本台帳人口移動報告2024年（日本人と外国人の移動者）。問5は住民基本台帳に基づく人口（2025年1月1日、2024年の動態）。 問5の表6は在留外国人統計（2024年12月末、中長期在留者と特別永住者）。'}
    json.dump(d, open(OUT, 'w'), ensure_ascii=False)
    print('wrote', OUT, os.path.getsize(OUT) // 1024, 'KB')


if __name__ == '__main__':
    main()
