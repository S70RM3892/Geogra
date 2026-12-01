// 通し演習13 第4問 鉱産資源とエネルギー資源の生産と貿易
// データ: tools/data/m13_q4_minerals.json（tools/build_m13_q4_minerals_data.py が取得）
//   USGS Minerals Yearbook（リチウム・ボーキサイト・コバルト・アルミニウム・銅の国別生産量）
//   Our World in Data energy-data（Energy Institute Statistical Review of World Energy 2025、Ember）
//   World Bank, World Development Indicators
import { writeFileSync, readFileSync, mkdirSync } from 'node:fs';
import { feature, mesh } from 'topojson-client';
import { geoPath, geoGraticule10 } from 'd3-geo';
import { geoRobinson } from 'd3-geo-projection';

const here = new URL('.', import.meta.url).pathname;
const style = readFileSync(here + 'page_style.html', 'utf-8');
const outDir = new URL('../practice/m13_q4_minerals/', import.meta.url).pathname;
mkdirSync(outDir, { recursive: true });
const DATA = JSON.parse(readFileSync(here + 'data/m13_q4_minerals.json', 'utf-8'));
const U = DATA.usgs, O = DATA.owid, W = DATA.wb;
const topo = JSON.parse(readFileSync(here + 'node_modules/world-atlas/countries-110m.json'));

const nums = ['①', '②', '③', '④', '⑤', '⑥', '⑦', '⑧', '⑨'];
const FONT = `font-family="'Hiragino Mincho ProN','Yu Mincho','IPAMincho',serif"`;
const mark = (n) => `<span class="mark">${n}</span>`;
const svgOpen = (w, h) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}"><rect width="${w}" height="${h}" fill="#fff"/>`;
const txt = (x, y, s, { size = 11, anchor = 'middle', bold = false, fill = '#000' } = {}) =>
  `<text x="${x}" y="${y}" font-size="${size}" text-anchor="${anchor}" ${FONT}${bold ? ' font-weight="bold"' : ''} fill="${fill}">${s}</text>`;
const lbl = (x, y, s, size = 16) => {
  const w = s.length * size * 0.95 + 6, hh = size + 4;
  return `<rect x="${x - w / 2}" y="${y - hh + 4}" width="${w}" height="${hh}" fill="#fff" opacity="0.9"/>` + txt(x, y, s, { size, bold: true });
};
const choices = (head, rows) => {
  let t = `<table class="ch"><tr><th></th>${rows[0].map((_, i) => `<th>${nums[i]}</th>`).join('')}</tr>`;
  head.forEach((h, r) => { t += `<tr><th>${h}</th>${rows[r].map((c) => `<td>${c}</td>`).join('')}</tr>`; });
  return t + '</table>';
};
const tbl = (head, rows, cls = '') => `<table${cls ? ` class="${cls}"` : ''}><tr>${head.map((h) => `<th>${h}</th>`).join('')}</tr>${rows.map((r) => `<tr>${r.map((c, i) => (i === 0 ? `<th>${c}</th>` : `<td>${c}</td>`)).join('')}</tr>`).join('')}</table>`;
const need = (v, what) => { if (v == null || Number.isNaN(v)) throw new Error('missing ' + what); return v; };
const us = (t, k, y) => need(U[t]?.[k]?.[String(y)], `${t} ${k} ${y}`);
const ow = (c, y, k) => need(O[c]?.[String(y)]?.[k], `owid ${c} ${y} ${k}`);
const wb = (c, k, y) => need(W[c]?.[k]?.[String(y)], `wb ${c} ${k} ${y}`);

// ---------- 世界地図（比例円） ----------
const land = feature(topo, topo.objects.countries);
const borders = mesh(topo, topo.objects.countries, (a, b) => a !== b);
function circleMap(items, { width = 620, height = 268, title = '' } = {}) {
  const mw = 520; // 地図の幅（右側に凡例）
  const proj = geoRobinson().rotate([-10, 0]).fitExtent([[4, 4], [mw - 4, height - 4]], { type: 'Sphere' });
  const path = geoPath(proj).digits(1);
  let o = svgOpen(width, height);
  o += `<path d="${path({ type: 'Sphere' })}" fill="#fff" stroke="#000"/>`;
  o += `<path d="${path(land)}" fill="#e3e3e3" stroke="none"/><path d="${path(borders)}" fill="none" stroke="#888" stroke-width="0.4"/>`;
  const R = (s) => 3.7 * Math.sqrt(s);
  [...items].sort((a, b) => b.s - a.s).forEach(({ at, s }) => {
    const [x, y] = proj(at);
    o += `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${R(s).toFixed(1)}" fill="#555" fill-opacity="0.7" stroke="#000" stroke-width="0.8"/>`;
  });
  // 凡例（右下。同心円の下端をそろえる）
  const lx = mw + 14, base = height - 18;
  o += txt(lx + 34, base - 2 * R(50) - 12, '（%）', { size: 10 });
  // 10% の目盛りは、20% と 5% の目盛りと重ならないよう引き出し線を長くする
  [[50, 40], [20, 40], [10, 66], [5, 40]].forEach(([v, len]) => {
    const r = R(v);
    o += `<circle cx="${lx}" cy="${base - r}" r="${r}" fill="none" stroke="#000" stroke-width="0.8"/>`;
    o += `<line x1="${lx}" y1="${base - 2 * r}" x2="${lx + len}" y2="${base - 2 * r}" stroke="#000" stroke-width="0.5"/>` + txt(lx + len + 3, base - 2 * r + 4, v, { size: 10, anchor: 'start' });
  });
  if (title) o += lbl(mw + 40, 30, title, 20);
  return o + '</svg>';
}

