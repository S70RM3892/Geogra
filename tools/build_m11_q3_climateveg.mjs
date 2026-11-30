// 通し演習11 第3問 気候と植生・土壌 — World Bank・日本統計年鑑（気象庁平年値、耕地面積）・天文計算・地理院標高で作成
// データは tools/build_m11_q3_climateveg_data.py が tools/data/m11_q3_climateveg.json と tools/data/m11_q3/*.png に作る。
import { writeFileSync, readFileSync, mkdirSync } from 'node:fs';
import { map } from './figs.mjs';
const here = new URL('.', import.meta.url).pathname;
const style = readFileSync(here + 'page_style.html', 'utf-8');
const outDir = new URL('../practice/m11_q3_climateveg/', import.meta.url).pathname;
mkdirSync(outDir, { recursive: true });
const D = JSON.parse(readFileSync(here + 'data/m11_q3_climateveg.json', 'utf-8'));
const FONT = `font-family="'Hiragino Mincho ProN','Yu Mincho','IPAMincho',serif"`;
const nums = ['①', '②', '③', '④', '⑤', '⑥'];
const choices = (head, rows) => {
  let t = `<table class="ch"><tr><th></th>${rows[0].map((_, i) => `<th>${nums[i]}</th>`).join('')}</tr>`;
  head.forEach((h, r) => { t += `<tr><th>${h}</th>${rows[r].map((c) => `<td>${c}</td>`).join('')}</tr>`; });
  return t + '</table>';
};
const perm3 = (a, b, c) => [[a, a, b, b, c, c], [b, c, a, c, a, b], [c, b, c, a, b, a]];
const two2 = (h1, a, h2, b) => choices([h1, h2], [[a[0], a[0], a[1], a[1]], [b[0], b[1], b[0], b[1]]]);
const two3 = (h1, a, h2, b) => choices([h1, h2], [[a[0], a[0], a[0], a[1], a[1], a[1]], [b[0], b[1], b[2], b[0], b[1], b[2]]]);
const mark = (n) => `<span class="mark">${n}</span>`;
const tbl = (head, rows) => `<table><tr>${head.map((h) => `<th>${h}</th>`).join('')}</tr>${rows.map((r) => `<tr>${r.map((c, i) => (i === 0 ? `<th>${c}</th>` : `<td>${c}</td>`)).join('')}</tr>`).join('')}</table>`;
const f1 = (x) => Number(x).toFixed(1);
const f0 = (x) => Math.round(Number(x)).toLocaleString('en-US');

// ---------------- 問1 大気上端の日射量 ----------------
function insolChart() {
  const I = D.insolation;
  const width = 580, height = 320, L = 54, R = 96, T = 26, B = 40, yMax = 600;
  const w = width - L - R, h = height - T - B;
  const x = (d) => L + (d / 365) * w, y = (v) => T + h - (v / yMax) * h;
  let s = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}"><rect width="${width}" height="${height}" fill="#fff"/>`;
  for (let v = 0; v <= yMax; v += 100) {
    s += `<line x1="${L}" y1="${y(v)}" x2="${L + w}" y2="${y(v)}" stroke="${v ? '#ccc' : '#000'}" stroke-width="${v ? 0.6 : 1}"/>`;
    s += `<text x="${L - 6}" y="${y(v) + 4}" font-size="11" text-anchor="end" ${FONT}>${v}</text>`;
  }
  s += `<text x="${L - 6}" y="${T - 10}" font-size="11" text-anchor="end" ${FONT}>W/m²</text>`;
  const mStart = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334, 365];
  for (let m = 0; m < 12; m++) {
    s += `<line x1="${x(mStart[m])}" y1="${y(0)}" x2="${x(mStart[m])}" y2="${y(0) + 4}" stroke="#000"/>`;
    s += `<text x="${x((mStart[m] + mStart[m + 1]) / 2)}" y="${y(0) + 16}" font-size="11" text-anchor="middle" ${FONT}>${m + 1}</text>`;
  }
  s += `<text x="${L + w}" y="${y(0) + 32}" font-size="11" text-anchor="end" ${FONT}>（月）</text>`;
  // カ＝北緯70度、キ＝南緯80度、ク＝北緯80度
  const ser = [
    { k: '0', name: '赤道', dash: '', sw: 1.2 },
    { k: '70', name: 'カ', dash: '2 3', sw: 2.2 },
    { k: '-80', name: 'キ', dash: '8 4', sw: 1.8 },
    { k: '80', name: 'ク', dash: '', sw: 2.8 },
  ];
  for (const sr of ser) {
    const v = I[sr.k];
    const pts = v.map((val, i) => `${x(i + 0.5).toFixed(1)},${y(val).toFixed(1)}`).join(' ');
    s += `<polyline points="${pts}" fill="none" stroke="#000" stroke-width="${sr.sw}" stroke-dasharray="${sr.dash}"/>`;
  }
  s += `<rect x="${L}" y="${T}" width="${w}" height="${h}" fill="none" stroke="#000"/>`;
  // 凡例
  const lg = ser.map((sr) => [sr.name, sr.dash, sr.sw]);
  lg.forEach(([n, dash, sw], i) => {
    const yy = T + 18 + i * 22;
    s += `<line x1="${L + w + 8}" y1="${yy}" x2="${L + w + 30}" y2="${yy}" stroke="#000" stroke-width="${sw}" stroke-dasharray="${dash}"/>`;
    s += `<text x="${L + w + 34}" y="${yy + 4}" font-size="12" ${FONT} font-weight="${n.length === 1 ? 'bold' : 'normal'}">${n}</text>`;
  });
  return s + '</svg>';
}

