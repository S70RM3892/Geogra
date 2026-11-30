// 通し演習10 第4問 食料の生産と貿易（穀物・水産・畜産） — World Bank API のデータで作成
// データ: tools/data/m10_q4_agrifood.json（World Bank WDI、2026-11-30取得）
import { writeFileSync, readFileSync, mkdirSync } from 'node:fs';
import { map } from './figs.mjs';
const here = new URL('.', import.meta.url).pathname;
const style = readFileSync(here + 'page_style.html', 'utf-8');
const outDir = new URL('../practice/m10_q4_agrifood/', import.meta.url).pathname;
mkdirSync(outDir, { recursive: true });
const DATA = JSON.parse(readFileSync(here + 'data/m10_q4_agrifood.json', 'utf-8'));
const nums = ['①', '②', '③', '④', '⑤', '⑥'];
const FONT = `font-family="'Hiragino Mincho ProN','Yu Mincho','IPAMincho',serif"`;
const choices = (head, rows) => {
  let t = `<table class="ch"><tr><th></th>${rows[0].map((_, i) => `<th>${nums[i]}</th>`).join('')}</tr>`;
  head.forEach((h, r) => { t += `<tr><th>${h}</th>${rows[r].map((c) => `<td>${c}</td>`).join('')}</tr>`; });
  return t + '</table>';
};
const perm3 = (a, b, c) => [[a, a, b, b, c, c], [b, c, a, c, a, b], [c, b, c, a, b, a]];
const two3 = (h1, a, h2, b) => choices([h1, h2], [[a[0], a[0], a[0], a[1], a[1], a[1]], [b[0], b[1], b[2], b[0], b[1], b[2]]]);
const mark = (n) => `<span class="mark">${n}</span>`;
const g = (q, c, k, y) => { const x = DATA[q]?.[c]?.[k]?.[String(y)]; if (x == null) throw new Error(`missing ${q} ${c} ${k} ${y}`); return x; };
const tbl = (head, rows) => `<table><tr>${head.map((h) => `<th>${h}</th>`).join('')}</tr>${rows.map((r) => `<tr>${r.map((c, i) => (i === 0 ? `<th>${c}</th>` : `<td>${c}</td>`)).join('')}</tr>`).join('')}</table>`;
const fmt = (n) => Math.round(n).toLocaleString('en-US');
const svgOpen = (w, h) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}"><rect width="${w}" height="${h}" fill="#fff"/>`;
const txt = (x, y, s, { size = 11, anchor = 'middle', bold = false, fill = '#000' } = {}) =>
  `<text x="${x}" y="${y}" font-size="${size}" text-anchor="${anchor}" ${FONT}${bold ? ' font-weight="bold"' : ''} fill="${fill}">${s}</text>`;
const lbl = (x, y, s, size = 15) => {
  const w = s.length * size * 0.95 + 6, hh = size + 4;
  return `<rect x="${x - w / 2}" y="${y - hh + 4}" width="${w}" height="${hh}" fill="#fff" opacity="0.9"/>` + txt(x, y, s, { size, bold: true });
};

// 食料の値（億ドル）= 輸出（輸入）総額 × 食料の割合
const foodX = (q, c, y) => (g(q, c, 'TX.VAL.MRCH.CD.WT', y) * g(q, c, 'TX.VAL.FOOD.ZS.UN', y)) / 100 / 1e8;
const foodM = (q, c, y) => (g(q, c, 'TM.VAL.MRCH.CD.WT', y) * g(q, c, 'TM.VAL.FOOD.ZS.UN', y)) / 100 / 1e8;

