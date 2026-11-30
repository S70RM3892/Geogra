// 通し演習11 第5問 少子高齢化と国際人口移動 — World Bank API のデータで作成
// データ: tools/data/m11_q5_aging.json（tools/build_m11_q5_aging_data.py で 2026-11-30 取得、WDI 更新日 2026-11-11）
import { writeFileSync, readFileSync, mkdirSync } from 'node:fs';
import { map, pyramid } from './figs.mjs';
const here = new URL('.', import.meta.url).pathname;
const style = readFileSync(here + 'page_style.html', 'utf-8');
const outDir = new URL('../practice/m11_q5_aging/', import.meta.url).pathname;
mkdirSync(outDir, { recursive: true });
const W = JSON.parse(readFileSync(here + 'data/m11_q5_aging.json', 'utf-8')).data;
const nums = ['①', '②', '③', '④', '⑤', '⑥', '⑦', '⑧', '⑨'];
const choices = (head, rows) => {
  let t = `<table class="ch"><tr><th></th>${rows[0].map((_, i) => `<th>${nums[i]}</th>`).join('')}</tr>`;
  head.forEach((h, r) => { t += `<tr><th>${h}</th>${rows[r].map((c) => `<td>${c}</td>`).join('')}</tr>`; });
  return t + '</table>';
};
const perm3 = (a, b, c) => [[a, a, b, b, c, c], [b, c, a, c, a, b], [c, b, c, a, b, a]];
const two2 = (h1, a, h2, b) => choices([h1, h2], [[a[0], a[0], a[1], a[1]], [b[0], b[1], b[0], b[1]]]);
const three3 = (h1, a, h2, b) => choices([h1, h2], [a.flatMap((x) => [x, x, x]), [0, 1, 2].flatMap(() => b)]);
const mark = (n) => `<span class="mark">${n}</span>`;
const g = (c, k, y) => { const x = W[c]?.[k]?.[String(y)]; if (x == null) throw new Error(`missing ${c} ${k} ${y}`); return x; };
const f1 = (c, k, y) => g(c, k, y).toFixed(1);
const f2 = (c, k, y) => g(c, k, y).toFixed(2);
const man = (c, y) => Math.round(g(c, 'SP.POP.TOTL', y) / 1e4).toLocaleString('en-US');
const tbl = (head, rows) => `<table><tr>${head.map((h) => `<th>${h}</th>`).join('')}</tr>${rows.map((r) => `<tr>${r.map((c, i) => (i === 0 ? `<th>${c}</th>` : `<td>${c}</td>`)).join('')}</tr>`).join('')}</table>`;
const range = (a, b, s = 1) => Array.from({ length: Math.floor((b - a) / s) + 1 }, (_, i) => a + i * s);
const FONT = `font-family="'Hiragino Mincho ProN','Yu Mincho','IPAMincho',serif"`;
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');

