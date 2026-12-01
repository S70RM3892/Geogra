// 通し演習13 第3問 気象と災害
// データ: tools/data/m13_q3_weatherhazard.json（tools/build_m13_q3_weatherhazard_data.py が取得）
//         tools/data/m13_q3/saga.png・maps.json（tools/build_m13_q3_weatherhazard_maps.py が作成）
import { writeFileSync, readFileSync, mkdirSync } from 'node:fs';
import { map } from './figs.mjs';
import { feature } from 'topojson-client';
import { geoPath, geoConicEquidistant, geoGraticule } from 'd3-geo';
const here = new URL('.', import.meta.url).pathname;
const style = readFileSync(here + 'page_style.html', 'utf-8');
const outDir = new URL('../practice/m13_q3_weatherhazard/', import.meta.url).pathname;
mkdirSync(outDir, { recursive: true });
const D = JSON.parse(readFileSync(here + 'data/m13_q3_weatherhazard.json', 'utf-8'));
const MP = JSON.parse(readFileSync(here + 'data/m13_q3/maps.json', 'utf-8'));
const HY = JSON.parse(readFileSync(here + 'data/m13_q3/hypso.json', 'utf-8')); // build_m13_q3_weatherhazard_dem.py
const sagaPng = readFileSync(here + 'data/m13_q3/saga_web.jpg').toString('base64');
const nums = ['①', '②', '③', '④', '⑤', '⑥'];
const FONT = `font-family="'Hiragino Mincho ProN','Yu Mincho','IPAMincho',serif"`;
const choices = (head, rows) => {
  let t = `<table class="ch"><tr><th></th>${rows[0].map((_, i) => `<th>${nums[i]}</th>`).join('')}</tr>`;
  head.forEach((h, r) => { t += `<tr><th>${h}</th>${rows[r].map((c) => `<td>${c}</td>`).join('')}</tr>`; });
  return t + '</table>';
};
const perm3 = (a, b, c) => [[a, a, b, b, c, c], [b, c, a, c, a, b], [c, b, c, a, b, a]];
const mark = (n) => `<span class="mark">${n}</span>`;
const tbl = (head, rows) => `<table><tr>${head.map((h) => `<th>${h}</th>`).join('')}</tr>${rows.map((r) => `<tr>${r.map((c, i) => (i === 0 ? `<th>${c}</th>` : `<td>${c}</td>`)).join('')}</tr>`).join('')}</table>`;
const svgOpen = (w, h) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}"><rect width="${w}" height="${h}" fill="#fff"/>`;
const txt = (x, y, s, { size = 11, anchor = 'middle', bold = false, fill = '#000' } = {}) =>
  `<text x="${x}" y="${y}" font-size="${size}" text-anchor="${anchor}" ${FONT}${bold ? ' font-weight="bold"' : ''} fill="${fill}">${s}</text>`;
const f1 = (x) => x.toFixed(1);

