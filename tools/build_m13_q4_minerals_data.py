"""通し演習13 第4問（鉱産資源とエネルギー資源の生産と貿易）のデータを取得して保存する。

使う統計
- USGS Minerals Yearbook（世界の国別生産量の表、xlsx）
  https://d9-wret.s3.us-west-2.amazonaws.com/assets/palladium/production/s3fs-public/media/files/<ファイル名>
  - myb1-2022-lithi-ert.xlsx  Table 4  リチウム鉱物・かん水の生産量（リチウム含有量, t）2018-2022
  - myb1-2022-bauxi-ert.xlsx  Table 11 ボーキサイトの生産量（千t）、Table 12 アルミナの生産量（千t）2018-2022
  - myb1-2022-cobal-ert.xlsx  Table 7  コバルトの鉱山生産量（コバルト含有量, t）2018-2022
  - myb1-2021-alumi-ert.xlsx  Table 13 アルミニウム（一次地金）の生産量（千t）2017-2021
  - myb1-2020-coppe-ert.xlsx  Table 20 銅の鉱山生産量、Table 22 銅の精錬生産量（銅含有量, t）2016-2020
- Our World in Data, energy-data（Energy Institute, Statistical Review of World Energy 2025 と Ember の数値を収録）
  https://raw.githubusercontent.com/owid/energy-data/master/owid-energy-data.csv
  石油・天然ガス・石炭の生産量と消費量（TWh）、発電量（TWh）、発電量に占める水力の割合（%）
- World Bank, World Development Indicators（API）
  輸出の品目構成（燃料、鉱石・金属、食料、農業原料、工業製品）、資源レント（石油・天然ガス・石炭・鉱物）、人口

出力: tools/data/m13_q4_minerals.json
環境変数 M13Q4_CACHE にダウンロードしたファイルの置き場を指定できる（既定は一時フォルダ）。
必要: openpyxl
"""
import os, io, csv, json, time, datetime, tempfile, urllib.request, warnings
import openpyxl

warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'data', 'm13_q4_minerals.json')
CACHE = os.environ.get('M13Q4_CACHE') or os.path.join(tempfile.gettempdir(), 'm13_q4_minerals')
os.makedirs(CACHE, exist_ok=True)
USGS = 'https://d9-wret.s3.us-west-2.amazonaws.com/assets/palladium/production/s3fs-public/media/files/'
OWID = 'https://raw.githubusercontent.com/owid/energy-data/master/owid-energy-data.csv'
WB = 'https://api.worldbank.org/v2'


def get(url, name=None):
    p = os.path.join(CACHE, name) if name else None
    if p and os.path.exists(p):
        return open(p, 'rb').read()
    for i in range(5):
        try:
            with urllib.request.urlopen(url, timeout=180) as r:
                b = r.read()
            if p:
                open(p, 'wb').write(b)
            return b
        except Exception:  # noqa
            if i == 4:
                raise
            time.sleep(4)


def num(v):
    """表の値を数にする。'--'（ゼロ）は0、'W'（非公表）や'NA'はNone。"""
    if isinstance(v, (int, float)):
        return float(v)
    if v is None:
        return None
    s = str(v).strip()
    if s == '--':
        return 0.0
    return None


def usgs_table(fname, sheet, cols=None):
    """世界の国別生産量の表を読み、{"国名|行名": {年: 値}} を返す。
    国名の後に「:」がある行は親の行として、その下の行（Concentrates, Total など）に国名を付ける。
    cols を与えたときは {年: 列番号}、なければ見出し行の年の列を使う。"""
    b = get(USGS + fname, fname)
    ws = openpyxl.load_workbook(io.BytesIO(b), data_only=True)[sheet]
    rows = list(ws.iter_rows(values_only=True))
    if cols is None:
        for r in rows:
            ys = {int(c): j for j, c in enumerate(r) if isinstance(c, (int, float)) and 2000 < c < 2030 or (isinstance(c, str) and c.strip().isdigit() and 2000 < int(c) < 2030)}
            if len(ys) >= 4 and r[0] and 'Country' in str(r[0]):
                cols = ys
                break
    SUBS = ['Total, primary and secondary', 'Total, primary', 'Total', 'Leaching, electrowon', 'Concentrates', 'Primary',
            'Secondary', 'Other', 'Lithium carbonate', 'Lithium chloride', 'Lithium hydroxide']
    out, country, parent = {}, None, None
    for r in rows:
        lab = r[0]
        if lab is None:
            continue
        lab = ' '.join(str(lab).split())
        vals = {y: num(r[j]) for y, j in cols.items()}
        sub = next((s for s in SUBS if lab.startswith(s)), None)
        if all(v is None for v in vals.values()):
            if lab.rstrip('e').endswith(':'):
                head = lab.rstrip('e').rstrip(':').strip()
                if sub and country:   # 「China:」の下の「Primary:」のような入れ子
                    parent = country + ', ' + head.lower()
                else:
                    country = parent = head
            continue
        if parent and sub:
            key = parent + '|' + sub
            if sub in ('Total, primary and secondary', 'Secondary', 'Total') and parent != country and parent.startswith(country + ','):
                key = country + '|' + sub   # 入れ子を抜けた後の行（China の Secondary, Total など）
        else:
            country = parent = None
            key = lab
        out[key] = vals
    return out