// ---------- 自前の折れ線グラフ（縦軸の下限・系列名の位置・数値ラベルを指定できる） ----------
// series: [{name, values, dash, width, at:{x, dx, dy, anchor}, marks:[{x, dx, dy}]}]
function lc({ xs, series, yMin = 0, yMax, yStep, yLabel = '', width = 560, height = 300, xTicks = null, L = 52, R = 24, T = 26, B = 40 }) {
  const X = (v) => L + ((v - xs[0]) / (xs[xs.length - 1] - xs[0])) * (width - L - R);
  const Y = (v) => height - B - ((v - yMin) / (yMax - yMin)) * (height - T - B);
  let s = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}"><rect width="${width}" height="${height}" fill="#fff"/>`;
  for (let v = yMin; v <= yMax + 1e-9; v += yStep) {
    s += `<line x1="${L}" y1="${Y(v)}" x2="${width - R}" y2="${Y(v)}" stroke="${v === yMin ? '#000' : '#ccc'}" stroke-width="${v === yMin ? 1 : 0.6}"/>`;
    s += `<text x="${L - 6}" y="${Y(v) + 4}" font-size="11" text-anchor="end" ${FONT}>${v}</text>`;
  }
  s += `<line x1="${L}" y1="${Y(yMin)}" x2="${L}" y2="${Y(yMax)}" stroke="#000"/>`;
  s += `<text x="${L - 6}" y="${T - 10}" font-size="11" text-anchor="end" ${FONT}>${esc(yLabel)}</text>`;
  for (const v of xTicks ?? xs.filter((v) => v % 10 === 0)) {
    s += `<line x1="${X(v)}" y1="${Y(yMin)}" x2="${X(v)}" y2="${Y(yMin) + 4}" stroke="#000"/>`;
    s += `<text x="${X(v)}" y="${Y(yMin) + 17}" font-size="11" text-anchor="middle" ${FONT}>${v}</text>`;
  }
  s += `<text x="${width - R}" y="${Y(yMin) + 32}" font-size="11" text-anchor="end" ${FONT}>（年）</text>`;
  for (const ser of series) {
    const pts = xs.map((v, i) => `${X(v).toFixed(1)},${Y(ser.values[i]).toFixed(1)}`).join(' ');
    s += `<polyline points="${pts}" fill="none" stroke="#000" stroke-width="${ser.width ?? 2}" stroke-dasharray="${ser.dash || ''}"/>`;
    if (ser.dots) for (let i = 0; i < xs.length; i++) s += `<circle cx="${X(xs[i])}" cy="${Y(ser.values[i])}" r="3" fill="#000"/>`;
    if (ser.at) {
      const i = xs.indexOf(ser.at.x);
      const x = X(ser.at.x) + (ser.at.dx ?? 0), y = Y(ser.values[i]) + (ser.at.dy ?? 0);
      const w = ser.name.length * 14 + 6;
      const x0 = ser.at.anchor === 'end' ? x - w + 3 : ser.at.anchor === 'middle' ? x - w / 2 : x - 3;
      if (ser.at.leader) s += `<line x1="${X(ser.at.x)}" y1="${Y(ser.values[i])}" x2="${x}" y2="${y - 13}" stroke="#000" stroke-width="0.8"/>`;
      s += `<rect x="${x0}" y="${y - 14}" width="${w}" height="18" fill="#fff" opacity="0.9"/>`;
      s += `<text x="${x}" y="${y}" font-size="14" font-weight="bold" text-anchor="${ser.at.anchor ?? 'start'}" ${FONT}>${esc(ser.name)}</text>`;
    }
    for (const m of ser.marks ?? []) {
      const i = xs.indexOf(m.x);
      s += `<text x="${X(m.x) + (m.dx ?? 0)}" y="${Y(ser.values[i]) + (m.dy ?? -6)}" font-size="11" text-anchor="${m.anchor ?? 'middle'}" ${FONT}>${ser.values[i].toFixed(1)}</text>`;
    }
  }
  return s + '</svg>';
}
const ser = (c, k, ys, scale = 1) => ys.map((y) => g(c, k, y) * scale);

// ---------- 問1: 65歳以上の割合の推移（ア〜ウ）× 合計特殊出生率（カ〜ク）の対応づけ ----------
// 国名は出さず、図の線と表の行を「出生率の低下の時期 → 数十年後の高齢化の速さ」という原理で結びつけさせる。
// ア=アイルランド, イ=オランダ, ウ=フィンランド / カ=フィンランド, キ=オランダ, ク=アイルランド（正解⑥: ア-ク, イ-キ, ウ-カ）
// 図1: 1980年はウ12.0・イ11.5（比1.04）、1970年はアが最も高い（直感と逆）。表1: 1980年 カ1.63・キ1.60（比1.02）、2010年 カ1.87・キ1.79（比1.04）。決め手は1970年（1.83と2.57）。
const ys1 = range(1970, 2024);
const fig1 = lc({
  xs: ys1, yMin: 5, yMax: 35, yStep: 5, yLabel: '（%）', width: 560, height: 310, R: 30, xTicks: [1970, 1980, 1990, 2000, 2010, 2020],
  series: [
    { name: '日本', values: ser('JPN', 'SP.POP.65UP.TO.ZS', ys1), width: 1.2, dash: '', at: { x: 2008, dx: -8, dy: -10, anchor: 'end' } },
    { name: 'ア', values: ser('IRL', 'SP.POP.65UP.TO.ZS', ys1), width: 2.2, dash: '', at: { x: 2002, dx: 0, dy: 22, anchor: 'middle' } },
    { name: 'イ', values: ser('NLD', 'SP.POP.65UP.TO.ZS', ys1), dash: '2 3', at: { x: 2016, dx: 10, dy: 24, anchor: 'middle', leader: true } },
    { name: 'ウ', values: ser('FIN', 'SP.POP.65UP.TO.ZS', ys1), dash: '7 4', at: { x: 2016, dx: -14, dy: -10, anchor: 'middle' } },
  ],
});
const yrs1 = [1960, 1970, 1980, 2010];
const t1 = tbl(['', ...yrs1.map((y) => `${y}年`)], [['カ', 'FIN'], ['キ', 'NLD'], ['ク', 'IRL']].map(([sy, c]) => [sy, ...yrs1.map((y) => f2(c, 'SP.DYN.TFRT.IN', y))]));

