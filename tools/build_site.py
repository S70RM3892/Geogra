"""practice/ の演習を docs/（GitHub Pages）に組み立てる。
使い方: python3 tools/build_site.py
"""
import json, os, shutil, html, sys

sys.path.insert(0, os.path.dirname(__file__))
import build_ichimon
import build_kuse

ROOT = os.path.join(os.path.dirname(__file__), '..')
DOCS = os.path.join(ROOT, 'docs')
SETS = json.load(open(os.path.join(ROOT, 'tools', 'site_sets.json'), encoding='utf-8'))
MARKED = 'https://cdn.jsdelivr.net/npm/marked@12.0.2/marked.min.js'

os.makedirs(DOCS, exist_ok=True)
shutil.copy(os.path.join(ROOT, 'tools', 'site', 'grader.js'), os.path.join(DOCS, 'grader.js'))
shutil.copy(os.path.join(ROOT, 'tools', 'site', 'neo.css'), os.path.join(DOCS, 'neo.css'))
open(os.path.join(DOCS, '.nojekyll'), 'w').close()

for s in SETS:
    src = os.path.join(ROOT, 'practice', s['dir'])
    dst = os.path.join(DOCS, s['id'])
    os.makedirs(dst, exist_ok=True)
    page = open(os.path.join(src, 'index.html'), encoding='utf-8').read()
    kaisetsu = os.path.exists(os.path.join(src, 'kaisetsu.md'))
    if kaisetsu:
        shutil.copy(os.path.join(src, 'kaisetsu.md'), os.path.join(dst, 'kaisetsu.md'))
    data = dict(id=s['id'], title=s['title'], minutes=s['minutes'], keys=s['keys'], points=s['points'], n=s['n'], kaisetsu=kaisetsu)
    inject = (f'<script src="{MARKED}"></script>\n'
              f'<script>window.GEO_SET = {json.dumps(data, ensure_ascii=False)};</script>\n'
              '<script src="../grader.js"></script>\n')
    page = page.replace('</body>', inject + '</body>')
    open(os.path.join(dst, 'index.html'), 'w', encoding='utf-8').write(page)

ichi = build_ichimon.build()
kuse = build_kuse.build(DOCS)

def card(s):
    total = sum(s['points'])
    return f"""<li class="card" data-id="{s['id']}"><a href="{s['id']}/"><span class="tag">{html.escape(s['type'])}</span>
<span class="name">{html.escape(s['title'])}</span><span class="meta">{len(s['keys'])}マーク・{total}点・目標{s['minutes']}分</span>
<span class="best" data-best="{s['id']}">未挑戦</span><span class="prog" data-prog="{s['id']}"></span></a></li>"""


cards_full = [card(s) for s in SETS if s['type'] == '通し']
cards_part = [f"""<li class="card" data-id="ichimon"><a href="ichimon/"><span class="tag">一問一答</span>
<span class="name">{html.escape(ichi['title'])}</span><span class="meta">{ichi['n']}問・{ichi['fields']}分野・答えはタップで表示</span>
<span class="best" id="ichimon-stat">未チェック</span></a></li>"""] + [card(s) for s in SETS if s['type'] != '通し']
GRAPH_TYPES = [('climate', '雨温図・ハイサーグラフ'), ('pyramid', '人口ピラミッド'), ('birthdeath', '出生率・死亡率'), ('employ', '産業別就業（三角グラフ）'),
               ('urban', '都市人口率×所得'), ('export', '輸出品目'), ('elec', '発電構成'), ('prim', '一次エネルギー'), ('agri', '農畜産物の上位国'), ('fossil', '化石燃料の上位国')]
graph_links = ' '.join(f'<a class="chip" href="kuse/#t/{k}">{v}</a>' for k, v in GRAPH_TYPES)

