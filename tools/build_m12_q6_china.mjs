// 通し演習12 第6問 中国の地誌 — 標高（AWS Terrain Tiles）、気候（NOAA GHCN-Daily）、World Bank WDI、中国の人口センサスで作成
// データ:
//   tools/data/m12_q6_china_dem.json  （東西断面と自治区の標高帯別面積割合。build_m12_q6_china_dem.py で 2026-12-01 作成）
//   tools/data/m12_q6_china_ghcn.json （観測所の月平均気温・月降水量 1991〜2020年。build_m12_q6_china_ghcn.py）
//   tools/data/m12_q6_china_wb.json   （World Bank WDI。build_m12_q6_china_data.py で 2026-12-01 取得）
//   tools/data/m12_q6/china_provinces_ne10m.geojson（Natural Earth 1:10m の省界）
//   人口センサスの数値（問4・問5）は下の CENSUS に記す。出典は kaisetsu.md。
import { writeFileSync, readFileSync, mkdirSync } from 'node:fs';
import { feature } from 'topojson-client';
import { geoPath, geoArea, geoBounds } from 'd3-geo';
import { geoRobinson } from 'd3-geo-projection';
const here = new URL('.', import.meta.url).pathname;
const style = readFileSync(here + 'page_style.html', 'utf-8');
const outDir = new URL('../practice/m12_q6_china/', import.meta.url).pathname;
mkdirSync(outDir, { recursive: true });
const DEM = JSON.parse(readFileSync(here + 'data/m12_q6_china_dem.json', 'utf-8'));
const CL = JSON.parse(readFileSync(here + 'data/m12_q6_china_ghcn.json', 'utf-8')).stations;
const W = JSON.parse(readFileSync(here + 'data/m12_q6_china_wb.json', 'utf-8')).data;
const PROV = JSON.parse(readFileSync(here + 'data/m12_q6/china_provinces_ne10m.geojson', 'utf-8'));
const topo10 = JSON.parse(readFileSync(here + 'node_modules/world-atlas/countries-10m.json', 'utf-8'));

// 人口センサス（国家統計局 第六次・第七次全国人口普査）。常住人口、現役軍人を含む全国の総数。
const CENSUS = {
  total: { 2010: 1339724852, 2020: 1411778724 },
  // 全国の人口に占める割合（%）: 第七次全国人口普査公報（第三号）表の2020年と2010年の比重
  share: { GD: [7.79, 8.93], HA: [7.02, 7.04], SC: [6.00, 5.93], HL: [2.86, 2.26] },
  // 民族別人口: 第七次全国人口普査公報（第二号）。2010年は「2020年の人口−増加数」で求めた
  han: { 2020: 1286311334, inc: 60378693 },
  minor: { 2020: 125467390, inc: 11675179 },
};

const nums = ['①', '②', '③', '④', '⑤', '⑥', '⑦', '⑧'];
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
const tbl = (head, rows) => `<table>${head.map((hr) => `<tr>${hr.map((h) => (typeof h === 'string' ? `<th>${h}</th>` : `<th colspan="${h.c || 1}" rowspan="${h.r || 1}">${h.t}</th>`)).join('')}</tr>`).join('')}${rows.map((r) => `<tr>${r.map((c, i) => (i === 0 ? `<th>${c}</th>` : `<td>${c}</td>`)).join('')}</tr>`).join('')}</table>`;
const svgOpen = (w, h) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}"><rect width="${w}" height="${h}" fill="#fff"/>`;
const txt = (x, y, s, { size = 11, anchor = 'middle', bold = false, fill = '#000' } = {}) =>
  `<text x="${x}" y="${y}" font-size="${size}" text-anchor="${anchor}" ${FONT}${bold ? ' font-weight="bold"' : ''} fill="${fill}">${s}</text>`;
const lbl = (x, y, s, size = 16) => {
  const w = s.length * size * 0.95 + 6, hh = size + 4;
  return `<rect x="${x - w / 2}" y="${y - hh + 4}" width="${w}" height="${hh}" fill="#fff" opacity="0.9"/>` + txt(x, y, s, { size, bold: true });
};
const fmt = (n) => Math.round(n).toLocaleString('en-US');