// ---------- 問2: 出生時の性比 × 合計特殊出生率（9択） ----------
// 線: ア=ベトナム, イ=韓国, ウ=中国。表: カ=韓国, キ=ベトナム, ク=中国。問うのは韓国（正解④＝イ・カ）
// 表2: 1975年 カ3.43・ク3.57（比1.04）、1995年 カ1.63・ク1.59（比1.03）。決め手は1985年（1.66と2.63）と、図2の偏りの山の時期との対応。
const ys2 = range(1981, 2023);
// 年ごとの推計値のぶれをならすため、3か年移動平均（前年・当年・翌年の平均）で示す
const ma3 = (c, k, ys, sc = 1) => ys.map((y) => ((g(c, k, y - 1) + g(c, k, y) + g(c, k, y + 1)) / 3) * sc);
const fig2 = lc({
  xs: ys2, yMin: 100, yMax: 120, yStep: 5, yLabel: '', width: 560, height: 300, R: 30, xTicks: [1990, 2000, 2010, 2020],
  series: [
    { name: '日本', values: ma3('JPN', 'SP.POP.BRTH.MF', ys2, 100), width: 1.2, at: { x: 2016, dx: 0, dy: 18, anchor: 'middle' } },
    { name: 'イ', values: ma3('KOR', 'SP.POP.BRTH.MF', ys2, 100), dash: '2 3', at: { x: 1990, dx: 0, dy: -10, anchor: 'middle' } },
    { name: 'ア', values: ma3('VNM', 'SP.POP.BRTH.MF', ys2, 100), dash: '7 4', at: { x: 2012, dx: 0, dy: 20, anchor: 'middle' } },
    { name: 'ウ', values: ma3('CHN', 'SP.POP.BRTH.MF', ys2, 100), dash: '', at: { x: 2004, dx: 0, dy: -10, anchor: 'middle' } },
  ],
}).replace('</svg>', `<text x="40" y="16" font-size="11" ${FONT}>（女児100人当たりの男児の数）</text></svg>`);
const tf = (c, y) => f2(c, 'SP.DYN.TFRT.IN', y);
const yrs2 = [1975, 1985, 1995];
const t2 = tbl(['', ...yrs2.map((y) => `${y}年`)], [['カ', 'KOR'], ['キ', 'VNM'], ['ク', 'CHN'], ['日本', 'JPN']].map(([s, c]) => [s, ...yrs2.map((y) => tf(c, y))]));

// 表示範囲の外にある国の輪郭を取り除いて、ページを軽くする（tools/build_m10_q5_asiaurban.mjs と同じ処理。図の見た目は変わらない）
const dropOutside = (svg, w, h) => {
  const inside = (d) => {
    const n = d.match(/-?[\d.]+(?:e-?\d+)?/g)?.map(Number) ?? [];
    let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity;
    for (let i = 0; i + 1 < n.length; i += 2) { x0 = Math.min(x0, n[i]); x1 = Math.max(x1, n[i]); y0 = Math.min(y0, n[i + 1]); y1 = Math.max(y1, n[i + 1]); }
    return !(x1 < 0 || x0 > w || y1 < 0 || y0 > h);
  };
  const keep = (d) => (d.match(/M[^M]*/g) ?? []).filter(inside).join('');
  return svg
    .replace(/<path d="([^"]*)" fill="#e6e6e6" stroke="none"\/>/g, (m, d) => { const k = keep(d); return k ? `<path d="${k}" fill="#e6e6e6" stroke="none"/>` : ''; })
    .replace(/<path d="([^"]*)" fill="none" stroke="#777" stroke-width="0.4"\/>/, (m, d) => `<path d="${keep(d)}" fill="none" stroke="#777" stroke-width="0.4"/>`);
};

