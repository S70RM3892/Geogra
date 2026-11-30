// 通し演習10 第6問 西アフリカとサヘル — World Bank API の指標と標高データ（AWS Terrain Tiles）で作成
// データ: tools/data/m10_q6_westafrica_wb.json（World Bank WDI、2026-11-30取得）
//         tools/data/m10_q6_westafrica_rivers.json, tools/data/m10_q6/relief.png（build_m10_q6_westafrica_data.py で作成）
import { writeFileSync, readFileSync, mkdirSync } from 'node:fs';
import { feature, mesh } from 'topojson-client';
import { geoPath, geoMercator } from 'd3-geo';
import { map } from './figs.mjs';
const here = new URL('.', import.meta.url).pathname;
const style = readFileSync(here + 'page_style.html', 'utf-8');
const outDir = new URL('../practice/m10_q6_westafrica/', import.meta.url).pathname;
mkdirSync(outDir, { recursive: true });
const W = JSON.parse(readFileSync(here + 'data/m10_q6_westafrica_wb.json', 'utf-8'));
const RV = JSON.parse(readFileSync(here + 'data/m10_q6_westafrica_rivers.json', 'utf-8'));
const topo50 = JSON.parse(readFileSync(here + 'node_modules/world-atlas/countries-50m.json'));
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
const g = (ind, c, y) => { const x = W[ind]?.[c]?.[String(y)]; if (x == null) throw new Error(`missing ${ind} ${c} ${y}`); return x; };
const f1 = (x) => x.toFixed(1);
const fmt = (n) => Math.round(n).toLocaleString('en-US');
const tbl = (head, rows) => `<table>${head.map((hr) => `<tr>${hr.map((h) => (typeof h === 'string' ? `<th>${h}</th>` : `<th colspan="${h.c || 1}" rowspan="${h.r || 1}">${h.t}</th>`)).join('')}</tr>`).join('')}${rows.map((r) => `<tr>${r.map((c, i) => (i === 0 ? `<th>${c}</th>` : `<td>${c}</td>`)).join('')}</tr>`).join('')}</table>`;
const svgOpen = (w, h) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}"><rect width="${w}" height="${h}" fill="#fff"/>`;
const txt = (x, y, s, { size = 11, anchor = 'middle', bold = false, fill = '#000' } = {}) =>
  `<text x="${x}" y="${y}" font-size="${size}" text-anchor="${anchor}" ${FONT}${bold ? ' font-weight="bold"' : ''} fill="${fill}">${s}</text>`;
const lbl = (x, y, s, size = 15) => {
  const w = s.length * size * 0.95 + 6, hh = size + 4;
  return `<rect x="${x - w / 2}" y="${y - hh + 4}" width="${w}" height="${hh}" fill="#fff" stroke="#000" stroke-width="0.8"/>` + txt(x, y, s, { size, bold: true });
};

