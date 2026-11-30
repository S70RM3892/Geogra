// 通し演習11 第1問 国際観光と生活文化 — World Bank API と出入国管理統計のデータで作成
// データは tools/build_m11_q1_tourism_data.py で取得した tools/data/m11_q1_tourism.json
import { writeFileSync, readFileSync, mkdirSync } from 'node:fs';
import { map } from './figs.mjs';
const here = new URL('.', import.meta.url).pathname;
const style = readFileSync(here + 'page_style.html', 'utf-8');
const outDir = new URL('../practice/m11_q1_tourism/', import.meta.url).pathname;
mkdirSync(outDir, { recursive: true });
const DATA = JSON.parse(readFileSync(here + 'data/m11_q1_tourism.json', 'utf-8'));
const W = DATA.wb, MOJ = DATA.moj2024_short_stay;
const nums = ['①', '②', '③', '④', '⑤', '⑥'];
const FONT = `font-family="'Hiragino Mincho ProN','Yu Mincho','IPAMincho',serif"`;
const choices = (head, rows) => {
  let t = `<table class="ch"><tr><th></th>${rows[0].map((_, i) => `<th>${nums[i]}</th>`).join('')}</tr>`;
  head.forEach((h, r) => { t += `<tr><th>${h}</th>${rows[r].map((c) => `<td>${c}</td>`).join('')}</tr>`; });
  return t + '</table>';
};
const perm3 = (a, b, c) => [[a, a, b, b, c, c], [b, c, a, c, a, b], [c, b, c, a, b, a]];
const two2 = (h1, a, h2, b) => choices([h1, h2], [[a[0], a[0], a[1], a[1]], [b[0], b[1], b[0], b[1]]]);
const mark = (n) => `<span class="mark">${n}</span>`;
const g = (c, k, y) => { const x = W[c]?.[k]?.[String(y)]; if (x == null) throw new Error(`missing ${c} ${k} ${y}`); return x; };
const fmt = (n) => Math.round(n).toLocaleString('en-US');
const Y = 2019;

// ---------- 問1: 地図＋表 ----------
// 地図の記号: A=イタリア, B=韓国, C=メキシコ ／ 表の記号: ア=韓国, イ=イタリア, ウ=メキシコ
const fig1 = map({
  width: 600, height: 300, rotate: [-150, 0], detail: 110,
  shaded: [
    { id: '380', fill: '#444', label: 'A', at: [4, 37] },
    { id: '410', fill: '#444', label: 'B', at: [119, 33] },
    { id: '484', fill: '#444', label: 'C', at: [-114, 18] },
  ],
});
const q1rows = [['日本', 'JPN'], ['ア', 'KOR'], ['イ', 'ITA'], ['ウ', 'MEX']];
const table1 = `<table>
<tr><th></th><th>国際観光客数<br>（百万人）</th><th>観光収入<br>（億ドル）</th><th>出国者数<br>（百万人）</th><th>観光支出<br>（億ドル）</th></tr>
${q1rows.map(([n, c]) => `<tr><th>${n}</th><td>${(g(c, 'ST.INT.ARVL', Y) / 1e6).toFixed(1)}</td><td>${fmt(g(c, 'ST.INT.RCPT.CD', Y) / 1e8)}</td><td>${(g(c, 'ST.INT.DPRT', Y) / 1e6).toFixed(1)}</td><td>${fmt(g(c, 'ST.INT.XPND.CD', Y) / 1e8)}</td></tr>`).join('\n')}
</table>`;

