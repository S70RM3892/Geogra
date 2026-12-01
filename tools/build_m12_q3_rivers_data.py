"""通し演習12 第3問（河川と平野の地形・水害）のデータを取得する。
1) RivDIS v1.1（Vörösmarty, Fekete & Tucker 1998, UNESCO/ORNL DAAC, doi:10.3334/ORNLDAAC/199）の月流量から、使う観測所だけを取り出す。
   RivDIS の配布ファイル（STATION.DAT, RIVDIS.DAT）は ORNL DAAC から直接取れないため、GitHub の
   GeoOcean/BlueMath リポジトリ（toolkit/data/inputs/river_discharge/）に同梱された写しを git で取得して使う。
   使い方: python3 build_m12_q3_rivers_data.py [RivDISのフォルダ]
   1時間降水量の地点の追加: python3 build_m12_q3_rivers_data.py --add-hourly 宇都宮
   改訂（問1をニジェール川に、問2にアトバラ川を追加）: python3 build_m12_q3_rivers_data.py --add-r2 [RivDISのフォルダ] [NEの河川GeoJSON]
   改訂3（問5の位置図に2日間の降水量を載せる）: python3 build_m12_q3_rivers_data.py --add-stations
     DAILY の観測所の緯度・経度を、気象庁の観測所の選択ページ（stats/etrn/select/prefecture.php）から取る。
2) 気象庁の平年値（1991〜2020年）と、2015年9月の日降水量（関東・東北豪雨）。
3) 気象庁「世界の主な地点の平年値」（1991〜2020年）: バマコ（61291）、トンブクトゥ（61223）、ガヤ（61099）。
   https://www.data.jma.go.jp/cpd/monitor/nrmlist/NrmMonth.php?stn=<WMO番号>
4) ニジェール川の流路: Natural Earth 1:50m rivers_lake_centerlines（github.com/nvkelso/natural-earth-vector の geojson）。
出力: tools/data/m12_q3_rivers.json
"""
import os, sys, csv, json, re, subprocess, time, urllib.request, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'data', 'm12_q3_rivers.json')
STATIONS = [835, 1248, 514, 1487, 1225, 1226, 742, 745, 173, 168,
            61, 64, 1466, 1522]  # 改訂で追加: クリコロ・ディレ・マランヴィル（ニジェール川）、キロ3（アトバラ川）


def rivdis_dir():
    if len(sys.argv) > 1 and not sys.argv[1].startswith('--'):
        return sys.argv[1]
    if len(sys.argv) > 2 and sys.argv[1] == '--add-r2':
        return sys.argv[2]
    d = os.path.join(tempfile.gettempdir(), 'bluemath_rivdis')
    p = os.path.join(d, 'toolkit', 'data', 'inputs', 'river_discharge')
    if not os.path.exists(os.path.join(p, 'RIVDIS.DAT')):
        subprocess.run(['git', 'clone', '-q', '--depth', '1', '--filter=blob:none', '--no-checkout',
                        'https://github.com/GeoOcean/BlueMath', d], check=True)
        subprocess.run(['git', '-C', d, 'checkout', 'HEAD', '--', 'toolkit/data/inputs/river_discharge/'], check=True)
    return p


def rivdis():
    p = rivdis_dir()
    st = {}
    for r in csv.DictReader(open(os.path.join(p, 'STATION.DAT'), encoding='latin-1'), delimiter='|'):
        if int(r['POINTID']) in STATIONS:
            st[r['POINTID']] = {k: r[k] for k in ('STATION', 'RIVER', 'LAT', 'LON', 'COUNTRY', 'AREA', 'RELIABLE')}
            st[r['POINTID']]['data'] = {}
    for r in csv.DictReader(open(os.path.join(p, 'RIVDIS.DAT'), encoding='latin-1'), delimiter='|'):
        if r['POINTID'] in st:
            try:
                q = float(r['DISCHRG'])
            except ValueError:
                continue
            st[r['POINTID']]['data'][f"{int(r['YEAR'])}-{int(r['MONTH']):02d}"] = q
    return st


