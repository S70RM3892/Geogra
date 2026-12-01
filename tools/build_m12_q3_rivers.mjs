// 通し演習12 第3問 河川と平野の地形・水害
// データ: tools/data/m12_q3_rivers.json（build_m12_q3_rivers_data.py: RivDIS v1.1 の月流量、気象庁の平年値・2015年9月の降水量）
//         tools/data/m12_q3/*.png・*.json（build_m12_q3_rivers_maps.py: 地理院の地形分類・標高・重ねるハザードマップ）
import { writeFileSync, readFileSync, mkdirSync } from 'node:fs';
import { map } from './figs.mjs';
const here = new URL('.', import.meta.url).pathname;
const style = readFileSync(here + 'page_style.html', 'utf-8');
const outDir = new URL('../practice/m12_q3_rivers/', import.meta.url).pathname;
mkdirSync(outDir, { recursive: true });
const D = JSON.parse(readFileSync(here + 'data/m12_q3_rivers.json', 'utf-8'));
const FIG = here + 'data/m12_q3/';
const PROF = JSON.parse(readFileSync(FIG + 'q4_profiles.json', 'utf-8'));
const LEG4 = JSON.parse(readFileSync(FIG + 'q4_legend.json', 'utf-8'));
const LEG6 = JSON.parse(readFileSync(FIG + 'q6_legend.json', 'utf-8'));
const P6 = JSON.parse(readFileSync(FIG + 'q6_points.json', 'utf-8'));
const nums = ['①', '②', '③', '④', '⑤', '⑥'];
const FONT = `font-family="'Hiragino Mincho ProN','Yu Mincho','IPAMincho',serif"`;
const mark = (n) => `<span class="mark">${n}</span>`;
const choices = (head, rows) => {
  let t = `<table class="ch"><tr><th></th>${rows[0].map((_, i) => `<th>${nums[i]}</th>`).join('')}</tr>`;
  head.forEach((h, r) => { t += `<tr><th>${h}</th>${rows[r].map((c) => `<td>${c}</td>`).join('')}</tr>`; });
  return t + '</table>';
};
const perm3 = (a, b, c) => [[a, a, b, b, c, c], [b, c, a, c, a, b], [c, b, c, a, b, a]];
const two2 = (h1, a, h2, b) => choices([h1, h2], [[a[0], a[0], a[1], a[1]], [b[0], b[1], b[0], b[1]]]);
const svgOpen = (w, h) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}"><rect width="${w}" height="${h}" fill="#fff"/>`;
const txt = (x, y, s, { size = 11, anchor = 'middle', bold = false, fill = '#000' } = {}) =>
  `<text x="${x}" y="${y}" font-size="${size}" text-anchor="${anchor}" ${FONT}${bold ? ' font-weight="bold"' : ''} fill="${fill}">${s}</text>`;
const img = (f, w = 100) => `<img src="data:image/png;base64,${readFileSync(FIG + f).toString('base64')}" style="max-width:${w}%;display:block;margin:8px auto">`;
const tbl = (head, rows) => `<table><tr>${head.map((h) => `<th>${h}</th>`).join('')}</tr>${rows.map((r) => `<tr>${r.map((c, i) => (i === 0 ? `<th>${c}</th>` : `<td>${c}</td>`)).join('')}</tr>`).join('')}</table>`;
const legend = (L, names) => `<div class="leg">${names.filter((n) => L[n]).map((n) => `<span><i style="background:${L[n]}"></i>${n.replace(/･/g, '・')}</span>`).join('')}</div>`;

// ---------- RivDIS の月平均流量 ----------
function clim(id, y0, y1) {
  const s = D.rivdis[String(id)];
  const out = [];
  for (let m = 1; m <= 12; m++) {
    const v = [];
    for (let y = y0; y <= y1; y++) { const q = s.data[`${y}-${String(m).padStart(2, '0')}`]; if (q != null && q >= 0) v.push(q); }
    if (!v.length) throw new Error(`no data ${id} ${m}`);
    out.push(v.reduce((a, b) => a + b, 0) / v.length);
  }
  return out;
}
const mean = (a) => a.reduce((x, y) => x + y, 0) / a.length;
const k1 = (a) => a.map((v) => v / 1000);
const ratio = (a) => { const m = mean(a); return a.map((v) => v / m); };

