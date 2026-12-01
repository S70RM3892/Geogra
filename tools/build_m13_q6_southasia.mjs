// 通し演習13 第6問 南アジアの地誌
// データ:
//   tools/data/m13_q6_southasia_wb.json    World Bank WDI（tools/build_m13_q6_southasia_data.py が取得）
//   tools/data/m13_q6_southasia_ghcn.json  NOAA GHCN-Daily の月降水量 1931〜1960年平均（tools/build_m13_q6_southasia_ghcn.py）
//   tools/data/m13_q6_southasia_dem.json   AWS Terrain Tiles の東経91.75度の地形断面（tools/build_m13_q6_southasia_dem.py）
//   tools/data/m13_q6_southasia_census.json 各国の国勢調査の宗教別人口（ウェブ検索で照合）
import { writeFileSync, readFileSync, mkdirSync } from 'node:fs';
import { map } from './figs.mjs';
const here = new URL('.', import.meta.url).pathname;
const style = readFileSync(here + 'page_style.html', 'utf-8');
const outDir = new URL('../practice/m13_q6_southasia/', import.meta.url).pathname;
mkdirSync(outDir, { recursive: true });
const WB = JSON.parse(readFileSync(here + 'data/m13_q6_southasia_wb.json', 'utf-8')).data;
const GH = JSON.parse(readFileSync(here + 'data/m13_q6_southasia_ghcn.json', 'utf-8')).stations;
const DEM = JSON.parse(readFileSync(here + 'data/m13_q6_southasia_dem.json', 'utf-8'));
const CEN = JSON.parse(readFileSync(here + 'data/m13_q6_southasia_census.json', 'utf-8'));

const nums = ['①', '②', '③', '④', '⑤', '⑥'];
const FONT = `font-family="'Hiragino Mincho ProN','Yu Mincho','IPAMincho',serif"`;
const choices = (head, rows) => {
  let t = `<table class="ch"><tr><th></th>${rows[0].map((_, i) => `<th>${nums[i]}</th>`).join('')}</tr>`;
  head.forEach((h, r) => { t += `<tr><th>${h}</th>${rows[r].map((c) => `<td>${c}</td>`).join('')}</tr>`; });
  return t + '</table>';
};
const perm3 = (a, b, c) => [[a, a, b, b, c, c], [b, c, a, c, a, b], [c, b, c, a, b, a]];
const two2 = (h1, a, h2, b) => choices([h1, h2], [[a[0], a[0], a[1], a[1]], [b[0], b[1], b[0], b[1]]]);
const two3 = (h1, a, h2, b) => choices([h1, h2], [[a[0], a[0], a[0], a[1], a[1], a[1]], [b[0], b[1], b[2], b[0], b[1], b[2]]]);
const mark = (n) => `<span class="mark">${n}</span>`;
const g = (c, k, y) => { const x = WB[c]?.[k]?.[String(y)]; if (x == null) throw new Error(`missing ${c} ${k} ${y}`); return x; };
const f1 = (x) => x.toFixed(1);
const comma = (x) => Math.round(x).toLocaleString('en-US');
const tbl = (head, rows) => `<table><tr>${head.map((h) => `<th>${h}</th>`).join('')}</tr>${rows.map((r) => `<tr>${r.map((c, i) => (i === 0 ? `<th>${c}</th>` : `<td>${c}</td>`)).join('')}</tr>`).join('')}</table>`;
const svgOpen = (w, h) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}"><rect width="${w}" height="${h}" fill="#fff"/>`;
const txt = (x, y, s, { size = 11, anchor = 'middle', bold = false, fill = '#000' } = {}) =>
  `<text x="${x}" y="${y}" font-size="${size}" text-anchor="${anchor}" ${FONT}${bold ? ' font-weight="bold"' : ''} fill="${fill}">${s}</text>`;
const lbl = (x, y, s, size = 15) => {
  const w = s.length * size * 0.95 + 6, hh = size + 4;
  return `<rect x="${x - w / 2}" y="${y - hh + 4}" width="${w}" height="${hh}" fill="#fff" opacity="0.9"/>` + txt(x, y, s, { size, bold: true });
};

