"""演習14 第6問（アメリカ合衆国）の地図の境界と統計の値を保存する。
- 境界: Natural Earth 50m（admin_1 の州、admin_0 の国、湖）を GitHub raw から取得し、北緯23〜51度・西経127〜65度の範囲だけを座標0.01度に丸めて保存。
    https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_1_states_provinces.geojson
    https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_0_countries.geojson
    https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_lakes.geojson
- 統計: ウェブで確かめた公表値を手で写し、出典を残す（取得日 2026-12-11）。
出力: tools/data/m14_q6_usa_geo.json、tools/data/m14_q6_usa_facts.json
"""
import os, io, json, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
RAW = 'https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/'
TMP = '/tmp/m14_q6_usa'
os.makedirs(TMP, exist_ok=True)
BOX = (-127.0, 23.0, -65.0, 51.0)


def get(name):
    p = os.path.join(TMP, name)
    if not os.path.exists(p):
        open(p, 'wb').write(urllib.request.urlopen(RAW + name, timeout=120).read())
    return json.load(open(p))


def rings(geom):
    if geom['type'] == 'Polygon':
        return geom['coordinates']
    return [r for poly in geom['coordinates'] for r in poly]


def keep(r):
    xs = [p[0] for p in r]; ys = [p[1] for p in r]
    return not (max(xs) < BOX[0] or min(xs) > BOX[2] or max(ys) < BOX[1] or min(ys) > BOX[3])


def rnd(r):
    out = []
    for x, y in r:
        q = [round(x, 2), round(y, 2)]
        if not out or out[-1] != q:
            out.append(q)
    return out


st = get('ne_50m_admin_1_states_provinces.geojson')
states = {}
for f in st['features']:
    p = f['properties']
    if p.get('adm0_a3') != 'USA' or p['postal'] in ('AK', 'HI'):
        continue
    states[p['postal']] = {'name': p['name'], 'rings': [rnd(r) for r in rings(f['geometry']) if keep(r)]}
co = get('ne_50m_admin_0_countries.geojson')
countries = {}
for f in co['features']:
    a3 = f['properties']['ADM0_A3']
    if a3 in ('CAN', 'MEX', 'USA', 'CUB', 'BHS', 'GTM', 'BLZ'):
        rr = [rnd(r) for r in rings(f['geometry']) if keep(r)]
        if rr:
            countries[a3] = rr
lk = get('ne_50m_lakes.geojson')
lakes = []
for f in lk['features']:
    for r in rings(f['geometry']):
        if keep(r) and len(r) > 8:
            lakes.append({'name': f['properties'].get('name'), 'ring': rnd(r)})