// ---------- 地図（中国とその周辺）。Natural Earth 1:10m の国界・省界 ----------
// 10m の多角形には向きが逆（面積が半球より大きい）ものがあるので、輪の向きを反転して直す（figs.mjs と同じ処理をここに写した）
const fixRing = (f) => {
  if (geoArea(f) <= 2 * Math.PI) return f;
  const rev = (poly) => poly.map((ring) => ring.slice().reverse());
  const gm = f.geometry.type === 'Polygon' ? { type: 'Polygon', coordinates: rev(f.geometry.coordinates) }
    : { type: 'MultiPolygon', coordinates: f.geometry.coordinates.map(rev) };
  return { ...f, geometry: gm };
};
const countries = { ...feature(topo10, topo10.objects.countries) };
countries.features = countries.features.filter((f) => {
  const [[a, b], [c, d]] = geoBounds(f);
  return c < a || !(c < 60 || a > 150 || d < 5 || b > 60);
}).map(fixRing).filter((f) => geoArea(f) <= 2 * Math.PI); // 直しきれない多角形（モルディブ）は描かない（図の範囲外）
function chinaMap({ width, height, extent, shade = {}, labels = [], lines = [], points = [], provLines = true }) {
  const [[w, s], [e, n]] = extent;
  const proj = geoRobinson().rotate([-105, 0]).fitExtent([[4, 4], [width - 4, height - 4]],
    { type: 'MultiPoint', coordinates: [[w, s], [e, n], [w, n], [e, s], [(w + e) / 2, n], [(w + e) / 2, s]] });
  const path = geoPath(proj.clipExtent([[-2, -2], [width + 2, height + 2]])).digits(1);
  const near = countries.features.filter((f) => ['156', '158', '344', '446'].includes(f.id) === false);
  let o = svgOpen(width, height);
  o += `<rect width="${width}" height="${height}" fill="#fff"/>`;
  // 周辺の国（海は白、陸は薄い灰色）
  for (const f of near) o += `<path d="${path(f)}" fill="#e8e8e8" stroke="#999" stroke-width="0.4"/>`;
  for (const f of countries.features.filter((f) => ['158', '344', '446'].includes(f.id))) o += `<path d="${path(f)}" fill="#e8e8e8" stroke="#999" stroke-width="0.4"/>`;
  // 中国の省
  for (const f of PROV.features) {
    const fill = shade[f.properties.iso] || '#fff';
    o += `<path d="${path(f)}" fill="${fill}" stroke="${provLines ? '#aaa' : 'none'}" stroke-width="0.5"/>`;
  }
  // 国界（中国）
  const chn = countries.features.find((f) => f.id === '156');
  o += `<path d="${path(chn)}" fill="none" stroke="#000" stroke-width="1.1"/>`;
  for (const ln of lines) {
    const coords = [];
    for (let lon = ln.w; lon <= ln.e + 1e-9; lon += 0.25) coords.push([Math.min(lon, ln.e), ln.lat]);
    coords.push([ln.e, ln.lat]);
    o += `<path d="${path({ type: 'LineString', coordinates: coords })}" fill="none" stroke="#000" stroke-width="2.4"/>`;
    const [x0, y0] = proj([ln.w, ln.lat]), [x1, y1] = proj([ln.e, ln.lat]);
    o += `<line x1="${x0}" y1="${y0 - 6}" x2="${x0}" y2="${y0 + 6}" stroke="#000" stroke-width="2"/><line x1="${x1}" y1="${y1 - 6}" x2="${x1}" y2="${y1 + 6}" stroke="#000" stroke-width="2"/>`;
    o += lbl(x0 - 14, y0 + 6, ln.label, 16);
  }
  for (const p of points) {
    const [x, y] = proj([p.lon, p.lat]);
    o += `<circle cx="${x}" cy="${y}" r="5" fill="#000" stroke="#fff" stroke-width="1.4"/>`;
    o += lbl(x + (p.dx ?? 0), y + (p.dy ?? -10), p.label, 16);
  }
  for (const l of labels) {
    const [x, y] = proj(l.at);
    o += lbl(x, y, l.label, l.size || 16);
  }
  o += `<rect width="${width}" height="${height}" fill="none" stroke="#000"/>`;
  return o + '</svg>';
}

