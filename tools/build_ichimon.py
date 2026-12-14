"""practice/ichimon/ichimon.md（一問一答）を docs/ichimon/index.html に組み立てる。
build_site.py から呼ばれる。単独でも: python3 tools/build_ichimon.py
"""
import html, json, os, re

ROOT = os.path.join(os.path.dirname(__file__), '..')
SRC = os.path.join(ROOT, 'practice', 'ichimon', 'ichimon.md')
DST = os.path.join(ROOT, 'docs', 'ichimon', 'index.html')
STORE = 'geo-ichimon-v1'
BASE_LAST = 116  # Q1〜Q116が最初の基本編
ADD_LAST = 416   # Q117〜Q416が追加編、Q417以降が追加編その2（補強つき）


def inline(text):
    """**太字** と [文字](https://...) だけを HTML にする。"""
    out, pos = [], 0
    for m in re.finditer(r'\*\*(.+?)\*\*|\[([^\]]+)\]\((https?://[^)\s]+)\)', text):
        out.append(html.escape(text[pos:m.start()]))
        if m.group(1) is not None:
            out.append('<b>' + html.escape(m.group(1)) + '</b>')
        else:
            out.append(f'<a href="{html.escape(m.group(3))}" target="_blank" rel="noopener">{html.escape(m.group(2))}</a>')
        pos = m.end()
    out.append(html.escape(text[pos:]))
    return ''.join(out)


def parse():
    title, intro, sections, sources = '', [], [], []
    cur, part = None, 'intro'
    for raw in open(SRC, encoding='utf-8').read().splitlines():
        line = raw.rstrip()
        if line.startswith('# '):
            title = line[2:].strip()
        elif line.startswith('## '):
            head = line[3:].strip()
            if head == '使い方':
                part = 'intro'
            elif head == '出典':
                part, cur = 'sources', None
            else:
                part = 'sec'
                cur = {'title': head, 'qs': [], 'notes': []}
                sections.append(cur)
        elif part == 'intro' and line.strip():
            if '「解答・解説」を開いて' in line:
                continue  # ドキュメント版の折りたたみの説明。ページでは各問に「答えを見る」がある
            intro.append(line)
        elif part == 'sources' and line.strip():
            sources.append(line)
        elif part == 'sec':
            if line.startswith('> '):
                cur['notes'].append(line[2:].strip())  # 分野の最初の要点まとめ
                continue
            m = re.match(r'^-\s+\*\*Q(\d+)\*\*\s*(.*)$', line)
            if m:
                cur['qs'].append({'n': int(m.group(1)), 'q': m.group(2), 'a': ''})
                continue
            m = re.match(r'^\s+-\s+\*\*A(\d+)\*\*\s*(.*)$', line)
            if m:
                n = int(m.group(1))
                q = next(x for x in cur['qs'] if x['n'] == n)
                q['a'] = m.group(2)
    return title, intro, sections, sources


def field_of(title):
    """'19. 地誌（アジア・アフリカ）（Q367〜Q391）' → '地誌'。'その2' も同じ分野にまとめる。"""
    t = re.sub(r'^\d+\.\s*', '', title)
    t = re.sub(r'（Q\d+〜Q\d+）$', '', t)
    return re.sub(r' その\d+$', '', t).split('（')[0].strip()


def label_of(title):
    return re.sub(r'（Q\d+〜Q\d+）$', '', title)


def lines_to_html(lines):
    out, in_ul = [], False
    for l in lines:
        if l.startswith('- '):
            if not in_ul:
                out.append('<ul>'); in_ul = True
            out.append('<li>' + inline(l[2:]) + '</li>')
        else:
            if in_ul:
                out.append('</ul>'); in_ul = False
            out.append('<p>' + inline(l) + '</p>')
    if in_ul:
        out.append('</ul>')
    return '\n'.join(out)


def note_html(s):
    if not s['notes']:
        return ''
    return f'<details class="note" open><summary>要点まとめ（先に読む）</summary>{lines_to_html(s["notes"])}</details>\n'