// ---------- 問3: ヨーロッパの地図 × 自然増加率・社会増加率の散布図 ----------
// 地図: A=スペイン, B=ドイツ, C=ギリシャ。散布図: ア=ドイツ, イ=ギリシャ, ウ=スペイン（正解⑤）
// 2010年代の自然増加率はドイツ−2.09・ギリシャ−2.04（比1.02）で並ぶ。決め手は社会増加率の2期間の変化の向き（ドイツ上昇、ギリシャ・スペイン低下）と大きさ、破線（人口増減0）との位置関係。
// イタリアは問4・問5に国名つきで出て、問4の図5（外国生まれの割合が2000年代に急増）が問3の答えを裏づけるので使わない。
const fig3map = dropOutside(map({
  width: 420, height: 330, extent: [[-10, 35], [30, 60]], rotate: [-10, 0], detail: 50,
  shaded: [
    { id: '724', fill: '#666', label: 'A', at: [-3.7, 40.0] },
    { id: '276', fill: '#666', label: 'B', at: [10.3, 51.0] },
    { id: '300', fill: '#666', label: 'C', at: [22.4, 39.3] },
  ],
}), 420, 330);
const nat = (c, y) => g(c, 'SP.DYN.CBRT.IN', y) - g(c, 'SP.DYN.CDRT.IN', y);
const soc = (c, y) => (g(c, 'SM.POP.NETM', y) / g(c, 'SP.POP.TOTL', y)) * 1000;
const avg = (f, c, a, b) => range(a, b).reduce((s, y) => s + f(c, y), 0) / (b - a + 1);
const rates = (c) => ({ p0: [avg(nat, c, 2000, 2009), avg(soc, c, 2000, 2009)], p1: [avg(nat, c, 2010, 2019), avg(soc, c, 2010, 2019)] });
const R3 = { 日本: rates('JPN'), ア: rates('DEU'), イ: rates('GRC'), ウ: rates('ESP') };
function scatter3() {
  const width = 460, height = 500, L = 56, R = 16, T = 20, B = 50;
  const xMin = -4, xMax = 4, yMin = -4, yMax = 14;
  const X = (v) => L + ((v - xMin) / (xMax - xMin)) * (width - L - R);
  const Y = (v) => T + ((yMax - v) / (yMax - yMin)) * (height - T - B);
  let s = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}"><rect width="${width}" height="${height}" fill="#fff"/>`;
  s += `<defs><marker id="ah3" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#000"/></marker></defs>`;
  for (let v = xMin; v <= xMax; v += 2) s += `<line x1="${X(v)}" y1="${Y(yMin)}" x2="${X(v)}" y2="${Y(yMax)}" stroke="${v === 0 ? '#000' : '#ddd'}" stroke-width="${v === 0 ? 1 : 0.6}"/><text x="${X(v)}" y="${Y(yMin) + 16}" font-size="11" text-anchor="middle" ${FONT}>${v}</text>`;
  for (let v = yMin; v <= yMax; v += 2) s += `<line x1="${X(xMin)}" y1="${Y(v)}" x2="${X(xMax)}" y2="${Y(v)}" stroke="${v === 0 ? '#000' : '#ddd'}" stroke-width="${v === 0 ? 1 : 0.6}"/><text x="${X(xMin) - 5}" y="${Y(v) + 4}" font-size="11" text-anchor="end" ${FONT}>${v}</text>`;
  s += `<rect x="${X(xMin)}" y="${Y(yMax)}" width="${X(xMax) - X(xMin)}" height="${Y(yMin) - Y(yMax)}" fill="none" stroke="#000"/>`;
  // 人口増減ゼロの線（自然増加率＋社会増加率＝0）
  s += `<line x1="${X(xMin)}" y1="${Y(-xMin)}" x2="${X(xMax)}" y2="${Y(-xMax)}" stroke="#000" stroke-width="1" stroke-dasharray="5 4"/>`;
  s += `<text x="${width / 2 + 20}" y="${height - 12}" font-size="12" text-anchor="middle" ${FONT}>自然増加率（‰）</text>`;
  s += `<text x="14" y="${(T + height - B) / 2}" font-size="12" text-anchor="middle" ${FONT} transform="rotate(-90 14 ${(T + height - B) / 2})">社会増加率（‰）</text>`;
  const lab = { 日本: [-8, 5, 'end'], ア: [-9, -4, 'end'], イ: [-9, 6, 'end'], ウ: [10, 2, 'start'] };
  for (const [k, { p0, p1 }] of Object.entries(R3)) {
    s += `<line x1="${X(p0[0])}" y1="${Y(p0[1])}" x2="${X(p1[0])}" y2="${Y(p1[1])}" stroke="#000" stroke-width="1.6" marker-end="url(#ah3)"/>`;
    s += `<circle cx="${X(p0[0])}" cy="${Y(p0[1])}" r="4.5" fill="#fff" stroke="#000" stroke-width="1.4"/>`;
    s += `<circle cx="${X(p1[0])}" cy="${Y(p1[1])}" r="4.5" fill="#000"/>`;
    const [dx, dy, an] = lab[k];
    s += `<text x="${X(p1[0]) + dx}" y="${Y(p1[1]) + dy}" font-size="${k === '日本' ? 13 : 15}" font-weight="bold" text-anchor="${an}" ${FONT}>${k}</text>`;
  }
  // 凡例（左上の空いた所に置く）
  const LX = -3.85, LX2 = -0.3, LY = 13.6;
  s += `<rect x="${X(LX)}" y="${Y(LY)}" width="${X(LX2) - X(LX)}" height="44" fill="#fff" stroke="#000" stroke-width="0.8"/>`;
  s += `<circle cx="${X(LX) + 12}" cy="${Y(LY) + 14}" r="4.5" fill="#fff" stroke="#000" stroke-width="1.4"/><text x="${X(LX) + 22}" y="${Y(LY) + 18}" font-size="11" ${FONT}>2000〜2009年の平均</text>`;
  s += `<circle cx="${X(LX) + 12}" cy="${Y(LY) + 32}" r="4.5" fill="#000"/><text x="${X(LX) + 22}" y="${Y(LY) + 36}" font-size="11" ${FONT}>2010〜2019年の平均</text>`;
  return s + '</svg>';
}
const fig3 = scatter3();