// ---------- 問1: 台風の月別接近数（地方別） ----------
// A=四国地方, B=関東甲信地方, C=伊豆諸島・小笠原諸島。ア=関東甲信, イ=伊豆・小笠原, ウ=四国（正解 ⑤）
// 四国と関東甲信は年間の接近数がともに3.3個で、年間の数では決まらない。図1（7月と10月の経路）と図2の7月・10月の値を突き合わせて決まる。
const TY = D.typhoon.rows;
const Q1 = [['ア', '関東甲信地方'], ['イ', '伊豆諸島、小笠原諸島'], ['ウ', '四国地方']];
// 図1: 7月と10月の台風の経路（2001〜2020年）。tools/build_m13_q3_weatherhazard_tracks.py が作成
const TR = JSON.parse(readFileSync(here + 'data/m13_q3/tracks.json', 'utf-8'));
const topo50 = JSON.parse(readFileSync(here + 'node_modules/world-atlas/countries-50m.json', 'utf-8'));
const land50 = feature(topo50, topo50.objects.countries);
const Q1PTS = [
  { lon: 133.5, lat: 33.6, label: 'A', dx: -13, dy: -9 },
  { lon: 138.9, lat: 36.1, label: 'B', dx: -14, dy: -9 },
  { lon: 139.8, lat: 33.1, label: 'C', dx: 14, dy: 5 },
  { lon: 142.2, lat: 27.1, label: 'C', dx: 14, dy: 5 },
];
function fig1tracks() {
  const pw = 340, ph = 330, gap = 10, width = pw * 2 + gap, height = ph + 26;
  const ext = [[121, 21], [149, 43]];
  let o = svgOpen(width, height);
  o += `<defs><marker id="ah1" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="4.5" markerHeight="4.5" orient="auto"><path d="M0,1 L10,5 L0,9 z" fill="#333"/></marker>`;
  ['7', '10'].forEach((_, k) => { o += `<clipPath id="c1${k}"><rect x="${k * (pw + gap)}" y="24" width="${pw}" height="${ph}"/></clipPath>`; });
  o += '</defs>';
  ['7', '10'].forEach((m, k) => {
    const ox = k * (pw + gap), oy = 24;
    const proj = geoConicEquidistant().parallels([25, 40]).rotate([-135, 0]).fitExtent([[ox + 2, oy + 2], [ox + pw - 2, oy + ph - 2]], { type: 'MultiPoint', coordinates: [ext[0], ext[1], [ext[0][0], ext[1][1]], [ext[1][0], ext[0][1]]] });
    const path = geoPath(proj);
    o += `<g clip-path="url(#c1${k})"><rect x="${ox}" y="${oy}" width="${pw}" height="${ph}" fill="#fff"/>`;
    for (const f of land50.features) o += `<path d="${path(f)}" fill="#d4d4d4" stroke="#888" stroke-width="0.4"/>`;
    o += `<path d="${path(geoGraticule().step([10, 10]).extent([[110, 10], [160, 50]])())}" fill="none" stroke="#999" stroke-width="0.5" stroke-dasharray="3 3"/>`;
    for (const sg of TR.months[m].segments) {
      o += `<path d="${path({ type: 'LineString', coordinates: sg.pts })}" fill="none" stroke="#333" stroke-width="0.7" stroke-opacity="0.8" marker-end="url(#ah1)"/>`;
    }
    for (const p of Q1PTS) {
      const [x, y] = proj([p.lon, p.lat]);
      o += `<circle cx="${x}" cy="${y}" r="5" fill="#000" stroke="#fff" stroke-width="1.5"/>`;
      o += `<rect x="${x + p.dx - 8}" y="${y + p.dy - 13}" width="16" height="17" fill="#fff" stroke="#000" stroke-width="0.8"/>` + txt(x + p.dx, y + p.dy, p.label, { size: 14, bold: true });
    }
    // 緯線・経線の値
    for (const la of [30, 40]) { const [, y] = proj([121, la]); o += txt(ox + 4, y - 3, `${la}°N`, { size: 9, anchor: 'start', fill: '#555' }); }
    for (const lo of [130, 140]) { const [x] = proj([lo, 21]); o += txt(x + 3, oy + ph - 5, `${lo}°E`, { size: 9, anchor: 'start', fill: '#555' }); }
    // 300kmのものさし（北緯25度付近、東経145度から西へ）
    const [sx0, sy0] = proj([148.2, 22.6]);
    const dlon = 300 / (111.32 * Math.cos(22.6 * Math.PI / 180));
    const [sx1] = proj([148.2 - dlon, 22.6]);
    o += `<rect x="${sx1 - 4}" y="${sy0 - 16}" width="${sx0 - sx1 + 8}" height="22" fill="#fff" opacity="0.9"/>`;
    o += `<line x1="${sx1}" y1="${sy0}" x2="${sx0}" y2="${sy0}" stroke="#000" stroke-width="2"/><line x1="${sx1}" y1="${sy0 - 4}" x2="${sx1}" y2="${sy0 + 3}" stroke="#000"/><line x1="${sx0}" y1="${sy0 - 4}" x2="${sx0}" y2="${sy0 + 3}" stroke="#000"/>`;
    o += txt((sx0 + sx1) / 2, sy0 - 5, '300km', { size: 10 });
    o += `</g><rect x="${ox}" y="${oy}" width="${pw}" height="${ph}" fill="none" stroke="#000"/>`;
    o += txt(ox + pw / 2, 17, `${m}月`, { size: 15, bold: true });
  });
  return o + '</svg>';
}
function fig1bars() {
  const pw = 228, ph = 190, gap = 6;
  const width = pw * 3 + gap * 2, height = ph;
  const L = 34, R = 6, T = 26, B = 34, yMax = 1.6;
  const w = pw - L - R, h = ph - T - B;
  let o = svgOpen(width, height);
  Q1.forEach(([s, key], k) => {
    const ox = k * (pw + gap);
    const v = TY[key];
    const y = (val) => T + h - (val / yMax) * h;
    for (let t = 0; t <= yMax + 1e-9; t += 0.4) {
      o += `<line x1="${ox + L}" y1="${y(t)}" x2="${ox + L + w}" y2="${y(t)}" stroke="${t ? '#ddd' : '#000'}"/>`;
      o += txt(ox + L - 4, y(t) + 4, t.toFixed(1), { size: 10, anchor: 'end' });
    }
    const bw = w / 12;
    for (let m = 0; m < 12; m++) {
      const val = v[m];
      if (val > 0) o += `<rect x="${ox + L + m * bw + bw * 0.18}" y="${y(val)}" width="${bw * 0.64}" height="${y(0) - y(val)}" fill="#555" stroke="#000" stroke-width="0.6"/>`;
      if ((m + 1) % 2 === 1 || m === 11) o += txt(ox + L + m * bw + bw / 2, T + h + 13, m + 1, { size: 10 });
    }
    o += `<rect x="${ox + L}" y="${T}" width="${w}" height="${h}" fill="none" stroke="#000"/>`;
    o += txt(ox + L + w / 2, 17, s, { size: 15, bold: true });
    o += txt(ox + L + w - 2, T + h + 28, '（月）', { size: 10, anchor: 'end' });
    o += txt(ox + 4, 17, '（個）', { size: 10, anchor: 'start' });
  });
  return o + '</svg>';
}

