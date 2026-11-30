// 通し演習11 第6問 東南アジア（ASEAN）の地誌 — World Bank の指標と標高データ（AWS Terrain Tiles）で作成
// データ: tools/data/m11_q6_asean_wb.json（World Bank WDI、build_m11_q6_asean_data.py で 2026-11-30 取得）
//         tools/data/m11_q6_asean_dem.json（標高帯別の面積割合、build_m11_q6_asean_dem.py で作成）
//         tools/data/m11_q6/thai_relief.png（問5の図6、タイの標高段彩図、build_m11_q6_asean_thmap.py で作成）
//         SL.UEM.TOTL.ZS（失業率）は 2026-11-30 に追加取得（build_m11_q6_asean_data.py SL.UEM.TOTL.ZS）。
//         ムスリムの割合は各国の人口センサス（インドネシア2010年、マレーシア2020年、ブルネイ2021年）。kaisetsu.md に出典。
import { writeFileSync, readFileSync, mkdirSync } from 'node:fs';
import { bands } from './figs.mjs';
import { feature, mesh } from 'topojson-client';
import { geoPath, geoMercator } from 'd3-geo';
const topo50 = JSON.parse(readFileSync(new URL('./node_modules/world-atlas/countries-50m.json', import.meta.url)));
const here = new URL('.', import.meta.url).pathname;
const style = readFileSync(here + 'page_style.html', 'utf-8');
const outDir = new URL('../practice/m11_q6_asean/', import.meta.url).pathname;
mkdirSync(outDir, { recursive: true });
const W = JSON.parse(readFileSync(here + 'data/m11_q6_asean_wb.json', 'utf-8')).data;
const DEM = JSON.parse(readFileSync(here + 'data/m11_q6_asean_dem.json', 'utf-8')).countries;
const nums = ['①', '②', '③', '④', '⑤', '⑥'];
const FONT = `font-family="'Hiragino Mincho ProN','Yu Mincho','IPAMincho',serif"`;
const choices = (head, rows) => {
  let t = `<table class="ch"><tr><th></th>${rows[0].map((_, i) => `<th>${nums[i]}</th>`).join('')}</tr>`;
  head.forEach((h, r) => { t += `<tr><th>${h}</th>${rows[r].map((c) => `<td>${c}</td>`).join('')}</tr>`; });
  return t + '</table>';
};
const perm3 = (a, b, c) => [[a, a, b, b, c, c], [b, c, a, c, a, b], [c, b, c, a, b, a]];
const two2 = (h1, a, h2, b) => choices([h1, h2], [[a[0], a[0], a[1], a[1]], [b[0], b[1], b[0], b[1]]]);
const three2 = (h1, a, h2, b) => choices([h1, h2], [[a[0], a[0], a[1], a[1], a[2], a[2]], [b[0], b[1], b[0], b[1], b[0], b[1]]]);
const two3 = (h1, a, h2, b) => choices([h1, h2], [[a[0], a[0], a[0], a[1], a[1], a[1]], [b[0], b[1], b[2], b[0], b[1], b[2]]]);
const mark = (n) => `<span class="mark">${n}</span>`;
const g = (c, ind, y) => { const x = W[c]?.[ind]?.[String(y)]; if (x == null) throw new Error(`missing ${c} ${ind} ${y}`); return x; };
const f1 = (x) => x.toFixed(1);
const fmt = (n) => Math.round(n).toLocaleString('en-US');
const tbl = (head, rows) => `<table>${head.map((hr) => `<tr>${hr.map((h) => (typeof h === 'string' ? `<th>${h}</th>` : `<th colspan="${h.c || 1}" rowspan="${h.r || 1}">${h.t}</th>`)).join('')}</tr>`).join('')}${rows.map((r) => `<tr>${r.map((c, i) => (i === 0 ? `<th>${c}</th>` : `<td>${c}</td>`)).join('')}</tr>`).join('')}</table>`;
const svgOpen = (w, h) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}"><rect width="${w}" height="${h}" fill="#fff"/>`;
const txt = (x, y, s, { size = 11, anchor = 'middle', bold = false, fill = '#000' } = {}) =>
  `<text x="${x}" y="${y}" font-size="${size}" text-anchor="${anchor}" ${FONT}${bold ? ' font-weight="bold"' : ''} fill="${fill}">${s}</text>`;
const lbl = (x, y, s, size = 15) => {
  const w = s.length * size * 0.95 + 6, hh = size + 4;
  return `<rect x="${x - w / 2}" y="${y - hh + 4}" width="${w}" height="${hh}" fill="#fff" stroke="#000" stroke-width="0.8"/>` + txt(x, y, s, { size, bold: true });
};