// ---------- 問4: 外国生まれの人の割合の推移 × 総人口（割合×総量） ----------
const ys4 = [1990, 1995, 2000, 2005, 2010, 2015, 2020, 2024];
const fig4 = lc({
  xs: ys4, yMin: 0, yMax: 14, yStep: 2, yLabel: '（%）', width: 540, height: 290, xTicks: ys4, R: 64,
  series: [
    { name: 'イタリア', values: ser('ITA', 'SM.POP.TOTL.ZS', ys4), dots: true, at: { x: 2024, dx: 8, dy: 5 }, marks: [{ x: 2000, dy: -8, dx: -2 }, { x: 2024, dy: -10 }] },
    { name: '韓国', values: ser('KOR', 'SM.POP.TOTL.ZS', ys4), dash: '6 4', dots: true, at: { x: 2024, dx: 8, dy: -2 }, marks: [{ x: 2000, dy: -4, dx: 14 }, { x: 2024, dy: -9 }] },
    { name: '日本', values: ser('JPN', 'SM.POP.TOTL.ZS', ys4), dash: '2 3', dots: true, at: { x: 2024, dx: 8, dy: 16 }, marks: [{ x: 2000, dy: -9, dx: -4 }, { x: 2024, dy: 16 }] },
  ],
});
const t4 = tbl(['', '2000年', '2024年'], [['日本', man('JPN', 2000), man('JPN', 2024)], ['韓国', man('KOR', 2000), man('KOR', 2024)], ['イタリア', man('ITA', 2000), man('ITA', 2024)]]);

// ---------- 問5: 従属人口指数の推移 × 老年人口指数 ----------
const ys5 = range(1960, 2024);
const fig5 = lc({
  xs: ys5, yMin: 30, yMax: 100, yStep: 10, yLabel: '', width: 560, height: 310, R: 30,
  series: [
    { name: '日本', values: ser('JPN', 'SP.POP.DPND', ys5), width: 2.4, at: { x: 2012, dx: -6, dy: -12, anchor: 'end' } },
    { name: 'タイ', values: ser('THA', 'SP.POP.DPND', ys5), dash: '7 4', at: { x: 1970, dx: 6, dy: -8, anchor: 'start' } },
    { name: 'フランス', values: ser('FRA', 'SP.POP.DPND', ys5), dash: '2 3', at: { x: 1968, dx: 0, dy: -8, anchor: 'middle' } },
    { name: 'イタリア', values: ser('ITA', 'SP.POP.DPND', ys5), dash: '10 3 2 3', at: { x: 1990, dx: 0, dy: 20, anchor: 'middle' } },
  ],
});
const ol = (c, y) => f1(c, 'SP.POP.DPND.OL', y);
const t5 = tbl(['', '2000年', '2024年'], [['日本', 'JPN'], ['タイ', 'THA'], ['フランス', 'FRA'], ['イタリア', 'ITA']].map(([n, c]) => [n, ol(c, 2000), ol(c, 2024)]));