// 国の位置（比例円の中心。領土のおよその中央）
const AT = {
  AUS: [134, -25], CHL: [-70.5, -26], CHN: [104, 34], ARG: [-65, -30], BRA: [-50, -12], GIN: [-11, 10.5], IND: [79, 22],
  IDN: [115, -2], RUS: [95, 61], SAU: [45, 24], JAM: [-77.3, 18.1], KAZ: [67, 48], COD: [23.5, -3], PHL: [122, 12.5],
  CUB: [-79, 21.7], MDG: [46.8, -19.5], CAN: [-96, 58], PNG: [144, -6.5], TUR: [35, 39], NCL: [165.5, -21.3],
};
// 世界の生産量に占める割合（%）。1%以上の国のみ
const share = (t, key, y, tot) => (us(t, key, y) / tot) * 100;
const LI = (() => { // リチウム 2022年（リチウム含有量）。アメリカ合衆国は非公表で合計に含まれない
  const y = 2022, tot = us('lithium_t_li', 'Total6', y);
  const v = {
    AUS: us('lithium_t_li', 'Australia, spodumene', y),
    // 水酸化リチウムは炭酸リチウムからつくるため、USGSの世界合計には含まれない（表の注4）。二重計上を避けて除く
    CHL: us('lithium_t_li', 'Chile, subsurface brine|Lithium carbonate', y) + us('lithium_t_li', 'Chile, subsurface brine|Lithium chloride', y),
    CHN: us('lithium_t_li', 'China, lithium carbonate', y),
    ARG: us('lithium_t_li', 'Argentina, subsurface brine|Lithium carbonate', y) + us('lithium_t_li', 'Argentina, subsurface brine|Lithium chloride', y),
    BRA: us('lithium_t_li', 'Brazil, concentrate', y),
  };
  return Object.fromEntries(Object.entries(v).map(([c, x]) => [c, (x / tot) * 100]));
})();
const BX = (() => {
  const y = 2022, tot = us('bauxite_kt', 'Total', y);
  const k = { AUS: 'Australia', GIN: 'Guinea, dry basise, 2', CHN: 'China', BRA: 'Brazil, dry basis', IND: 'India', IDN: 'Indonesia', RUS: 'Russia', SAU: 'Saudi Arabia', JAM: 'Jamaica, dry basis', KAZ: 'Kazakhstan' };
  return Object.fromEntries(Object.entries(k).map(([c, n]) => [c, share('bauxite_kt', n, y, tot)]));
})();
const CO = (() => {
  const y = 2022, tot = us('cobalt_mine_t', 'Total', y);
  const k = { COD: 'Congo (Kinshasa)e, 6', IDN: 'Indonesiae, 8', RUS: 'Russia14', AUS: 'Australia4', PHL: 'Philippinese, 13', CUB: 'Cubae, 7', MDG: 'Madagascare, 9', CAN: 'Canada5', PNG: 'Papua New Guinea12', CHN: 'China', TUR: 'Turkey15', NCL: 'New Caledoniae, 11' };
  return Object.fromEntries(Object.entries(k).map(([c, n]) => [c, share('cobalt_mine_t', n, y, tot)]));
})();
for (const [nm, m] of [['LI', LI], ['BX', BX], ['CO', CO]]) for (const [c, v] of Object.entries(m)) if (v < 1) throw new Error(`${nm} ${c} < 1%: ${v}`);
const pts = (m) => Object.entries(m).map(([c, s]) => ({ at: AT[c], s }));
// 問1の正解: リチウムは イ、文は Ｂ（⑤）。Ａ・Ｃは誤り
const FIG1 = { ア: pts(BX), イ: pts(LI), ウ: pts(CO) };
const andes = LI.CHL + LI.ARG;

// ---------- 問2: 化石燃料の自給率（2000年・2024年） ----------
// ア=インドネシア, イ=カナダ, ウ=オーストラリア。X=天然ガス, Y=石炭, Z=石油。正解 ⑧（ウ・Y）
// 参照の行はインド（判定1回目で、中国の石炭が熱量ベースで103となり「100超＝輸出」の注と実態（純輸入国）が矛盾したため差し替え）
const FUEL = { X: 'gas', Y: 'coal', Z: 'oil' };
const Q2 = [['インド', 'IND'], ['ア', 'IDN'], ['イ', 'CAN'], ['ウ', 'AUS']];
const ssr = (c, y, f) => Math.round((ow(c, y, f + '_production') / ow(c, y, f + '_consumption')) * 100);