// ---------- 問1: 東西断面 ----------
// ア=R（北緯27度）, イ=P（北緯40度）, ウ=Q（北緯34度）。正解 ④（P=イ, Q=ウ, R=ア）
const LINES = DEM.profiles.lines;
const fig1 = chinaMap({
  width: 600, height: 470, extent: [[72, 17], [136, 54]],
  lines: [
    { lat: LINES.P.lat, w: LINES.P.lon_w, e: LINES.P.lon_e, label: 'P' },
    { lat: LINES.Q.lat, w: LINES.Q.lon_w, e: LINES.Q.lon_e, label: 'Q' },
    { lat: LINES.R.lat, w: LINES.R.lon_w, e: LINES.R.lon_e, label: 'R' },
  ],
  points: [
    { lon: CL['シーニン'].lon, lat: CL['シーニン'].lat, label: 'A', dx: -16, dy: -8 },
    { lon: CL['ランチョウ'].lon, lat: CL['ランチョウ'].lat, label: 'B', dx: 14, dy: -8 },
    { lon: CL['フフホト'].lon, lat: CL['フフホト'].lat, label: 'C', dy: -10 },
  ],
});
function profilePanel(key, sym) {
  const pr = LINES[key];
  const width = 600, height = 150, L = 62, R = 14, T = 12, B = 22, yMax = 4000;
  const w = width - L - R, h = height - T - B;
  const n = pr.elev_m.length;
  const x = (i) => L + (i / (n - 1)) * w, y = (v) => T + h - (Math.max(0, v) / yMax) * h;
  let o = svgOpen(width, height);
  for (let v = 0; v <= yMax; v += 1000) o += `<line x1="${L}" y1="${y(v)}" x2="${L + w}" y2="${y(v)}" stroke="${v ? '#ccc' : '#000'}" stroke-width="0.6"/>` + txt(L - 5, y(v) + 4, v.toLocaleString('en-US'), { size: 10, anchor: 'end' });
  let d = `M${x(0)},${y(0)}`;
  pr.elev_m.forEach((v, i) => { d += ` L${x(i).toFixed(1)},${y(v).toFixed(1)}`; });
  d += ` L${x(n - 1)},${y(0)} Z`;
  o += `<path d="${d}" fill="#bbb" stroke="#000" stroke-width="0.9"/>`;
  o += `<rect x="${L}" y="${T}" width="${w}" height="${h}" fill="none" stroke="#000"/>`;
  o += txt(L - 30, T + 4, '(m)', { size: 10, anchor: 'end' });
  o += txt(L, T + h + 15, '西端', { size: 11, anchor: 'start' }) + txt(L + w, T + h + 15, '東端', { size: 11, anchor: 'end' });
  o += txt(18, T + h / 2 + 7, sym, { size: 18, bold: true });
  return o + '</svg>';
}
const fig2 = [['R', 'ア'], ['P', 'イ'], ['Q', 'ウ']].map(([k, s]) => profilePanel(k, s)).join('\n');