// ---------- 問1: 地図＋両対数の矢印図（穀物の収穫面積×単位面積当たり収量） ----------
// A=ブラジル, B=カナダ, C=オーストラリア
const fig1 = map({
  width: 640, height: 330, rotate: [-10, 0], detail: 110,
  shaded: [
    { id: '076', fill: '#666', label: 'A', at: [-52, -8] },
    { id: '124', fill: '#666', label: 'B', at: [-105, 58] },
    { id: '036', fill: '#666', label: 'C', at: [134, -25] },
  ],
});
const avg3 = (c, k, y0) => (g('q1', c, k, y0) + g('q1', c, k, y0 + 1) + g('q1', c, k, y0 + 2)) / 3;
const cer = (c, y0) => { const a = avg3(c, 'AG.LND.CREL.HA', y0) / 1e6, p = avg3(c, 'AG.PRD.CREL.MT', y0) / 1e6; return { a, y: p / a, p }; };
// 図2の記号: ア=オーストラリア, イ=カナダ, ウ=ブラジル
const q1series = [['ア', 'AUS'], ['イ', 'CAN'], ['ウ', 'BRA']];
const Q1 = Object.fromEntries(q1series.map(([s, c]) => [c, { s, p0: cer(c, 2000), p1: cer(c, 2020) }]));
function arrowFig() {
  const width = 540, height = 420, L = 60, R = 20, T = 20, B = 46;
  const w = width - L - R, h = height - T - B;
  const X0 = 10, X1 = 40, Y0 = 1, Y1 = 8;
  const lx = (v) => L + (Math.log(v / X0) / Math.log(X1 / X0)) * w;
  const ly = (v) => T + h - (Math.log(v / Y0) / Math.log(Y1 / Y0)) * h;
  let o = svgOpen(width, height);
  o += `<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#000"/></marker>`;
  o += `<clipPath id="pa"><rect x="${L}" y="${T}" width="${w}" height="${h}"/></clipPath></defs>`;
  for (const v of [10, 15, 20, 25, 30, 40]) o += `<line x1="${lx(v)}" y1="${T}" x2="${lx(v)}" y2="${T + h}" stroke="#ddd"/>` + txt(lx(v), T + h + 16, v);
  for (const v of [1, 1.5, 2, 3, 4, 5, 6, 8]) o += `<line x1="${L}" y1="${ly(v)}" x2="${L + w}" y2="${ly(v)}" stroke="#ddd"/>` + txt(L - 6, ly(v) + 4, v, { anchor: 'end' });
  // 生産量が等しい線（破線）: 収量 = P / 面積
  o += `<g clip-path="url(#pa)">`;
  const isoP = [20, 30, 50, 70, 100, 150];
  for (const P of isoP) o += `<line x1="${lx(X0)}" y1="${ly(P / X0)}" x2="${lx(X1)}" y2="${ly(P / X1)}" stroke="#777" stroke-dasharray="5 4"/>`;
  o += `</g>`;
  for (const P of isoP) {
    // 破線の右端（面積40）か上端（収量8）にラベル
    if (P / X1 >= Y0 && P / X1 <= Y1 && P / X0 > Y1) { const a = P / Y1; o += txt(lx(a) + 3, ly(Y1) + 12, `${P}`, { size: 10, anchor: 'start', fill: '#444' }); }
    else if (P / X1 >= Y0) o += txt(lx(X1) - 3, ly(P / X1) - 4, `${P}`, { size: 10, anchor: 'end', fill: '#444' });
    else o += txt(lx(P) - 3, ly(Y0) - 5, `${P}`, { size: 10, anchor: 'end', fill: '#444' });
  }
  o += `<rect x="${L}" y="${T}" width="${w}" height="${h}" fill="none" stroke="#000"/>`;
  for (const [s, c] of q1series) {
    const { p0, p1 } = Q1[c];
    o += `<circle cx="${lx(p0.a)}" cy="${ly(p0.y)}" r="2.8" fill="#000"/>`;
    o += `<line x1="${lx(p0.a)}" y1="${ly(p0.y)}" x2="${lx(p1.a)}" y2="${ly(p1.y)}" stroke="#000" stroke-width="2" marker-end="url(#ah)"/>`;
  }
  // 記号の位置（矢印の終点付近）
  const pos = { AUS: [16, 14], CAN: [-16, -6], BRA: [16, -6] };
  for (const [s, c] of q1series) {
    const { p1 } = Q1[c];
    const [dx, dy] = pos[c];
    o += lbl(lx(p1.a) + dx, ly(p1.y) + dy, s);
  }
  o += txt(L + w / 2, T + h + 36, '収穫面積（百万ha）', { size: 12 });
  o += `<text x="16" y="${T + h / 2}" font-size="12" text-anchor="middle" ${FONT} transform="rotate(-90 16 ${T + h / 2})">単位面積当たり収量（t/ha）</text>`;
  return o + '</svg>';
}

