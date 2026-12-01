// 通し演習13 第5問 日本の人口減少と地域の変化 — e-Stat（国勢調査・住民基本台帳・住宅・土地統計調査）のデータで作成
// データ: tools/data/m13_q5_depopulation.json（tools/build_m13_q5_depopulation_data.py が取得）
import { writeFileSync, readFileSync, mkdirSync } from 'node:fs';
import { feature } from 'topojson-client';
import { geoMercator, geoPath, geoBounds, geoArea } from 'd3-geo';
const here = new URL('.', import.meta.url).pathname;
const style = readFileSync(here + 'page_style.html', 'utf-8');
const outDir = new URL('../practice/m13_q5_depopulation/', import.meta.url).pathname;
mkdirSync(outDir, { recursive: true });
const D = JSON.parse(readFileSync(here + 'data/m13_q5_depopulation.json', 'utf-8'));
const topo10 = JSON.parse(readFileSync(here + 'node_modules/world-atlas/countries-10m.json', 'utf-8'));
const nums = ['①', '②', '③', '④', '⑤', '⑥', '⑦', '⑧', '⑨'];
const FONT = `font-family="'Hiragino Mincho ProN','Yu Mincho','IPAMincho',serif"`;
const choices = (head, rows) => {
  let t = `<table class="ch"><tr><th></th>${rows[0].map((_, i) => `<th>${nums[i]}</th>`).join('')}</tr>`;
  head.forEach((h, r) => { t += `<tr><th>${h}</th>${rows[r].map((c) => `<td>${c}</td>`).join('')}</tr>`; });
  return t + '</table>';
};
const perm3 = (a, b, c) => [[a, a, b, b, c, c], [b, c, a, c, a, b], [c, b, c, a, b, a]];
const three2 = (h1, a, h2, b) => choices([h1, h2], [[a[0], a[0], a[1], a[1], a[2], a[2]], [b[0], b[1], b[0], b[1], b[0], b[1]]]);
const three3 = (h1, a, h2, b) => choices([h1, h2], [[a[0], a[0], a[0], a[1], a[1], a[1], a[2], a[2], a[2]], [b[0], b[1], b[2], b[0], b[1], b[2], b[0], b[1], b[2]]]);
const mark = (n) => `<span class="mark">${n}</span>`;
const tbl = (head, rows) => `<table><tr>${head.map((h) => `<th>${h}</th>`).join('')}</tr>${rows.map((r) => `<tr>${r.map((c, i) => (i === 0 ? `<th>${c}</th>` : `<td>${c}</td>`)).join('')}</tr>`).join('')}</table>`;
const svgOpen = (w, h) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}"><rect width="${w}" height="${h}" fill="#fff"/>`;
const txt = (x, y, s, { size = 11, anchor = 'middle', bold = false, fill = '#000' } = {}) =>
  `<text x="${(+x).toFixed(1)}" y="${(+y).toFixed(1)}" font-size="${size}" text-anchor="${anchor}" ${FONT}${bold ? ' font-weight="bold"' : ''} fill="${fill}">${s}</text>`;
const lbl = (x, y, s, size = 16) => {
  const w = [...s].length * size * 0.95 + 6, hh = size + 4;
  return `<rect x="${(x - w / 2).toFixed(1)}" y="${(y - hh + 4).toFixed(1)}" width="${w.toFixed(1)}" height="${hh}" fill="#fff" opacity="0.9"/>` + txt(x, y, s, { size, bold: true });
};
const fmt = (v) => Math.round(v).toLocaleString('en-US');
const sgn = (v) => (v > 0 ? '+' : v < 0 ? '−' : '') + fmt(Math.abs(v));
const f1 = (v) => v.toFixed(1);
const s1 = (v) => (v > 0 ? '+' : v < 0 ? '−' : '') + Math.abs(v).toFixed(1);