// 折れ線の点の記号（●、○、□）
const mk = (s, cx, cy) => s.sq ? `<rect x="${cx - 3}" y="${cy - 3}" width="6" height="6" fill="#fff" stroke="#000" stroke-width="1.3"/>`
  : s.open ? `<circle cx="${cx}" cy="${cy}" r="3" fill="#fff" stroke="#000" stroke-width="1.3"/>` : `<circle cx="${cx}" cy="${cy}" r="2.6" fill="#000"/>`;
// 月別の折れ線グラフ（共通）
function monthChart({ series, yMax, yStep, yLabel, width = 300, height = 210, title = '', legendPos = null, ref = null, fmt = (v) => v, minor = 0 }) {
  const L = 46, R = 10, T = title ? 30 : 16, B = 30;
  const w = width - L - R, h = height - T - B;
  const x = (m) => L + ((m - 0.5) / 12) * w, y = (v) => T + h - (v / yMax) * h;
  let o = svgOpen(width, height);
  if (title) o += txt(width / 2, 18, title, { size: 15, bold: true });
  if (minor) for (let v = minor; v < yMax - 1e-9; v += minor) o += `<line x1="${L}" y1="${y(v)}" x2="${L + w}" y2="${y(v)}" stroke="#eee"/>`;
  for (let v = 0; v <= yMax + 1e-9; v += yStep) o += `<line x1="${L}" y1="${y(v)}" x2="${L + w}" y2="${y(v)}" stroke="${v ? '#ddd' : '#000'}"/>` + txt(L - 5, y(v) + 4, fmt(v), { size: 10, anchor: 'end' });
  if (ref != null) o += `<line x1="${L}" y1="${y(ref)}" x2="${L + w}" y2="${y(ref)}" stroke="#000" stroke-dasharray="4 3"/>`;
  for (let m = 1; m <= 12; m++) o += txt(x(m), T + h + 14, m, { size: 10 });
  o += txt(L + w, T + h + 27, '（月）', { size: 10, anchor: 'end' });
  o += txt(4, T - 5, yLabel, { size: 10, anchor: 'start' });
  for (const s of series) {
    o += `<polyline points="${s.v.map((v, i) => `${x(i + 1).toFixed(1)},${y(v).toFixed(1)}`).join(' ')}" fill="none" stroke="#000" stroke-width="1.8"${s.dash ? ` stroke-dasharray="${s.dash}"` : ''}/>`;
    s.v.forEach((v, i) => {
      const cx = x(i + 1), cy = y(v);
      o += mk(s, cx, cy);
    });
  }
  if (legendPos) {
    let [lx, ly] = legendPos;
    for (const s of series) {
      o += `<line x1="${lx}" y1="${ly}" x2="${lx + 26}" y2="${ly}" stroke="#000" stroke-width="1.8"${s.dash ? ` stroke-dasharray="${s.dash}"` : ''}/>`;
      o += mk(s, lx + 13, ly);
      o += txt(lx + 31, ly + 4, s.name, { size: 11, anchor: 'start' });
      ly += 16;
    }
  }
  o += `<rect x="${L}" y="${T}" width="${w}" height="${h}" fill="none" stroke="#000"/>`;
  return o + '</svg>';
}

