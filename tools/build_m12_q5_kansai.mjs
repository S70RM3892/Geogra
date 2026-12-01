// 通し演習12 第5問 大都市圏の構造と郊外の変化（関西大都市圏）— e-Stat（国勢調査）のデータで作成
// データ: tools/data/m12_q5_kansai.json（tools/build_m12_q5_kansai_data.py が取得）
import { writeFileSync, readFileSync, mkdirSync } from 'node:fs';
const here = new URL('.', import.meta.url).pathname;
const style = readFileSync(here + 'page_style.html', 'utf-8');
const outDir = new URL('../practice/m12_q5_kansai/', import.meta.url).pathname;
mkdirSync(outDir, { recursive: true });
const DATA = JSON.parse(readFileSync(here + 'data/m12_q5_kansai.json', 'utf-8'));
const M = DATA.muni, S = DATA.shapes;
const nums = ['①', '②', '③', '④', '⑤', '⑥', '⑦', '⑧', '⑨'];
const FONT = `font-family="'Hiragino Mincho ProN','Yu Mincho','IPAMincho',serif"`;
const choices = (head, rows) => {
  let t = `<table class="ch"><tr><th></th>${rows[0].map((_, i) => `<th>${nums[i]}</th>`).join('')}</tr>`;
  head.forEach((h, r) => { t += `<tr><th>${h}</th>${rows[r].map((c) => `<td>${c}</td>`).join('')}</tr>`; });
  return t + '</table>';
};
const perm3 = (a, b, c) => [[a, a, b, b, c, c], [b, c, a, c, a, b], [c, b, c, a, b, a]];
const two2 = (h1, a, h2, b) => choices([h1, h2], [[a[0], a[0], a[1], a[1]], [b[0], b[1], b[0], b[1]]]);
const three3 = (h1, a, h2, b) => choices([h1, h2], [[a[0], a[0], a[0], a[1], a[1], a[1], a[2], a[2], a[2]], [b[0], b[1], b[2], b[0], b[1], b[2], b[0], b[1], b[2]]]);
const mark = (n) => `<span class="mark">${n}</span>`;
const tbl = (head, rows, cls = '') => `<table${cls ? ` class="${cls}"` : ''}><tr>${head.map((h) => `<th>${h}</th>`).join('')}</tr>${rows.map((r) => `<tr>${r.map((c, i) => (i === 0 ? `<th>${c}</th>` : `<td>${c}</td>`)).join('')}</tr>`).join('')}</table>`;
const svgOpen = (w, h) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}"><rect width="${w}" height="${h}" fill="#fff"/>`;
const txt = (x, y, s, { size = 11, anchor = 'middle', bold = false, fill = '#000' } = {}) =>
  `<text x="${x.toFixed(1)}" y="${y.toFixed(1)}" font-size="${size}" text-anchor="${anchor}" ${FONT}${bold ? ' font-weight="bold"' : ''} fill="${fill}">${s}</text>`;
const lbl = (x, y, s, size = 15, op = 0.9) => {
  const w = [...s].length * size * 0.98 + 6, hh = size + 4;
  return `<rect x="${(x - w / 2).toFixed(1)}" y="${(y - hh + 4).toFixed(1)}" width="${w.toFixed(1)}" height="${hh}" fill="#fff" opacity="${op}"/>` + txt(x, y, s, { size, bold: true });
};
const fmt = (v) => Math.round(v).toLocaleString('en-US');
const f1 = (v) => v.toFixed(1);
const m = (c) => { if (!M[c]) throw new Error('missing ' + c); return M[c]; };
const dn = (c, y) => { const v = m(c).dn?.[y]; if (!v) throw new Error(`dn ${c} ${y}`); return v; };
const a3 = (c, y) => { const v = m(c).age3?.[String(y)]; if (!v) throw new Error(`age3 ${c} ${y}`); return v; };

// ---------- 地図の道具（経緯度 → 画面。緯度の中央でcosをかけた正距円筒） ----------
function proj(ext, width, pad = 4) {
  const [[w, s], [e, n]] = ext;
  const kx = Math.cos(((s + n) / 2) * Math.PI / 180);
  const sc = (width - 2 * pad) / ((e - w) * kx);
  const height = Math.round((n - s) * sc + 2 * pad);
  return { f: ([lon, lat]) => [pad + (lon - w) * kx * sc, pad + (n - lat) * sc], width, height, sc, kx };
}
const pathOf = (P, rings, minPx = 0) => rings.map((r) => { // 0.8画素より近い点は省く（ページを軽くする）。minPx より小さいリング（ため池など）は描かない
  const out = [];
  for (const p of r) { const q = P.f(p); const l = out[out.length - 1]; if (!l || Math.hypot(q[0] - l[0], q[1] - l[1]) >= 0.8) out.push(q); }
  if (minPx && Math.max(...out.map((q) => q[0])) - Math.min(...out.map((q) => q[0])) < minPx && Math.max(...out.map((q) => q[1])) - Math.min(...out.map((q) => q[1])) < minPx) return '';
  if (out.length < 3 || out.every((q) => q[0] < -30) || out.every((q) => q[0] > P.width + 30) || out.every((q) => q[1] < -30) || out.every((q) => q[1] > P.height + 30)) return '';
  return 'M' + out.map((q) => q.map((v) => v.toFixed(1)).join(',')).join('L') + 'Z';
}).join('');
const shape = (c) => { if (!S[c]) throw new Error('no shape ' + c); return S[c]; };
const centroid = (c) => { // 最大のリングの頂点の平均（ラベル位置の目安）
  const r = shape(c).reduce((a, b) => (b.length > a.length ? b : a));
  const sx = r.reduce((s, p) => s + p[0], 0) / r.length, sy = r.reduce((s, p) => s + p[1], 0) / r.length;
  return [sx, sy];
};
const MUNI = Object.keys(S).filter((c) => /^\d{5}$/.test(c));
const WARD_CITIES = { '27100': [27102, 27128], '26100': [26101, 26111], '28100': [28101, 28111], '27140': [27141, 27147] };
const isCityTotal = (c) => c in WARD_CITIES;
const isWard = (c) => Object.values(WARD_CITIES).some(([lo, hi]) => +c >= lo && +c <= hi);
function scaleBar(P, x, y, km) {
  const px = (km / 111.32) * P.sc * 1; // 経度方向の1kmの長さ（kx をかけた後のスケール）
  const len = px; // P.sc は「緯度1度あたりの画素」×… 経度方向は kx 済み
  return `<line x1="${x}" y1="${y}" x2="${x + len}" y2="${y}" stroke="#000" stroke-width="2"/>` +
    `<line x1="${x}" y1="${y - 4}" x2="${x}" y2="${y + 1}" stroke="#000"/><line x1="${x + len}" y1="${y - 4}" x2="${x + len}" y2="${y + 1}" stroke="#000"/>` +
    txt(x, y - 6, '0', { size: 10 }) + txt(x + len, y - 6, `${km}km`, { size: 10 });
}
const northArrow = (x, y) => `<path d="M${x},${y - 14} L${x + 6},${y + 6} L${x},${y + 1} L${x - 6},${y + 6} Z" fill="#000"/>` + txt(x, y - 17, 'N', { size: 10, bold: true });

