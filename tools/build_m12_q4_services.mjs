// 通し演習12 第4問 商業・サービス業の立地と情報化
// データ: tools/data/m12_q4_services.json
//   'wb'    … World Bank WDI（tools/build_m12_q4_services_data.py が取得）
//   'estat' … e-Stat（商業動態統計・経済センサス・国勢調査・統計GIS。tools/build_m12_q4_services_estat.py が取得）
//   'gsi'   … 国土地理院ベクトルタイル（図4の高速道路・鉄道・IC・熊本市役所。tools/build_m12_q4_services_gsi.py が取得）
import { writeFileSync, readFileSync, mkdirSync } from 'node:fs';
const here = new URL('.', import.meta.url).pathname;
const style = readFileSync(here + 'page_style.html', 'utf-8');
const outDir = new URL('../practice/m12_q4_services/', import.meta.url).pathname;
mkdirSync(outDir, { recursive: true });
const J = JSON.parse(readFileSync(here + 'data/m12_q4_services.json', 'utf-8'));
const W = J.wb, E = J.estat;
const nums = ['①', '②', '③', '④', '⑤', '⑥'];
const FONT = `font-family="'Hiragino Mincho ProN','Yu Mincho','IPAMincho',serif"`;
const choices = (head, rows) => {
  let t = `<table class="ch"><tr><th></th>${rows[0].map((_, i) => `<th>${nums[i]}</th>`).join('')}</tr>`;
  head.forEach((h, r) => { t += `<tr><th>${h}</th>${rows[r].map((c) => `<td>${c}</td>`).join('')}</tr>`; });
  return t + '</table>';
};
const perm3 = (a, b, c) => [[a, a, b, b, c, c], [b, c, a, c, a, b], [c, b, c, a, b, a]];
const two2 = (h1, a, h2, b) => choices([h1, h2], [[a[0], a[0], a[1], a[1]], [b[0], b[1], b[0], b[1]]]);
const mark = (n) => `<span class="mark">${n}</span>`;
const g = (c, k, y) => { const x = W[c]?.[k]?.[String(y)]; if (x == null) throw new Error(`missing ${c} ${k} ${y}`); return x; };
const f1 = (x) => x.toFixed(1);
const tbl = (head, rows, cls = '') => `<table${cls ? ` class="${cls}"` : ''}><tr>${head.map((h) => `<th>${h}</th>`).join('')}</tr>${rows.map((r) => `<tr>${r.map((c, i) => (i === 0 ? `<th>${c}</th>` : `<td>${c}</td>`)).join('')}</tr>`).join('')}</table>`;
const svgOpen = (w, h) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}"><rect width="${w}" height="${h}" fill="#fff"/>`;
const txt = (x, y, s, { size = 11, anchor = 'middle', bold = false, fill = '#000' } = {}) =>
  `<text x="${x}" y="${y}" font-size="${size}" text-anchor="${anchor}" ${FONT}${bold ? ' font-weight="bold"' : ''} fill="${fill}">${s}</text>`;
const lbl = (x, y, s, size = 15) => {
  const w = s.length * size * 0.95 + 6, hh = size + 4;
  return `<rect x="${x - w / 2}" y="${y - hh + 4}" width="${w}" height="${hh}" fill="#fff" opacity="0.9"/>` + txt(x, y, s, { size, bold: true });
};
const range = (a, b) => Array.from({ length: b - a + 1 }, (_, i) => a + i);