// ---------------- 問2 表 ----------------
const WB = D.wb;
const WC = D.world_cities_1991_2020;
const GH = JSON.parse(readFileSync(here + 'data/m11_q3_ghcn.json', 'utf-8')).cities;
// ア＝ケープタウン、イ＝北京、ウ＝マドリード（アテネは乾燥限界との差が2mmしかなく、出典の年次で判定が変わるので外した）
const q2rows = [['ア', 'ケープタウン'], ['イ', '北京(ペキン)', '北京'], ['ウ', 'マドリード']];
const q2tbl = tbl(['', '最暖月の<br>平均気温（℃）', '最寒月の<br>平均気温（℃）', '年平均気温<br>（℃）', '年降水量<br>（mm）', '4〜9月の<br>降水量の割合（%）'],
  q2rows.map(([lab, c, g]) => [lab, `${f1(WC[c].t_max)}（${WC[c].m_max}月）`, `${f1(WC[c].t_min)}（${WC[c].m_min}月）`, f1(WC[c].t_year), f0(WC[c].p_year), f0(GH[g || c].share_apr_sep)]));
const pairs = ['イ', 'ウ', 'アとイ', 'アとウ', 'イとウ', 'アとイとウ'];
const q2ch = `<table class="ch"><tr>${pairs.map((_, i) => `<th>${nums[i]}</th>`).join('')}</tr><tr>${pairs.map((p) => `<td>${p}</td>`).join('')}</tr></table>`;

// ---------------- 問3 表 ----------------
const q3c = [['バングラデシュ', 'BGD'], ['インドネシア', 'IDN'], ['マレーシア', 'MYS']];
const q3tbl = `<table><tr><th rowspan="2"></th><th rowspan="2">年降水量<br>（mm）</th><th colspan="2">森林の割合（%）</th><th colspan="2">樹園地の割合（%）</th><th rowspan="2">耕地の割合（%）<br>2020年</th><th rowspan="2">人口密度<br>（人/km²）<br>2020年</th></tr>
<tr><th>1990年</th><th>2020年</th><th>1990年</th><th>2020年</th></tr>
${q3c.map(([n, c]) => `<tr><th>${n}</th><td>${f0(WB[c].prcp['2020'])}</td><td>${f1(WB[c].forest['1990'])}</td><td>${f1(WB[c].forest['2020'])}</td><td>${f1(WB[c].perm['1990'])}</td><td>${f1(WB[c].perm['2020'])}</td><td>${f1(WB[c].arable['2020'])}</td><td>${f0(WB[c].dens['2020'])}</td></tr>`).join('')}</table>`;