// ---------- 問3: アルミニウムの精錬と発電（2021年） ----------
// 地図 A=アイスランド, B=バーレーン, C=モザンビーク。図3・表2 サ=アイスランド, シ=モザンビーク, ス=バーレーン。
// 精錬に必要な電力量（1.5万kWh/t と仮定）÷発電量 を計算させる。正解 ③（Ｃの文）
const Q3 = [['サ', 'ISL', 'Iceland'], ['シ', 'MOZ', 'Mozambique'], ['ス', 'BHR', 'Bahrain']];
const mixOf = (c) => {
  const r = O[c]['2021'];
  const hy = r.hydro_share_elec, ga = r.gas_share_elec, ot = r.other_renewables_share_elec;
  return [hy, ga, ot, Math.max(0, 100 - hy - ga - ot)];
};
function fig3map() {
  const width = 560, height = 330;
  const land50 = land;
  const b50 = borders;
  const ext = { type: 'MultiPoint', coordinates: [[-30, -40], [75, -40], [-30, 76], [75, 76]] };
  const proj = geoRobinson().rotate([-20, 0]).fitExtent([[4, 4], [width - 4, height - 4]], ext);
  const path = geoPath(proj.clipExtent([[0, 0], [width, height]])).digits(1);
  let o = svgOpen(width, height);
  o += `<path d="${path(geoGraticule10())}" fill="none" stroke="#ddd" stroke-width="0.4"/>`;
  o += `<path d="${path(land50)}" fill="#e3e3e3" stroke="none"/><path d="${path(b50)}" fill="none" stroke="#888" stroke-width="0.4"/>`;
  const P = [['A', -18.6, 64.9, 16, 5], ['B', 50.55, 26.05, 14, 4], ['C', 35.0, -17.5, 16, 4]];
  for (const [s, lon, lat, dx, dy] of P) {
    const [x, y] = proj([lon, lat]);
    o += `<circle cx="${x}" cy="${y}" r="5" fill="#000" stroke="#fff" stroke-width="1.2"/>`;
    o += lbl(x + dx, y + dy, s, 16);
  }
  o += `<rect x="0.5" y="0.5" width="${width - 1}" height="${height - 1}" fill="none" stroke="#000"/>`;
  return o + '</svg>';
}
function fig3mix() {
  const width = 560, L = 50, R = 44, T = 40, bh = 30, gap = 14;
  const height = T + Q3.length * (bh + gap) + 28;
  const w = width - L - R;
  const fills = ['#333', '#bbb', 'url(#hatch3)', '#fff'];
  const leg = ['水力', '天然ガス', '地熱・バイオマスなど', 'その他'];
  let o = svgOpen(width, height);
  o += `<defs><pattern id="hatch3" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="6" height="6" fill="#fff"/><line x1="0" y1="0" x2="0" y2="6" stroke="#000" stroke-width="1.4"/></pattern></defs>`;
  let lx = L;
  leg.forEach((t, i) => {
    o += `<rect x="${lx}" y="12" width="16" height="12" fill="${fills[i]}" stroke="#000"/>` + txt(lx + 21, 23, t, { size: 12, anchor: 'start' });
    lx += 21 + t.length * 12 + 18;
  });
  Q3.forEach(([s, c], j) => {
    const y = T + j * (bh + gap);
    o += txt(L - 14, y + bh / 2 + 6, s, { size: 15, bold: true });
    let x = L;
    mixOf(c).forEach((v, i) => {
      const bw = (v / 100) * w;
      if (bw <= 0.05) return;
      o += `<rect x="${x}" y="${y}" width="${bw}" height="${bh}" fill="${fills[i]}" stroke="#000" stroke-width="0.8"/>`;
      if (bw > 30) {
        const lab = Math.round(v);
        o += i === 2 ? `<rect x="${x + bw / 2 - 11}" y="${y + bh / 2 - 8}" width="22" height="15" fill="#fff"/>` + txt(x + bw / 2, y + bh / 2 + 4, lab, { size: 11 })
          : txt(x + bw / 2, y + bh / 2 + 4, lab, { size: 11, fill: i === 0 ? '#fff' : '#000' });
      }
      x += bw;
    });
  });
  const yb = height - 20;
  for (let v = 0; v <= 100; v += 20) {
    const x = L + (v / 100) * w;
    o += `<line x1="${x}" y1="${yb - 4}" x2="${x}" y2="${yb}" stroke="#000"/>` + txt(x, yb + 13, v, { size: 10 });
  }
  o += `<line x1="${L}" y1="${yb}" x2="${L + w}" y2="${yb}" stroke="#000"/>` + txt(L + w + 14, yb + 4, '(%)', { size: 10, anchor: 'start' });
  return o + '</svg>';
}

