"""practice/ の演習を docs/（GitHub Pages）に組み立てる。
使い方: python3 tools/build_site.py
"""
import json, os, shutil, html

ROOT = os.path.join(os.path.dirname(__file__), '..')
DOCS = os.path.join(ROOT, 'docs')
SETS = json.load(open(os.path.join(ROOT, 'tools', 'site_sets.json'), encoding='utf-8'))
MARKED = 'https://cdn.jsdelivr.net/npm/marked@12.0.2/marked.min.js'

os.makedirs(DOCS, exist_ok=True)
shutil.copy(os.path.join(ROOT, 'tools', 'site', 'grader.js'), os.path.join(DOCS, 'grader.js'))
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

cards = []
for s in SETS:
    total = sum(s['points'])
    cards.append(f'''<li class="card" data-id="{s['id']}"><a href="{s['id']}/"><span class="tag">{html.escape(s['type'])}</span>
<span class="name">{html.escape(s['title'])}</span><span class="meta">{len(s['keys'])}マーク・{total}点・目標{s['minutes']}分</span>
<span class="best" data-best="{s['id']}"></span></a></li>''')

index = f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>共テ地理 演習</title>
<style>
:root{{color-scheme:light dark;--bg:#fff;--ink:#111;--muted:#555;--line:#ccc;--card:#f6f6f4}}
@media (prefers-color-scheme:dark){{:root{{--bg:#141414;--ink:#eee;--muted:#aaa;--line:#444;--card:#1f1f1f}}}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 system-ui,'Hiragino Sans','Yu Gothic',sans-serif}}
main{{max-width:760px;margin:0 auto;padding:24px max(16px,4vw) 60px}}
h1{{font-size:30px;margin:0 0 4px}} p.lead{{color:var(--muted);margin:0 0 24px}}
ul{{list-style:none;padding:0;display:grid;gap:10px}}
.card a{{display:grid;grid-template-columns:auto 1fr;gap:2px 12px;padding:12px 14px;border:1px solid var(--line);border-radius:10px;background:var(--card);color:inherit;text-decoration:none}}
.tag{{grid-row:span 3;align-self:start;font-size:12px;border:1px solid var(--ink);border-radius:4px;padding:1px 6px}}
.name{{font-weight:600}} .meta,.best{{font-size:13px;color:var(--muted)}}
h2{{font-size:18px;margin:28px 0 8px}} table{{border-collapse:collapse;font-size:14px;width:100%}}
td,th{{border-bottom:1px solid var(--line);padding:6px 4px;text-align:left}} .scroll{{overflow-x:auto}}
</style></head><body><main>
<h1>共テ地理 演習</h1>
<p class="lead">共通テスト「地理総合，地理探究」の演習問題。各ページの下に解答欄・タイマー・採点がある。結果はこのブラウザに保存される。</p>
<ul>{''.join(cards)}</ul>
<h2>これまでの結果（このブラウザ）</h2>
<div class="scroll"><table><thead><tr><th>日時</th><th>演習</th><th>得点</th><th>時間</th></tr></thead><tbody id="hist"></tbody></table></div>
<p class="lead" style="margin-top:24px;font-size:13px">正解のデータはページの中に含まれている。採点用なので、解き終わるまで見ないこと。地図の出典: 国土地理院（地理院タイル）、重ねるハザードマップ、Natural Earth。</p>
</main>
<script>
{{
  let arr = [];
  try {{ arr = JSON.parse(localStorage.getItem('geo-results-v1') || '[]'); }} catch (e) {{ arr = []; }}
  const best = {{}};
  for (const r of arr) {{ if (!best[r.id] || r.score > best[r.id].score) best[r.id] = r; }}
  document.querySelectorAll('[data-best]').forEach((el) => {{
    const b = best[el.dataset.best];
    el.textContent = b ? '最高 ' + b.score + '/' + b.total + '点' : '未挑戦';
  }});
  const fmt = (s) => String(Math.floor(s / 60)).padStart(2, '0') + ':' + String(s % 60).padStart(2, '0');
  const tb = document.getElementById('hist');
  for (const r of arr.slice().reverse()) {{
    const tr = document.createElement('tr');
    const d = new Date(r.date);
    [d.toLocaleString('ja-JP'), r.title, r.score + '/' + r.total, fmt(r.sec || 0)].forEach((t) => {{ const td = document.createElement('td'); td.textContent = t; tr.append(td); }});
    tb.append(tr);
  }}
  if (!arr.length) {{ const tr = document.createElement('tr'); const td = document.createElement('td'); td.colSpan = 4; td.textContent = 'まだ結果はない。演習を選んで解こう。'; tr.append(td); tb.append(tr); }}
}}
</script></body></html>'''
open(os.path.join(DOCS, 'index.html'), 'w', encoding='utf-8').write(index)
print('built', len(SETS), 'sets')