// 折れ線グラフ（白黒、線の種類で区別）。series: [{name, values:[...], style:{dash, width, color, marker}}]
function lines({ xs, series, yMin = 0, yMax, yStep, yUnit, width = 600, height = 330, legend = null, endLabels = false, xTick = 5 }) {
  const L = 52, R = endLabels ? 46 : 20, T = 30, B = 36;
  const w = width - L - R, h = height - T - B;
  const x = (v) => L + ((v - xs[0]) / (xs[xs.length - 1] - xs[0])) * w;
  const y = (v) => T + h - ((v - yMin) / (yMax - yMin)) * h;
  let o = svgOpen(width, height);
  for (let v = yMin; v <= yMax + 1e-9; v += yStep) o += `<line x1="${L}" y1="${y(v)}" x2="${L + w}" y2="${y(v)}" stroke="${v === yMin ? '#000' : '#ddd'}"/>` + txt(L - 6, y(v) + 4, v, { anchor: 'end' });
  for (const v of xs) {
    if ((v - xs[0]) % xTick && v !== xs[xs.length - 1]) continue;
    o += `<line x1="${x(v)}" y1="${y(yMin)}" x2="${x(v)}" y2="${y(yMin) + 4}" stroke="#000"/>` + txt(x(v), y(yMin) + 17, v);
  }
  o += `<rect x="${L}" y="${T}" width="${w}" height="${h}" fill="none" stroke="#000"/>`;
  o += txt(L - 4, T - 10, yUnit, { anchor: 'end' }) + txt(L + w, y(yMin) + 32, '（年）', { anchor: 'end' });
  const markerShape = (m, cx, cy) => {
    if (m === 'circle') return `<circle cx="${cx}" cy="${cy}" r="3" fill="#fff" stroke="#000" stroke-width="1.2"/>`;
    if (m === 'square') return `<rect x="${cx - 3}" y="${cy - 3}" width="6" height="6" fill="#000"/>`;
    if (m === 'tri') return `<path d="M${cx},${cy - 3.8} L${cx + 3.6},${cy + 2.8} L${cx - 3.6},${cy + 2.8} z" fill="#fff" stroke="#000" stroke-width="1.1"/>`;
    return '';
  };
  for (const s of series) {
    const st = s.style || {};
    const pts = xs.map((v, i) => [x(v), y(s.values[i])]);
    o += `<polyline points="${pts.map((p) => p.join(',')).join(' ')}" fill="none" stroke="${st.color || '#000'}" stroke-width="${st.width || 1.8}" stroke-dasharray="${st.dash || ''}"/>`;
    if (st.marker) pts.forEach(([cx, cy], i) => { if (i % (st.every || 1) === 0 || i === pts.length - 1) o += markerShape(st.marker, cx, cy); });
    if (endLabels) o += lbl(L + w + 22, pts[pts.length - 1][1] + 5 + (s.dy || 0), s.name, 14);
  }
  if (legend) {
    const [lx, ly] = legend.at;
    const rowH = 18, bw = legend.w || 150;
    o += `<rect x="${lx}" y="${ly}" width="${bw}" height="${series.length * rowH + 8}" fill="#fff" stroke="#000" stroke-width="0.8"/>`;
    series.forEach((s, i) => {
      const st = s.style || {}, yy = ly + 13 + i * rowH;
      o += `<line x1="${lx + 8}" y1="${yy}" x2="${lx + 48}" y2="${yy}" stroke="${st.color || '#000'}" stroke-width="${st.width || 1.8}" stroke-dasharray="${st.dash || ''}"/>`;
      if (st.marker) o += markerShape(st.marker, lx + 28, yy);
      o += txt(lx + 56, yy + 4, s.name, { anchor: 'start', size: 12, bold: s.name.length === 1 });
    });
  }
  return o + '</svg>';
}

// ---------- 問1: サービス輸出額に占めるICTサービスの割合（2005〜2023年）＋サービス輸出額 ----------
// ①イスラエル ②中国 ③インド ④ウクライナ（正解 ③）
const Q1 = [['①', 'ISR'], ['②', 'CHN'], ['③', 'IND'], ['④', 'UKR']];
const Y1 = range(2005, 2023);
const ST1 = { ISR: { dash: '', marker: 'circle', every: 2 }, CHN: { dash: '6 4' }, IND: { dash: '', width: 2.6 }, UKR: { dash: '2 3', width: 2.2 } };
const DY1 = { ISR: 0, CHN: 0, IND: 0, UKR: 2 };
const fig1 = lines({
  xs: Y1, yMin: 0, yMax: 70, yStep: 10, yUnit: '(%)', endLabels: true, width: 600, height: 330,
  series: Q1.map(([s, c]) => ({ name: s, values: Y1.map((y) => g(c, 'BX.GSR.CCIS.ZS', y)), style: ST1[c], dy: DY1[c] })),
});
const okD = (c, y) => Math.round(g(c, 'BX.GSR.NFSV.CD', y) / 1e8).toLocaleString('en-US');

