// 演習ページの解答欄・タイマー・採点（GitHub Pages 用）
// - 解答欄は画面に固定（広い画面では右側、狭い画面では下側の引き出し）。大問ごとにまとめ、大問へ飛べる。
// - 問題文中の解答番号の枠（.mark）を押すと、その番号の欄へ移る。読んでいる問の欄が自動で強調される。
// - 途中の解答と経過時間はこのブラウザに保存され、再読み込みしても続きから解ける。
// - 図を押すと拡大表示。キーボードの 1〜9 で強調中の欄にマークできる。
// - 採点後は、大問別の得点、各問の下に解説（間違えた問は開いた状態）、間違えた問への移動を出す。
(function () {
  const S = window.GEO_SET;
  if (!S) return;
  const NUM = ['①', '②', '③', '④', '⑤', '⑥', '⑦', '⑧', '⑨'];
  const KEY = 'geo-results-v1';
  const PKEY = 'geo-progress-v1-' + S.id;
  const store = {
    get(k, d) { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } },
    set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* 保存できない環境 */ } },
    del(k) { try { localStorage.removeItem(k); } catch (e) { /* なし */ } },
  };
  const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
  const fmt = (s) => { const a = Math.abs(s); return (s < 0 ? '−' : '') + String(Math.floor(a / 60)).padStart(2, '0') + ':' + String(a % 60).padStart(2, '0'); };
  const narrow = () => window.matchMedia('(max-width:1099px)').matches;

  const css = `
  .gk-sheet{position:fixed;z-index:20;background:#fff;color:#111;font-family:system-ui,sans-serif;display:flex;flex-direction:column;box-shadow:0 0 0 1px #000,0 4px 18px rgba(0,0,0,.18)}
  .gk-head{padding:8px 10px 6px;border-bottom:1px solid #ccc}
  .gk-line{display:flex;flex-wrap:wrap;align-items:center;gap:6px}
  .gk-time{display:flex;flex-direction:column;line-height:1.15;min-width:5.6em}
  .gk-timer{font-size:22px;font-variant-numeric:tabular-nums}
  .gk-left{font-size:12px;color:#555;font-variant-numeric:tabular-nums}
  .gk-left.over{color:#c33;font-weight:600}
  .gk-count{font-size:13px;color:#555}
  .gk-btn{font:inherit;font-size:14px;padding:6px 10px;border:1px solid #000;background:#fff;color:#111;border-radius:6px;cursor:pointer}
  .gk-btn:disabled{opacity:.45;cursor:default}
  .gk-btn.primary{background:#111;color:#fff}
  .gk-toggle{margin-left:auto}
  .gk-jump{display:flex;flex-wrap:wrap;gap:4px;margin-top:6px}
  .gk-jump button{font:12px system-ui,sans-serif;padding:3px 7px;border:1px solid #999;border-radius:12px;background:#fff;color:#111;cursor:pointer}
  .gk-jump button.full{background:#e8e8e8}
  .gk-body{overflow-y:auto;overscroll-behavior:contain;padding:2px 10px 10px}
  .gk-grp{font-size:13px;font-weight:600;margin:10px 0 2px;display:flex;justify-content:space-between;cursor:pointer}
  .gk-grp span{font-weight:400;color:#555}
  .gk-q{display:flex;flex-wrap:wrap;align-items:center;gap:4px;padding:3px 0;border-bottom:1px solid #eee}
  .gk-q b{width:2em;font-variant-numeric:tabular-nums;font-size:15px;cursor:pointer}
  .gk-q.cur{background:#fff6c8}
  .gk-c{min-width:36px;height:36px;border:1px solid #888;border-radius:6px;background:#fff;color:#111;font-size:17px;cursor:pointer;padding:0}
  .gk-c.on{background:#111;color:#fff;border-color:#111}
  .gk-c.ok{outline:3px solid #2a7;outline-offset:1px}
  .gk-c.ng{background:#c33;color:#fff;border-color:#c33}
  .gk-note{font-size:12px;color:#555;margin:8px 0 0}
  .mark{cursor:pointer}
  .mark.gk-done{background:#111;color:#fff}
  .mark.gk-okm{background:#2a7;color:#fff;border-color:#2a7}
  .mark.gk-ngm{background:#c33;color:#fff;border-color:#c33}
  main img,main svg{cursor:zoom-in}
  .gk-zoom{position:fixed;inset:0;z-index:40;background:rgba(0,0,0,.85);display:flex;flex-direction:column}
  .gk-zbar{display:flex;gap:6px;padding:8px;justify-content:flex-end}
  .gk-zbar .gk-btn:not(.primary){background:#fff}
  .gk-zbar .gk-btn.primary{border-color:#fff}
  .gk-zwrap{flex:1;overflow:auto;touch-action:pan-x pan-y pinch-zoom}
  .gk-zin{background:#fff;margin:0 auto}
  .gk-zin img,.gk-zin svg{width:100%!important;height:auto!important;max-width:none!important;display:block;margin:0;cursor:default}
  .gk-kai{border:2px solid #2a7;border-radius:6px;margin:14px 0;padding:0 12px;font-family:system-ui,sans-serif;font-size:14px;line-height:1.7;background:#f7fbf8}
  .gk-kai.ng{border-color:#c33;background:#fdf6f6}
  .gk-kai summary{cursor:pointer;padding:8px 0;font-weight:600}
  .gk-kai table{border-collapse:collapse;font-size:13px;margin:6px 0}.gk-kai td,.gk-kai th{border:1px solid #999;padding:2px 6px}
  .gk-result{border:2px solid #000;padding:14px;margin:40px 0;font-family:system-ui,sans-serif;background:#fff;color:#111}
  .gk-result h2{font-size:18px;margin:0 0 8px}
  .gk-result h3{font-size:15px;margin:14px 0 4px}
  .gk-score{font-size:22px;margin:10px 0}
  .gk-res{border-collapse:collapse;margin:8px 0}
  .gk-res td,.gk-res th{border:1px solid #999;padding:3px 8px;text-align:center}
  .gk-wrong{display:flex;flex-wrap:wrap;gap:6px}
  .gk-wrong button{font:14px system-ui,sans-serif;padding:4px 10px;border:1px solid #c33;color:#c33;background:#fff;border-radius:6px;cursor:pointer}
  .gk-copy{width:100%;min-height:60px;font-size:13px;box-sizing:border-box}
  .gk-result .gk-btn{margin:4px 6px 4px 0}
  .gk-full{line-height:1.7;font-size:14px}
  .gk-full table{border-collapse:collapse}.gk-full td,.gk-full th{border:1px solid #999;padding:3px 6px}
  .gk-tscroll{overflow-x:auto;max-width:100%;-webkit-overflow-scrolling:touch}
  .gk-tscroll>table{margin-left:auto;margin-right:auto}
  main img{max-width:100%;height:auto}
  .gk-flash{animation:gkf 1.2s}
  @keyframes gkf{0%{background:#fff3a0}100%{background:transparent}}
  @media (min-width:1100px){
    body{padding-right:340px}
    .gk-sheet{top:0;right:0;bottom:0;width:330px}
    .gk-body{flex:1}
    .gk-toggle{display:none}
  }
  @media (max-width:1099px){
    .gk-sheet{left:0;right:0;bottom:0;padding-bottom:env(safe-area-inset-bottom)}
    .gk-sheet:not(.open) .gk-body,.gk-sheet:not(.open) .gk-jump{display:none}
    .gk-sheet.open .gk-body{height:36vh}
    body{padding-bottom:80px}
    body.gk-open{padding-bottom:58vh}
  }`;
  document.head.append(el('style', null, css));
  // 表が画面より広いとページ全体の幅が広がるので、表は横スクロールの枠に入れる
  document.querySelectorAll('main table').forEach((t) => {
    if (t.parentElement.classList.contains('gk-tscroll')) return;
    const w = el('div', 'gk-tscroll'); t.before(w); w.append(t);
  });

  // ---- 解答番号と大問の対応 ----
  const marks = Array.from(document.querySelectorAll('main .mark')).filter((m) => /^\s*\d+\s*$/.test(m.textContent));
  const first = marks.length ? Math.min(...marks.map((m) => +m.textContent)) : 1;
  const N = S.keys.length;
  const markOf = (i) => marks.filter((m) => +m.textContent - first === i);
  const qAnchor = (i) => { const m = markOf(i)[0]; return m ? (m.closest('section') || m.parentElement) : null; };
  const daiEls = Array.from(document.querySelectorAll('main .daimon'));
  const groups = [];
  if (daiEls.length) {
    daiEls.forEach((d) => {
      const idx = marks.filter((m) => d.contains(m)).map((m) => +m.textContent - first).filter((i) => i >= 0 && i < N);
      if (!idx.length) return;
      const h = d.querySelector('h2,h1');
      const name = h ? (h.textContent.match(/第\s*\d+\s*問/) || [h.textContent.slice(0, 6)])[0].replace(/\s/g, '') : '';
      groups.push({ name, title: h ? h.textContent.trim() : name, head: h || d, idx: Array.from(new Set(idx)).sort((a, b) => a - b) });
    });
  }
  if (!groups.length) groups.push({ name: '', title: S.title, head: document.querySelector('main h1') || document.body, idx: S.keys.map((_, i) => i) });

  // ---- 途中の状態（保存して再開できる） ----
  const saved = store.get(PKEY, null);
  const chosen = saved && Array.isArray(saved.chosen) && saved.chosen.length === N ? saved.chosen.slice() : new Array(N).fill(0);
  let elapsed = saved ? saved.elapsed || 0 : 0;
  let iv = null, t0 = 0, done = false, cur = -1;
  const persist = () => { if (!done) store.set(PKEY, { chosen, elapsed, at: Date.now() }); };

  // ---- 固定の解答欄 ----
  const sheet = el('aside', 'gk-sheet'); sheet.id = 'answer'; sheet.setAttribute('aria-label', '解答欄');
  const head = el('div', 'gk-head');
  const line = el('div', 'gk-line');
  const tbox = el('div', 'gk-time');
  const timer = el('span', 'gk-timer', fmt(elapsed));
  const left = el('span', 'gk-left');
  tbox.append(timer, left);
  const tBtn = el('button', 'gk-btn', elapsed ? '再開' : '開始');
  const count = el('span', 'gk-count');
  const grade = el('button', 'gk-btn primary', '採点');
  const toggle = el('button', 'gk-btn gk-toggle', '解答欄');
  line.append(tbox, tBtn, count, grade, toggle);
  const jump = el('div', 'gk-jump');
  head.append(line, jump);
  const body = el('div', 'gk-body');
  sheet.append(head, body);

  const setOpen = (open) => {
    sheet.classList.toggle('open', open);
    document.body.classList.toggle('gk-open', open);
    toggle.textContent = open ? '閉じる' : '解答欄';
  };
  toggle.onclick = () => setOpen(!sheet.classList.contains('open'));

  const showTime = () => {
    timer.textContent = fmt(elapsed);
    const rest = S.minutes * 60 - elapsed;
    left.textContent = rest >= 0 ? '残り ' + fmt(rest) : '超過 ' + fmt(-rest);
    left.classList.toggle('over', rest < 0);
  };
  const tick = () => { elapsed = Math.floor((Date.now() - t0) / 1000); showTime(); if (elapsed % 5 === 0) persist(); };
  const start = () => {
    if (iv || done) return;
    t0 = Date.now() - elapsed * 1000;
    iv = setInterval(tick, 500);
    tBtn.textContent = '一時停止';
  };
  const pause = () => { if (!iv) return; clearInterval(iv); iv = null; tick(); persist(); tBtn.textContent = '再開'; };
  tBtn.onclick = () => (iv ? pause() : start());
  document.addEventListener('visibilitychange', () => { if (document.hidden) persist(); });
  window.addEventListener('pagehide', persist);
  showTime();

  const scrollToEl = (e) => {
    if (!e) return;
    const y = e.getBoundingClientRect().top + window.scrollY - 12;
    window.scrollTo({ top: y, behavior: 'smooth' });
    e.classList.remove('gk-flash'); void e.offsetWidth; e.classList.add('gk-flash');
  };

  const rowEls = new Array(N), btnsOf = new Array(N), grpHead = [];
  const updateCount = () => {
    count.textContent = chosen.filter(Boolean).length + '/' + N;
    groups.forEach((g, k) => {
      const n = g.idx.filter((i) => chosen[i]).length;
      grpHead[k].lastChild.textContent = n + '/' + g.idx.length;
      jump.children[k] && jump.children[k].classList.toggle('full', n === g.idx.length);
    });
  };
  const setCur = (i, scrollSheet) => {
    cur = i;
    rowEls.forEach((r, k) => r.classList.toggle('cur', k === i));
    if (scrollSheet && rowEls[i] && (!narrow() || sheet.classList.contains('open'))) {
      const r = rowEls[i], top = r.offsetTop - body.offsetTop, bh = body.clientHeight;
      if (top < body.scrollTop + 4 || top + r.offsetHeight > body.scrollTop + bh - 4) body.scrollTo({ top: Math.max(0, top - bh / 3), behavior: 'smooth' });
    }
  };
  const choose = (i, c) => {
    if (done) return;
    start();
    chosen[i] = chosen[i] === c ? 0 : c;
    btnsOf[i].forEach((x, k) => x.classList.toggle('on', chosen[i] === k + 1));
    markOf(i).forEach((m) => m.classList.toggle('gk-done', !!chosen[i]));
    updateCount(); persist();
  };

  groups.forEach((g, k) => {
    if (g.name || groups.length > 1) {
      const gh = el('div', 'gk-grp'); gh.append(el('b', null, g.name || g.title), el('span'));
      gh.title = g.title; gh.onclick = () => { scrollToEl(g.head); if (narrow()) setOpen(false); };
      body.append(gh); grpHead.push(gh);
      const jb = el('button', null, g.name.replace('第', '').replace('問', '') ? g.name : g.title);
      jb.onclick = () => { scrollToEl(g.head); setCur(g.idx[0], true); };
      jump.append(jb);
    } else {
      const gh = el('div'); gh.append(el('span')); grpHead.push(gh);
    }
    g.idx.forEach((i) => {
      const row = el('div', 'gk-q');
      const lab = el('b', null, String(first + i)); lab.title = '問題へ移る';
      lab.onclick = () => { scrollToEl(qAnchor(i)); setCur(i, false); if (narrow()) setOpen(false); };
      row.append(lab);
      const btns = [];
      for (let c = 1; c <= S.n[i]; c++) {
        const b = el('button', 'gk-c', NUM[c - 1]);
        b.setAttribute('aria-label', '解答番号' + (first + i) + 'に' + NUM[c - 1]);
        if (chosen[i] === c) b.classList.add('on');
        b.onclick = () => { choose(i, c); setCur(i, false); };
        btns.push(b); row.append(b);
      }
      rowEls[i] = row; btnsOf[i] = btns;
      body.append(row);
      if (chosen[i]) markOf(i).forEach((m) => m.classList.add('gk-done'));
    });
  });
  const tip = el('p', 'gk-note', '目標 ' + S.minutes + '分。最初にマークすると計測が始まる。問題文中の番号の枠を押すとその欄へ、欄の番号を押すと問題へ移る。図は押すと拡大できる。キーボードの1〜9で強調中の欄にマークできる。途中の解答はこのブラウザに保存される。');
  const reset = el('button', 'gk-btn', '最初から解き直す');
  reset.style.marginTop = '8px';
  reset.onclick = () => { if (confirm('解答と時間を消して、最初から解き直す？')) { store.del(PKEY); location.reload(); } };
  body.append(tip, reset);
  updateCount();

  // 問題文中の番号の枠 → 欄へ
  marks.forEach((m) => {
    const i = +m.textContent - first;
    if (i < 0 || i >= N) return;
    m.title = '解答欄へ'; m.setAttribute('role', 'button'); m.tabIndex = 0;
    const go = () => { if (narrow()) setOpen(true); setCur(i, true); };
    m.addEventListener('click', go);
    m.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(); } });
  });
  // 読んでいる問の欄を自動で強調（画面の上から4割の線を越えた最後の問）
  let raf = 0;
  const follow = () => {
    raf = 0;
    const line = window.innerHeight * 0.4;
    let best = -1;
    for (let i = 0; i < N; i++) { const a = qAnchor(i); if (a && a.getBoundingClientRect().top < line) best = i; }
    if (best >= 0 && best !== cur) setCur(best, true);
  };
  window.addEventListener('scroll', () => { if (!raf) raf = requestAnimationFrame(follow); }, { passive: true });
  // キーボード: 1〜9 で強調中の欄にマーク
  document.addEventListener('keydown', (e) => {
    if (e.ctrlKey || e.metaKey || e.altKey || cur < 0 || /INPUT|TEXTAREA/.test(document.activeElement.tagName)) return;
    const c = +e.key;
    if (c >= 1 && c <= S.n[cur]) { choose(cur, c); }
  });

  // ---- 図の拡大 ----
  const zoomOpen = (src) => {
    const ov = el('div', 'gk-zoom');
    const bar = el('div', 'gk-zbar');
    const inner = el('div', 'gk-zin');
    let scale = 1;
    const apply = () => { inner.style.width = Math.round(Math.min(window.innerWidth, 1000) * scale) + 'px'; };
    const bIn = el('button', 'gk-btn', '拡大'), bOut = el('button', 'gk-btn', '縮小'), bX = el('button', 'gk-btn primary', '閉じる');
    bIn.onclick = () => { scale = Math.min(4, scale * 1.5); apply(); };
    bOut.onclick = () => { scale = Math.max(0.5, scale / 1.5); apply(); };
    const close = () => { ov.remove(); document.removeEventListener('keydown', esc); };
    const esc = (e) => { if (e.key === 'Escape') close(); };
    bX.onclick = close;
    bar.append(bIn, bOut, bX);
    const c = src.cloneNode(true);
    c.removeAttribute('width'); c.removeAttribute('height'); c.style.cssText = '';
    // SVG内のIDが重なっても見た目が変わらないよう、そのまま複製（参照は元の定義を使う）
    inner.append(c);
    const wrap = el('div', 'gk-zwrap'); wrap.append(inner);
    ov.append(bar, wrap);
    wrap.addEventListener('click', (e) => { if (e.target === wrap) close(); });
    document.addEventListener('keydown', esc);
    document.body.append(ov); apply();
  };
  document.querySelector('main').addEventListener('click', (e) => {
    const t = e.target.closest('img, svg');
    if (!t || t.closest('.gk-kai,.gk-result')) return;
    const top = t.tagName.toLowerCase() === 'svg' ? (t.ownerSVGElement ? t.ownerSVGElement : t) : t;
    let svgRoot = top; while (svgRoot.parentElement && svgRoot.parentElement.closest('svg')) svgRoot = svgRoot.parentElement.closest('svg');
    if (svgRoot.getBoundingClientRect().width < 120) return;
    zoomOpen(svgRoot);
  });

  // ---- 採点 ----
  const result = el('section', 'gk-result'); result.hidden = true;
  const mainEl = document.querySelector('main') || document.body;
  const topNav = el('p'); const a1 = el('a', null, '← 演習の一覧へ'); a1.href = '../'; topNav.append(a1); topNav.style.fontFamily = 'system-ui,sans-serif';
  mainEl.prepend(topNav);
  mainEl.append(result);
  document.body.append(sheet);
  if (saved && chosen.some(Boolean)) {
    const n = el('p', 'gk-note', '前回の続き（' + chosen.filter(Boolean).length + '問マーク済み・' + fmt(elapsed) + '）を読み込んだ。「再開」で時間の計測が続く。');
    n.style.color = '#c33'; head.append(n);
    setTimeout(() => n.remove(), 12000);
  }

  const splitKaisetsu = (md) => {
    const out = {};
    const lines = md.split('\n');
    let curN = null, buf = [];
    const flush = () => { if (curN != null) out[curN] = (out[curN] ? out[curN] + '\n\n' : '') + buf.join('\n'); };
    for (const ln of lines) {
      if (/^#{1,2}\s/.test(ln)) {
        flush();
        const m = /^##\s.*?解答番号\s*(\d+)/.exec(ln);
        curN = m ? +m[1] : null; buf = [ln.replace(/^##\s*/, '### ')];
      } else if (curN != null) buf.push(ln);
    }
    flush();
    return out;
  };
  const md2html = (md) => (window.marked ? window.marked.parse(md) : '<pre style="white-space:pre-wrap">' + md.replace(/[&<]/g, (c) => (c === '&' ? '&amp;' : '&lt;')) + '</pre>');

  grade.onclick = () => {
    if (done) return;
    const blank = chosen.filter((c) => !c).length;
    if (blank && !confirm('空欄が' + blank + '個ある。このまま採点する？')) return;
    if (iv) { clearInterval(iv); iv = null; tick(); }
    done = true;
    store.del(PKEY);
    tBtn.textContent = '終了'; tBtn.disabled = true; grade.disabled = true;
    let score = 0;
    const total = S.points.reduce((x, y) => x + y, 0);
    const wrong = [];
    S.keys.forEach((k, i) => {
      const ok = chosen[i] === k;
      if (ok) score += S.points[i]; else wrong.push(i);
      btnsOf[i].forEach((b, j) => {
        if (j + 1 === k) b.classList.add('ok');
        if (j + 1 === chosen[i] && !ok) b.classList.add('ng');
      });
      markOf(i).forEach((m) => { m.classList.remove('gk-done'); m.classList.add(ok ? 'gk-okm' : 'gk-ngm'); });
    });
    const dai = groups.map((g) => ({ name: g.name || g.title, score: g.idx.reduce((s, i) => s + (chosen[i] === S.keys[i] ? S.points[i] : 0), 0), total: g.idx.reduce((s, i) => s + S.points[i], 0) }));
    groups.forEach((g, k) => { grpHead[k].lastChild.textContent = dai[k].score + '/' + dai[k].total + '点'; });
    count.textContent = score + '/' + total + '点';

    result.hidden = false;
    const nav = el('p'); const a0 = el('a', null, '← 演習の一覧へ'); a0.href = '../'; nav.append(a0);
    result.append(nav, el('h2', null, '採点結果（' + S.title + '）'));
    result.append(el('div', 'gk-score', score + ' / ' + total + ' 点（' + Math.round((score / total) * 100) + '%）　時間 ' + fmt(elapsed)));
    if (groups.length > 1) {
      result.append(el('h3', null, '大問別'));
      const t = el('table', 'gk-res');
      const r1 = el('tr'), r2 = el('tr');
      r1.append(el('th', null, '大問')); r2.append(el('th', null, '得点'));
      dai.forEach((d) => { r1.append(el('td', null, d.name)); const td = el('td', null, d.score + '/' + d.total); if (d.score / d.total < 0.7) td.style.color = '#c33'; r2.append(td); });
      t.append(r1, r2);
      const w = el('div'); w.style.overflowX = 'auto'; w.append(t); result.append(w);
    }
    result.append(el('h3', null, '解答と正解'));
    const tbl = el('table', 'gk-res');
    const tr1 = el('tr'), tr2 = el('tr'), tr3 = el('tr');
    [['番号', tr1], ['解答', tr2], ['正解', tr3]].forEach(([t, tr]) => tr.append(el('th', null, t)));
    S.keys.forEach((k, i) => {
      tr1.append(el('td', null, String(first + i)));
      const b = el('td', null, chosen[i] ? NUM[chosen[i] - 1] : '－'); if (chosen[i] !== k) b.style.color = '#c33'; tr2.append(b);
      tr3.append(el('td', null, NUM[k - 1]));
    });
    tbl.append(tr1, tr2, tr3);
    const wrap = el('div'); wrap.style.overflowX = 'auto'; wrap.append(tbl); result.append(wrap);
    if (wrong.length) {
      result.append(el('h3', null, '間違えた問題（押すと問題と解説へ）'));
      const wl = el('div', 'gk-wrong');
      wrong.forEach((i) => { const b = el('button', null, String(first + i)); b.onclick = () => scrollToEl(qAnchor(i)); wl.append(b); });
      result.append(wl);
    }
    const ansStr = chosen.map((c) => (c ? String(c) : '-')).join('');
    const copy = el('textarea', 'gk-copy'); copy.readOnly = true;
    copy.value = S.title + ' / 解答 ' + ansStr + ' / ' + score + '/' + total + '点 / 時間 ' + fmt(elapsed) + (groups.length > 1 ? ' / 大問別 ' + dai.map((d) => d.name + ' ' + d.score + '/' + d.total).join('、') : '');
    const cbtn = el('button', 'gk-btn', '結果をコピー（Claudeに送る用）');
    cbtn.onclick = async () => {
      try { await navigator.clipboard.writeText(copy.value); cbtn.textContent = 'コピーした'; }
      catch (e) { copy.focus(); copy.select(); cbtn.textContent = '上の欄を選択してコピーして'; }
    };
    const again = el('button', 'gk-btn', 'もう一度解く');
    again.onclick = () => location.reload();
    result.append(el('h3', null, 'Claudeに送る'), copy, cbtn, again);
    const arr = store.get(KEY, []);
    arr.push({ id: S.id, title: S.title, date: new Date().toISOString(), score, total, sec: elapsed, ans: ansStr, dai });
    store.set(KEY, arr);

    if (S.kaisetsu) {
      const full = el('details', 'gk-full'); const fs = el('summary', null, '解説を全部表示'); full.append(fs);
      result.append(full);
      fetch('kaisetsu.md').then((r) => r.text()).then((md) => {
        const parts = splitKaisetsu(md);
        S.keys.forEach((k, i) => {
          const txt = parts[first + i];
          const anchor = qAnchor(i);
          if (!txt || !anchor) return;
          const ok = chosen[i] === k;
          const d = el('details', 'gk-kai' + (ok ? '' : ' ng'));
          d.open = !ok;
          d.append(el('summary', null, '解答番号' + (first + i) + '　' + (ok ? '正解' : '不正解（あなた ' + (chosen[i] ? NUM[chosen[i] - 1] : '空欄') + '、正解 ' + NUM[k - 1] + '）') + '　解説'));
          const div = el('div'); div.innerHTML = md2html(txt); d.append(div);
          anchor.after(d);
        });
        const fd = el('div'); fd.innerHTML = md2html(md); full.append(fd);
      }).catch(() => { full.append(el('p', null, '解説を読み込めなかった。')); });
    }
    setOpen(false);
    scrollToEl(result);
  };
})();
