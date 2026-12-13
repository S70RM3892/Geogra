"""クセグラフ判別ページ docs/kuse/ を組み立てる（build_site.py から呼ぶ）。
入力: tools/data/kuse/kuse.json（tools/build_kuse_data.py で作る）、practice/kuse/hooks.json（判別フック）、
      tools/site/kuse_app.js（描画）。外部ライブラリ・CDN は使わない。
"""
import json, os, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')

# 生産上位10か国に出てくる、このページの55か国以外の国名
OTHER = {
    'AGO': 'アンゴラ', 'BFA': 'ブルキナファソ', 'BOL': 'ボリビア', 'CAF': '中央アフリカ', 'CIV': 'コートジボワール',
    'CMR': 'カメルーン', 'COL': 'コロンビア', 'DOM': 'ドミニカ共和国', 'DZA': 'アルジェリア', 'ECU': 'エクアドル',
    'ETH': 'エチオピア', 'GHA': 'ガーナ', 'GRC': 'ギリシャ', 'GTM': 'グアテマラ', 'HND': 'ホンジュラス', 'IRN': 'イラン',
    'IRQ': 'イラク', 'KAZ': 'カザフスタン', 'KHM': 'カンボジア', 'KWT': 'クウェート', 'MAR': 'モロッコ', 'MMR': 'ミャンマー',
    'MNG': 'モンゴル', 'PAK': 'パキスタン', 'PER': 'ペルー', 'PNG': 'パプアニューギニア', 'PRT': 'ポルトガル',
    'PRY': 'パラグアイ', 'QAT': 'カタール', 'SDN': 'スーダン', 'SYR': 'シリア', 'TCD': 'チャド', 'TKM': 'トルクメニスタン',
    'TUN': 'チュニジア', 'TZA': 'タンザニア', 'UGA': 'ウガンダ', 'UKR': 'ウクライナ', 'UZB': 'ウズベキスタン',
    'BWA': 'ボツワナ', 'COD': 'コンゴ民主共和国', 'GIN': 'ギニア', 'JAM': 'ジャマイカ', 'MDG': 'マダガスカル', 'MLI': 'マリ',
    'NCL': 'ニューカレドニア（フランス領）', 'OMN': 'オマーン', 'ZMB': 'ザンビア', 'ZWE': 'ジンバブエ',
}
# 品目ごとの注意（fao.json の英語メモを日本語にしたもの）
FAO_JA = {
    'coffee': '中央アフリカが上位に入っているのは FAOSTAT の推計値による。教科書の上位国（ブラジル・ベトナム・インドネシア・コロンビア・エチオピア）とずれる点に注意。',
    'sheep': 'インドの頭数は FAOSTAT が最近大きく上方修正した（2023年1億600万頭）。総務省統計局「世界の統計」など古い資料とは順位が違う。',
    'bananas': 'プランテン（料理用バナナ）は含まない。',
    'seed_cotton': '綿花は種子付きの実綿の量。',
    'wool': '羊毛は脂付きの量。',
    'palm_oil': 'パーム油（果実ではなく油）の量。',
    'cattle': '牛は飼育頭数。',
    'pigs': '豚は飼育頭数。',
}