// ---------- 問4: 銅の鉱山生産と精錬生産（2016年・2020年） ----------
const CU = [
  ['チリ', 'Chile|Total', 'Chile, primary|Total'],
  ['ペルー', 'Peru|Total', 'Peru, primary|Total'],
  ['中国', 'China|Total', 'China|Total, primary and secondary'],
  ['コンゴ民主共和国', 'Congo (Kinshasa)|Total', 'Congo (Kinshasa), primary|Total'],
  ['日本', null, 'Japan|Total'],
];
const man = (t) => t / 1e4; // t → 万t
const cuMine = (k, y) => (k ? man(us('copper_mine_t', k, y)) : 0);
const cuRef = (k, y) => man(us('copper_refinery_t', k, y));
const SXEW = [['チリ', 'Chile|Leaching, electrowon'], ['ペルー', 'Peru|Leaching, electrowon'], ['中国', 'China|Leaching, electrowon'], ['コンゴ民主共和国', 'Congo (Kinshasa)|Leaching, electrowon']];
function fig4() {
  const width = 600, L = 118, R = 56, T = 44, xMax = 1100;
  const gh = 64, bh = 12;
  const height = T + CU.length * gh + 34;
  const w = width - L - R;
  const x = (v) => L + (v / xMax) * w;
  let o = svgOpen(width, height);
  for (let v = 0; v <= xMax; v += 100) o += `<line x1="${x(v)}" y1="${T - 4}" x2="${x(v)}" y2="${T + CU.length * gh}" stroke="${v ? '#e2e2e2' : '#000'}"/>`;
  for (let v = 0; v <= xMax; v += 200) o += txt(x(v), T + CU.length * gh + 15, v, { size: 10 });
  o += txt(L + w + 6, T + CU.length * gh + 15, '（万t）', { size: 10, anchor: 'start' });
  const bars = [['鉱山生産 2016年', '#fff', 'm', 2016], ['鉱山生産 2020年', '#999', 'm', 2020], ['精錬生産 2016年', 'url(#hatch4)', 'r', 2016], ['精錬生産 2020年', '#222', 'r', 2020]];
  o += `<defs><pattern id="hatch4" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="5" height="5" fill="#fff"/><line x1="0" y1="0" x2="0" y2="5" stroke="#000" stroke-width="1.3"/></pattern></defs>`;
  let lx = 20;
  bars.forEach(([t, f]) => { o += `<rect x="${lx}" y="10" width="16" height="11" fill="${f}" stroke="#000" stroke-width="0.8"/>` + txt(lx + 20, 20, t, { size: 11, anchor: 'start' }); lx += 20 + t.length * 11 + 16; });
  CU.forEach(([name, mk, rk], i) => {
    const y0 = T + i * gh + 6;
    o += txt(L - 8, y0 + 2 * bh + 6, name, { size: name.length > 5 ? 11.5 : 13, anchor: 'end' });
    bars.forEach(([, f, kind, yy], j) => {
      const yb = y0 + j * bh;
      const v = kind === 'm' ? cuMine(mk, yy) : cuRef(rk, yy);
      if (kind === 'm' && !mk) { o += txt(x(0) + 4, yb + 10, '－', { size: 10, anchor: 'start' }); return; }
      o += `<rect x="${x(0)}" y="${yb}" width="${x(v) - x(0)}" height="${bh - 1}" fill="${f}" stroke="#000" stroke-width="0.7"/>`;
      o += txt(x(v) + 4, yb + 9.5, v.toFixed(1), { size: 10, anchor: 'start' });
    });
  });
  return o + '</svg>';
}