// ---------- 問2: 月別の入国者の割合 ----------
// ア=タイ, イ=インドネシア, ウ=オーストラリア
const share = (arr) => { const t = arr.reduce((a, b) => a + b, 0); return arr.map((v) => (v / t) * 100); };
const ref = share(MOJ['総数']);
function monthChart(title, vals) {
  const width = 250, height = 210, L = 34, R = 8, T = 26, B = 30, yMax = 18;
  const w = width - L - R, h = height - T - B;
  const X = (i) => L + ((i + 0.5) / 12) * w, Yp = (v) => T + h - (v / yMax) * h;
  let s = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}"><rect width="${width}" height="${height}" fill="#fff"/>`;
  s += `<text x="${L + w / 2}" y="17" font-size="15" font-weight="bold" text-anchor="middle" ${FONT}>${title}</text>`;
  for (let v = 0; v <= yMax; v += 3) {
    s += `<line x1="${L}" y1="${Yp(v)}" x2="${L + w}" y2="${Yp(v)}" stroke="${v ? '#ddd' : '#000'}" stroke-width="0.7"/>`;
    s += `<text x="${L - 4}" y="${Yp(v) + 4}" font-size="10" text-anchor="end" ${FONT}>${v}</text>`;
  }
  s += `<text x="${L - 4}" y="${T - 6}" font-size="10" text-anchor="end" ${FONT}>(%)</text>`;
  for (let i = 0; i < 12; i++) {
    s += `<line x1="${X(i)}" y1="${Yp(0)}" x2="${X(i)}" y2="${Yp(0) + 3}" stroke="#000"/>`;
    if (i % 2 === 0) s += `<text x="${X(i)}" y="${Yp(0) + 15}" font-size="10" text-anchor="middle" ${FONT}>${i + 1}</text>`;
  }
  s += `<text x="${L + w}" y="${Yp(0) + 27}" font-size="10" text-anchor="end" ${FONT}>（月）</text>`;
  s += `<polyline points="${ref.map((v, i) => `${X(i)},${Yp(v)}`).join(' ')}" fill="none" stroke="#777" stroke-width="1.3" stroke-dasharray="4 3"/>`;
  s += `<polyline points="${vals.map((v, i) => `${X(i)},${Yp(v)}`).join(' ')}" fill="none" stroke="#000" stroke-width="2"/>`;
  s += vals.map((v, i) => `<circle cx="${X(i)}" cy="${Yp(v)}" r="2.6" fill="#000"/>`).join('');
  s += `<rect x="${L}" y="${T}" width="${w}" height="${h}" fill="none" stroke="#000" stroke-width="0.8"/>`;
  return s + '</svg>';
}
const fig2 = [['ア', 'タイ'], ['イ', 'インドネシア'], ['ウ', 'オーストラリア']].map(([t, n]) => monthChart(t, share(MOJ[n]))).join('');