// ---------- 問2: 漁獲量と養殖業生産量（Ｐ・Ｑ・Ｒ） ----------
// P=ノルウェー, Q=チリ, R=フィリピン。実線=漁獲量, 破線=養殖業生産量（凡例は明示）
const q2panels = [['Ｐ', 'NOR'], ['Ｑ', 'CHL'], ['Ｒ', 'PHL']];
const yrs2 = Array.from({ length: 23 }, (_, i) => 2000 + i);
function fishPanel(title, c) {
  const width = 250, height = 200, L = 30, R = 8, T = 26, B = 30;
  const w = width - L - R, h = height - T - B, yMax = 6;
  const x = (yy) => L + ((yy - 2000) / 22) * w, y = (v) => T + h - (v / yMax) * h;
  let o = svgOpen(width, height);
  o += txt(width / 2, 17, title, { size: 14, bold: true });
  for (let v = 0; v <= yMax; v += 1) o += `<line x1="${L}" y1="${y(v)}" x2="${L + w}" y2="${y(v)}" stroke="${v ? '#ddd' : '#000'}"/>` + txt(L - 5, y(v) + 4, v, { size: 10, anchor: 'end' });
  for (const yy of [2000, 2010, 2020]) o += `<line x1="${x(yy)}" y1="${T + h}" x2="${x(yy)}" y2="${T + h + 4}" stroke="#000"/>` + txt(x(yy), T + h + 16, yy, { size: 10 });
  const line = (k, dash, sw) => `<polyline fill="none" stroke="#000" stroke-width="${sw}" ${dash ? `stroke-dasharray="${dash}"` : ''} points="${yrs2.map((yy) => `${x(yy).toFixed(1)},${y(g('q2', c, k, yy) / 1e6).toFixed(1)}`).join(' ')}"/>`;
  o += line('ER.FSH.CAPT.MT', '', 2.2); // 漁獲量（実線）
  o += line('ER.FSH.AQUA.MT', '6 3', 1.6); // 養殖業生産量（破線）
  o += `<rect x="${L}" y="${T}" width="${w}" height="${h}" fill="none" stroke="#000"/>`;
  o += txt(L - 4, T - 6, '(百万t)', { size: 9, anchor: 'start' });
  return o + '</svg>';
}
const legend2 = `${svgOpen(360, 26)}<line x1="20" y1="13" x2="60" y2="13" stroke="#000" stroke-width="2.2"/>${txt(68, 17, '漁獲量', { size: 12, anchor: 'start' })}<line x1="170" y1="13" x2="210" y2="13" stroke="#000" stroke-width="1.6" stroke-dasharray="6 3"/>${txt(218, 17, '養殖業生産量', { size: 12, anchor: 'start' })}</svg>`;
const q2share = (c, y) => g('q2s', c, 'TX.VAL.FOOD.ZS.UN', y).toFixed(1);

