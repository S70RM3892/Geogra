// 共通テスト風の図（白黒の地図・グラフ）をSVG文字列で作る
import { readFileSync } from 'node:fs';
import { feature, mesh } from 'topojson-client';
import { geoPath, geoGraticule10, geoMercator, geoBounds, geoArea } from 'd3-geo';
import { geoRobinson } from 'd3-geo-projection';

const here = new URL('.', import.meta.url).pathname;
const topo50 = JSON.parse(readFileSync(here + 'node_modules/world-atlas/countries-50m.json'));
const topo110 = JSON.parse(readFileSync(here + 'node_modules/world-atlas/countries-110m.json'));
let topo10 = null; // 島の小さい地図用（detail: 10）。重いので使うときだけ読む
const getTopo10 = () => (topo10 ??= JSON.parse(readFileSync(here + 'node_modules/world-atlas/countries-10m.json')));

const FONT = `font-family="'Hiragino Mincho ProN','Yu Mincho','IPAMincho',serif"`;
let clipSeq = 0;
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');

function label(x, y, text, { size = 15, anchor = 'middle', box = true } = {}) {
  const w = text.length * size * 0.75 + 6;
  const h = size + 4;
  const rect = box
    ? `<rect x="${x - (anchor === 'middle' ? w / 2 : 0)}" y="${y - h + 4}" width="${w}" height="${h}" fill="#fff" stroke="none" opacity="0.85"/>`
    : '';
  return `${rect}<text x="${x}" y="${y}" font-size="${size}" text-anchor="${anchor}" ${FONT} font-weight="bold">${esc(text)}</text>`;
}

// 地図: shaded = [{id:'356', fill:'#555', label:'B', at:[lon,lat]}], points = [{lon,lat,label,dx,dy}]
export function map({
  width = 640, height = 340, projection = 'robinson', extent = null, rotate = [-10, 0],
  shaded = [], points = [], graticule = false, detail = 110, caption = '', marker = 'dot', lines = [],
}) {
  const topo = detail === 10 ? getTopo10() : detail === 50 ? topo50 : topo110;
  let countries = feature(topo, topo.objects.countries);
  let borders;
  if (detail === 10 && extent) {
    // 10mは重いので、表示範囲（少し広げる）に掛かる国だけを描く
    const [[w0, s0], [e0, n0]] = extent;
    const hit = (f) => { const [[a, b], [c, d]] = geoBounds(f); return !(c < w0 - 2 || a > e0 + 2 || d < s0 - 2 || b > n0 + 2) || c < a; };
    // 球面上で向きが逆の多角形（面積が半球より大きい）は、輪の向きを反転して直す
    const fix = (f) => {
      if (geoArea(f) <= 2 * Math.PI) return f;
      const rev = (poly) => poly.map((ring) => ring.slice().reverse());
      const g = f.geometry.type === 'Polygon' ? { type: 'Polygon', coordinates: rev(f.geometry.coordinates) }
        : { type: 'MultiPolygon', coordinates: f.geometry.coordinates.map(rev) };
      return { ...f, geometry: g };
    };
    const ids = new Set(countries.features.filter((f) => geoArea(f) <= 2 * Math.PI && hit(f)).map((f) => f.id));
    countries = { ...countries, features: countries.features.filter((f) => ids.has(f.id)).map(fix) };
    borders = mesh(topo, topo.objects.countries, (a, b) => a !== b && (ids.has(a.id) || ids.has(b.id)));
  } else {
    borders = mesh(topo, topo.objects.countries, (a, b) => a !== b);
  }
  let proj = projection === 'mercator' ? geoMercator() : geoRobinson().rotate(rotate);
  if (extent) {
    // extent: [[lonW, latS], [lonE, latN]]
    const [[w, s], [e, n]] = extent;
    const box = { type: 'Polygon', coordinates: [[[w, s], [e, s], [e, n], [w, n], [w, s]]] };
    proj = proj.fitExtent([[4, 4], [width - 4, height - 4]], { type: 'MultiPoint', coordinates: [[w, s], [e, n], [w, n], [e, s]] });
    void box;
  } else {
    proj = proj.fitExtent([[4, 4], [width - 4, height - 4]], { type: 'Sphere' });
  }
  if (detail === 10 && extent) proj = proj.clipExtent([[-2, -2], [width + 2, height + 2]]); // 表示範囲の外を捨てて軽くする
  const path = detail === 10 ? geoPath(proj).digits(1) : geoPath(proj);
  const fillOf = new Map(shaded.map((s) => [s.id, s.fill || '#666']));
  const cid = 'clip' + (++clipSeq);
  let out = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}">`;
  out += `<defs><clipPath id="${cid}"><rect width="${width}" height="${height}"/></clipPath></defs><g clip-path="url(#${cid})">`;
  out += `<rect width="${width}" height="${height}" fill="#fff"/>`;
  if (!extent) out += `<path d="${path({ type: 'Sphere' })}" fill="#fff" stroke="#000" stroke-width="1"/>`;
  if (graticule) out += `<path d="${path(geoGraticule10())}" fill="none" stroke="#bbb" stroke-width="0.4"/>`;
  for (const f of countries.features) {
    const fill = fillOf.get(f.id) || '#e6e6e6';
    out += `<path d="${path(f)}" fill="${fill}" stroke="none"/>`;
  }
  out += `<path d="${path(borders)}" fill="none" stroke="#777" stroke-width="0.4"/>`;
  for (const s of shaded) {
    if (!s.label) continue;
    const [x, y] = proj(s.at);
    out += label(x, y, s.label, { size: 16 });
  }
  for (const ln of lines) {
    out += `<path d="${path({ type: 'LineString', coordinates: ln.coords })}" fill="none" stroke="#000" stroke-width="2.2"/>`;
    const [lx, ly] = proj(ln.coords[ln.coords.length - 1]);
    out += label(lx + 6, ly + 6, ln.label, { size: 15, anchor: 'start' });
  }
  for (const p of points) {
    const [x, y] = proj([p.lon, p.lat]);
    out += marker === 'dot'
      ? `<circle cx="${x}" cy="${y}" r="4.5" fill="#000" stroke="#fff" stroke-width="1.2"/>`
      : `<rect x="${x - 4}" y="${y - 4}" width="8" height="8" fill="#000"/>`;
    out += label(x + (p.dx ?? 0), y + (p.dy ?? -9), p.label, { size: 16 });
  }
  out += `<rect width="${width}" height="${height}" fill="none" stroke="#000" stroke-width="1"/>`;
  out += `</g></svg>`;
  return wrapFig(out, caption);
}