// ---------- 問1 ニジェール川の3地点 ----------
// A=クリコロ（上流）, B=ディレ（内陸デルタの下流）, C=マランヴィル（さらに下流）。ア=C, イ=A, ウ=B（正解 ④）
// 期間は1953〜1979年のうち、3地点とも12か月そろう年（19年）
const NIGER = { A: 61, B: 64, C: 1466 };
const fullYears = (id) => { const s = D.rivdis[String(id)].data; const ys = new Set(); for (let y = 1953; y <= 1979; y++) if ([...Array(12)].every((_, i) => s[`${y}-${String(i + 1).padStart(2, '0')}`] >= 0)) ys.add(y); return ys; };
const Q1YEARS = [...fullYears(61)].filter((y) => fullYears(64).has(y) && fullYears(1466).has(y));
const climY = (id, years) => [...Array(12)].map((_, i) => mean(years.map((y) => D.rivdis[String(id)].data[`${y}-${String(i + 1).padStart(2, '0')}`])));
const q1q = Object.fromEntries(Object.entries(NIGER).map(([k, id]) => [k, climY(id, Q1YEARS)]));
const Q1PANEL = { 'ア': 'C', 'イ': 'A', 'ウ': 'B' };
let fig1 = map({
  width: 640, height: 340, extent: [[-14, 4], [11, 19]], detail: 10,
  lines: D.niger_line.parts.map((c) => ({ coords: c, label: '' })),
  points: [
    { lon: -7.55, lat: 12.86, label: 'A', dx: -16, dy: 4 },
    { lon: -3.38, lat: 16.26, label: 'B', dx: 0, dy: -12 },
    { lon: 3.30, lat: 11.87, label: 'C', dx: 16, dy: 4 },
  ],
});
// 空のラベルの白い四角を消す
fig1 = fig1.replace(/<rect [^>]*width="6" height="19" fill="#fff" stroke="none" opacity="0.85"\/><text [^>]*><\/text>/g, '');
const fig2 = Object.entries(Q1PANEL).map(([s, k]) => monthChart({ series: [{ v: k1(q1q[k]) }], yMax: 6, yStep: 1, yLabel: '（千m³/秒）', width: 250, height: 200, title: s })).join('');
const WN = D.world_normals;
const Q1CITY = { 'Ａ': 'バマコ', 'Ｂ': 'トンブクトゥ', 'Ｃ': 'ガヤ' };
const tab1 = `<table class="small"><tr><th></th>${[...Array(12)].map((_, i) => `<th>${i + 1}月</th>`).join('')}<th>年</th></tr>
${Object.entries(Q1CITY).map(([k, c]) => { const p = WN[c].months.map((m) => m.prcp_mm); return `<tr><th>${k}の付近</th>${p.map((v) => `<td>${Math.round(v)}</td>`).join('')}<td>${Math.round(p.reduce((x, y) => x + y, 0))}</td></tr>`; }).join('')}</table>`;

// ---------- 問2 ナイル川（アスワン） ----------
const asPre = clim(1487, 1930, 1962), asPost = clim(1487, 1971, 1984);
const blue = clim(1225, 1930, 1962), white = clim(1226, 1930, 1962), atb = clim(1522, 1930, 1962);
const fig3 = monthChart({
  series: [{ v: k1(asPre), name: 'サ' }, { v: k1(asPost), name: 'シ', open: true, dash: '5 3' }],
  yMax: 9, yStep: 1, yLabel: '（千m³/秒）', width: 420, height: 250, legendPos: [76, 34],
});
const fig4 = monthChart({
  series: [{ v: k1(blue), name: '青ナイル川（ハルツーム）' }, { v: k1(white), name: '白ナイル川（マラカル）', open: true, dash: '5 3' }, { v: k1(atb), name: 'アトバラ川（河口付近）', sq: true, dash: '1.5 2.5' }],
  yMax: 7, yStep: 1, yLabel: '（千m³/秒）', width: 420, height: 250, legendPos: [76, 34],
});