// ---------- 地図（Natural Earth 10m の陸地＋e-Stat の市町村境界） ----------
const countries = feature(topo10, topo10.objects.countries);
function baseMap(ext, width, height) {
  const [[w, s], [e, n]] = ext;
  const proj = geoMercator().fitExtent([[4, 4], [width - 4, height - 4]], { type: 'MultiPoint', coordinates: [[w, s], [e, n], [w, n], [e, s]] })
    .clipExtent([[-2, -2], [width + 2, height + 2]]);
  const path = geoPath(proj).digits(1);
  // 範囲に掛かる国だけを描く（日付変更線をまたぐロシアも含める。全球を覆う向きの誤った多角形は除く）
  const hit = (f) => { const [[a, b], [c, d]] = geoBounds(f); return geoArea(f) <= 2 * Math.PI && (!(c < w - 2 || a > e + 2 || d < s - 2 || b > n + 2) || c < a); };
  let o = svgOpen(width, height);
  o += `<rect width="${width}" height="${height}" fill="#fff"/>`;
  // 球面上で向きが逆の多角形（面積が半球より大きい）は、輪の向きを反転して直す（figs.mjs と同じ処理）
  const fix = (f) => {
    if (geoArea(f) <= 2 * Math.PI) return f;
    const rev = (poly) => poly.map((ring) => ring.slice().reverse());
    const g = f.geometry.type === 'Polygon' ? { type: 'Polygon', coordinates: rev(f.geometry.coordinates) }
      : { type: 'MultiPolygon', coordinates: f.geometry.coordinates.map(rev) };
    return { ...f, geometry: g };
  };
  for (const f of countries.features.filter(hit).map(fix)) o += `<path d="${path(f)}" fill="#ececec" stroke="#444" stroke-width="0.6"/>`;
  return { proj, o };
}
const ringPath = (proj, rings) => rings.map((r) => 'M' + r.map((p) => proj(p).map((v) => v.toFixed(1)).join(',')).join('L') + 'Z').join('');
function scaleBar(proj, x0, y0, lat, km) {
  const lon0 = 140, dlon = km / (111.32 * Math.cos(lat * Math.PI / 180));
  const px = proj([lon0 + dlon, lat])[0] - proj([lon0, lat])[0];
  return `<path d="M${x0},${y0 - 5}V${y0}H${(x0 + px).toFixed(1)}V${y0 - 5}" fill="none" stroke="#000" stroke-width="1.5"/>` +
    txt(x0, y0 + 14, '0', { size: 11 }) + txt(x0 + px, y0 + 14, `${km}km`, { size: 11 });
}
const northArrow = (x, y) => `<path d="M${x},${y - 18} L${x - 7},${y + 6} L${x},${y} L${x + 7},${y + 6} Z" fill="#000"/>` + txt(x, y - 22, 'N', { size: 12, bold: true });

// =====================================================================
// 問1 地方中枢都市の転入超過（2024年、移動前・移動後の住所地別）と、相手先の人口当たりの値
// 表1（伏せ）: ア＝広島市、イ＝福岡市、ウ＝仙台市。県内（県の人口当たり）と同じ地方の他県（他県の人口当たり）の2列。
// 表2（都市名つき）: 県内と同じ地方の他県を合わせた「地方全体」との間の転入超過数の実数と、地方全体の人口。
//   表1の値は表2から直接は計算できない。表2を割り算した地方全体の値（仙台77.0、広島30.3、福岡66.4）は、
//   表1の各行の2つの値の間（人口で重みをつけた平均）にしか入らないので、それで行が決まる。正解 ⑤（仙台＝ウ、広島＝ア、福岡＝イ）
// 実数ではどの値も福岡市が最大になるので、「福岡市が最も人を集める」という知識で表1の最大の行を選ぶと誤る（③）。
// =====================================================================
const Q1 = D.q1;
// 人口（2025年1月1日、住民基本台帳の日本人＋外国人）
const popN = (p) => D.q5[p].jp_pop2025 + D.q5[p].fr_pop2025;
const Q1C = [['仙台市', '宮城県', '東北地方'], ['広島市', '広島県', '中国地方'], ['福岡市', '福岡県', '九州地方']];
const Q1V = Object.fromEntries(Q1C.map(([c, p]) => {
  const own = popN(p), reg = Q1[c].region_list.reduce((a, q) => a + popN(q), 0);
  return [c, { ownRate: (Q1[c].own_pref / own) * 1e5, regRate: (Q1[c].region_others / reg) * 1e5,
    whole: Q1[c].own_pref + Q1[c].region_others, wholePop: Math.round((own + reg) / 1e4) / 100 }];
}));
const Q1R = [['ア', '広島市'], ['イ', '福岡市'], ['ウ', '仙台市']];