// ---------- 図1: 標高段彩図（Webメルカトル z6 の下絵に、国境・河川・湖・線M–Nを重ねる） ----------
const [BW, BS, BE, BN] = RV.relief.bbox;
const [IW, IH] = RV.relief.size;
const MW = 720, MH = Math.round((MW * IH) / IW);
const s0 = (MW / IW) * ((2 ** RV.relief.z) * 256) / (2 * Math.PI);
const proj = geoMercator().scale(s0).translate([0, 0]);
{ const [x0, y0] = proj([BW, BN]); proj.translate([-x0, -y0]); }
proj.clipExtent([[-5, -5], [MW + 5, MH + 5]]);
const path = geoPath(proj).digits(1);
const relief64 = readFileSync(here + RV.relief.file).toString('base64');
function reliefMap() {
  let o = svgOpen(MW, MH + 34);
  o += `<defs><clipPath id="rclip"><rect width="${MW}" height="${MH}"/></clipPath></defs><g clip-path="url(#rclip)">`;
  o += `<image href="data:image/png;base64,${relief64}" x="0" y="0" width="${MW}" height="${MH}" preserveAspectRatio="none"/>`;
  const land = feature(topo50, topo50.objects.land);
  o += `<path d="${path(land)}" fill="none" stroke="#000" stroke-width="0.7"/>`;
  o += `<path d="${path(mesh(topo50, topo50.objects.countries, (a, b) => a !== b))}" fill="none" stroke="#000" stroke-width="0.5" stroke-dasharray="3 2"/>`;
  const rv = [['J', 'niger', [-1.0, 17.6]], ['K', 'senegal', [-13.2, 16.9]], ['L', 'volta', [-3.0, 8.3]]];
  for (const [, k] of rv) {
    const c = RV.rivers[k].coords;
    o += `<path d="${path({ type: 'LineString', coordinates: c })}" fill="none" stroke="#000" stroke-width="2.4" stroke-linejoin="round"/>`;
    const [sx, sy] = proj(c[0]), [ex, ey] = proj(c[c.length - 1]);
    o += `<rect x="${sx - 5}" y="${sy - 5}" width="10" height="10" fill="#000" stroke="#fff" stroke-width="1"/>`;
    o += `<rect x="${ex - 5}" y="${ey - 5}" width="10" height="10" fill="#fff" stroke="#000" stroke-width="1.6"/>`;
  }
  for (const [l, , at] of rv) { const [x, y] = proj(at); o += lbl(x, y, l); }
  // 線M–N
  const [mx, my] = proj(RV.chad.M), [nx, ny] = proj(RV.chad.N);
  o += `<line x1="${mx}" y1="${my}" x2="${nx}" y2="${ny}" stroke="#000" stroke-width="2.2" stroke-dasharray="7 4"/>`;
  o += lbl(mx - 12, my + 16, 'M', 14) + lbl(nx - 16, ny + 6, 'N', 14);
  // 湖は河道・線M–Nの上に描く（小さなチャド湖が線に隠れないように）。チャド湖だけ名前を添える（問5の文章が名前で指すため）
  for (const rings of Object.values(RV.lakes)) for (const r of rings) o += `<path d="${path({ type: 'Polygon', coordinates: [r] })}" fill="#7f9cb0" stroke="#000" stroke-width="1"/>`;
  { const [cx, cy] = proj([14.5, 13.05]); o += `<line x1="${cx + 4}" y1="${cy + 2}" x2="${cx + 26}" y2="${cy + 14}" stroke="#000" stroke-width="0.8"/>` + `<rect x="${cx + 26}" y="${cy + 6}" width="44" height="15" fill="#fff"/>` + txt(cx + 48, cy + 18, 'チャド湖', { size: 11 }); }
  // 経緯度の目盛り
  for (const lat of [10, 20]) { const [, y] = proj([BW, lat]); o += `<line x1="0" y1="${y}" x2="8" y2="${y}" stroke="#000"/>` + txt(11, y + 4, `${lat}°N`, { size: 10, anchor: 'start' }); }
  for (const lon of [-10, 0, 10]) { const [x] = proj([lon, BN]); o += `<line x1="${x}" y1="0" x2="${x}" y2="8" stroke="#000"/>` + txt(x, 19, lon === 0 ? '0°' : `${Math.abs(lon)}°${lon < 0 ? 'W' : 'E'}`, { size: 10 }); }
  o += `</g><rect width="${MW}" height="${MH}" fill="none" stroke="#000"/>`;
  // 凡例（地図の下）
  const ly = MH + 12;
  const cls = [['#555555', '600m以上'], ['#a5a5a5', '300〜600m'], ['#dedede', '100〜300m'], ['#ffffff', '100m未満']];
  cls.forEach(([c, t], i) => { const x0 = 4 + i * 96; o += `<rect x="${x0}" y="${ly}" width="18" height="14" fill="${c}" stroke="#000" stroke-width="0.6"/>` + txt(x0 + 22, ly + 12, t, { size: 11, anchor: 'start' }); });
  const sx2 = 392;
  o += `<line x1="${sx2}" y1="${ly + 7}" x2="${sx2 + 20}" y2="${ly + 7}" stroke="#000" stroke-width="2.4"/>` + txt(sx2 + 24, ly + 12, '主な河道', { size: 11, anchor: 'start' });
  o += `<rect x="${sx2 + 82}" y="${ly + 2}" width="10" height="10" fill="#000"/>` + txt(sx2 + 96, ly + 12, '源流', { size: 11, anchor: 'start' });
  o += `<rect x="${sx2 + 132}" y="${ly + 2}" width="10" height="10" fill="#fff" stroke="#000" stroke-width="1.6"/>` + txt(sx2 + 146, ly + 12, '河口', { size: 11, anchor: 'start' });
  o += `<rect x="${sx2 + 180}" y="${ly + 1}" width="18" height="12" fill="#d6e0e6" stroke="#000" stroke-width="0.8"/>` + txt(sx2 + 202, ly + 12, '海', { size: 11, anchor: 'start' });
  o += `<rect x="${sx2 + 226}" y="${ly + 1}" width="18" height="12" fill="#7f9cb0" stroke="#000" stroke-width="1"/>` + txt(sx2 + 248, ly + 12, '湖', { size: 11, anchor: 'start' });
  o += `</svg>`;
  return o;
}