// ---------- 問3: 1人当たりGNIと人口100人当たりの出国者数（両対数） ----------
function scatter() {
  const width = 540, height = 420, L = 60, R = 16, T = 28, B = 50;
  const w = width - L - R, h = height - T - B;
  const x0 = Math.log10(500), x1 = Math.log10(150000), y0 = Math.log10(1), y1 = Math.log10(2000);
  const X = (v) => L + ((Math.log10(v) - x0) / (x1 - x0)) * w;
  const Yp = (v) => T + h - ((Math.log10(v) - y0) / (y1 - y0)) * h;
  let s = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}"><rect width="${width}" height="${height}" fill="#fff"/>`;
  for (let d = 2; d <= 5; d++) for (let m = 1; m <= 9; m++) {
    const v = m * 10 ** d; if (v < 500 || v > 150000) continue;
    s += `<line x1="${X(v)}" y1="${T}" x2="${X(v)}" y2="${T + h}" stroke="${m === 1 ? '#aaa' : '#eee'}" stroke-width="0.6"/>`;
  }
  for (let d = 0; d <= 3; d++) for (let m = 1; m <= 9; m++) {
    const v = m * 10 ** d; if (v < 1 || v > 2000) continue;
    s += `<line x1="${L}" y1="${Yp(v)}" x2="${L + w}" y2="${Yp(v)}" stroke="${m === 1 ? '#aaa' : '#eee'}" stroke-width="0.6"/>`;
  }
  for (const v of [1000, 10000, 100000]) s += `<text x="${X(v)}" y="${T + h + 16}" font-size="11" text-anchor="middle" ${FONT}>${fmt(v)}</text>`;
  for (const v of [1, 10, 100, 1000]) s += `<text x="${L - 5}" y="${Yp(v) + 4}" font-size="11" text-anchor="end" ${FONT}>${fmt(v)}</text>`;
  s += `<text x="${L + w / 2}" y="${T + h + 38}" font-size="12" text-anchor="middle" ${FONT}>1人当たりGNI（ドル）</text>`;
  s += `<text x="${L - 4}" y="${T - 10}" font-size="11" ${FONT}>人口100人当たりの出国者数（人）</text>`;
  s += `<rect x="${L}" y="${T}" width="${w}" height="${h}" fill="none" stroke="#000"/>`;
  const named = { JPN: '日本', CHN: '中国', IND: 'インド' };
  const pts = [];
  for (const c of Object.keys(W)) {
    const d = W[c]['ST.INT.DPRT']?.[Y], p = W[c]['SP.POP.TOTL']?.[Y], gni = W[c]['NY.GNP.PCAP.CD']?.[Y];
    if (d == null || p == null || gni == null) continue;
    pts.push([c, gni, (d / p) * 100]);
  }
  for (const [c, gni, r] of pts) if (!named[c]) s += `<circle cx="${X(gni)}" cy="${Yp(r)}" r="2.8" fill="#fff" stroke="#777" stroke-width="0.9"/>`;
  const offs = { JPN: [-6, 22], CHN: [-40, 18], IND: [8, 5] };
  for (const [c, gni, r] of pts) {
    if (!named[c]) continue;
    const x = X(gni), y = Yp(r), [dx, dy] = offs[c], t = named[c];
    s += `<circle cx="${x}" cy="${y}" r="4.6" fill="#000"/>`;
    s += `<rect x="${x + dx - 2}" y="${y + dy - 13}" width="${t.length * 14 + 4}" height="17" fill="#fff" opacity="0.9"/><text x="${x + dx}" y="${y + dy}" font-size="14" font-weight="bold" ${FONT}>${t}</text>`;
  }
  s += `<circle cx="${L + 12}" cy="${T + h - 14}" r="2.8" fill="#fff" stroke="#777" stroke-width="0.9"/><text x="${L + 20}" y="${T + h - 10}" font-size="11" ${FONT}>その他の国・地域</text>`;
  return { svg: s + '</svg>', n: pts.length };
}
const fig3 = scatter();
const table2 = `<table><tr><th></th><th>日本</th><th>中国</th><th>インド</th></tr>
<tr><th>人口（万人）</th>${['JPN', 'CHN', 'IND'].map((c) => `<td>${fmt(g(c, 'SP.POP.TOTL', Y) / 1e4)}</td>`).join('')}</tr></table>`;