// ---------- 問2: 1人当たりGDPの推移（2000〜2024年）＋就業者の産業別割合 ----------
// ア=サウジアラビア, イ=スペイン, ウ=韓国（正解 ⑤: 韓国=ウ, サウジアラビア=ア, スペイン=イ）
const Q2 = [['日本', 'JPN'], ['ア', 'SAU'], ['イ', 'ESP'], ['ウ', 'KOR']];
const Y2 = range(2000, 2024);
const ST2 = { JPN: { color: '#999', width: 4 }, SAU: { dash: '', marker: 'circle', every: 2 }, ESP: { dash: '7 4' }, KOR: { dash: '2 3', width: 2.3 } };
const fig2 = lines({
  xs: Y2, yMin: 0, yMax: 50, yStep: 10, yUnit: '(千ドル)', width: 600, height: 320,
  series: Q2.map(([s, c]) => ({ name: s, values: Y2.map((y) => g(c, 'NY.GDP.PCAP.CD', y) / 1000), style: ST2[c] })),
  legend: { at: [480, 196], w: 104 },
});

// ---------- 問3: 業態別の商品販売額（2015年＝100）＋店舗数と1店舗当たり販売額 ----------
// ア=コンビニエンスストア, イ=家電大型専門店, ウ=ドラッグストア（正解 ②: コンビニ=ア, ドラッグ=ウ, 家電=イ）
// 2024年の指数はアとイが118と111（比1.06）。2019→2020年にアは減り（駅前・オフィス街の客の減少）、イは増えた（在宅時間の増加）。
// 販売額はいずれも「商品販売額」（コンビニのサービス売上高は含めない）。百貨店は「合計」（百貨店の販売額はすべて商品）。
const F = E.formats;
const fv = (fmt, y, col) => {
  const t = F[fmt], j = t.cols.indexOf(col), v = t.rows[String(y)]?.[j];
  if (v == null) throw new Error(`missing ${fmt} ${y} ${col}`);
  return v;
};
const SALES = { 'コンビニエンスストア': '商品販売額', 'ドラッグストア': '商品販売額', '家電大型専門店': '商品販売額', '百貨店': '合計' };
const STORES = { 'コンビニエンスストア': '店舗数', 'ドラッグストア': '店舗数', '家電大型専門店': '店舗数' };
const Q3 = [['百貨店', '百貨店'], ['ア', 'コンビニエンスストア'], ['イ', '家電大型専門店'], ['ウ', 'ドラッグストア']];
const Y3 = range(2015, 2024);
const ix3 = (fmt, y) => (fv(fmt, y, SALES[fmt]) / fv(fmt, 2015, SALES[fmt])) * 100;
const ST3 = { '百貨店': { color: '#999', width: 4 }, 'コンビニエンスストア': { dash: '', marker: 'circle' }, '家電大型専門店': { dash: '7 4' }, 'ドラッグストア': { dash: '2 3', width: 2.3 } };
const fig3 = lines({
  xs: Y3, yMin: 60, yMax: 180, yStep: 20, yUnit: '', width: 600, height: 320, xTick: 1,
  series: Q3.map(([s, c]) => ({ name: s, values: Y3.map((y) => ix3(c, y)), style: ST3[c] })),
  legend: { at: [64, 40], w: 110 },
});
const store3 = (fmt, y) => fv(fmt, y, STORES[fmt]);
const perStore3 = (fmt, y) => fv(fmt, y, SALES[fmt]) / store3(fmt, y) / 100; // 億円
const pct = (r) => { const v = (r - 1) * 100; return (v > 0 ? '+' : v < 0 ? '−' : '') + Math.abs(v).toFixed(1); };