// ---------- 問5: 輸出品目の構成（2003年・2023年）と資源レント（2021年） ----------
// ①=ボリビア ②=カザフスタン ③=モンゴル ④=パプアニューギニア（問うのはパプアニューギニア、正解 ④）
const Q5 = [['①', 'BOL'], ['②', 'KAZ'], ['③', 'MNG'], ['④', 'PNG']];
const EXP = ['TX.VAL.FUEL.ZS.UN', 'TX.VAL.MMTL.ZS.UN', 'TX.VAL.FOOD.ZS.UN', 'TX.VAL.AGRI.ZS.UN', 'TX.VAL.MANF.ZS.UN'];
function fig5() {
  const width = 600, L = 92, R = 44, T = 46, bh = 18, rowGap = 4, grpGap = 14;
  const fills = ['#222', '#888', 'url(#h5a)', 'url(#h5b)', '#d6d6d6', '#fff'];
  const leg = ['燃料', '鉱石・金属', '食料', '農業原料', '工業製品', 'その他'];
  const height = T + Q5.length * (2 * bh + rowGap + grpGap) + 26;
  const w = width - L - R;
  let o = svgOpen(width, height);
  o += `<defs><pattern id="h5a" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="5" height="5" fill="#fff"/><line x1="0" y1="0" x2="0" y2="5" stroke="#000" stroke-width="1.2"/></pattern>`
    + `<pattern id="h5b" width="5" height="5" patternUnits="userSpaceOnUse"><rect width="5" height="5" fill="#fff"/><circle cx="2.5" cy="2.5" r="1.1" fill="#000"/></pattern></defs>`;
  let lx = 20;
  leg.forEach((t, i) => { o += `<rect x="${lx}" y="12" width="16" height="12" fill="${fills[i]}" stroke="#000" stroke-width="0.8"/>` + txt(lx + 20, 23, t, { size: 12, anchor: 'start' }); lx += 20 + t.length * 12 + 16; });
  Q5.forEach(([s, c], i) => {
    const y0 = T + i * (2 * bh + rowGap + grpGap);
    o += txt(22, y0 + bh + 6, s, { size: 16, bold: true });
    [2003, 2023].forEach((yy, k) => {
      const y = y0 + k * (bh + rowGap);
      o += txt(L - 8, y + bh - 4, yy + '年', { size: 11, anchor: 'end' });
      const v = EXP.map((ind) => wb(c, ind, yy));
      v.push(Math.max(0, 100 - v.reduce((a, b) => a + b, 0)));
      let x = L;
      v.forEach((p, j) => {
        const bw = (p / 100) * w;
        if (bw <= 0.05) return;
        o += `<rect x="${x}" y="${y}" width="${bw}" height="${bh}" fill="${fills[j]}" stroke="#000" stroke-width="0.7"/>`;
        if (bw > 24 && j !== 2 && j !== 3) o += txt(x + bw / 2, y + bh - 5, Math.round(p), { size: 10.5, fill: j === 0 ? '#fff' : '#000' });
        else if (bw > 24) o += `<rect x="${x + bw / 2 - 9}" y="${y + 3}" width="18" height="12" fill="#fff"/>` + txt(x + bw / 2, y + bh - 5, Math.round(p), { size: 10.5 });
        x += bw;
      });
    });
  });
  const yb = height - 18;
  for (let v = 0; v <= 100; v += 20) { const x = L + (v / 100) * w; o += `<line x1="${x}" y1="${yb - 4}" x2="${x}" y2="${yb}" stroke="#000"/>` + txt(x, yb + 13, v, { size: 10 }); }
  o += `<line x1="${L}" y1="${yb}" x2="${L + w}" y2="${yb}" stroke="#000"/>` + txt(L + w + 14, yb + 4, '(%)', { size: 10, anchor: 'start' });
  return o + '</svg>';
}
const RENT = [['石油', 'NY.GDP.PETR.RT.ZS'], ['天然ガス', 'NY.GDP.NGAS.RT.ZS'], ['石炭', 'NY.GDP.COAL.RT.ZS'], ['鉱物', 'NY.GDP.MINR.RT.ZS']];