// ---------- 問1: 東経91.75度に沿った断面と地形性の降水 ----------
// P=チェラプンジ（台地南縁の急崖の上。表1に参考として示す）, Q=シロン（台地上）, R=グワハティ（台地の北のブラマプトラ川の谷）,
// S=アタリカット（川の北岸、ヒマラヤ山脈の山麓の手前）
// T=ビクラムプル（台地の南の急崖のふもとの平野。線X-Yの東約50km。表1に参考として示す。r3で追加）
// 表1: ア=グワハティ, イ=アタリカット, ウ=シロン → 正解 ⑤（Q=ウ, R=ア, S=イ）
// 年降水量は100mm単位に丸める（シロン 2,411→2,400、アタリカット 2,390→2,400）。決め手は3〜5月の割合（台地の上のP 21.4%と、急崖のふもとの平野のT 29.6%のどちらの型か）と、断面上の位置（台地の風下か、山麓か）。
// Tは「山地の手前の平野で、湿った風が斜面を上昇して降水が多くても、3〜5月の割合は高い」ことを資料で示し、③（S=ウ）の理屈を資料で退ける。
// U=オランガジュリ（r4で追加。ヒマラヤ山脈が立ち上がる山麓、標高186m、Sの北東約15km。表1に参考として示す）。
// 「Sはヒマラヤ山脈の手前で風が再び上昇するので6〜9月に偏り、3〜5月の割合が低い」という③の理屈を、Sより山地に近いUでも3〜5月の割合が26.7%と高いことで、資料の中で退ける。
const ST1 = { P: 'チェラプンジ', Q: 'シロン', R: 'グワハティ', S: 'アタリカット', T: 'ビクラムプル', U: 'オランガジュリ' };
const fig1 = map({
  width: 520, height: 600, extent: [[88.6, 21.7], [94.9, 29.3]], rotate: [-91.75, 0], detail: 10,
  lines: [{ coords: [[91.75, 24.0], [91.75, 29.0]], label: 'Ｙ' }],
  points: [
    { lon: 91.75, lat: 24.0, label: 'Ｘ', dx: -16, dy: 6 },
    { lon: GH[ST1.P].lon, lat: GH[ST1.P].lat, label: 'Ｐ', dx: -18, dy: 8 },
    { lon: GH[ST1.Q].lon, lat: GH[ST1.Q].lat, label: 'Ｑ', dx: 18, dy: 4 },
    { lon: GH[ST1.R].lon, lat: GH[ST1.R].lat, label: 'Ｒ', dx: 18, dy: 4 },
    { lon: GH[ST1.S].lon, lat: GH[ST1.S].lat, label: 'Ｓ', dx: -18, dy: 4 },
    { lon: GH[ST1.T].lon, lat: GH[ST1.T].lat, label: 'Ｔ', dx: 18, dy: 8 },
    { lon: GH[ST1.U].lon, lat: GH[ST1.U].lat, label: 'Ｕ', dx: 16, dy: -6 },
  ],
});
function fig2() {
  const width = 600, height = 300, L = 58, R = 24, T = 22, B = 46, yMax = 6000;
  const P = DEM.profile, w = width - L - R, h = height - T - B;
  const x = (lat) => L + ((lat - P.lat_s) / (P.lat_n - P.lat_s)) * w;
  const y = (v) => T + h - (Math.max(v, 0) / yMax) * h;
  let o = svgOpen(width, height);
  for (let v = 0; v <= yMax; v += 1000) o += `<line x1="${L}" y1="${y(v)}" x2="${L + w}" y2="${y(v)}" stroke="${v ? '#ddd' : '#000'}"/>` + txt(L - 6, y(v) + 4, comma(v), { anchor: 'end' });
  const km = (lat) => (lat - P.lat_s) * 111.2;
  for (let d = 0; d <= 550; d += 100) {
    const xx = x(P.lat_s + d / 111.2);
    o += `<line x1="${xx}" y1="${T + h}" x2="${xx}" y2="${T + h + 4}" stroke="#000"/>` + txt(xx, T + h + 16, d);
  }
  void km;
  let d = `M${x(P.lat[0])},${y(0)}`;
  P.lat.forEach((la, i) => { d += ` L${x(la).toFixed(1)},${y(P.elev_m[i]).toFixed(1)}`; });
  d += ` L${x(P.lat[P.lat.length - 1])},${y(0)} Z`;
  o += `<path d="${d}" fill="#bbb" stroke="#000" stroke-width="1"/>`;
  o += `<rect x="${L}" y="${T}" width="${w}" height="${h}" fill="none" stroke="#000"/>`;
  // 地点 P〜R（断面の線上の位置に投影）
  const near = (lat) => { let k = 0; P.lat.forEach((la, i) => { if (Math.abs(la - lat) < Math.abs(P.lat[k] - lat)) k = i; }); return P.elev_m[k]; };
  for (const [s, name] of Object.entries(ST1)) {
    const la = GH[name].lat, xx = x(la), yy = y(Math.max(near(la), GH[name].elev_m));
    const stem = s === 'U' ? 66 : 34; // ＵはＳのすぐ北にあるので、記号を高い位置に示して重なりを避ける
    o += `<line x1="${xx}" y1="${yy - 4}" x2="${xx}" y2="${yy - stem}" stroke="#000" stroke-width="1"/>`;
    o += `<path d="M${xx},${yy - 3} l-4,-8 l8,0 z" fill="#000"/>`;
    o += lbl(xx, yy - stem - 4, s, 14);
  }
  o += txt(L + 4, T + h + 34, 'Ｘ', { size: 14, bold: true, anchor: 'start' }) + txt(L + w - 4, T + h + 34, 'Ｙ', { size: 14, bold: true, anchor: 'end' });
  o += txt(L + w / 2, T + h + 34, 'Ｘからの距離（km）', { size: 12 });
  o += txt(L - 6, T - 8, '(m)', { size: 11, anchor: 'end' });
  return o + '</svg>';
}
const Q1T = [['Ｐ', ST1.P], ['Ｔ', ST1.T], ['Ｕ', ST1.U], ['ア', ST1.R], ['イ', ST1.S], ['ウ', ST1.Q]];
const mam = (n) => f1(GH[n].PRCP.slice(2, 5).reduce((u, v) => u + v, 0) / GH[n].PRCP_year * 100);
const r100 = (x) => comma(Math.round(x / 100) * 100);