// ---------- 問2: 雨温図 ----------
// ア=C（フフホト）, イ=B（ランチョウ）, ウ=A（シーニン）。正解 ⑥（A=ウ, B=イ, C=ア）
function climo(name, sym) {
  const c = CL[name];
  const width = 250, height = 250, L = 40, R = 40, T = 30, B = 52, tMin = -20, tMax = 30, pMax = 200;
  const w = width - L - R, h = height - T - B;
  const xm = (i) => L + (i + 0.5) * (w / 12);
  const yt = (v) => T + h - ((v - tMin) / (tMax - tMin)) * h, yp = (v) => T + h - (v / pMax) * h;
  let o = svgOpen(width, height);
  o += txt(width / 2, 19, sym, { size: 17, bold: true });
  for (let v = tMin; v <= tMax; v += 10) {
    o += `<line x1="${L}" y1="${yt(v)}" x2="${L + w}" y2="${yt(v)}" stroke="${v === 0 ? '#888' : '#ddd'}" stroke-width="0.6"/>`;
    o += txt(L - 4, yt(v) + 4, v, { size: 10, anchor: 'end' });
    o += txt(L + w + 4, yt(v) + 4, Math.round(((v - tMin) / (tMax - tMin)) * pMax), { size: 10, anchor: 'start' });
  }
  o += txt(L - 2, T - 12, '(℃)', { size: 10, anchor: 'end' }) + txt(L + w + 2, T - 12, '(mm)', { size: 10, anchor: 'start' });
  c.PRCP.forEach((p, i) => { const bw = (w / 12) * 0.62; o += `<rect x="${xm(i) - bw / 2}" y="${yp(p)}" width="${bw}" height="${T + h - yp(p)}" fill="#aaa" stroke="#000" stroke-width="0.5"/>`; });
  o += `<polyline points="${c.TAVG.map((t, i) => `${xm(i).toFixed(1)},${yt(t).toFixed(1)}`).join(' ')}" fill="none" stroke="#000" stroke-width="1.8"/>`;
  c.TAVG.forEach((t, i) => { o += `<circle cx="${xm(i).toFixed(1)}" cy="${yt(t).toFixed(1)}" r="2.3" fill="#000"/>`; });
  o += `<rect x="${L}" y="${T}" width="${w}" height="${h}" fill="none" stroke="#000"/>`;
  for (const i of [0, 3, 6, 9]) o += txt(xm(i), T + h + 13, `${i + 1}`, { size: 10 });
  o += txt(L + w, T + h + 13, '月', { size: 10, anchor: 'start' });
  o += txt(width / 2, T + h + 32, `年平均気温 ${c.TAVG_year.toFixed(1)}℃`, { size: 11 });
  o += txt(width / 2, T + h + 47, `年降水量 ${fmt(c.PRCP_year)}mm`, { size: 11 });
  return o + '</svg>';
}
const fig3 = `<div class="row">${climo('フフホト', 'ア')}${climo('ランチョウ', 'イ')}${climo('シーニン', 'ウ')}</div>`;