PAGE = """<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>クセグラフ判別 | 共テ地理</title>
<link rel="stylesheet" href="../neo.css">
<style>
body{margin:0;font:15px/1.7 system-ui,'Hiragino Sans','Yu Gothic',sans-serif}
main{max-width:1080px;margin:0 auto;padding:20px 14px 80px}
h1{font-size:30px;margin:2px 0 4px} h2{font-size:21px;margin:26px 0 10px} h2 small{font-size:13px;color:var(--muted);font-weight:400}
h3{font-size:16px;margin:22px 0 8px;color:var(--cy)} h4{margin:0 0 6px;font-size:16px} h4 span{color:var(--mg);font-family:var(--mono);margin:0 6px}
.back{font-size:14px;margin:0 0 8px} .lead{color:var(--muted);margin:4px 0 0;max-width:820px}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0}
.sub{background:rgba(6,10,19,.9);padding:8px 0;margin:6px 0 0}
.tool{display:flex;flex-wrap:wrap;gap:10px 14px;align-items:center;margin:10px 0;font-size:14px}
.tool select{padding:3px 6px}
.note{font-size:13px;color:var(--muted);margin:6px 0} .note b{color:var(--ye)}
.rules{border:1px solid var(--line);border-left:3px solid var(--mg);border-radius:10px;background:rgba(255,79,216,.05);padding:10px 16px;margin:10px 0}
.rules ul{margin:6px 0;padding-left:1.2em} .rules li{margin:3px 0} .past{font-size:13px;color:var(--muted);margin:6px 0 0}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(225px,1fr));gap:10px}
.sm{margin:0;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:6px 6px 8px}
.sm figcaption{font-size:13px;text-align:center;line-height:1.45} .st{font-size:11.5px;color:var(--muted)}
svg.ch{width:100%;height:auto;display:block} svg.big{width:100%;height:auto;display:block;background:var(--card);border:1px solid var(--line);border-radius:10px}
svg text{fill:var(--muted);font-family:system-ui,sans-serif}
.ax{font-size:9px} svg.big .ax{font-size:12px} .axl{font-size:13px;fill:var(--ink)!important}
.gr{stroke:#1d2c44;stroke-width:1} .z{stroke:#4d6385;stroke-width:1;stroke-dasharray:3 2}
.pb{fill:var(--cy);opacity:.55} .tl{fill:none;stroke:var(--mg);stroke-width:2} .td{fill:var(--mg)}
.hy{fill:rgba(255,79,216,.12);stroke:var(--mg);stroke-width:1.8} .mk{font-size:10px;fill:var(--ye)!important;font-weight:700}
.pm{fill:var(--cy);opacity:.85} .pf{fill:var(--mg);opacity:.85}
.pt circle{fill:var(--cy);stroke:var(--bg);stroke-width:1} .pt .pl{font-size:11px;fill:var(--ink)} .pt{cursor:pointer}
.pt.hi circle{fill:var(--ye)} .pt.hi .pl{fill:var(--ye);font-weight:700}
.trend{fill:none;stroke:var(--ye);stroke-width:1.6;opacity:.8} .yr{font-size:10px;fill:var(--ye)!important}
.eq{stroke:var(--mg);stroke-dasharray:5 4;opacity:.7} .tri{fill:none;stroke:#4d6385;stroke-width:1.5}
.legend{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:12.5px;color:var(--muted);margin:6px 0}
.legend i{display:inline-block;width:11px;height:11px;border-radius:2px;margin-right:4px;vertical-align:-1px}
.bars .row{display:grid;grid-template-columns:150px 1fr;gap:8px;align-items:center;margin:3px 0}
.lb{font-size:13px;text-align:right;white-space:nowrap;overflow:hidden;text-overflow:ellipsis} .lb small{color:var(--muted);margin-left:4px}
.lb a{color:var(--ink);text-decoration:none} .lb a:hover{color:var(--cy)}
.stk{display:flex;height:20px;border-radius:4px;overflow:hidden;background:#111a2b;margin:2px 0}
.stk span{display:block;height:100%;font-size:11px;line-height:20px;text-align:center;color:#06101f;font-weight:700;font-family:var(--mono)}
.qz{font-family:var(--mono);font-size:12.5px;padding:0 8px;border-color:var(--mg);color:var(--mg)} .qz.shown{color:var(--ink);border-color:var(--line)}
.tops{list-style:none;padding:0;margin:6px 0 4px;max-width:720px}
.tops li{display:grid;grid-template-columns:24px 140px 1fr 56px;gap:8px;align-items:center;font-size:14px;margin:3px 0;color:var(--muted)}
.tops li.in{color:var(--ink)} .rk{font-family:var(--mono);color:var(--muted);text-align:right}
.tops .bar{background:#111a2b;height:14px;border-radius:3px;overflow:hidden} .tops .bar span{display:block;height:100%;background:#3a4a66}
.tops li.in .bar span{background:linear-gradient(90deg,var(--cy),var(--mg))} .v{font-family:var(--mono);text-align:right}
.key{font-size:17px;color:var(--ye);margin:0 0 6px}
.hooks{padding:0;list-style:none} .hooks li{margin:6px 0;padding:8px 12px;background:var(--card);border:1px solid var(--line);border-radius:8px}
.hooks .chip{font-size:12px;padding:1px 8px;margin-right:6px}
.cgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:10px;margin:14px 0}
.panel{margin:0;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:8px}
.panel figcaption{font-size:13px;color:var(--cy);margin-bottom:4px}
table.stats{border-collapse:collapse;font-size:13px;width:100%} .stats th{text-align:left;color:var(--muted);font-weight:400;padding:3px 4px;border-bottom:1px solid var(--line)} .stats td{padding:3px 4px;border-bottom:1px solid var(--line);text-align:right}
.ranks{columns:2;font-size:14px}
.pair{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 14px;margin:12px 0}
.pgrid{display:grid;grid-template-columns:1fr 1fr;gap:12px} .pn{margin:0;font-weight:700;color:var(--cy)} .mini{margin:4px 0 0;font-size:12px;color:var(--muted)}
.sub .grp{display:flex;flex-wrap:wrap;gap:5px;align-items:center;margin:3px 0} .gl{font-size:11px;color:var(--muted);min-width:7.5em;font-family:var(--mono)}
.sub .chip{font-size:12.5px;padding:1px 9px}
.maplink{display:inline-block;margin:4px 0 8px;font-size:13px}
svg.map{width:100%;height:auto;display:block;background:var(--card);border:1px solid var(--line);border-radius:10px;margin:8px 0}
svg.map.small{margin:0;border:0;background:none}
.ocean{fill:#0b1424;stroke:#24344f} .lat{fill:none;stroke:#1d2c44;stroke-dasharray:3 3} .eqt{fill:none;stroke:#4d6385;stroke-dasharray:4 3}
.map path{stroke:#060a13;stroke-width:.5} .map .cty path:hover,.map .cty circle:hover{stroke:var(--ye);stroke-width:1.5} .dot{stroke:#060a13}
.locator{max-width:520px}
.rb .row,.fb .row{display:grid;grid-template-columns:150px 1fr 120px;gap:8px;align-items:center;margin:3px 0;font-size:13px}
.rb .bar{background:#111a2b;height:14px;border-radius:3px;overflow:hidden} .rb .bar span{display:block;height:100%;background:linear-gradient(90deg,var(--cy),var(--mg))}
.fb .two{display:flex;flex-direction:column;gap:2px} .fb .two span{display:block;height:8px;border-radius:2px} .fb .p{background:var(--ye)} .fb .c{background:var(--cy)}
.rb .v,.fb .v,.bf .v{font-family:var(--mono);text-align:right;font-size:12.5px}
.bf .row{display:grid;grid-template-columns:150px 1fr 1fr 70px;gap:0 6px;align-items:center;margin:3px 0;font-size:13px}
.bf .l{display:flex;justify-content:flex-end;background:#111a2b;height:14px} .bf .l span{background:var(--mg);height:100%} .bf .r{background:#111a2b;height:14px} .bf .r span{display:block;background:var(--cy);height:100%}
.wr{display:grid;grid-template-columns:1fr 64px;gap:8px;align-items:center}
.tgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:10px}
.tops.sm2 li{grid-template-columns:110px 1fr 44px;font-size:12.5px;margin:1px 0} .gd{font-size:12.5px;margin:2px 0}
table.wide{max-width:760px} .wide th,.wide td{white-space:nowrap} .tq td{text-align:center;font-family:var(--mono)} .tq tr:first-child th{text-align:center;color:var(--ye)}
.src{font-size:13px;color:var(--muted);margin-top:40px;border-top:1px solid var(--line)} .src li{margin:3px 0}
@media (max-width:560px){.rb .row,.fb .row{grid-template-columns:92px 1fr 84px}.bf .row{grid-template-columns:92px 1fr 1fr 52px}.gl{min-width:100%}.bars .row{grid-template-columns:92px 1fr}.tops li{grid-template-columns:20px 96px 1fr 48px}.pgrid{grid-template-columns:1fr}.ranks{columns:1}}
</style></head><body><main>
<p class="back"><a href="../#graph">← 演習トップ（グラフ）</a></p>
<p class="kicker">GEOGRA // KUSE-GRAPH DECODER</p>
<h1>クセグラフ判別</h1>
<p class="lead">共通テストで国名を伏せて出るグラフを、国ごとの「フック」（決め手）で読み解くページ。55か国を同じ目盛りで並べて比べられる。センター試験2009年度〜共通テスト2026年度の本試験・追試験で国別の統計が出た型をまとめ、「地図」タブでは指標ごとの階級区分図から国のページへ飛べる。「国名を隠す」を押すと順番が入れ替わり、国名を当てる練習になる。</p>
<div class="tabs" role="tablist">
<button role="tab" type="button" data-tab="t" data-href="t/climate">グラフの種類<span class="en">BY GRAPH</span></button>
<button role="tab" type="button" data-tab="c" data-href="c">国<span class="en">BY COUNTRY</span></button>
<button role="tab" type="button" data-tab="pairs" data-href="pairs">見分けペア<span class="en">PAIRS</span></button>
<button role="tab" type="button" data-tab="m" data-href="m/gni">地図<span class="en">MAP</span></button>
</div>
<div id="view" role="tabpanel"></div>
<section class="src"><h2>出典と注意</h2><ul>
<li>雨温図: 気象庁「世界の地点別平年値」（1991〜2020年の平年値）。ウェリントンだけは気象庁に平年値がないため、NOAA GHCN-Daily の日別値から1991〜2020年の月平均を計算した。首都に平年値がない国は近くの地点で代えた（ジャカルタ＝スカルノハッタ国際空港、カイロ＝ヘルワン、ハノイ＝タインホア、ドバイ＝アブダビ、アムステルダム＝デビルト、ローマ＝プラティカ・ディ・マーレ、パリ＝オルリー空港、カナダ＝トロント、ナイジェリア＝ミナ）。</li>
<li>人口ピラミッド・出生率・死亡率・合計特殊出生率: 国連「World Population Prospects 2024」（2023年の推計）。</li>
<li>都市人口率・1人当たりGNI・産業別就業者・輸出品目・輸出額: 世界銀行 World Development Indicators（データ更新 __WBUP__、取得 2026-12-13）。原則2025年で、別の年の値には年を付けた。</li>
<li>発電構成・一次エネルギー・化石燃料の生産: Our World in Data「energy-data」（元は Ember と Energy Institute「Statistical Review of World Energy」）。</li>
<li>農畜産物: FAOSTAT（2023年。大麦・じゃがいも・キャッサバ・なつめやしは2024年。Our World in Data 経由）。茶・天然ゴム・木材は国別の表を取れなかったので載せていない。</li>
<li>鉱産資源: 米国地質調査所（USGS）「Mineral Commodity Summaries 2026」（2025年の推定値）。</li>
<li>乳児死亡率・平均寿命・観光・森林・水資源・漁業と養殖・移民と送金・GDPの産業別構成・研究開発・特許・インターネット・女性の労働力率・ジニ係数など: 世界銀行 World Development Indicators（同上）。</li>
<li>CO2排出量: Global Carbon Budget（Our World in Data の co2-data 経由）。化石燃料の生産と消費: Energy Institute（Our World in Data 経由）。</li>
<li>宗教・貿易相手国・主な輸出品・家計に占める食料の割合: CIA「The World Factbook」（パブリックドメイン。factbook.json 経由）。</li>
<li>人口の純移動率: 国連「World Population Prospects 2024」。</li>
<li>世界地図: Natural Earth 1:110m（パブリックドメイン）を Equal Earth 図法で描いた。シンガポールは点で示した。</li>
<li>過去問の出題例: センター試験 地理B 2009〜2020年度（本試験・追試験）と共通テスト2021〜2026年度（本試験・追試験・試作問題）を、大学入試センター「試験問題評価委員会報告書」、問題冊子、予備校・個人の解説サイトで1問ずつ確かめた。一覧は research/kuse_coverage.md。</li>
<li>順位や割合は年によって変わる。ここでの数値は「傾向」として覚え、本番では選択肢どうしの大小で判断すること。</li>
</ul></section>
</main>
<script src="data.js?v=__VD__"></script>
<script src="app.js?v=__VA__"></script>
</body></html>
"""