// ---------- 問1: 図1（地図 A=ミャンマー, B=カンボジア, C=ベトナム）、図2（標高帯別の面積割合） ----------
// figs.mjs の map() を参考に、範囲外を切り取る（clipExtent）ようにした地図（ファイルを小さくするため）
function regionMap({ width, height, extent, shaded }) {
  const [[w, so], [e, n]] = extent;
  const proj = geoMercator().fitExtent([[4, 4], [width - 4, height - 4]], { type: 'MultiPoint', coordinates: [[w, so], [e, n], [w, n], [e, so]] });
  proj.clipExtent([[-2, -2], [width + 2, height + 2]]);
  const path = geoPath(proj).digits(1);
  const fillOf = new Map(shaded.map((x) => [x.id, x.fill]));
  let o = svgOpen(width, height);
  for (const f of feature(topo50, topo50.objects.countries).features) {
    const d = path(f);
    if (d) o += `<path d="${d}" fill="${fillOf.get(f.id) || '#e6e6e6'}" stroke="none"/>`;
  }
  o += `<path d="${path(mesh(topo50, topo50.objects.countries, (a, b) => a !== b))}" fill="none" stroke="#333" stroke-width="0.6"/>`;
  for (const x of shaded) { const [px, py] = proj(x.at); o += lbl(px, py, x.label, x.label.length > 1 ? 13 : 15); }
  return o + `<rect width="${width}" height="${height}" fill="none" stroke="#000"/></svg>`;
}
const fig1 = regionMap({
  width: 460, height: 470, extent: [[91.5, 7.5], [110.5, 28.8]],
  shaded: [
    { id: '104', fill: '#9a9a9a', label: 'A', at: [95.6, 21.0] },
    { id: '116', fill: '#9a9a9a', label: 'B', at: [104.9, 12.7] },
    { id: '704', fill: '#9a9a9a', label: 'C', at: [107.6, 14.2] },
    { id: '764', fill: '#e6e6e6', label: 'タイ', at: [100.9, 15.4] },
  ],
});
// ア=カンボジア, イ=ベトナム, ウ=ミャンマー（正解 A=ウ, B=ア, C=イ → ⑤）
const band = (iso) => { const s = DEM[iso].shares; return [s[0], s[1], s[2] + s[3], s[4], s[5]].map((v) => v.toFixed(1)); };
const fig2 = bands({
  width: 620,
  legend: ['5m未満', '5〜100m', '100〜500m', '500〜1000m', '1000m以上'],
  fills: ['#ffffff', '#dddddd', '#aaaaaa', '#777777', '#333333'],
  rows: [{ name: 'タイ', values: band('THA') }, { name: 'ア', values: band('KHM') }, { name: 'イ', values: band('VNM') }, { name: 'ウ', values: band('MMR') }],
});