// ---------- 問3 ライン川と日本の河川 ----------
const basel = clim(742, 1965, 1984), rees = clim(745, 1965, 1984);
const ishi = clim(173, 1965, 1984), chik = clim(168, 1965, 1984);
const fig5a = monthChart({
  series: [{ v: k1(rees), name: 'レース（下流）' }, { v: k1(basel), name: 'バーゼル（上流）', open: true, dash: '5 3' }],
  yMax: 3.5, yStep: 0.5, minor: 0.25, yLabel: '（千m³/秒）', width: 360, height: 280, title: 'ライン川', legendPos: [200, 226], fmt: (v) => v.toFixed(1),
});
const fig5b = monthChart({
  series: [{ v: ishi, name: '石狩川（石狩大橋）' }, { v: chik, name: '筑後川（瀬ノ下）', open: true, dash: '5 3' }],
  yMax: 1200, yStep: 200, minor: 100, yLabel: '（m³/秒）', width: 360, height: 280, title: '日本の河川', legendPos: [170, 52],
});
const f2 = (v) => (v / 1000).toFixed(2);
const nm = (st, col) => D.normals[st].months.map((r) => r[col]);
const asaT = nm('旭川', 4), asaP = nm('旭川', 3), hitaT = nm('日田', 4), hitaP = nm('日田', 3);
const tab2 = `<table class="small"><tr><th></th><th></th>${[...Array(12)].map((_, i) => `<th>${i + 1}月</th>`).join('')}</tr>
<tr><th rowspan="2">旭川</th><th>気温（℃）</th>${asaT.map((v) => `<td>${v.toFixed(1)}</td>`).join('')}</tr>
<tr><th>降水量（mm）</th>${asaP.map((v) => `<td>${Math.round(v)}</td>`).join('')}</tr>
<tr><th rowspan="2">日田</th><th>気温（℃）</th>${hitaT.map((v) => `<td>${v.toFixed(1)}</td>`).join('')}</tr>
<tr><th>降水量（mm）</th>${hitaP.map((v) => `<td>${Math.round(v)}</td>`).join('')}</tr></table>`;

// ---------- 問4 筑後川の3本の断面 ----------
// J=ア, L=イ, K=ウ（正解 ②）
const Q4PANEL = { 'ア': 'J', 'イ': 'L', 'ウ': 'K' };
function profSvg(key, title) {
  const p = PROF[key];
  const width = 250, height = 200, L = 40, R = 10, T = 30, B = 32, yMax = 80;
  const w = width - L - R, h = height - T - B;
  const x = (i) => L + (i / (p.h.length - 1)) * w, y = (v) => T + h - (v / yMax) * h;
  let o = svgOpen(width, height) + txt(width / 2, 18, title, { size: 15, bold: true });
  for (let v = 0; v <= yMax; v += 10) o += `<line x1="${L}" y1="${y(v)}" x2="${L + w}" y2="${y(v)}" stroke="${v ? '#ddd' : '#000'}"/>` + txt(L - 5, y(v) + 4, v, { size: 10, anchor: 'end' });
  for (let km = 0; km <= 9; km += 3) { const xx = L + (km / p.km) * w; o += `<line x1="${xx}" y1="${T + h}" x2="${xx}" y2="${T + h + 4}" stroke="#000"/>` + txt(xx, T + h + 15, km, { size: 10 }); }
  o += txt(L + w, T + h + 28, '南端からの距離（km）', { size: 10, anchor: 'end' });
  o += txt(4, T - 5, '（m）', { size: 10, anchor: 'start' });
  o += `<polygon points="${L},${y(0)} ${p.h.map((v, i) => `${x(i).toFixed(1)},${y(Math.min(v, yMax)).toFixed(1)}`).join(' ')} ${L + w},${y(0)}" fill="#bbb" stroke="#000" stroke-width="1.2"/>`;
  o += txt(L + 4, T + 12, '南', { size: 11, anchor: 'start' }) + txt(L + w - 4, T + 12, '北', { size: 11, anchor: 'end' });
  o += `<rect x="${L}" y="${T}" width="${w}" height="${h}" fill="none" stroke="#000"/>`;
  return o + '</svg>';
}
const fig7 = Object.entries(Q4PANEL).map(([s, k]) => profSvg(k, s)).join('');