// ========== 問1: 3つの主題図（昼夜間人口比率・65歳以上人口の割合・人口増減率） ==========
const EXT1 = [[135.08, 34.27], [135.86, 35.05]];
const IND1 = {
  dn: { v: (c) => m(c).dn?.['2020']?.ratio, cut: [90, 100] },
  old: { v: (c) => a3(c, 2020).pct65, cut: [27, 31] },
  chg: { v: (c) => m(c).chg1520, cut: [-3, 0] },
};
// タ＝65歳以上人口の割合、チ＝人口増減率、ツ＝昼夜間人口比率（正解 ⑤）
const Q1MAPS = [['タ', 'old'], ['チ', 'chg'], ['ツ', 'dn']];
const CLS = ['#fff', '#9a9a9a', '#2b2b2b'];
const SEA = '#dfe9f0'; // 海（地図の背景）
function fig1(key, label) {
  const P = proj(EXT1, 356, 2);
  const { v, cut } = IND1[key];
  let o = svgOpen(P.width, P.height + 22);
  o += `<defs><clipPath id="c1${key}"><rect width="${P.width}" height="${P.height}"/></clipPath></defs><g clip-path="url(#c1${key})"><rect width="${P.f([135.5, 0])[0].toFixed(1)}" height="${P.height}" fill="${SEA}"/>`;
  for (const c of MUNI) {
    if (isCityTotal(c)) continue;
    let fill = '#fff';
    if (c.startsWith('30')) fill = '#e4e4e4';
    else {
      const x = v(c);
      if (x == null) continue;
      fill = x >= cut[1] ? CLS[2] : x >= cut[0] ? CLS[1] : CLS[0];
    }
    { const d = pathOf(P, shape(c)); if (d) o += `<path d="${d}" fill="${fill}" fill-rule="evenodd" stroke="#555" stroke-width="0.4"/>`; }
  }
  for (const p of ['pref26', 'pref27', 'pref28', 'pref29', 'pref30']) o += `<path d="${pathOf(P, shape(p))}" fill="none" stroke="#000" stroke-width="0.9"/>`;
  o += `</g><rect width="${P.width}" height="${P.height}" fill="none" stroke="#000"/>`;
  o += txt(P.width / 2, P.height + 18, label, { size: 15, bold: true });
  return o + '</svg>';
}
function fig1legend() {
  let o = svgOpen(150, 112);
  [['高位', CLS[2]], ['中位', CLS[1]], ['低位', CLS[0]], ['資料なし', '#e4e4e4'], ['海', SEA]].forEach(([t, f], i) => {
    o += `<rect x="10" y="${8 + i * 20}" width="22" height="13" fill="${f}" stroke="#000" stroke-width="0.8"/>` + txt(40, 19 + i * 20, t, { size: 12, anchor: 'start' });
  });
  return o + '</svg>';
}
function fig1locator() { // 範囲を示す小図（府県界と大阪市・京都市・神戸市の位置）
  const P = proj(EXT1, 356, 2);
  let o = svgOpen(P.width, P.height + 22);
  o += `<defs><clipPath id="c1loc"><rect width="${P.width}" height="${P.height}"/></clipPath></defs><g clip-path="url(#c1loc)"><rect width="${P.f([135.5, 0])[0].toFixed(1)}" height="${P.height}" fill="${SEA}"/>`;
  for (const p of ['pref26', 'pref27', 'pref28', 'pref29', 'pref30']) o += `<path d="${pathOf(P, shape(p))}" fill="${p === 'pref30' ? '#e4e4e4' : '#fff'}" stroke="#000" stroke-width="0.9"/>`;
  for (const [c, name, dx, dy] of [['27100', '大阪市', 0, 4], ['26100', '京都市', 0, 22], ['28100', '神戸市', 22, -6]]) {
    { const d = pathOf(P, shape(c)); if (d) o += `<path d="${d}" fill="#bbb" stroke="#000" stroke-width="0.6"/>`; }
    const [x, y] = P.f(centroid(c));
    o += lbl(x + dx, y + dy, name, 13, 0.85);
  }
  o += `</g><rect width="${P.width}" height="${P.height}" fill="none" stroke="#000"/>`;
  o += txt(P.width / 2, P.height + 18, '（図の範囲）', { size: 12 });
  return o + '</svg>';
}