// ---------- 問2: 冬の降水と降雪（酒田・新庄・山形） ----------
// A=酒田, B=新庄, C=山形。表のア=新庄, イ=酒田, ウ=山形（正解 ③）
// 「日本海沿岸ほど降水量が多い」と考えると、降水量の最も多いアを沿岸のAに当てて①を選ぶ。
// 決め手: 断面Y（Cの西に1,600m級の山地）で C=ウ。アとイは日照がほぼ同じ（37.1と36.8）で、
// 降水量はアがイの1.34倍なのに降雪はアがイの3倍 → アは気温が低い内陸（B）、イは海に近く暖かい沿岸（A）。
const NM = D.normals;
const nv = (st, m, k) => { const x = NM[st].values[m][k]; if (x == null) throw new Error(`missing ${st} ${m} ${k}`); return x; };
const Q2 = [['ア', '新庄'], ['イ', '酒田'], ['ウ', '山形']];
const TH = JSON.parse(readFileSync(here + 'data/m13_q3/tohoku.json', 'utf-8')); // build_m13_q3_weatherhazard_tohoku.py
const tohokuPng = readFileSync(here + 'data/m13_q3/tohoku_relief_web.jpg').toString('base64');
function fig2profile() {
  const width = 640, panelH = 150, gap = 14, L = 56, R = 18, T = 14, B = 34, yMax = 1800;
  const X = Math.max(TH.lines.X.km, TH.lines.Y.km);
  const w = width - L - R;
  const height = T + (panelH + gap) * 2 + B - gap;
  const x = (d) => L + (d / X) * w;
  let o = svgOpen(width, height);
  [['X', "X'"], ['Y', "Y'"]].forEach(([k, k2], r) => {
    const ln = TH.lines[k];
    const top = T + r * (panelH + gap);
    const y = (v) => top + panelH - (Math.max(v, 0) / yMax) * panelH;
    for (let v = 0; v <= yMax; v += 500) o += `<line x1="${L}" y1="${y(v)}" x2="${L + w}" y2="${y(v)}" stroke="${v ? '#ddd' : '#000'}"/>` + txt(L - 6, y(v) + 4, v, { size: 10, anchor: 'end' });
    // 海の部分は水平線、陸は塗りつぶし
    const P = ln.profile;
    const first = P.findIndex((p) => p[1] != null);
    o += `<rect x="${x(0)}" y="${y(0) - 3}" width="${x(P[first][0]) - x(0)}" height="3" fill="url(#seaH)" stroke="none"/>`;
    const land = P.slice(first).map(([d, v]) => `${x(d).toFixed(1)},${y(v == null ? 0 : v).toFixed(1)}`).join(' ');
    o += `<polygon points="${x(P[first][0])},${y(0)} ${land} ${x(P[P.length - 1][0])},${y(0)}" fill="#bbb" stroke="#000" stroke-width="1"/>`;
    for (const [lab, dkm] of Object.entries(ln.stations)) {
      const el = TH.station_elev_m_jma[lab];
      const sx = x(dkm), sy = y(el);
      o += `<line x1="${sx}" y1="${sy - 3}" x2="${sx}" y2="${sy - 30}" stroke="#000" stroke-width="1.2"/>`;
      o += `<rect x="${sx - 9}" y="${sy - 50}" width="18" height="19" fill="#fff" stroke="#000"/>` + txt(sx, sy - 35, lab, { size: 14, bold: true });
    }
    o += `<rect x="${L}" y="${top}" width="${w}" height="${panelH}" fill="none" stroke="#000"/>`;
    o += txt(L + 6, top + 18, k, { size: 14, bold: true, anchor: 'start' }) + txt(L + w - 6, top + 18, k2, { size: 14, bold: true, anchor: 'end' });
    if (r === 0) o += txt(L - 6, top - 2, '(m)', { size: 10, anchor: 'end' });
  });
  const yb = T + (panelH + gap) * 2 - gap;
  for (let d = 0; d <= X; d += 20) o += `<line x1="${x(d)}" y1="${yb}" x2="${x(d)}" y2="${yb + 4}" stroke="#000"/>` + txt(x(d), yb + 16, d, { size: 10 });
  o += txt(L + w, yb + 30, '西端からの距離（km）', { size: 10, anchor: 'end' });
  o = o.replace('<rect', `<defs><pattern id="seaH" width="6" height="6" patternUnits="userSpaceOnUse"><rect width="6" height="6" fill="#fff"/><path d="M0,6 L6,0" stroke="#000" stroke-width="1"/></pattern></defs><rect`);
  return o + '</svg>';
}