// ---------- 問3: 食料輸出額の推移と食料輸入額（ア〜ウ） ----------
// ア=ドイツ, イ=オランダ, ウ=フランス
const q3series = [['ア', 'DEU', ''], ['イ', 'NLD', '8 4'], ['ウ', 'FRA', '2 3']];
const yrs3 = Array.from({ length: 23 }, (_, i) => 2000 + i);
function exportFig() {
  const width = 520, height = 300, L = 56, R = 20, T = 20, B = 36, yMax = 1400;
  const w = width - L - R, h = height - T - B;
  const x = (yy) => L + ((yy - 2000) / 22) * w, y = (v) => T + h - (v / yMax) * h;
  let o = svgOpen(width, height);
  for (let v = 0; v <= yMax; v += 200) o += `<line x1="${L}" y1="${y(v)}" x2="${L + w}" y2="${y(v)}" stroke="${v ? '#ddd' : '#000'}"/>` + txt(L - 5, y(v) + 4, fmt(v), { size: 10, anchor: 'end' });
  for (const yy of [2000, 2005, 2010, 2015, 2020, 2022]) o += `<line x1="${x(yy)}" y1="${T + h}" x2="${x(yy)}" y2="${T + h + 4}" stroke="#000"/>` + txt(x(yy), T + h + 16, yy, { size: 10 });
  for (const [, c, dash] of q3series) o += `<polyline fill="none" stroke="#000" stroke-width="${dash === '2 3' ? 2.2 : 1.8}" ${dash ? `stroke-dasharray="${dash}"` : ''} points="${yrs3.map((yy) => `${x(yy).toFixed(1)},${y(foodX('q3', c, yy)).toFixed(1)}`).join(' ')}"/>`;
  // ラベルは2010年付近
  const lp = { DEU: [2004, -85], NLD: [2012, 95], FRA: [2019, -95] };
  for (const [s, c] of q3series) {
    const [yy, dv] = lp[c];
    o += lbl(x(yy), y(foodX('q3', c, Math.round(yy)) + dv) + 5, s);
  }
  o += `<rect x="${L}" y="${T}" width="${w}" height="${h}" fill="none" stroke="#000"/>`;
  o += txt(L - 4, T - 6, '(億ドル)', { size: 10, anchor: 'start' });
  return o + '</svg>';
}

// ---------- 問5: 輸出総額に占める食料の割合の推移（Ｊ・Ｋ） ----------
// J=アルゼンチン, K=ウクライナ
const q5series = [['Ｊ', 'ARG', ''], ['Ｋ', 'UKR', '6 3']];
const yrs5 = Array.from({ length: 17 }, (_, i) => 2005 + i);
const sh5 = (c, y) => g('q5', c, 'TX.VAL.FOOD.ZS.UN', y);
const tot5 = (c, y) => Math.round(g('q5', c, 'TX.VAL.MRCH.CD.WT', y) / 1e8);
function shareFig() {
  const width = 520, height = 290, L = 46, R = 20, T = 22, B = 36, yMax = 70;
  const w = width - L - R, h = height - T - B;
  const x = (yy) => L + ((yy - 2005) / 16) * w, y = (v) => T + h - (v / yMax) * h;
  let o = svgOpen(width, height);
  for (let v = 0; v <= yMax; v += 10) o += `<line x1="${L}" y1="${y(v)}" x2="${L + w}" y2="${y(v)}" stroke="${v ? '#ddd' : '#000'}"/>` + txt(L - 5, y(v) + 4, v, { size: 10, anchor: 'end' });
  for (const yy of [2005, 2009, 2013, 2017, 2021]) o += `<line x1="${x(yy)}" y1="${T + h}" x2="${x(yy)}" y2="${T + h + 4}" stroke="#000"/>` + txt(x(yy), T + h + 16, yy, { size: 10 });
  for (const yy of yrs5) o += `<line x1="${x(yy)}" y1="${T + h}" x2="${x(yy)}" y2="${T + h + 2}" stroke="#000"/>`;
  for (const [, c, dash] of q5series) {
    o += `<polyline fill="none" stroke="#000" stroke-width="2" ${dash ? `stroke-dasharray="${dash}"` : ''} points="${yrs5.map((yy) => `${x(yy).toFixed(1)},${y(sh5(c, yy)).toFixed(1)}`).join(' ')}"/>`;
    for (const yy of yrs5) o += `<circle cx="${x(yy).toFixed(1)}" cy="${y(sh5(c, yy)).toFixed(1)}" r="2.4" fill="${dash ? '#fff' : '#000'}" stroke="#000"/>`;
    // 2013年と2021年は数値を添える
    for (const yy of [2013, 2021]) { const v = sh5(c, yy); const up = c === 'ARG' && yy === 2013; o += txt(x(yy) + (yy === 2021 ? -5 : 0), y(v) + (up ? -8 : 16), v.toFixed(1), { size: 10, anchor: yy === 2021 ? 'end' : 'middle' }); }
  }
  const lp = { ARG: [2007, 7], UKR: [2007, -9] };
  for (const [s, c] of q5series) { const [yy, dv] = lp[c]; o += lbl(x(yy), y(sh5(c, yy) + dv) + 6, s); }
  o += `<rect x="${L}" y="${T}" width="${w}" height="${h}" fill="none" stroke="#000"/>`;
  o += txt(L - 4, T - 8, '(%)', { size: 10, anchor: 'start' });
  return o + '</svg>';
}