// ========== 問2: 65歳以上人口の割合の推移と人口の指数 ==========
// 豊能町・能勢町・三田市。図2：ア＝能勢町、イ＝豊能町、ウ＝三田市。表1：カ＝三田市、キ＝能勢町、ク＝豊能町（正解 ⑥ イ・ク）
const Q2LINES = [['ア', '27322', ''], ['イ', '27321', '7,4'], ['ウ', '28219', '2,3']];
const YRS = [1980, 1985, 1990, 1995, 2000, 2005, 2010, 2015, 2020];
function fig2() {
  const width = 520, height = 300, L = 50, R = 46, T = 22, B = 40, yMax = 50;
  const w = width - L - R, h = height - T - B;
  const x = (yy) => L + ((yy - 1980) / 40) * w, y = (v) => T + h - (v / yMax) * h;
  let o = svgOpen(width, height);
  for (let v = 0; v <= yMax; v += 10) o += `<line x1="${L}" y1="${y(v)}" x2="${L + w}" y2="${y(v)}" stroke="${v ? '#ddd' : '#000'}"/>` + txt(L - 6, y(v) + 4, v, { anchor: 'end' });
  for (const yy of YRS) o += `<line x1="${x(yy)}" y1="${y(0)}" x2="${x(yy)}" y2="${y(0) + 4}" stroke="#000"/>` + (yy % 10 === 0 ? txt(x(yy), y(0) + 17, yy) : '');
  o += txt(L + w + 4, y(0) + 32, '（年）', { anchor: 'start', size: 10 }) + txt(L - 6, T - 8, '%', { anchor: 'end' });
  o += `<rect x="${L}" y="${T}" width="${w}" height="${h}" fill="none" stroke="#000"/>`;
  for (const [s, c, dash] of Q2LINES) {
    const pts = YRS.map((yy) => `${x(yy).toFixed(1)},${y(a3(c, yy).pct65).toFixed(1)}`).join(' ');
    o += `<polyline points="${pts}" fill="none" stroke="#000" stroke-width="2" stroke-dasharray="${dash}"/>`;
    YRS.forEach((yy) => { o += `<circle cx="${x(yy).toFixed(1)}" cy="${y(a3(c, yy).pct65).toFixed(1)}" r="2.2" fill="#000"/>`; });
    o += txt(L + w + 10, y(a3(c, 2020).pct65) + 5 + (c === '27322' ? 6 : c === '27321' ? -4 : 0), s, { size: 15, bold: true, anchor: 'start' });
  }
  return o + '</svg>';
}
const Q2TAB = [['カ', '28219'], ['キ', '27322'], ['ク', '27321']];
const idx = (c, yy) => Math.round((a3(c, yy).pop / a3(c, 1980).pop) * 100);