// ---------- 問2: 図3（第2次産業就業者の割合の推移）、表1 ----------
const years = []; for (let y = 1991; y <= 2023; y++) years.push(y);
function lineFig() {
  const width = 620, height = 300, L = 50, R = 104, T = 26, B = 40, yMax = 40;
  const x = (v) => L + ((v - 1991) / (2023 - 1991)) * (width - L - R);
  const y = (v) => height - B - (v / yMax) * (height - T - B);
  let s = svgOpen(width, height);
  for (let v = 0; v <= yMax; v += 10) {
    s += `<line x1="${L}" y1="${y(v)}" x2="${width - R}" y2="${y(v)}" stroke="${v === 0 ? '#000' : '#ccc'}" stroke-width="${v === 0 ? 1 : 0.6}"/>` + txt(L - 6, y(v) + 4, v, { anchor: 'end' });
  }
  s += `<line x1="${L}" y1="${y(0)}" x2="${L}" y2="${y(yMax)}" stroke="#000"/>` + txt(L - 6, T - 10, '（%）', { anchor: 'end' });
  for (const v of [1991, 1995, 2000, 2005, 2010, 2015, 2020, 2023]) s += `<line x1="${x(v)}" y1="${y(0)}" x2="${x(v)}" y2="${y(0) + 4}" stroke="#000"/>` + txt(x(v), y(0) + 18, v);
  s += txt(width - R + 30, y(0) + 18, '（年）', { anchor: 'start' });
  const ser = [
    ['日本', 'JPN', '', 9], ['マレーシア', 'MYS', '8 3', 5], ['ベトナム', 'VNM', '2 3', 0], ['カンボジア', 'KHM', '10 3 2 3', -6],
  ];
  for (const [name, c, dash, dy] of ser) {
    const vals = years.map((yy) => g(c, 'SL.IND.EMPL.ZS', yy));
    s += `<polyline points="${years.map((yy, i) => `${x(yy).toFixed(1)},${y(vals[i]).toFixed(1)}`).join(' ')}" fill="none" stroke="#000" stroke-width="${c === 'JPN' ? 2.6 : 2}" stroke-dasharray="${dash}"/>`;
    s += txt(width - R + 6, y(vals[vals.length - 1]) + 4 + dy, name, { size: 12, anchor: 'start', bold: true });
  }
  return s + '</svg>';
}
const fdiAvg = (c) => { let t = 0; for (let yy = 2019; yy <= 2023; yy++) t += g(c, 'BX.KLT.DINV.WD.GD.ZS', yy); return t / 5; };
// 就業者数＝労働力人口×(1−失業率)（いずれもILOの推計値）
const emp = (c) => g(c, 'SL.TLF.TOTL.IN', 2023) * (1 - g(c, 'SL.UEM.TOTL.ZS', 2023) / 100);
const table1 = tbl([['', '就業者数<br>2023年（万人）', '直接投資の受け入れ額の<br>対GDP比（%）']],
  [['マレーシア', 'MYS'], ['ベトナム', 'VNM'], ['カンボジア', 'KHM']].map(([n, c]) => [n, fmt(emp(c) / 1e4), f1(fdiAvg(c))]));

// ---------- 問3: 図4（穀物の収量×1人当たり穀物生産量、1990年→2022年） ----------
// ア=フィリピン, イ=カンボジア, ウ=ベトナム, エ=タイ（カンボジアとタイを問う。正解 イ・エ → ②）
const q3 = [['ア', 'PHL'], ['イ', 'KHM'], ['ウ', 'VNM'], ['エ', 'THA']];
const cer = (c, yy) => ({ yld: g(c, 'AG.YLD.CREL.KG', yy) / 1000, pc: (g(c, 'AG.PRD.CREL.MT', yy) / g(c, 'SP.POP.TOTL', yy)) * 1000 });
const arrowDefs = `<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#000"/></marker></defs>`;
function fig4() {
  const width = 560, height = 380, L = 62, R = 20, T = 24, B = 48, xMin = 1, xMax = 7, yMax = 900;
  const x = (v) => L + ((v - xMin) / (xMax - xMin)) * (width - L - R);
  const y = (v) => height - B - (v / yMax) * (height - T - B);
  let s = svgOpen(width, height) + arrowDefs;
  for (let v = 0; v <= yMax; v += 100) s += `<line x1="${L}" y1="${y(v)}" x2="${width - R}" y2="${y(v)}" stroke="${v ? '#ddd' : '#000'}"/>` + txt(L - 6, y(v) + 4, v, { anchor: 'end' });
  for (let v = xMin; v <= xMax; v += 1) s += `<line x1="${x(v)}" y1="${T}" x2="${x(v)}" y2="${y(0)}" stroke="${v === xMin ? '#000' : '#ddd'}"/>` + txt(x(v), y(0) + 16, v);
  s += txt(L + (width - L - R) / 2, height - 12, '穀物の単位面積当たり収量（トン/ha）', { size: 12 });
  s += txt(L - 6, T - 9, '（kg）', { anchor: 'end' });
  s += `<text x="16" y="${T + (height - T - B) / 2}" font-size="12" text-anchor="middle" ${FONT} transform="rotate(-90 16 ${T + (height - T - B) / 2})">1人当たり穀物生産量</text>`;
  const off = { THA: [8, 18, 'start'], PHL: [12, 5, 'start'], KHM: [0, -12, 'middle'], VNM: [10, -8, 'start'] };
  for (const [nm, c] of q3) {
    const a = cer(c, 1990), b = cer(c, 2022);
    s += `<circle cx="${x(a.yld)}" cy="${y(a.pc)}" r="4" fill="#fff" stroke="#000" stroke-width="1.4"/>`;
    s += `<line x1="${x(a.yld)}" y1="${y(a.pc)}" x2="${x(b.yld)}" y2="${y(b.pc)}" stroke="#000" stroke-width="1.6" marker-end="url(#ah)"/>`;
    s += `<circle cx="${x(b.yld)}" cy="${y(b.pc)}" r="3.5" fill="#000"/>`;
    const [dx, dy, an] = off[c];
    s += txt(x(b.yld) + dx, y(b.pc) + dy, nm, { size: 15, anchor: an, bold: true });
  }
  // 凡例
  s += `<rect x="${width - R - 170}" y="${y(900) + 6}" width="164" height="28" fill="#fff" stroke="#000" stroke-width="0.6"/>`;
  s += `<circle cx="${width - R - 158}" cy="${y(900) + 20}" r="4" fill="#fff" stroke="#000" stroke-width="1.4"/>` + txt(width - R - 150, y(900) + 24, '1990年', { anchor: 'start' });
  s += `<circle cx="${width - R - 90}" cy="${y(900) + 20}" r="3.5" fill="#000"/>` + txt(width - R - 82, y(900) + 24, '2022年', { anchor: 'start' });
  return s + '</svg>';
}
// 表2: 穀物の生産量（2022年のみ。2時点を出すと人口の伸びが逆算でき、問5の表と結びつくため）
const table2 = tbl([['', '穀物の生産量<br>2022年（万トン）']], q3.map(([n, c]) => [n, fmt(g(c, 'AG.PRD.CREL.MT', 2022) / 1e4)]));