// ---------- 問3: 穀物の単収と食料の輸入 ----------
// サ=ベトナム, シ=中国。正解 ③（シ・ｆ）。Ｘは表1の生産量÷収穫面積で中国の単収を求め、図4の線と照合して決まる。
// Ｙは表2の割合×輸入総額の計算で決まる（割合の変化を無視すると「10倍余り」を選ぶ）
const YRS = Array.from({ length: 34 }, (_, i) => 1990 + i);
function yieldPanel() {
  const width = 560, height = 320, L = 46, R = 50, T = 30, B = 30, yMin = 2, yMax = 7;
  const w = width - L - R, h = height - T - B;
  const x = (yy) => L + ((yy - 1990) / 33) * w, y = (v) => T + h - ((v - yMin) / (yMax - yMin)) * h;
  let o = svgOpen(width, height);
  o += txt(L - 4, T - 10, '(t/ha)', { size: 10, anchor: 'start' });
  for (let v = yMin; v <= yMax + 1e-9; v += 0.5) {
    const major = Math.abs(v - Math.round(v)) < 1e-9;
    o += `<line x1="${L}" y1="${y(v)}" x2="${L + w}" y2="${y(v)}" stroke="${major ? '#bbb' : '#e4e4e4'}" stroke-width="0.6"/>`;
    if (major) o += txt(L - 5, y(v) + 4, v, { size: 10, anchor: 'end' });
  }
  for (let yy = 1990; yy <= 2023; yy += 1) if (yy % 5 === 0) o += `<line x1="${x(yy)}" y1="${T}" x2="${x(yy)}" y2="${T + h}" stroke="#e4e4e4" stroke-width="0.6"/>`;
  for (const yy of [1990, 2000, 2010, 2020]) o += txt(x(yy), T + h + 15, yy, { size: 10 });
  o += txt(L + w, T + h + 15, '(年)', { size: 10, anchor: 'start' });
  const S = [['JPN', '日本', '1.3', ''], ['VNM', 'サ', '2.3', '7 4'], ['CHN', 'シ', '2.3', '']];
  const endOff = { CHN: -6, JPN: 3, VNM: 9 };
  for (const [c, name, sw, dash] of S) {
    const pts = YRS.map((yy) => `${x(yy).toFixed(1)},${y(g(c, 'AG.YLD.CREL.KG', yy) / 1000).toFixed(1)}`);
    o += `<polyline points="${pts.join(' ')}" fill="none" stroke="#000" stroke-width="${sw}"${dash ? ` stroke-dasharray="${dash}"` : ''}/>`;
    const v = g(c, 'AG.YLD.CREL.KG', 2023) / 1000;
    o += txt(L + w + 5, y(v) + 4 + endOff[c], name, { size: name.length > 1 ? 11 : 13, anchor: 'start', bold: name.length === 1 });
  }
  o += `<rect x="${L}" y="${T}" width="${w}" height="${h}" fill="none" stroke="#000"/>`;
  return o + '</svg>';
}
const fig4 = yieldPanel();
const crel = (c, k, y) => fmt(g(c, k, y) / 1e4);
const imp = (c, y) => fmt(g(c, 'TM.VAL.MRCH.CD.WT', y) / 1e8);
const food = (c, y) => g(c, 'TM.VAL.FOOD.ZS.UN', y).toFixed(1);

// ---------- 問4: 省別人口の割合 ----------
// J=広東省, K=河南省, L=四川省, M=黒竜江省。正誤の組合せ。正解 ⑦（ｘ誤・ｙ誤・ｚ正）
//   ｘ（J）: 背景は正しいが、数値（全国の増加数の3分の1以上）が誤り（約30%）→ 計算で崩れる
//   ｙ（K）: 数値（500万人以上増、Lより多い）は正しいが、背景（転入超過）が誤り → 計算の後に知識で崩れる
//   ｚ（L）: 割合は低下したが人口は増加（計算しないと誤りに見える）。省外からの流入は113万→259万人（+146.1万）で後半も正しい
// 河南省: 2020年に省外へ流出1,610万人（2010年比+595万人）、省外から流入127万人（河南省統計局の発表、第七次人口普査）
const fig5 = chinaMap({
  width: 560, height: 430, extent: [[72, 17], [136, 54]],
  shade: { 'CN-GD': '#888', 'CN-HA': '#888', 'CN-SC': '#888', 'CN-HL': '#888' },
  labels: [{ at: [113.3, 23.4], label: 'J' }, { at: [113.6, 33.9], label: 'K' }, { at: [102.6, 30.4], label: 'L' }, { at: [127.8, 47.6], label: 'M' }],
});
const SH = CENSUS.share;
const pop = (sh, y) => (sh / 100) * CENSUS.total[y];
const oku = (n) => { const man = Math.round(n / 1e4); return `${Math.floor(man / 1e4)}億${(man % 1e4).toLocaleString('en-US')}万`; };