// ---------- 問2: 灌漑・収量・肥料（インド、パキスタン、バングラデシュ）＋コルカタの月降水量 ----------
// サ=インド, シ=パキスタン, ス=バングラデシュ → 正解 ③（ｆ・ス）
const Q2 = [['サ', 'IND'], ['シ', 'PAK'], ['ス', 'BGD']];
function fig3() {
  const p = GH['コルカタ'].PRCP;
  const width = 480, height = 260, L = 52, R = 16, T = 24, B = 34, yMax = 400;
  const w = width - L - R, h = height - T - B, bw = w / 12;
  const y = (v) => T + h - (v / yMax) * h;
  let o = svgOpen(width, height);
  for (let v = 0; v <= yMax; v += 100) o += `<line x1="${L}" y1="${y(v)}" x2="${L + w}" y2="${y(v)}" stroke="${v ? '#ddd' : '#000'}"/>` + txt(L - 6, y(v) + 4, v, { anchor: 'end' });
  p.forEach((v, i) => {
    o += `<rect x="${L + i * bw + 5}" y="${y(v)}" width="${bw - 10}" height="${y(0) - y(v)}" fill="#666" stroke="#000" stroke-width="0.6"/>`;
    o += txt(L + i * bw + bw / 2, T + h + 16, i + 1, { size: 11 });
  });
  o += `<rect x="${L}" y="${T}" width="${w}" height="${h}" fill="none" stroke="#000"/>`;
  o += txt(L - 6, T - 8, '(mm)', { size: 11, anchor: 'end' }) + txt(L + w, T + h + 30, '（月）', { size: 11, anchor: 'end' });
  o += txt(L + w - 8, T + 18, `年降水量 ${comma(GH['コルカタ'].PRCP_year)} mm`, { size: 12, anchor: 'end' });
  return o + '</svg>';
}