// ---------- 表の値 ----------
const imp = (c, y) => Math.round(g('q4', c, 'TM.VAL.MRCH.CD.WT', y) / 1e8);
const ish = (c, y) => g('q4', c, 'TM.VAL.FOOD.ZS.UN', y).toFixed(1);
const NOTE_FOOD = '食料は、食料品・動物（生きているもの）、飲料・たばこ、動植物性油脂、油用種子（大豆など）の合計。';

const P = `
<h1>第4問　食料の生産と貿易（配点 17）</h1>
<p class="meta">解答番号 15 〜 19 ／ 目標 10分 ／ 通し演習10</p>
<p class="lead">ハルカさんは、穀物・水産物・畜産物などの食料が、世界のどこでどのように生産され、どのように貿易されているのかについて探究した。この探究に関する次の問い（問1〜5）に答えよ。</p>

<section>
<p><span class="q">問1</span>　ハルカさんは、穀物の生産がどのように増えてきたのかを調べた。次の図1中のA〜Cはいくつかの国を示したものである。また、図2中のア〜ウは、A〜Cのいずれかの国について、穀物の収穫面積と単位面積当たり収量の変化を示したものである。A〜Cとア〜ウとの正しい組合せを、後の①〜⑥のうちから一つ選べ。${mark(15)}</p>
<p class="figtitle">図1</p>${fig1}
<p class="figtitle">図2</p>
${arrowFig()}
<p class="src">両軸とも対数目盛り。破線は生産量が等しい点を結んだ線で、数値は生産量（百万t）。<br>矢印の始点は2000〜02年の平均値、終点は2020〜22年の平均値。穀物は小麦、米（もみ）、とうもろこし、大麦、えん麦、ソルガムなどで、大豆・なたねなどの油用作物と豆類は含まない。<br>World Bank資料（FAOの統計）により作成。</p>
${choices(['Ａ', 'Ｂ', 'Ｃ'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問2</span>　ハルカさんは、水産物の生産について調べた。次の図3は、いくつかの国について、漁獲量と養殖業生産量の推移を示したものである。また、後の表1は、それらの国の輸出総額に占める食料の割合を示したものであり、Ｐ〜Ｒは、チリ、ノルウェー、フィリピンのいずれかである。国名とＰ〜Ｒとの正しい組合せを、後の①〜⑥のうちから一つ選べ。${mark(16)}</p>
<p class="figtitle">図3</p>
<div class="row">${q2panels.map(([t, c]) => fishPanel(t, c)).join('')}</div>
${legend2}
<p class="src">養殖業生産量には海藻類を含む。World Bank資料（FAOの統計）により作成。</p>
<p class="figtitle">表1　輸出総額に占める食料の割合（%）</p>
${tbl(['', 'Ｐ', 'Ｑ', 'Ｒ'], [2021, 2022].map((y) => [`${y}年`, ...q2panels.map(([, c]) => q2share(c, y))]))}
<p class="src">${NOTE_FOOD}<br>水産物は食料に含まれる。World Bank資料により作成。</p>
${choices(['チリ', 'ノルウェー', 'フィリピン'], [['Ｐ', 'Ｐ', 'Ｑ', 'Ｑ', 'Ｒ', 'Ｒ'], ['Ｑ', 'Ｒ', 'Ｐ', 'Ｒ', 'Ｐ', 'Ｑ'], ['Ｒ', 'Ｑ', 'Ｒ', 'Ｐ', 'Ｑ', 'Ｐ']])}
</section>

<section>
<p><span class="q">問3</span>　ハルカさんは、食料の輸出入が多い国について調べた。次の図4は、いくつかの国における食料の輸出額の推移を、表2は、それらの国の食料の輸入額を示したものであり、ア〜ウは、オランダ、ドイツ、フランスのいずれかである。国名とア〜ウとの正しい組合せを、後の①〜⑥のうちから一つ選べ。${mark(17)}</p>
<p class="figtitle">図4　食料の輸出額</p>
${exportFig()}
<p class="figtitle">表2　食料の輸入額（億ドル）</p>
${tbl(['', '2000年', '2022年'], q3series.map(([s, c]) => [s, fmt(foodM('q3', c, 2000)), fmt(foodM('q3', c, 2022))]))}
<p class="src">${NOTE_FOOD}<br>輸出額・輸入額には、EU加盟国どうしの貿易を含む。World Bank資料により作成。</p>
${choices(['ドイツ', 'フランス', 'オランダ'], [['ア', 'ア', 'イ', 'イ', 'ウ', 'ウ'], ['イ', 'ウ', 'ア', 'ウ', 'ア', 'イ'], ['ウ', 'イ', 'ウ', 'ア', 'イ', 'ア']])}
</section>

<section>
<p><span class="q">問4</span>　ハルカさんは、食料の輸入がどのように変化したのかを調べ、次の表3を作成した。表3を見ながらハルカさんと先生が話した会話文中の下線部①〜④のうちから、<b>適当でないもの</b>を一つ選べ。${mark(18)}</p>
<p class="figtitle">表3</p>
<table><tr><th rowspan="2"></th><th colspan="2">輸入総額（億ドル）</th><th colspan="2">輸入総額に占める食料の割合（%）</th></tr>
<tr><th>2000年</th><th>2022年</th><th>2000年</th><th>2022年</th></tr>
${[['日本', 'JPN'], ['中国', 'CHN'], ['アメリカ合衆国', 'USA']].map(([n, c]) => `<tr><th>${n}</th><td>${fmt(imp(c, 2000))}</td><td>${fmt(imp(c, 2022))}</td><td>${ish(c, 2000)}</td><td>${ish(c, 2022)}</td></tr>`).join('')}
</table>
<p class="src">中国の数値には台湾、ホンコン、マカオを含まない。${NOTE_FOOD}<br>World Bank資料により作成。</p>
<div class="memo">
<b>ハルカ</b>：日本は、輸入総額に占める食料の割合が2000年より低くなっています。<br>
<b>先生</b>：表3の値から食料の輸入額を計算すると、①<u>日本の食料の輸入額は、2000年から2022年にかけて1.8倍以上になった</u>ことが分かりますね。<br>
<b>ハルカ</b>：中国の変化はもっと大きいです。②<u>中国の食料の輸入額は20倍以上に増えましたが、この増加は、輸入総額に占める食料の割合が上昇したことよりも、輸入総額の伸びによるところが大きい</u>といえます。<br>
<b>先生</b>：割合の変化の幅も比べてみましょう。③<u>輸入総額に占める食料の割合は、中国での上昇幅の方が、日本での低下幅よりも大きい</u>ですね。<br>
<b>ハルカ</b>：アメリカ合衆国は食料の輸出が多い国ですが、④<u>2000年には食料の輸入額が日本とほぼ同じで、2022年には日本の2.5倍以上になっています</u>。
</div>
</section>

<section>
<p><span class="q">問5</span>　ハルカさんは、穀物の主要な輸出国の貿易が、どのように変化してきたのかを調べた。次の図5は、アルゼンチンとウクライナについて、輸出総額に占める食料の割合の推移を示したものであり、ＪとＫはいずれかの国である。また、後の表4は、両国の輸出総額を示したものである。後の文章は、ハルカさんが図5と表4から読み取ったことをまとめたものである。ウクライナに該当する記号と、文章中の空欄サに当てはまる語句との組合せとして最も適当なものを、後の①〜⑥のうちから一つ選べ。${mark(19)}</p>
<p class="figtitle">図5　輸出総額に占める食料の割合</p>
${shareFig()}
<p class="src">2013年と2021年は数値を示した。${NOTE_FOOD}<br>World Bank資料により作成。</p>
<p class="figtitle">表4　輸出総額（億ドル）</p>
${tbl(['', '2013年', '2021年'], q5series.map(([s, c]) => [s, fmt(tot5(c, 2013)), fmt(tot5(c, 2021))]))}
<p class="src">World Bank資料により作成。</p>
<div class="memo">2013年と2021年を比べると、ウクライナの食料以外の品目の輸出額は（　サ　）。</div>
<p>サ　ｆ　60億ドル以上減少した　　　ｇ　10億ドル程度増加した　　　ｈ　100億ドル以上増加した</p>
${two3('ウクライナ', ['Ｊ', 'Ｋ'], 'サ', ['ｆ', 'ｇ', 'ｈ'])}
</section>
<p class="src" style="margin-top:32px">統計の出典：World Bank, World Development Indicators（2026年11月取得。穀物・水産はFAO、貿易はWTO・国連の統計にもとづく）。地図：Natural Earth（world-atlas）。</p>`;