// ---------- 数値の確認（文の正誤がデータと合っているか） ----------
const chk = (cond, msg) => { if (!cond) throw new Error('check failed: ' + msg); };
// 問2: 表1の値が実際の純輸出入の向きと合うこと（インドは石炭・石油・2024年の天然ガスを純輸入、2000年の天然ガスはLNG輸入開始前でほぼ自給）
chk(ssr('IND', 2000, 'coal') < 100 && ssr('IND', 2024, 'coal') < 100 && ssr('IND', 2024, 'gas') < 100 && ssr('IND', 2000, 'oil') < 100, 'India importer');
chk(['IDN', 'CAN', 'AUS'].every((c) => ssr(c, 2024, 'coal') > 100 && ssr(c, 2024, 'gas') > 100), 'IDN/CAN/AUS coal & gas exporters');
chk(ssr('IDN', 2024, 'oil') < 100 && ssr('AUS', 2024, 'oil') < 100 && ssr('CAN', 2024, 'oil') > 100, 'oil direction');
// 問1
chk(andes < 50, 'A: Andes < 50%'); chk(LI.AUS > LI.CHL && LI.CHL > LI.CHN && LI.CHN > LI.ARG, 'Li order AUS>CHL>CHN>ARG');
// Ｂ: 最大のオーストラリア（南半球）は2位チリの1.5倍を上回る（実際は約2倍。円は凡例の50とほぼ同じ／20よりやや大きい）
chk(AT.AUS[1] < 0 && AT.CHL[1] < 0 && LI.AUS / LI.CHL > 1.8, 'B: largest (AUS, S. hemisphere) > 1.5 x 2nd (CHL), with a wide margin');
// Ｃ: 上位3か国は別々の大陸（前半は正しい）。北半球の中国は 15.5% × 14.6万t ≒ 2.3万t で、5万t（34%以上＝2位チリの円より大きい必要）に遠く届かない
const LI_TOT = us('lithium_t_li', 'Total6', 2022);
chk(Math.round(LI_TOT / 1000) / 10 === 14.6, 'note: world Li total 14.6万t');
chk(AT.CHN[1] > 0 && LI.CHN * LI_TOT / 100 < 25000 && 50000 / LI_TOT * 100 > LI.CHL, 'C false: China (N. hemisphere) ~2.3万t, far below 5万t');
// 問3: 精錬に必要な電力量の割合（1.5万kWh/t）
const AL = Object.fromEntries(Q3.map(([s, c, n]) => [c, { al: us('aluminum_kt', n, 2021), gen: Math.round(ow(c, 2021, 'electricity_generation') * 10) }]));
const shr = (c) => (AL[c].al * 1.5 / 10) / AL[c].gen; // 千t×1.5万kWh = AL×0.15 億kWh、÷ 発電量（億kWh）
chk(shr('ISL') > 0.5 && shr('BHR') > shr('ISL') + 0.05, '① false: Iceland > 50% but Bahrain higher');
chk(AL.BHR.al / AL.ISL.al > 2 && AL.BHR.gen / AL.ISL.gen > 1.5 && shr('BHR') > shr('ISL'), '② false: premises true, conclusion false');
chk(Math.abs(AL.MOZ.gen / AL.ISL.gen - 1) < 0.05 && shr('MOZ') < 0.47, '③ true: Mozambique gen ~ Iceland, share < 50%');
chk(mixOf('MOZ')[0] > mixOf('ISL')[0] && mixOf('MOZ')[0] > mixOf('BHR')[0] && shr('MOZ') < shr('ISL') && shr('MOZ') < shr('BHR'), '④ false: highest hydro has lowest share');
// 問4 の文
const c = (n) => CU.find((r) => r[0] === n);
const chl = { m: cuMine(c('チリ')[1], 2020), r: cuRef(c('チリ')[2], 2020), sx: man(us('copper_mine_t', 'Chile|Leaching, electrowon', 2020)) };
const per = { m: cuMine(c('ペルー')[1], 2020), r: cuRef(c('ペルー')[2], 2020) };
const chn = { m: cuMine(c('中国')[1], 2020), r: cuRef(c('中国')[2], 2020), r16: cuRef(c('中国')[2], 2016) };
const cod = { m: cuMine(c('コンゴ民主共和国')[1], 2020), m16: cuMine(c('コンゴ民主共和国')[1], 2016), r: cuRef(c('コンゴ民主共和国')[2], 2020), sx: man(us('copper_mine_t', 'Congo (Kinshasa)|Leaching, electrowon', 2020)) };
const jpn = { r: cuRef('Japan|Total', 2020) };
chk(chl.r < chl.m / 2 && chl.sx > chl.r / 2, '① Chile');
chk(per.r > jpn.r / 5 && per.r < jpn.r / 4 && Math.abs(per.r / per.m - 0.15) < 0.01, '② Peru (wrong part: not below 1/5 of Japan)');
chk(cod.m / cod.m16 > 1.5 && cod.m < chn.m && cod.m / chn.m > 0.9 && cod.sx / cod.r > 0.9, '③ DRC true');
chk(chn.r - chn.r16 > 150 && chn.r / chn.m > 5, '④ China');