// ---------- 問5 2015年9月 関東・東北豪雨の1時間降水量 ----------
// サ=下妻, シ=今市, ス=宇都宮。問うのは宇都宮（正解 ⑤＝ス・Ｐ）
const H = D.hourly2015_09;
const hours = []; for (const d of [9, 10]) for (let h = 1; h <= 24; h++) hours.push(`${d}-${h}`);
const hv = (st) => hours.map((k) => parseFloat(H[st].prcp_mm[k]));
function rainSvg(vals, title) {
  const width = 620, height = 180, L = 44, R = 10, T = 26, B = 34, yMax = 60;
  const w = width - L - R, h = height - T - B, bw = w / vals.length;
  const y = (v) => T + h - (v / yMax) * h;
  let o = svgOpen(width, height) + txt(L, 17, title, { size: 15, bold: true, anchor: 'start' });
  for (let v = 0; v <= yMax; v += 20) o += `<line x1="${L}" y1="${y(v)}" x2="${L + w}" y2="${y(v)}" stroke="${v ? '#ddd' : '#000'}"/>` + txt(L - 5, y(v) + 4, v, { size: 10, anchor: 'end' });
  vals.forEach((v, i) => { if (v > 0) o += `<rect x="${(L + i * bw + 1).toFixed(1)}" y="${y(v).toFixed(1)}" width="${(bw - 2).toFixed(1)}" height="${(y(0) - y(v)).toFixed(1)}" fill="#555"/>`; });
  for (let i = 0; i <= vals.length; i += 6) {
    const xx = L + i * bw;
    o += `<line x1="${xx}" y1="${T + h}" x2="${xx}" y2="${T + h + 4}" stroke="#000"/>` + txt(xx, T + h + 15, `${i % 24}時`, { size: 10 });
  }
  o += txt(L + 12 * bw, T + h + 30, '9月9日', { size: 11 }) + txt(L + 36 * bw, T + h + 30, '9月10日', { size: 11 });
  o += `<line x1="${L + 24 * bw}" y1="${T}" x2="${L + 24 * bw}" y2="${T + h + 20}" stroke="#000" stroke-width="1"/>`;
  // 決壊（10日12時50分ごろ）
  const xb = L + (24 + 12 + 50 / 60) * bw;
  o += `<line x1="${xb}" y1="${T}" x2="${xb}" y2="${T + h}" stroke="#000" stroke-width="1.4" stroke-dasharray="4 3"/>` + txt(xb + 4, T + 12, '決壊', { size: 11, anchor: 'start' });
  o += txt(4, T - 4, '（mm）', { size: 10, anchor: 'start' });
  o += `<rect x="${L}" y="${T}" width="${w}" height="${h}" fill="none" stroke="#000"/>`;
  return o + '</svg>';
}
const Q5PANEL = { 'サ': '下妻', 'シ': '今市', 'ス': '宇都宮' };
const fig9 = Object.entries(Q5PANEL).map(([k, st]) => rainSvg(hv(st), k)).join('');

// ---------- 問6 常総市付近 ----------
// カ=氾濫平野（12.3m）, キ=後背低地（14.4m）, ク=自然堤防（14.4m）。ア=カ, イ=キ, ウ=ク（正解 ①）
const one = (o) => { const k = Object.keys(o); if (k.length !== 1) throw new Error('not uniform ' + JSON.stringify(o)); return k[0]; };
const Q6ROW = { 'ア': 'カ', 'イ': 'キ', 'ウ': 'ク' };
const tab3 = tbl(['', '想定される最大の浸水深', '浸水継続時間'], Object.entries(Q6ROW).map(([s, p]) => [s, one(P6[p].depth), one(P6[p].duration)]));