def get(url):
    for i in range(3):
        try:
            return urllib.request.urlopen(url, timeout=40).read().decode('utf-8')
        except Exception:
            time.sleep(2 + i)
    raise RuntimeError(url)


def rows(h):
    """etrn の表（class=data2_s）を行ごとのセルのリストにする。"""
    t = h[h.find('data2_s'):]
    t = t[:t.find('</table>')]
    out = []
    for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', t, re.S):
        cells = [re.sub(r'<[^>]+>', '', c).strip() for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', tr, re.S)]
        out.append(cells)
    return out


def num(s):
    s = s.replace(')', '').replace(']', '').replace(' ', '').strip()
    try:
        return float(s)
    except ValueError:
        return None


NORMALS = {  # name: (kind, prec_no, block_no)
    '旭川': ('sfc', 12, '47407'), '十日町': ('amd', 54, '0537'), '日田': ('sfc', 83, '47814'),
}
DAILY = {  # 2015年9月の日降水量
    '五十里': ('a1', 41, '1015'), '土呂部': ('a1', 41, '1221'), '今市': ('a1', 41, '1333'),
    '日光東町': ('a1', 41, '1675'), '塩谷': ('a1', 41, '1334'), '宇都宮': ('s1', 41, '47615'),
    '高根沢': ('a1', 41, '0334'), '真岡': ('a1', 41, '0338'), '下館': ('a1', 40, '1530'),
    '下妻': ('a1', 40, '0322'), '常総': ('a1', 40, '1661'), '坂東': ('a1', 40, '0323'),
}


def normals():
    out = {}
    for name, (kind, pr, bl) in NORMALS.items():
        url = f'https://www.data.jma.go.jp/stats/etrn/view/nml_{kind}_ym.php?prec_no={pr}&block_no={bl}&year=&month=&day=&view='
        R = rows(get(url))
        head = R[0]
        mon = [r for r in R if r and re.fullmatch(r'\d+月', r[0])]
        out[name] = {'url': url, 'header': head, 'months': [[num(c) if j else c for j, c in enumerate(r)] for r in mon],
                     'year': [num(c) if j else c for j, c in enumerate(next(r for r in R if r and r[0] == '年'))]}
        time.sleep(1)
    return out


def daily():
    out = {}
    for name, (kind, pr, bl) in DAILY.items():
        url = f'https://www.data.jma.go.jp/stats/etrn/view/daily_{kind}.php?prec_no={pr}&block_no={bl}&year=2015&month=9&day=&view='
        R = rows(get(url))
        d = {}
        for r in R:
            if r and re.fullmatch(r'\d+', r[0]):
                # 降水量（合計）は、地上気象観測所(s1)では4列目、アメダス(a1)では2列目
                d[int(r[0])] = r[3] if kind == 's1' else r[1]
        out[name] = {'url': url, 'prcp_total_mm': d}
        time.sleep(1)
    return out


HOURLY = {'今市': ('a1', 41, '1333'), '五十里': ('a1', 41, '1015'), '下妻': ('a1', 40, '0322'), '宇都宮': ('s1', 41, '47615')}


def hourly(names=None):
    """2015年9月8〜11日の1時間降水量。キーは '日-時'（時は1〜24、その時刻までの1時間）。
    降水量の列は、アメダス(a1)では2列目、地上気象観測所(s1)では4列目。"""
    out = {}
    for name, (kind, pr, bl) in HOURLY.items():
        if names and name not in names:
            continue
        d = {}
        for day in (8, 9, 10, 11):
            url = f'https://www.data.jma.go.jp/stats/etrn/view/hourly_{kind}.php?prec_no={pr}&block_no={bl}&year=2015&month=9&day={day}&view='
            for r in rows(get(url)):
                if r and re.fullmatch(r'\d+', r[0]):
                    d[f'{day}-{int(r[0])}'] = r[3] if kind == 's1' else r[1]
            time.sleep(1)
        out[name] = {'url': f'https://www.data.jma.go.jp/stats/etrn/view/hourly_{kind}.php?prec_no={pr}&block_no={bl}&year=2015&month=9&day=', 'prcp_mm': d}
    return out


WORLD = {'バマコ': 61291, 'トンブクトゥ': 61223, 'ガヤ': 61099}


def world_normals():
    out = {}
    for name, stn in WORLD.items():
        url = f'https://www.data.jma.go.jp/cpd/monitor/nrmlist/NrmMonth.php?stn={stn}'
        h = re.sub(r'<script.*?</script>', '', get(url), flags=re.S)
        mon = {}
        for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', h, re.S):
            c = [re.sub(r'<[^>]+>', '', x).strip() for x in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', tr, re.S)]
            if len(c) == 3 and re.fullmatch(r'\d+', c[0]):
                mon[int(c[0])] = {'temp_c': num(c[1]), 'prcp_mm': num(c[2])}
        out[name] = {'wmo': stn, 'url': url, 'period': '1991-2020', 'months': [mon[m] for m in range(1, 13)]}
        time.sleep(1)
    return out


def niger_line(path):
    g = json.load(open(path, encoding='utf-8'))
    parts = []
    for f in g['features']:
        if f['properties'].get('name') == 'Niger':
            geo = f['geometry']
            parts += geo['coordinates'] if geo['type'] == 'MultiLineString' else [geo['coordinates']]
    return {'source': 'Natural Earth 1:50m rivers_lake_centerlines (name=Niger)', 'parts': [[[round(x, 3), round(y, 3)] for x, y in p] for p in parts]}


def station_coords():
    """DAILY の観測所の緯度・経度（気象庁 stats/etrn/select/prefecture.php の viewPoint(...)、度と分）。"""
    out = {}
    for pr in sorted({v[1] for v in DAILY.values()}):
        url = f'https://www.data.jma.go.jp/stats/etrn/select/prefecture.php?prec_no={pr}&block_no=&year=&month=&day=&view='
        for m in re.finditer(r"viewPoint\('(\w)','(\d+)','([^']+)','[^']*','(\d+)','([\d.]+)','(\d+)','([\d.]+)','([\d.\-]+)'", get(url)):
            kind, bl, nm, la, lam, lo, lom, alt = m.groups()
            for name, (k, p2, b2) in DAILY.items():
                if p2 == pr and b2 == bl:
                    out[name] = {'lat': round(int(la) + float(lam) / 60, 4), 'lon': round(int(lo) + float(lom) / 60, 4),
                                 'alt_m': float(alt), 'url': url}
        time.sleep(1)
    return out


if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == '--add-stations':
    D = json.load(open(OUT, encoding='utf-8'))
    D['stations2015'] = station_coords()
    json.dump(D, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('updated', OUT, json.dumps(D['stations2015'], ensure_ascii=False))
elif __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == '--add-r2':
    D = json.load(open(OUT, encoding='utf-8'))
    D['rivdis'].update(rivdis())
    D['world_normals'] = world_normals()
    D['niger_line'] = niger_line(sys.argv[3])
    json.dump(D, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('updated', OUT, sorted(D['rivdis']), list(D['world_normals']))
elif __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == '--add-hourly':
    # 既存の JSON に1時間降水量の地点を追加する（例: --add-hourly 宇都宮）
    D = json.load(open(OUT, encoding='utf-8'))
    D['hourly2015_09'].update(hourly(sys.argv[2:]))
    json.dump(D, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('updated', OUT, list(D['hourly2015_09']))
elif __name__ == '__main__':
    D = {'retrieved': time.strftime('%Y-%m-%d'),
         'source': {'rivdis': 'RivDIS v1.1 (Vorosmarty, C.J., B.M. Fekete and B.A. Tucker 1998, UNESCO / ORNL DAAC doi:10.3334/ORNLDAAC/199). Copy in github.com/GeoOcean/BlueMath toolkit/data/inputs/river_discharge/',
                    'jma': 'https://www.data.jma.go.jp/stats/etrn/'},
         'rivdis': rivdis(), 'normals': normals(), 'daily2015_09': daily(), 'hourly2015_09': hourly()}
    json.dump(D, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('wrote', OUT)
