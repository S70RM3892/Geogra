"""通し演習11 第2問（十勝平野）の統計データを取得して保存する。
- 農林水産省「市町村別農業産出額（推計）」（e-Stat, 政府統計コード 00500249）北海道の表
  2024年: statInfId=000040477278（EXCEL）/ 2014年: statInfId=000031646193（PDF。pdftotext -layout で読む）
- 農林水産省「畜産統計」乳用牛飼養戸数・頭数累年統計 北海道（e-Stat statInfId=000040414814）
出力: tools/data/m11_q2_tokachi.json（十勝総合振興局の19市町村。単位: 1,000万円）
      tools/data/m11_q2_dairy.json（北海道の乳用牛 飼養戸数・飼養頭数）
"""
import os, re, io, json, time, subprocess, tempfile, urllib.request
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'data', 'm11_q2_tokachi.json')
DL = 'https://www.e-stat.go.jp/stat-search/file-download?statInfId={}&fileKind={}'
# 十勝総合振興局の市町村コード（下3桁）
TOKACHI = {207: '帯広市', 631: '音更町', 632: '士幌町', 633: '上士幌町', 634: '鹿追町', 635: '新得町', 636: '清水町',
           637: '芽室町', 638: '中札内村', 639: '更別村', 641: '大樹町', 642: '広尾町', 643: '幕別町', 644: '池田町',
           645: '豊頃町', 646: '本別町', 647: '足寄町', 648: '陸別町', 649: '浦幌町'}
KEYS = ['total', 'kousaku', 'rice', 'mugi', 'zakkoku', 'mame', 'imo', 'veg', 'fruit', 'flower', 'kogei', 'other_crop',
        'chikusan', 'nikugyu', 'nyugyu', 'milk', 'buta', 'tori', 'egg', 'broiler', 'other_livestock', 'kakou']


def get(url):
    for i in range(4):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                return r.read()
        except Exception:  # noqa
            if i == 3:
                raise
            time.sleep(3)


def num(x):
    if x is None:
        return None
    s = str(x).replace(',', '').strip()
    if s in ('-',):
        return 0
    if s in ('x', 'X', '…'):
        return None  # 秘匿
    return int(float(s))


def y2024():
    wb = openpyxl.load_workbook(io.BytesIO(get(DL.format('000040477278', 4))), read_only=True)
    rows = list(wb.worksheets[0].iter_rows(values_only=True))
    out = {}
    for r in rows:
        if r and isinstance(r[1], int) and r[1] in TOKACHI:
            # 2024年の表は「工芸農作物」の次に「茶」の列がある（北海道は空欄）
            v = list(r[2:25])
            vals = v[:11] + [v[12]] + v[13:]
            out[TOKACHI[r[1]]] = dict(zip(KEYS, map(num, vals)))
    return out


def y2014():
    pdf = get(DL.format('000031646193', 2))
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, 'a.pdf')
        open(p, 'wb').write(pdf)
        subprocess.run(['pdftotext', '-layout', p, os.path.join(d, 'a.txt')], check=True)
        lines = open(os.path.join(d, 'a.txt'), encoding='utf-8').read().split('\n')
    out = {}
    # 北海道の表だけを読む（青森県の表が始まる前まで）
    end = next(i for i, l in enumerate(lines) if re.match(r'^\s*２\s+青森', l))
    part = lines[:end]
    crop, live = {}, {}
    for l in part:
        t = l.split()
        if not t:
            continue
        # 耕種の行: 名前（字間あり）… コード  (1)〜(10)
        m = re.match(r'^\s*([^\d\s-][^\d]*?)\s+(\d{3})\s+([\d,x\-\s]+)$', l)
        if m and len(m.group(3).split()) == 10:
            c = int(m.group(2))
            if c in TOKACHI:
                crop[c] = m.group(3).split()
            continue
        # 畜産の行: (11)〜(22) … コード
        if len(t) == 13 and re.fullmatch(r'\d{3}', t[-1]) and int(t[-1]) in TOKACHI:
            live[int(t[-1])] = t[:12]
    for c, nm in TOKACHI.items():
        vals = crop[c] + live[c]          # (1)…(22)
        out[nm] = dict(zip(KEYS, map(num, vals)))
    return out


def dairy():
    wb = openpyxl.load_workbook(io.BytesIO(get(DL.format('000040414814', 0))), read_only=True)
    out = {'source': '農林水産省「畜産統計」乳用牛飼養戸数・頭数累年統計 北海道 e-Stat statInfId=000040414814（公開2026-02-27）。'
                     '各年2月1日現在。令和2年以降は牛個体識別全国データベース等による加工統計。'}
    for r in wb.worksheets[0].iter_rows(values_only=True):
        m = re.search(r'\((\d{4})\)', str(r[0] or ''))
        if m and isinstance(r[1], (int, float)) and '旧' not in str(r[0]):
            out[m.group(1)] = {'farms': int(r[1]), 'head': int(r[2]), 'head_per_farm': r[9]}
    return out


if __name__ == '__main__':
    dj = dairy()
    json.dump(dj, open(os.path.join(HERE, 'data', 'm11_q2_dairy.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('dairy', dj['2014'], dj['2024'])
    d = {
        'source': '農林水産省「市町村別農業産出額（推計）」e-Stat 政府統計コード00500249 北海道。'
                  '2024年 statInfId=000040477278（公開2026-07-24）/ 2014年 statInfId=000031646193。単位: 1,000万円。'
                  'x は秘匿（null）、- は 0。',
        'y2024': y2024(),
        'y2014': y2014(),
    }
    for y in ('y2014', 'y2024'):
        assert len(d[y]) == 19, (y, len(d[y]))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(d, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for y in ('y2014', 'y2024'):
        tot = {k: sum((v[k] or 0) for v in d[y].values()) for k in KEYS}
        print(y, {k: tot[k] for k in KEYS})
    print('wrote', OUT)