// ---------- 問4: 図5（1人当たりGDP×アルコール消費量、2000年→2019年）、表2（ムスリムの割合） ----------
// ア=ベトナム, イ=フィリピン, ウ=ラオス（ベトナムを問う。正解 f・ア → ①）。マレーシアは名前つき（会話文で扱う）
const q4 = [['日本', 'JPN'], ['タイ', 'THA'], ['インドネシア', 'IDN'], ['マレーシア', 'MYS'], ['ブルネイ', 'BRN'], ['ア', 'VNM'], ['イ', 'PHL'], ['ウ', 'LAO']];
function fig5() {
  // 上段: 消費量の多い国（縦軸 2〜12L）、下段: 1L未満の国（縦軸を拡大して 0〜1L）。横軸は共通の対数目盛
  const width = 600, L = 54, R = 24, lx0 = Math.log10(200), lx1 = Math.log10(100000);
  const x = (v) => L + ((Math.log10(v) - lx0) / (lx1 - lx0)) * (width - L - R);
  const P1 = { top: 30, h: 250, lo: 2, hi: 12, step: 2 }, P2 = { top: 340, h: 130, lo: 0, hi: 1, step: 0.2 };
  const height = P2.top + P2.h + 52;
  const yy = (P, v) => P.top + P.h - ((v - P.lo) / (P.hi - P.lo)) * P.h;
  let s = svgOpen(width, height) + arrowDefs;
  const panel = (P, title) => {
    for (let v = P.lo; v <= P.hi + 1e-9; v += P.step) {
      const vv = Math.round(v * 10) / 10;
      s += `<line x1="${L}" y1="${yy(P, vv)}" x2="${width - R}" y2="${yy(P, vv)}" stroke="${vv === P.lo ? '#000' : '#ddd'}"/>` + txt(L - 6, yy(P, vv) + 4, P.step < 1 ? vv.toFixed(1) : vv, { anchor: 'end' });
    }
    for (const v of [200, 500, 1000, 2000, 5000, 10000, 20000, 50000, 100000]) s += `<line x1="${x(v)}" y1="${P.top}" x2="${x(v)}" y2="${yy(P, P.lo)}" stroke="${v === 200 ? '#000' : '#ddd'}"/>` + txt(x(v), yy(P, P.lo) + 16, fmt(v), { size: 10 });
    s += `<rect x="${L}" y="${P.top}" width="${width - L - R}" height="${P.h}" fill="none" stroke="#000" stroke-width="0.8"/>`;
    s += txt(L + 4, P.top - 8, title, { size: 12, anchor: 'start' });
    s += txt(L - 6, P.top - 8, '（L）', { anchor: 'end', size: 10 });
  };
  panel(P1, '消費量の多い国');
  panel(P2, '消費量が1L未満の国（縦軸を拡大）');
  s += txt(L + (width - L - R) / 2, height - 12, '1人当たりGDP（ドル、対数目盛）', { size: 12 });
  const midY = (P1.top + P2.top + P2.h) / 2;
  s += `<text x="14" y="${midY}" font-size="12" text-anchor="middle" ${FONT} transform="rotate(-90 14 ${midY})">1人当たりアルコール消費量</text>`;
  const off = { JPN: [0, 22, 'middle'], THA: [10, 5, 'start'], IDN: ['mid', -10, 'middle'], MYS: ['mid', -12, 'middle'], BRN: [8, 16, 'start'], VNM: [10, 5, 'start'], PHL: [10, 14, 'start'], LAO: [10, 6, 'start'] };
  for (const [nm, c] of q4) {
    const a = { gx: g(c, 'NY.GDP.PCAP.CD', 2000), al: g(c, 'SH.ALC.PCAP.LI', 2000) }, b = { gx: g(c, 'NY.GDP.PCAP.CD', 2019), al: g(c, 'SH.ALC.PCAP.LI', 2019) };
    const P = b.al < 1 ? P2 : P1;
    if (a.al < P.lo || a.al > P.hi || b.al > P.hi) throw new Error('out of panel ' + c);
    s += `<circle cx="${x(a.gx)}" cy="${yy(P, a.al)}" r="4" fill="#fff" stroke="#000" stroke-width="1.4"/>`;
    s += `<line x1="${x(a.gx)}" y1="${yy(P, a.al)}" x2="${x(b.gx)}" y2="${yy(P, b.al)}" stroke="#000" stroke-width="1.6" marker-end="url(#ah)"/>`;
    s += `<circle cx="${x(b.gx)}" cy="${yy(P, b.al)}" r="3.5" fill="#000"/>`;
    const [dx, dy, an] = off[c];
    const lx = dx === 'mid' ? x(Math.sqrt(a.gx * b.gx)) : x(b.gx) + dx;
    const ly = dx === 'mid' ? yy(P, (a.al + b.al) / 2) : yy(P, b.al);
    s += txt(lx, ly + dy, nm, { size: nm.length === 1 ? 15 : 12, anchor: an, bold: true });
  }
  const ly0 = P1.top + 6;
  s += `<rect x="${width - R - 170}" y="${ly0}" width="164" height="28" fill="#fff" stroke="#000" stroke-width="0.6"/>`;
  s += `<circle cx="${width - R - 158}" cy="${ly0 + 14}" r="4" fill="#fff" stroke="#000" stroke-width="1.4"/>` + txt(width - R - 150, ly0 + 18, '2000年', { anchor: 'start' });
  s += `<circle cx="${width - R - 90}" cy="${ly0 + 14}" r="3.5" fill="#000"/>` + txt(width - R - 82, ly0 + 18, '2019年', { anchor: 'start' });
  return s + '</svg>';
}
const MUSLIM = [['インドネシア', '87.2', '2010年'], ['マレーシア', '63.5', '2020年'], ['ブルネイ', '82.1', '2021年']];
const table3 = tbl([['', 'ムスリム（イスラム教徒）の割合（%）', '調査年']], MUSLIM.map((r) => [...r]));