// ========== 問3: 阪神間の通勤先 ==========
// A＝芦屋市、B＝尼崎市、C＝宝塚市。図4：ア＝芦屋市、イ＝宝塚市、ウ＝尼崎市（正解 ② A＝ア、B＝ウ、C＝イ）
// 神戸市の列でAだけが分かれ、BとCは自市（とその他）の列で分ける。大阪市の列は3市ともほぼ同じ。
const Q3PLACES = [['A', '28206'], ['B', '28202'], ['C', '28214']];
const Q3BARS = [['ア', '28206'], ['イ', '28214'], ['ウ', '28202']];
const odShare = (c) => {
  const od = m(c).od, den = od.self + od.other;
  const s = { self: (od.self / den) * 100, osk: (od['大阪市'] / den) * 100, kob: (od['神戸市'] / den) * 100 };
  s.oth = 100 - s.self - s.osk - s.kob;
  for (const k in s) s[k] = Math.round(s[k] * 10) / 10;
  s.oth = Math.round((100 - s.self - s.osk - s.kob) * 10) / 10; // 四捨五入の誤差は「その他」で調整
  return s;
};
const EXT3 = [[134.88, 34.57], [135.62, 34.99]];
function fig3() {
  const P = proj(EXT3, 600, 2);
  let o = svgOpen(P.width, P.height);
  o += `<defs><pattern id="hat3" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="6" stroke="#000" stroke-width="1"/></pattern>` +
    `<clipPath id="c3"><rect width="${P.width}" height="${P.height}"/></clipPath></defs><g clip-path="url(#c3)"><rect width="${P.width}" height="${P.height}" fill="${SEA}"/>`;
  const shaded = new Set(Q3PLACES.map(([, c]) => c));
  for (const c of MUNI) {
    if (isCityTotal(c) || isWard(c)) continue;
    { const d = pathOf(P, shape(c)); if (d) o += `<path d="${d}" fill="${shaded.has(c) ? '#8c8c8c' : '#fff'}" fill-rule="evenodd" stroke="#666" stroke-width="0.4"/>`; }
  }
  for (const c of ['27100', '28100']) { const d = pathOf(P, shape(c)); if (d) o += `<path d="${d}" fill="url(#hat3)" fill-rule="evenodd" stroke="#000" stroke-width="0.8"/>`; }
  for (const [s, c] of Q3PLACES) {
    const [lon, lat] = centroid(c);
    const [x, y] = P.f(c === '28214' ? [lon, lat - 0.01] : [lon, lat]);
    o += lbl(x, y + 6, s, 16);
  }
  for (const [c, name, dx, dy] of [['27100', '大阪市', 10, 8], ['28100', '神戸市', 0, 0]]) {
    const [x, y] = P.f(centroid(c));
    o += lbl(x + dx, y + dy, name, 13);
  }
  { const [bx, by] = P.f([135.27, 34.62]); o += txt(bx, by, '大 阪 湾', { size: 13 }); }
  o += `</g><rect width="${P.width}" height="${P.height}" fill="none" stroke="#000"/>`;
  o += `<rect x="6" y="${P.height - 52}" width="210" height="46" fill="#fff" stroke="#000" stroke-width="0.6"/>`;
  o += `<rect x="12" y="${P.height - 46}" width="18" height="11" fill="url(#hat3)" stroke="#000" stroke-width="0.6"/>` + txt(34, P.height - 36, '大阪市・神戸市', { size: 11, anchor: 'start' });
  o += scaleBar(P, 30, P.height - 14, 10);
  o += northArrow(P.width - 20, 26);
  return o + '</svg>';
}
function fig4() {
  const width = 560, L = 40, R = 30, T = 46, rowH = 30, gap = 14;
  const height = T + Q3BARS.length * (rowH + gap) + 26;
  const w = width - L - R;
  const parts = [['self', '自市', '#fff'], ['osk', '大阪市', '#2b2b2b'], ['kob', '神戸市', '#9a9a9a'], ['oth', 'その他', 'url(#dot4)']];
  let o = svgOpen(width, height);
  o += `<defs><pattern id="dot4" width="5" height="5" patternUnits="userSpaceOnUse"><rect width="5" height="5" fill="#fff"/><circle cx="2.5" cy="2.5" r="0.9" fill="#000"/></pattern></defs>`;
  parts.forEach(([, name, fill], i) => {
    const x = L + i * 120;
    o += `<rect x="${x}" y="10" width="18" height="12" fill="${fill}" stroke="#000" stroke-width="0.8"/>` + txt(x + 24, 21, name, { size: 12, anchor: 'start' });
  });
  Q3BARS.forEach(([s, c], j) => {
    const y = T + j * (rowH + gap), sh = odShare(c);
    o += txt(L - 12, y + rowH / 2 + 6, s, { size: 15, bold: true });
    let x = L;
    for (const [k, , fill] of parts) {
      const bw = (sh[k] / 100) * w;
      o += `<rect x="${x.toFixed(1)}" y="${y}" width="${bw.toFixed(1)}" height="${rowH}" fill="${fill}" stroke="#000" stroke-width="0.8"/>`;
      if (bw > 26) o += `<rect x="${(x + bw / 2 - 15).toFixed(1)}" y="${y + rowH / 2 - 8}" width="30" height="15" fill="#fff" opacity="0.92"/>` + txt(x + bw / 2, y + rowH / 2 + 5, f1(sh[k]), { size: 11 });
      else o += txt(x + bw / 2, y - 3, f1(sh[k]), { size: 10 }); // 細い帯は数値を帯の上に
      x += bw;
    }
  });
  const yb = height - 18;
  for (let v = 0; v <= 100; v += 20) o += `<line x1="${L + (v / 100) * w}" y1="${yb - 4}" x2="${L + (v / 100) * w}" y2="${yb}" stroke="#000"/>` + txt(L + (v / 100) * w, yb + 13, v, { size: 10 });
  o += `<line x1="${L}" y1="${yb}" x2="${L + w}" y2="${yb}" stroke="#000"/>` + txt(L + w + 6, yb + 13, '%', { size: 10, anchor: 'start' });
  return o + '</svg>';
}

// ========== 問4: 都心の区と郊外の市の昼間人口・夜間人口（2000年・2020年） ==========
const Q4 = [['大阪市西区', '27106'], ['河内長野市', '27216']];
const t4rows = Q4.flatMap(([name, c]) => ['2000', '2020'].map((y) => {
  const d = dn(c, y);
  return [`${name}<br>${y}年`, fmt(d.night), fmt(d.day), fmt(d.out), fmt(d.in), f1(d.ratio)];
}));

// ========== 問5: 大阪市の区別の人口増減率と住宅・高齢者 ==========
// D＝福島区、E＝生野区、F＝北区。表4：サ＝北区、シ＝生野区、ス＝福島区（正解 ⑤ D＝ス、Ｘ＝ｆ 約1.5倍）
// DとFはともに人口が大きく増えた区で、15階建以上の割合（22.2と21.1）も65歳以上の割合（18.2と19.0）も近い。
// 表4の人口から2000〜2020年の増加率を計算し（北区＋51.6%、福島区＋42.3%）、図5の階級（50%以上／20〜50%）と合わせて決める。
const OSAKA_WARDS = MUNI.filter((c) => +c >= 27102 && +c <= 27128);
const g0020 = (c) => (a3(c, 2020).pop / a3(c, 2000).pop - 1) * 100;
const CLS5 = [[50, '#1e1e1e', '50%以上'], [20, '#6e6e6e', '20〜50%'], [0, '#c2c2c2', '0〜20%'], [-Infinity, '#fff', '0%未満（減少）']];
const fill5 = (g) => CLS5.find(([t]) => g >= t)[1];
const EXT5 = [[135.37, 34.585], [135.60, 34.775]];
const HATCH5 = `<pattern id="h5" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="5" height="5" fill="#fff"/><line x1="0" y1="0" x2="0" y2="5" stroke="#aaa" stroke-width="0.8"/></pattern>`;
function fig5() {
  const P = proj(EXT5, 420, 2);
  let o = svgOpen(P.width, P.height);
  o += `<defs>${HATCH5}<clipPath id="c5"><rect width="${P.width}" height="${P.height}"/></clipPath></defs><g clip-path="url(#c5)"><rect width="${P.width}" height="${P.height}" fill="${SEA}"/>`;
  for (const c of MUNI) {
    if (isCityTotal(c) || OSAKA_WARDS.includes(c)) continue;
    { const d = pathOf(P, shape(c)); if (d) o += `<path d="${d}" fill="url(#h5)" fill-rule="evenodd" stroke="#888" stroke-width="0.4"/>`; }
  }
  for (const c of OSAKA_WARDS) {
    { const d = pathOf(P, shape(c)); if (d) o += `<path d="${d}" fill="${fill5(g0020(c))}" fill-rule="evenodd" stroke="#8a8a8a" stroke-width="1"/>`; }
  }
  o += `<path d="${pathOf(P, shape('27100'))}" fill="none" stroke="#000" stroke-width="1.6"/>`;
  for (const [s, c, dx, dy] of [['D', '27103', -2, 4], ['E', '27116', 0, 0], ['F', '27127', 6, -10]]) {
    const [x0, y0] = P.f(centroid(c)), x = x0 + dx, y = y0 + dy;
    o += `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="11" fill="#fff" stroke="#000" stroke-width="1"/>` + txt(x, y + 5, s, { size: 14, bold: true });
  }
  o += `</g><rect width="${P.width}" height="${P.height}" fill="none" stroke="#000"/>`;
  o += scaleBar(P, 14, P.height - 12, 3);
  o += northArrow(P.width - 18, 26);
  return o + '</svg>';
}
function fig5legend() {
  let o = svgOpen(190, 132);
  o += `<defs>${HATCH5.replace('id="h5"', 'id="h5l"')}</defs>`;
  [...CLS5.map(([, f, t]) => [t, f]), ['大阪市以外', 'url(#h5l)'], ['海', SEA]].forEach(([t, f], i) => {
    o += `<rect x="8" y="${8 + i * 20}" width="22" height="13" fill="${f}" stroke="#000" stroke-width="0.8"/>` + txt(38, 19 + i * 20, t, { size: 12, anchor: 'start' });
  });
  return o + '</svg>';
}
const Q5TAB = [['サ', '27127'], ['シ', '27116'], ['ス', '27103']];
const hh = (c) => m(c).hh;
const pct = (a, b) => f1((a / b) * 100);
const two3 = (h1, a, h2, b) => choices([h1, h2], [[a[0], a[0], a[1], a[1], a[2], a[2]], [b[0], b[1], b[0], b[1], b[0], b[1]]]);