// ---------- 図2: 河川の縦断面（横軸は源流→河口を100とした値） ----------
function riverProfile(title, k) {
  const r = RV.rivers[k], L = r.length_km;
  const width = 245, height = 190, Lm = 40, R = 8, T = 26, B = 34, yMax = 900;
  const w = width - Lm - R, h = height - T - B;
  const x = (d) => Lm + (d / L) * w, y = (v) => T + h - (v / yMax) * h;
  let o = svgOpen(width, height);
  o += txt(width / 2, 17, title, { size: 15, bold: true });
  for (let v = 0; v <= yMax; v += 300) o += `<line x1="${Lm}" y1="${y(v)}" x2="${Lm + w}" y2="${y(v)}" stroke="${v ? '#ccc' : '#000'}"/>` + txt(Lm - 4, y(v) + 4, v, { size: 10, anchor: 'end' });
  for (let p = 0; p <= 100; p += 25) o += `<line x1="${Lm + (p / 100) * w}" y1="${T + h}" x2="${Lm + (p / 100) * w}" y2="${T + h + 4}" stroke="#000"/>` + txt(Lm + (p / 100) * w, T + h + 15, p, { size: 10 });
  o += txt(Lm - 4, T - 6, '(m)', { size: 10, anchor: 'end' });
  const pts = r.profile.map(([d, v]) => `${x(d).toFixed(1)},${y(v).toFixed(1)}`).join(' ');
  o += `<polygon points="${x(0)},${y(0)} ${pts} ${x(L)},${y(0)}" fill="#999" stroke="#000" stroke-width="1"/>`;
  o += `<rect x="${Lm}" y="${T}" width="${w}" height="${h}" fill="none" stroke="#000"/>`;
  o += txt(Lm, T + h + 28, '源流', { size: 10, anchor: 'start' }) + txt(Lm + w, T + h + 28, '河口', { size: 10, anchor: 'end' });
  return o + '</svg>';
}
// サ=ボルタ川(L), シ=ニジェール川(J), ス=セネガル川(K)
const profOrder = [['サ', 'volta'], ['シ', 'niger'], ['ス', 'senegal']];

// ---------- 図3: A=ガーナ, B=コートジボワール, C=ブルキナファソ ----------
const fig3 = map({
  width: 520, height: 330, projection: 'mercator', extent: [[-15, 3.5], [8, 17]], detail: 110,
  shaded: [
    { id: '288', fill: '#777', label: 'A', at: [-1.1, 7.6] },
    { id: '384', fill: '#777', label: 'B', at: [-5.5, 7.4] },
    { id: '854', fill: '#777', label: 'C', at: [-1.6, 12.3] },
  ],
});

// ---------- 表1（問2）: Ｘ=永年作物地, Ｙ=耕地。ア=ブルキナファソ, イ=コートジボワール, ウ=ガーナ（日本の行は置かない） ----------
// 判定3回目: コートジボワールの永年作物地は2022年（28.1%）が前後の年（2021年26.3%、2023年25.2%）より飛び出しているため、2021年の値に替えた。
const q2rows = [['ア', 'BFA'], ['イ', 'CIV'], ['ウ', 'GHA']];
const table1 = tbl(
  [[{ t: '', r: 2 }, { t: 'Ｘ（%）', c: 2 }, { t: 'Ｙ（%）', c: 2 }], ['2000年', '2021年', '2000年', '2021年']],
  q2rows.map(([s, c]) => [s, f1(g('AG.LND.CROP.ZS', c, 2000)), f1(g('AG.LND.CROP.ZS', c, 2021)), f1(g('AG.LND.ARBL.ZS', c, 2000)), f1(g('AG.LND.ARBL.ZS', c, 2021))]),
);