// ---------- 問5: 自治区の標高帯 ----------
// カ=甘粛省, キ=内モンゴル自治区, ク=新疆ウイグル自治区。正解 ⑤（ク・ｆ）
const BR = DEM.bands.regions;
function bandFig() {
  const rows = [['チベット自治区', BR['CN-XZ'].shares], ['カ', BR['CN-GS'].shares], ['キ', BR['CN-NM'].shares], ['ク', BR['CN-XJ'].shares]];
  const fills = ['#fff', '#ddd', '#aaa', '#777', '#444', '#111'];
  const names = ['500m未満', '500〜1,000m', '1,000〜2,000m', '2,000〜3,000m', '3,000〜4,000m', '4,000m以上'];
  const width = 600, L = 120, R = 16, T = 12, bh = 34, gap = 18, w = width - L - R;
  const height = T + rows.length * (bh + gap) + 76;
  let o = svgOpen(width, height);
  rows.forEach(([name, sh], r) => {
    const y0 = T + r * (bh + gap);
    o += txt(L - 8, y0 + bh / 2 + 5, name, { size: name.length > 1 ? 12 : 16, anchor: 'end', bold: name.length === 1 });
    let x0 = L;
    sh.forEach((v, i) => {
      const ww = (v / 100) * w;
      o += `<rect x="${x0}" y="${y0}" width="${ww}" height="${bh}" fill="${fills[i]}" stroke="#000" stroke-width="0.6"/>`;
      if (v >= 4.5) o += txt(x0 + ww / 2, y0 + bh / 2 + 4, Math.round(v), { size: 11, fill: i >= 4 ? '#fff' : '#000' });
      x0 += ww;
    });
  });
  const ay = T + rows.length * (bh + gap) - 6;
  for (let v = 0; v <= 100; v += 20) o += `<line x1="${L + (v / 100) * w}" y1="${ay - 4}" x2="${L + (v / 100) * w}" y2="${ay}" stroke="#000"/>` + txt(L + (v / 100) * w, ay + 13, v, { size: 10 });
  o += txt(L + w, ay + 27, '(%)', { size: 10, anchor: 'middle' });
  names.forEach((nm, i) => {
    const lx = 60 + (i % 3) * 180, ly = ay + 40 + Math.floor(i / 3) * 22;
    o += `<rect x="${lx}" y="${ly - 11}" width="20" height="13" fill="${fills[i]}" stroke="#000" stroke-width="0.6"/>` + txt(lx + 26, ly, nm, { size: 11, anchor: 'start' });
  });
  return o + '</svg>';
}
const hanPrev = CENSUS.han[2020] - CENSUS.han.inc, minPrev = CENSUS.minor[2020] - CENSUS.minor.inc;
const man = (n) => Math.round(n / 1e4).toLocaleString('en-US');