// =====================================================================
// 問2 北海道の3市町の人口と65歳以上人口の割合（2000年・2020年）
// 地図 A＝北広島市、B＝旭川市、C＝雄武町。表3 P＝旭川市、Q＝雄武町、R＝北広島市。
// 正解 ⑥（C＝Q、ｈ: 65歳以上人口の増加は1割未満）
// =====================================================================
const Q2 = D.q2;
const Q2R = [['P', '旭川市'], ['Q', '雄武町'], ['R', '北広島市']];
function fig2() {
  const width = 560, height = 470;
  const { proj, o: base } = baseMap([[139.3, 41.35], [146.0, 45.55]], width, height);
  let o = base;
  const S = D.shapes;
  // 札幌市（参照）は斜線、A〜Cは濃い灰色
  o += `<defs><pattern id="h2" patternUnits="userSpaceOnUse" width="5" height="5" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="5" stroke="#000" stroke-width="1"/></pattern></defs>`;
  o += `<path d="${ringPath(proj, S['01100'].rings)}" fill="url(#h2)" stroke="#000" stroke-width="0.8" fill-rule="evenodd"/>`;
  for (const c of ['01234', '01204', '01563']) o += `<path d="${ringPath(proj, S[c].rings)}" fill="#555" stroke="#000" stroke-width="0.8" fill-rule="evenodd"/>`;
  const [sx, sy] = proj([141.354, 43.062]);
  o += `<circle cx="${sx}" cy="${sy}" r="5" fill="#fff" stroke="#000" stroke-width="1.6"/><circle cx="${sx}" cy="${sy}" r="2" fill="#000"/>`;
  o += lbl(sx - 34, sy - 8, '札幌', 14);
  const put = (c, s, dx, dy) => { const [x, y] = proj(S[c].center); o += `<line x1="${x}" y1="${y}" x2="${x + dx * 0.75}" y2="${y + dy * 0.75 - 5}" stroke="#000" stroke-width="0.8"/>` + lbl(x + dx, y + dy, s, 17); };
  put('01234', 'A', 30, 30);
  put('01204', 'B', 34, -10);
  put('01563', 'C', 30, -26);
  o += scaleBar(proj, 30, height - 22, 43, 100);
  o += northArrow(width - 30, 40);
  o += `<rect x="${width - 210}" y="${height - 58}" width="200" height="48" fill="#fff" stroke="#000" stroke-width="0.8"/>`;
  o += `<rect x="${width - 200}" y="${height - 50}" width="18" height="12" fill="url(#h2)" stroke="#000" stroke-width="0.8"/>` + txt(width - 176, height - 40, '札幌市', { size: 12, anchor: 'start' });
  o += `<rect x="${width - 200}" y="${height - 30}" width="18" height="12" fill="#555" stroke="#000" stroke-width="0.8"/>` + txt(width - 176, height - 20, 'Ａ〜Ｃの市町', { size: 12, anchor: 'start' });
  return o + `<rect width="${width}" height="${height}" fill="none" stroke="#000"/></svg>`;
}