// ---------- 問3: 台風通過時の風向・風速・気圧（2018年9月4日） ----------
// P=大阪, Q=姫路。実際の経路はイ（正解 ②）
const HR = D.hourly_20180904;
const DIRS = ['北', '北北東', '北東', '東北東', '東', '東南東', '南東', '南南東', '南', '南南西', '南西', '西南西', '西', '西北西', '北西', '北北西'];
const HOURS = [9, 10, 11, 12, 13, 14, 15, 16, 17, 18];
const hv = (st, hh) => HR[st].hours.find((r) => r.hour === hh);
function fig3wind() {
  const L = 92, cw = 52, width = L + cw * HOURS.length + 10;
  const rowH = 96, T = 30;
  const height = T + rowH * 2 + 10;
  let o = svgOpen(width, height);
  HOURS.forEach((hh, i) => { o += txt(L + cw * i + cw / 2, 20, `${hh}時`, { size: 12 }); });
  [['P', '大阪'], ['Q', '姫路']].forEach(([s, st], r) => {
    const y0 = T + r * rowH;
    o += `<line x1="8" y1="${y0}" x2="${width - 8}" y2="${y0}" stroke="#000"/>`;
    o += txt(30, y0 + 46, s, { size: 18, bold: true });
    o += txt(L - 6, y0 + 32, '風向', { size: 11, anchor: 'end' });
    o += txt(L - 6, y0 + 64, '風速(m/s)', { size: 10, anchor: 'end' });
    o += txt(L - 6, y0 + 86, '気圧(hPa)', { size: 10, anchor: 'end' });
    HOURS.forEach((hh, i) => {
      const rec = hv(st, hh);
      const cx = L + cw * i + cw / 2, cy = y0 + 28;
      const k = DIRS.indexOf(rec.dir);
      if (k < 0) throw new Error('dir ' + rec.dir);
      // 風が吹いていく向き（風上の方位の反対）に矢印を描く。北を上とする
      const ang = (k * 22.5 + 180) * Math.PI / 180;
      const dx = Math.sin(ang), dy = -Math.cos(ang), len = 17;
      const x1 = cx - dx * len, y1 = cy - dy * len, x2 = cx + dx * len, y2 = cy + dy * len;
      o += `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="#000" stroke-width="2" marker-end="url(#ah3)"/>`;
      o += txt(cx, y0 + 68, f1(rec.wind), { size: 12 });
      o += txt(cx, y0 + 88, Math.round(rec.p_sea), { size: 11 });
    });
  });
  o += `<line x1="8" y1="${T + rowH * 2}" x2="${width - 8}" y2="${T + rowH * 2}" stroke="#000"/>`;
  o = o.replace('<rect', `<defs><marker id="ah3" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#000"/></marker></defs><rect`);
  return o + '</svg>';
}
const fig3map = map({
  width: 460, height: 430, extent: [[133.75, 33.35], [136.35, 35.8]], rotate: [-135, 0], detail: 10,
  lines: [
    { coords: [[135.55, 33.3], [135.7, 34.0], [135.85, 34.7], [136.05, 35.5], [136.12, 35.75]], label: 'ア' },
    { coords: [[134.4, 33.3], [134.55, 33.85], [134.85, 34.3], [135.15, 34.7], [135.45, 35.4], [135.55, 35.75]], label: 'イ' },
    { coords: [[134.05, 33.3], [134.25, 33.85], [134.55, 34.3], [134.85, 34.75], [135.1, 35.4], [135.17, 35.75]], label: 'ウ' },
    { coords: [[133.75, 33.55], [133.85, 33.85], [134.15, 34.3], [134.45, 34.85], [134.65, 35.4], [134.7, 35.75]], label: 'エ' },
  ],
  points: [
    { lon: 135.518, lat: 34.682, label: 'P', dx: 14, dy: 6 },
    { lon: 134.670, lat: 34.838, label: 'Q', dx: -14, dy: -8 },
  ],
});

// ---------- 問4: 有明海沿岸の高潮浸水想定 ----------
const TD = D.tide;
const SG = MP.saga;
const m2 = (cm) => (cm / 100).toFixed(1);