// ---------- 表2（問3）: ア=モーリタニア, イ=ニジェール, ウ=ガーナ, エ=トーゴ（判定2回目で作り直し） ----------
// 鉱石・金属の比率が高い国を3つ（鉄鉱石・ウラン鉱・りん鉱石）にし、「鉄鉱石＝モーリタニア」「ウラン＝ニジェール」の単独の知識では決まらないようにした。
// 問うのはニジェールとガーナ。ニジェールは「鉱石・金属が高い」×（「燃料が高い」または「食料が低い＝水産物がない内陸国」）、
// ガーナは「燃料が高い」×「鉱石・金属が低い（注：金を含まない）」で決まる。
const q3rows = [['ア', 'MRT'], ['イ', 'NER'], ['ウ', 'GHA'], ['エ', 'TGO']];
const table2 = tbl([['', '燃料（%）', '鉱石・金属（%）', '食料（%）', '工業製品（%）']],
  q3rows.map(([s, c]) => [s, f1(g('TX.VAL.FUEL.ZS.UN', c, 2022)), f1(g('TX.VAL.MMTL.ZS.UN', c, 2022)), f1(g('TX.VAL.FOOD.ZS.UN', c, 2022)), f1(g('TX.VAL.MANF.ZS.UN', c, 2022))]));

// ---------- 表3（問4）: 1人当たりの国内の再生可能な水資源量、人口、年間取水量の割合 ----------
// 判定3回目: 「国外から流れ込む量を含まない」という定義を注に明記した（ｇを擁護する余地を消す）。Ａは3段の掛け算で決まる。
const q4rows = [['モーリタニア', 'MRT'], ['ニジェール', 'NER'], ['マリ', 'MLI'], ['ギニア', 'GIN'], ['日本', 'JPN']];
const pct = (x) => x.toFixed(1);
const table3 = tbl(
  [[{ t: '', r: 2 }, { t: '1人当たりの国内の再生可能な<br>水資源量（m³）', c: 2 }, { t: '人口（万人）', c: 2 }, { t: '年間取水量の<br>国内の再生可能な<br>水資源量に対する<br>割合（%）', r: 2 }], ['1990年', '2020年', '1990年', '2020年']],
  q4rows.map(([s, c]) => [s, fmt(g('ER.H2O.INTR.PC', c, 1990)), fmt(g('ER.H2O.INTR.PC', c, 2020)), fmt(g('SP.POP.TOTL', c, 1990) / 1e4), fmt(g('SP.POP.TOTL', c, 2020) / 1e4), pct(g('ER.H2O.FWTL.ZS', c, 2020))]),
);

// ---------- 図4: 線M–Nの断面（チャド湖→ボデレ低地→ティベスティ高原の南東麓） ----------
function chadProfile() {
  const C = RV.chad, L = C.length_km;
  const width = 640, height = 250, Lm = 48, R = 14, T = 22, B = 40, yMax = 900;
  const w = width - Lm - R, h = height - T - B;
  const x = (d) => Lm + (d / L) * w, y = (v) => T + h - (v / yMax) * h;
  let o = svgOpen(width, height);
  for (let v = 0; v <= yMax; v += 100) o += `<line x1="${Lm}" y1="${y(v)}" x2="${Lm + w}" y2="${y(v)}" stroke="${v ? (v % 300 ? '#e2e2e2' : '#bbb') : '#000'}"/>` + txt(Lm - 5, y(v) + 4, v, { size: 11, anchor: 'end' });
  o += txt(Lm - 5, T - 7, '(m)', { size: 11, anchor: 'end' });
  for (let d = 0; d <= 1000; d += 200) o += `<line x1="${x(d)}" y1="${T + h}" x2="${x(d)}" y2="${T + h + 4}" stroke="#000"/>` + txt(x(d), T + h + 16, d, { size: 11 });
  o += txt(Lm + w / 2, T + h + 32, 'Mからの距離（km）', { size: 11 });
  const pts = C.profile.map(([d, v]) => `${x(d).toFixed(1)},${y(v).toFixed(1)}`).join(' ');
  o += `<polygon points="${x(0)},${y(0)} ${pts} ${x(L)},${y(0)}" fill="#999" stroke="#000" stroke-width="1"/>`;
  // 判定2回目: チャド湖の区間の表示を外した（図1の線M–Nと湖の位置を照らし合わせて特定させる）
  // 判定3回目: 誤りの②を「湖と北東の低地の間に湖面より150m以上高い土地がある」に替えた（図4では湖面約280m、高まり約355m＝約75m。z11の生データでも最大375m＝約95m）。縦軸の目盛りを100mごとに付けた。
  o += `<rect x="${Lm}" y="${T}" width="${w}" height="${h}" fill="none" stroke="#000"/>`;
  o += lbl(Lm + 12, T + 18, 'M', 13) + lbl(Lm + w - 12, T + 18, 'N', 13);
  return o + '</svg>';
}