// ---------- 問4: 熊本市周辺の人口密度（地図）＋表 ----------
// A=嘉島町, B=合志市, C=山都町。ア=山都町, イ=嘉島町, ウ=合志市（正解 ④: A=イ, B=ウ, C=ア）
const P = E.pop2020, C = E.census2021, SH = E.shapes;
const dens = (gcode) => P[gcode].density;
function fig4() {
  const ext = { w: 130.50, e: 131.26, s: 32.50, n: 33.06 };
  const width = 600, kx = Math.cos((32.78 * Math.PI) / 180);
  const sx = width / ((ext.e - ext.w) * kx), height = Math.round((ext.n - ext.s) * sx);
  const X = (lon) => (lon - ext.w) * kx * sx, Y = (lat) => (ext.n - lat) * sx;
  const cls = (d) => (d >= 1000 ? 3 : d >= 500 ? 2 : d >= 100 ? 1 : 0);
  const FILL = ['#f2f2f2', '#c8c8c8', '#8c8c8c', '#4a4a4a'];
  let o = svgOpen(width, height + 88);
  o += `<defs><pattern id="hatch4" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="6" height="6" fill="#fff"/><line x1="0" y1="0" x2="0" y2="6" stroke="#999" stroke-width="1"/></pattern>`;
  o += `<pattern id="sea4" width="7" height="7" patternUnits="userSpaceOnUse"><rect width="7" height="7" fill="#fff"/><circle cx="3.5" cy="3.5" r="0.7" fill="#888"/></pattern>`;
  o += `<clipPath id="clip4"><rect x="0" y="0" width="${width}" height="${height}"/></clipPath></defs>`;
  o += `<g clip-path="url(#clip4)"><rect x="0" y="0" width="${width}" height="${height}" fill="url(#sea4)"/>`;
  // 市町村ごとのリング（小地域の外周をつないだもの。熊本市は5区をまとめてある）
  for (const [gc, v] of Object.entries(SH)) {
    const isOut = !gc.startsWith('43');
    const fill = isOut ? 'url(#hatch4)' : FILL[cls(dens(gc))];
    const d = v.rings.map((r) => 'M' + r.map(([lo, la]) => `${X(lo).toFixed(1)},${Y(la).toFixed(1)}`).join('L') + 'Z').join('');
    o += `<path d="${d}" fill="${fill}" stroke="#000" stroke-width="${isOut ? 0.6 : 0.9}" stroke-linejoin="round" fill-rule="evenodd"/>`;
  }
  // 鉄道（JR・私鉄。路面電車は除く）と高速道路（国土地理院ベクトルタイル）
  const G = J.gsi;
  const pd = (line) => 'M' + line.map(([lo, la]) => `${X(lo).toFixed(1)},${Y(la).toFixed(1)}`).join('L');
  const railD = G.rail.map((r) => pd(r.line)).join('');
  const mwD = G.motorway.map(pd).join('');
  o += `<path d="${railD}" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="butt"/>`;
  o += `<path d="${railD}" fill="none" stroke="#000" stroke-width="3" stroke-dasharray="7 5"/>`;
  o += `<path d="${railD}" fill="none" stroke="#000" stroke-width="0.8"/>`;
  o += `<path d="${mwD}" fill="none" stroke="#fff" stroke-width="6.5" stroke-linecap="round" stroke-linejoin="round"/>`;
  o += `<path d="${mwD}" fill="none" stroke="#000" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>`;
  // インターチェンジ（スマートインターチェンジを含む）とジャンクション
  for (const v of Object.values(G.ic)) {
    const [lo, la] = v.lonlat;
    o += `<rect x="${(X(lo) - 4.5).toFixed(1)}" y="${(Y(la) - 4.5).toFixed(1)}" width="9" height="9" fill="#fff" stroke="#000" stroke-width="1.6"/>`;
  }
  // 熊本市役所（◎）
  const [hx, hy] = [X(G.city_hall[0]), Y(G.city_hall[1])];
  o += `<circle cx="${hx}" cy="${hy}" r="8" fill="#fff" stroke="#000" stroke-width="1.6"/><circle cx="${hx}" cy="${hy}" r="3.6" fill="#fff" stroke="#000" stroke-width="1.6"/>`;
  o += `</g><rect x="0" y="0" width="${width}" height="${height}" fill="none" stroke="#000"/>`;
  // 記号（各市町村の小地域の頂点の重心付近に置き、見やすい位置へ微調整）
  const at = { '43442': [130.737, 32.774], '43216': [130.770, 32.890], '43447': [131.090, 32.680] };
  const name = { '43442': 'Ａ', '43216': 'Ｂ', '43447': 'Ｃ' };
  // Ａは町域が細いので，記号を北側に置き，引き出し線で町域を指す
  const leadA = [130.752, 32.7455];
  o += `<line x1="${X(at['43442'][0])}" y1="${Y(at['43442'][1])}" x2="${X(leadA[0])}" y2="${Y(leadA[1])}" stroke="#fff" stroke-width="3.5"/>`;
  o += `<line x1="${X(at['43442'][0])}" y1="${Y(at['43442'][1])}" x2="${X(leadA[0])}" y2="${Y(leadA[1])}" stroke="#000" stroke-width="1.3"/>`;
  o += `<circle cx="${X(leadA[0])}" cy="${Y(leadA[1])}" r="2.6" fill="#000" stroke="#fff" stroke-width="1"/>`;
  for (const [c, [lo, la]] of Object.entries(at)) o += lbl(X(lo), Y(la) + 6, name[c], 17);
  o += lbl(X(130.640), Y(32.770) + 5, '熊本市', 14);
  o += lbl(X(131.19), Y(32.57), '宮崎県', 12);
  o += txt(X(130.53), Y(32.79), '有明海', { size: 12, anchor: 'start' });
  // 方位と縮尺
  const nx = width - 30, ny = 34;
  o += `<path d="M${nx},${ny - 22} L${nx + 8},${ny} L${nx},${ny - 6} L${nx - 8},${ny} z" fill="#000"/>` + txt(nx, ny + 14, 'N', { size: 12, bold: true });
  const km10 = (10 / (111.32 * kx)) * kx * sx;
  o += `<rect x="${width - 30 - km10 - 6}" y="${height - 34}" width="${km10 + 12}" height="28" fill="#fff" opacity="0.9"/>`;
  o += `<line x1="${width - 30 - km10}" y1="${height - 14}" x2="${width - 30}" y2="${height - 14}" stroke="#000" stroke-width="2"/>`;
  o += `<line x1="${width - 30 - km10}" y1="${height - 18}" x2="${width - 30 - km10}" y2="${height - 10}" stroke="#000"/><line x1="${width - 30}" y1="${height - 18}" x2="${width - 30}" y2="${height - 10}" stroke="#000"/>`;
  o += txt(width - 30 - km10 / 2, height - 20, '10km', { size: 11 });
  // 凡例
  const leg = [['1,000人以上', 3], ['500〜1,000人', 2], ['100〜500人', 1], ['100人未満', 0]];
  let lx = 8;
  o += txt(lx, height + 22, '人口密度（1km²当たり）', { size: 12, anchor: 'start' });
  leg.forEach(([s, k], i) => {
    const xx = lx + 148 + i * 108;
    o += `<rect x="${xx}" y="${height + 11}" width="18" height="13" fill="${FILL[k]}" stroke="#000" stroke-width="0.8"/>` + txt(xx + 23, height + 22, s, { size: 11.5, anchor: 'start' });
  });
  o += `<rect x="${lx + 148}" y="${height + 38}" width="18" height="13" fill="url(#hatch4)" stroke="#000" stroke-width="0.8"/>` + txt(lx + 171, height + 49, '熊本県外', { size: 11.5, anchor: 'start' });
  o += `<rect x="${lx + 256}" y="${height + 38}" width="18" height="13" fill="url(#sea4)" stroke="#000" stroke-width="0.8"/>` + txt(lx + 279, height + 49, '海域', { size: 11.5, anchor: 'start' });
  // 線と記号の凡例
  const ly = height + 74;
  o += `<line x1="${lx}" y1="${ly}" x2="${lx + 30}" y2="${ly}" stroke="#000" stroke-width="3.2"/>` + txt(lx + 36, ly + 4, '高速道路', { size: 11.5, anchor: 'start' });
  o += `<rect x="${lx + 98}" y="${ly - 4.5}" width="9" height="9" fill="#fff" stroke="#000" stroke-width="1.6"/>` + txt(lx + 112, ly + 4, 'インターチェンジ・ジャンクション', { size: 11.5, anchor: 'start' });
  o += `<line x1="${lx + 318}" y1="${ly}" x2="${lx + 352}" y2="${ly}" stroke="#000" stroke-width="3" stroke-dasharray="7 5"/><line x1="${lx + 318}" y1="${ly}" x2="${lx + 352}" y2="${ly}" stroke="#000" stroke-width="0.8"/>` + txt(lx + 358, ly + 4, '鉄道（路面電車を除く）', { size: 11.5, anchor: 'start' });
  o += `<circle cx="${lx + 504}" cy="${ly}" r="7" fill="#fff" stroke="#000" stroke-width="1.4"/><circle cx="${lx + 504}" cy="${ly}" r="3.2" fill="#fff" stroke="#000" stroke-width="1.4"/>` + txt(lx + 516, ly + 4, '熊本市役所', { size: 11.5, anchor: 'start' });
  return o + '</svg>';
}
const retail = (gc) => C[gc]['I2_小売業'].emp;
const Q4 = [['熊本市', '43100'], ['ア', '43447'], ['イ', '43442'], ['ウ', '43216']];
const row4 = ([s, c]) => {
  const p = P[c];
  const ch = p.change_pct;
  return [s, (ch > 0 ? '+' : ch < 0 ? '−' : '') + Math.abs(ch).toFixed(1), p.day_night_ratio.toFixed(1), ((retail(c) / p.pop2020) * 1000).toFixed(1)];
};