// ---------- 問3: 宗教別人口の割合（国勢調査） ----------
const REL = ['ヒンドゥー教', 'イスラーム', '仏教', 'キリスト教', 'その他'];
const RELF = ['#333', '#888', '#ccc', '#fff', 'url(#hatch)'];
function fig4() {
  const C = CEN.religion_pct, rows = ['インド', 'バングラデシュ', 'ネパール', 'スリランカ'];
  const width = 640, L = 172, R = 40, T = 46, rowH = 30, gap = 16, w = width - L - R;
  const height = T + rows.length * (rowH + gap) + 26;
  let o = svgOpen(width, height);
  o += `<defs><pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="6" height="6" fill="#fff"/><line x1="0" y1="0" x2="0" y2="6" stroke="#000" stroke-width="1"/></pattern></defs>`;
  REL.forEach((r, i) => {
    const lx = 50 + i * 118;
    o += `<rect x="${lx}" y="12" width="16" height="12" fill="${RELF[i]}" stroke="#000"/>` + txt(lx + 21, 23, r, { size: 12, anchor: 'start' });
  });
  rows.forEach((name, j) => {
    const yy = T + j * (rowH + gap);
    o += txt(L - 8, yy + rowH / 2 + 5, `${name}（${C[name].year}年）`, { size: 12, anchor: 'end' });
    let xx = L;
    REL.forEach((r, i) => {
      const v = C[name][r], bw = (v / 100) * w;
      o += `<rect x="${xx}" y="${yy}" width="${bw}" height="${rowH}" fill="${RELF[i]}" stroke="#000" stroke-width="0.7"/>`;
      if (bw > 26) o += txt(xx + bw / 2, yy + rowH / 2 + 4, f1(v), { size: 11, fill: i === 0 ? '#fff' : '#000' });
      xx += bw;
    });
  });
  const yb = height - 18;
  for (let v = 0; v <= 100; v += 20) {
    const xx = L + (v / 100) * w;
    o += `<line x1="${xx}" y1="${yb - 4}" x2="${xx}" y2="${yb}" stroke="#000"/>` + txt(xx, yb + 12, v, { size: 10 });
  }
  o += `<line x1="${L}" y1="${yb}" x2="${L + w}" y2="${yb}" stroke="#000"/>` + txt(L + w + 10, yb + 12, '(%)', { size: 10, anchor: 'start' });
  return o + '</svg>';
}
const pop = CEN.population;
const oku = (n) => (n / 1e6).toFixed(1);