// =====================================================================
// 問3 外国人住民の分布（長野県川上村・宮城県女川町・群馬県大泉町）
// 地図 A＝川上村、B＝女川町、C＝大泉町。図4 カ＝大泉町、キ＝川上村、ク＝女川町。正解 ④（A＝キ、B＝ク、C＝カ）
// =====================================================================
const Q3 = D.q3;
const Q3R = [['カ', '大泉町'], ['キ', '川上村'], ['ク', '女川町']];
function fig3map() {
  const width = 460, height = 470;
  const { proj, o: base } = baseMap([[128.6, 30.8], [146.0, 45.6]], width, height);
  let o = base;
  const S = D.shapes;
  const put = (c, s, dx, dy) => {
    const [x, y] = proj(S[c].center);
    o += `<circle cx="${x}" cy="${y}" r="4.5" fill="#000" stroke="#fff" stroke-width="1.2"/>` + lbl(x + dx, y + dy, s, 17);
  };
  put('20304', 'A', -18, 18);
  put('04581', 'B', 18, 6);
  put('10524', 'C', 16, -6);
  o += scaleBar(proj, 24, height - 22, 36, 300);
  o += northArrow(width - 28, 40);
  return o + `<rect width="${width}" height="${height}" fill="none" stroke="#000"/></svg>`;
}
const AGE14 = ['0〜4', '5〜9', '10〜14', '15〜19', '20〜24', '25〜29', '30〜34', '35〜39', '40〜44', '45〜49', '50〜54', '55〜59', '60〜64', '65〜'];
function pyr14(name) {
  const a = Q3[name].jumin2021_age, tot = a['計'].total;
  const g = (sex) => { const v = a[sex].v.map((x) => (typeof x === 'number' ? x : 0)); return [...v.slice(0, 13), v.slice(13).reduce((p, q) => p + q, 0)].map((x) => (100 * x) / tot); };
  return { male: g('男'), female: g('女') };
}
function fig3pyr() {
  const W = 186, H = 290, mid = W / 2, T = 28, B = 34, rows = 14, max = 40;
  const bh = (H - T - B) / rows, half = mid - 34;
  const one = (sym, name, x0) => {
    const { male, female } = pyr14(name);
    let o = `<g transform="translate(${x0},0)">`;
    o += `<rect x="0.5" y="0.5" width="${W - 1}" height="${H - 1}" fill="none" stroke="#000"/>`;
    o += txt(mid, 19, sym, { size: 16, bold: true });
    const xs = (v, side) => (side < 0 ? mid - 12 - (v / max) * half : mid + 12 + (v / max) * half);
    for (let i = 0; i < rows; i++) {
      const y = T + (rows - 1 - i) * bh;
      o += `<rect x="${xs(male[i], -1).toFixed(1)}" y="${(y + 1).toFixed(1)}" width="${(mid - 12 - xs(male[i], -1)).toFixed(1)}" height="${(bh - 2).toFixed(1)}" fill="#444"/>`;
      o += `<rect x="${mid + 12}" y="${(y + 1).toFixed(1)}" width="${(xs(female[i], 1) - mid - 12).toFixed(1)}" height="${(bh - 2).toFixed(1)}" fill="#aaa"/>`;
    }
    const yb = T + rows * bh;
    o += `<line x1="${mid - 12 - half}" y1="${yb}" x2="${mid - 12}" y2="${yb}" stroke="#000"/><line x1="${mid + 12}" y1="${yb}" x2="${mid + 12 + half}" y2="${yb}" stroke="#000"/>`;
    for (const v of [0, 20, 40]) {
      o += txt(xs(v, -1), yb + 13, v, { size: 10 }) + txt(xs(v, 1), yb + 13, v, { size: 10 });
      o += `<line x1="${xs(v, -1)}" y1="${yb}" x2="${xs(v, -1)}" y2="${yb + 3}" stroke="#000"/><line x1="${xs(v, 1)}" y1="${yb}" x2="${xs(v, 1)}" y2="${yb + 3}" stroke="#000"/>`;
    }
    o += txt(mid, yb + 27, '（%）', { size: 10 });
    o += txt(18, T + 10, '男性', { size: 11 }) + txt(W - 18, T + 10, '女性', { size: 11 });
    return o + '</g>';
  };
  const lab = 50;
  let o = svgOpen(lab + 3 * W + 2 * 8, H);
  // 年齢の目盛り（左端に共通で置く）
  for (let i = 0; i < 14; i += (i < 13 ? 1 : 1)) {
    if (i % 2 === 1 && i !== 13) continue;
    const y = T + (rows - 1 - i) * bh + bh / 2 + 4;
    o += txt(lab - 4, y, AGE14[i], { size: 10, anchor: 'end' });
  }
  o += txt(lab - 4, T - 6, '（歳）', { size: 10, anchor: 'end' });
  Q3R.forEach(([sym, name], k) => { o += one(sym, name, lab + k * (W + 8)); });
  return o + '</svg>';
}

// =====================================================================
// 問4 空き家（2003年・2023年）
// タ＝大阪市、チ＝鹿児島県、ツ＝山梨県。凡例 サ＝賃貸・売却用及び二次的住宅を除く空き家、シ＝賃貸用の空き家。
// 正解 ③（鹿児島県＝チ、賃貸・売却用及び二次的住宅を除く空き家＝サ）
// =====================================================================
const Q4 = D.q4;
const Q4R = [['タ', '大阪市'], ['チ', '鹿児島県'], ['ツ', '山梨県']];
const Q4SEG = [['other', 'サ', '#222', null], ['rent', 'シ', '#9a9a9a', null], ['sale', '売却用の空き家', '#fff', null], ['second', '二次的住宅', 'url(#hatch4)', null]];
function fig4() {
  const width = 600, height = 330, L = 112, R = 60, T = 18, B = 84, xMax = 25;
  const w = width - L - R;
  const x = (v) => L + (v / xMax) * w;
  let o = svgOpen(width, height);
  o += `<defs><pattern id="hatch4" patternUnits="userSpaceOnUse" width="5" height="5" patternTransform="rotate(45)"><rect width="5" height="5" fill="#fff"/><line x1="0" y1="0" x2="0" y2="5" stroke="#000" stroke-width="1.2"/></pattern></defs>`;
  const rows = [];
  for (const [sym, name] of [['全国', '全国'], ...Q4R]) for (const y of ['2003', '2023']) rows.push([sym, name, y]);
  const bh = 17, gap = 5, groupGap = 12;
  let y = T;
  for (let v = 0; v <= xMax; v += 5) o += `<line x1="${x(v)}" y1="${T - 4}" x2="${x(v)}" y2="${T + 4 * (2 * bh + gap + groupGap)}" stroke="#ddd"/>`;
  let prev = null;
  for (const [sym, name, yy] of rows) {
    if (prev && prev !== sym) y += groupGap;
    if (prev !== sym) o += txt(L - 78, y + bh + 5, sym, { size: sym.length > 1 ? 13 : 16, bold: sym.length === 1 });
    o += txt(L - 6, y + 12, yy + '年', { size: 11, anchor: 'end' });
    const r = Q4[name][yy].rates;
    let acc = 0;
    for (const [k, , fill] of Q4SEG) {
      o += `<rect x="${x(acc).toFixed(1)}" y="${y}" width="${(x(acc + r[k]) - x(acc)).toFixed(1)}" height="${bh}" fill="${fill}" stroke="#000" stroke-width="0.7"/>`;
      acc += r[k];
    }
    o += txt(x(acc) + 4, y + 12, f1(r.vac), { size: 11, anchor: 'start' });
    y += bh + gap;
    prev = sym;
  }
  const yb = y + 2;
  o += `<line x1="${L}" y1="${yb}" x2="${L + w}" y2="${yb}" stroke="#000"/>`;
  for (let v = 0; v <= xMax; v += 5) o += txt(x(v), yb + 14, v, { size: 11 });
  o += txt(L + w + 22, yb + 14, '（%）', { size: 11 });
  // 凡例
  const ly = yb + 30;
  [['サ', '#222'], ['シ', '#9a9a9a'], ['売却用の空き家', '#fff'], ['二次的住宅', 'url(#hatch4)']].forEach(([s, fill], i) => {
    const lx = L - 40 + i * 120;
    o += `<rect x="${lx}" y="${ly}" width="18" height="12" fill="${fill}" stroke="#000" stroke-width="0.7"/>` + txt(lx + 24, ly + 11, s, { size: s.length === 1 ? 14 : 12, anchor: 'start', bold: s.length === 1 });
  });
  o += txt(L + w / 2, ly + 34, '数値は住宅総数に占める空き家の割合（空き家率）', { size: 11 });
  return o + '</svg>';
}