// ---------- 問6: 香港とシンガポールの人口ピラミッド（2024年）× 指標の表 ----------
// P=シンガポール, Q=香港（記号で伏せ、表5の65歳以上の割合などと照合させる）。正解②
const AGES = ['0004', '0509', '1014', '1519', '2024', '2529', '3034', '3539', '4044', '4549', '5054', '5559', '6064', '6569', '7074', '7579', '80UP'];
const Y6 = 2024;
// 男性・女性の表示と1%ごとの目盛り線をつけた人口ピラミッド（tools/figs.mjs の pyramid をもとに自前で描く）
function pyr6(c, title) {
  const mf = g(c, 'SP.POP.TOTL.MA.ZS', Y6) / 100;
  const male = AGES.map((a) => g(c, `SP.POP.${a}.MA.5Y`, Y6) * mf);
  const female = AGES.map((a) => g(c, `SP.POP.${a}.FE.5Y`, Y6) * (1 - mf));
  const width = 330, height = 360, top = 52, bottom = 38, mid = width / 2, gap = 34, max = 6;
  const n = AGES.length, barH = (height - top - bottom) / n, scale = (mid - gap / 2 - 12) / max;
  const yAxis = height - bottom;
  let s = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}"><rect width="${width}" height="${height}" fill="#fff"/>`;
  s += `<text x="${mid}" y="20" font-size="17" text-anchor="middle" font-weight="bold" ${FONT}>${esc(title)}</text>`;
  s += `<text x="${mid - gap / 2 - 60}" y="${top - 10}" font-size="13" text-anchor="middle" font-weight="bold" ${FONT}>男性</text>`;
  s += `<text x="${mid + gap / 2 + 60}" y="${top - 10}" font-size="13" text-anchor="middle" font-weight="bold" ${FONT}>女性</text>`;
  for (let v = 1; v <= max; v++) for (const dir of [-1, 1]) {
    const x = mid + dir * (gap / 2 + v * scale);
    s += `<line x1="${x}" y1="${top}" x2="${x}" y2="${yAxis}" stroke="#ccc" stroke-width="0.6"/>`;
  }
  for (let i = 0; i < n; i++) {
    const y = yAxis - (i + 1) * barH;
    s += `<rect x="${mid - gap / 2 - male[i] * scale}" y="${y}" width="${male[i] * scale}" height="${barH - 1}" fill="#555"/>`;
    s += `<rect x="${mid + gap / 2}" y="${y}" width="${female[i] * scale}" height="${barH - 1}" fill="#aaa"/>`;
    const lab = i === n - 1 ? '80〜' : i % 2 === 0 ? String(i * 5) : '';
    if (lab) s += `<text x="${mid}" y="${y + barH - 3}" font-size="9" text-anchor="middle" ${FONT}>${lab}</text>`;
  }
  s += `<text x="${mid}" y="${top - 2}" font-size="9" text-anchor="middle" ${FONT}>（歳）</text>`;
  s += `<line x1="10" y1="${yAxis}" x2="${width - 10}" y2="${yAxis}" stroke="#000" stroke-width="0.8"/>`;
  for (let v = 0; v <= max; v += 2) for (const dir of [-1, 1]) {
    const x = mid + dir * (gap / 2 + v * scale);
    s += `<line x1="${x}" y1="${yAxis}" x2="${x}" y2="${yAxis + 4}" stroke="#000"/><text x="${x}" y="${yAxis + 16}" font-size="10" text-anchor="middle" ${FONT}>${v}</text>`;
  }
  s += `<text x="${mid}" y="${height - 4}" font-size="10" text-anchor="middle" ${FONT}>（%）</text>`;
  return s + '</svg>';
}
const fig6 = `<div class="row">${pyr6('SGP', 'P')}${pyr6('HKG', 'Q')}</div>`;
const t6 = tbl(['', '総人口（万人）', '合計特殊出生率', '65歳以上の割合（%）', '外国生まれの人の割合（%）'], [
  ['香港', man('HKG', Y6), f2('HKG', 'SP.DYN.TFRT.IN', Y6), f1('HKG', 'SP.POP.65UP.TO.ZS', Y6), f1('HKG', 'SM.POP.TOTL.ZS', Y6)],
  ['シンガポール', man('SGP', Y6), f2('SGP', 'SP.DYN.TFRT.IN', Y6), f1('SGP', 'SP.POP.65UP.TO.ZS', Y6), f1('SGP', 'SM.POP.TOTL.ZS', Y6)],
]);