const html = `<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>通し演習10 第4問 食料の生産と貿易</title>
${style}
<style>u{text-decoration:none;border-bottom:1.5px solid #000}</style>
</head><body><main>${P}</main></body></html>`;
writeFileSync(outDir + 'index.html', html);
console.log('wrote', (html.length / 1024).toFixed(0), 'KB');
// 確認用の値を出力
for (const c of ['AUS', 'CAN', 'BRA']) { const { p0, p1 } = Q1[c]; console.log('Q1', c, p0.a.toFixed(2), p0.y.toFixed(2), p0.p.toFixed(1), '->', p1.a.toFixed(2), p1.y.toFixed(2), p1.p.toFixed(1)); }
for (const c of ['NOR', 'CHL', 'PHL']) console.log('Q2', c, [2000, 2005, 2010, 2022].map((y) => (g('q2', c, 'ER.FSH.CAPT.MT', y) / 1e6).toFixed(2) + '/' + (g('q2', c, 'ER.FSH.AQUA.MT', y) / 1e6).toFixed(2)).join(' '), q2share(c, 2021), q2share(c, 2022));
for (const c of ['DEU', 'NLD', 'FRA']) console.log('Q3', c, 'X', foodX('q3', c, 2000).toFixed(0), foodX('q3', c, 2022).toFixed(0), 'M', foodM('q3', c, 2000).toFixed(0), foodM('q3', c, 2022).toFixed(0));
for (const c of ['JPN', 'CHN', 'USA']) console.log('Q4', c, imp(c, 2000), imp(c, 2022), ish(c, 2000), ish(c, 2022), (imp(c, 2000) * ish(c, 2000) / 100).toFixed(1), (imp(c, 2022) * ish(c, 2022) / 100).toFixed(1));
for (const c of ['UKR', 'ARG']) console.log('Q5', c, [2013, 2021].map((y) => `${y}: total ${tot5(c, y)} share ${sh5(c, y).toFixed(1)} food ${(tot5(c, y) * sh5(c, y) / 100).toFixed(0)} nonfood ${(tot5(c, y) * (100 - sh5(c, y)) / 100).toFixed(0)}`).join(' | '));