// ---------------- 問4 WI–CI図と地図 ----------------
const NR = D.normals_1991_2020;
const q4 = { 'ア': '盛岡', 'イ': '山形', 'ウ': '秋田' };
function wiciChart() {
  const width = 600, height = 400, L = 58, R = 16, T = 20, B = 46;
  const x0 = 55, x1 = 235, y0 = -28, y1 = 1.5;
  const w = width - L - R, h = height - T - B;
  const x = (v) => L + ((v - x0) / (x1 - x0)) * w, y = (v) => T + ((y1 - v) / (y1 - y0)) * h;
  let s = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}"><rect width="${width}" height="${height}" fill="#fff"/>`;
  for (let v = 60; v <= x1; v += 20) {
    s += `<line x1="${x(v)}" y1="${T}" x2="${x(v)}" y2="${T + h}" stroke="#e2e2e2" stroke-width="0.6"/>`;
    s += `<text x="${x(v)}" y="${T + h + 15}" font-size="11" text-anchor="middle" ${FONT}>${v}</text>`;
  }
  for (let v = -25; v <= 0; v += 5) {
    s += `<line x1="${L}" y1="${y(v)}" x2="${L + w}" y2="${y(v)}" stroke="#e2e2e2" stroke-width="0.6"/>`;
    s += `<text x="${L - 6}" y="${y(v) + 4}" font-size="11" text-anchor="end" ${FONT}>${v}</text>`;
  }
  s += `<text x="${L + w / 2}" y="${height - 8}" font-size="12" text-anchor="middle" ${FONT}>暖かさの指数（WI）</text>`;
  s += `<text x="14" y="${T + h / 2}" font-size="12" text-anchor="middle" ${FONT} transform="rotate(-90 14 ${T + h / 2})">寒さの指数（CI）</text>`;
  // 境界線
  const thick = 'stroke="#000" stroke-width="1.6"';
  s += `<line x1="${x(85)}" y1="${T}" x2="${x(85)}" y2="${T + h}" ${thick}/>`;
  s += `<line x1="${x(180)}" y1="${T}" x2="${x(180)}" y2="${T + h}" ${thick}/>`;
  s += `<line x1="${x(85)}" y1="${y(-10)}" x2="${x(180)}" y2="${y(-10)}" ${thick} stroke-dasharray="6 3"/>`;
  const zl = (xx, yy, t) => `<text x="${xx}" y="${yy}" font-size="11.5" text-anchor="middle" ${FONT}>${t}</text>`;
  s += zl(x(70), y(-4), '冷温帯の') + zl(x(70), y(-4) + 14, '落葉広葉樹林');
  s += zl(x(160), y(-2.2) + 2, '暖温帯の常緑広葉樹林') ;
  s += zl(x(150), y(-26), '落葉広葉樹林');
  s += zl(x(208), y(-26), '亜熱帯の林');
  // 点
  const hi = Object.values(q4);
  for (const [name, v] of Object.entries(NR)) {
    if (hi.includes(name) || v.wi > x1 || v.ci < y0) continue;
    s += `<circle cx="${x(v.wi)}" cy="${y(v.ci)}" r="3" fill="#9a9a9a"/>`;
  }
  // ラベルの位置（四角の左上の相対位置）。イ（下側）は右下、ウ（上側）は左上に置き、灰色の点と重ねない
  const off = { 'ア': [9, -9], 'イ': [26, 18], 'ウ': [-24, -52] };
  for (const [lab, name] of Object.entries(q4)) {
    const v = NR[name];
    const cx = x(v.wi), cy = y(v.ci);
    s += `<rect x="${cx - 4}" y="${cy - 4}" width="8" height="8" fill="#000"/>`;
  }
  for (const [lab, name] of Object.entries(q4)) {
    const v = NR[name];
    const cx = x(v.wi), cy = y(v.ci);
    const bx = cx + off[lab][0], by = cy + off[lab][1];
    if (lab !== 'ア') s += `<line x1="${cx}" y1="${cy}" x2="${bx + 9.5}" y2="${by + 9}" stroke="#000" stroke-width="0.9"/>`;
    s += `<rect x="${bx}" y="${by}" width="19" height="18" fill="#fff" stroke="#000" stroke-width="0.8"/>`;
    s += `<text x="${bx + 9.5}" y="${by + 14}" font-size="13" text-anchor="middle" ${FONT} font-weight="bold">${lab}</text>`;
  }
  s += `<rect x="${L}" y="${T}" width="${w}" height="${h}" fill="none" stroke="#000"/>`;
  return s + '</svg>';
}
const japanMap = map({ width: 300, height: 360, extent: [[138.4, 36.9], [142.6, 41.7]], rotate: [-140.5, 0], detail: 50,
  points: [{ lon: 140.10, lat: 39.72, label: 'P', dx: -16, dy: 6 }, { lon: 140.34, lat: 38.26, label: 'Q', dx: -16, dy: 6 }, { lon: 141.17, lat: 39.70, label: 'R', dx: 16, dy: 6 }] });