// ========== 問6: 4つの市町の昼夜間人口比率の変化（空港の開港後、1995年との差） ==========
// ①＝泉南市、②＝泉佐野市、③＝摂津市、④＝田尻町（正解 ② 泉佐野市）
// 表5の1995→2005年の（流入人口の増減−流出人口の増減）÷夜間人口で、泉佐野市（約−0.4）を田尻町（約−5〜−6）・摂津市（約＋4）・泉南市（約＋7）と分ける。
// 泉佐野市は流入人口が増えた（＋1,019）が、流出人口がそれ以上に増えた（＋1,433）。差の絶対値は田尻町（−380）とほぼ同じで、夜間人口で割って初めて分かれる。
const Q6 = [['①', '27228', '2,3', 'sq'], ['②', '27213', '', 'ci'], ['③', '27224', '8,4', 'tr'], ['④', '27362', '10,3,2,3', 'di']];
const Q6TAB = [['泉佐野市', '27213'], ['摂津市', '27224'], ['泉南市', '27228'], ['田尻町', '27362']];
const DNY = ['1995', '2000', '2005', '2010', '2015', '2020'];
const BASE6 = '1995', Y6B = '2005';
const d6 = (c, yy) => Math.round((dn(c, yy).ratio - dn(c, BASE6).ratio) * 10) / 10;
const sgn = (v) => (v > 0 ? '+' : v < 0 ? '−' : '') + fmt(Math.abs(v));
const marker = (k, x, y) => {
  if (k === 'sq') return `<rect x="${(x - 3.2).toFixed(1)}" y="${(y - 3.2).toFixed(1)}" width="6.4" height="6.4" fill="#fff" stroke="#000" stroke-width="1.3"/>`;
  if (k === 'tr') return `<path d="M${x.toFixed(1)},${(y - 4.2).toFixed(1)} l4,7 h-8 z" fill="#000"/>`;
  if (k === 'di') return `<path d="M${x.toFixed(1)},${(y - 4.5).toFixed(1)} l4,4.5 l-4,4.5 l-4,-4.5 z" fill="#fff" stroke="#000" stroke-width="1.3"/>`;
  return `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="3.2" fill="#000"/>`;
};
function fig6done() {
  const width = 600, height = 380, L = 50, R = 120, T = 22, B = 40, y0 = -30, y1 = 10;
  const w = width - L - R, h = height - T - B;
  const x = (yy) => L + ((+yy - 1995) / 25) * w, y = (v) => T + h - ((v - y0) / (y1 - y0)) * h;
  let o = svgOpen(width, height);
  for (let v = y0; v <= y1; v += 1) o += `<line x1="${L}" y1="${y(v)}" x2="${L + w}" y2="${y(v)}" stroke="${v === 0 ? '#444' : v % 5 ? '#f1f1f1' : '#c8c8c8'}"/>` + (v % 5 ? '' : txt(L - 6, y(v) + 4, v > 0 ? '+' + v : v === 0 ? '0' : '−' + -v, { anchor: 'end' }));
  for (const yy of DNY) o += `<line x1="${x(yy)}" y1="${y(y0)}" x2="${x(yy)}" y2="${y(y0) + 4}" stroke="#000"/>` + txt(x(yy), y(y0) + 17, yy);
  o += txt(L + w, y(y0) + 32, '（年）', { anchor: 'end', size: 10 }) + txt(L - 6, T - 8, 'ポイント', { anchor: 'start', size: 10 });
  o += `<rect x="${L}" y="${T}" width="${w}" height="${h}" fill="none" stroke="#000"/>`;
  for (const [, c, dash] of Q6) {
    const pts = DNY.map((yy) => `${x(yy).toFixed(1)},${y(d6(c, yy)).toFixed(1)}`).join(' ');
    o += `<polyline points="${pts}" fill="none" stroke="#000" stroke-width="1.8" stroke-dasharray="${dash}"/>`;
  }
  for (const [, c, , mk] of Q6) DNY.forEach((yy) => { o += marker(mk, x(yy), y(d6(c, yy))); });
  const lx = L + w + 18, ly = T + 16; // 凡例（線種）は図の外に置く
  o += `<rect x="${lx - 8}" y="${ly - 12}" width="106" height="${Q6.length * 19 + 6}" fill="#fff" stroke="#000" stroke-width="0.6"/>`;
  Q6.forEach(([s, , dash, mk], i) => {
    const yy = ly + i * 19;
    o += `<line x1="${lx}" y1="${yy}" x2="${lx + 56}" y2="${yy}" stroke="#000" stroke-width="1.8" stroke-dasharray="${dash}"/>` + marker(mk, lx + 28, yy) + txt(lx + 66, yy + 5, s, { size: 14, bold: true, anchor: 'start' });
  });
  return o + '</svg>';
}
const EXT6 = [[135.10, 34.26], [135.78, 34.86]];
const EXT6B = [[135.18, 34.33], [135.36, 34.47]];
const CAND6 = ['27213', '27362', '27228', '27224'];
function fig7() {
  const P = proj(EXT6, 300, 2);
  let o = svgOpen(P.width, P.height);
  o += `<defs><clipPath id="c7"><rect width="${P.width}" height="${P.height}"/></clipPath></defs><g clip-path="url(#c7)"><rect width="${P.f([135.5, 0])[0].toFixed(1)}" height="${P.height}" fill="${SEA}"/>`;
  for (const c of MUNI) {
    if (isCityTotal(c)) continue;
    const fill = CAND6.includes(c) ? '#8c8c8c' : c.startsWith('27') ? '#fff' : '#e4e4e4';
    { const d = pathOf(P, shape(c)); if (d) o += `<path d="${d}" fill="${fill}" fill-rule="evenodd" stroke="#999" stroke-width="0.3"/>`; }
  }
  o += `<path d="${pathOf(P, shape('27100'))}" fill="none" stroke="#000" stroke-width="1"/>`;
  o += `<path d="${pathOf(P, shape('pref27'))}" fill="none" stroke="#000" stroke-width="1.2"/>`;
  for (const [c, name, dx, dy] of [['27224', '摂津市', 34, -10]]) {
    const [x, y] = P.f(centroid(c));
    o += `<line x1="${x.toFixed(1)}" y1="${y.toFixed(1)}" x2="${(x + dx * 0.6).toFixed(1)}" y2="${(y + dy * 0.6).toFixed(1)}" stroke="#000" stroke-width="0.6"/>` + lbl(x + dx, y + dy + 4, name, 11, 0.95);
  }
  const [ox, oy] = P.f(centroid('27100'));
  o += lbl(ox - 4, oy + 4, '大阪市', 11, 0.85);
  const [x0, y0] = P.f(EXT6B[0].length ? [EXT6B[0][0], EXT6B[1][1]] : [0, 0]), [x1, y1] = P.f([EXT6B[1][0], EXT6B[0][1]]);
  o += `<rect x="${x0.toFixed(1)}" y="${y0.toFixed(1)}" width="${(x1 - x0).toFixed(1)}" height="${(y1 - y0).toFixed(1)}" fill="none" stroke="#000" stroke-width="1.4"/>`;
  o += txt(x0 + (x1 - x0) / 2, y0 - 4, '右の図の範囲', { size: 10 });
  o += `</g><rect width="${P.width}" height="${P.height}" fill="none" stroke="#000"/>`;
  o += scaleBar(P, P.width - 74, P.height - 10, 10);
  o += northArrow(P.width - 16, 26);
  return o + '</svg>';
}
function fig7b() { // 関西国際空港の付近の拡大図（陸地は白、海は薄い灰色）
  const P = proj(EXT6B, 300, 2);
  let o = svgOpen(P.width, P.height);
  o += `<defs><clipPath id="c7b"><rect width="${P.width}" height="${P.height}"/></clipPath></defs><g clip-path="url(#c7b)">`;
  o += `<rect width="${P.width}" height="${P.height}" fill="${SEA}"/>`;
  for (const c of MUNI) {
    if (isCityTotal(c)) continue;
    { const d = pathOf(P, shape(c), 14); if (d) o += `<path d="${d}" fill="#fff" fill-rule="evenodd" stroke="#000" stroke-width="${CAND6.includes(c) ? 1.6 : 0.8}"/>`; }
  }
  const at = (lon, lat, name, size = 12) => { const [x, y] = P.f([lon, lat]); return lbl(x, y, name, size, 0.95); };
  const [tx, ty] = P.f([135.290, 34.393]);
  o += `<line x1="${tx.toFixed(1)}" y1="${ty.toFixed(1)}" x2="${(tx - 34).toFixed(1)}" y2="${(ty + 26).toFixed(1)}" stroke="#000" stroke-width="0.7"/>` + lbl(tx - 46, ty + 38, '田尻町', 12, 0.95);
  o += at(135.335, 34.372, '泉佐野市') + at(135.272, 34.352, '泉南市', 11) + at(135.226, 34.437, '関西国際空港', 11) + at(135.215, 34.385, '大 阪 湾', 11);
  o += `</g><rect width="${P.width}" height="${P.height}" fill="none" stroke="#000"/>`;
  o += scaleBar(P, 12, P.height - 10, 2);
  return o + '</svg>';
}