// ---------- 問4: 2019年と2020年の観光収入と輸出に占める割合 ----------
// P=バハマ, Q=フィリピン
const q4 = [['日本', 'JPN'], ['Ｐ', 'BHS'], ['Ｑ', 'PHL']];
function barPanel(title, unit, yMax, yStep, vals, dec) {
  const width = 310, height = 262, L = 40, R = 8, T = 44, B = 46;
  const w = width - L - R, h = height - T - B;
  const Yp = (v) => T + h - (v / yMax) * h;
  let s = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}"><rect width="${width}" height="${height}" fill="#fff"/>`;
  s += `<text x="${width / 2}" y="16" font-size="12" font-weight="bold" text-anchor="middle" ${FONT}>${title}</text>`;
  for (let v = 0; v <= yMax; v += yStep) {
    s += `<line x1="${L}" y1="${Yp(v)}" x2="${L + w}" y2="${Yp(v)}" stroke="${v ? '#ddd' : '#000'}" stroke-width="0.7"/>`;
    s += `<text x="${L - 4}" y="${Yp(v) + 4}" font-size="10" text-anchor="end" ${FONT}>${v}</text>`;
  }
  s += `<text x="${L - 4}" y="${T - 10}" font-size="10" text-anchor="end" ${FONT}>${unit}</text>`;
  const gw = w / vals.length, bw = 26;
  vals.forEach(([name, a, b], i) => {
    const cx = L + gw * (i + 0.5);
    for (const [k, v] of [[0, a], [1, b]]) {
      const x = cx - bw - 2 + k * (bw + 4);
      s += `<rect x="${x}" y="${Yp(v)}" width="${bw}" height="${Yp(0) - Yp(v)}" fill="${k ? '#fff' : '#555'}" stroke="#000" stroke-width="1"/>`;
      s += `<text x="${x + bw / 2}" y="${Yp(v) - 3}" font-size="10" text-anchor="middle" ${FONT}>${v.toFixed(dec)}</text>`;
    }
    s += `<text x="${cx}" y="${Yp(0) + 17}" font-size="14" font-weight="bold" text-anchor="middle" ${FONT}>${name}</text>`;
  });
  const ly = height - 8;
  s += `<rect x="${L + 30}" y="${ly - 10}" width="12" height="10" fill="#555" stroke="#000"/><text x="${L + 46}" y="${ly}" font-size="11" ${FONT}>2019年</text>`;
  s += `<rect x="${L + 120}" y="${ly - 10}" width="12" height="10" fill="#fff" stroke="#000"/><text x="${L + 136}" y="${ly}" font-size="11" ${FONT}>2020年</text>`;
  return s + '</svg>';
}
const idx = q4.map(([n, c]) => [n, 100, Math.round((g(c, 'ST.INT.RCPT.CD', 2020) / g(c, 'ST.INT.RCPT.CD', 2019)) * 100)]);
const shr = q4.map(([n, c]) => [n, g(c, 'ST.INT.RCPT.XP.ZS', 2019), g(c, 'ST.INT.RCPT.XP.ZS', 2020)]);
const fig4 = barPanel('観光収入（2019年＝100とした指数）', '', 120, 20, idx, 0) + barPanel('財・サービスの輸出額に占める観光収入の割合', '(%)', 100, 20, shr, 1);