const P = `
<h1>第4問　鉱産資源とエネルギー資源（配点 17）</h1>
<p class="meta">解答番号 15 〜 19 ／ 目標 10分 ／ 通し演習13</p>
<p class="lead">鉱産資源とエネルギー資源の生産と貿易に関する次の問い（問1〜5）に答えよ。</p>

<section>
<p><span class="q">問1</span>　電気自動車の蓄電池や軽量の素材などに用いられる金属の需要が高まっている。次の図1中のア〜ウは、コバルト、ボーキサイト、リチウムのいずれかについて、世界の生産量に占める国・地域別の割合を示したものである。また、下の文Ａ〜Ｃは、リチウムの生産について述べたものである。リチウムに該当する図と、適当な文との組合せとして最も適当なものを、下の①〜⑨のうちから一つ選べ。${mark(15)}</p>
<p class="figtitle">図1</p>
<div class="maps">
${['ア', 'イ', 'ウ'].map((s) => circleMap(FIG1[s], { title: s })).join('\n')}
</div>
<p class="src">統計年次は2022年。生産量は、コバルトとリチウムは金属の含有量、ボーキサイトは鉱石の重量による。世界の生産量の1%以上を占める国・地域のみを示した。リチウムの世界の生産量は14.6万tで、統計が公表されていないアメリカ合衆国を含まない。USGS（アメリカ地質調査所）の資料により作成。</p>
<p>Ａ　アンデス山脈の高地に分布する塩湖の、塩分を多く含む地下水（かん水）からの生産が、世界の生産量の過半を占めている。<br>
Ｂ　最大の生産国は南半球にあって、塩湖のかん水ではなく岩石中の鉱石を採掘して生産しており、その生産量は、2位の国の生産量の1.5倍を上回っている。<br>
Ｃ　生産量の上位3か国はそれぞれ異なる大陸にあり、そのうち北半球にある国の生産量は、5万tを上回っている。</p>
${choices(['図', '文'], [['ア', 'ア', 'ア', 'イ', 'イ', 'イ', 'ウ', 'ウ', 'ウ'], ['Ａ', 'Ｂ', 'Ｃ', 'Ａ', 'Ｂ', 'Ｃ', 'Ａ', 'Ｂ', 'Ｃ']])}
</section>

<section>
<p><span class="q">問2</span>　化石燃料の生産と消費のバランスは、資源の埋蔵だけでなく、国内の需要の大きさによっても異なる。次の表1は、インドと、インドネシア、オーストラリア、カナダのいずれかであるア〜ウについて、石炭、石油、天然ガスのいずれかであるＸ〜Ｚの自給率を、2000年と2024年について示したものである。オーストラリアに該当する記号と、石炭に該当する記号との組合せとして最も適当なものを、下の①〜⑨のうちから一つ選べ。${mark(16)}</p>
<p class="figtitle">表1</p>
<p class="unit">（単位：%）</p>
<table><tr><th rowspan="2"></th>${['Ｘ', 'Ｙ', 'Ｚ'].map((s) => `<th colspan="2">${s}</th>`).join('')}</tr>
<tr>${['X', 'Y', 'Z'].map(() => '<th>2000年</th><th>2024年</th>').join('')}</tr>
${Q2.map(([s, c]) => `<tr><th>${s}</th>${['X', 'Y', 'Z'].map((k) => `<td>${ssr(c, 2000, FUEL[k])}</td><td>${ssr(c, 2024, FUEL[k])}</td>`).join('')}</tr>`).join('\n')}
</table>
<p class="src">自給率は、国内の生産量を国内の消費量で割った値（熱量に換算）。100を上回る国は生産量が消費量を上回り、100を下回る国は不足分を輸入している。在庫の増減などがあるため、生産量と消費量の差は輸出入の量と一致するとは限らない。Energy Institute, <i>Statistical Review of World Energy</i> により作成。</p>
${choices(['オーストラリア', '石炭'], [['ア', 'ア', 'ア', 'イ', 'イ', 'イ', 'ウ', 'ウ', 'ウ'], ['Ｘ', 'Ｙ', 'Ｚ', 'Ｘ', 'Ｙ', 'Ｚ', 'Ｘ', 'Ｙ', 'Ｚ']])}
</section>

<section>
<p><span class="q">問3</span>　アルミニウムは、ボーキサイトから取り出したアルミナ（酸化アルミニウム）を電気分解して精錬するため、生産に大量の電力を必要とする。そのため、原料を輸入し、豊富な電力が得られる場所で精錬が行われることがある。次の図2中のＡ〜Ｃは、ボーキサイトをほとんど産出しないがアルミニウムを生産している3か国の位置を示したものである。また、図3は、Ａ〜Ｃのいずれかであるサ〜スについて、発電量の電源別の割合を、表2は、アルミニウムの生産量と発電量を示したものである。アルミニウム1tの生産に必要な電力量を1.5万kWhとして、図2〜表2から読み取れることがらについて述べた文として最も適当なものを、下の①〜④のうちから一つ選べ。${mark(17)}</p>
<p class="figtitle">図2</p>
${fig3map()}
<p class="figtitle">図3</p>
${fig3mix()}
<p class="src">統計年次は2021年。その他には、石油、石炭、太陽光、風力を含む。Ember、Energy Institute の資料により作成。</p>
<p class="figtitle">表2</p>
${tbl(['', 'アルミニウムの生産量<br>（千t）', '発電量<br>（億kWh）'], Q3.map(([s, c, n]) => [s, us('aluminum_kt', n, 2021).toLocaleString('en-US'), Math.round(ow(c, 2021, 'electricity_generation') * 10)]))}
<p class="src">統計年次は2021年。アルミニウムは地金（一次）の生産量。USGS（アメリカ地質調査所）の資料などにより作成。</p>
<ol class="opts">
<li>①　Ａの国では、アルミニウムの生産に必要な電力量が発電量の半分を上回る計算になり、その割合は3か国の中で最も高い。</li>
<li>②　Ｂの国は、アルミニウムの生産量がＡの国の2倍を上回るが、発電量もＡの国の1.5倍以上あるため、アルミニウムの生産に必要な電力量が発電量に占める割合はＡの国より低い。</li>
<li>③　Ｃの国は、発電量がＡの国とほぼ同じであるが、アルミニウムの生産に必要な電力量は発電量の半分に満たない計算になる。</li>
<li>④　3か国のうち、発電量に占める水力の割合が最も高い国は、アルミニウムの生産に必要な電力量が発電量に占める割合も最も高い。</li>
</ol>
</section>

<section>
<p><span class="q">問4</span>　銅は、鉱山で採掘された鉱石から銅の含有率を高めた精鉱がつくられ、それを製錬・精錬して純度の高い銅（精錬銅）にする。次の図4は、いくつかの国について、銅の鉱山生産量と精錬生産量を、2016年と2020年について示したものであり、表3は、2020年の鉱山生産量のうち浸出・電解採取による生産量を示したものである。図4と表3から読み取れることがらについて述べた下の文章中の下線部①〜④のうちから、<b>適当でないもの</b>を一つ選べ。${mark(18)}</p>
<p class="figtitle">図4</p>
${fig4()}
<p class="src">生産量は銅の含有量。精錬生産量には、くず銅（スクラップ）から再生したものを含む。－は統計に計上されていないことを示す。USGS（アメリカ地質調査所）の資料により作成。</p>
<p class="figtitle">表3</p>
${tbl(['', ...SXEW.map(([n]) => n)], [['浸出・電解採取による<br>生産量（万t）', ...SXEW.map(([, k]) => man(us('copper_mine_t', k, 2020)).toFixed(1))]])}
<p class="src">浸出・電解採取は、鉱山で鉱石を硫酸などの溶液に溶かし、電気分解によって精錬銅を直接つくる方法。その量は、鉱山生産量と精錬生産量の両方に含まれる。統計年次は2020年。USGS（アメリカ地質調査所）の資料により作成。</p>
<div class="memo">チリは、銅の鉱山生産量が世界で最も多い。①<u>精錬生産量は鉱山生産量の半分に満たないが、その精錬生産量の半分以上は、鉱山での浸出・電解採取によるものである</u>。ペルーは、②<u>鉱山生産量が多いものの、精錬生産量は鉱山生産量の約15%にとどまり、鉱山生産のない日本の精錬生産量の5分の1にも満たない</u>。コンゴ民主共和国は、③<u>鉱山生産量が2016年から2020年にかけて5割以上増加して中国の9割を上回り、精錬生産量の大部分は鉱山での浸出・電解採取によるものである</u>。中国は、④<u>精錬生産量が2016年から2020年にかけて150万t以上増加し、2020年には鉱山生産量の5倍を上回った</u>。</div>
</section>

<section>
<p><span class="q">問5</span>　資源の輸出に依存する国では、資源の生産から得られる収入が経済の中で大きな割合を占める。次の図5は、いくつかの国について、商品輸出額の品目別の割合を2003年と2023年について示したものであり、表4は、それらの国の資源レントのGDPに対する割合を、資源の種類別に示したものである。図5と表4中の①〜④は、カザフスタン、パプアニューギニア、ボリビア、モンゴルのいずれかである。パプアニューギニアに該当するものを、①〜④のうちから一つ選べ。${mark(19)}</p>
<p class="figtitle">図5</p>
${fig5()}
<p class="src">燃料には、原油、石油製品、天然ガス、石炭、電力などを含む。鉱石・金属には、金属の鉱石と、銅などの非鉄金属を含む。その他には、品目が分類されないもの（金の地金など）を含む。World Bank資料により作成。</p>
<p class="figtitle">表4</p>
<p class="unit">（単位：%）</p>
${tbl(['', ...RENT.map(([n]) => n)], Q5.map(([s, c]) => [s, ...RENT.map(([, k]) => wb(c, k, 2021).toFixed(1))]))}
<p class="src">統計年次は2021年。資源レントは、資源の生産額から生産にかかる費用を差し引いた額。鉱物には、銅、金、鉄鉱石、ボーキサイトなどを含む。World Bank資料により作成。</p>
</section>
<p class="src" style="margin-top:32px">統計の出典：USGS, Minerals Yearbook（2020〜2022年版）、Energy Institute, Statistical Review of World Energy 2025 と Ember（Our World in Data のデータ集による）、World Bank, World Development Indicators（2026年12月取得）。地図：Natural Earth（world-atlas）。</p>`;

const html = `<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>通し演習13 第4問 鉱産資源とエネルギー資源</title>
${style}
<style>u{text-decoration:none;border-bottom:1.5px solid #000}
.maps svg{margin:6px auto}
.unit{text-align:right;font-size:12px;margin:0 auto;max-width:600px}
</style>
</head><body><main>${P}</main></body></html>`;
writeFileSync(outDir + 'index.html', html);
console.log('wrote', (html.length / 1024).toFixed(0), 'KB');
console.log({ LI, BX, CO, andes, chl, per, chn, cod, jpn, AL, shr: Object.fromEntries(Object.keys(AL).map((c) => [c, shr(c)])) });
for (const [s, cc] of Q2) console.log(s, cc, ['X', 'Y', 'Z'].map((k) => FUEL[k] + ' ' + ssr(cc, 2000, FUEL[k]) + '→' + ssr(cc, 2024, FUEL[k])).join(' | '));
for (const [s, cc] of Q3) console.log(s, cc, mixOf(cc).map((v) => v.toFixed(1)));