// ---------- 問5: 表4（タイ）。総人口は実数ではなく指数で示す（問3でタイの人口を逆算して照合できないように） ----------
const T5 = { pop: [g('THA', 'SP.POP.TOTL', 1990), g('THA', 'SP.POP.TOTL', 2015)], urb: [g('THA', 'SP.URB.TOTL.IN.ZS', 1990), g('THA', 'SP.URB.TOTL.IN.ZS', 2015)], el5: [g('THA', 'EN.POP.EL5M.ZS', 1990), g('THA', 'EN.POP.EL5M.ZS', 2015)] };
const T5idx = Math.round((T5.pop[1] / T5.pop[0]) * 100);
// 図6: タイの標高段彩図（build_m11_q6_asean_thmap.py で作った画像に、凡例と縮尺を重ねる）。周りの国は斜線で標高を示さない
const RELIEF = JSON.parse(readFileSync(here + 'data/m11_q6/thai_relief.json', 'utf-8'));
const reliefB64 = readFileSync(here + 'data/m11_q6/thai_relief.png').toString('base64');
function fig6() {
  const [iw, ih] = RELIEF.image_px, sc = 0.5, mw = iw * sc, mh = ih * sc;
  const [w0, s0, e0, n0] = RELIEF.extent;
  const merc = (la) => Math.log(Math.tan(Math.PI / 4 + (la * Math.PI) / 360));
  const pxDeg = mw / (e0 - w0);
  const X = (lo) => (lo - w0) * pxDeg, Y = (la) => ((merc(n0) - merc(la)) * 180 / Math.PI) * pxDeg;
  const width = mw + 170, height = mh;
  let s = svgOpen(width, height);
  s += `<defs><pattern id="hatch6" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="7" height="7" fill="#fff"/><line x1="0" y1="0" x2="0" y2="7" stroke="#aaa" stroke-width="1.4"/></pattern></defs>`;
  s += `<image href="data:image/png;base64,${reliefB64}" x="0" y="0" width="${mw}" height="${mh}"/>`;
  s += `<rect x="0" y="0" width="${mw}" height="${mh}" fill="none" stroke="#000"/>`;
  // 縮尺（北緯10度付近）
  const km = 200, la = 10, bx = X(101.3), by = Y(la);
  const bl = (km / (111.32 * Math.cos((la * Math.PI) / 180))) * pxDeg;
  s += `<line x1="${bx}" y1="${by}" x2="${bx + bl}" y2="${by}" stroke="#000" stroke-width="2"/><line x1="${bx}" y1="${by - 4}" x2="${bx}" y2="${by + 4}" stroke="#000"/><line x1="${bx + bl}" y1="${by - 4}" x2="${bx + bl}" y2="${by + 4}" stroke="#000"/>`;
  s += txt(bx, by - 8, '0', { size: 10 }) + txt(bx + bl, by - 8, '200km', { size: 10 });
  // 方位
  const nx = X(105.3), ny = Y(7.0);
  s += `<path d="M${nx},${ny - 22} L${nx - 6},${ny} L${nx},${ny - 6} L${nx + 6},${ny} z" fill="#000"/>` + txt(nx, ny - 26, 'N', { size: 11, bold: true });
  // 凡例
  const items = [['5m未満', 'rgb(0,0,0)'], ['5〜100m', 'rgb(236,236,236)'], ['100〜200m', 'rgb(200,200,200)'], ['200〜500m', 'rgb(150,150,150)'], ['500m以上', 'rgb(95,95,95)'], ['タイ以外の国', 'url(#hatch6)']];
  const lx = mw + 16; let ly = 30;
  s += txt(lx, ly - 10, '標高', { size: 12, anchor: 'start', bold: true });
  for (const [t, f] of items) {
    if (t === 'タイ以外の国') ly += 10;
    s += `<rect x="${lx}" y="${ly}" width="22" height="14" fill="${f}" stroke="#000" stroke-width="0.6"/>` + txt(lx + 30, ly + 12, t, { size: 11.5, anchor: 'start' });
    ly += 24;
  }
  return s + '</svg>';
}
const table4 = tbl([['', '1990年', '2015年']], [
  ['総人口（1990年＝100とした指数）', '100', String(T5idx)],
  ['都市人口率（%）', f1(T5.urb[0]), f1(T5.urb[1])],
  ['標高5m未満の地域に住む人口の割合（%）', f1(T5.el5[0]), f1(T5.el5[1])],
]);