// ---------- 問5: 標高5m以下の土地と人口の割合 ----------
// ア=ベトナム, イ=バングラデシュ, ウ=エジプト（正解 ⑥）
const EL = D.wb_el5m;
const Q5 = [['日本', 'JPN'], ['オランダ', 'NLD'], ['ア', 'VNM'], ['イ', 'BGD'], ['ウ', 'EGY']];
const el = (c) => ({ land: EL['AG.LND.EL5M.ZS'][c]['2015'], pop: EL['EN.POP.EL5M.ZS'][c]['2015'] });
function fig5() {
  const width = 460, height = 420, L = 64, R = 20, T = 20, B = 56;
  const w = width - L - R, h = height - T - B;
  const lg = (v) => Math.log10(v);
  const x = (v) => L + ((lg(v) - 0) / 2) * w, y = (v) => T + h - ((lg(v) - 0) / 2) * h;
  let o = svgOpen(width, height);
  for (const v of [1, 2, 5, 10, 20, 50, 100]) {
    o += `<line x1="${x(v)}" y1="${T}" x2="${x(v)}" y2="${T + h}" stroke="#ddd"/>` + txt(x(v), T + h + 16, v, { size: 11 });
    o += `<line x1="${L}" y1="${y(v)}" x2="${L + w}" y2="${y(v)}" stroke="#ddd"/>` + txt(L - 6, y(v) + 4, v, { size: 11, anchor: 'end' });
  }
  o += `<line x1="${x(1)}" y1="${y(1)}" x2="${x(100)}" y2="${y(100)}" stroke="#000" stroke-dasharray="5 4"/>`;
  o += `<rect x="${L}" y="${T}" width="${w}" height="${h}" fill="none" stroke="#000"/>`;
  const off = { JPN: [10, 4, 'start'], NLD: [-10, 4, 'end'], VNM: [-12, -6, 'end'], BGD: [12, 16, 'start'], EGY: [12, 5, 'start'] };
  for (const [s, c] of Q5) {
    const v = el(c);
    o += `<circle cx="${x(v.land)}" cy="${y(v.pop)}" r="5" fill="#000"/>`;
    const [dx, dy, an] = off[c];
    o += txt(x(v.land) + dx, y(v.pop) + dy, s, { size: s.length > 1 ? 12 : 15, anchor: an, bold: s.length === 1 });
  }
  o += txt(L + w / 2, T + h + 36, '国土面積に占める標高5m以下の土地の割合（%）', { size: 12 });
  o += `<text x="16" y="${T + h / 2}" font-size="12" text-anchor="middle" ${FONT} transform="rotate(-90 16 ${T + h / 2})">総人口に占める標高5m以下に住む人口の割合（%）</text>`;
  o += txt(x(60), y(38) + 14, '破線は', { size: 10, anchor: 'start' });
  o += txt(x(60), y(38) + 27, '両者が', { size: 10, anchor: 'start' });
  o += txt(x(60), y(38) + 40, '等しい線', { size: 10, anchor: 'start' });
  return o + '</svg>';
}

// 図8: 標高別の土地面積の割合（国名を示す。図7の記号とは結びつけない）
const Q5B = [['日本', 'JPN'], ['オランダ', 'NLD'], ['エジプト', 'EGY'], ['バングラデシュ', 'BGD'], ['ベトナム', 'VNM']];
const HCLS = ['50m未満', '50〜200m', '200〜500m', '500m以上'];
const HFILL = ['#f2f2f2', '#bdbdbd', '#7a7a7a', '#2e2e2e'];
function fig5b() {
  const width = 600, L = 108, R = 16, T = 54, rowH = 34, barH = 22;
  const height = T + rowH * Q5B.length + 34;
  const w = width - L - R;
  let o = svgOpen(width, height);
  HCLS.forEach((c, i) => {
    const lx = L + i * 120;
    o += `<rect x="${lx}" y="10" width="18" height="14" fill="${HFILL[i]}" stroke="#000"/>` + txt(lx + 24, 22, c, { size: 11, anchor: 'start' });
  });
  Q5B.forEach(([name, c], r) => {
    const sh = HY.countries[c].shares_pct;
    const tot = sh.reduce((a, b) => a + b, 0);
    const y0 = T + r * rowH;
    o += txt(L - 8, y0 + barH / 2 + 4, name, { size: 12, anchor: 'end' });
    let acc = 0;
    sh.forEach((v, i) => {
      const x0 = L + (acc / tot) * w, ww = (v / tot) * w;
      o += `<rect x="${x0}" y="${y0}" width="${ww}" height="${barH}" fill="${HFILL[i]}" stroke="#000" stroke-width="0.8"/>`;
      if (v >= 6) o += txt(x0 + ww / 2, y0 + barH / 2 + 4, Math.round(v), { size: 11, fill: i >= 2 ? '#fff' : '#000' });
      acc += v;
    });
  });
  const yb = T + rowH * Q5B.length - 6;
  for (let v = 0; v <= 100; v += 20) o += `<line x1="${L + v / 100 * w}" y1="${yb}" x2="${L + v / 100 * w}" y2="${yb + 4}" stroke="#000"/>` + txt(L + v / 100 * w, yb + 16, v, { size: 10 });
  o += txt(L + w, yb + 30, '（%）', { size: 10, anchor: 'end' });
  return o + '</svg>';
}