// =====================================================================
// 問5 日本人と外国人の人口の増減（2024年、都道府県）
// E＝北海道、F＝三重県、G＝沖縄県（正解 ①）。表6は3道県の名前つきの在留資格別構成（在留外国人統計 2024年12月末）
// =====================================================================
const Q5 = D.q5;
const Q5R = [['E', '北海道'], ['F', '三重県'], ['G', '沖縄県']];
const Q5G = [['mibun', '永住者・定住者など'], ['jisshu', '技能実習'], ['tokutei', '特定技能'], ['ryugaku', '留学'], ['other', 'その他']];
// 構成比（%）。四捨五入の誤差は「その他」で調整して合計を100.0にする
function q5comp(p) {
  const d = D.q5_status[p], g = { ...d.groups };
  g.other = (g.other || 0) + (g.gijinkoku || 0);
  const r = Object.fromEntries(Q5G.slice(0, 4).map(([k]) => [k, Math.round((1000 * g[k]) / d.total) / 10]));
  r.other = Math.round(10 * (100 - Q5G.slice(0, 4).reduce((a, [k]) => a + r[k], 0))) / 10;
  return r;
}
function fig5() {
  const width = 560, height = 400, L = 60, R = 18, T = 16, B = 50;
  const w = width - L - R, h = height - T - B;
  const x0 = -2.0, x1 = 0.5, y0 = 0, y1 = 25;
  const x = (v) => L + ((v - x0) / (x1 - x0)) * w, y = (v) => T + h - ((v - y0) / (y1 - y0)) * h;
  let o = svgOpen(width, height);
  for (let v = -2.0; v <= 0.51; v += 0.5) o += `<line x1="${x(v)}" y1="${T}" x2="${x(v)}" y2="${T + h}" stroke="${Math.abs(v) < 1e-9 ? '#000' : '#ddd'}"/>` + txt(x(v), T + h + 16, (v > 0 ? '+' : v < 0 ? '−' : '') + Math.abs(v).toFixed(1), { size: 11 });
  for (let v = 0; v <= y1; v += 5) o += `<line x1="${L}" y1="${y(v)}" x2="${L + w}" y2="${y(v)}" stroke="#ddd"/>` + txt(L - 6, y(v) + 4, v, { size: 11, anchor: 'end' });
  o += `<rect x="${L}" y="${T}" width="${w}" height="${h}" fill="none" stroke="#000"/>`;
  const hidden = new Set(Q5R.map(([, p]) => p));
  for (const [p, v] of Object.entries(Q5)) {
    if (p === '合計' || hidden.has(p)) continue;
    o += `<circle cx="${x(v.jp_rate).toFixed(1)}" cy="${y(v.fr_rate).toFixed(1)}" r="3" fill="#fff" stroke="#000" stroke-width="1"/>`;
  }
  const T5 = Q5['東京都'];
  o += txt(x(T5.jp_rate) - 6, y(T5.fr_rate) + 4, '東京都', { size: 12, anchor: 'end' });
  const N = Q5['合計'];
  o += `<path d="M${x(N.jp_rate) - 5},${y(N.fr_rate) - 5}L${x(N.jp_rate) + 5},${y(N.fr_rate) + 5}M${x(N.jp_rate) - 5},${y(N.fr_rate) + 5}L${x(N.jp_rate) + 5},${y(N.fr_rate) - 5}" stroke="#000" stroke-width="1.8"/>`;
  o += txt(x(N.jp_rate) + 8, y(N.fr_rate) + 15, '全国', { size: 12, anchor: 'start' });
  const off = { E: [-16, -4], F: [-16, -4], G: [16, -6] };
  for (const [s, p] of Q5R) {
    const v = Q5[p];
    o += `<circle cx="${x(v.jp_rate).toFixed(1)}" cy="${y(v.fr_rate).toFixed(1)}" r="4.5" fill="#000"/>`;
    o += lbl(x(v.jp_rate) + off[s][0], y(v.fr_rate) + off[s][1] + 6, s, 15);
  }
  o += txt(L + w / 2, T + h + 36, '日本人人口の増減率（%）', { size: 12 });
  o += `<text x="16" y="${T + h / 2}" font-size="12" text-anchor="middle" ${FONT} transform="rotate(-90 16 ${T + h / 2})">外国人人口の増加率（%）</text>`;
  return o + '</svg>';
}