const P = `
<h1>第1問　国際観光と生活文化（配点 13）</h1>
<p class="meta">解答番号 1 〜 4 ／ 目標 7分 ／ 通し演習11</p>
<p class="lead">国境を越えて旅行する人々の動きは、地域の結びつきや人々の生活文化を反映している。国際観光に関する次の問い（問1〜4）に答えよ。</p>

<section>
<p><span class="q">問1</span>　次の図1中のA〜Cは、いくつかの国の位置を示したものである。また、後の表1は、日本と、A〜Cのいずれかであるア〜ウについて、国際観光に関する指標を示したものである。A〜Cとア〜ウとの正しい組合せを、後の①〜⑥のうちから一つ選べ。${mark(1)}</p>
<p class="figtitle">図1</p>${fig1}
<p class="figtitle">表1</p>
${table1}
<p class="src">国際観光客数は外国から訪れた人の延べ数で、日帰りの訪問者を含む。出国者数は自国から外国へ出かけた人の延べ数。<br>観光収入は外国からの訪問者が支払った額、観光支出は自国からの旅行者が外国で支払った額で、いずれも国際旅客運賃を含む。<br>統計年次は2019年。World Bank資料により作成。</p>
${choices(['Ａ', 'Ｂ', 'Ｃ'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問2</span>　日本を訪れる外国人旅行者の数は季節によって変動し、その変動のしかたは国によって異なる。次の図2は、オーストラリア、インドネシア、タイの3か国について、2024年に短期滞在の在留資格で日本に入国した人の数の月別の割合を示したものであり、ア〜ウは3か国のいずれかである。ア〜ウと国名との正しい組合せを、後の①〜⑥のうちから一つ選べ。${mark(2)}</p>
<p class="figtitle">図2</p>
<div class="row">${fig2}</div>
<p class="src">年間の入国者数に占める各月の割合。点線は、すべての国籍・地域の合計を示す。<br>2024年のイスラームの断食月（ラマダーン）は、おおむね3月中旬から4月上旬であった。<br>出入国管理統計により作成。</p>
${choices(['ア', 'イ', 'ウ'], perm3('インドネシア', 'オーストラリア', 'タイ'))}
</section>

<section>
<p><span class="q">問3</span>　次の図3は、世界の国・地域について、1人当たりGNI（国民総所得）と人口100人当たりの出国者数を示したものであり、後の表2は、日本、中国、インドの人口を示したものである。図3と表2を見ながらユイさんとソウさんが話した会話文中の下線部①〜④のうちから、<b>適当でないもの</b>を一つ選べ。${mark(3)}</p>
<p class="figtitle">図3</p>${fig3.svg}
<p class="src">縦軸・横軸とも対数目盛。出国者数は、その国・地域に住む人が外国へ出かけた延べ数。<br>統計年次は2019年。データが得られない国・地域は示していない。World Bank資料により作成。</p>
<p class="figtitle">表2</p>
${table2}
<p class="src">統計年次は2019年。World Bank資料により作成。</p>
<div class="memo">
<b>ユイ</b>：図3を見ると、全体として、①<u>1人当たりGNIが高い国・地域ほど、人口100人当たりの出国者数が多い傾向がある</u>ね。<br>
<b>ソウ</b>：その中で日本は、②<u>図3で1人当たりGNIが日本を上回るどの国・地域と比べても、人口100人当たりの出国者数が少ない</u>よ。<br>
<b>ユイ</b>：人口の多い国についても、表2を使って考えてみよう。インドは、人口100人当たりの出国者数が日本の約8分の1にすぎないけれど、③<u>出国者の総数では日本を上回っている</u>ね。<br>
<b>ソウ</b>：中国は、人口100人当たりの出国者数が日本より少なく、④<u>出国者の総数は日本の2〜3倍にとどまっている</u>よ。
</div>
</section>

<section>
<p><span class="q">問4</span>　観光収入への依存の度合いは国によって異なる。次の図4は、日本、バハマ、フィリピンの3か国について、2019年と2020年の観光収入と、財・サービスの輸出額に占める観光収入の割合を示したものであり、ＰとＱはバハマとフィリピンのいずれかである。後の文章中の空欄Ｅには、数値カとキのいずれかが当てはまる。Ｐに該当する国名と、空欄Ｅに当てはまる数値との組合せとして最も適当なものを、後の①〜④のうちから一つ選べ。${mark(4)}</p>
<p class="figtitle">図4</p>
<div class="row">${fig4}</div>
<p class="src">観光収入は外国からの訪問者が支払った額で、国際旅客運賃を含む。World Bank資料により作成。</p>
<div class="memo">2020年には、感染症の世界的な流行によって国境を越える人の移動が大きく制限され、3か国の観光収入はいずれも大きく減少した。図4から計算すると、Ｐの2020年の財・サービスの輸出額は、2019年の約（　Ｅ　）であったと考えられる。</div>
<p>カ　4分の3　　　キ　3分の1</p>
${two2('Ｐ', ['バハマ', 'フィリピン'], 'Ｅ', ['カ', 'キ'])}
</section>
<p class="src" style="margin-top:32px">統計の出典：World Bank, World Development Indicators（2026年11月取得。国際観光の指標は UN Tourism による）。法務省「出入国管理統計」（e-Stat）。地図：Natural Earth（world-atlas）。</p>`;

const html = `<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>通し演習11 第1問 国際観光</title>
${style}
<style>u{text-decoration:none;border-bottom:1.5px solid #000}</style>
</head><body><main>${P}</main></body></html>`;
writeFileSync(outDir + 'index.html', html);
console.log('wrote', (html.length / 1024).toFixed(0), 'KB; scatter points', fig3.n, 'idx', JSON.stringify(idx), 'shr', JSON.stringify(shr));