// ---------- 問4: サービス輸出に占めるICTサービスの割合 ----------
// 誤りは ④（バングラデシュ 75×9.5%≒7億ドル ＜ スリランカ 69×14.1%≒10億ドル）
const Q4 = [['インド', 'IND', '', 3], ['パキスタン', 'PAK', '7 3', 2.6], ['スリランカ', 'LKA', '2 3', 1.6], ['バングラデシュ', 'BGD', '9 3 2 3', 1.6]];
function fig5() {
  const width = 600, height = 320, L = 48, R = 112, T = 22, B = 36, yMax = 60, x0 = 2005, x1 = 2024;
  const w = width - L - R, h = height - T - B;
  const x = (v) => L + ((v - x0) / (x1 - x0)) * w, y = (v) => T + h - (v / yMax) * h;
  let o = svgOpen(width, height);
  for (let v = 0; v <= yMax; v += 10) o += `<line x1="${L}" y1="${y(v)}" x2="${L + w}" y2="${y(v)}" stroke="${v ? '#ccc' : '#000'}"/>` + txt(L - 6, y(v) + 4, v, { anchor: 'end' });
  for (let v = x0; v <= x1; v++) {
    o += `<line x1="${x(v)}" y1="${T + h}" x2="${x(v)}" y2="${T + h + (v % 5 ? 3 : 5)}" stroke="#000"/>`;
    if (v % 5 === 0 || v === x1) o += txt(x(v), T + h + 18, v);
  }
  o += `<rect x="${L}" y="${T}" width="${w}" height="${h}" fill="none" stroke="#000"/>`;
  const lab = { IND: -6, PAK: 9, LKA: -5, BGD: 10 };
  for (const [name, c, dash, sw] of Q4) {
    const pts = [];
    for (let v = x0; v <= x1; v++) pts.push(`${x(v).toFixed(1)},${y(g(c, 'BX.GSR.CCIS.ZS', v)).toFixed(1)}`);
    o += `<polyline points="${pts.join(' ')}" fill="none" stroke="#000" stroke-width="${sw}" stroke-dasharray="${dash}"/>`;
    o += txt(x(x1) + 6, y(g(c, 'BX.GSR.CCIS.ZS', x1)) + 4 + lab[c], name, { size: 12, anchor: 'start' });
  }
  o += txt(L - 6, T - 8, '(%)', { size: 11, anchor: 'end' }) + txt(L + w + 6, T + h + 18, '（年）', { size: 11, anchor: 'start' });
  return o + '</svg>';
}
const svc = (c, yv) => Math.round(g(c, 'BX.GSR.NFSV.CD', yv) / 1e8).toLocaleString('en-US');

// ---------- 問5: 合計特殊出生率と65歳以上人口の割合（1990年→2024年） ----------
// ア=スリランカ, イ=バングラデシュ, ウ=パキスタン → 正解 ②（ｆ・イ）
// 表5は総人口の実数を載せない（問3の表3の国勢調査人口と照合して国が決まらないようにする）。
// ｆ（0〜14歳人口が増えた）はイ（×1.02）とウ（×1.80）で正、アで誤。ｇはアだけで正。
const Q5 = [['インド', 'IND'], ['ア', 'LKA'], ['イ', 'BGD'], ['ウ', 'PAK']];
function fig6() {
  const width = 580, height = 420, L = 56, R = 20, T = 20, B = 48, xMin = 1, xMax = 7, yMin = 2, yMax = 13;
  const w = width - L - R, h = height - T - B;
  const x = (v) => L + ((v - xMin) / (xMax - xMin)) * w, y = (v) => T + h - ((v - yMin) / (yMax - yMin)) * h;
  let o = svgOpen(width, height);
  o += `<defs><marker id="ah6" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#000"/></marker></defs>`;
  for (let v = xMin; v <= xMax; v++) o += `<line x1="${x(v)}" y1="${T}" x2="${x(v)}" y2="${T + h}" stroke="#ddd"/>` + txt(x(v), T + h + 16, v);
  for (let v = yMin; v <= yMax; v++) o += `<line x1="${L}" y1="${y(v)}" x2="${L + w}" y2="${y(v)}" stroke="#ddd"/>` + txt(L - 6, y(v) + 4, v, { anchor: 'end' });
  o += `<rect x="${L}" y="${T}" width="${w}" height="${h}" fill="none" stroke="#000"/>`;
  const pos = { IND: [-30, 0], LKA: [-16, 2], BGD: [-22, 6], PAK: [-6, 26] };
  for (const [s, c] of Q5.slice(1)) {
    const a = [g(c, 'SP.DYN.TFRT.IN', 1990), g(c, 'SP.POP.65UP.TO.ZS', 1990)], b = [g(c, 'SP.DYN.TFRT.IN', 2024), g(c, 'SP.POP.65UP.TO.ZS', 2024)];
    o += `<line x1="${x(a[0])}" y1="${y(a[1])}" x2="${x(b[0])}" y2="${y(b[1])}" stroke="#000" stroke-width="${c === 'IND' ? 1.4 : 1.8}" stroke-dasharray="${c === 'IND' ? '6 3' : ''}" marker-end="url(#ah6)"/>`;
    o += `<circle cx="${x(a[0])}" cy="${y(a[1])}" r="3.5" fill="#fff" stroke="#000" stroke-width="1.5"/>`;
    const [dx, dy] = pos[c];
    o += c === 'IND' ? txt(x(b[0]) + dx, y(b[1]) + dy, 'インド', { size: 12 }) : lbl(x(b[0]) + dx, y(b[1]) + dy, s, 15);
  }
  o += txt(L + w / 2, T + h + 36, '合計特殊出生率', { size: 12 });
  o += `<text x="16" y="${T + h / 2}" font-size="12" text-anchor="middle" ${FONT} transform="rotate(-90 16 ${T + h / 2})">総人口に占める65歳以上人口の割合（%）</text>`;
  o += `<rect x="${L + w - 186}" y="${T + 8}" width="178" height="26" fill="#fff" stroke="#000"/>`;
  o += `<circle cx="${L + w - 172}" cy="${T + 21}" r="3.5" fill="#fff" stroke="#000" stroke-width="1.5"/>`;
  o += `<line x1="${L + w - 168}" y1="${T + 21}" x2="${L + w - 128}" y2="${T + 21}" stroke="#000" stroke-width="1.8" marker-end="url(#ah6)"/>`;
  o += txt(L + w - 120, T + 25, '1990年 → 2024年', { size: 11, anchor: 'start' });
  return o + '</svg>';
}
const idx = (c) => f1(g(c, 'SP.POP.TOTL', 2024) / g(c, 'SP.POP.TOTL', 1990) * 100);