// ---------- 問5: サービス輸出額とその内訳（2023年）＋時差 ----------
// Ｐ=アイルランド, Ｑ=フィリピン。どちらも「通信・コンピュータ・業務サービスなど」が7〜8割（79.0と73.5、比1.07）。
// 決め手は保険・金融（9.5と0.8）、旅行（1.8と18.9）、サービス輸出額（4,315億ドルと483億ドル、日本は2,087億ドル）。
// 時差: マニラ（東経120度、夏時間なし）とアメリカ合衆国西部（西経120度、7月は夏時間で1時間進む）。
// 標準時の差は16時間、夏時間中は15時間。西部の8時〜17時は、フィリピンの23時〜翌8時（カ）。
// キ（1時〜10時）は夏時間の1時間を逆向きに足して17時間差とした誤り。正解 ③（Ｑ・カ）
const Q5 = [['日本', 'JPN'], ['Ｐ', 'IRL'], ['Ｑ', 'PHL']];
const K5 = ['BX.GSR.TRVL.ZS', 'BX.GSR.TRAN.ZS', 'BX.GSR.INSF.ZS', 'BX.GSR.CMCP.ZS'];
const comp5 = (c) => {
  const v = K5.map((k) => Math.round(g(c, k, 2023) * 10) / 10);
  return [...v, Math.round((100 - v.reduce((a, b) => a + b, 0)) * 10) / 10];
};
function fig5() {
  const width = 600, L = 56, R = 96, T = 64, rowH = 34, gap = 16, w = width - L - R;
  const height = T + Q5.length * (rowH + gap) + 26;
  const fills = ['#fff', '#bbb', '#000', '#666', 'url(#dots5)'];
  const legend = ['旅行', '輸送', '保険・金融', '通信・コンピュータ・業務サービスなど', 'その他'];
  let o = svgOpen(width, height);
  o += `<defs><pattern id="dots5" width="5" height="5" patternUnits="userSpaceOnUse"><rect width="5" height="5" fill="#fff"/><circle cx="2.5" cy="2.5" r="1" fill="#000"/></pattern></defs>`;
  const lpos = [[L, 14], [L + 76, 14], [L + 152, 14], [L + 262, 14], [L, 36]];
  legend.forEach((s, i) => { const [x, y] = lpos[i]; o += `<rect x="${x}" y="${y}" width="18" height="12" fill="${fills[i]}" stroke="#000" stroke-width="0.8"/>` + txt(x + 24, y + 11, s, { size: 12, anchor: 'start' }); });
  o += txt(L + w + R / 2 + 4, T - 18, 'サービス輸出額', { size: 11 }) + txt(L + w + R / 2 + 4, T - 5, '（億ドル）', { size: 11 });
  Q5.forEach(([s, c], j) => {
    const y = T + j * (rowH + gap);
    o += txt(L - 10, y + rowH / 2 + 5, s, { size: s.length > 1 ? 13 : 15, anchor: 'end', bold: s.length === 1 });
    let x = L;
    comp5(c).forEach((v, i) => {
      const bw = (v / 100) * w;
      o += `<rect x="${x}" y="${y}" width="${bw}" height="${rowH}" fill="${fills[i]}" stroke="#000" stroke-width="0.8"/>`;
      if (bw > 24) {
        const dark = i === 2 || i === 3;
        o += `<rect x="${x + bw / 2 - 14}" y="${y + rowH / 2 - 8}" width="28" height="15" fill="${dark ? 'none' : '#fff'}"/>`;
        o += txt(x + bw / 2, y + rowH / 2 + 4, v.toFixed(1), { size: 11, fill: dark ? '#fff' : '#000' });
      }
      x += bw;
    });
    o += txt(L + w + R / 2 + 4, y + rowH / 2 + 5, okD(c, 2023), { size: 13 });
  });
  const yb = height - 20;
  for (let v = 0; v <= 100; v += 20) { const x = L + (v / 100) * w; o += `<line x1="${x}" y1="${yb - 4}" x2="${x}" y2="${yb}" stroke="#000"/>` + txt(x, yb + 13, v, { size: 10 }); }
  o += `<line x1="${L}" y1="${yb}" x2="${L + w}" y2="${yb}" stroke="#000"/>` + txt(L + w + 8, yb + 13, '(%)', { size: 10, anchor: 'start' });
  return o + '</svg>';
}

