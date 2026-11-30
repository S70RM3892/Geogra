// 演習ページの解答欄・タイマー・採点（GitHub Pages 用）
// 解答欄は画面に固定する（広い画面では右側、狭い画面では下側の引き出し）。問題を見ながらマークできる。
// 問題文中の解答番号の枠（.mark）を押すと、その番号の欄へ移る。
(function () {
  const S = window.GEO_SET;
  if (!S) return;
  const NUM = ['①', '②', '③', '④', '⑤', '⑥', '⑦', '⑧', '⑨'];
  const KEY = 'geo-results-v1';
  const load = () => { try { return JSON.parse(localStorage.getItem(KEY) || '[]'); } catch (e) { return []; } };
  const save = (arr) => { try { localStorage.setItem(KEY, JSON.stringify(arr)); } catch (e) { /* 保存できない環境 */ } };
  const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };

  const css = `
  .gk-sheet{position:fixed;z-index:20;background:#fff;color:#111;font-family:system-ui,sans-serif;display:flex;flex-direction:column;box-shadow:0 0 0 1px #000,0 4px 18px rgba(0,0,0,.18)}
  .gk-head{display:flex;flex-wrap:wrap;align-items:center;gap:6px;padding:8px 10px;border-bottom:1px solid #ccc}
  .gk-timer{font-size:22px;font-variant-numeric:tabular-nums;min-width:3.2em}
  .gk-count{font-size:13px;color:#555}
  .gk-btn{font:inherit;font-size:14px;padding:6px 10px;border:1px solid #000;background:#fff;color:#111;border-radius:6px;cursor:pointer}
  .gk-btn.primary{background:#111;color:#fff}
  .gk-toggle{margin-left:auto}
  .gk-body{overflow-y:auto;overscroll-behavior:contain;padding:4px 10px 10px}
  .gk-q{display:flex;flex-wrap:wrap;align-items:center;gap:4px;padding:4px 0;border-bottom:1px solid #eee;scroll-margin:8px}
  .gk-q b{width:2em;font-variant-numeric:tabular-nums;font-size:15px}
  .gk-q.cur{background:#fff6c8}
  .gk-c{min-width:36px;height:36px;border:1px solid #888;border-radius:6px;background:#fff;color:#111;font-size:17px;cursor:pointer;padding:0}
  .gk-c.on{background:#111;color:#fff;border-color:#111}
  .gk-c.ok{outline:3px solid #2a7;outline-offset:1px}
  .gk-c.ng{background:#c33;color:#fff;border-color:#c33}
  .gk-note{font-size:12px;color:#555;margin:6px 0 0}
  .mark{cursor:pointer}
  .mark.gk-done{background:#111;color:#fff}
  .gk-result{border:2px solid #000;padding:14px;margin:40px 0;font-family:system-ui,sans-serif;background:#fff;color:#111}
  .gk-result h2{font-size:18px;margin:0 0 8px}
  .gk-score{font-size:22px;margin:10px 0}
  .gk-res{border-collapse:collapse;margin:8px 0}
  .gk-res td,.gk-res th{border:1px solid #999;padding:3px 8px;text-align:center}
  .gk-kaisetsu{margin-top:16px;line-height:1.7}
  .gk-kaisetsu table{border-collapse:collapse}.gk-kaisetsu td,.gk-kaisetsu th{border:1px solid #999;padding:3px 6px}
  .gk-copy{width:100%;min-height:60px;font-size:13px;box-sizing:border-box}
  .gk-result .gk-btn{margin:4px 6px 4px 0}
  @media (min-width:1100px){
    body{padding-right:330px}
    .gk-sheet{top:0;right:0;bottom:0;width:320px}
    .gk-body{flex:1}
    .gk-toggle{display:none}
  }
  @media (max-width:1099px){
    .gk-sheet{left:0;right:0;bottom:0;max-height:50vh;padding-bottom:env(safe-area-inset-bottom)}
    .gk-sheet:not(.open) .gk-body{display:none}
    .gk-sheet.open .gk-body{height:38vh}
    body{padding-bottom:70px}
    body.gk-open{padding-bottom:52vh}
  }`;
  document.head.append(el('style', null, css));

  // ---- 固定の解答欄 ----
  const sheet = el('aside', 'gk-sheet'); sheet.id = 'answer'; sheet.setAttribute('aria-label', '解答欄');
  const head = el('div', 'gk-head');
  const timer = el('span', 'gk-timer', '00:00');
  const tStart = el('button', 'gk-btn', '開始');
  const count = el('span', 'gk-count');
  const grade = el('button', 'gk-btn primary', '採点');
  const toggle = el('button', 'gk-btn gk-toggle', '解答欄を開く');
  head.append(timer, tStart, count, grade, toggle);
  const body = el('div', 'gk-body');
  sheet.append(head, body);

  const setOpen = (open) => {
    sheet.classList.toggle('open', open);
    document.body.classList.toggle('gk-open', open);
    toggle.textContent = open ? '閉じる' : '解答欄を開く';
  };
  toggle.onclick = () => setOpen(!sheet.classList.contains('open'));

  let t0 = null, iv = null, elapsed = 0, done = false;
  const fmt = (s) => String(Math.floor(s / 60)).padStart(2, '0') + ':' + String(s % 60).padStart(2, '0');
  const startTimer = () => {
    if (iv || done) return;
    t0 = Date.now() - elapsed * 1000;
    iv = setInterval(() => { elapsed = Math.floor((Date.now() - t0) / 1000); timer.textContent = fmt(elapsed); }, 500);
    tStart.textContent = '計測中'; tStart.disabled = true;
  };
  tStart.onclick = startTimer;

  // 問題文中の解答番号の枠（番号が小さい順に解答番号1〜に対応）
  const marks = Array.from(document.querySelectorAll('.mark')).filter((m) => /^\s*\d+\s*$/.test(m.textContent));
  const first = marks.length ? Math.min(...marks.map((m) => +m.textContent)) : 1;
  const markOf = (i) => marks.filter((m) => +m.textContent - first === i);

  const chosen = new Array(S.keys.length).fill(0);
  const updateCount = () => { count.textContent = chosen.filter(Boolean).length + '/' + S.keys.length; };
  const rowEls = [];
  const rows = S.keys.map((_, i) => {
    const row = el('div', 'gk-q'); rowEls.push(row);
    row.append(el('b', null, String(first + i)));
    const btns = [];
    for (let c = 1; c <= S.n[i]; c++) {
      const b = el('button', 'gk-c', NUM[c - 1]);
      b.setAttribute('aria-label', '解答番号' + (first + i) + 'に' + NUM[c - 1]);
      b.onclick = () => {
        if (done) return;
        startTimer();
        chosen[i] = chosen[i] === c ? 0 : c;
        btns.forEach((x, k) => x.classList.toggle('on', chosen[i] === k + 1));
        markOf(i).forEach((m) => m.classList.toggle('gk-done', !!chosen[i]));
        updateCount();
      };
      btns.push(b); row.append(b);
    }
    body.append(row);
    return btns;
  });
  body.append(el('p', 'gk-note', '目標 ' + S.minutes + '分。最初にマークすると時間の計測が始まる。問題文中の番号の枠を押すと、その欄へ移る。空欄のまま採点してもよい。'));
  updateCount();

  const focusRow = (i) => {
    rowEls.forEach((r, k) => r.classList.toggle('cur', k === i));
    if (window.matchMedia('(max-width:1099px)').matches) setOpen(true);
    rowEls[i].scrollIntoView({ block: 'nearest' });
  };
  marks.forEach((m) => {
    const i = +m.textContent - first;
    if (i < 0 || i >= S.keys.length) return;
    m.title = '解答欄へ'; m.setAttribute('role', 'button'); m.tabIndex = 0;
    m.addEventListener('click', () => focusRow(i));
    m.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); focusRow(i); } });
  });

  // ---- 採点結果（ページの最後に出す） ----
  const result = el('section', 'gk-result'); result.hidden = true;
  const nav = el('p'); const a0 = el('a', null, '← 演習の一覧へ'); a0.href = '../'; nav.append(a0);
  (document.querySelector('main') || document.body).append(result);
  document.body.append(sheet);
  const topNav = el('p'); const a1 = el('a', null, '← 演習の一覧へ'); a1.href = '../'; topNav.append(a1);
  (document.querySelector('main') || document.body).prepend(topNav);

  grade.onclick = () => {
    if (done) return;
    const blank = chosen.filter((c) => !c).length;
    if (blank && !confirm('空欄が' + blank + '個ある。このまま採点する？')) return;
    if (iv) { clearInterval(iv); iv = null; }
    done = true;
    tStart.textContent = '終了'; tStart.disabled = true; grade.disabled = true;
    let score = 0;
    const total = S.points.reduce((x, y) => x + y, 0);
    S.keys.forEach((k, i) => {
      const ok = chosen[i] === k;
      if (ok) score += S.points[i];
      rows[i].forEach((b, j) => {
        if (j + 1 === k) b.classList.add('ok');
        if (j + 1 === chosen[i] && !ok) b.classList.add('ng');
      });
    });
    count.textContent = score + '/' + total + '点';
    result.hidden = false;
    result.append(nav, el('h2', null, '採点結果（' + S.title + '）'));
    const sc = el('div', 'gk-score', score + ' / ' + total + ' 点（' + Math.round((score / total) * 100) + '%）　時間 ' + fmt(elapsed));
    const tbl = el('table', 'gk-res');
    const tr1 = el('tr'), tr2 = el('tr'), tr3 = el('tr');
    [['番号', tr1], ['解答', tr2], ['正解', tr3]].forEach(([t, tr]) => tr.append(el('th', null, t)));
    S.keys.forEach((k, i) => {
      tr1.append(el('td', null, String(first + i)));
      const b = el('td', null, chosen[i] ? NUM[chosen[i] - 1] : '－'); if (chosen[i] !== k) b.style.color = '#c33'; tr2.append(b);
      tr3.append(el('td', null, NUM[k - 1]));
    });
    tbl.append(tr1, tr2, tr3);
    const wrap = el('div'); wrap.style.overflowX = 'auto'; wrap.append(tbl);
    const ansStr = chosen.map((c) => (c ? String(c) : '-')).join('');
    const copy = el('textarea', 'gk-copy'); copy.readOnly = true;
    copy.value = S.title + ' / 解答 ' + ansStr + ' / ' + score + '/' + total + '点 / 時間 ' + fmt(elapsed);
    const cbtn = el('button', 'gk-btn', '結果をコピー（Claudeに送る用）');
    cbtn.onclick = async () => {
      try { await navigator.clipboard.writeText(copy.value); cbtn.textContent = 'コピーした'; }
      catch (e) { copy.focus(); copy.select(); cbtn.textContent = '上の欄を選択してコピーして'; }
    };
    const again = el('button', 'gk-btn', 'もう一度解く');
    again.onclick = () => location.reload();
    result.append(sc, wrap, copy, cbtn, again);
    const arr = load(); arr.push({ id: S.id, title: S.title, date: new Date().toISOString(), score, total, sec: elapsed, ans: ansStr }); save(arr);
    if (S.kaisetsu) {
      const k = el('div', 'gk-kaisetsu', '解説を読み込み中…');
      result.append(k);
      fetch('kaisetsu.md').then((r) => r.text()).then((md) => {
        if (window.marked) { k.innerHTML = window.marked.parse(md); }
        else { const pre = el('pre', null, md); pre.style.whiteSpace = 'pre-wrap'; k.replaceChildren(pre); }
      }).catch(() => { k.textContent = '解説を読み込めなかった。'; });
    }
    setOpen(false);
    result.scrollIntoView({ behavior: 'smooth' });
  };
})();