// ========== ページ ==========
const P = `
<h1>第5問　大都市圏の構造と郊外の変化（配点 20）</h1>
<p class="meta">解答番号 20 〜 25 ／ 目標 12分 ／ 通し演習12</p>
<p class="lead">大阪府に住む高校生のミナトさんたちは，大阪を中心とする大都市圏の構造と，その中での郊外や都心の変化について調べた。ミナトさんたちの探究に関する次の問い（問1〜6）に答えよ。</p>

<section>
<p><span class="q">問1</span>　ミナトさんたちは，まず，大阪府とその周辺の市区町村の人口の特徴を比べた。次の図1中のタ〜ツは，昼夜間人口比率，65歳以上人口の割合，人口増減率のいずれかを，市区町村別に示したものである。指標名とタ〜ツとの正しい組合せを，下の①〜⑥のうちから一つ選べ。${mark(20)}</p>
<div class="row">${Q1MAPS.map(([s, k]) => fig1(k, s)).join('')}${fig1locator()}</div>
<div class="row">${fig1legend()}</div>
<p class="figtitle">図1</p>
<p class="src">昼夜間人口比率は，夜間人口（常住人口）100に対する昼間人口の値。大阪市・京都市・神戸市・堺市は区を単位とする。統計年次は，昼夜間人口比率と65歳以上人口の割合が2020年，人口増減率が2015〜2020年。国勢調査により作成。</p>
${choices(['昼夜間人口比率', '65歳以上人口の割合', '人口増減率'], [['タ', 'タ', 'チ', 'チ', 'ツ', 'ツ'], ['チ', 'ツ', 'タ', 'ツ', 'タ', 'チ'], ['ツ', 'チ', 'ツ', 'タ', 'チ', 'タ']])}
</section>

<section>
<p><span class="q">問2</span>　ミナトさんたちは，大阪府北部の豊能町と，その北に接する能勢町，兵庫県の三田市の人口の変化を調べた。豊能町は，大阪市の北約20kmの丘陵地にあり，1960年代末から1980年代末にかけて開発が続いた住宅地に，町の人口の大部分が住んでいる。能勢町は農地と山林が広がる町で，1990年代に一部で住宅地の開発が行われた。三田市では，1980年代後半から大規模なニュータウンへの入居が進んだ。次の図2中のア〜ウは，3市町のいずれかについて，65歳以上人口の割合の推移を示したものであり，下の表1中のカ〜クは，3市町のいずれかについて，人口の推移を1980年を100とした指数で示したものである。豊能町に該当する図2と表1の記号の組合せとして最も適当なものを，下の①〜⑨のうちから一つ選べ。${mark(21)}</p>
<p class="figtitle">図2</p>
${fig2()}
<p class="src">各年の市町の範囲による。国勢調査により作成。</p>
<p class="figtitle">表1</p>
${tbl(['', '1990年', '2000年', '2010年', '2020年'], Q2TAB.map(([s, c]) => [s, idx(c, 1990), idx(c, 2000), idx(c, 2010), idx(c, 2020)]))}
<p class="src">1980年の人口を100とした指数。国勢調査により作成。</p>
${three3('図2', ['ア', 'イ', 'ウ'], '表1', ['カ', 'キ', 'ク'])}
</section>

<section>
<p><span class="q">問3</span>　ミナトさんたちは，大阪市と神戸市の間とその北側にあたる兵庫県の阪神地域で，住民がどこへ通勤しているかを調べた。次の図3中のＡ〜Ｃは，兵庫県の三つの市を示したものであり，下の図4中のア〜ウは，Ａ〜Ｃのいずれかの市に住む15歳以上の就業者について，従業地別の割合を示したものである。Ａ〜Ｃとア〜ウとの正しい組合せを，下の①〜⑥のうちから一つ選べ。${mark(22)}</p>
<p class="figtitle">図3</p>
${fig3()}
<p class="figtitle">図4</p>
${fig4()}
<p class="src">統計年次は2020年。自市は，住んでいる市の中で従業する者。従業地が不詳の者を除いて算出。国勢調査により作成。</p>
${choices(['Ａ', 'Ｂ', 'Ｃ'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問4</span>　ミナトさんたちは，昼夜間人口比率の変化を，都心にある大阪市西区と，大阪市の南東約25kmにある河内長野市について調べ，次の表2を作成した。表2をもとにミナトさんたちが話し合った下の会話文中の下線部①〜④のうちから，<b>誤りを含むもの</b>を一つ選べ。${mark(23)}</p>
<p class="figtitle">表2</p>
${tbl(['', '夜間人口<br>（人）', '昼間人口<br>（人）', '流出人口<br>（人）', '流入人口<br>（人）', '昼夜間人口<br>比率'], t4rows)}
<p class="src">流出人口は他の市区町村へ通勤・通学する人，流入人口は他の市区町村から通勤・通学してくる人（大阪市の他の区との間の移動を含む）。昼間人口には，従業地・通学地が不詳の者などを含むため，夜間人口−流出人口＋流入人口とは一致しない。2020年は原数値。国勢調査により作成。</p>
<div class="memo">
ミナト「西区の昼夜間人口比率は，20年間で大きく下がっているね」<br>
ハルカ「でも，①<u>西区の昼間人口は2000年よりわずかに増えていて，昼夜間人口比率が下がったのは，夜間人口が約1.7倍に増えたため</u>だよ」<br>
ミナト「河内長野市は，夜間人口が減っているのに，昼夜間人口比率は上がっているね」<br>
ハルカ「②<u>河内長野市では，流出人口の減少率が夜間人口の減少率を上回っている</u>よ。それに，③<u>流入人口も減っていて，夜間人口に対する流入人口の割合も2000年より低くなっている</u>ね」<br>
ミナト「④<u>河内長野市では，夜間人口が約2万人減ったのに対して，昼間人口の減少は1万人に満たない</u>から，昼夜間人口比率が上がったんだね」
</div>
</section>

<section>
<p><span class="q">問5</span>　ミナトさんたちは，大阪市の中での人口の変化を調べた。次の図5は，大阪市の区別に，2000〜2020年の人口増減率を示したものである。また，下の表4中のサ〜スは，図5中のＤ〜Ｆのいずれかの区について，人口と住宅・高齢者に関する指標を示したものである。Ｄに該当する記号と，下の文中の空欄Ｘに当てはまる語句との組合せとして最も適当なものを，下の①〜⑥のうちから一つ選べ。${mark(24)}</p>
<div class="row">${fig5()}${fig5legend()}</div>
<p class="figtitle">図5</p>
<p class="src">各年の区の範囲による。太線は大阪市の範囲。国勢調査により作成。</p>
<p class="figtitle">表4</p>
${tbl(['', '人口<br>2000年（人）', '人口<br>2020年（人）', '15階建以上の共同住宅に<br>住む世帯の割合（%）', '65歳以上人口の割合<br>2000年（%）', '65歳以上人口の割合<br>2020年（%）'],
  Q5TAB.map(([s, c]) => [s, fmt(a3(c, 2000).pop), fmt(a3(c, 2020).pop), pct(hh(c).apt15, hh(c).total), f1(a3(c, 2000).pct65), f1(a3(c, 2020).pct65)]))}
<p class="src">15階建以上の共同住宅に住む世帯の割合は，一般世帯に占める割合で，統計年次は2020年。65歳以上人口の割合は，年齢不詳の者を除いて算出。国勢調査により作成。</p>
<div class="memo">Ｄの区に住む65歳以上の人の数は，2000年から2020年にかけて（　Ｘ　）。</div>
<p>Ｘ　ｆ　約1.5倍になった　　ｇ　ほとんど変わらなかった</p>
${two3('Ｄ', ['サ', 'シ', 'ス'], 'Ｘ', ['ｆ', 'ｇ'])}
</section>

<section>
<p><span class="q">問6</span>　ミナトさんたちは，大阪湾の埋立地にある関西国際空港の対岸の市町と，大阪市の北東に接する摂津市について，空港が開港した1994年より後の昼夜間人口比率の変化を調べた。次の図6は，図7に示した4市町について，昼夜間人口比率の1995年の値との差の推移を示したものであり，表5は，それらの市町の夜間人口と，流入人口・流出人口の増減を示したものである。図6中の①〜④は，泉佐野市，摂津市，泉南市，田尻町のいずれかである。泉佐野市に該当するものを，図6中の①〜④のうちから一つ選べ。${mark(25)}</p>
<div class="row">${fig6done()}</div>
<p class="figtitle">図6</p>
<p class="src">各年の昼夜間人口比率から，その市町の1995年の昼夜間人口比率を引いた値（ポイント）。昼夜間人口比率は，夜間人口100に対する昼間人口の値。国勢調査により作成。</p>
<div class="row">${fig7()}${fig7b()}</div>
<p class="figtitle">図7</p>
<p class="src">左の図の灰色は4市町。右の図は空港の付近の拡大図で，太線は4市町のうち3市町の境界。</p>
<p class="figtitle">表5</p>
${tbl(['', '夜間人口<br>1995年（人）', '夜間人口<br>2005年（人）', '流入人口の増減<br>1995〜2005年（人）', '流出人口の増減<br>1995〜2005年（人）'], Q6TAB.map(([name, c]) => [name, fmt(dn(c, BASE6).night), fmt(dn(c, Y6B).night), sgn(dn(c, Y6B).in - dn(c, BASE6).in), sgn(dn(c, Y6B).out - dn(c, BASE6).out)]))}
<p class="src">流入人口は他の市区町村から通勤・通学してくる人，流出人口は他の市区町村へ通勤・通学する人。増減は1995年から2005年にかけての増減数。国勢調査により作成。</p>
</section>
<p class="src" style="margin-top:32px">統計の出典：総務省統計局「国勢調査」（令和2年国勢調査の人口等基本集計・従業地・通学地集計，国勢調査 時系列データ。e-Stat，2026年12月取得）。地図：e-Stat 統計GIS 境界データ（令和2年国勢調査 小地域）を市区町村ごとにまとめて作成。</p>`;