index = f"""<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>共テ地理 演習</title>
<link rel="stylesheet" href="neo.css">
<style>
body{{margin:0;font:16px/1.6 system-ui,'Hiragino Sans','Yu Gothic',sans-serif}}
main{{max-width:880px;margin:0 auto;padding:24px 16px 60px}}
h1{{font-size:34px;margin:2px 0 4px}} p.lead{{color:var(--muted);margin:0 0 4px}}
ul.cards{{list-style:none;padding:0;display:grid;gap:10px;grid-template-columns:repeat(auto-fill,minmax(260px,1fr))}}
.card a{{display:flex;flex-direction:column;gap:2px;padding:14px;color:inherit;text-decoration:none;height:100%;box-sizing:border-box}}
.tag{{align-self:flex-start;font-size:12px;border:1px solid;border-radius:4px;padding:0 6px}}
.name{{font-weight:600;font-size:18px}} .meta,.best,.prog{{font-size:13px;color:var(--muted)}}
.best{{color:var(--good)}} .prog{{color:var(--bad)}}
h2{{font-size:18px;margin:32px 0 8px}} table{{border-collapse:collapse;font-size:14px;width:100%}}
td,th{{border-bottom:1px solid var(--line);padding:6px 4px;text-align:left;white-space:nowrap}} .scroll{{overflow-x:auto}}
td.low{{color:var(--bad)}}
.how{{font-size:14px;color:var(--muted);padding-left:1.2em}} .how li{{margin:2px 0}}
.small{{font-size:13px;color:var(--muted)}} .desc{{color:var(--muted);font-size:14px;margin:10px 0}}
.chips{{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0}}
.hero a{{display:block;padding:20px;border:1px solid var(--cy);border-radius:14px;text-decoration:none;color:var(--ink);background:linear-gradient(135deg,rgba(62,240,255,.12),rgba(255,79,216,.10));box-shadow:var(--glow)}}
.hero .name{{font-size:22px}}
</style></head><body><main>
<p class="kicker">GEOGRA // 共テ地理 TRAINING SYSTEM</p>
<h1>共テ地理 演習</h1>
<p class="lead">共通テスト「地理総合，地理探究」の演習。タブで「通し演習」「問題演習」「グラフ」を切り替える。</p>
<div class="tabs" role="tablist">
<button role="tab" type="button" id="tab-full" aria-controls="full" data-hash="full">通し演習<span class="en">FULL TEST</span></button>
<button role="tab" type="button" id="tab-part" aria-controls="part" data-hash="part">問題演習<span class="en">DRILL</span></button>
<button role="tab" type="button" id="tab-graph" aria-controls="graph" data-hash="graph">グラフ<span class="en">GRAPH</span></button>
</div>
<section id="full" role="tabpanel" aria-labelledby="tab-full">
<p class="desc">60分・100点の通し演習。本試と比べる独立の判定で、本番並の問題が7割以上と認められたもの。</p>
<ul class="cards">{''.join(cards_full)}</ul>
<h2>使い方</h2>
<ul class="how" style="display:block;list-style:disc">
<li>解答欄は画面の右（スマホでは下の「解答欄」）に固定されている。問題を見ながらマークする。</li>
<li>問題文中の解答番号の枠を押すとその欄へ、欄の番号を押すと問題へ移る。図は押すと拡大できる。</li>
<li>途中の解答と時間はこのブラウザに保存される。閉じても続きから解ける。</li>
<li>採点すると、大問別の得点と、各問の下に解説が出る（間違えた問は開いた状態）。「結果をコピー」の中身をClaudeに送れば分析できる。</li>
</ul>
<h2>大問別の平均（このブラウザ・大問の演習も含む）</h2>
<div class="scroll"><table id="avg"></table></div>
<h2>これまでの結果（このブラウザ・大問の演習も含む）</h2>
<div class="scroll"><table><thead><tr><th>日時</th><th>演習</th><th>得点</th><th>時間</th><th>大問別</th></tr></thead><tbody id="hist"></tbody></table></div>
</section>
<section id="part" role="tabpanel" aria-labelledby="tab-part" hidden>
<p class="desc">短い時間でできる演習。「一問一答」は頻出知識の確認用で、自分で○×を付けて×だけ解き直せる。「大問」は大問1つ分の演習（演習14）で、独立の判定はまだ受けていない。結果は「通し演習」タブの表にまとめて出る。</p>
<ul class="cards">{''.join(cards_part)}</ul>
</section>
<section id="graph" role="tabpanel" aria-labelledby="tab-graph" hidden>
<p class="desc">共通テストで国名を伏せて出るグラフ（クセグラフ）を、国ごとの決め手で読み解く。{kuse['countries']}か国を同じ目盛りで並べ、国名を隠して当てる練習もできる。</p>
<div class="hero"><a href="kuse/"><span class="tag">グラフ</span><br><span class="name">クセグラフ判別</span><br><span class="meta">{kuse['countries']}か国・{len(kuse['types'])}種類のグラフ・見分けペア{kuse['pairs']}組</span></a></div>
<h2>グラフの種類から開く</h2><div class="chips">{graph_links}</div>
<h2>国から開く</h2><div class="chips"><a class="chip" href="kuse/#c">国の一覧</a><a class="chip" href="kuse/#pairs">見分けペア</a></div>
</section>
<p class="small" style="margin-top:24px">正解のデータはページの中に含まれている。採点用なので、解き終わるまで見ないこと。地図の出典: 国土地理院（地理院タイル）、重ねるハザードマップ、Natural Earth。統計: World Bank、e-Stat ほか（各問の解説に記載）。</p>
</main>
<script>
{{
  const tabs = [...document.querySelectorAll('[role=tab]')];
  const show = (id) => {{
    if (!tabs.some((t) => t.dataset.hash === id)) id = 'full';
    tabs.forEach((t) => {{ const on = t.dataset.hash === id; t.setAttribute('aria-selected', String(on)); document.getElementById(t.dataset.hash).hidden = !on; }});
  }};
  tabs.forEach((t) => t.addEventListener('click', () => {{ history.replaceState(null, '', '#' + t.dataset.hash); show(t.dataset.hash); }}));
  window.addEventListener('hashchange', () => show(location.hash.slice(1)));
  show(location.hash.slice(1));
}}
{{
  const get = (k, d) => {{ try {{ const v = localStorage.getItem(k); return v ? JSON.parse(v) : d; }} catch (e) {{ return d; }} }};
  const arr = get('geo-results-v1', []);
  const fmt = (s) => String(Math.floor(s / 60)).padStart(2, '0') + ':' + String(s % 60).padStart(2, '0');
  const by = {{}};
  for (const r of arr) (by[r.id] = by[r.id] || []).push(r);
  document.querySelectorAll('[data-best]').forEach((el) => {{
    const rs = by[el.dataset.best];
    if (!rs) return;
    const best = rs.reduce((a, b) => (b.score > a.score ? b : a));
    const last = rs[rs.length - 1];
    el.textContent = '最高 ' + best.score + '点・前回 ' + last.score + '点・' + rs.length + '回';
  }});
  {{
    const ic = get('geo-ichimon-v1', {{}}), vs = Object.values(ic);
    const ok = vs.filter((v) => v === 'ok').length, ng = vs.filter((v) => v === 'ng').length;
    if (ok || ng) document.getElementById('ichimon-stat').textContent = '○' + ok + '・×' + ng + '（{ichi['n']}問中）';
  }}
  document.querySelectorAll('[data-prog]').forEach((el) => {{
    const p = get('geo-progress-v1-' + el.dataset.prog, null);
    if (p && p.chosen && p.chosen.some(Boolean)) el.textContent = '途中：' + p.chosen.filter(Boolean).length + '問マーク済み・' + fmt(p.elapsed || 0);
  }});
  // 大問別の平均（得点率）
  const agg = {{}};
  for (const r of arr) for (const d of (r.dai || [])) {{ const a = (agg[d.name] = agg[d.name] || {{ s: 0, t: 0, n: 0 }}); a.s += d.score; a.t += d.total; a.n += 1; }}
  const names = Object.keys(agg).sort();
  const avg = document.getElementById('avg');
  if (names.length) {{
    const h = document.createElement('tr'), v = document.createElement('tr');
    h.innerHTML = '<th>大問</th>'; v.innerHTML = '<th>得点率</th>';
    for (const n of names) {{
      const a = agg[n], pct = Math.round((a.s / a.t) * 100);
      const th = document.createElement('td'); th.textContent = n; h.append(th);
      const td = document.createElement('td'); td.textContent = pct + '%（' + a.n + '回）'; if (pct < 70) td.className = 'low'; v.append(td);
    }}
    avg.append(h, v);
  }} else {{ avg.innerHTML = '<tr><td>まだ結果はない。</td></tr>'; }}
  const tb = document.getElementById('hist');
  for (const r of arr.slice().reverse()) {{
    const tr = document.createElement('tr');
    const d = new Date(r.date);
    [d.toLocaleString('ja-JP'), r.title, r.score + '/' + r.total, fmt(r.sec || 0), (r.dai || []).map((x) => x.score + '/' + x.total).join(' ')].forEach((t) => {{ const td = document.createElement('td'); td.textContent = t; tr.append(td); }});
    tb.append(tr);
  }}
  if (!arr.length) {{ const tr = document.createElement('tr'); const td = document.createElement('td'); td.colSpan = 5; td.textContent = 'まだ結果はない。演習を選んで解こう。'; tr.append(td); tb.append(tr); }}
}}
</script></body></html>"""
open(os.path.join(DOCS, 'index.html'), 'w', encoding='utf-8').write(index)
print('built', len(SETS), 'sets', 'kuse', kuse)