// 人口ピラミッド: male/female は 0-4歳から85歳以上までの割合（%、18階級）
export function pyramid({ male, female, title, width = 230, height = 270, max = 12 }) {
  const ages = male.length;
  const top = 28, bottom = 34, mid = width / 2, gap = 16;
  const barH = (height - top - bottom) / ages;
  const scale = (mid - gap - 10) / max;
  let s = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}">`;
  s += `<rect width="${width}" height="${height}" fill="#fff"/>`;
  s += `<text x="${mid}" y="18" font-size="15" text-anchor="middle" ${FONT} font-weight="bold">${esc(title)}</text>`;
  s += `<text x="${mid - gap - 4}" y="${top + 10}" font-size="10" text-anchor="end" ${FONT}>男</text>`;
  s += `<text x="${mid + gap + 4}" y="${top + 10}" font-size="10" text-anchor="start" ${FONT}>女</text>`;
  for (let i = 0; i < ages; i++) {
    const y = height - bottom - (i + 1) * barH;
    const wm = male[i] * scale, wf = female[i] * scale;
    s += `<rect x="${mid - gap / 2 - wm}" y="${y}" width="${wm}" height="${barH - 0.6}" fill="#444"/>`;
    s += `<rect x="${mid + gap / 2}" y="${y}" width="${wf}" height="${barH - 0.6}" fill="#999"/>`;
    if (i % 4 === 0) s += `<text x="${mid}" y="${y + barH - 2}" font-size="8" text-anchor="middle" ${FONT}>${i * 5}</text>`;
  }
  const yAxis = height - bottom;
  s += `<line x1="8" y1="${yAxis}" x2="${width - 8}" y2="${yAxis}" stroke="#000" stroke-width="0.8"/>`;
  for (const v of [0, max / 2, max]) {
    for (const dir of [-1, 1]) {
      const x = mid + dir * (gap / 2 + v * scale);
      s += `<line x1="${x}" y1="${yAxis}" x2="${x}" y2="${yAxis + 4}" stroke="#000"/>`;
      s += `<text x="${x}" y="${yAxis + 15}" font-size="9" text-anchor="middle" ${FONT}>${v}</text>`;
    }
  }
  s += `<text x="${mid}" y="${height - 4}" font-size="9" text-anchor="middle" ${FONT}>（%）</text>`;
  s += `</svg>`;
  return s;
}