json.dump({'source': [RAW + n for n in ('ne_50m_admin_1_states_provinces.geojson', 'ne_50m_admin_0_countries.geojson', 'ne_50m_lakes.geojson')],
           'retrieved': '2026-12-11', 'box': BOX, 'states': states, 'countries': countries, 'lakes': lakes},
          open(os.path.join(HERE, 'data', 'm14_q6_usa_geo.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(states), list(countries), len(lakes))

# ---- 統計（ウェブで確かめた値）
POP = {  # 州: (2020年4月1日の推計の基準人口, 2025年7月1日の推計人口)
}
pop_lines = '''Alabama|5025437|5193088
Alaska|733383|737270
Arizona|7158104|7623818
Arkansas|3011530|3114791
California|39555703|39355309
Colorado|5775326|6012561
Connecticut|3607750|3688496
Delaware|989950|1059952
District of Columbia|689544|693645
Florida|21538207|23462518
Georgia|10713861|11302748
Hawaii|1455267|1432820
Idaho|1839123|2029733
Illinois|12821741|12719141
Indiana|6786605|6973333
Iowa|3190582|3238387
Kansas|2937986|2977220
Kentucky|4506287|4606864
Louisiana|4657894|4618189
Maine|1363218|1414874
Maryland|6181640|6265347
Massachusetts|7033112|7154084
Michigan|10079362|10127884
Minnesota|5706733|5830405
Mississippi|2961264|2954160
Missouri|6154913|6270541
Montana|1084221|1144694
Nebraska|1961980|2018006
Nevada|3105593|3282188
New Hampshire|1377573|1415342
New Jersey|9289024|9548215
New Mexico|2117492|2125498
New York|20203696|20002427
North Carolina|10441392|11197968
North Dakota|779136|799358
Ohio|11799445|11900510
Oklahoma|3959354|4123288
Oregon|4237282|4273586
Pennsylvania|13002753|13059432
Rhode Island|1097357|1114521
South Carolina|5118250|5570274
South Dakota|886656|935094
Tennessee|6912319|7315076
Texas|29149498|31709821
Utah|3271601|3538904
Vermont|643077|644663
Virginia|8631419|8880107
Washington|7707519|8001020
West Virginia|1793759|1766147
Wisconsin|5894323|5972787
Wyoming|576872|588753'''
for l in pop_lines.splitlines():
    n, a, b = l.split('|')
    POP[n] = {'base2020': int(a), 'jul2025': int(b), 'pct': round((int(b) - int(a)) / int(a) * 100, 2)}
assert sum(v['jul2025'] for v in POP.values()) == 341784857
AG = {  # 2022年農業センサス（USDA NASS）
    'Iowa': {'farms': 86911, 'land_acres': 29978165, 'avg_acres': 345, 'harvested_acres': 23520694, 'irrigated_acres': 259687,
             'sales_k': 43935488, 'crops_k': 23564782, 'livestock_k': 20370706, 'corn_grain_acres': 12637070, 'soy_acres': 9497898,
             'cattle': 3517805, 'hogs': 23808603},
    'Nebraska': {'farms': 44479, 'land_acres': 43975693, 'avg_acres': 989, 'harvested_acres': 18003280, 'irrigated_acres': 7965938,
                 'sales_k': 29413398, 'crops_k': 14007970, 'livestock_k': 15405428, 'corn_grain_acres': 8648207, 'soy_acres': 5393039,
                 'wheat_acres': 840937, 'cattle': 6390191, 'hogs': 3606923},
    'Kansas': {'farms': 55734, 'land_acres': 44794702, 'avg_acres': 804, 'harvested_acres': 20314273, 'irrigated_acres': 2344782,
               'sales_k': 23985145, 'crops_k': 8416015, 'livestock_k': 15569130, 'corn_grain_acres': 4658341, 'soy_acres': 4570912,
               'wheat_acres': 6630355, 'sorghum_acres': 2563880, 'cattle': 6126402, 'hogs': 1907011},
}
for v in AG.values():
    v['avg_ha'] = round(v['avg_acres'] * 0.404686)
    v['livestock_pct'] = round(v['livestock_k'] / v['sales_k'] * 100, 1)
    v['irrigated_pct_of_harvested'] = round(v['irrigated_acres'] / v['harvested_acres'] * 100, 1)
    v['corn_pct_of_harvested'] = round(v['corn_grain_acres'] / v['harvested_acres'] * 100, 1)
facts = {
    'retrieved': '2026-12-11',
    'population': {'source': 'U.S. Census Bureau, Population Division, NST-EST2025-CHG（Vintage 2025、2026年1月公表）。州の2020年4月1日の推計の基準人口と2025年7月1日の推計人口。'
                             'files.hawaii.gov/dbedt/census/popestimate/2025/state-pop/NST-EST2025-CHG.pdf（ハワイ州政府が再掲した Census Bureau の表）を WebFetch で読んだ値。'
                             '51行（50州＋DC）について 基準人口＋増加数＝2025年人口 がすべて一致し、合計が全米 341,784,857 と一致することを確かめた。',
                   'us_base2020': 331516113, 'us_jul2025': 341784857, 'states': POP},
    'agriculture': {'source': 'USDA NASS, 2022 Census of Agriculture, Volume 1 Chapter 1 State Level, Table 1 Historical Highlights（農場数・面積・収穫面積・灌漑地・販売額）と State Profile（作物別の面積、家畜の頭数）。'
                              'https://www.nass.usda.gov/Publications/AgCensus/2022/Full_Report/Volume_1,_Chapter_1_State_Level/{Iowa/st19,Nebraska/st31,Kansas/st20}_1_001_001.pdf、'
                              'https://nass.usda.gov/Publications/AgCensus/2022/Online_Resources/County_Profiles/{Iowa/cp99019,Nebraska/cp99031,Kansas/cp99020}.pdf',
                    'states': AG},
}
json.dump(facts, open(os.path.join(HERE, 'data', 'm14_q6_usa_facts.json'), 'w'), ensure_ascii=False, indent=1)
for k, v in AG.items():
    print(k, v['avg_ha'], v['livestock_pct'], v['irrigated_pct_of_harvested'], v['corn_pct_of_harvested'])