const P = `
<h1>第6問　中国の地誌（配点 17）</h1>
<p class="meta">解答番号 26 〜 30 ／ 目標 10分 ／ 通し演習12</p>
<p class="lead">中国の地域的な特徴に関する次の問い（問1〜5）に答えよ。</p>

<section>
<p><span class="q">問1</span>　次の図1中の線Ｐ〜Ｒは、緯線に沿って中国の国内を東西に結んだものである。また、後の図2中のア〜ウは、Ｐ〜Ｒのいずれかに沿った地形の断面を示したものである。Ｐ〜Ｒとア〜ウとの正しい組合せを、後の①〜⑥のうちから一つ選べ。${mark(26)}</p>
<p class="figtitle">図1</p>
${fig1}
<p class="src">図中の地点Ａ〜Ｃは問2で用いる。国界・省界は Natural Earth による。</p>
<p class="figtitle">図2</p>
${fig2}
<p class="src">それぞれの線の西端から東端までを同じ横幅で示した。高さは強調して表現してある。<br>AWS Terrain Tiles の標高データにより作成。</p>
${choices(['Ｐ', 'Ｑ', 'Ｒ'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問2</span>　次の図3中のア〜ウは、図1中の地点Ａ〜Ｃのいずれかにおける月平均気温と月降水量を示したものである。Ａ〜Ｃとア〜ウとの正しい組合せを、後の①〜⑥のうちから一つ選べ。${mark(27)}</p>
<p class="figtitle">図3</p>
${fig3}
<p class="src">1991〜2020年の平均値（Ｂは、欠測の少ない18年分の平均値）。NOAA GHCN-Daily により作成。</p>
${choices(['Ａ', 'Ｂ', 'Ｃ'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問3</span>　中国では、経済成長にともなって農業の生産や食料の貿易が大きく変化してきた。次の図4は、日本と、中国、ベトナムのいずれかであるサ・シについて、穀物の単収（単位面積当たりの収穫量）の推移を示したものである。また、表1は日本と中国の穀物の生産量と収穫面積を、表2は日本と中国の商品輸入額と、そのうち食料が占める割合を示したものである。図4と表1・表2について述べた後の文章中の空欄Ｘに当てはまる記号と、空欄Ｙに当てはまる文との組合せとして最も適当なものを、後の①〜④のうちから一つ選べ。${mark(28)}</p>
<p class="figtitle">図4</p>
${fig4}
<p class="src">World Bank資料（FAOの統計）により作成。</p>
<p class="figtitle">表1</p>
${tbl([[{ t: '', r: 2 }, { t: '穀物の生産量（万t）', c: 2 }, { t: '穀物の収穫面積（万ha）', c: 2 }], ['2000年', '2023年', '2000年', '2023年']], [['日本', crel('JPN', 'AG.PRD.CREL.MT', 2000), crel('JPN', 'AG.PRD.CREL.MT', 2023), crel('JPN', 'AG.LND.CREL.HA', 2000), crel('JPN', 'AG.LND.CREL.HA', 2023)], ['中国', crel('CHN', 'AG.PRD.CREL.MT', 2000), crel('CHN', 'AG.PRD.CREL.MT', 2023), crel('CHN', 'AG.LND.CREL.HA', 2000), crel('CHN', 'AG.LND.CREL.HA', 2023)]])}
<p class="src">穀物は、米（もみ）、小麦、とうもろこし、大麦などの合計。World Bank資料（FAOの統計）により作成。</p>
<p class="figtitle">表2</p>
${tbl([[{ t: '', r: 2 }, { t: '商品輸入額（億ドル）', c: 2 }, { t: '食料の割合（%）', c: 2 }], ['2000年', '2023年', '2000年', '2023年']], [['日本', imp('JPN', 2000), imp('JPN', 2023), food('JPN', 2000), food('JPN', 2023)], ['中国', imp('CHN', 2000), imp('CHN', 2023), food('CHN', 2000), food('CHN', 2023)]])}
<p class="src">食料の割合は、商品輸入額に占める食料の輸入額の割合。食料には、穀物、肉類、油脂のほか、大豆などの油料種子を含む。<br>World Bank資料により作成。</p>
<div class="memo">図4のサとシのうち、中国に該当するのは（　Ｘ　）である。また、表2から中国の食料の輸入額を求めると、（　Ｙ　）。</div>
<p>Ｙ　ｆ　2023年は2000年の20倍以上となり、2023年には日本の食料の輸入額の3倍を上回っている<br>
　　ｇ　2023年は2000年の10倍余りにとどまり、2023年には日本の食料の輸入額の3倍に達していない</p>
${two2('Ｘ', ['サ', 'シ'], 'Ｙ', ['ｆ', 'ｇ'])}
</section>

<section>
<p><span class="q">問4</span>　1980年代以降の中国では、工業化の進み方の地域差を背景に、省をこえた人口移動が活発になった。次の図5は、中国の四つの省Ｊ〜Ｍの位置を示したものであり、表3は、Ｊ〜Ｍの人口が全国の人口に占める割合を示したものである。表3の割合に全国の人口を掛けて2010年と2020年の各省の人口を概算し、その結果と背景について述べた後の文ｘ〜ｚの正誤の組合せとして正しいものを、後の①〜⑧のうちから一つ選べ。${mark(29)}</p>
<p class="figtitle">図5</p>
${fig5}
<p class="figtitle">表3</p>
${tbl([['', 'Ｊ', 'Ｋ', 'Ｌ', 'Ｍ']], [['2010年（%）', ...['GD', 'HA', 'SC', 'HL'].map((k) => SH[k][0].toFixed(2))], ['2020年（%）', ...['GD', 'HA', 'SC', 'HL'].map((k) => SH[k][1].toFixed(2))]])}
<p class="src">全国の人口は、2010年が${oku(CENSUS.total[2010])}人、2020年が${oku(CENSUS.total[2020])}人。いずれも人口センサスによる常住人口。<br>中国国家統計局の資料により作成。</p>
<p class="stmt">ｘ　Ｊでは、人口が2,000万人以上増加し、その増加数は全国の人口の増加数の3分の1以上を占めた。改革開放政策のもとで経済特区が設けられ、外国企業の進出によって輸出向けの工業が集積し、他の省から多くの人々が移り住んだことが背景にある。</p>
<p class="stmt">ｙ　Ｋでは、全国の人口に占める割合はほとんど変わらなかったが、人口は500万人以上増加し、その増加数はＬを上回った。沿海部から工場が移転してきたことにより、他の省からの転入が他の省への転出を上回ったことが背景にある。</p>
<p class="stmt">ｚ　Ｌでは、全国の人口に占める割合は低下したが、人口は300万人以上増加した。Ｌは省外へ働きに出る人が多い省の一つであるが、この10年間には、省外から移り住んだ人も増加した。</p>
${choices(['ｘ', 'ｙ', 'ｚ'], [['正', '正', '正', '正', '誤', '誤', '誤', '誤'], ['正', '正', '誤', '誤', '正', '正', '誤', '誤'], ['正', '誤', '正', '誤', '正', '誤', '正', '誤']])}
</section>

<section>
<p><span class="q">問5</span>　中国には多くの少数民族が暮らし、少数民族の自治区が設けられている。次の図6は、チベット自治区と、甘粛省、新疆ウイグル自治区、内モンゴル自治区のいずれかであるカ〜クについて、標高帯別の面積の割合を示したものであり、表4は、中国の漢族と少数民族の人口を示したものである。図6と表4について述べた後の文章中の空欄Ｘに当てはまる記号と、空欄Ｙに当てはまる文との組合せとして最も適当なものを、後の①〜⑥のうちから一つ選べ。${mark(30)}</p>
<p class="figtitle">図6</p>
${bandFig()}
<p class="src">AWS Terrain Tiles の標高データと Natural Earth の境界により作成。</p>
<p class="figtitle">表4</p>
${tbl([['', '2010年（万人）', '2020年（万人）']], [['漢族', man(hanPrev), man(CENSUS.han[2020])], ['少数民族', man(minPrev), man(CENSUS.minor[2020])]])}
<p class="src">人口センサスによる。中国国家統計局の資料により作成。</p>
<div class="memo">図6のカ〜クのうち、新疆ウイグル自治区に該当するのは（　Ｘ　）である。新疆ウイグル自治区をはじめとする自治区には少数民族が多く暮らしている。表4から2010年から2020年にかけての人口の増加率を求めると、少数民族の増加率は（　Ｙ　）。</div>
<p>Ｙ　ｆ　漢族の増加率の2倍を上回った<br>
　　ｇ　漢族の増加率を上回ったが、その2倍には達しなかった</p>
${choices(['Ｘ', 'Ｙ'], [['カ', 'カ', 'キ', 'キ', 'ク', 'ク'], ['ｆ', 'ｇ', 'ｆ', 'ｇ', 'ｆ', 'ｇ']])}
</section>
<p class="src" style="margin-top:32px">標高：AWS Terrain Tiles（terrarium）。気候：NOAA GHCN-Daily。統計：World Bank, World Development Indicators（2026年12月取得）、中国国家統計局（第六次・第七次全国人口普査）。地図：Natural Earth。</p>`;

const html = `<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>通し演習12 第6問 中国の地誌</title>
${style}
<style>u{text-decoration:none;border-bottom:1.5px solid #000}p.stmt{margin:6px 0;padding-left:1.5em;text-indent:-1.5em}</style>
</head><body><main>${P}</main></body></html>`;
writeFileSync(outDir + 'index.html', html);
console.log('wrote', (html.length / 1024).toFixed(0), 'KB');