const P = `
<h1>第6問　東南アジアの地誌（配点 17）</h1>
<p class="meta">解答番号 26 〜 30 ／ 目標 10分 ／ 通し演習11</p>
<p class="lead">東南アジアの国々は，東南アジア諸国連合（ASEAN）を結成し，経済的な結びつきを強めてきた。東南アジアに関する次の問い（問1〜5）に答えよ。</p>

<section>
<p><span class="q">問1</span>　次の図1中のA〜Cは，東南アジア大陸部の国を示したものである。また，後の図2は，タイとA〜Cのいずれかであるア〜ウについて，国土面積に占める標高帯別の面積の割合を示したものである。A〜Cとア〜ウとの正しい組合せを，後の①〜⑥のうちから一つ選べ。${mark(26)}</p>
<p class="figtitle">図1</p>${fig1}
<p class="figtitle">図2</p>${fig2}
<p class="src">AWS Terrain Tiles の標高データ（約600m四方の画素）を Natural Earth の国境で切り出し，画素ごとの面積で重みをつけて集計した。標高データは植生などの高さを含むことがあるため，低地の割合は実際より小さく出る場合がある。四捨五入のため，合計が100%にならない場合がある。</p>
${choices(['A', 'B', 'C'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問2</span>　東南アジアでは，外国企業の進出とともに工業化が進んできた。次の図3は，日本とマレーシア，ベトナム，カンボジアについて，就業者に占める第2次産業（鉱業，製造業，建設業など）の就業者の割合の推移を示したものであり，後の表1は，3か国の就業者数と，外国からの直接投資の受け入れ額の対GDP比を示したものである。図3と表1をもとに東南アジアの工業化についてまとめた後の文章中の下線部①〜④のうちから，<b>適当でないもの</b>を一つ選べ。${mark(27)}</p>
<p class="figtitle">図3</p>${lineFig()}
<p class="src">ILOの推計値。World Bank資料により作成。</p>
<p class="figtitle">表1</p>${table1}
<p class="src">就業者数は，労働力人口から失業者を除いた値（ILOの推計値）。直接投資の受け入れ額の対GDP比は2019〜2023年の平均値。World Bank資料により作成。</p>
<div class="memo">図3をみると，①<u>マレーシアでは，1991年には第2次産業の就業者の割合が日本とほぼ同じであったが，2000年代以降は低下し，2023年には日本との差が3ポイント未満になっている</u>。一方，②<u>ベトナムとカンボジアでは，1991年には割合が1割に満たなかったが，2023年にはいずれも日本を上回っている</u>。表1もあわせて考えると，③<u>2023年の第2次産業の就業者数は，ベトナムがマレーシアの約5倍に達する一方，カンボジアはマレーシアを下回っている</u>。また，④<u>カンボジアは，直接投資の受け入れ額の対GDP比が3か国の中で最も高く，外国企業が進出した縫製工場などが雇用の場となっている</u>。</div>
</section>

<section>
<p><span class="q">問3</span>　東南アジアの多くの国では，米を中心に穀物の生産が増えてきた。次の図4は，タイ，ベトナム，カンボジア，フィリピンについて，穀物の単位面積当たり収量と，1人当たり穀物生産量の変化を示したものであり，後の表2は，4か国の穀物の生産量を示したものである。図4と表2中のア〜エは，4か国のいずれかである。カンボジアとタイに該当するものの組合せとして最も適当なものを，後の①〜⑥のうちから一つ選べ。${mark(28)}</p>
<p class="figtitle">図4</p>${fig4()}
<p class="src">穀物には米のほか，トウモロコシなどを含む。1人当たり穀物生産量は，穀物の生産量を総人口で割った値。</p>
<p class="figtitle">表2</p>${table2}
<p class="src">World Bank資料（FAOの統計）により作成。</p>
${choices(['カンボジア', 'タイ'], [['イ', 'イ', 'ウ', 'ウ', 'エ', 'エ'], ['ウ', 'エ', 'イ', 'エ', 'イ', 'ウ']])}
</section>

<section>
<p><span class="q">問4</span>　東南アジアには，さまざまな宗教を信仰する人々が暮らしている。次の図5は，東南アジアのいくつかの国と日本について，1人当たりGDPと，15歳以上の人口1人当たりのアルコール消費量（純アルコール換算）の変化を示したものであり，ア〜ウは，フィリピン，ベトナム，ラオスのいずれかである。また，後の表3は，インドネシア，マレーシア，ブルネイの人口に占めるムスリム（イスラム教徒）の割合を示したものである。図5と表3をもとにした後の会話文中の空欄ｘに当てはまる文と，ベトナムに該当するものとの組合せとして最も適当なものを，後の①〜⑥のうちから一つ選べ。${mark(29)}</p>
<p class="figtitle">図5</p>${fig5()}
<p class="src">アルコール消費量は，統計に記録されない消費の推計を含む。WHOの推計値。<br>World Bank資料により作成。</p>
<p class="figtitle">表3</p>${table3}
<p class="src">各国の人口センサスにより作成。</p>
<div class="memo">
<b>ミキ</b>：インドネシア，マレーシア，ブルネイは，ムスリムが人口の多数を占める国で，図5ではどの国もアルコールの消費量がとても少ないね。<br>
<b>ソウ</b>：でも，その中でも差があって，マレーシアの消費量はインドネシアよりも多いよ。これは，（　ｘ　）と考えられるね。
</div>
<p>ｆ　マレーシアでは，華人やインド系の人々など，イスラーム以外の宗教を信仰する人々の割合が高いから<br>
ｇ　表3の3か国では，1人当たりGDPの高い国ほど消費量が多く，マレーシアの1人当たりGDPはインドネシアより高いから</p>
${two3('ｘ', ['ｆ', 'ｇ'], 'ベトナム', ['ア', 'イ', 'ウ'])}
</section>

<section>
<p><span class="q">問5</span>　タイの人口分布の変化について，ミキさんとソウさんが次の表4と図6を見ながら話している。表4はタイの人口に関する指標を，図6はタイの標高を示したものである。会話文中の空欄Ａには語句カ〜クのいずれか，空欄Ｂには文ｆかｇのいずれかが当てはまる。空欄Ａ・Ｂに当てはまるものの組合せとして最も適当なものを，後の①〜⑥のうちから一つ選べ。${mark(30)}</p>
<p class="figtitle">表4</p>${table4}
<p class="src">都市人口率はタイの定義による。標高5m未満の地域に住む人口の割合は，CIESIN（コロンビア大学）の推計値。<br>World Bank資料により作成。</p>
<p class="figtitle">図6</p>${fig6()}
<p class="src">AWS Terrain Tiles の標高データ（約600m四方の画素）と Natural Earth の国境データにより作成。標高データは植生や建物などの高さを含むことがある。タイ以外の国の標高は示していない。</p>
<div class="memo">
<b>ミキ</b>：表4から計算すると，タイで標高5m未満の地域に住む人の数は，1990年から2015年にかけて約（　Ａ　）になったことが分かるね。<br>
<b>ソウ</b>：図6をみると，標高5m未満の土地は国土のごく一部だね。そこにこれだけ人が集まるようになったのは，（　Ｂ　）からだと考えられるよ。
</div>
<p>Ａ　カ　1.3倍　　キ　1.9倍　　ク　2.5倍<br>
Ｂ　ｆ　都市に住む人口が3倍以上に増え，首都を中心とする大都市圏が，河口付近の低平な三角州に広がった<br>
　　ｇ　農村に住む人口は減ったものの，コラート高原を流れる河川沿いの低平な氾濫原で水田の開発が進み，農村から多くの人々が移り住んだ</p>
${three2('Ａ', ['カ', 'キ', 'ク'], 'Ｂ', ['ｆ', 'ｇ'])}
</section>
<p class="src" style="margin-top:32px">統計の出典：World Bank, World Development Indicators（2026年11月取得）。ムスリムの割合：インドネシア中央統計庁（2010年人口センサス），マレーシア統計局（2020年人口センサス），ブルネイ経済計画統計局（2021年人口センサス）。標高：AWS Terrain Tiles。地図：Natural Earth（world-atlas）。</p>`;