def usgs():
    li_cols = {2018: 4, 2019: 10, 2020: 16, 2021: 22, 2022: 28}  # リチウム含有量の列
    return {
        'lithium_t_li': usgs_table('myb1-2022-lithi-ert.xlsx', 'T4', li_cols),
        'bauxite_kt': usgs_table('myb1-2022-bauxi-ert.xlsx', 'T11'),
        'alumina_kt': usgs_table('myb1-2022-bauxi-ert.xlsx', 'T12'),
        'cobalt_mine_t': usgs_table('myb1-2022-cobal-ert.xlsx', 'T7'),
        'aluminum_kt': usgs_table('myb1-2021-alumi-ert.xlsx', 'T13'),
        'copper_mine_t': usgs_table('myb1-2020-coppe-ert.xlsx', 'T20'),
        'copper_refinery_t': usgs_table('myb1-2020-coppe-ert.xlsx', 'T22'),
    }


OWID_COLS = ['oil_production', 'oil_consumption', 'gas_production', 'gas_consumption', 'coal_production', 'coal_consumption',
             'electricity_generation', 'hydro_share_elec', 'gas_share_elec', 'coal_share_elec', 'nuclear_share_elec',
             'other_renewables_share_elec', 'population']
OWID_ISO = 'AUS IDN CAN CHN USA RUS IND JPN NOR QAT ZAF COL MYS KAZ MNG ISL BHR MOZ ARE GIN BRA'.split()


def owid():
    txt = get(OWID, 'owid-energy-data.csv').decode('utf-8')
    out = {}
    for r in csv.DictReader(io.StringIO(txt)):
        if r['iso_code'] in OWID_ISO and 1999 <= int(r['year']) <= 2024:
            out.setdefault(r['iso_code'], {})[r['year']] = {k: (float(r[k]) if r[k] else None) for k in OWID_COLS}
    return out


WB_IND = ['TX.VAL.FUEL.ZS.UN', 'TX.VAL.MMTL.ZS.UN', 'TX.VAL.FOOD.ZS.UN', 'TX.VAL.AGRI.ZS.UN', 'TX.VAL.MANF.ZS.UN',
          'TM.VAL.MMTL.ZS.UN', 'TM.VAL.FUEL.ZS.UN',
          'NY.GDP.PETR.RT.ZS', 'NY.GDP.NGAS.RT.ZS', 'NY.GDP.COAL.RT.ZS', 'NY.GDP.MINR.RT.ZS', 'NY.GDP.FRST.RT.ZS', 'NY.GDP.TOTL.RT.ZS',
          'SP.POP.TOTL', 'EG.ELC.ACCS.ZS']
WB_ISO = 'MNG KAZ PNG BOL AUS CHL PER COD CHN JPN IND ISL BHR MOZ IDN CAN ZMB COL'.split()


def wb():
    out, upd = {}, {}
    for ind in WB_IND:
        j = json.loads(get(f'{WB}/country/{";".join(WB_ISO)}/indicator/{ind}?format=json&date=2000:2024&per_page=5000'))
        upd[ind] = j[0].get('lastupdated')
        for r in j[1] or []:
            if r['value'] is not None:
                out.setdefault(r['countryiso3code'], {}).setdefault(ind, {})[r['date']] = r['value']
    return out, upd


def main():
    w, upd = wb()
    data = {
        'retrieved': datetime.date.today().isoformat(),
        'sources': {
            'usgs': 'U.S. Geological Survey, Minerals Yearbook (2020 copper, 2021 aluminum, 2022 lithium/bauxite/cobalt), world production tables',
            'owid': 'Our World in Data energy-data (Energy Institute Statistical Review of World Energy 2025; Ember) ' + OWID,
            'wb': 'World Bank, World Development Indicators (api.worldbank.org/v2), lastupdated ' + json.dumps(upd),
        },
        'usgs': usgs(), 'owid': owid(), 'wb': w,
    }
    with open(OUT, 'w') as f:
        json.dump(data, f, ensure_ascii=False)
    print('wrote', OUT, os.path.getsize(OUT) // 1024, 'KB')


if __name__ == '__main__':
    main()
