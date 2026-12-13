// クセグラフ判別ページ（docs/kuse/）。データは data.js の window.KUSE。外部ライブラリは使わない。
(() => {
  'use strict';
  const K = window.KUSE;
  const view = document.getElementById('view');
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const nm = (iso) => (K.countries[iso] ? K.countries[iso].name : K.other_names[iso] || iso);
  const fmt = (v, d = 1) => (v == null ? '—' : Number(v).toLocaleString('ja-JP', { maximumFractionDigits: d, minimumFractionDigits: d }));
  const REGIONS = ['アジア', '西アジア・アフリカ', 'ヨーロッパ・ロシア', '南北アメリカ', 'オセアニア'];
  const TYPES = ['climate', 'pyramid', 'birthdeath', 'employ', 'urban', 'export', 'elec', 'prim', 'agri', 'fossil'];
  const SHORT = { climate: '雨温図', pyramid: '人口ピラミッド', birthdeath: '出生率・死亡率', employ: '産業別就業', urban: '都市人口率×所得', export: '輸出品目', elec: '発電構成', prim: '一次エネルギー', agri: '農畜産物', fossil: '化石燃料' };
  const state = { quiz: false, sortExport: 'manf', sortElec: 'coal', sortPrim: 'coal', item: 'wheat', paths: new Set(['JPN', 'NGA', 'KOR', 'IND']), hyther: false, region: '' };

  // ---- 分類と色 ----
  const ELEC = [['coal', '石炭', '#9aa3ad'], ['oil', '石油', '#b5835a'], ['gas', '天然ガス', '#ff7a59'], ['nuclear', '原子力', '#c77dff'], ['hydro', '水力', '#3fa9f5'], ['wind', '風力', '#4ee6c8'], ['solar', '太陽光', '#ffd84d'], ['other_renewable_exc_biofuel', '地熱など', '#ff4fd8'], ['biofuel', 'バイオマス', '#5fbf6a']];
  const PRIM = [['coal', '石炭', '#9aa3ad'], ['oil', '石油', '#b5835a'], ['gas', '天然ガス', '#ff7a59'], ['nuclear', '原子力', '#c77dff'], ['hydro', '水力', '#3fa9f5'], ['wind', '風力', '#4ee6c8'], ['solar', '太陽光', '#ffd84d'], ['other_renewable', 'その他の再生可能', '#5fbf6a']];
  const EXP = [['food', '食料', '#7ed957', 'TX.VAL.FOOD.ZS.UN'], ['agri', '農業原料', '#c8a26b', 'TX.VAL.AGRI.ZS.UN'], ['fuel', '燃料', '#ff7a59', 'TX.VAL.FUEL.ZS.UN'], ['mmtl', '鉱石・金属', '#9aa3ad', 'TX.VAL.MMTL.ZS.UN'], ['manf', '工業製品', '#3ef0ff', 'TX.VAL.MANF.ZS.UN'], ['other', 'その他', '#3a4458', null]];
  const wbv = (code, iso) => { const r = (K.wb[code] || {})[iso]; return r ? r : null; };
  const expShares = (iso) => {
    const o = {}; let s = 0, year = null;
    for (const [k, , , code] of EXP) { if (!code) continue; const r = wbv(code, iso); o[k] = r ? r.value : 0; s += o[k]; if (r) year = r.year; }
    o.other = Math.max(0, 100 - s); return { o, year };
  };
  const elecShares = (iso) => { const e = K.energy[iso]; return e && e.elec ? { o: e.elec, year: e.elec_year } : null; };
  const primShares = (iso) => { const e = K.energy[iso]; return e && e.prim ? { o: e.prim, year: e.prim_year } : null; };

  // ---- 共通部品 ----
  let quizSeq = 0;
  const label = (iso, extra = '') => state.quiz
    ? ((q) => `<button class="qz" type="button" data-q="${q}" data-name="${esc(nm(iso) + extra)}">？${q}</button>`)(String.fromCharCode(65 + (quizSeq % 26)) + (quizSeq++ >= 26 ? Math.floor((quizSeq - 1) / 26) : ''))
    : `<a href="#c/${iso}">${esc(nm(iso))}</a>${esc(extra)}`;
  const legend = (cats) => `<div class="legend">${cats.map(([, n, c]) => `<span><i style="background:${c}"></i>${esc(n)}</span>`).join('')}</div>`;
  const stack = (o, cats) => {
    let tot = 0; for (const [k] of cats) tot += o[k] || 0; tot = tot || 1;
    return `<div class="stk">${cats.map(([k, n, c]) => { const p = ((o[k] || 0) / tot) * 100; return p < 0.05 ? '' : `<span style="width:${p}%;background:${c}" title="${esc(n)} ${p.toFixed(1)}%">${p >= 9 ? Math.round(p) : ''}</span>`; }).join('')}</div>`;
  };
  const shuffle = (a) => { const b = a.slice(); for (let i = b.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [b[i], b[j]] = [b[j], b[i]]; } return b; };
  const countries = () => (state.region ? K.order.filter((c) => K.countries[c].region === state.region) : K.order.slice());
  const ordered = (list) => (state.quiz ? shuffle(list) : list);
  const toolbar = (extra = '') => `<div class="tool">
    <button class="chip" id="quiz" aria-pressed="${state.quiz}" type="button">国名を隠す（クイズ）</button>
    <label>地域 <select id="region"><option value="">全地域</option>${REGIONS.map((r) => `<option${state.region === r ? ' selected' : ''}>${r}</option>`).join('')}</select></label>${extra}</div>`;

  // ---- 雨温図・ハイサーグラフ ----
  const climateSvg = (s, hy) => {
    const W = 230, H = 160, L = 30, R = 32, T = 10, B = 22, iw = W - L - R, ih = H - T - B;
    const ty = (t) => T + ih * (40 - t) / 50, py = (p) => T + ih * (1 - Math.min(p, 600) / 600);
    let g = '';
    if (!hy) {
      const bw = iw / 12;
      for (let t = -10; t <= 40; t += 10) g += `<line x1="${L}" x2="${L + iw}" y1="${ty(t)}" y2="${ty(t)}" class="${t === 0 ? 'z' : 'gr'}"/><text x="${L - 4}" y="${ty(t) + 3}" class="ax" text-anchor="end">${t}</text>`;
      for (let p = 0; p <= 600; p += 200) g += `<text x="${L + iw + 4}" y="${py(p) + 3}" class="ax">${p}</text>`;
      s.p.forEach((p, i) => { const h = ih * Math.min(p, 600) / 600; g += `<rect x="${L + i * bw + 2}" y="${T + ih - h}" width="${bw - 4}" height="${h}" class="pb"><title>${i + 1}月 ${p}mm</title></rect>`; });
      const pts = s.t.map((t, i) => `${L + (i + 0.5) * bw},${ty(t)}`).join(' ');
      g += `<polyline points="${pts}" class="tl"/>` + s.t.map((t, i) => `<circle cx="${L + (i + 0.5) * bw}" cy="${ty(t)}" r="2.2" class="td"><title>${i + 1}月 ${t}℃</title></circle>`).join('');
      [1, 4, 7, 10].forEach((m) => { g += `<text x="${L + (m - 0.5) * bw}" y="${H - 8}" class="ax" text-anchor="middle">${m}月</text>`; });
      g += `<text x="${L - 4}" y="${T - 2}" class="ax" text-anchor="end">℃</text><text x="${L + iw + 4}" y="${T - 2}" class="ax">mm</text>`;
    } else {
      const px = (p) => L + iw * Math.min(p, 600) / 600;
      for (let t = -10; t <= 40; t += 10) g += `<line x1="${L}" x2="${L + iw}" y1="${ty(t)}" y2="${ty(t)}" class="${t === 0 ? 'z' : 'gr'}"/><text x="${L - 4}" y="${ty(t) + 3}" class="ax" text-anchor="end">${t}</text>`;
      for (let p = 0; p <= 600; p += 200) g += `<line y1="${T}" y2="${T + ih}" x1="${px(p)}" x2="${px(p)}" class="gr"/><text x="${px(p)}" y="${H - 8}" class="ax" text-anchor="middle">${p}</text>`;
      const pts = s.t.map((t, i) => `${px(s.p[i])},${ty(t)}`);
      g += `<polygon points="${pts.join(' ')}" class="hy"/>` + s.t.map((t, i) => `<circle cx="${px(s.p[i])}" cy="${ty(t)}" r="${i === 0 || i === 6 ? 3.2 : 2}" class="td"><title>${i + 1}月 ${t}℃ ${s.p[i]}mm</title></circle>`).join('');
      [0, 6].forEach((i) => { g += `<text x="${px(s.p[i]) + 5}" y="${ty(s.t[i]) - 4}" class="mk">${i + 1}</text>`; });
      g += `<text x="${L - 4}" y="${T - 2}" class="ax" text-anchor="end">℃</text><text x="${L + iw}" y="${H - 8}" class="ax" text-anchor="end" dy="-10">mm</text>`;
    }
    return `<svg viewBox="0 0 ${W} ${H}" class="ch" role="img">${g}</svg>`;
  };
  const climateStats = (s) => { const ta = s.t.reduce((a, b) => a + b, 0) / 12, pa = s.p.reduce((a, b) => a + b, 0); return `年平均 ${ta.toFixed(1)}℃・年較差 ${(Math.max(...s.t) - Math.min(...s.t)).toFixed(1)}℃・年 ${Math.round(pa).toLocaleString('ja-JP')}mm`; };

  // ---- 人口ピラミッド ----
  const AGES = ['0-4', '5-9', '10-14', '15-19', '20-24', '25-29', '30-34', '35-39', '40-44', '45-49', '50-54', '55-59', '60-64', '65-69', '70-74', '75-79', '80-84', '85-89', '90-94', '95-99', '100+'];
  const pyramidSvg = (iso) => {
    const p = K.pop[iso].pyramid, W = 230, H = 170, T = 6, B = 18, mid = W / 2, half = W / 2 - 14, ih = H - T - B, bh = ih / 21;
    const mx = Math.max(...p.m, ...p.f), step = mx > 6 ? 4 : mx > 3 ? 2 : 1, top = Math.ceil(mx / step) * step;
    let g = '';
    for (let v = step; v <= top; v += step) { const x = half * v / top; g += `<line x1="${mid - x}" x2="${mid - x}" y1="${T}" y2="${T + ih}" class="gr"/><line x1="${mid + x}" x2="${mid + x}" y1="${T}" y2="${T + ih}" class="gr"/><text x="${mid - x}" y="${H - 6}" class="ax" text-anchor="middle">${v}</text><text x="${mid + x}" y="${H - 6}" class="ax" text-anchor="middle">${v}</text>`; }
    for (let i = 0; i < 21; i++) {
      const y = T + ih - (i + 1) * bh, wm = half * p.m[i] / top, wf = half * p.f[i] / top;
      g += `<rect x="${mid - wm}" y="${y + 0.4}" width="${wm}" height="${bh - 0.8}" class="pm"><title>男 ${AGES[i]}歳 ${p.m[i]}%</title></rect><rect x="${mid}" y="${y + 0.4}" width="${wf}" height="${bh - 0.8}" class="pf"><title>女 ${AGES[i]}歳 ${p.f[i]}%</title></rect>`;
    }
    [0, 20, 40, 60, 80].forEach((a) => { g += `<text x="4" y="${T + ih - (a / 5) * bh - 1}" class="ax">${a}</text>`; });
    g += `<text x="${mid - 4}" y="${T + 9}" class="ax" text-anchor="end">男</text><text x="${mid + 4}" y="${T + 9}" class="ax">女</text><text x="${W - 4}" y="${H - 6}" class="ax" text-anchor="end">%</text>`;
    return `<svg viewBox="0 0 ${W} ${H}" class="ch" role="img">${g}</svg>`;
  };

  // ---- 散布図 ----
  const scatter = (pts, o) => {
    const W = 760, H = 480, L = 52, R = 18, T = 14, B = 44, iw = W - L - R, ih = H - T - B;
    const sx = o.xlog ? (v) => L + iw * (Math.log10(v) - Math.log10(o.x0)) / (Math.log10(o.x1) - Math.log10(o.x0)) : (v) => L + iw * (v - o.x0) / (o.x1 - o.x0);
    const sy = (v) => T + ih * (1 - (v - o.y0) / (o.y1 - o.y0));
    let g = '';
    for (const v of o.xt) g += `<line x1="${sx(v)}" x2="${sx(v)}" y1="${T}" y2="${T + ih}" class="gr"/><text x="${sx(v)}" y="${T + ih + 16}" class="ax" text-anchor="middle">${v.toLocaleString('ja-JP')}</text>`;
    for (const v of o.yt) g += `<line x1="${L}" x2="${L + iw}" y1="${sy(v)}" y2="${sy(v)}" class="gr"/><text x="${L - 6}" y="${sy(v) + 4}" class="ax" text-anchor="end">${v}</text>`;
    g += `<text x="${L + iw / 2}" y="${H - 6}" class="axl" text-anchor="middle">${esc(o.xl)}</text><text transform="translate(14 ${T + ih / 2}) rotate(-90)" class="axl" text-anchor="middle">${esc(o.yl)}</text>`;
    if (o.extra) g += o.extra(sx, sy);
    for (const p of pts) g += `<g class="pt${p.hi ? ' hi' : ''}" data-iso="${p.iso}"><circle cx="${sx(p.x)}" cy="${sy(p.y)}" r="4.5"><title>${esc(nm(p.iso))} ${esc(p.tip)}</title></circle><text x="${sx(p.x) + 6}" y="${sy(p.y) - 5}" class="pl">${esc(nm(p.iso))}</text></g>`;
    return `<svg viewBox="0 0 ${W} ${H}" class="big" role="img">${g}</svg>`;
  };

  // ---- 三角グラフ ----
  const ternary = (pts) => {
    const W = 760, H = 560, side = 600, cx0 = (W - side) / 2, by = H - 60, hh = side * Math.sqrt(3) / 2;
    const A = [cx0, by], Bv = [cx0 + side / 2, by - hh], C = [cx0 + side, by];
    const pos = (a, i, s) => { const t = a + i + s; return [(a * A[0] + i * Bv[0] + s * C[0]) / t, (a * A[1] + i * Bv[1] + s * C[1]) / t]; };
    let g = `<polygon points="${A} ${Bv} ${C}" class="tri"/>`;
    for (let k = 20; k < 100; k += 20) {
      const l = [[pos(k, 100 - k, 0), pos(k, 0, 100 - k)], [pos(0, k, 100 - k), pos(100 - k, k, 0)], [pos(100 - k, 0, k), pos(0, 100 - k, k)]];
      for (const [p, q] of l) g += `<line x1="${p[0]}" y1="${p[1]}" x2="${q[0]}" y2="${q[1]}" class="gr"/>`;
      const a = pos(k, 0, 100 - k), b = pos(0, k, 100 - k), c = pos(100 - k, k, 0);
      g += `<text x="${a[0]}" y="${a[1] + 16}" class="ax" text-anchor="middle">${100 - k}</text><text x="${b[0] + 6}" y="${b[1] + 4}" class="ax">${k}</text><text x="${c[0] - 6}" y="${c[1] + 4}" class="ax" text-anchor="end">${k}</text>`;
    }
    g += `<text x="${A[0] - 4}" y="${A[1] + 30}" class="axl">第1次 100%</text><text x="${Bv[0]}" y="${Bv[1] - 10}" class="axl" text-anchor="middle">第2次 100%</text><text x="${C[0] + 4}" y="${C[1] + 30}" class="axl" text-anchor="end">第3次 100%</text>`;
    g += `<text x="${W / 2}" y="${H - 6}" class="ax" text-anchor="middle">底辺の目盛り＝第3次の%、右辺＝第2次の%、左辺＝第1次の%</text>`;
    for (const p of pts) { const [x, y] = pos(p.a, p.i, p.s); g += `<g class="pt" data-iso="${p.iso}"><circle cx="${x}" cy="${y}" r="4.5"><title>${esc(nm(p.iso))} 第1次${p.a.toFixed(1)}% 第2次${p.i.toFixed(1)}% 第3次${p.s.toFixed(1)}%</title></circle><text x="${x + 6}" y="${y - 5}" class="pl">${esc(nm(p.iso))}</text></g>`; }
    return `<svg viewBox="0 0 ${W} ${H}" class="big" role="img">${g}</svg>`;
  };

  // ---- 横棒（上位国） ----
  const topBars = (rows, unit, digits) => {
    const mx = Math.max(...rows.map((r) => r.share));
    return `<ol class="tops">${rows.map((r, i) => `<li class="${K.countries[r.iso3] ? 'in' : ''}"><span class="rk">${i + 1}</span><span class="nm">${K.countries[r.iso3] ? label(r.iso3) : esc(nm(r.iso3))}</span><span class="bar"><span style="width:${(r.share / mx) * 100}%"></span></span><span class="v">${r.share.toFixed(1)}%</span></li>`).join('')}</ol>`;
  };

  const hookList = (type) => {
    const t = K.hooks.types[type];
    return `<div class="rules"><p class="kicker">DECODE RULES</p><ul>${t.rules.map((r) => `<li>${esc(r)}</li>`).join('')}</ul><p class="past">出題例: ${esc(t.past)}</p></div>`;
  };

  // ---- 種類ごとのビュー ----
  const R = {};
  R.climate = () => {
    const cards = [];
    for (const iso of countries()) for (const s of K.climate[iso] || []) cards.push({ iso, s });
    const list = ordered(cards);
    return toolbar(`<button class="chip" id="hy" aria-pressed="${state.hyther}" type="button">ハイサーグラフにする</button>`) +
      `<p class="note">縦軸は全地点で同じ目盛り（気温 −10〜40℃、降水量 0〜600mm）。棒が降水量、線が気温。${state.hyther ? 'ハイサーグラフは1月と7月に番号を付けた。' : ''}</p>` +
      `<div class="grid">${list.map(({ iso, s }) => `<figure class="sm">${climateSvg(s, state.hyther)}<figcaption>${label(iso, '・' + s.name)}<br><span class="st">${climateStats(s)}</span></figcaption></figure>`).join('')}</div>`;
  };
  R.pyramid = () => toolbar() + `<p class="note">横軸は総人口に対する各年齢層の割合（%）。目盛りの幅は国ごとに変えてある。2023年。</p>` +
    `<div class="grid">${ordered(countries()).map((iso) => { const a = K.pop[iso].age3; return `<figure class="sm">${pyramidSvg(iso)}<figcaption>${label(iso)}<br><span class="st">0〜14歳 ${a['0-14']}%・65歳以上 ${a['65+']}%</span></figcaption></figure>`; }).join('')}</div>`;
  R.birthdeath = () => {
    const cs = countries();
    const pts = cs.map((iso) => ({ iso, x: K.pop[iso].cdr, y: K.pop[iso].cbr, hi: state.paths.has(iso), tip: `出生率${K.pop[iso].cbr}‰ 死亡率${K.pop[iso].cdr}‰ 合計特殊出生率${K.pop[iso].tfr}` }));
    const extra = (sx, sy) => {
      let g = `<line x1="${sx(0)}" y1="${sy(0)}" x2="${sx(20)}" y2="${sy(20)}" class="eq"/><text x="${sx(19.5)}" y="${sy(19.5) + 14}" class="ax" text-anchor="end">出生率＝死亡率（この線より下は自然減）</text>`;
      for (const iso of state.paths) {
        if (!cs.includes(iso)) continue;
        const tr = Object.entries(K.pop[iso].trend).sort((a, b) => a[0] - b[0]);
        g += `<polyline class="trend" points="${tr.map(([, v]) => `${sx(Math.min(v[1], 35))},${sy(Math.min(v[0], 55))}`).join(' ')}"/>`;
        const f = tr[0], fx = Math.min(f[1][1], 35); g += `<text x="${sx(fx) + (fx > 28 ? -4 : 4)}" y="${sy(Math.min(f[1][0], 55)) + 12}" class="yr"${fx > 28 ? ' text-anchor="end"' : ''}>${esc(nm(iso))} ${f[0]}</text>`;
      }
      return g;
    };
    return toolbar() + `<p class="note">2023年。点を押すと、その国の1950年からの動き（5年ごと）を線で出し入れできる。今出しているのは ${[...state.paths].map(nm).join('・') || 'なし'}。線の端の年が出発点で、点が2023年。1950年の韓国（朝鮮戦争中）は死亡率47‰で、枠の右端に寄せてある。</p>` +
      scatter(pts, { x0: 0, x1: 35, y0: 0, y1: 55, xt: [0, 5, 10, 15, 20, 25, 30, 35], yt: [0, 10, 20, 30, 40, 50], xl: '死亡率（‰・人口千人あたり）', yl: '出生率（‰）', extra });
  };
  R.employ = () => {
    const pts = countries().map((iso) => { const a = wbv('SL.AGR.EMPL.ZS', iso), i = wbv('SL.IND.EMPL.ZS', iso), s = wbv('SL.SRV.EMPL.ZS', iso); return a && i && s ? { iso, a: a.value, i: i.value, s: s.value } : null; }).filter(Boolean);
    return toolbar() + `<p class="note">就業者に占める割合。世界銀行（ILO の推計）、2025年。</p>` + ternary(pts);
  };
  R.urban = () => {
    const pts = countries().map((iso) => { const u = wbv('SP.URB.TOTL.IN.ZS', iso), g = wbv('NY.GNP.PCAP.CD', iso); return u && g ? { iso, x: g.value, y: u.value, tip: `都市人口率${u.value.toFixed(1)}% 1人当たりGNI ${g.value.toLocaleString('ja-JP')}ドル（${g.year}年）` } : null; }).filter(Boolean);
    return toolbar() + `<p class="note">横軸は対数目盛り。世界銀行、2025年（アラブ首長国連邦のGNIは2024年）。<b>注意:</b> 2025年版の都市人口率は国連の新しい定義によるもので、トルコ・ナイジェリア・アルゼンチンなどで教科書の値より高い。過去問の数値と直接比べないこと。</p>` +
      scatter(pts, { xlog: true, x0: 1000, x1: 120000, y0: 20, y1: 100, xt: [1000, 3000, 10000, 30000, 100000], yt: [20, 40, 60, 80, 100], xl: '1人当たりGNI（ドル・対数目盛り）', yl: '都市人口率（%）' });
  };
  const barsView = (cats, getter, sortKey, stKey, note) => {
    const cs = countries().map((iso) => ({ iso, d: getter(iso) }));
    const has = cs.filter((c) => c.d), none = cs.filter((c) => !c.d);
    const share = (c, k) => { let t = 0; for (const [kk] of cats) t += c.d.o[kk] || 0; return (c.d.o[k] || 0) / (t || 1); };
    const list = state.quiz ? shuffle(has) : has.sort((a, b) => share(b, sortKey) - share(a, sortKey));
    const sel = `<label>並べ方 <select id="sort">${cats.filter((c) => c[0] !== 'other').map(([k, n]) => `<option value="${k}"${k === sortKey ? ' selected' : ''}>${n}が多い順</option>`).join('')}</select></label>`;
    return toolbar(sel) + `<p class="note">${note}</p>` + legend(cats) +
      `<div class="bars">${list.map((c) => `<div class="row"><span class="lb">${label(c.iso)}${c.d.year && c.d.year !== K.mainYear[stKey] ? `<small>${c.d.year}年</small>` : ''}</span>${stack(c.d.o, cats)}</div>`).join('')}</div>` +
      (none.length ? `<p class="note">データなし: ${none.map((c) => nm(c.iso)).join('・')}</p>` : '');
  };
  R.export = () => barsView(EXP, expShares, state.sortExport, 'export', '商品輸出額に占める割合（世界銀行 WDI、SITC分類）。原則2025年。「その他」は分類に入らない残り（金など）。');
  R.elec = () => barsView(ELEC, elecShares, state.sortElec, 'elec', '発電量に占める割合（Our World in Data のエネルギーデータ。元は Ember と Energy Institute）。原則2025年。「地熱など」は地熱・潮力などで、バイオマスを除く。');
  R.prim = () => barsView(PRIM, primShares, state.sortPrim, 'prim', '一次エネルギー消費に占める割合（Energy Institute「Statistical Review of World Energy」、Our World in Data 経由）。2024年。ケニアとナイジェリアは元の統計に国別の値がない。');
  R.agri = () => {
    const it = K.fao[state.item];
    const chips = Object.entries(K.fao).map(([k, v]) => `<button class="chip item" data-item="${k}" aria-pressed="${k === state.item}" type="button">${esc(v.label_ja)}</button>`).join(' ');
    const note = K.fao_ja[state.item] ? `<p class="note">${esc(K.fao_ja[state.item])}</p>` : '';
    return toolbar() + `<div class="chips">${chips}</div><h3>${esc(it.label_ja)}の生産上位10か国（${it.year}年、世界計に占める割合）</h3>${note}` + topBars(it.top) +
      `<p class="note">FAOSTAT（Our World in Data 経由）。明るい色の国はこのページで取り上げている37か国。${it.unit === 'head' ? '家畜は飼育頭数。' : ''}</p>`;
  };
  R.fossil = () => toolbar() + Object.values(K.fossil).map((f) => `<h3>${esc(f.label_ja)}の生産上位10か国（${f.year}年、世界計に占める割合）</h3>` + topBars(f.top)).join('') +
    `<p class="note">エネルギー量（TWh）で比べた割合。Energy Institute「Statistical Review of World Energy」（Our World in Data 経由）。</p>`;

  const typeView = (type) => {
    const t = K.hooks.types[type];
    const nav = `<nav class="chips sub">${TYPES.map((k) => `<a class="chip${k === type ? ' on' : ''}" href="#t/${k}">${SHORT[k]}</a>`).join('')}</nav>`;
    return nav + `<h2>${esc(t.title)}</h2>` + hookList(type) + `<div id="chart">${R[type]()}</div>`;
  };

  // ---- 国のビュー ----
  const countryIndex = () => `<h2>国を選ぶ</h2>` + REGIONS.map((r) => `<h3>${r}</h3><div class="chips">${K.order.filter((c) => K.countries[c].region === r).map((c) => `<a class="chip" href="#c/${c}">${esc(nm(c))}</a>`).join(' ')}</div>`).join('');
  const ranks = (iso) => {
    const out = [];
    for (const v of Object.values(K.fao)) v.top.forEach((t, i) => { if (t.iso3 === iso) out.push(`${v.label_ja} ${i + 1}位（${t.share.toFixed(1)}%）`); });
    for (const v of Object.values(K.fossil)) v.top.forEach((t, i) => { if (t.iso3 === iso) out.push(`${v.label_ja} ${i + 1}位（${t.share.toFixed(1)}%）`); });
    return out;
  };
  const statRow = (k, v) => `<tr><th>${k}</th><td>${v}</td></tr>`;
  const countryView = (iso) => {
    const c = K.countries[iso], h = K.hooks.countries[iso], p = K.pop[iso];
    const w = (code, d = 1, f = (x) => x) => { const r = wbv(code, iso); return r ? fmt(f(r.value), d) + (r.year !== 2025 ? `（${r.year}年）` : '') : '—'; };
    const e = elecShares(iso), pr = primShares(iso), ex = expShares(iso);
    const rk = ranks(iso);
    const pairs = K.hooks.pairs.filter((q) => q.a === iso || q.b === iso);
    const sel = `<select id="csel">${REGIONS.map((r) => `<optgroup label="${r}">${K.order.filter((x) => K.countries[x].region === r).map((x) => `<option value="${x}"${x === iso ? ' selected' : ''}>${esc(nm(x))}</option>`).join('')}</optgroup>`).join('')}</select>`;
    return `<div class="tool"><label>国 ${sel}</label><a href="#c">一覧へ</a></div>
<h2>${esc(c.name)} <small>${esc(c.region)}</small></h2>
<p class="key">${esc(h.key)}</p>
<ul class="hooks">${h.hooks.map((x) => `<li><a class="chip" href="#t/${x.g}">${SHORT[x.g]}</a> ${esc(x.t)}</li>`).join('')}</ul>
<div class="cgrid">
${(K.climate[iso] || []).map((s) => `<figure class="panel"><figcaption>雨温図・${esc(s.name)}</figcaption>${climateSvg(s, false)}<p class="st">${climateStats(s)}</p></figure><figure class="panel"><figcaption>ハイサーグラフ・${esc(s.name)}</figcaption>${climateSvg(s, true)}</figure>`).join('')}
<figure class="panel"><figcaption>人口ピラミッド（2023年）</figcaption>${pyramidSvg(iso)}</figure>
<figure class="panel"><figcaption>主な数値</figcaption><table class="stats">
${statRow('人口', fmt(p.pop_thousand / 10, 0) + '万人（2023年）')}
${statRow('0〜14歳 / 65歳以上', p.age3['0-14'] + '% / ' + p.age3['65+'] + '%')}
${statRow('出生率 / 死亡率', p.cbr + '‰ / ' + p.cdr + '‰')}
${statRow('合計特殊出生率', p.tfr)}
${statRow('都市人口率', w('SP.URB.TOTL.IN.ZS') + '%')}
${statRow('1人当たりGNI', w('NY.GNP.PCAP.CD', 0) + 'ドル')}
${statRow('就業 1次/2次/3次', [w('SL.AGR.EMPL.ZS'), w('SL.IND.EMPL.ZS'), w('SL.SRV.EMPL.ZS')].join(' / ') + '%')}
${statRow('農林水産業の対GDP比', w('NV.AGR.TOTL.ZS') + '%')}
${statRow('商品輸出額', w('TX.VAL.MRCH.CD.WT', 0, (x) => x / 1e8) + '億ドル')}
</table></figure>
</div>
<h3>輸出品目${ex.year && ex.year !== 2025 ? `（${ex.year}年）` : ''}</h3>${legend(EXP)}${stack(ex.o, EXP)}
<h3>発電構成${e ? `（${e.year}年）` : ''}</h3>${e ? legend(ELEC) + stack(e.o, ELEC) : '<p class="note">データなし</p>'}
<h3>一次エネルギー消費${pr ? `（${pr.year}年）` : ''}</h3>${pr ? legend(PRIM) + stack(pr.o, PRIM) : '<p class="note">元の統計（Energy Institute）に国別の値がない。</p>'}
<h3>世界の生産上位10位に入るもの</h3>${rk.length ? `<ul class="ranks">${rk.map((x) => `<li>${esc(x)}</li>`).join('')}</ul>` : '<p class="note">このページで扱う16品目・化石燃料3種では、上位10位に入るものはない。</p>'}
${pairs.length ? `<h3>見分けペア</h3>${pairs.map(pairCard).join('')}` : ''}`;
  };

  // ---- 見分けペア ----
  const pairCard = (q) => `<div class="pair"><h4><a href="#c/${q.a}">${esc(nm(q.a))}</a> <span>vs</span> <a href="#c/${q.b}">${esc(nm(q.b))}</a></h4><p>${esc(q.how)}</p>
<div class="pgrid">${[q.a, q.b].map((iso) => { const e = elecShares(iso), ex = expShares(iso); return `<div><p class="pn">${esc(nm(iso))}</p><p class="mini">発電</p>${e ? stack(e.o, ELEC) : '—'}<p class="mini">輸出</p>${stack(ex.o, EXP)}${pyramidSvg(iso)}</div>`; }).join('')}</div></div>`;
  const pairsView = () => `<h2>見分けペア</h2><p class="note">本番で並べて出されやすい組み合わせ。棒は上が発電構成、下が輸出品目。</p>${legend(ELEC)}${legend(EXP)}${K.hooks.pairs.map(pairCard).join('')}`;

  // ---- ルーティング ----
  const tabs = [...document.querySelectorAll('.tabs [role=tab]')];
  const render = () => {
    quizSeq = 0;
    const h = location.hash.replace(/^#/, '') || 't/climate';
    const [kind, arg] = h.split('/');
    let html, tab;
    if (kind === 'c') { tab = 'c'; html = arg && K.countries[arg] ? countryView(arg) : countryIndex(); }
    else if (kind === 'pairs') { tab = 'pairs'; html = pairsView(); }
    else { tab = 't'; html = typeView(TYPES.includes(arg) ? arg : 'climate'); }
    tabs.forEach((b) => b.setAttribute('aria-selected', String(b.dataset.tab === tab)));
    view.innerHTML = html;
  };
  const rerender = () => { const y = window.scrollY; render(); window.scrollTo(0, y); };
  tabs.forEach((b) => b.addEventListener('click', () => { location.hash = b.dataset.href; }));
  view.addEventListener('click', (ev) => {
    const t = ev.target.closest('button, .pt');
    if (!t) return;
    if (t.id === 'quiz') { state.quiz = !state.quiz; rerender(); }
    else if (t.id === 'hy') { state.hyther = !state.hyther; rerender(); }
    else if (t.classList.contains('item')) { state.item = t.dataset.item; rerender(); }
    else if (t.classList.contains('qz')) { const sh = t.classList.toggle('shown'); t.textContent = sh ? t.dataset.name : '？' + t.dataset.q; }
    else if (t.classList.contains('pt') && location.hash.startsWith('#t/birthdeath')) { const iso = t.dataset.iso; if (state.paths.has(iso)) state.paths.delete(iso); else state.paths.add(iso); rerender(); }
  });
  view.addEventListener('change', (ev) => {
    const t = ev.target;
    if (t.id === 'region') { state.region = t.value; rerender(); }
    else if (t.id === 'sort') { const h = location.hash; if (h.includes('export')) state.sortExport = t.value; else if (h.includes('elec')) state.sortElec = t.value; else state.sortPrim = t.value; rerender(); }
    else if (t.id === 'csel') { location.hash = 'c/' + t.value; }
  });
  window.addEventListener('hashchange', () => { render(); window.scrollTo(0, document.querySelector('.tabs').offsetTop - 4); });
  render();
})();