// 折れ線グラフ: series = [{name:'ア', values:[...], dash:''}], xs = [1960, ...]
export function lineChart({ xs, series, yMax = 100, yStep = 20, yLabel = '', width = 520, height = 300, caption = '' }) {
  const L = 52, R = 50, T = 24, B = 40;
  const x = (v) => L + ((v - xs[0]) / (xs[xs.length - 1] - xs[0])) * (width - L - R);
  const y = (v) => height - B - (v / yMax) * (height - T - B);
  let s = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}">`;
  s += `<rect width="${width}" height="${height}" fill="#fff"/>`;
  for (let v = 0; v <= yMax; v += yStep) {
    s += `<line x1="${L}" y1="${y(v)}" x2="${width - R}" y2="${y(v)}" stroke="${v === 0 ? '#000' : '#ccc'}" stroke-width="${v === 0 ? 1 : 0.6}"/>`;
    s += `<text x="${L - 6}" y="${y(v) + 4}" font-size="11" text-anchor="end" ${FONT}>${v}</text>`;
  }
  s += `<line x1="${L}" y1="${y(0)}" x2="${L}" y2="${y(yMax)}" stroke="#000"/>`;
  s += `<text x="${L - 6}" y="${T - 8}" font-size="11" text-anchor="end" ${FONT}>${esc(yLabel)}</text>`;
  for (const v of xs) {
    if (v % 5 !== 0) continue;
    s += `<line x1="${x(v)}" y1="${y(0)}" x2="${x(v)}" y2="${y(0) + 4}" stroke="#000"/>`;
    s += `<text x="${x(v)}" y="${y(0) + 18}" font-size="11" text-anchor="middle" ${FONT}>${v}</text>`;
  }
  s += `<text x="${width - R + 8}" y="${y(0) + 18}" font-size="11" ${FONT}>（年）</text>`;
  for (const ser of series) {
    const pts = xs.map((v, i) => `${x(v)},${y(ser.values[i])}`).join(' ');
    s += `<polyline points="${pts}" fill="none" stroke="#000" stroke-width="2" stroke-dasharray="${ser.dash || ''}"/>`;
    const last = ser.values[ser.values.length - 1];
    s += label(width - R + 14, y(last) + 5 + (ser.labelDy || 0), ser.name, { size: 15, anchor: 'start', box: false });
  }
  s += `</svg>`;
  return wrapFig(s, caption);
}

function wrapFig(svg, caption) {
  return caption ? `<figure>${svg}<figcaption>${esc(caption)}</figcaption></figure>` : svg;
}

// 円グラフ: slices = [{label:'オーストラリア', value:54}]（値は%）
export function pie({ slices, title = '', size = 260, caption = '' }) {
  const r = size * 0.36, cx = size / 2, cy = size / 2 + 12;
  const fills = ['#333', '#777', '#aaa', '#ddd', '#fff'];
  let s = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${size} ${size + 20}" width="${size}" height="${size + 20}">`;
  s += `<rect width="${size}" height="${size + 20}" fill="#fff"/>`;
  s += `<text x="${cx}" y="16" font-size="16" text-anchor="middle" ${FONT} font-weight="bold">${esc(title)}</text>`;
  let a0 = -Math.PI / 2;
  slices.forEach((sl, i) => {
    const a1 = a0 + (sl.value / 100) * 2 * Math.PI;
    const large = a1 - a0 > Math.PI ? 1 : 0;
    const p = (a) => [cx + r * Math.cos(a), cy + r * Math.sin(a)];
    const [x0, y0] = p(a0), [x1, y1] = p(a1);
    s += `<path d="M${cx},${cy} L${x0},${y0} A${r},${r} 0 ${large} 1 ${x1},${y1} Z" fill="${sl.fill || fills[i % fills.length]}" stroke="#000" stroke-width="1"/>`;
    const am = (a0 + a1) / 2, lr = r * 0.62;
    const dark = (sl.fill || fills[i % fills.length]) === '#333';
    const tx = cx + lr * Math.cos(am), ty = cy + lr * Math.sin(am);
    s += `<text x="${tx}" y="${ty - 2}" font-size="11" text-anchor="middle" ${FONT} fill="${dark ? '#fff' : '#000'}">${esc(sl.label)}</text>`;
    s += `<text x="${tx}" y="${ty + 12}" font-size="11" text-anchor="middle" ${FONT} fill="${dark ? '#fff' : '#000'}">${sl.value}</text>`;
    a0 = a1;
  });
  s += `<text x="${size - 6}" y="${size + 14}" font-size="10" text-anchor="end" ${FONT}>（%）</text>`;
  return wrapFig(s + `</svg>`, caption);
}