TYPES = ['climate', 'pyramid', 'birthdeath', 'health', 'urban', 'migration', 'employ', 'industry', 'farm', 'agri', 'elec', 'prim',
         'fossil', 'fuelbal', 'mineral', 'export', 'trade', 'tourism', 'co2', 'env', 'fish', 'religion', 'living', 'rank', 'table']


def build(docs):
    d = json.load(open(os.path.join(HERE, 'data', 'kuse', 'kuse.json'), encoding='utf-8'))
    hooks = json.load(open(os.path.join(ROOT, 'practice', 'kuse', 'hooks.json'), encoding='utf-8'))
    missing = [c for c in d['order'] if c not in hooks['countries']]
    assert not missing, f'hooks.json にない国: {missing}'
    data = {k: d[k] for k in ('countries', 'order', 'pop', 'energy', 'fossil', 'wb', 'fao', 'climate', 'fb', 'co2', 'fuelbal', 'minerals', 'map')}
    data['hooks'] = hooks
    data['other_names'] = OTHER
    data['fao_ja'] = FAO_JA
    data['mainYear'] = {'export': 2025, 'elec': 2025, 'prim': 2024}
    out = os.path.join(docs, 'kuse')
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, 'data.js'), 'w', encoding='utf-8') as f:
        f.write('window.KUSE = ' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n')
    shutil.copy(os.path.join(HERE, 'site', 'kuse_app.js'), os.path.join(out, 'app.js'))
    import hashlib
    def ver(name):  # ファイルが変わるとURLも変わり、古いキャッシュを読まない
        return hashlib.sha1(open(os.path.join(out, name), 'rb').read()).hexdigest()[:10]
    page = PAGE.replace('__WBUP__', d['wb_meta'].get('lastupdated') or '')
    page = page.replace('__VD__', ver('data.js')).replace('__VA__', ver('app.js'))
    open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(page)
    missing = [t for t in TYPES if t not in hooks['types']]
    assert not missing, f'hooks.json にない種類: {missing}'
    return {'countries': len(d['order']), 'pairs': len(hooks['pairs']), 'types': list(hooks['types'])}


if __name__ == '__main__':
    print(build(os.path.join(ROOT, 'docs')))