// ---------- 問6: サヘルの干ばつと土地利用 ----------
const NI = D.ghcn_niamey.annual;
const NIY = Object.keys(NI).map(Number).filter((y) => y >= 1950 && y <= 1981);
const ok = (y) => NI[String(y)] && NI[String(y)].days >= 330;
const base = NIY.filter((y) => y <= 1967 && ok(y)).map((y) => NI[String(y)].mm);
const nMean = base.reduce((a, b) => a + b, 0) / base.length;
function fig6() {
  const width = 600, height = 260, L = 50, R = 16, T = 24, B = 40, yMax = 1000;
  const w = width - L - R, h = height - T - B;
  const years = []; for (let yy = 1950; yy <= 1981; yy++) years.push(yy);
  const bw = w / years.length;
  const y = (v) => T + h - (v / yMax) * h;
  let o = svgOpen(width, height);
  for (let v = 0; v <= yMax; v += 200) o += `<line x1="${L}" y1="${y(v)}" x2="${L + w}" y2="${y(v)}" stroke="${v ? '#ddd' : '#000'}"/>` + txt(L - 6, y(v) + 4, v, { anchor: 'end' });
  years.forEach((yy, i) => {
    const x0 = L + i * bw;
    if (ok(yy)) o += `<rect x="${x0 + bw * 0.15}" y="${y(NI[String(yy)].mm)}" width="${bw * 0.7}" height="${y(0) - y(NI[String(yy)].mm)}" fill="#777" stroke="#000" stroke-width="0.6"/>`;
    else o += txt(x0 + bw / 2, y(0) - 6, '×', { size: 10 });
    if (yy % 5 === 0) o += `<line x1="${x0 + bw / 2}" y1="${y(0)}" x2="${x0 + bw / 2}" y2="${y(0) + 4}" stroke="#000"/>` + txt(x0 + bw / 2, y(0) + 16, yy, { size: 10 });
  });
  const xe = L + (1968 - 1950) * bw;
  o += `<line x1="${L}" y1="${y(nMean)}" x2="${xe}" y2="${y(nMean)}" stroke="#000" stroke-width="2" stroke-dasharray="6 3"/>`;
  o += `<line x1="${xe}" y1="${y(nMean)}" x2="${L + w}" y2="${y(nMean)}" stroke="#000" stroke-width="1" stroke-dasharray="2 3"/>`;
  o += `<rect x="${L}" y="${T}" width="${w}" height="${h}" fill="none" stroke="#000"/>`;
  o += txt(L - 6, T - 8, '(mm)', { size: 10, anchor: 'end' });
  o += txt(L + w, y(0) + 32, '（年）', { size: 10, anchor: 'end' });
  return o + '</svg>';
}
const NE = D.wb_ner;
const ng = (k, yy) => { const v = NE[k]?.NER?.[String(yy)]; if (v == null) throw new Error(`missing ${k} ${yy}`); return v; };
const Y6 = [1961, 1970, 1975, 1980, 1990, 2020];
const tab6 = tbl(['', ...Y6.map((yy) => `${yy}年`)], [
  ['人口（万人）', ...Y6.map((yy) => Math.round(ng('SP.POP.TOTL', yy) / 1e4).toLocaleString('en-US'))],
  ['耕地面積（万ha）', ...Y6.map((yy) => Math.round(ng('AG.LND.ARBL.HA', yy) / 1e4).toLocaleString('en-US'))],
  ['家畜の生産指数<br>（2014〜2016年＝100）', ...Y6.map((yy) => Math.round(ng('AG.PRD.LVSK.XD', yy)))],
  ['森林の割合（%）', ...Y6.map((yy) => (yy >= 1990 ? ng('AG.LND.FRST.ZS', yy).toFixed(2) : '—'))],
]);