const P = `
<h1>第3問　河川と平野の地形・水害（配点 21）</h1>
<p class="meta">解答番号 9 〜 14 ／ 目標 12分 ／ 通し演習12</p>
<p class="lead">河川と平野の地形や水害に関する次の問い（問1〜6）に答えよ。</p>

<section>
<p><span class="q">問1</span>　次の図1中のＡ〜Ｃは、西アフリカを流れるニジェール川の流量の観測地点を示したものであり、図2中のア〜ウは、Ａ〜Ｃのいずれかの地点における月平均流量を示したものである。また、表1は、Ａ〜Ｃのそれぞれの付近にある都市の月降水量の平年値を示したものである。Ａ〜Ｃとア〜ウとの正しい組合せを、下の①〜⑥のうちから一つ選べ。${mark(9)}</p>
<p class="figtitle">図1</p>
${fig1}
<p class="src">太線はニジェール川。Natural Earth により作成。</p>
<p class="figtitle">図2</p>
<div class="row">${fig2}</div>
<p class="src">1953〜1979年のうち、3地点とも欠測のない19年間の各月の平均値。RivDIS（UNESCO）により作成。</p>
<p class="figtitle">表1</p>
${tab1}
<p class="src">単位はmm。1991〜2020年の平年値。Ａの付近はバマコ、Ｂの付近はトンブクトゥ、Ｃの付近はガヤ。気象庁の資料により作成。</p>
${choices(['Ａ', 'Ｂ', 'Ｃ'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問2</span>　次の図3中のサとシは、ナイル川下流のアスワンにおける月平均流量を、1930〜1962年と1971〜1984年のいずれかの期間について示したものである。また、図4は、ナイル川の3つの支流の月平均流量を、1930〜1962年について示したものである。アスワン・ハイダムは1970年に完成した。図3と図4から読み取れることがらとその背景について述べた文として最も適当なものを、下の①〜④のうちから一つ選べ。${mark(10)}</p>
<p class="figtitle">図3</p>
${fig3}
<p class="figtitle">図4</p>
${fig4}
<p class="src">青ナイル川と白ナイル川はハルツームで合流し、その下流でアトバラ川が合流する。アトバラ川の合流点より下流には、ほかに流量の多い支流はない。<br>年平均流量（千m³/秒）：サ ${f2(mean(asPre))}、シ ${f2(mean(asPost))}、青ナイル川 ${f2(mean(blue))}、白ナイル川 ${f2(mean(white))}、アトバラ川 ${f2(mean(atb))}。RivDIS（UNESCO）により作成。</p>
<ol class="opts">
<li>①　ダム完成前の9月には、アスワンの流量は、青ナイル川と白ナイル川の流量の合計を下回っていた。合流点からアスワンまで砂漠の中を流れる間に、多くの水が蒸発したためである。</li>
<li>②　ダム完成前のアスワンの年平均流量は、3つの支流の年平均流量の合計とほぼ等しく、そのうち約半分を白ナイル川が占めていた。白ナイル川は赤道付近の多雨地域に発し、1年を通して流量が安定しているためである。</li>
<li>③　ダム完成前の3〜5月には、アスワンの流量に対して青ナイル川の流量は3割に満たず、アトバラ川はほとんど流れていなかった。年平均流量では青ナイル川が白ナイル川の約2倍あるが、乾季のナイル川の流れを主に支えていたのは白ナイル川であった。</li>
<li>④　ダム完成後のアスワンで流量が最も多くなるのは7月であり、図4で青ナイル川の流量が急増する時期と重なる。エチオピア高原の雨季の増水が、ダム湖を通ってそのまま下流に流れ下っているためである。</li>
</ol>
</section>

<section>
<p><span class="q">問3</span>　河川の流量の季節変化は、流域の気候によって異なる。次の図5は、ヨーロッパのライン川の上流にあるバーゼル（スイス）と下流にあるレース（ドイツ西部）、日本の石狩川と筑後川の観測地点について、1965〜1984年の月平均流量を示したものである。また、表2は、石狩川の流域にある旭川と、筑後川の流域にある日田の月平均気温と月降水量の平年値を示したものである。図5と表2について述べた下の文章中の下線部①〜④のうちから、<b>適当でないもの</b>を一つ選べ。${mark(11)}</p>
<p class="figtitle">図5</p>
<div class="row">${fig5a}${fig5b}</div>
<p class="src">RivDIS（UNESCO）により作成。</p>
<p class="figtitle">表2</p>
${tab2}
<p class="src">1991〜2020年の平年値。気象庁の資料により作成。</p>
<div class="memo">ライン川のバーゼルでは、①<u>6月の流量が1月の約2倍になる。これは、アルプス山脈に積もった雪や氷河が、気温の上昇とともに融けるためである</u>。一方、下流のレースでは、②<u>流量が最も多いのは冬から春先で、夏から秋には少なくなる。ただし6〜11月には、どの月も、レースの流量の半分以上を、バーゼルより上流の流域から流れてきた水が占めている</u>。<br>
日本の河川では、石狩川は、③<u>4月の流量が最も多く、3月の約4倍になる。旭川では4月の降水量は3月より少ないが、月平均気温が4月に0℃を上回るので、冬の間に積もった雪が一気に融けて川に流れ込むためである</u>。筑後川は、④<u>7月の流量が最も多く、6月の約1.5倍になる。日田の7月の降水量は6月よりわずかに多い程度であるが、6月から続く梅雨の雨で流域の土壌が水を多く含んだ状態になっているため、7月には降った雨のうち川に流れ出す割合が大きくなると考えられる</u>。</div>
</section>

<section>
<p><span class="q">問4</span>　次の図6は、九州北部を流れる筑後川の中流から下流にかけての地形分類図であり、図7中のア〜ウは、図6中の線Ｊ〜Ｌのいずれかに沿った地形断面を、南端からの距離で示したものである。Ｊ〜Ｌとア〜ウとの正しい組合せを、下の①〜⑥のうちから一つ選べ。${mark(12)}</p>
<p class="figtitle">図6</p>
${img('q4_map.png')}
${legend(LEG4, ['山地斜面等', '台地･段丘', '扇状地', '自然堤防', '氾濫平野・海岸平野', '旧河道', '水部'])}
<p class="src">白い部分は地形分類のデータがない範囲。国土地理院の地形分類（治水地形分類図）により作成。</p>
<p class="figtitle sep">図7</p>
<div class="row">${fig7}</div>
<p class="src">線Ｊ〜Ｌの長さはいずれも約9.4km。国土地理院の標高データにより作成。</p>
${choices(['Ｊ', 'Ｋ', 'Ｌ'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問5</span>　2015年9月、関東地方では台風から変わった低気圧に向かって湿った空気が流れ込み、南北に連なる雨雲が同じ地域にかかり続けた。この大雨で、10日の昼ごろ、鬼怒川の堤防が茨城県常総市で決壊した。次の図8は、鬼怒川流域とその周辺の気象観測所における9月9日〜10日の降水量の合計を示したものであり、図9中のサ〜スは、図8中の今市・宇都宮・下妻のいずれかにおける同じ期間の1時間降水量を示したものである。宇都宮に該当する記号と、鬼怒川下流の堤防が決壊した主な理由について述べた下の文Ｐ・Ｑとの組合せとして最も適当なものを、下の①〜⑥のうちから一つ選べ。${mark(13)}</p>
<p class="figtitle">図8</p>
${img('q5_map.png', 80)}
<p class="src">降水量の合計は9日と10日の日降水量の和。欠測のある観測所は示していない。気象庁の資料、地理院地図（淡色地図・陰影起伏図）により作成。</p>
<p class="figtitle">図9</p>
${fig9}
<p class="src">横軸の時刻は、その時刻までの1時間を示す。破線は堤防が決壊した時刻（10日12時50分ごろ）。気象庁の資料により作成。</p>
<p>Ｐ　決壊地点より上流の流域に長い時間降り続いた大量の雨が、時間をかけて下流に流れ下ってきたため。<br>
Ｑ　決壊地点に近い下流の地域でも、2日間の降水量が上流の今市と同じくらいに達し、その雨水が決壊地点の付近で川に集まったため。</p>
${choices(['宇都宮', '理由'], [['サ', 'サ', 'シ', 'シ', 'ス', 'ス'], ['Ｐ', 'Ｑ', 'Ｐ', 'Ｑ', 'Ｐ', 'Ｑ']])}
</section>

<section>
<p><span class="q">問6</span>　問5の大雨で浸水した常総市付近について、ハザードマップを調べた。次の図10は、鬼怒川と小貝川にはさまれた低地とその周辺の地形分類図と標高を示したものであり、表3中のア〜ウは、図10中の地点カ〜クのいずれかについて、洪水浸水想定区域図（想定最大規模）から読み取った浸水深と浸水継続時間を示したものである。カ〜クとア〜ウとの正しい組合せを、下の①〜⑥のうちから一つ選べ。${mark(14)}</p>
<p class="figtitle">図10</p>
<div class="row"><figure>${img('q6_lf.png')}<figcaption>地形分類</figcaption></figure><figure>${img('q6_dem.png')}<figcaption>標高</figcaption></figure></div>
<p class="legh">地形分類の凡例</p>
${legend(LEG6, ['台地･段丘', '崖･段丘崖', '自然堤防', '砂州・砂丘', '氾濫平野・海岸平野', '後背低地･湿地', '凹地・浅い谷', '旧河道', '水部', '旧水部'])}
<p class="legh">標高の凡例</p>
<div class="leg">${[['#2b5d8c', '12m未満'], ['#79acd6', '12〜14m'], ['#b5dba0', '14〜16m'], ['#f2e38a', '16〜18m'], ['#e8a95b', '18〜20m'], ['#a8653a', '20m以上']].map(([c, t]) => `<span><i style="background:${c}"></i>${t}</span>`).join('')}</div>
<p class="src">図の西寄りを流れるのが鬼怒川、東寄りを流れるのが小貝川。国土地理院の地形分類（治水地形分類図）・標高データ（5mメッシュ）により作成。</p>
<p class="figtitle">表3</p>
${tab3}
<p class="src">浸水継続時間は、浸水深が50cm以上の状態が続く時間。国土交通省・都道府県の洪水浸水想定区域図（重ねるハザードマップ）により作成。</p>
${choices(['カ', 'キ', 'ク'], perm3('ア', 'イ', 'ウ'))}
</section>
<p class="src" style="margin-top:32px">流量：RivDIS v1.1（Vörösmarty ほか、UNESCO／ORNL DAAC）。気象：気象庁「過去の気象データ」「世界の主な地点の平年値」（2026年12月取得）。河川の流路：Natural Earth。地形分類・標高・ハザードマップ：国土地理院（地理院タイル、重ねるハザードマップ）。世界地図：Natural Earth。</p>`;