// 帯グラフ: rows = [{name:'日本', values:[3,24,73]}], legend = ['農林水産業','P','Q']
export function bands({ rows, legend, width = 560, caption = '', fills: fillsOpt = null }) {
  const L = 70, R = 44, T = 40, rowH = 34, gap = 14;
  const height = T + rows.length * (rowH + gap) + 30;
  const fills = fillsOpt || ['#333', '#999', '#fff'];
  const w = width - L - R;
  let s = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}">`;
  s += `<rect width="${width}" height="${height}" fill="#fff"/>`;
  legend.forEach((lg, i) => {
    const x = L + i * Math.min(150, (width - L) / legend.length);
    s += `<rect x="${x}" y="12" width="16" height="12" fill="${fills[i]}" stroke="#000"/>`;
    s += `<text x="${x + 22}" y="23" font-size="13" ${FONT}>${esc(lg)}</text>`;
  });
  rows.forEach((row, j) => {
    const y = T + j * (rowH + gap);
    s += `<text x="${L - 10}" y="${y + rowH / 2 + 5}" font-size="14" text-anchor="end" ${FONT} font-weight="bold">${esc(row.name)}</text>`;
    let x = L;
    row.values.forEach((v, i) => {
      const bw = (v / 100) * w;
      s += `<rect x="${x}" y="${y}" width="${bw}" height="${rowH}" fill="${fills[i]}" stroke="#000" stroke-width="0.8"/>`;
      if (bw > 22) s += `<text x="${x + bw / 2}" y="${y + rowH / 2 + 5}" font-size="12" text-anchor="middle" ${FONT} fill="${fills[i] === '#333' ? '#fff' : '#000'}">${v}</text>`;
      x += bw;
    });
  });
  const yb = height - 22;
  for (let v = 0; v <= 100; v += 20) {
    const x = L + (v / 100) * w;
    s += `<line x1="${x}" y1="${yb - 4}" x2="${x}" y2="${yb}" stroke="#000"/><text x="${x}" y="${yb + 13}" font-size="10" text-anchor="middle" ${FONT}>${v}</text>`;
  }
  s += `<line x1="${L}" y1="${yb}" x2="${L + w}" y2="${yb}" stroke="#000"/>`;
  s += `<text x="${L + w}" y="${yb + 13}" font-size="10" text-anchor="start" ${FONT} dx="6">（%）</text>`;
  return wrapFig(s + `</svg>`, caption);
}

// 雨温図: temp[12]（℃）, prec[12]（mm）
export function climograph({ temp, prec, title = '', width = 360, height = 280, tMin = -10, tMax = 30, pMax = 400 }) {
  const L = 44, R = 46, T = 30, B = 34;
  const w = width - L - R, h = height - T - B;
  const xm = (i) => L + (i + 0.5) * (w / 12);
  const yt = (v) => T + h - ((v - tMin) / (tMax - tMin)) * h;
  const yp = (v) => T + h - (v / pMax) * h;
  let s = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}">`;
  s += `<rect width="${width}" height="${height}" fill="#fff"/>`;
  if (title) s += `<text x="${width / 2}" y="18" font-size="15" text-anchor="middle" ${FONT} font-weight="bold">${esc(title)}</text>`;
  for (let v = tMin; v <= tMax; v += 10) {
    s += `<line x1="${L}" y1="${yt(v)}" x2="${L + w}" y2="${yt(v)}" stroke="#ccc" stroke-width="0.6"/>`;
    s += `<text x="${L - 5}" y="${yt(v) + 4}" font-size="10" text-anchor="end" ${FONT}>${v}</text>`;
    const pv = ((v - tMin) / (tMax - tMin)) * pMax;
    s += `<text x="${L + w + 5}" y="${yt(v) + 4}" font-size="10" ${FONT}>${Math.round(pv)}</text>`;
  }
  s += `<text x="${L - 5}" y="${T - 8}" font-size="10" text-anchor="end" ${FONT}>（℃）</text>`;
  s += `<text x="${L + w + 5}" y="${T - 8}" font-size="10" ${FONT}>（mm）</text>`;
  prec.forEach((p, i) => {
    const bw = (w / 12) * 0.6;
    s += `<rect x="${xm(i) - bw / 2}" y="${yp(p)}" width="${bw}" height="${T + h - yp(p)}" fill="#999" stroke="#000" stroke-width="0.6"/>`;
  });
  s += `<polyline points="${temp.map((t, i) => `${xm(i)},${yt(t)}`).join(' ')}" fill="none" stroke="#000" stroke-width="2"/>`;
  temp.forEach((t, i) => { s += `<circle cx="${xm(i)}" cy="${yt(t)}" r="2.5" fill="#000"/>`; });
  s += `<rect x="${L}" y="${T}" width="${w}" height="${h}" fill="none" stroke="#000"/>`;
  for (let i = 0; i < 12; i++) s += `<text x="${xm(i)}" y="${T + h + 14}" font-size="10" text-anchor="middle" ${FONT}>${i + 1}</text>`;
  s += `<text x="${L + w}" y="${T + h + 28}" font-size="10" text-anchor="end" ${FONT}>（月）</text>`;
  return s + `</svg>`;
}