const H = `
<h1>第4問　商業・サービス業の立地と情報化（配点 17）</h1>
<p class="meta">解答番号 15 〜 19 ／ 目標 10分 ／ 通し演習12</p>
<p class="lead">商業・サービス業の立地と情報化に関する次の問い（問1〜5）に答えよ。</p>

<section>
<p><span class="q">問1</span>　情報通信技術の発達により，ソフトウェアの開発やデータの処理などのサービスが，国境を越えて取引されるようになった。次の図1は，いくつかの国について，サービス輸出額に占めるICT（情報通信技術）サービスの割合の推移を示したものであり，表1は，それらの国のサービス輸出額を示したものである。図1と表1中の①〜④は，イスラエル，インド，ウクライナ，中国＊のいずれかである。インドに該当するものを，図1と表1中の①〜④のうちから一つ選べ。${mark(15)}</p>
<p class="note">＊台湾，ホンコン，マカオを含まない。</p>
<p class="figtitle">図1</p>
${fig1}
<p class="src">ICTサービスは，通信サービス，コンピュータサービス（ソフトウェアの開発など），情報サービスの合計。World Bank資料により作成。</p>
<p class="figtitle">表1</p>
${tbl(['', '①', '②', '③', '④'], [
  ['サービス輸出額（億ドル）<br>2005年', ...Q1.map(([, c]) => okD(c, 2005))],
  ['サービス輸出額（億ドル）<br>2019年', ...Q1.map(([, c]) => okD(c, 2019))],
  ['サービス輸出額（億ドル）<br>2023年', ...Q1.map(([, c]) => okD(c, 2023))]])}
<p class="src">サービス輸出額には，ICTサービスのほか，旅行，輸送，金融などを含む。World Bank資料により作成。</p>
</section>

<section>
<p><span class="q">問2</span>　サービス業に従事する人の割合は，経済の発展にともなって高まるとされるが，国によって産業構造の変化の道筋は異なる。次の図2は，日本と，韓国，サウジアラビア，スペインのいずれかであるア〜ウについて，1人当たりGDPの推移を示したものであり，表2は，それらの国の就業者に占めるサービス業と農林水産業の割合を示したものである。国名とア〜ウとの正しい組合せを，下の①〜⑥のうちから一つ選べ。${mark(16)}</p>
<p class="figtitle">図2</p>
${fig2}
<p class="src">ドル建ての名目値。World Bank資料により作成。</p>
<p class="figtitle">表2</p>
${tbl(['', 'サービス業<br>2000年', 'サービス業<br>2024年', '農林水産業<br>2000年', '農林水産業<br>2024年'],
  Q2.map(([s, c]) => [s, f1(g(c, 'SL.SRV.EMPL.ZS', 2000)), f1(g(c, 'SL.SRV.EMPL.ZS', 2024)), f1(g(c, 'SL.AGR.EMPL.ZS', 2000)), f1(g(c, 'SL.AGR.EMPL.ZS', 2024))]))}
<p class="src">単位は%。就業者に占める割合で，ILO（国際労働機関）の推計値。サービス業には，商業，運輸，金融，公務などを含む。World Bank資料により作成。</p>
${choices(['韓国', 'サウジアラビア', 'スペイン'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問3</span>　日本の小売業では，店舗の形態（業態）によって，立地や販売額の動きが異なる。次の図3は，いくつかの業態の商品販売額の推移を，2015年を100とした指数で示したものであり，表3は，それらの業態の店舗数と1店舗当たりの商品販売額の増減率を示したものである。図3と表3中のア〜ウは，コンビニエンスストア，家電大型専門店，ドラッグストアのいずれかである。業態名とア〜ウとの正しい組合せを，下の①〜⑥のうちから一つ選べ。${mark(17)}</p>
<p class="figtitle">図3</p>
${fig3}
<p class="src">暦年の値。コンビニエンスストアは，チケットの販売や公共料金の収納などのサービスの売上高を含まない。商業動態統計により作成。</p>
<p class="figtitle">表3</p>
${tbl(['', '店舗数の増減率（%）<br>2015〜2024年', '1店舗当たりの商品販売額の<br>増減率（%）2015〜2024年'],
  Q3.slice(1).map(([s, c]) => [s, pct(store3(c, 2024) / store3(c, 2015)), pct(perStore3(c, 2024) / perStore3(c, 2015))]))}
<p class="src">店舗数は年末の値。商業動態統計により作成。</p>
${choices(['コンビニエンスストア', 'ドラッグストア', '家電大型専門店'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問4</span>　大型の商業施設の立地は，地方都市の周辺でも変化している。次の図4は，熊本県の熊本市とその周辺の市町村を人口密度によって塗り分け，高速道路と鉄道などを示したものであり，図中のＡ〜Ｃは市町村を示している。また，表4は，熊本市と，Ａ〜Ｃのいずれかであるア〜ウについて，人口増減率，昼夜間人口比率，人口千人当たりの小売業従業者数を示したものである。Ａ〜Ｃとア〜ウとの正しい組合せを，下の①〜⑥のうちから一つ選べ。${mark(18)}</p>
<p class="figtitle">図4</p>
${fig4()}
<p class="src">市町村の範囲と人口密度は2020年。高速道路，鉄道，インターチェンジ・ジャンクション（スマートインターチェンジを含む）は2026年12月時点の国土地理院の地図による。国勢調査などにより作成。</p>
<p class="figtitle">表4</p>
${tbl(['', '人口増減率（%）<br>2015〜2020年', '昼夜間人口比率<br>2020年', '人口千人当たりの<br>小売業従業者数（人）'], Q4.map(row4))}
<p class="src">昼夜間人口比率は，夜間人口（常住人口）100人当たりの昼間人口。昼間人口は，通勤・通学による人口の移動のみを考慮したもの。小売業従業者数は2021年，人口千人当たりの値は2020年の人口による。国勢調査，経済センサスにより作成。</p>
${choices(['Ａ', 'Ｂ', 'Ｃ'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問5</span>　情報通信技術の発達により，問い合わせへの対応（コールセンター）や事務処理，ソフトウェアの開発などの業務を，国外の企業に委託する動きが広がった。次の図5は，日本と，アイルランド，フィリピンのいずれかであるＰ・Ｑについて，サービス輸出額とその内訳を示したものである。また，下の文章は，フィリピンのコールセンターでの勤務について述べたものである。フィリピンに該当するものと，文章中の空欄Ｘに当てはまる語句との組合せとして最も適当なものを，下の①〜④のうちから一つ選べ。${mark(19)}</p>
<p class="figtitle">図5</p>
${fig5()}
<p class="src">統計年次は2023年。通信・コンピュータ・業務サービスなどには，通信，コンピュータ，情報のほか，法務・会計・事務処理などの業務サービス，特許などの使用料，建設などを含む。その他は，四つの項目のいずれにも含まれないもの。World Bank資料により作成。</p>
<div class="memo">フィリピンの標準時は東経120度の経線を基準としており，夏時間は採用していない。アメリカ合衆国西部の標準時は西経120度の経線を基準としており，3月から11月までの夏時間の期間には，時刻を標準時より1時間進める。7月に，フィリピンのコールセンターで，アメリカ合衆国西部の時刻で午前8時から午後5時までの問い合わせに対応する場合，フィリピンの時刻では（　Ｘ　）に勤務することになる。</div>
<p>Ｘ　カ　午後11時から翌日の午前8時まで　　キ　午前1時から午前10時まで</p>
${two2('フィリピン', ['Ｐ', 'Ｑ'], 'Ｘ', ['カ', 'キ'])}
</section>
<p class="src" style="margin-top:32px">統計の出典：World Bank, World Development Indicators（2026年11月取得）。経済産業省「商業動態統計」，総務省・経済産業省「経済センサス‐活動調査」（2021年），総務省「国勢調査」（2020年），境界データは e-Stat 統計GIS（いずれも e-Stat により2026年12月取得）。図4の高速道路・鉄道などは国土地理院ベクトルタイル（2026年12月取得）。</p>`;

const html = `<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>通し演習12 第4問 商業・サービス業</title>
${style}
<style>u{text-decoration:none;border-bottom:1.5px solid #000}.note{font-size:13px;margin:0 0 0 2em}</style>
</head><body><main>${H}</main></body></html>`;
writeFileSync(outDir + 'index.html', html);
console.log('wrote', (html.length / 1024).toFixed(0), 'KB');