const P = `
<h1>第6問　南アジアの地誌（配点 17）</h1>
<p class="meta">解答番号 26 〜 30 ／ 目標 10分 ／ 通し演習13</p>
<p class="lead">南アジアの地域の特徴に関する次の問い（問1〜5）に答えよ。</p>

<section>
<p><span class="q">問1</span>　南アジアでは、夏の南西モンスーンの季節に、海から湿った風が吹き込む。この季節の降水量は、地形の影響を受けて地点によって大きく異なる。次の図1は、インド北東部とその周辺を示したものであり、図2は、図1中の線Ｘ－Ｙに沿った地形の断面と、地点Ｐ〜Ｕの位置を示したものである。また、表1は、地点Ｐ・Ｔ・Ｕと、Ｑ〜Ｓのいずれかの地点であるア〜ウについて、年降水量と、年降水量に占める3〜5月の降水量の割合を示したものである。Ｑ〜Ｓとア〜ウとの正しい組合せを、後の①〜⑥のうちから一つ選べ。${mark(26)}</p>
<p class="figtitle">図1</p>
${fig1}
<p class="src">線Ｘ－Ｙは東経91.75度の経線に沿っている。細い線は国境を示す。地点Ｔは線Ｘ－Ｙの東約50km、地点Ｕは地点Ｓの北東約15kmにある。</p>
<p class="figtitle">図2</p>
${fig2()}
<p class="src">高さは強調して表現している。Ｐ〜Ｓ・Ｕは、断面の線に最も近い位置に示した。Ｔは、断面の線上の、Ｔと同じ緯度の位置に示した。AWS Terrain Tilesにより作成。</p>
<p class="figtitle">表1</p>
${tbl(['', '年降水量（mm）', '年降水量に占める<br>3〜5月の降水量の割合（%）'], Q1T.map(([s, n]) => [s, r100(GH[n].PRCP_year), mam(n)]))}
<p class="src">1931〜1960年の平均値。年降水量は十の位を四捨五入した。NOAA（アメリカ海洋大気庁）の資料により作成。</p>
${choices(['Ｑ', 'Ｒ', 'Ｓ'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問2</span>　南アジアの農業は、モンスーンによる降水の季節変化と深くかかわっている。次の図3は、ガンジス川のデルタにあるコルカタ（インド）の月降水量を示したものである。また、表2中のサ〜スは、インド、パキスタン、バングラデシュのいずれかについて、農業に関する指標を示したものである。バングラデシュに該当するものをサ〜スのうちから選び、バングラデシュで灌漑農地の割合がこのような値になっている背景について述べた文として適当なものをｆ・ｇのうちから選んだとき、その組合せとして最も適当なものを、後の①〜⑥のうちから一つ選べ。${mark(27)}</p>
<p class="figtitle">図3</p>
${fig3()}
<p class="src">1931〜1960年の平均値。NOAAの資料により作成。</p>
<p class="figtitle">表2</p>
${tbl(['', '農地に占める<br>灌漑農地の割合（%）', '穀物の単位面積<br>当たり収量（kg/ha）', '耕地1ha当たりの<br>化学肥料の使用量（kg）'],
  Q2.map(([s, c]) => [s, f1(g(c, 'AG.LND.IRIG.AG.ZS', 2022)), comma(g(c, 'AG.YLD.CREL.KG', 2022)), Math.round(g(c, 'AG.CON.FERT.ZS', 2022))]))}
<p class="src">統計年次は2022年。農地には牧草地を含む。穀物には米、小麦、トウモロコシなどを含む。World Bank資料（FAOの統計）により作成。</p>
<p>ｆ　雨季が終わった後の降水の少ない時期に、井戸から地下水をくみ上げて稲を栽培する農地が広がった。<br>
ｇ　雨季の洪水の被害を避けるため、乾季の作付けを減らし、雨季の水位の上昇に合わせて茎が伸びる稲（深水稲）を栽培する農地が広がった。</p>
${two3('文', ['ｆ', 'ｇ'], 'バングラデシュ', ['サ', 'シ', 'ス'])}
</section>

<section>
<p><span class="q">問3</span>　南アジアには、さまざまな宗教を信仰する人々が暮らしている。次の図4は、南アジアの4か国について、国勢調査による宗教別人口の割合を示したものであり、表3は、それぞれの国勢調査による総人口を示したものである。図4と表3をもとに述べた下の文章中の空欄Ａ・Ｂに当てはまる語句と文との組合せとして最も適当なものを、後の①〜④のうちから一つ選べ。${mark(28)}</p>
<p class="figtitle">図4</p>
${fig4()}
<p class="src">（　）内は国勢調査の年。インドのその他にはシク教（1.7%）などを含む。各国の国勢調査により作成。</p>
<p class="figtitle">表3</p>
${tbl(['', 'インド<br>（2011年）', 'バングラデシュ<br>（2022年）', 'ネパール<br>（2021年）', 'スリランカ<br>（2012年）'], [['総人口（百万人）', ...['インド', 'バングラデシュ', 'ネパール', 'スリランカ'].map((n) => oku(pop[n].total))]])}
<p class="src">インドでは2011年以降、国勢調査が行われていない。各国の国勢調査により作成。</p>
<div class="memo">インドでは、ヒンドゥー教徒が人口の約8割を占める。一方、インドのムスリム（イスラーム教徒）の人数は、（　Ａ　）。また、ほかの国についても宗教別の人数を比べると、（　Ｂ　）。</div>
<p>Ａ　カ　バングラデシュのムスリムの人数を上回る<br>
　　キ　バングラデシュのムスリムの人数を下回る</p>
<p>Ｂ　ｆ　スリランカのヒンドゥー教徒の人数は、ネパールの仏教徒の人数を上回る<br>
　　ｇ　バングラデシュのヒンドゥー教徒の人数は、ネパールのヒンドゥー教徒の人数を上回る</p>
${two2('Ａ', ['カ', 'キ'], 'Ｂ', ['ｆ', 'ｇ'])}
</section>

<section>
<p><span class="q">問4</span>　インドでは、1990年代からソフトウェアの開発などのICT（情報通信技術）サービス産業が成長し、近年はその周辺の国々でもICTサービスの輸出がみられる。次の図5は、南アジアの4か国について、サービス輸出額に占めるICTサービスの割合の推移を示したものであり、表4は、それらの国のサービス輸出額を示したものである。図5と表4をもとに述べた下の文章中の下線部①〜④のうちから、<b>適当でないもの</b>を一つ選べ。${mark(29)}</p>
<p class="figtitle">図5</p>
${fig5()}
<p class="src">ICTサービスは、通信、コンピュータ、情報のサービス。World Bank資料（IMFの国際収支統計）により作成。</p>
<p class="figtitle">表4</p>
${tbl(['サービス輸出額<br>（億ドル）', '2005年', '2019年', '2022年', '2024年'], Q4.map(([n, c]) => [n, svc(c, 2005), svc(c, 2019), svc(c, 2022), svc(c, 2024)]))}
<p class="src">World Bank資料により作成。</p>
<div class="memo">インドは、①<u>2005年の時点ですでにサービス輸出額の4割以上をICTサービスが占めており、2024年のICTサービスの輸出額は2005年の約8倍になった</u>。パキスタンは、②<u>2024年にはICTサービスの割合がインドに近い水準になったが、ICTサービスの輸出額はインドの約50分の1にとどまる</u>。スリランカは、③<u>2020年代の初めにICTサービスの割合が急に高まったが、2022年のICTサービスの輸出額は2019年とほとんど変わらなかった</u>。バングラデシュは、④<u>ICTサービスの割合はスリランカより低いが、サービス輸出額がスリランカより多いため、2024年のICTサービスの輸出額はスリランカを上回った</u>。</div>
</section>

<section>
<p><span class="q">問5</span>　南アジアの国々では、出生率の低下とともに人口の年齢構成が変化している。次の図6は、スリランカ、パキスタン、バングラデシュのいずれかであるア〜ウについて、合計特殊出生率と総人口に占める65歳以上人口の割合を、1990年と2024年について示したものであり、表5は、ア〜ウの総人口の変化と、年齢別人口の割合を示したものである。バングラデシュに該当するものをア〜ウのうちから選び、その国の年齢別人口の変化について述べた文として適当なものをｆ・ｇのうちから選んだとき、その組合せとして最も適当なものを、後の①〜⑥のうちから一つ選べ。${mark(30)}</p>
<p class="figtitle">図6</p>
${fig6()}
<p class="src">World Bank資料（国連の世界人口推計）により作成。</p>
<p class="figtitle">表5</p>
${tbl(['', '2024年の総人口<br>（1990年＝100）', '0〜14歳人口の<br>割合 1990年（%）', '0〜14歳人口の<br>割合 2024年（%）', '65歳以上人口の<br>割合 1990年（%）', '65歳以上人口の<br>割合 2024年（%）'],
  Q5.slice(1).map(([s, c]) => [s, idx(c), f1(g(c, 'SP.POP.0014.TO.ZS', 1990)), f1(g(c, 'SP.POP.0014.TO.ZS', 2024)), f1(g(c, 'SP.POP.65UP.TO.ZS', 1990)), f1(g(c, 'SP.POP.65UP.TO.ZS', 2024))]))}
<p class="src">World Bank資料（国連の世界人口推計）により作成。</p>
<p>ｆ　2024年の0〜14歳人口は、1990年の0〜14歳人口を上回っている。<br>
ｇ　2024年の0〜14歳人口は1990年より少なく、65歳以上人口の割合は1990年の2倍以上になっている。</p>
${two3('文', ['ｆ', 'ｇ'], 'バングラデシュ', ['ア', 'イ', 'ウ'])}
</section>
<p class="src" style="margin-top:32px">統計の出典：World Bank, World Development Indicators（2026年12月1日取得）、NOAA GHCN-Daily、AWS Terrain Tiles、インド・バングラデシュ・ネパール・スリランカの国勢調査。地図：Natural Earth（world-atlas）。</p>`;

const html = `<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>通し演習13 第6問 南アジア</title>
${style}
<style>u{text-decoration:none;border-bottom:1.5px solid #000}</style>
</head><body><main>${P}</main></body></html>`;
writeFileSync(outDir + 'index.html', html);
console.log('wrote', (html.length / 1024).toFixed(0), 'KB');