const P = `
<h1>第6問　西アフリカとサヘル（配点 17）</h1>
<p class="meta">解答番号 26 〜 30 ／ 目標 10分 ／ 通し演習10</p>
<p class="lead">サハラ砂漠の南縁からギニア湾岸にかけての西アフリカと、その東に続くサヘル地域に関する次の問い（問1〜5）に答えよ。</p>
<p class="figtitle">図1</p>${reliefMap()}
<p class="src">標高はAWS Terrain Tilesのデータ（2000年前後の観測が中心）、河道・湖はNatural Earthにより作成。破線の細線は国境。</p>

<section>
<p><span class="q">問1</span>　図1中の河川J〜Lは、ニジェール川、セネガル川、ボルタ川のいずれかの主な河道を示したものである。次の図2中のサ〜スは、河川J〜Lのいずれかについて、源流から河口までの河道に沿った標高の変化を示したものである。J〜Lとサ〜スとの正しい組合せを、後の①〜⑥のうちから一つ選べ。${mark(26)}</p>
<p class="figtitle">図2</p>
<div class="row">${profOrder.map(([t, k]) => riverProfile(t, k)).join('')}</div>
<p class="src">横軸は、源流から河口までの河道の長さを100とした値。標高は、河道に沿って求めた値を平滑化したもので、細かな起伏は除いてある。そのため、源流付近や湖の区間などでは、実際の標高と数十m以上ずれることがある。<br>AWS Terrain Tiles、Natural Earthにより作成。</p>
${choices(['J', 'K', 'L'], perm3('サ', 'シ', 'ス'))}
</section>

<section>
<p><span class="q">問2</span>　西アフリカでは、北から南へ向かうにつれて気候と農業の様子が変化する。次の図3中のA〜Cは、西アフリカの3か国を示したものである。また、後の表1は、A〜Cのいずれかであるア〜ウについて、国土面積に占める耕地と永年作物地の割合を示したものであり、ＸとＹは耕地と永年作物地のいずれかである。永年作物地に該当する指標と、Bに該当する国との組合せとして最も適当なものを、後の①〜⑥のうちから一つ選べ。${mark(27)}</p>
<p class="figtitle">図3</p>${fig3}
<p class="figtitle">表1</p>
${table1}
<p class="src">耕地は、毎年植え付ける作物の畑（休閑地を含む）。永年作物地は、果樹のように植え替えずに長い年月にわたって収穫を続ける作物の土地。<br>World Bank資料（FAOの推計）により作成。</p>
${two3('永年作物地', ['Ｘ', 'Ｙ'], 'B', ['ア', 'イ', 'ウ'])}
</section>

<section>
<p><span class="q">問3</span>　西アフリカには、地下資源や農水産物の輸出に依存する国が多い。次の表2は、ガーナ、トーゴ、ニジェール、モーリタニアのいずれかであるア〜エについて、商品輸出額に占める燃料、鉱石・金属、食料、工業製品の割合を示したものである。ニジェールとガーナに該当するものの組合せとして正しいものを、後の①〜⑥のうちから一つ選べ。${mark(28)}</p>
<p class="figtitle">表2</p>
${table2}
<p class="src">統計年次は2022年。鉱石・金属には鉄鉱石・りん鉱石・ウラン鉱などを含み、金（非貨幣用）を含まない。食料には水産物を含む。<br>World Bank資料により作成。</p>
${choices(['ニジェール', 'ガーナ'], [['ア', 'ア', 'イ', 'イ', 'イ', 'エ'], ['ウ', 'エ', 'ア', 'ウ', 'エ', 'ウ']])}
</section>

<section>
<p><span class="q">問4</span>　西アフリカの人口増加と水資源について、ミナさんとタクさんが次の表3を見ながら話している。会話文中の空欄Ａには語句カとキのいずれか、空欄Ｂには文ｆとｇのいずれかが当てはまる。空欄Ａ・Ｂに当てはまるものの組合せとして最も適当なものを、後の①〜④のうちから一つ選べ。${mark(29)}</p>
<p class="figtitle">表3</p>
${table3}
<p class="src">国内の再生可能な水資源量は、その国の国内に降った降水によって1年間に補給される河川水と地下水の量の長期的な平均で、国外から流れ込む河川水や地下水の量を含まない。年間取水量は、河川・湖・地下水から1年間に取り出した淡水の量で、World Bankが2020年の値として示す推計値。<br>World Bank資料（FAOの推計）により作成。</p>
<div class="memo">
<b>ミナ</b>：表3を見ると、アフリカの4か国では、1990年から2020年にかけて、1人当たりの水資源量がいずれも半分以下になっているね。<br>
<b>タク</b>：取水量の割合も国によってずいぶん違うね。2020年の年間取水量の量そのもの（m³）を4か国で比べると、最も多いのは（　Ａ　）だと分かるよ。<br>
<b>ミナ</b>：なるほど。ところで、マリの1人当たりの水資源量は、ニジェールやモーリタニアよりもずっと多いね。<br>
<b>タク</b>：それは、（　Ｂ　）からだと考えられるよ。
</div>
<p>Ａ　カ　モーリタニア　　キ　マリ<br>
Ｂ　ｆ　マリの南部は雨季の降水量が多いサバナ気候の地域で、そこに降った雨が河川水や地下水になる<br>
　　ｇ　国外から流れ込む河川の豊富な水が、マリの国内の水資源量に加えられている</p>
${two2('Ａ', ['カ', 'キ'], 'Ｂ', ['ｆ', 'ｇ'])}
</section>

<section>
<p><span class="q">問5</span>　サヘルの東部には、チャド湖がある。次の図4は、図1中の線M–Nに沿った地形断面図である。図1と図4を参考に、チャド湖とその周辺について述べた後の文章中の下線部①〜④のうちから、<b>適当でないもの</b>を一つ選べ。${mark(30)}</p>
<p class="figtitle">図4</p>${chadProfile()}
<p class="src">高さは強調して表現している。細かな起伏は除いてある。AWS Terrain Tilesにより作成。</p>
<div class="memo">図1と図4を照らし合わせると、①<u>図4の断面で最も標高が低い所はチャド湖の湖面ではなく、湖から北東へ500kmほど離れた所にある</u>。また、②<u>湖と北東の低地との間には、湖面より150m以上高い土地がある</u>。チャド湖には南からシャリ川などが流れ込んでいるが、③<u>湖とその周辺の土地はきわめて平坦で湖も浅いため、1960年代以降の干ばつや灌漑のための取水によって湖の面積は大きく縮小し、1960年代の1割程度になった時期もある</u>。湖の北東に広がる低地には、かつての大きな湖の底にたまった細かい砂や泥が広がっており、④<u>乾季に北東から吹く乾いた強い風によって大量の砂じんが巻き上げられ、世界でも有数の砂じんの発生源となっている</u>。</div>
</section>
<p class="src" style="margin-top:32px">統計の出典：World Bank, World Development Indicators（2026年11月取得）。標高：AWS Terrain Tiles。河道・湖：Natural Earth。国境：Natural Earth（world-atlas）。</p>`;

const html = `<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>通し演習10 第6問 西アフリカとサヘル</title>
${style}
<style>u{text-decoration:none;border-bottom:1.5px solid #000}</style>
</head><body><main>${P}</main></body></html>`;
writeFileSync(outDir + 'index.html', html);
console.log('wrote', (html.length / 1024).toFixed(0), 'KB');