const html = `<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>通し演習12 第3問 河川と平野</title>
${style}
<style>u{text-decoration:none;border-bottom:1.5px solid #000}
.leg{display:flex;flex-wrap:wrap;gap:4px 14px;justify-content:center;font-size:12px;margin:4px 0}
.leg i{display:inline-block;width:18px;height:12px;border:1px solid #000;margin-right:4px;vertical-align:-1px}
table.small{font-size:12px}table.small td,table.small th{padding:2px 4px}
.row figure{margin:0 4px;flex:0 0 47%}.row figure img{margin:0 auto;width:100%}
.figtitle.sep{margin-top:36px;padding-top:12px;border-top:1px dashed #bbb}
.memo u{line-height:2}
.legh{text-align:center;font-size:12px;margin:8px 0 0;font-weight:bold}
ol.opts li{line-height:1.7}
</style>
</head><body><main>${P}</main></body></html>`;
writeFileSync(outDir + 'index.html', html);
console.log('wrote', (html.length / 1024).toFixed(0), 'KB');

// 解説用の数値
const r2 = (a) => a.map((v) => v.toFixed(2)).join(' ');
const r0 = (a) => a.map((v) => Math.round(v)).join(' ');
console.log('Q1 years', Q1YEARS.length, Q1YEARS.join(',')); for (const k of 'ABC') console.log('Q1', k, r0(q1q[k]), 'mean', Math.round(mean(q1q[k])));
console.log('Q1 fig1 KB', (fig1.length / 1024).toFixed(0));
console.log('Q2 pre', r0(asPre), 'mean', Math.round(mean(asPre)), '| post', r0(asPost), 'mean', Math.round(mean(asPost)));
console.log('Q2 blue', r0(blue), Math.round(mean(blue)), '| white', r0(white), Math.round(mean(white)), '| atbara', r0(atb), Math.round(mean(atb)));
console.log('Q3 basel', r0(basel), Math.round(mean(basel)), '| rees', r0(rees), Math.round(mean(rees)));
console.log('Q3 ishi', r0(ishi), Math.round(mean(ishi)), '| chik', r0(chik), Math.round(mean(chik)));
for (const st of ['今市', '宇都宮', '下妻']) { const v = hv(st); console.log('Q5', st, 'sum', v.reduce((a, b) => a + b, 0), 'max', Math.max(...v)); }
console.log('Q6', JSON.stringify(P6));