const P = `
<h1>第3問　気象と災害（配点 21）</h1>
<p class="meta">解答番号 9 〜 14 ／ 目標 12分 ／ 通し演習13</p>
<p class="lead">気象とそれに伴う災害に関する次の問い（問1〜6）に答えよ。</p>

<section>
<p><span class="q">問1</span>　台風が日本に接近する時期は、地域によって異なる。次の図1は、7月と10月について、2001〜2020年に台風の中心が通過した経路を示したものであり、図中のＡ〜Ｃは日本のいくつかの地方の位置を示している。また、図2中のア〜ウは、Ａ〜Ｃのいずれかの地方について、台風の月別の平均接近数を示したものである。図1と図2をもとに、Ａ〜Ｃとア〜ウとの正しい組合せを、下の①〜⑥のうちから一つ選べ。${mark(9)}</p>
<p class="figtitle">図1</p>
${fig1tracks()}
<p class="src">線は、その月（日本時間）のうちに台風であった間の、6時間ごとの中心の位置を結んだもので、矢印は進んだ向きを示す。Ａは四国地方、Ｂは関東甲信地方、Ｃは伊豆諸島と小笠原諸島（Ｃの地点は2か所）。気象庁「台風位置表」により作成。</p>
<p class="figtitle">図2</p>
${fig1bars()}
<p class="src">接近数は、台風の中心がその地方のいずれかの気象官署などから300km以内に入った台風の数。1991〜2020年の平均値。値が0.05個未満の月は棒を描いていない。気象庁資料により作成。</p>
${choices(['Ａ', 'Ｂ', 'Ｃ'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問2</span>　冬の東北地方の日本海側では、地点によって雪の降り方が大きく異なる。次の図3は、東北地方の日本海側の一部について、地形と3地点Ａ〜Ｃの位置を示した地図と、地図中の線Ｘ－Ｘ′とＹ－Ｙ′に沿った地形断面であり、下の表1中のア〜ウは、Ａ〜Ｃのいずれかの地点における冬の気候の平年値を示したものである。Ａ〜Ｃとア〜ウとの正しい組合せを、下の①〜⑥のうちから一つ選べ。${mark(10)}</p>
<p class="figtitle">図3</p>
<img src="data:image/jpeg;base64,${tohokuPng}" alt="図3の地図" style="max-width:100%;width:660px;display:block;margin:8px auto">
${fig2profile()}
<p class="src">線Ｘ－Ｘ′はＢを、線Ｙ－Ｙ′はＣを通る東西方向の線。断面の高さは強調してある。地理院タイル（標高）により作成。</p>
<p class="figtitle">表1</p>
${tbl(['', '1月の日照時間<br>（時間）', '1月の降水量<br>（mm）', '降雪の深さの<br>年合計（cm）'],
  Q2.map(([s, st]) => [s, f1(nv(st, '1月', '日照時間')), f1(nv(st, '1月', '降水量')), Math.round(nv(st, '年', '降雪の深さ合計'))]))}
<p class="src">降雪の深さは、一定時間内に新たに積もった雪の深さ。1991〜2020年の平年値。気象庁資料により作成。</p>
${choices(['Ａ', 'Ｂ', 'Ｃ'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問3</span>　2018年9月4日、強い台風が近畿地方を通過し、各地で記録的な強風となった。次の図4は近畿地方とその周辺を示したもので、図中のＰとＱは気象観測地点、線ア〜エは台風の中心の経路の候補を示したものである。また、図5は、ＰとＱにおけるこの日の9時から18時までの1時間ごとの風向・風速と気圧を示したものである。台風は図4の範囲を南から北へ通過した。図5をもとに判断した台風の中心の経路として最も適当なものを、図4中のア〜エのうちから一つ選べ。${mark(11)}</p>
<p class="figtitle">図4</p>
${fig3map}
<p class="figtitle">図5</p>
${fig3wind()}
<p class="src">矢印は風が吹いていく向きを示し、上が北である（例：↑は南から吹く風）。風速は毎正時の前10分間の平均。気圧は毎正時の値を海面の高さに換算したもの。気象庁資料により作成。</p>
<ol class="opts"><li>①　ア</li><li>②　イ</li><li>③　ウ</li><li>④　エ</li></ol>
</section>

<section>
<p><span class="q">問4</span>　台風による高潮の危険性について調べるため、有明海の湾奥に広がる佐賀平野を取り上げた。次の図6は、この地域で想定される最大規模の高潮による浸水深を示したものであり、表2は図6中の地点カ〜クの標高を、表3は有明海に面した大浦と大阪湾に面した大阪の潮位を示したものである。図6と表2・表3をもとに述べた下の文章中の下線部①〜④のうちから、<b>適当でないもの</b>を一つ選べ。${mark(12)}</p>
<p class="figtitle">図6</p>
<img src="data:image/jpeg;base64,${sagaPng}" alt="図6" style="max-width:100%;width:100%;display:block;margin:8px auto">
<p class="src">佐賀県が公表した高潮浸水想定区域図（想定最大規模）による。国土地理院「重ねるハザードマップ」・地理院タイル（淡色地図）により作成。</p>
<div class="row" style="gap:24px;align-items:flex-start">
<div><p class="figtitle">表2</p>
${tbl(['地点', '標高（m）'], ['カ', 'キ', 'ク'].map((k) => [k, f1(SG[k].elev_m)]))}</div>
<div><p class="figtitle">表3</p>
${tbl(['', '満潮位の最高<br>（m）', '干潮位の最低<br>（m）', '1日の潮位差の<br>最大（m）'], [
  ['大浦', m2(TD.OU.max_high_cm_TP), m2(TD.OU.min_low_cm_TP), m2(TD.OU.max_daily_range_cm)],
  ['大阪', m2(TD.OS.max_high_cm_TP), m2(TD.OS.min_low_cm_TP), m2(TD.OS.max_daily_range_cm)]])}</div>
</div>
<p class="src">表2は地理院タイル（標高）による周辺の値の中央値。表3は2025年の天文潮位の推算値で、潮位は標高で示した。大浦は図6の範囲の南約15kmにある。気象庁資料により作成。</p>
<div class="memo">佐賀平野の海岸部は、干潟を堤防で囲んで陸地にする干拓によって南へ広がってきた。図6をみると、高潮による浸水が想定される範囲は、①<u>海岸線から北へ10km以上離れたところまで広がっている</u>。図6と表2・表3を合わせてみると、②<u>表2の地点のうち、浸水深の区分が最も浅い区域にある地点は、標高が最も高いが、その標高でも大浦の1日の潮位差の最大に及ばない</u>。表3をみると、有明海は潮位差が大きく、③<u>大浦の満潮位の最高は大阪の2倍以上で、大潮の満潮のころには地点キの標高を上回る</u>。このため、台風の接近が大潮の満潮と重なると浸水の危険が高まる。また、④<u>表2の地点のうち、浸水深が5m以上と想定される区域にある地点の標高は、いずれも大浦の満潮位の最高より低い</u>。</div>
</section>

<section>
<p><span class="q">問5</span>　海岸付近の標高の低い土地は、高潮や海面上昇の影響を受けやすい。次の図7は、いくつかの国について、国土面積に占める標高5m以下の土地の割合と、総人口に占める標高5m以下の土地に住む人口の割合を示したものであり、ア〜ウは、エジプト、バングラデシュ、ベトナムのいずれかである。また、図8は、図7中の5か国について、国土面積に占める標高別の土地の割合を示したものである。図7と図8をもとに、国名とア〜ウとの正しい組合せを、下の①〜⑥のうちから一つ選べ。${mark(13)}</p>
<p class="figtitle">図7</p>
${fig5()}
<p class="src">縦軸・横軸とも対数目盛。人口は2015年。World Bank資料（CIESINの推計）により作成。</p>
<p class="figtitle">図8</p>
${fig5b()}
<p class="src">数値は割合（%）。6%未満の数値は省略した。標高は約1km四方ごとの値。AWS Terrain Tiles（SRTMなどによる標高データ）、Natural Earthにより作成。</p>
${choices(['エジプト', 'バングラデシュ', 'ベトナム'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問6</span>　アフリカのサヘル地域では、1960年代末から干ばつが繰り返され、砂漠化が問題となった。次の図9は、ニジェールの首都ニアメの年降水量を示したものであり、表4は、ニジェールの人口と土地利用などの推移を示したものである。図9と表4をもとに述べた下の文章中の下線部①〜④のうちから、<b>適当でないもの</b>を一つ選べ。${mark(14)}</p>
<p class="figtitle">図9</p>
${fig6()}
<p class="src">×は観測値の欠けている日が多い年。太い破線は1950〜1967年の平均値（${Math.round(nMean)}mm）で、細い破線はその延長。NOAA資料により作成。</p>
<p class="figtitle">表4</p>
${tab6}
<p class="src">耕地は、一年生作物の作付地、一時的な牧草地、休閑地などで、果樹などの永年作物の栽培地を含まない。家畜の生産指数は、肉・牛乳・卵などの畜産物の生産量を指数で示したもの。森林の割合は国土面積に対する割合。World Bank資料（FAOの統計）により作成。</p>
<div class="memo">図9をみると、①<u>1968〜1981年の14年間のうち、ニアメの年降水量が1950〜1967年の平均値を上回ったのは1年だけである</u>。表4をみると、②<u>1961年から2020年にかけて人口は6倍以上に増えたが、耕地面積は2倍に満たず、1人当たりの耕地面積は4分の1以下になった</u>。1970年代の干ばつでは家畜が大量に死に、表4でも1975年の家畜の生産指数は1970年を下回っている。その後、家畜の生産指数は回復したが、③<u>人口1人当たりでみると、1980年の家畜の生産指数は1970年の水準に戻っていなかった</u>。④<u>森林の割合は1990年から2020年にかけて1ポイントも低下していないが、森林の面積は4割以上減少した</u>。こうした変化から、干ばつに加えて、人口の増加に伴う耕地の拡大や燃料用の樹木の伐採などが、植生を減らす要因となったと考えられる。</div>
</section>
<p class="src" style="margin-top:32px">統計の出典：気象庁「過去の気象データ検索」「台風の平年値」「潮位表」、World Bank, World Development Indicators、NOAA GHCN-Daily（いずれも2026年12月取得）。地図：Natural Earth（world-atlas）、国土地理院。</p>`;

const html = `<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>通し演習13 第3問 気象と災害</title>
${style}
<style>u{text-decoration:none;border-bottom:1.5px solid #000}</style>
</head><body><main>${P}</main></body></html>`;
writeFileSync(outDir + 'index.html', html);
console.log('wrote', (html.length / 1024).toFixed(0), 'KB', 'niamey mean', nMean.toFixed(1));
