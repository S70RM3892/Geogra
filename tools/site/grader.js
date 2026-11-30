// 演習ページの解答欄・タイマー・採点（GitHub Pages 用）
(function () {
  const S = window.GEO_SET;
  if (!S) return;
  const NUM = ['①', '②', '③', '④', '⑤', '⑥', '⑦', '⑧'];
  const KEY = 'geo-results-v1';
  const load = () => { try { return JSON.parse(localStorage.getItem(KEY) || '[]'); } catch (e) { return []; } };
  const save = (arr) => { try { localStorage.setItem(KEY, JSON.stringify(arr)); } catch (e) { /* 保存できない環境 */ } };
  const css = `
  .gk-panel{border:2px solid #000;padding:14px;margin:40px 0 80px;font-family:system-ui,sans-serif;background:#fff;color:#111}
  .gk-panel h2{font-size:18px;margin:0 0 8px}
  .gk-timer{font-size:28px;font-variant-numeric:tabular-nums;margin:6px 0}
  .gk-btn{font:inherit;padding:8px 14px;border:1px solid #000;background:#fff;color:#111;border-radius:6px;cursor:pointer;margin:4px 6px 4px 0}
  .gk-btn.primary{background:#111;color:#fff}
  .gk-q{display:flex;flex-wrap:wrap;align-items:center;gap:6px;padding:6px 0;border-bottom:1px solid #ddd}
  .gk-q b{width:2.4em;font-variant-numeric:tabular-nums}
  .gk-c{min-width:42px;height:42px;border:1px solid #888;border-radius:6px;background:#fff;color:#111;font-size:18px;cursor:pointer}
  .gk-c.on{background:#111;color:#fff;border-color:#111}
  .gk-c.ok{outline:3px solid #2a7;outline-offset:1px}
  .gk-c.ng{background:#c33;color:#fff;border-color:#c33}
  .gk-score{font-size:22px;margin:10px 0}
  .gk-res{border-collapse:collapse;margin:8px 0}
  .gk-res td,.gk-res th{border:1px solid #999;padding:3px 8px;text-align:center}
  .gk-fab{position:fixed;right:max(12px,env(safe-area-inset-right));bottom:max(12px,env(safe-area-inset-bottom));background:#111;color:#fff;border:0;border-radius:24px;padding:10px 16px;font:15px system-ui,sans-serif;z-index:9}
  .gk-kaisetsu{margin-top:16px;line-height:1.7}
  .gk-kaisetsu table{border-collapse:collapse}.gk-kaisetsu td,.gk-kaisetsu th{border:1px solid #999;padding:3px 6px}
  .gk-copy{width:100%;min-height:60px;font-size:13px;box-sizing:border-box}`;
  const st = document.createElement('style'); st.textContent = css; document.head.append(st);

  const panel = document.createElement('section'); panel.className = 'gk-panel'; panel.id = 'answer';
  const nav = document.createElement('p'); const a0 = document.createElement('a'); a0.href = '../'; a0.textContent = '← 演習の一覧へ'; nav.append(a0);
  const h = document.createElement('h2'); h.textContent = '解答欄（' + S.title + '）';
  const timer = document.createElement('div'); timer.className = 'gk-timer'; timer.textContent = '00:00';
  const tStart = document.createElement('button'); tStart.className = 'gk-btn'; tStart.textContent = 'タイマー開始';
  const note = document.createElement('p'); note.style.fontSize = '13px';
  note.textContent = '目標 ' + S.minutes + '分。タイマーは「採点」を押すと止まる。空欄のまま採点してもよい。';
  panel.append(nav, h, timer, tStart, note);

  let t0 = null, iv = null, elapsed = 0;
  const fmt = (s) => String(Math.floor(s / 60)).padStart(2, '0') + ':' + String(s % 60).padStart(2, '0');
  tStart.onclick = () => {
    if (iv || panel.dataset.done) return;
    t0 = Date.now() - elapsed * 1000;
    iv = setInterval(() => { elapsed = Math.floor((Date.now() - t0) / 1000); timer.textContent = fmt(elapsed); }, 500);
    tStart.textContent = '計測中';
  };

  const chosen = new Array(S.keys.length).fill(0);
  const rows = S.keys.map((_, i) => {
    const row = document.createElement('div'); row.className = 'gk-q';
    const lab = document.createElement('b'); lab.textContent = String(i + 1);
    row.append(lab);
    const btns = [];
    for (let c = 1; c <= S.n[i]; c++) {
      const b = document.createElement('button'); b.className = 'gk-c'; b.textContent = NUM[c - 1];
      b.setAttribute('aria-label', '解答番号' + (i + 1) + 'に' + NUM[c - 1]);
      b.onclick = () => {
        if (panel.dataset.done) return;
        chosen[i] = chosen[i] === c ? 0 : c;
        btns.forEach((x, k) => x.classList.toggle('on', chosen[i] === k + 1));
      };
      btns.push(b); row.append(b);
    }
    panel.append(row);
    return btns;
  });

  const grade = document.createElement('button'); grade.className = 'gk-btn primary'; grade.textContent = '採点';
  const out = document.createElement('div');
  panel.append(grade, out);

  grade.onclick = () => {
    if (panel.dataset.done) return;
    if (iv) { clearInterval(iv); iv = null; }
    panel.dataset.done = '1';
    tStart.textContent = '終了';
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
    const sc = document.createElement('div'); sc.className = 'gk-score';
    sc.textContent = score + ' / ' + total + ' 点（' + Math.round((score / total) * 100) + '%）　時間 ' + fmt(elapsed);
    const tbl = document.createElement('table'); tbl.className = 'gk-res';
    const tr1 = document.createElement('tr'), tr2 = document.createElement('tr'), tr3 = document.createElement('tr');
    [['番号', tr1], ['解答', tr2], ['正解', tr3]].forEach(([t, tr]) => { const th = document.createElement('th'); th.textContent = t; tr.append(th); });
    S.keys.forEach((k, i) => {
      const a = document.createElement('td'); a.textContent = String(i + 1); tr1.append(a);
      const b = document.createElement('td'); b.textContent = chosen[i] ? NUM[chosen[i] - 1] : '－'; if (chosen[i] !== k) b.style.color = '#c33'; tr2.append(b);
      const c = document.createElement('td'); c.textContent = NUM[k - 1]; tr3.append(c);
    });
    tbl.append(tr1, tr2, tr3);
    const wrap = document.createElement('div'); wrap.style.overflowX = 'auto'; wrap.append(tbl);
    const ansStr = chosen.map((c) => (c ? String(c) : '-')).join('');
    const copy = document.createElement('textarea'); copy.className = 'gk-copy'; copy.readOnly = true;
    copy.value = S.title + ' / 解答 ' + ansStr + ' / ' + score + '/' + total + '点 / 時間 ' + fmt(elapsed);
    const cbtn = document.createElement('button'); cbtn.className = 'gk-btn'; cbtn.textContent = '結果をコピー（Claudeに送る用）';
    cbtn.onclick = async () => {
      try { await navigator.clipboard.writeText(copy.value); cbtn.textContent = 'コピーした'; }
      catch (e) { copy.focus(); copy.select(); cbtn.textContent = '上の欄を選択してコピーして'; }
    };
    const again = document.createElement('button'); again.className = 'gk-btn'; again.textContent = 'もう一度解く';
    again.onclick = () => location.reload();
    out.append(sc, wrap, copy, cbtn, again);
    const arr = load(); arr.push({ id: S.id, title: S.title, date: new Date().toISOString(), score, total, sec: elapsed, ans: ansStr }); save(arr);
    if (S.kaisetsu) {
      const k = document.createElement('div'); k.className = 'gk-kaisetsu'; k.textContent = '解説を読み込み中…';
      out.append(k);
      fetch('kaisetsu.md').then((r) => r.text()).then((md) => {
        if (window.marked) { k.innerHTML = window.marked.parse(md); }
        else { const pre = document.createElement('pre'); pre.style.whiteSpace = 'pre-wrap'; pre.textContent = md; k.replaceChildren(pre); }
      }).catch(() => { k.textContent = '解説を読み込めなかった。'; });
    }
  };

  (document.querySelector('main') || document.body).append(panel);
  const fab = document.createElement('button'); fab.className = 'gk-fab'; fab.textContent = '解答欄へ';
  fab.onclick = () => panel.scrollIntoView({ behavior: 'smooth' });
  document.body.append(fab);
})();