const P = `
<h1>第5問　少子高齢化と国際人口移動（配点 20）</h1>
<p class="meta">解答番号 20 〜 25 ／ 目標 12分 ／ 通し演習11</p>
<p class="lead">出生率の低下と平均寿命の延びによって、ヨーロッパや東アジアでは人口の高齢化が進み、国境を越える人の移動が人口の動きを左右する国も増えている。少子高齢化と国際人口移動に関する次の問い（問1〜6）に答えよ。</p>

<section>
<p><span class="q">問1</span>　次の図1中のア〜ウは、ヨーロッパの3か国について、総人口に占める65歳以上人口の割合の推移を日本と比較して示したものである。また、下の表1中のカ〜クは、同じ3か国のいずれかについて、合計特殊出生率を示したものである。図1中のア〜ウと表1中のカ〜クとの正しい組合せを、下の①〜⑥のうちから一つ選べ。${mark(20)}</p>
<p class="figtitle">図1</p>${fig1}
<p class="figtitle">表1　合計特殊出生率</p>${t1}
<p class="src">World Bank資料（国連の推計）により作成。</p>
${choices(['ア', 'イ', 'ウ'], perm3('カ', 'キ', 'ク'))}
</section>

<section>
<p><span class="q">問2</span>　出生時の男女の比率（女児100人当たりの男児の数）は、自然な状態では105前後になるとされる。しかし、男児を望む意識が強い社会で出生数を少なくする傾向が強まると、胎児の性別を調べて出産を選ぶ行為などによって、男児の割合が高くなることがある。次の図2中のア〜ウは、韓国、中国、ベトナムのいずれかについて、出生時の男女の比率の推移を示したものである。また、下の表2中のカ〜クは、同じ3か国のいずれかについて、合計特殊出生率を示したものである。韓国に該当するものを、図2中のア〜ウと表2中のカ〜クからそれぞれ選び、その組合せとして最も適当なものを、下の①〜⑨のうちから一つ選べ。${mark(21)}</p>
<p class="figtitle">図2</p>${fig2}
<p class="src">3か年移動平均の値で示した。</p>
<p class="figtitle">表2　合計特殊出生率</p>${t2}
<p class="src">World Bank資料（国連の推計）により作成。</p>
${three3('図2', ['ア', 'イ', 'ウ'], '表2', ['カ', 'キ', 'ク'])}
</section>

<section>
<p><span class="q">問3</span>　次の図3中のA〜Cは、ヨーロッパの3か国を示したものである。また、下の図4中のア〜ウは、A〜Cのいずれかと日本について、人口の自然増加率と社会増加率の年平均値を、2000〜2009年と2010〜2019年の2期間で示したものである。A〜Cとア〜ウとの正しい組合せを、下の①〜⑥のうちから一つ選べ。${mark(22)}</p>
<p class="figtitle">図3</p>${fig3map}
<p class="figtitle">図4</p>${fig3}
<p class="src">自然増加率は出生率−死亡率、社会増加率は（入国者−出国者）÷総人口。いずれも人口1,000人当たり（‰）。<br>破線は、自然増加率と社会増加率の和が0となる位置を示す。World Bank資料（国連の推計）により作成。</p>
${choices(['A', 'B', 'C'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問4</span>　ユキさんとケンさんは、外国生まれの人が人口の変化に果たす役割を調べるため、次の図5と表3を作成した。図5は日本、韓国、イタリアにおける外国生まれの人の割合の推移を、表3は3か国の総人口を示したものである。図5と表3をもとにした会話文中の空欄ＡとＢに当てはまる語句の組合せとして最も適当なものを、下の①〜④のうちから一つ選べ。${mark(23)}</p>
<p class="figtitle">図5　総人口に占める外国生まれの人の割合</p>${fig4}
<p class="src">図中の数値は2000年と2024年の値。外国生まれの人には、国籍を取得した人を含む。</p>
<p class="figtitle">表3　総人口（万人）</p>${t4}
<p class="src">World Bank資料（国連の推計）により作成。</p>
<div class="memo">
<b>ユキ</b>：2024年の外国生まれの人の割合は、イタリアが日本の約4倍だね。<br>
<b>ケン</b>：人数で比べてみよう。2000年から2024年にかけての外国生まれの人の増加数は、イタリアが日本の約（　Ａ　）倍になるよ。<br>
<b>ユキ</b>：総人口の変化と合わせて考えると、外国生まれではない人の数は、この期間に（　Ｂ　）ことがわかるね。
</div>
<p>Ａ　カ　5　　キ　2.5<br>
Ｂ　ｆ　日本とイタリアでは減少し、韓国では増加した<br>
　　ｇ　日本では減少したが、イタリアと韓国では増加した</p>
${two2('Ａ', ['カ', 'キ'], 'Ｂ', ['ｆ', 'ｇ'])}
</section>

<section>
<p><span class="q">問5</span>　次の図6は、日本、タイ、フランス、イタリアについて、従属人口指数の推移を示したものであり、表4は、4か国の老年人口指数を示したものである。図6と表4をもとに、4か国の人口の年齢構成について述べた下の文章中の下線部①〜④のうちから、<b>適当でないもの</b>を一つ選べ。${mark(24)}</p>
<p class="figtitle">図6　従属人口指数</p>${fig5}
<p class="figtitle">表4　老年人口指数</p>${t5}
<p class="src">従属人口指数＝（0〜14歳人口＋65歳以上人口）÷15〜64歳人口×100<br>老年人口指数＝65歳以上人口÷15〜64歳人口×100<br>年少人口指数＝0〜14歳人口÷15〜64歳人口×100<br>World Bank資料（国連の推計）により作成。</p>
<div class="memo">日本の従属人口指数は、①<u>1990年代の初めから上昇に転じ、その後は主に老年人口指数の上昇によって高まって、2024年には4か国の中で最も高い</u>。フランスの従属人口指数は、2024年にはイタリアを上回っており、②<u>これはフランスの方がイタリアよりも年少人口指数が高いためである</u>。タイでは、③<u>従属人口指数が1970年代から大きく低下し、2000年代の前半には日本の1990年ごろの水準を下回った</u>。こうした生産年齢人口の割合が高い時期は、経済成長に有利な「人口ボーナス」とよばれる。タイの従属人口指数は2000年と2024年でほぼ同じ水準だが、その内訳をみると、④<u>2000年から2024年にかけて老年人口指数は2倍以上に上がり、年少人口指数は半分以下に下がった</u>。</div>
</section>

<section>
<p><span class="q">問6</span>　次の図7中のPとQは、香港とシンガポールのいずれかについて、人口ピラミッドを示したものである。また、下の表5は、両都市の人口に関する指標を示したものである。図7と表5から読み取れることがらについて述べた文として最も適当なものを、下の①〜④のうちから一つ選べ。${mark(25)}</p>
<p class="figtitle">図7</p>${fig6}
<p class="src">統計年次は2024年。各年齢階級の男女別の人口を、総人口に占める割合で示した。80歳以上の女性の割合は、Pが${(g('SGP', 'SP.POP.80UP.FE.5Y', Y6) * (1 - g('SGP', 'SP.POP.TOTL.MA.ZS', Y6) / 100)).toFixed(1)}%、Qが${(g('HKG', 'SP.POP.80UP.FE.5Y', Y6) * (1 - g('HKG', 'SP.POP.TOTL.MA.ZS', Y6) / 100)).toFixed(1)}%。</p>
<p class="figtitle">表5</p>${t6}
<p class="src">統計年次は2024年。人口には、外国から働きに来て滞在している人を含む。World Bank資料（国連の推計）により作成。</p>
<ol class="opts">
<li>①　外国生まれの人の割合はシンガポールの方が高く、外国生まれの人の人数もシンガポールの方が香港より多い。</li>
<li>②　80歳以上の女性の人数は、香港がシンガポールの2倍以上である。</li>
<li>③　シンガポールでは、20〜24歳、25〜29歳、30〜34歳のいずれの年齢階級でも、女性の人数が男性を上回っている。</li>
<li>④　香港はシンガポールより合計特殊出生率が低く、0〜4歳の人口の割合もシンガポールの半分に満たない。</li>
</ol>
</section>
<p class="src" style="margin-top:32px">統計の出典：World Bank, World Development Indicators（2026年11月取得。年齢構成・出生・死亡・人口移動は国連 World Population Prospects 2024、外国生まれの人は国連 International Migrant Stock 2024 にもとづく推計）。地図：Natural Earth（world-atlas）。</p>`;

const html = `<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>通し演習11 第5問 少子高齢化と人口移動</title>
${style}
<style>u{text-decoration:none;border-bottom:1.5px solid #000}.row svg{max-width:48%}</style>
</head><body><main>${P}</main></body></html>`;
writeFileSync(outDir + 'index.html', html);
console.log('wrote', (html.length / 1024).toFixed(0), 'KB');
for (const [k, v] of Object.entries(R3)) console.log(k, v.p0.map((x) => x.toFixed(2)), v.p1.map((x) => x.toFixed(2)));