const html = `<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>通し演習12 第5問 大都市圏</title>
${style}
<style>u{text-decoration:none;border-bottom:1.5px solid #000}.row{align-items:flex-start}</style>
</head><body><main>${P}</main></body></html>`;
writeFileSync(outDir + 'index.html', html);
console.log('wrote', (html.length / 1024).toFixed(0), 'KB');
// 検算用の値
console.log('Q3', Q3BARS.map(([s, c]) => [s, m(c).name, odShare(c)]));
console.log('Q5', OSAKA_WARDS.map((c) => [m(c).name, g0020(c).toFixed(1)]).join(' '));
console.log('Q5 65+', Q5TAB.map(([s, c]) => [s, m(c).name, a3(c, 2000).p65, a3(c, 2020).p65, (a3(c, 2020).p65 / a3(c, 2000).p65).toFixed(2), ((a3(c, 2020).pct65 * a3(c, 2020).pop) / (a3(c, 2000).pct65 * a3(c, 2000).pop)).toFixed(2)]));
console.log('Q6', Q6.map(([s, c]) => [s, m(c).name, DNY.map((y) => d6(c, y)).join('/'), 'approx', (((dn(c, Y6B).in - dn(c, BASE6).in) - (dn(c, Y6B).out - dn(c, BASE6).out)) / dn(c, Y6B).night * 100).toFixed(2), 'exact', (((dn(c, Y6B).in - dn(c, Y6B).out) / dn(c, Y6B).night - (dn(c, BASE6).in - dn(c, BASE6).out) / dn(c, BASE6).night) * 100).toFixed(2)]));