const html = `<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>通し演習11 第6問 東南アジア</title>
${style}
<style>u{text-decoration:none;border-bottom:1.5px solid #000}</style>
</head><body><main>${P}</main></body></html>`;
writeFileSync(outDir + 'index.html', html);
console.log('wrote', (html.length / 1024).toFixed(0), 'KB');
// 確認用の値
console.log('Q1', ['THA', 'KHM', 'VNM', 'MMR'].map((c) => c + ':' + band(c).join('/')).join('  '));
console.log('Q3', q3.map(([n, c]) => `${n}${c} ${cer(c, 1990).yld.toFixed(2)},${cer(c, 1990).pc.toFixed(0)} -> ${cer(c, 2022).yld.toFixed(2)},${cer(c, 2022).pc.toFixed(0)}`).join(' | '));
console.log('Q2 FDI', ['MYS', 'VNM', 'KHM'].map((c) => c + fdiAvg(c).toFixed(2)).join(' '), 'ind2023', ['MYS', 'VNM', 'KHM'].map((c) => (g(c, 'SL.TLF.TOTL.IN', 2023) * g(c, 'SL.IND.EMPL.ZS', 2023) / 100 / 1e4).toFixed(0)).join(' '));
console.log('Q2 emp', ['MYS', 'VNM', 'KHM'].map((c) => c + (emp(c) / 1e4).toFixed(0) + '/ind' + (emp(c) * g(c, 'SL.IND.EMPL.ZS', 2023) / 100 / 1e4).toFixed(0)).join(' '), 'VNM/MYS', (emp('VNM') * g('VNM', 'SL.IND.EMPL.ZS', 2023) / (emp('MYS') * g('MYS', 'SL.IND.EMPL.ZS', 2023))).toFixed(2));
console.log('Q3 prod2022', q3.map(([n, c]) => n + c + ' ' + (g(c, 'AG.PRD.CREL.MT', 2022) / 1e4).toFixed(0) + ' pop(derived)' + (g(c, 'AG.PRD.CREL.MT', 2022) / cer(c, 2022).pc * 1000 / 1e4).toFixed(0)).join(' | '));
const i5 = [100, T5idx];
console.log('Q5 idx', T5idx, 'A', ((T5idx * T5.el5[1]) / (100 * T5.el5[0])).toFixed(3), 'share', (T5.el5[1] / T5.el5[0]).toFixed(3), 'urban', i5.map((p, i) => (p * T5.urb[i] / 100).toFixed(1)).join('->'), 'rural', i5.map((p, i) => (p * (100 - T5.urb[i]) / 100).toFixed(1)).join('->'));