def build():
    title, intro, sections, sources = parse()
    allq = [q for s in sections for q in s['qs']]
    assert len(allq) == len({q['n'] for q in allq}), '問題番号が重複している'
    missing = [q['n'] for q in allq if not q['a']]
    assert not missing, f'解答がない: {missing}'

    fields = []
    for s in sections:
        s['field'] = field_of(s['title'])
        top = max(q['n'] for q in s['qs'])
        s['part'] = 'base' if top <= BASE_LAST else ('add' if top <= ADD_LAST else 'add2')
        if s['field'] not in fields:
            fields.append(s['field'])
    field_opts = ''.join(f'<option value="{html.escape(f)}">{html.escape(f)}</option>' for f in fields)
    nav = ''.join(f'<a href="#s{i + 1}">{html.escape(label_of(s["title"]))}</a>' for i, s in enumerate(sections))
    body = []
    for i, s in enumerate(sections):
        items = []
        for q in s['qs']:
            items.append(f"""<li class="q" data-n="{q['n']}">
<div class="qt"><span class="no">Q{q['n']}</span>{inline(q['q'])}</div>
<div class="ctl"><button class="show" type="button">答えを見る</button><span class="mark"><button class="ok" type="button" title="できた">○</button><button class="ng" type="button" title="できなかった">×</button></span></div>
<div class="ans" hidden><span class="no">A{q['n']}</span>{inline(q['a'])}</div>
</li>""")
        body.append(f"""<section id="s{i + 1}" data-field="{html.escape(s['field'])}" data-part="{s['part']}"><h2>{html.escape(s['title'])}</h2>
{note_html(s)}<p class="sectl"><button class="openall" type="button">この分野の答えを全部開く</button> <span class="sc"></span></p>
<ol class="qs">{''.join(items)}</ol></section>""")

    page = f"""<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<style>
:root{{color-scheme:light dark;--bg:#fff;--ink:#111;--muted:#555;--line:#ccc;--card:#f6f6f4;--bad:#c33;--good:#2a7}}
@media (prefers-color-scheme:dark){{:root{{--bg:#141414;--ink:#eee;--muted:#aaa;--line:#444;--card:#1f1f1f;--bad:#f66;--good:#5c9}}}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.7 system-ui,'Hiragino Sans','Yu Gothic',sans-serif}}
main{{max-width:820px;margin:0 auto;padding:24px 16px 80px}}
a{{color:inherit}}
h1{{font-size:26px;margin:0 0 4px}} .back{{font-size:14px;color:var(--muted)}}
.intro{{font-size:14px;color:var(--muted)}} .intro ul{{padding-left:1.2em}}
.bar{{position:sticky;top:0;z-index:2;background:var(--bg);border-bottom:1px solid var(--line);padding:8px 0;display:flex;flex-wrap:wrap;gap:8px;align-items:center;font-size:14px}}
.bar select,.bar button{{font:inherit;font-size:14px}}
.nav{{display:flex;flex-wrap:wrap;gap:4px 12px;font-size:14px;margin:12px 0}}
.nav a{{color:var(--muted)}}
h2{{font-size:20px;margin:36px 0 4px;scroll-margin-top:56px}}
.sectl{{margin:0 0 8px;font-size:14px;color:var(--muted)}}
ol.qs{{list-style:none;padding:0;margin:0;display:grid;gap:10px}}
.q{{border:1px solid var(--line);border-radius:10px;background:var(--card);padding:12px 14px}}
.q.ok{{border-left:5px solid var(--good)}} .q.ng{{border-left:5px solid var(--bad)}}
.no{{font-weight:700;margin-right:8px}}
.ctl{{display:flex;justify-content:space-between;align-items:center;margin-top:8px;gap:8px}}
.ctl button{{font:inherit;font-size:14px;padding:4px 12px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--ink);cursor:pointer}}
.mark button{{margin-left:6px;min-width:40px}}
.q.ok .mark .ok{{background:var(--good);color:#fff;border-color:var(--good)}}
.q.ng .mark .ng{{background:var(--bad);color:#fff;border-color:var(--bad)}}
.ans{{margin-top:10px;padding-top:10px;border-top:1px dashed var(--line)}}
.hide{{display:none}}
.note{{border:1px solid var(--line);border-radius:10px;padding:8px 14px;margin:0 0 12px;font-size:15px}}
.note summary{{cursor:pointer;font-weight:700}} .note ul{{padding-left:1.2em;margin:4px 0}} .note p{{margin:10px 0 2px}}
.src{{font-size:13px;color:var(--muted)}} .src ul{{padding-left:1.2em}}
</style>
<link rel="stylesheet" href="../neo.css">
<style>.bar{{background:rgba(6,10,19,.92)!important}} .q{{border-color:var(--line)}} .ctl button{{background:var(--bg2)!important}}</style></head><body><main>
<p class="back"><a href="../">← 演習の一覧へ</a></p>
<h1>{html.escape(title)}</h1>
<div class="intro">{lines_to_html(intro)}
<p>答えは「答えを見る」で開く。開いたら自分で○か×を付けておくと、このブラウザに保存され、あとで×の問題だけを解き直せる。</p></div>
<div class="bar">
<label>分野 <select id="field"><option value="">全分野</option>{field_opts}</select></label>
<label>範囲 <select id="part"><option value="">全問</option><option value="base">Q1〜Q{BASE_LAST}</option><option value="add">Q{BASE_LAST + 1}〜Q{ADD_LAST}</option><option value="add2">Q{ADD_LAST + 1}〜</option></select></label>
<label>表示 <select id="filter"><option value="all">全部</option><option value="ng">×だけ</option><option value="todo">まだ○×なし</option><option value="notok">○以外</option></select></label>
<button id="closeall" type="button">答えを全部閉じる</button>
<span id="score"></span>
<button id="reset" type="button" style="margin-left:auto">○×を消す</button>
</div>
<nav class="nav">{nav}</nav>
<p id="empty" class="intro" hidden>この条件に当てはまる問題はない。</p>
{''.join(body)}
<section class="src"><h2 id="sources">出典</h2>{lines_to_html(sources)}</section>
</main>
<script>
(() => {{
  const KEY = {json.dumps(STORE)};
  let st = {{}};
  try {{ st = JSON.parse(localStorage.getItem(KEY) || '{{}}') || {{}}; }} catch (e) {{ st = {{}}; }}
  const save = () => {{ try {{ localStorage.setItem(KEY, JSON.stringify(st)); }} catch (e) {{}} }};
  const qs = [...document.querySelectorAll('.q')];
  const setOpen = (q, open) => {{ q.querySelector('.ans').hidden = !open; q.querySelector('.show').textContent = open ? '答えを隠す' : '答えを見る'; }};
  const paint = (q) => {{ const v = st[q.dataset.n]; q.classList.toggle('ok', v === 'ok'); q.classList.toggle('ng', v === 'ng'); }};
  const filter = document.getElementById('filter');
  const fieldSel = document.getElementById('field'), partSel = document.getElementById('part');
  const apply = () => {{
    const f = filter.value, fd = fieldSel.value, pt = partSel.value;
    document.querySelectorAll('section[data-field]').forEach((s) => {{
      s.classList.toggle('out', (fd && s.dataset.field !== fd) || (pt && s.dataset.part !== pt));
    }});
    for (const q of qs) {{
      const v = st[q.dataset.n];
      const show = !q.closest('section').classList.contains('out') && (f === 'all' || (f === 'ng' && v === 'ng') || (f === 'todo' && !v) || (f === 'notok' && v !== 'ok'));
      q.classList.toggle('hide', !show);
    }}
    document.querySelectorAll('section[data-field]').forEach((s) => {{
      const list = [...s.querySelectorAll('.q')];
      const vis = list.filter((q) => !q.classList.contains('hide')).length;
      s.classList.toggle('hide', vis === 0);
      const ok = list.filter((q) => st[q.dataset.n] === 'ok').length, ng = list.filter((q) => st[q.dataset.n] === 'ng').length;
      s.querySelector('.sc').textContent = (ok || ng) ? '○' + ok + ' ×' + ng + ' / ' + list.length + '問' : list.length + '問';
    }});
    document.getElementById('empty').hidden = qs.some((q) => !q.classList.contains('hide'));
    const inq = qs.filter((q) => !q.closest('section').classList.contains('out'));
    const ok = inq.filter((q) => st[q.dataset.n] === 'ok').length, ng = inq.filter((q) => st[q.dataset.n] === 'ng').length;
    document.getElementById('score').textContent = '○' + ok + ' ×' + ng + ' 未' + (inq.length - ok - ng) + '（' + (inq.length === qs.length ? '全' : '') + inq.length + '問）';
  }};
  for (const q of qs) {{
    paint(q);
    q.querySelector('.show').addEventListener('click', () => setOpen(q, q.querySelector('.ans').hidden));
    for (const k of ['ok', 'ng']) q.querySelector('.mark .' + k).addEventListener('click', () => {{
      if (st[q.dataset.n] === k) delete st[q.dataset.n]; else st[q.dataset.n] = k;
      save(); paint(q); apply();
    }});
  }}
  document.querySelectorAll('.openall').forEach((b) => b.addEventListener('click', () => {{
    const list = [...b.closest('section').querySelectorAll('.q:not(.hide)')];
    const open = list.some((q) => q.querySelector('.ans').hidden);
    list.forEach((q) => setOpen(q, open));
    b.textContent = open ? 'この分野の答えを全部閉じる' : 'この分野の答えを全部開く';
  }}));
  document.getElementById('closeall').addEventListener('click', () => {{
    qs.forEach((q) => setOpen(q, false));
    document.querySelectorAll('.openall').forEach((b) => (b.textContent = 'この分野の答えを全部開く'));
  }});
  document.getElementById('reset').addEventListener('click', () => {{
    if (!confirm('○×の記録をすべて消す？')) return;
    st = {{}}; save(); qs.forEach(paint); apply();
  }});
  filter.addEventListener('change', apply);
  fieldSel.addEventListener('change', apply);
  partSel.addEventListener('change', apply);
  apply();
}})();
</script></body></html>"""
    os.makedirs(os.path.dirname(DST), exist_ok=True)
    open(DST, 'w', encoding='utf-8').write(page)
    return dict(title=title, n=len(allq), sections=len(sections), fields=len(fields))


if __name__ == '__main__':
    print('built ichimon', build())
