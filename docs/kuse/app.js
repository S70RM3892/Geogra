// クセグラフ判別ページ（docs/kuse/）。データは data.js の window.KUSE。外部ライブラリは使わない。
(() => {
  'use strict';
  const K = window.KUSE;
  const view = document.getElementById('view');
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const nm = (iso) => (K.countries[iso] ? K.countries[iso].name : K.other_names[iso] || iso);
  const fmt = (v, d = 1) => (v == null ? '—' : Number(v).toLocaleString('ja-JP', { maximumFractionDigits: d, minimumFractionDigits: d }));
  const REGIONS = ['アジア', '西アジア・アフリカ', 'ヨーロッパ・ロシア', '南北アメリカ', 'オセアニア'];
  const GROUPS = [
    ['自然', ['climate']],
    ['人口・都市', ['pyramid', 'birthdeath', 'health', 'urban', 'migration']],
    ['産業', ['employ', 'industry', 'farm', 'agri']],
    ['資源・エネルギー', ['elec', 'prim', 'fossil', 'fuelbal', 'mineral']],
    ['貿易・観光', ['export', 'trade', 'tourism']],
    ['環境', ['co2', 'env', 'fish']],
    ['社会・生活', ['religion', 'living', 'rank']],
    ['総合', ['table']],
  ];
  const TYPES = GROUPS.flatMap((g) => g[1]);
  const SHORT = { climate: '雨温図', pyramid: '人口ピラミッド', birthdeath: '出生率・死亡率', employ: '産業別就業', urban: '都市人口率×所得', export: '輸出品目', elec: '発電構成', prim: '一次エネルギー', agri: '農畜産物', fossil: '化石燃料の生産', fuelbal: '化石燃料の生産と消費', mineral: '鉱産資源', health: '乳児死亡率・平均寿命', tourism: '国際観光の収支', co2: 'CO2排出', env: '森林・水資源', fish: '漁業と養殖', migration: '移民と送金', industry: '産業構造（GDP）', trade: '貿易相手国', religion: '宗教', living: 'エンゲル係数', farm: '農業の集約度', rank: '指標ランキング', table: '統計表クイズ' };
  const state = { quiz: false, sortExport: 'manf', sortElec: 'coal', sortPrim: 'coal', sortGdp: 'manf', sortRel: 'isl', item: 'wheat', fuel: 'oil', mineral: 'iron_ore', ind: 'IT.NET.USER.ZS', tqTheme: 'econ', tq: null, paths: new Set(['JPN', 'NGA', 'KOR', 'IND']), hyther: false, region: '' };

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
      `<p class="note">FAOSTAT（Our World in Data 経由。大麦・じゃがいも・キャッサバ・なつめやしは2024年）。明るい色の国はこのページで取り上げている${K.order.length}か国。${it.unit === 'head' ? '家畜は飼育頭数。' : ''}</p>`;
  };
  R.fossil = () => toolbar() + Object.values(K.fossil).map((f) => `<h3>${esc(f.label_ja)}の生産上位10か国（${f.year}年、世界計に占める割合）</h3>` + topBars(f.top)).join('') +
    `<p class="note">エネルギー量（TWh）で比べた割合。Energy Institute「Statistical Review of World Energy」（Our World in Data 経由）。</p>`;


  // ======== 2026-12-13 追加の種類 ========
  const wv = (code, iso) => { const r = wbv(code, iso); return r ? r.value : null; };
  const ytag = (y, main) => (y && main && Number(y) !== main ? `<small>${y}年</small>` : '');
  const nf = (v, d = 0) => (v == null ? '—' : Number(v).toLocaleString('ja-JP', { maximumFractionDigits: d, minimumFractionDigits: d }));
  // 1本の横棒の一覧。rows: {iso, v, year, txt}
  const rankBars = (rows, o) => {
    const has = rows.filter((r) => r.v != null), none = rows.filter((r) => r.v == null);
    const list = state.quiz ? shuffle(has) : has.sort((a, b) => (o.asc ? a.v - b.v : b.v - a.v));
    const mx = o.max || Math.max(...has.map((r) => (o.log ? Math.log10(Math.max(r.v, 1)) : r.v)), 1e-9);
    const w = (v) => Math.max(0, Math.min(100, ((o.log ? Math.log10(Math.max(v, 1)) : v) / mx) * 100));
    return `<div class="rb">${list.map((r) => `<div class="row"><span class="lb">${label(r.iso)}${ytag(r.year, o.main)}</span><span class="bar"><span style="width:${w(r.v)}%${r.color ? ';background:' + r.color : ''}"></span></span><span class="v">${r.txt != null ? r.txt : nf(r.v, o.d || 0)}${o.unit || ''}</span></div>`).join('')}</div>` +
      (none.length ? `<p class="note">データなし: ${none.map((r) => nm(r.iso)).join('・')}</p>` : '');
  };
  const chipsOf = (pairs, key, cls) => `<div class="chips">${pairs.map(([k, n]) => `<button class="chip ${cls}" data-v="${k}" aria-pressed="${k === key}" type="button">${esc(n)}</button>`).join(' ')}</div>`;

  // ---- 化石燃料の生産と消費 ----
  const FUELS = [['oil', '原油（石油）'], ['gas', '天然ガス'], ['coal', '石炭']];
  R.fuelbal = () => {
    const f = state.fuel;
    const rows = countries().map((iso) => { const d = (K.fuelbal[iso] || {})[f]; return d && d.cons > 0 ? { iso, d, r: d.prod / d.cons } : null; }).filter(Boolean);
    const none = countries().filter((iso) => !rows.find((r) => r.iso === iso));
    const list = state.quiz ? shuffle(rows) : rows.sort((a, b) => b.r - a.r);
    const mx = Math.max(...list.map((x) => Math.max(x.d.prod, x.d.cons)));
    return toolbar() + chipsOf(FUELS, f, 'fuel') +
      `<p class="note">エネルギー量（TWh）で比べた生産量と消費量。右の数字が自給率（生産÷消費）。100%を超える国は輸出国、下回る国は輸入国。Energy Institute「Statistical Review of World Energy」（Our World in Data 経由）。「生産なし」は元の統計に生産の欄がない国（ごく少ないか0）。</p>` +
      `<div class="legend"><span><i style="background:var(--ye)"></i>生産</span><span><i style="background:var(--cy)"></i>消費</span></div>` +
      `<div class="fb">${list.map((x) => `<div class="row"><span class="lb">${label(x.iso)}${ytag(x.d.year, 2024)}</span><span class="two"><span class="p" style="width:${(x.d.prod / mx) * 100}%"></span><span class="c" style="width:${(x.d.cons / mx) * 100}%"></span></span><span class="v">${x.d.prod_na ? '生産なし' : nf(x.r * 100) + '%'}</span></div>`).join('')}</div>` +
      (none.length ? `<p class="note">データなし: ${none.map(nm).join('・')}</p>` : '');
  };

  // ---- 鉱産資源 ----
  const MIN_JA = { 'thousand t (usable ore)': '千t（鉄鉱石の量）', 'thousand t (Cu content)': '千t（銅の含有量）', 'thousand dry t': '千t（乾燥重量）', 't (Au content)': 't（金の含有量）', 't (Ag content)': 't（銀の含有量）', 't (Sn content)': 't（すずの含有量）', 't (Ni content)': 't（ニッケルの含有量）', 't (Li content)': 't（リチウムの含有量）', 'thousand t (Zn content)': '千t（亜鉛の含有量）', 'thousand t (Pb content)': '千t（鉛の含有量）', 'kg (Pt content)': 'kg（白金の含有量）', 'kg (Pd content)': 'kg（パラジウムの含有量）', 't (REO equivalent)': 't（酸化物換算）', 'million carats': '百万カラット' };
  R.mineral = () => {
    const it = K.minerals[state.mineral];
    return toolbar() + chipsOf(Object.entries(K.minerals).map(([k, v]) => [k, v.label_ja]), state.mineral, 'mineral') +
      `<h3>${esc(it.label_ja)}の生産上位国（${it.year}年、世界計に占める割合）</h3>` + topBars(it.top) +
      `<p class="note">米国地質調査所（USGS）「Mineral Commodity Summaries 2026」の鉱山生産量（${it.year}年は推定値）。単位 ${esc(MIN_JA[it.unit] || it.unit)}、世界計 ${nf(it.world)}。${it.top.length < 10 ? 'USGS が国別に載せている国だけを並べた。' : ''}${/excludes U\.S\./.test(it.note || '') ? '世界計に米国は含まない（非公表）。' : ''}</p>`;
  };

  // ---- 健康（乳児死亡率と平均寿命） ----
  R.health = () => {
    const pts = countries().map((iso) => { const a = wbv('SP.DYN.IMRT.IN', iso), b = wbv('SP.DYN.LE00.IN', iso); return a && b ? { iso, x: a.value, y: b.value, tip: `乳児死亡率${a.value.toFixed(1)}‰（${a.year}年） 平均寿命${b.value.toFixed(1)}歳（${b.year}年）` } : null; }).filter(Boolean);
    return toolbar() + `<p class="note">乳児死亡率は出生1,000人あたり1歳未満で亡くなる数。世界銀行（国連の推計）。</p>` +
      scatter(pts, { x0: 0, x1: 70, y0: 55, y1: 90, xt: [0, 10, 20, 30, 40, 50, 60, 70], yt: [55, 60, 65, 70, 75, 80, 85, 90], xl: '乳児死亡率（‰）', yl: '平均寿命（歳）' });
  };

  // ---- 観光 ----
  R.tourism = () => {
    const rows = countries().map((iso) => { const r = wbv('ST.INT.RCPT.CD', iso), x = wbv('ST.INT.XPND.CD', iso), a = wbv('ST.INT.ARVL', iso); return r && x ? { iso, r, x, a } : null; }).filter(Boolean);
    const none = countries().filter((iso) => !rows.find((q) => q.iso === iso));
    const list = state.quiz ? shuffle(rows) : rows.sort((p, q) => (q.r.value - q.x.value) - (p.r.value - p.x.value));
    const mx = Math.max(...list.map((q) => Math.max(q.r.value, q.x.value)));
    return toolbar() + `<p class="note">国際観光の収入（外国人旅行者が使ったお金）と支出（自国民が外国で使ったお金）。億ドル。収支の黒字が大きい順。世界銀行（UNWTO の統計）。コロナ前の2019年の値で、年を付けた国は2018年。2020年は旅行が止まった年なので使っていない。</p>` +
      `<div class="legend"><span><i style="background:var(--cy)"></i>収入</span><span><i style="background:var(--mg)"></i>支出</span></div>` +
      `<div class="bf">${list.map((q) => `<div class="row"><span class="lb">${label(q.iso)}${ytag(q.r.year, 2019)}</span><span class="l"><span style="width:${(q.x.value / mx) * 100}%"></span></span><span class="r"><span style="width:${(q.r.value / mx) * 100}%"></span></span><span class="v">${(q.r.value - q.x.value) >= 0 ? '+' : ''}${nf((q.r.value - q.x.value) / 1e8)}</span></div>`).join('')}</div>` +
      `<p class="note">右の数字は収支（億ドル）。受入数（万人）: ${list.slice().sort((p, q) => ((q.a || {}).value || 0) - ((p.a || {}).value || 0)).slice(0, 8).map((q) => `${state.quiz ? '？' : nm(q.iso)} ${q.a ? nf(q.a.value / 1e4) : '—'}`).join('、')}</p>` +
      `<p class="note">受入数は国によって日帰り客を含む（フランス・ポーランドなど）ので、国どうしの差は目安。</p>` +
      (none.length ? `<p class="note">世界銀行に2015〜2019年の収入・支出がない国: ${none.map(nm).join('・')}（スペインやイギリスもここに入る。スペインは収入が支出を大きく上回る国として出題される）。</p>` : '');
  };

  // ---- CO2 ----
  R.co2 = () => {
    const c = K.co2;
    const pts = countries().map((iso) => { const d = c.c[iso]; return d ? { iso, x: Math.max(d.co2, 1), y: d.pc, tip: `排出量${nf(d.co2)}百万t 1人当たり${d.pc}t${d.co2_1990 ? `（1990年比 ${d.co2 >= d.co2_1990 ? '+' : ''}${nf((d.co2 / d.co2_1990 - 1) * 100)}%）` : ''}` } : null; }).filter(Boolean);
    return toolbar() + `<p class="note">${c.year}年の化石燃料とセメントによるCO2排出量。Global Carbon Budget（Our World in Data 経由）。横軸は対数目盛り。点にのせると1990年からの増減が出る。</p>` +
      scatter(pts, { xlog: true, x0: 3, x1: 20000, y0: 0, y1: 35, xt: [10, 100, 1000, 10000], yt: [0, 5, 10, 15, 20, 25, 30, 35], xl: 'CO2排出量（百万t・対数目盛り）', yl: '1人当たり排出量（t）' }) +
      `<h3>排出量の上位10か国（${c.year}年、世界計に占める割合）</h3>` + topBars(c.top) +
      `<h3>1990年からの増減</h3>` + rankBars(countries().map((iso) => { const d = c.c[iso]; return { iso, v: d && d.co2_1990 ? (d.co2 / d.co2_1990 - 1) * 100 : null, color: d && d.co2_1990 && d.co2 < d.co2_1990 ? 'var(--mg)' : null }; }).map((r) => ({ ...r, txt: r.v == null ? null : (r.v >= 0 ? '+' : '') + nf(r.v) })), { unit: '%', max: 800 }) +
      `<p class="note">紫の棒は1990年より減った国（旧ソ連・東欧の崩壊後や、ヨーロッパの脱石炭）。800%を超える国は棒を端で止めた。</p>`;
  };

  // ---- 森林と水資源 ----
  R.env = () => {
    const fr = countries().map((iso) => { const a = wbv('AG.LND.FRST.K2', iso), b = wbv('AG.LND.FRST.K2@1990', iso), p = wbv('AG.LND.FRST.ZS', iso); return { iso, p, ch: a && b ? (a.value / b.value - 1) * 100 : null }; });
    return toolbar() + `<h3>森林率（国土に占める森林の割合）</h3>` +
      rankBars(fr.map((r) => ({ iso: r.iso, v: r.p ? r.p.value : null, year: r.p && r.p.year, txt: r.p ? nf(r.p.value, 1) + (r.ch == null ? '' : `（1990年比 ${r.ch >= 0 ? '+' : ''}${nf(r.ch)}%）`) : null })), { unit: '', max: 100, main: 2025 }) +
      `<p class="note">世界銀行（FAO「世界森林資源評価」）。かっこは森林面積の1990年からの増減。熱帯（ブラジル・ナイジェリア・ミャンマーなど）で減り、中国・ヨーロッパ・ベトナムで植林により増える。</p>` +
      `<h3>1人当たりの再生可能な水資源量（国内で生まれる分）</h3>` +
      rankBars(countries().map((iso) => { const r = wbv('ER.H2O.INTR.PC', iso); return { iso, v: r ? r.value : null, year: r && r.year }; }), { unit: 'm³', log: true, main: 2022 }) +
      `<p class="note">世界銀行（FAO AQUASTAT）。棒は対数目盛り。国外から川で流れ込む水は含まない（エジプトはナイル川の水がほぼ全部国外から来るので、この値はとても小さい）。</p>`;
  };

  // ---- 漁業と養殖 ----
  R.fish = () => {
    const rows = countries().map((iso) => { const c = wbv('ER.FSH.CAPT.MT', iso), a = wbv('ER.FSH.AQUA.MT', iso); return c && a ? { iso, c: c.value, a: a.value, t: c.value + a.value, y: c.year } : null; }).filter(Boolean);
    const list = state.quiz ? shuffle(rows) : rows.sort((p, q) => q.t - p.t);
    const cats = [['c', '漁獲（とる漁業）', '#3fa9f5'], ['a', '養殖', '#4ee6c8']];
    return toolbar() + `<p class="note">水産物の生産量に占める漁獲と養殖の割合。右の数字は合計（万t）。生産量の多い順。世界銀行（FAO の統計）、${rows[0] ? rows[0].y : ''}年。</p>` + legend(cats) +
      `<div class="bars">${list.map((q) => `<div class="row"><span class="lb">${label(q.iso)}</span><span class="wr">${stack({ c: q.c, a: q.a }, cats)}<span class="v">${nf(q.t / 1e4)}</span></span></div>`).join('')}</div>`;
  };

  // ---- 移民と送金 ----
  R.migration = () => {
    const pts = countries().map((iso) => { const a = wbv('SM.POP.TOTL.ZS', iso), b = wbv('BX.TRF.PWKR.DT.GD.ZS', iso); return a && b ? { iso, x: a.value, y: b.value, tip: `移民の割合${a.value.toFixed(1)}%（${a.year}年） 送金の受取 GDP比${b.value.toFixed(1)}%（${b.year}年）` } : null; }).filter(Boolean);
    return toolbar() + `<p class="note">横軸は人口に占める外国生まれの人の割合、縦軸は外国で働く人などから受け取る送金のGDP比。世界銀行（国連・IMF の統計）。右下は受け入れる国、左上は送り出す国。</p>` +
      scatter(pts, { x0: 0, x1: 90, y0: 0, y1: 12, xt: [0, 10, 20, 30, 40, 50, 60, 70, 80, 90], yt: [0, 2, 4, 6, 8, 10, 12], xl: '移民（外国生まれ）の割合（%）', yl: '送金の受取（GDP比 %）' }) +
      `<p class="note">人口千人あたりの純移動率（2023年、国連）: 流入が多い ${countries().filter((i) => K.pop[i].mig > 3).sort((a, b) => K.pop[b].mig - K.pop[a].mig).map((i) => `${state.quiz ? '？' : nm(i)} ${K.pop[i].mig}`).join('、') || 'なし'}／流出が多い ${countries().filter((i) => K.pop[i].mig < -1.5).sort((a, b) => K.pop[a].mig - K.pop[b].mig).map((i) => `${state.quiz ? '？' : nm(i)} ${K.pop[i].mig}`).join('、') || 'なし'}</p>`;
  };

  // ---- 産業構造（GDP） ----
  const GDPC = [['agr', '農林水産業', '#7ed957'], ['manf', '製造業', '#3ef0ff'], ['ind', '鉱業・建設・電気など', '#9aa3ad'], ['srv', 'サービス業', '#ff4fd8'], ['tax', '税など', '#3a4458']];
  const gdpShares = (iso) => {
    const a = wbv('NV.AGR.TOTL.ZS', iso), i = wbv('NV.IND.TOTL.ZS', iso), m = wbv('NV.IND.MANF.ZS', iso), s = wbv('NV.SRV.TOTL.ZS', iso);
    if (!a || !i || !s) return null;
    const mv = m ? m.value : 0, o = { agr: a.value, manf: mv, ind: Math.max(0, i.value - mv), srv: s.value };
    o.tax = Math.max(0, 100 - a.value - i.value - s.value); return { o, year: s.year };
  };
  R.industry = () => {
    const tbl = countries().map((iso) => ({ iso, rd: wv('GB.XPD.RSDV.GD.ZS', iso), ht: wv('TX.VAL.TECH.MF.ZS', iso), pt: wv('IP.PAT.RESD', iso) }));
    const tl = state.quiz ? shuffle(tbl) : tbl.sort((a, b) => (b.rd || 0) - (a.rd || 0));
    return barsView(GDPC, gdpShares, state.sortGdp, 'gdp', 'GDP（国内総生産）に占める各産業の割合。世界銀行。「鉱業・建設・電気など」は工業全体から製造業を引いた残りで、産油国・鉱産国で大きい。') +
      `<h3>研究開発・ハイテク・特許</h3><p class="note">研究開発費のGDP比、工業製品輸出に占めるハイテク製品の割合、居住者による特許出願件数（世界銀行、WIPO・UNESCO の統計）。研究開発費が多い順。</p>` +
      `<table class="stats wide"><tr><th>国</th><th>研究開発費（GDP比%）</th><th>ハイテク製品の割合（%）</th><th>特許出願（件）</th></tr>${tl.map((r) => `<tr><th>${label(r.iso)}</th><td>${r.rd == null ? '—' : nf(r.rd, 2)}</td><td>${r.ht == null ? '—' : nf(r.ht, 1)}</td><td>${r.pt == null ? '—' : nf(r.pt)}</td></tr>`).join('')}</table>`;
  };

  // ---- 貿易相手国 ----
  const partnerList = (lst) => { const mx = Math.max(...lst.map((p) => p.share), 1); return `<ol class="tops sm2">${lst.filter((p) => p.share > 0).map((p) => `<li class="in"><span class="nm">${esc(p.name)}</span><span class="bar"><span style="width:${(p.share / mx) * 100}%"></span></span><span class="v">${p.share}%</span></li>`).join('')}</ol>`; };
  R.trade = () => toolbar() + `<p class="note">輸出・輸入の相手国の上位5か国（金額の割合）と、主な輸出品（金額の多い順）。CIA「The World Factbook」（2023年の値）。</p>` +
    `<div class="tgrid">${ordered(countries()).map((iso) => { const f = K.fb[iso]; return `<div class="panel"><p class="pn">${label(iso)}</p><p class="mini">輸出相手</p>${partnerList(f.exp_partners)}<p class="mini">輸入相手</p>${partnerList(f.imp_partners)}<p class="mini">主な輸出品</p><p class="gd">${f.exp_goods.map(esc).join('・')}</p></div>`; }).join('')}</div>`;

  // ---- 宗教 ----
  const RELC = [['chr', 'キリスト教', '#3fa9f5'], ['isl', 'イスラーム', '#4ee6c8'], ['hin', 'ヒンドゥー教', '#ff7a59'], ['bud', '仏教', '#ffd84d'], ['shi', '神道', '#ff4fd8'], ['folk', '民間信仰など', '#c8a26b'], ['none', '無宗教', '#9aa3ad'], ['oth', 'その他・不明', '#3a4458']];
  const relShares = (iso) => { const f = K.fb[iso]; return f && f.rel ? { o: f.rel, year: f.rel_year } : null; };
  R.religion = () => {
    const txt = countries().filter((iso) => K.fb[iso].rel_text);
    return barsView(RELC, relShares, state.sortRel, 'rel', '人口に占める宗教別の割合。CIA「The World Factbook」の各国の推計（調査年は国ごとに違い、年を付けた）。キリスト教はカトリック・プロテスタント・正教会などの合計。') +
      (txt.length ? `<h3>割合のはっきりしない国</h3><ul class="hooks">${txt.map((iso) => `<li>${label(iso)}：${esc(K.fb[iso].rel_text)}</li>`).join('')}</ul>` : '');
  };

  // ---- 家計（エンゲル係数）と所得 ----
  R.living = () => {
    const pts = countries().map((iso) => { const f = K.fb[iso].food_share, g = wbv('NY.GNP.PCAP.CD', iso); return f && g ? { iso, x: g.value, y: f, tip: `食料の割合${f}% 1人当たりGNI ${nf(g.value)}ドル` } : null; }).filter(Boolean);
    return toolbar() + `<p class="note">家計の消費支出に占める食料の割合（エンゲル係数、CIA「The World Factbook」2023年推計）と1人当たりGNI（世界銀行）。横軸は対数目盛り。所得が高いほど食料の割合は下がる。</p>` +
      scatter(pts, { xlog: true, x0: 1000, x1: 120000, y0: 0, y1: 60, xt: [1000, 3000, 10000, 30000, 100000], yt: [0, 10, 20, 30, 40, 50, 60], xl: '1人当たりGNI（ドル・対数目盛り）', yl: '家計支出に占める食料の割合（%）' });
  };

  // ---- 農業の集約度 ----
  R.farm = () => {
    const pts = countries().map((iso) => { const a = wbv('SL.AGR.EMPL.ZS', iso), y = wbv('AG.YLD.CREL.KG', iso); return a && y ? { iso, x: a.value, y: y.value / 1000, tip: `第1次産業就業者${a.value.toFixed(1)}% 穀物の単収${nf(y.value)}kg/ha（${y.year}年）` } : null; }).filter(Boolean);
    return toolbar() + `<p class="note">横軸は就業者に占める農林水産業の割合、縦軸は穀物の単位面積あたり収量（t/ha）。世界銀行（ILO・FAO の統計）。右下ほど人手が多く単収が低い（粗放的・自給的）、左上ほど少ない人手で単収が高い（集約的・機械化）。</p>` +
      scatter(pts, { x0: 0, x1: 70, y0: 0, y1: 10, xt: [0, 10, 20, 30, 40, 50, 60, 70], yt: [0, 2, 4, 6, 8, 10], xl: '第1次産業就業者の割合（%）', yl: '穀物の単収（t/ha）' }) +
      `<h3>耕地率（国土に占める耕地の割合）</h3>` + rankBars(countries().map((iso) => { const r = wbv('AG.LND.ARBL.ZS', iso); return { iso, v: r ? r.value : null, year: r && r.year }; }), { unit: '%', d: 1, max: 70, main: 2023 });
  };

  // ---- 指標ランキング ----
  const IND = [
    ['IT.NET.USER.ZS', 'インターネット利用者の割合', '%', 1, 100], ['IT.CEL.SETS.P2', '携帯電話の契約数（100人あたり）', '件', 0, 0],
    ['SL.TLF.CACT.FE.ZS', '女性の労働力率（15歳以上）', '%', 1, 100], ['SI.POV.GINI', 'ジニ係数（所得の格差。大きいほど格差大）', '', 1, 0],
    ['NY.GDP.MKTP.CD', 'GDP（億ドル）', '', 0, 0, 1e8], ['SP.POP.TOTL', '人口（万人）', '', 0, 0, 1e4],
    ['TX.VAL.MRCH.CD.WT', '商品輸出額（億ドル）', '', 0, 0, 1e8], ['DT.ODA.ODAT.CD', '受け取ったODA（政府開発援助、百万ドル）', '', 0, 0, 1e6],
    ['ST.INT.ARVL', '外国人旅行者の受入数（万人）', '', 0, 0, 1e4], ['NV.AGR.TOTL.ZS', '農林水産業の対GDP比', '%', 1, 0],
  ];
  R.rank = () => {
    const d = IND.find((x) => x[0] === state.ind) || IND[0];
    const sel = `<label>指標 <select id="ind">${IND.map((x) => `<option value="${x[0]}"${x[0] === d[0] ? ' selected' : ''}>${esc(x[1])}</option>`).join('')}</select></label>`;
    const rows = countries().map((iso) => { const r = wbv(d[0], iso); return { iso, v: r ? r.value / (d[5] || 1) : null, year: r && r.year }; });
    return toolbar(sel) + `<p class="note">世界銀行 World Development Indicators。各国の最新年の値（2025年以外は年を付けた）。</p>` + rankBars(rows, { unit: d[2], d: d[3], max: d[4] || 0, main: 2025 });
  };

  // ---- 統計表クイズ（4か国×複数指標） ----
  const TQ = {
    econ: ['経済', [['1人当たりGNI（ドル）', (i) => wv('NY.GNP.PCAP.CD', i), 0], ['都市人口率（%）', (i) => wv('SP.URB.TOTL.IN.ZS', i), 1], ['第1次産業就業者（%）', (i) => wv('SL.AGR.EMPL.ZS', i), 1], ['製造業の対GDP比（%）', (i) => wv('NV.IND.MANF.ZS', i), 1], ['輸出に占める燃料（%）', (i) => wv('TX.VAL.FUEL.ZS.UN', i), 1], ['研究開発費の対GDP比（%）', (i) => wv('GB.XPD.RSDV.GD.ZS', i), 2]]],
    pop: ['人口', [['人口（万人）', (i) => K.pop[i].pop_thousand / 10, 0], ['合計特殊出生率', (i) => K.pop[i].tfr, 2], ['65歳以上（%）', (i) => K.pop[i].age3['65+'], 1], ['乳児死亡率（‰）', (i) => wv('SP.DYN.IMRT.IN', i), 1], ['平均寿命（歳）', (i) => wv('SP.DYN.LE00.IN', i), 1], ['移民の割合（%）', (i) => wv('SM.POP.TOTL.ZS', i), 1]]],
    env: ['資源・環境', [['森林率（%）', (i) => wv('AG.LND.FRST.ZS', i), 1], ['1人当たりCO2（t）', (i) => (K.co2.c[i] || {}).pc, 1], ['発電に占める水力（%）', (i) => K.energy[i].elec.hydro, 1], ['発電に占める石炭（%）', (i) => K.energy[i].elec.coal, 1], ['1人当たり水資源量（m³）', (i) => wv('ER.H2O.INTR.PC', i), 0], ['養殖の割合（%）', (i) => { const c = wv('ER.FSH.CAPT.MT', i), a = wv('ER.FSH.AQUA.MT', i); return c != null && a != null && c + a > 0 ? (a / (c + a)) * 100 : null; }, 1]]],
    life: ['生活・社会', [['エンゲル係数（%）', (i) => K.fb[i].food_share, 1], ['インターネット利用者（%）', (i) => wv('IT.NET.USER.ZS', i), 1], ['女性の労働力率（%）', (i) => wv('SL.TLF.CACT.FE.ZS', i), 1], ['ジニ係数', (i) => wv('SI.POV.GINI', i), 1], ['観光収入（億ドル）', (i) => { const r = wv('ST.INT.RCPT.CD', i); return r == null ? null : r / 1e8; }, 0], ['送金の受取（GDP比%）', (i) => wv('BX.TRF.PWKR.DT.GD.ZS', i), 1]]],
  };
  const newTable = () => { const set = shuffle(countries()).slice(0, 4); state.tq = { set, choices: shuffle(set), open: false }; };
  R.table = () => {
    if (!state.tq || state.tq.set.some((i) => !countries().includes(i))) newTable();
    const th = TQ[state.tqTheme] || TQ.econ, set = state.tq.set, L = ['ア', 'イ', 'ウ', 'エ'];
    const rows = th[1].map(([n, g, d]) => `<tr><th>${esc(n)}</th>${set.map((i) => { const v = g(i); return `<td>${v == null ? '—' : nf(v, d)}</td>`; }).join('')}</tr>`).join('');
    return toolbar(`<label>テーマ <select id="tqt">${Object.entries(TQ).map(([k, v]) => `<option value="${k}"${k === state.tqTheme ? ' selected' : ''}>${v[0]}</option>`).join('')}</select></label><button class="chip" id="tqnew" type="button">別の4か国</button>`) +
      `<p class="note">共テでよく出る「4か国×いくつかの指標」の表。表の数値から、ア〜エがどの国かを考える。地域を絞ると近い国どうしになって難しくなる。数値はこのページの各グラフと同じ出典の最新年。</p>` +
      `<table class="stats wide tq"><tr><th></th>${L.map((l) => `<th>${l}</th>`).join('')}</tr>${rows}</table>` +
      `<p class="note">選択肢（順不同）: ${state.tq.choices.map(nm).join('・')}</p>` +
      `<button class="chip" id="tqans" type="button" aria-pressed="${state.tq.open}">${state.tq.open ? '答え: ' + set.map((i, k) => `${L[k]}＝${nm(i)}`).join('　') : '答えを見る'}</button>`;
  };

  // ======== 世界地図（階級区分図） ========
  const pick = (code) => (iso) => wv(code, iso);
  const MET = [
    ['人口・都市', [['pop', '人口（万人）', (i) => K.pop[i].pop_thousand / 10, 0, 'pyramid'], ['tfr', '合計特殊出生率', (i) => K.pop[i].tfr, 2, 'birthdeath'], ['old', '65歳以上の割合（%）', (i) => K.pop[i].age3['65+'], 1, 'pyramid'], ['young', '0〜14歳の割合（%）', (i) => K.pop[i].age3['0-14'], 1, 'pyramid'], ['urban', '都市人口率（%）', pick('SP.URB.TOTL.IN.ZS'), 1, 'urban'], ['mig', '移民（外国生まれ）の割合（%）', pick('SM.POP.TOTL.ZS'), 1, 'migration'], ['remit', '送金の受取（GDP比%）', pick('BX.TRF.PWKR.DT.GD.ZS'), 1, 'migration'], ['imr', '乳児死亡率（‰）', pick('SP.DYN.IMRT.IN'), 1, 'health'], ['le', '平均寿命（歳）', pick('SP.DYN.LE00.IN'), 1, 'health']]],
    ['経済・産業', [['gni', '1人当たりGNI（ドル）', pick('NY.GNP.PCAP.CD'), 0, 'urban'], ['agremp', '第1次産業就業者の割合（%）', pick('SL.AGR.EMPL.ZS'), 1, 'employ'], ['agrgdp', '農林水産業の対GDP比（%）', pick('NV.AGR.TOTL.ZS'), 1, 'industry'], ['manf', '製造業の対GDP比（%）', pick('NV.IND.MANF.ZS'), 1, 'industry'], ['rd', '研究開発費の対GDP比（%）', pick('GB.XPD.RSDV.GD.ZS'), 2, 'industry'], ['fuelx', '輸出に占める燃料の割合（%）', pick('TX.VAL.FUEL.ZS.UN'), 1, 'export'], ['manfx', '輸出に占める工業製品の割合（%）', pick('TX.VAL.MANF.ZS.UN'), 1, 'export'], ['foodx', '輸出に占める食料の割合（%）', pick('TX.VAL.FOOD.ZS.UN'), 1, 'export'], ['yield', '穀物の単収（kg/ha）', pick('AG.YLD.CREL.KG'), 0, 'farm'], ['tour', '国際観光の収支（億ドル）', (i) => { const r = wv('ST.INT.RCPT.CD', i), x = wv('ST.INT.XPND.CD', i); return r == null || x == null ? null : (r - x) / 1e8; }, 0, 'tourism']]],
    ['資源・エネルギー', [['coal', '発電に占める石炭（%）', (i) => K.energy[i].elec.coal, 1, 'elec'], ['hydro', '発電に占める水力（%）', (i) => K.energy[i].elec.hydro, 1, 'elec'], ['nuclear', '発電に占める原子力（%）', (i) => K.energy[i].elec.nuclear, 1, 'elec'], ['oilself', '原油の自給率（%）', (i) => { const d = (K.fuelbal[i] || {}).oil; return d && d.cons ? (d.prod / d.cons) * 100 : null; }, 0, 'fuelbal'], ['gasself', '天然ガスの自給率（%）', (i) => { const d = (K.fuelbal[i] || {}).gas; return d && d.cons ? (d.prod / d.cons) * 100 : null; }, 0, 'fuelbal']]],
    ['環境', [['co2pc', '1人当たりCO2排出量（t）', (i) => (K.co2.c[i] || {}).pc, 1, 'co2'], ['forest', '森林率（%）', pick('AG.LND.FRST.ZS'), 1, 'env'], ['forestch', '森林面積の1990年からの増減（%）', (i) => { const a = wv('AG.LND.FRST.K2', i), b = wv('AG.LND.FRST.K2@1990', i); return a && b ? (a / b - 1) * 100 : null; }, 1, 'env'], ['water', '1人当たり水資源量（m³）', pick('ER.H2O.INTR.PC'), 0, 'env'], ['aqua', '水産物に占める養殖の割合（%）', (i) => { const c = wv('ER.FSH.CAPT.MT', i), a = wv('ER.FSH.AQUA.MT', i); return c != null && a != null && c + a > 0 ? (a / (c + a)) * 100 : null; }, 1, 'fish']]],
    ['社会・気候', [['isl', 'イスラームの割合（%）', (i) => (K.fb[i].rel ? K.fb[i].rel.isl : null), 1, 'religion'], ['chr', 'キリスト教の割合（%）', (i) => (K.fb[i].rel ? K.fb[i].rel.chr : null), 1, 'religion'], ['engel', 'エンゲル係数（%）', (i) => K.fb[i].food_share, 1, 'living'], ['net', 'インターネット利用者（%）', pick('IT.NET.USER.ZS'), 1, 'rank'], ['femlab', '女性の労働力率（%）', pick('SL.TLF.CACT.FE.ZS'), 1, 'rank'], ['prec', '年降水量（mm、首都など）', (i) => { const s = (K.climate[i] || [])[0]; return s ? s.p.reduce((a, b) => a + b, 0) : null; }, 0, 'climate'], ['temp', '年平均気温（℃、首都など）', (i) => { const s = (K.climate[i] || [])[0]; return s ? s.t.reduce((a, b) => a + b, 0) / 12 : null; }, 1, 'climate']]],
  ];
  const METS = Object.fromEntries(MET.flatMap(([, l]) => l.map((m) => [m[0], m])));
  const TYPE_MET = {};
  MET.forEach(([, l]) => l.forEach((m) => { if (!TYPE_MET[m[4]]) TYPE_MET[m[4]] = m[0]; }));
  const CLS = ['#16314f', '#1f5f86', '#2a92b5', '#7fd3c8', '#ffe08a'];
  const mapSvg = (o) => {
    const M = K.map, val = o.val || {}, cls = o.cls || {};
    let g = `<path d="${M.frame}" class="ocean"/>`;
    for (const [k, d] of Object.entries(M.lat)) g += `<path d="${d}" class="${k === '0' ? 'eqt' : 'lat'}"/>`;
    for (const f of M.features) {
      const inK = !!K.countries[f.iso], hi = o.hi === f.iso;
      const fill = hi ? 'var(--mg)' : cls[f.iso] != null ? CLS[cls[f.iso]] : inK ? '#2a3850' : '#151d2c';
      const t = `${inK ? nm(f.iso) : f.name}${val[f.iso] != null ? ' ' + val[f.iso] : ''}`;
      g += inK ? `<a href="#c/${f.iso}" class="cty"><path d="${f.d}" style="fill:${fill}"><title>${esc(t)}</title></path></a>` : `<path d="${f.d}" class="oth" style="fill:${fill}"><title>${esc(t)}</title></path>`;
    }
    for (const [iso, [x, y]] of Object.entries(M.dots || {})) {
      const fill = o.hi === iso ? 'var(--mg)' : cls[iso] != null ? CLS[cls[iso]] : '#2a3850';
      g += `<a href="#c/${iso}" class="cty"><circle cx="${x}" cy="${y}" r="${o.hi === iso ? 7 : 4.5}" style="fill:${fill}" class="dot"><title>${esc(nm(iso) + (val[iso] != null ? ' ' + val[iso] : ''))}</title></circle></a>`;
    }
    return `<svg viewBox="0 0 ${M.w} ${M.h}" class="map${o.small ? ' small' : ''}" role="img">${g}</svg>`;
  };
  const mapView = (key) => {
    const m = METS[key] || METS.gni, [, nmx, get, d, type] = m;
    const vs = K.order.map((i) => [i, get(i)]).filter(([, v]) => v != null && !Number.isNaN(v));
    const sorted = vs.map(([, v]) => v).sort((a, b) => a - b);
    const q = [0.2, 0.4, 0.6, 0.8].map((p) => sorted[Math.min(sorted.length - 1, Math.floor(p * sorted.length))]);
    const cls = {}, val = {};
    for (const [i, v] of vs) { cls[i] = q.filter((t) => v >= t).length; val[i] = nf(v, d); }
    const b = [sorted[0], ...q, sorted[sorted.length - 1]];
    const sel = `<label>指標 <select id="met">${MET.map(([g, l]) => `<optgroup label="${g}">${l.map((x) => `<option value="${x[0]}"${x[0] === m[0] ? ' selected' : ''}>${esc(x[1])}</option>`).join('')}</optgroup>`).join('')}</select></label>`;
    return `<h2>地図で見る</h2><div class="tool">${sel}<a class="chip" href="#t/${type}">この指標のグラフへ</a></div>` +
      `<p class="note">${K.order.length}か国を値の小さい順に5つに分けた階級区分図（各階級がほぼ同じ国数）。灰色の国はこのページで扱っていない国。国を押すとその国のページへ行く。</p>` +
      mapSvg({ cls, val }) +
      `<div class="legend">${CLS.map((c, k) => `<span><i style="background:${c}"></i>${nf(b[k], d)}〜${k === 4 ? nf(b[5], d) : '' }</span>`).join('')}<span><i style="background:#2a3850"></i>データなし</span></div>` +
      `<h3>${esc(nmx)}の順位</h3>` + rankBars(K.order.map((i) => ({ iso: i, v: get(i), txt: get(i) == null ? null : nf(get(i), d) })), { log: false, d });
  };

  const typeView = (type) => {
    const t = K.hooks.types[type];
    const nav = `<nav class="sub">${GROUPS.map(([g, l]) => `<div class="grp"><span class="gl">${g}</span>${l.map((k) => `<a class="chip${k === type ? ' on' : ''}" href="#t/${k}">${SHORT[k]}</a>`).join('')}</div>`).join('')}</nav>`;
    const mapLink = TYPE_MET[type] ? `<a class="chip maplink" href="#m/${TYPE_MET[type]}">地図で見る：${esc(METS[TYPE_MET[type]][1])}</a>` : '';
    return nav + `<h2>${esc(t.title)}</h2>` + hookList(type) + mapLink + `<div id="chart">${R[type]()}</div>`;
  };

  // ---- 国のビュー ----
  const countryIndex = () => `<h2>国を選ぶ</h2>` + mapSvg({}) + `<p class="note">地図の色の付いた国を押しても選べる。</p>` + REGIONS.map((r) => `<h3>${r}</h3><div class="chips">${K.order.filter((c) => K.countries[c].region === r).map((c) => `<a class="chip" href="#c/${c}">${esc(nm(c))}</a>`).join(' ')}</div>`).join('');
  const ranks = (iso) => {
    const out = [];
    for (const v of Object.values(K.fao)) v.top.forEach((t, i) => { if (t.iso3 === iso) out.push(`${v.label_ja} ${i + 1}位（${t.share.toFixed(1)}%）`); });
    for (const v of Object.values(K.fossil)) v.top.forEach((t, i) => { if (t.iso3 === iso) out.push(`${v.label_ja} ${i + 1}位（${t.share.toFixed(1)}%）`); });
    for (const v of Object.values(K.minerals)) v.top.forEach((t, i) => { if (t.iso3 === iso) out.push(`${v.label_ja} ${i + 1}位（${t.share.toFixed(1)}%）`); });
    K.co2.top.forEach((t, i) => { if (t.iso3 === iso) out.push(`CO2排出量 ${i + 1}位（${t.share.toFixed(1)}%）`); });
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
<figure class="panel locator">${mapSvg({ hi: iso, small: true })}</figure>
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
${statRow('乳児死亡率 / 平均寿命', w('SP.DYN.IMRT.IN') + '‰ / ' + w('SP.DYN.LE00.IN') + '歳')}
${statRow('1人当たりCO2', K.co2.c[iso] ? K.co2.c[iso].pc + 't' : '—')}
${statRow('森林率', w('AG.LND.FRST.ZS') + '%')}
${statRow('移民の割合 / 送金(GDP比)', w('SM.POP.TOTL.ZS') + '% / ' + w('BX.TRF.PWKR.DT.GD.ZS') + '%')}
${statRow('エンゲル係数', K.fb[iso].food_share != null ? K.fb[iso].food_share + '%' : '—')}
</table></figure>
<figure class="panel"><figcaption>貿易相手国（2023年）</figcaption><p class="mini">輸出相手</p>${partnerList(K.fb[iso].exp_partners)}<p class="mini">輸入相手</p>${partnerList(K.fb[iso].imp_partners)}<p class="mini">主な輸出品</p><p class="gd">${K.fb[iso].exp_goods.map(esc).join('・')}</p></figure>
</div>
<h3>輸出品目${ex.year && ex.year !== 2025 ? `（${ex.year}年）` : ''}</h3>${legend(EXP)}${stack(ex.o, EXP)}
<h3>発電構成${e ? `（${e.year}年）` : ''}</h3>${e ? legend(ELEC) + stack(e.o, ELEC) : '<p class="note">データなし</p>'}
<h3>一次エネルギー消費${pr ? `（${pr.year}年）` : ''}</h3>${pr ? legend(PRIM) + stack(pr.o, PRIM) : '<p class="note">元の統計（Energy Institute）に国別の値がない。</p>'}
<h3>宗教</h3>${K.fb[iso].rel ? legend(RELC.filter(([k]) => K.fb[iso].rel[k] > 0)) + stack(K.fb[iso].rel, RELC) : `<p>${esc(K.fb[iso].rel_text || '')}</p>`}
<h3>化石燃料の自給率</h3><p>${FUELS.map(([k, n]) => { const d = (K.fuelbal[iso] || {})[k]; return `${n}：${d && d.cons ? (d.prod_na ? '生産なし' : nf((d.prod / d.cons) * 100) + '%') : '—'}`; }).join('　')}</p>
<h3>世界の生産上位10位に入るもの</h3>${rk.length ? `<ul class="ranks">${rk.map((x) => `<li>${esc(x)}</li>`).join('')}</ul>` : '<p class="note">このページで扱う農畜産物・化石燃料・鉱産資源・CO2排出では、上位10位に入るものはない。</p>'}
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
    else if (kind === 'm') { tab = 'm'; html = mapView(arg); }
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
    else if (t.classList.contains('fuel')) { state.fuel = t.dataset.v; rerender(); }
    else if (t.classList.contains('mineral')) { state.mineral = t.dataset.v; rerender(); }
    else if (t.id === 'tqnew') { newTable(); rerender(); }
    else if (t.id === 'tqans') { state.tq.open = !state.tq.open; rerender(); }
    else if (t.classList.contains('qz')) { const sh = t.classList.toggle('shown'); t.textContent = sh ? t.dataset.name : '？' + t.dataset.q; }
    else if (t.classList.contains('pt') && location.hash.startsWith('#t/birthdeath')) { const iso = t.dataset.iso; if (state.paths.has(iso)) state.paths.delete(iso); else state.paths.add(iso); rerender(); }
  });
  view.addEventListener('change', (ev) => {
    const t = ev.target;
    if (t.id === 'region') { state.region = t.value; rerender(); }
    else if (t.id === 'sort') { const h = location.hash; if (h.includes('export')) state.sortExport = t.value; else if (h.includes('elec')) state.sortElec = t.value; else if (h.includes('industry')) state.sortGdp = t.value; else if (h.includes('religion')) state.sortRel = t.value; else state.sortPrim = t.value; rerender(); }
    else if (t.id === 'ind') { state.ind = t.value; rerender(); }
    else if (t.id === 'tqt') { state.tqTheme = t.value; rerender(); }
    else if (t.id === 'met') { location.hash = 'm/' + t.value; }
    else if (t.id === 'csel') { location.hash = 'c/' + t.value; }
  });
  window.addEventListener('hashchange', () => { render(); window.scrollTo(0, document.querySelector('.tabs').offsetTop - 4); });
  render();
})();