// ---------------- 問5 表 ----------------
// サ＝宮崎県、シ＝千葉県、ス＝高知県。Ｍ＝9〜11月の割合、Ｎ＝6〜8月の割合
const q5 = [['サ', '宮崎', '宮崎県'], ['シ', '千葉', '千葉県'], ['ス', '高知', '高知県']];
const share = (n, ms) => { const p = NR[n].p; return (100 * ms.reduce((a, m) => a + p[m], 0)) / NR[n].p_year; };
const paddy = (pref) => { const c = D.cultivated_2024[pref]; return (100 * c.paddy_ha) / c.total_ha; };
const q5tbl = tbl(['', '年降水量（mm）', 'Ｍ（%）', 'Ｎ（%）', '耕地に占める<br>田の割合（%）'],
  q5.map(([lab, st, pref]) => [lab, f0(NR[st].p_year), f1(share(st, [8, 9, 10])), f1(share(st, [5, 6, 7])), f1(paddy(pref))]));

// ---------------- 問6 富士山の断面 ----------------
const PF = D.fuji_profile.filter((p) => Number.isFinite(p.h));
const dMax = PF[PF.length - 1].d;
const pick = (target) => PF.reduce((a, b) => (Math.abs(b.h - target) < Math.abs(a.h - target) ? b : a));
const ptP = pick(1300), ptQ = pick(2600);
function fujiProfile() {
  const width = 560, height = 260, L = 54, R = 20, T = 20, B = 40, yMax = 4000;
  const w = width - L - R, h = height - T - B;
  // 左を海岸（南南西）、右を山頂にする
  const x = (d) => L + ((dMax - d) / dMax) * w, y = (v) => T + h - (Math.max(0, v) / yMax) * h;
  let s = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}"><rect width="${width}" height="${height}" fill="#fff"/>`;
  for (let v = 0; v <= yMax; v += 500) {
    s += `<line x1="${L}" y1="${y(v)}" x2="${L + w}" y2="${y(v)}" stroke="${v ? (v % 1000 ? '#e6e6e6' : '#bbb') : '#000'}" stroke-width="0.7"/>`;
    s += `<text x="${L - 6}" y="${y(v) + 4}" font-size="11" text-anchor="end" ${FONT}>${v}</text>`;
  }
  s += `<text x="${L - 6}" y="${T - 6}" font-size="11" text-anchor="end" ${FONT}>（m）</text>`;
  s += `<polygon points="${x(dMax)},${y(0)} ${[...PF].reverse().map((p) => `${x(p.d).toFixed(1)},${y(p.h).toFixed(1)}`).join(' ')} ${x(0)},${y(0)}" fill="#bdbdbd" stroke="#000" stroke-width="1"/>`;
  for (const [p, lab] of [[ptP, 'P'], [ptQ, 'Q']]) {
    const cx = x(p.d), cy = y(p.h);
    s += `<circle cx="${cx}" cy="${cy}" r="4.5" fill="#000" stroke="#fff" stroke-width="1.2"/>`;
    s += `<rect x="${cx - 26}" y="${cy - 25}" width="18" height="18" fill="#fff" stroke="#000" stroke-width="0.8"/>`;
    s += `<text x="${cx - 17}" y="${cy - 11}" font-size="13" text-anchor="middle" ${FONT} font-weight="bold">${lab}</text>`;
  }
  s += `<rect x="${L}" y="${T}" width="${w}" height="${h}" fill="none" stroke="#000"/>`;
  s += `<text x="${L}" y="${T + h + 16}" font-size="11" ${FONT}>海岸（南南西）</text>`;
  s += `<text x="${L + w}" y="${T + h + 16}" font-size="11" text-anchor="end" ${FONT}>山頂</text>`;
  s += `<text x="${L + w / 2}" y="${T + h + 32}" font-size="11" text-anchor="middle" ${FONT}>（海岸から山頂までの水平距離は約${Math.round(dMax)}km。高さを強調して表現）</text>`;
  return s + '</svg>';
}
function deg2num(lon, lat, z) {
  const n = 2 ** z;
  return [((lon + 180) / 360) * n, ((1 - Math.asinh(Math.tan((lat * Math.PI) / 180)) / Math.PI) / 2) * n];
}
function fujiMap() {
  const M = D.fuji_map; const [W0, H0] = M.size;
  const sc = D.fuji_map.scale || 1;
  const png = readFileSync(here + 'data/m11_q3/fuji_map.png').toString('base64');
  const [ox, oy] = deg2num(M.w, M.n, M.z);
  const px = (lon, lat) => { const [a, b] = deg2num(lon, lat, M.z); return [(a - ox) * 256 * sc, (b - oy) * 256 * sc]; };
  const Wd = Math.round(W0), Hd = Math.round(H0);
  let s = `<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 ${Wd} ${Hd}" width="${Wd}" height="${Hd}">`;
  s += `<image href="data:image/png;base64,${png}" x="0" y="0" width="${Wd}" height="${Hd}"/>`;
  const a = px(PF[0].lon, PF[0].lat), b = px(PF[PF.length - 1].lon, PF[PF.length - 1].lat);
  s += `<line x1="${a[0]}" y1="${a[1]}" x2="${b[0]}" y2="${b[1]}" stroke="#000" stroke-width="3"/>`;
  for (const [p, lab, dx] of [[ptP, 'P', 14], [ptQ, 'Q', 14]]) {
    const [cx, cy] = px(p.lon, p.lat);
    s += `<circle cx="${cx}" cy="${cy}" r="5" fill="#000" stroke="#fff" stroke-width="1.5"/>`;
    s += `<rect x="${cx + dx - 2}" y="${cy - 10}" width="20" height="20" fill="#fff" stroke="#000"/>`;
    s += `<text x="${cx + dx + 8}" y="${cy + 5}" font-size="15" text-anchor="middle" ${FONT} font-weight="bold">${lab}</text>`;
  }
  // 縮尺（10km）
  const kmPx = (() => { const [x1] = px(M.w, 35.25); const [x2] = px(M.w + 10 / (111 * Math.cos((35.25 * Math.PI) / 180)), 35.25); return x2 - x1; })();
  s += `<rect x="10" y="${Hd - 34}" width="${kmPx + 16}" height="26" fill="#fff" opacity="0.9"/>`;
  s += `<line x1="18" y1="${Hd - 14}" x2="${18 + kmPx}" y2="${Hd - 14}" stroke="#000" stroke-width="3"/>`;
  s += `<text x="${18 + kmPx / 2}" y="${Hd - 19}" font-size="12" text-anchor="middle" ${FONT}>10km</text>`;
  s += `<rect x="0" y="0" width="${Wd}" height="${Hd}" fill="none" stroke="#000"/>`;
  return s + '</svg>';
}
const SZ = NR['静岡'];
const q6tbl = `<table style="font-size:13px"><tr><th>月</th>${[...Array(12)].map((_, i) => `<th>${i + 1}</th>`).join('')}</tr><tr><th>気温（℃）</th>${SZ.t.map((v) => `<td>${f1(v)}</td>`).join('')}</tr></table>`;