// =====================================================================
// 問6 人口規模別の市町村の人口増減（2015→2020年）。正解 ②
// =====================================================================
const Q6 = D.q6;
const clsName = (c) => (c.hi > 1e8 ? '30万人以上' : c.lo === 0 ? '5千人未満' : `${c.lo >= 10000 ? c.lo / 10000 + '万' : c.lo / 1000 + '千'}〜${c.hi >= 10000 ? c.hi / 10000 + '万' : c.hi / 1000 + '千'}人`);

const P = `
<h1>第5問　日本の人口減少と地域の変化（配点 20）</h1>
<p class="meta">解答番号 20 〜 25 ／ 目標 13分 ／ 通し演習13</p>
<p class="lead">日本の人口減少と地域の変化に関する次の問い（問1〜6）に答えよ。</p>

<section>
<p><span class="q">問1</span>　人口が減少する中で、各地方の中心となる都市に人口が集まる傾向がみられる。次の表1中のア〜ウは、仙台市、広島市、福岡市のいずれかについて、2024年の転入超過数を、移動前または移動後の住所地の人口10万人当たりの値で示したものであり、表2は、3つの都市について、それぞれの都市がある地方の全体との間の2024年の転入超過数と、その地方の人口を示したものである。仙台市、広島市、福岡市とア〜ウとの正しい組合せを、下の①〜⑥のうちから一つ選べ。${mark(20)}</p>
<p class="figtitle">表1</p>
${tbl(['', '同じ県内の他の市町村との間<br>（県の人口10万人当たり）', '同じ地方の他県との間<br>（他県の人口10万人当たり）'],
  Q1R.map(([s, c]) => [s, s1(Q1V[c].ownRate), s1(Q1V[c].regRate)]))}
<p class="src" style="text-align:left">単位は人。県の人口は、その都市自身の人口を含む。</p>
<p class="figtitle">表2</p>
${tbl(['', '都市がある地方', '地方の全体との間の<br>転入超過数（人）', '地方の人口<br>（百万人）'],
  Q1C.map(([c, , r]) => [c, r, sgn(Q1V[c].whole), Q1V[c].wholePop.toFixed(2)]))}
<p class="src" style="text-align:left">地方の全体は、都市がある県（その都市自身を除く）と同じ地方の他県を合わせた範囲。東北地方は6県、中国地方は5県、九州地方は沖縄県を含む8県。地方の人口は、その都市自身の人口を含む。<br>
転入超過数は、転入者数から転出者数を引いた数で、マイナスは転出超過を示す。国外との移動は含まない。人口は2025年1月1日現在。<br>
住民基本台帳人口移動報告、住民基本台帳に基づく人口により作成。</p>
${choices(['仙台市', '広島市', '福岡市'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問2</span>　人口の高齢化は、どの地域でも同じしくみで進んでいるわけではない。次の図1中のＡ〜Ｃは、北海道の3つの市町を示したものであり、下の表3中のＰ〜Ｒは、Ａ〜Ｃのいずれかについて、人口と65歳以上人口の割合を示したものである。Ｃに該当するものを表3中のＰ〜Ｒのうちから選び、Ｃの65歳以上人口（実数）の2000年から2020年にかけての変化について述べた下の文ｆ〜ｈのうちから適当なものを選んだとき、その組合せとして最も適当なものを、下の①〜⑨のうちから一つ選べ。${mark(21)}</p>
<p class="figtitle">図1</p>
${fig2()}
<p class="src">市町の範囲は2020年。国勢調査の境界データにより作成。</p>
<p class="figtitle">表3</p>
${tbl(['', '人口<br>2000年（人）', '人口<br>2020年（人）', '65歳以上人口の割合<br>2000年（%）', '65歳以上人口の割合<br>2020年（%）'],
  Q2R.map(([s, c]) => [s, fmt(Q2[c]['2000'].pop), fmt(Q2[c]['2020'].pop), f1(Q2[c]['2000'].pct65), f1(Q2[c]['2020'].pct65)]))}
<p class="src">市町の範囲は2020年。65歳以上人口の割合は、年齢不詳を除いて算出。国勢調査により作成。</p>
<p>ｆ　2倍以上に増えた。<br>ｇ　1.2倍以上2倍未満に増えた。<br>ｈ　増加は1割未満にとどまった。</p>
${three3('Ｃ', ['Ｐ', 'Ｑ', 'Ｒ'], '65歳以上人口の変化', ['ｆ', 'ｇ', 'ｈ'])}
</section>

<section>
<p><span class="q">問3</span>　外国人住民の分布や年齢構成には、地域の産業が反映される。次の図2中のＡ〜Ｃは、外国人住民の割合が比較的高い3つの町村を示したものである。また、下の図3は、Ａ〜Ｃのいずれかであるカ〜クについて、外国人住民の男女別・年齢階級別の構成を示したものであり、表4は、カ〜クの外国人の人数を、2つの統計で示したものである。Ａ〜Ｃとカ〜クとの正しい組合せを、下の①〜⑥のうちから一つ選べ。${mark(22)}</p>
<p class="figtitle">図2</p>
${fig3map()}
<p class="figtitle">図3</p>
${fig3pyr()}
<p class="src">各町村の外国人住民の総数に占める割合。2021年1月1日現在。住民基本台帳に基づく人口により作成。</p>
<p class="figtitle">表4</p>
${tbl(['', '国勢調査<br>（2020年10月1日）', '住民基本台帳<br>（2021年1月1日）'],
  Q3R.map(([s, c]) => [s, fmt(Q3[c].census2020.foreign), fmt(Q3[c].jumin2021.total)]))}
<p class="src">単位は人。国勢調査は調査日に3か月以上住んでいる、または住むことになっている人を、住民基本台帳は住民票のある人を数える。<br>国勢調査、住民基本台帳に基づく人口により作成。</p>
${choices(['Ａ', 'Ｂ', 'Ｃ'], perm3('カ', 'キ', 'ク'))}
</section>

<section>
<p><span class="q">問4</span>　人口が減少する中で、空き家の増加が問題となっている。次の図4は、全国と、大阪市、鹿児島県、山梨県のいずれかであるタ〜ツについて、住宅総数に占める空き家の割合を、空き家の種類別に2003年と2023年について示したものであり、表5は、タ〜ツの空き家のうち一戸建の住宅の割合を示したものである。図4中の凡例サとシは、賃貸用の空き家、賃貸・売却用及び二次的住宅を除く空き家のいずれかである。鹿児島県に該当する記号と、賃貸・売却用及び二次的住宅を除く空き家に該当する凡例との組合せとして最も適当なものを、下の①〜⑥のうちから一つ選べ。${mark(23)}</p>
<p class="figtitle">図4</p>
${fig4()}
<p class="src" style="text-align:left">賃貸・売却用及び二次的住宅を除く空き家は、転勤・入院などのため居住世帯が長期にわたって不在の住宅や、建て替えなどのために取り壊すことになっている住宅など。二次的住宅は、別荘や、ふだん住んでいる住宅とは別に、残業で遅くなったときに寝泊まりするなどたまに使う住宅。<br>住宅・土地統計調査により作成。</p>
<p class="figtitle">表5</p>
${tbl(['', 'タ', 'チ', 'ツ'], [
  ['空き家のうち一戸建の割合<br>2003年（%）', ...Q4R.map(([, c]) => f1(Q4[c].detached_share['2003']))],
  ['空き家のうち一戸建の割合<br>2023年（%）', ...Q4R.map(([, c]) => f1(Q4[c].detached_share['2023']))]])}
<p class="src">住宅・土地統計調査により作成。</p>
${three2('鹿児島県', ['タ', 'チ', 'ツ'], '賃貸・売却用及び二次的<br>住宅を除く空き家', ['サ', 'シ'])}
</section>

<section>
<p><span class="q">問5</span>　日本人の人口が減少する一方で、外国人の人口は増加している。次の図5は、都道府県別に、2024年の1年間の日本人人口の増減率と外国人人口の増加率を示したものであり、図5中のＥ〜Ｇは、北海道、三重県、沖縄県のいずれかである。また、表6は、北海道、三重県、沖縄県に住む外国人の在留資格別の構成を示したものである。北海道、三重県、沖縄県とＥ〜Ｇとの正しい組合せを、下の①〜⑥のうちから一つ選べ。${mark(24)}</p>
<p class="figtitle">図5</p>
${fig5()}
<p class="src">住民基本台帳に記載された人口による。2024年1月1日から2025年1月1日までの増減。住民基本台帳に基づく人口により作成。</p>
<p class="figtitle">表6</p>
${tbl(['', ...Q5G.map(([, h]) => h)], ['北海道', '三重県', '沖縄県'].map((p) => { const r = q5comp(p); return [p, ...Q5G.map(([k]) => f1(r[k]))]; }))}
<p class="src" style="text-align:left">単位は%。2024年12月末現在。中長期在留者と特別永住者の合計に占める割合。永住者・定住者などは、永住者、特別永住者、日本人の配偶者等、永住者の配偶者等、定住者の合計。その他には、技術・人文知識・国際業務、家族滞在などを含む。<br>在留外国人統計により作成。</p>
${choices(['北海道', '三重県', '沖縄県'], perm3('Ｅ', 'Ｆ', 'Ｇ'))}
</section>

<section>
<p><span class="q">問6</span>　次の表7は、全国の市町村（東京都の特別区を含む）を2015年の人口規模によって分け、2015年から2020年にかけての人口の変化を示したものであり、表8は、それぞれの階級の2020年の年齢構成を示したものである。表7・表8をもとに先生と生徒が話し合った会話文中の下線部①〜④のうちから、<b>適当でないもの</b>を一つ選べ。${mark(25)}</p>
<p class="figtitle">表7</p>
${tbl(['2015年の人口', '市町村数', 'うち人口が<br>増加した市町村', 'うち人口が10%以上<br>減少した市町村', '階級全体の<br>人口増減率（%）', '2020年の人口の<br>全国に占める割合（%）'],
  Q6.classes.map((c) => [clsName(c), c.n, c.n_inc, c.n_dec10, s1(c.rate), f1(c.share20)]))}
<p class="src" style="text-align:left">市町村の範囲は2020年。政令指定都市は1市として数える。原子力発電所の事故による避難のため2015年の人口（組替）が得られない福島県の4町を除く。国勢調査により作成。</p>
<p class="figtitle">表8</p>
${tbl(['2015年の人口', ...Q6.classes.map(clsName)], [
  ['15歳未満の割合（%）', ...Q6.classes.map((c) => f1(c.u15_pct))],
  ['65歳以上の割合（%）', ...Q6.classes.map((c) => f1(c.o65_pct))]])}
<p class="src">2020年。年齢不詳を除いて算出。国勢調査により作成。</p>
<div class="memo">
先　生「人口の規模によって、人口の変化に違いはあるでしょうか」<br>
ミノル「①<u>人口5千人未満の市町村では、4割以上の市町村で5年間に人口が1割以上減少していて、65歳以上の人の割合も4割を超えています</u>」<br>
サツキ「②<u>人口が増加した市町村の割合は、人口規模の小さい階級ほど低くなっています</u>。人口が少ない市町村ほど、人口を維持するのが難しいようです」<br>
カズヤ「一方で、③<u>人口30万人以上の市区でも、半数近くでは人口が減少しています</u>」<br>
先　生「大都市でも人口が減っているところがあるのですね。人口がどこに集まっているかも確かめてみましょう」<br>
ミノル「④<u>2015年に人口10万人以上だった市区には、全国の人口の7割が住んでいて、これらの2つの階級を合わせると、人口は増加しています</u>」<br>
先　生「人口の減少が続く中で、人口規模の大きな都市への集中が進んでいることがわかりますね」
</div>
</section>
<p class="src" style="margin-top:32px">統計の出典：総務省「住民基本台帳人口移動報告」（2024年）、「住民基本台帳に基づく人口、人口動態及び世帯数」（2021年・2025年）、総務省統計局「国勢調査」（2000年・2020年）、「住宅・土地統計調査」（2003年・2023年）、法務省「在留外国人統計」（2024年12月末）。いずれも e-Stat により2026年12月取得。地図：Natural Earth（world-atlas）、国勢調査の境界データ（e-Stat 統計GIS）。</p>`;

const html = `<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>通し演習13 第5問 人口減少と地域</title>
${style}
<style>u{text-decoration:none;border-bottom:1.5px solid #000}</style>
</head><body><main>${P}</main></body></html>`;
writeFileSync(outDir + 'index.html', html);
console.log('wrote', (html.length / 1024).toFixed(0), 'KB');