const P = `
<h1>第3問　気候と植生・土壌（配点 21）</h1>
<p class="meta">解答番号 9 〜 14 ／ 目標 12分 ／ 通し演習11</p>
<p class="lead">植生や土壌、農地の利用は、気温と降水の組合せに強く影響される。気候と植生・土壌に関する次の問い（問1〜6）に答えよ。</p>

<section>
<p><span class="q">問1</span>　地表が受け取る太陽エネルギーは、緯度と季節によって異なる。次の図1は、大気の上端に達する1日当たりの日射量（日平均値）を、計算によって赤道といくつかの緯度について示したものであり、カ〜クは北緯70度、北緯80度、南緯80度のいずれかである。また、後の文章は、図1から読み取れることがらとその理由について述べたものである。北緯80度に該当する記号と、文章中の空欄ｘに当てはまる文との組合せとして最も適当なものを、後の①〜⑥のうちから一つ選べ。${mark(9)}</p>
<p class="figtitle">図1</p>
${insolChart()}
<p class="src">太陽定数を1361 W/m²として、天文計算により求めた値。</p>
<div class="memo">それぞれの半球の夏至のころの日射量を比べると、南緯80度の方が北緯80度より7%ほど多い。これは、（　ｘ　）からである。</div>
<p>ｘ　ｆ　地球が太陽に最も近づく時期が、南半球の夏に当たる<br>
　　ｇ　南極大陸は標高が高く、日射を吸収・散乱する大気の層が北極付近より薄い</p>
${choices(['北緯80度', 'ｘ'], [['カ', 'カ', 'キ', 'キ', 'ク', 'ク'], ['ｇ', 'ｆ', 'ｇ', 'ｆ', 'ｇ', 'ｆ']])}
</section>

<section>
<p><span class="q">問2</span>　年降水量が同程度でも、気温が高い地域ほど蒸発散がさかんで、植物が利用できる水は少なくなる。そのためケッペンの気候区分では、乾燥気候かどうかを、年平均気温と降水の季節配分から求めた乾燥限界と、年降水量とを比べて判定する。次の表1は、中緯度にある3都市ア〜ウの気温と降水量を示したものであり、後の条件は乾燥限界の求め方を示したものである。表1と条件から判断して、ア〜ウのうち乾燥気候に当たる都市を<b>すべて</b>選んだ組合せとして最も適当なものを、後の①〜⑥のうちから一つ選べ。${mark(10)}</p>
<p class="figtitle">表1</p>
${q2tbl}
<p class="src">（　）内は最暖月・最寒月。気温と年降水量は1991〜2020年の平均値で、総務省統計局『世界の統計2026』による。4〜9月の降水量の割合は、NOAA（アメリカ海洋大気庁）GHCN-Dailyの日降水量から求めた1991〜2020年の値で、欠測の少ない月の平均による。</p>
<div class="memo"><b>条件</b>　年平均気温を t（℃）として、乾燥限界 r（mm）を次のように求め、年降水量が r に満たない場合を乾燥気候とする。<br>
・年降水量の70%以上が夏の半年に降る場合：r＝20(t＋14)<br>
・年降水量の70%以上が冬の半年に降る場合：r＝20t<br>
・それ以外の場合：r＝20(t＋7)<br>
夏の半年は、北半球では4〜9月、南半球では10〜3月とする。</div>
${q2ch}
</section>

<section>
<p><span class="q">問3</span>　次の表2は、熱帯に位置する3か国について、年降水量と土地利用などを示したものである。表2から読み取れることがらとその背景について述べた後の文章中の下線部①〜④のうちから、<b>適当でないもの</b>を一つ選べ。${mark(11)}</p>
<p class="figtitle">表2</p>
${q3tbl}
<p class="src">年降水量は長期の平均値。割合と人口密度は、いずれも陸地面積（湖や河川などの内水面を除く）に対する値。樹園地は、油やし、ゴム、果樹など、植え替えずに何年も収穫を続ける作物の土地。耕地は一年生の作物を栽培する土地で、樹園地を含まない。World Bank資料（FAOの統計）により作成。</p>
<div class="memo">表2の3か国は、いずれも年降水量が2,600mmを超える熱帯の国であるが、土地利用は大きく異なる。1990年から2020年にかけての変化をみると、①<u>マレーシアでは樹園地の割合の上昇幅が森林の割合の低下幅を上回ったが、インドネシアでは森林の割合の低下幅が樹園地の割合の上昇幅を大きく上回った</u>。両国の熱帯林の下に広がる赤色の土壌は、高温多雨のもとで養分が流出しやすく、一般にやせている。マレーシアでは、植え替えずに長く収穫できる油やしやゴムなどの樹木作物が広く栽培され、②<u>2020年の樹園地の割合は耕地の割合の7倍以上である</u>。一方、バングラデシュは、③<u>人口密度が3か国の中で飛び抜けて高いため、人口1人当たりの耕地の面積も3か国の中で最も小さい</u>。ただし、国土の大部分は大河川の運ぶ土砂が堆積した低地であり、④<u>耕地と樹園地を合わせた割合は陸地面積の3分の2を超え、森林の割合は3か国の中で最も低い</u>。</div>
</section>

<section>
<p><span class="q">問4</span>　日本の自然植生の分布を説明する指標に、暖かさの指数（WI）と寒さの指数（CI）がある。WIは、月平均気温が5℃を上回る月について「月平均気温−5」を1年分合計した値、CIは、月平均気温が5℃を下回る月について「月平均気温−5」を1年分合計した値（0以下）である。次の図2は、日本の各都道府県を代表する47の気象台について、平年値から求めたWIとCIを示したものであり、図中の境界線は、それぞれの指標によって推定される自然植生の範囲を示している。図2中のア〜ウは、図3中の地点P〜Rのいずれかにある気象台である。P〜Rとア〜ウとの正しい組合せを、後の①〜⑥のうちから一つ選べ。${mark(12)}</p>
<div class="row"><div><p class="figtitle">図2</p>${wiciChart()}</div></div>
<p class="src">平年値は1991〜2020年。気象庁の資料により作成。<br>WIが85〜180でも、CIが−10を下回る地域では、冬の寒さのため常緑広葉樹（照葉樹）が育ちにくく、落葉広葉樹林が広がるとされる。</p>
<div class="row"><div><p class="figtitle">図3</p>${japanMap}</div></div>
${choices(['P', 'Q', 'R'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問5</span>　次の表3は、太平洋に面する千葉県、高知県、宮崎県のいずれかであるサ〜スについて、県庁所在地の気象台の降水量と、県の耕地に占める田の割合を示したものである。表3中のＭとＮは、年降水量に占める6〜8月の降水量の割合と、9〜11月の降水量の割合のいずれかである。6〜8月の割合に該当する記号と、宮崎県に該当する記号との組合せとして最も適当なものを、後の①〜⑥のうちから一つ選べ。${mark(13)}</p>
<p class="figtitle">表3</p>
${q5tbl}
<p class="src">降水量は1991〜2020年の平年値。田の割合は2024年。耕地は田と畑（樹園地・牧草地を含む）からなる。<br>『日本統計年鑑』（資料は気象庁、農林水産省）により作成。</p>
${two3('6〜8月の割合', ['Ｍ', 'Ｎ'], '宮崎県', ['サ', 'シ', 'ス'])}
</section>

<section>
<p><span class="q">問6</span>　高い山では、高さによって気候と植生が変わる。次の図4は富士山の南斜面の地形の断面を、図5はその断面の位置を示したものである。また、表4は、富士山の南にある静岡の気象台の月平均気温（平年値）である。気温は高さ100mにつき0.6℃低くなり、静岡の気象台の標高は0mとみなして、図4中の地点ＰとＱの月平均気温を推定した。推定した気温から判断したことがらについて述べた後の文章中の空欄ｘとｙに当てはまる語句の組合せとして最も適当なものを、後の①〜④のうちから一つ選べ。なお、暖かさの指数（WI）は問4と同じものであり、WIが15〜45の地域は亜寒帯の針葉樹林、45〜85の地域は冷温帯の落葉広葉樹林、85〜180の地域は暖温帯の常緑広葉樹林が自然植生になるとする。また、ケッペンの気候区分では、最暖月の平均気温が10℃以上で最寒月の平均気温が−3℃未満の気候を亜寒帯（D）、最暖月の平均気温が0℃以上10℃未満の気候を寒帯のツンドラ気候（ET）とする。${mark(14)}</p>
<p class="figtitle">図4</p>
${fujiProfile()}
<p class="src">地理院タイル（標高）により作成。</p>
<p class="figtitle">図5</p>${fujiMap()}
<p class="src">上が北。地理院タイル（陰影起伏図）に線を加えて作成。</p>
<p class="figtitle">表4　静岡の月平均気温</p>${q6tbl}
<p class="src">1991〜2020年の平年値。気象庁の資料により作成。</p>
<div class="memo">地点ＰのWIから推定される自然植生は（　ｘ　）である。また、地点Ｑのケッペンの気候区分は（　ｙ　）である。</div>
<p>ｘ　ｆ　冷温帯の落葉広葉樹林　　ｇ　亜寒帯の針葉樹林<br>ｙ　ｈ　寒帯のツンドラ気候（ET）　　ｉ　亜寒帯（D）</p>
${two2('ｘ', ['ｆ', 'ｇ'], 'ｙ', ['ｈ', 'ｉ'])}
</section>
<p class="src" style="margin-top:32px">出典：World Bank, World Development Indicators（2026年11月取得）。NOAA GHCN-Daily（2026年11月取得）。総務省統計局『世界の統計2026』表1-4、『日本統計年鑑 令和8年』表1-10・表8-6（資料は気象庁、農林水産省）。地理院タイル（標高・陰影起伏図）。地図：Natural Earth（world-atlas）。日射量は天文計算による。</p>`;

const html = `<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>通し演習11 第3問 気候と植生</title>
${style}
<style>u{text-decoration:none;border-bottom:1.5px solid #000}.row>div{min-width:0}</style>
</head><body><main>${P}</main></body></html>`;
writeFileSync(outDir + 'index.html', html);
console.log('wrote', (html.length / 1024).toFixed(0), 'KB', 'P', ptP, 'Q', ptQ, 'dMax', dMax);
