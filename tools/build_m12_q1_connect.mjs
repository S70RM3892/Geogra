// 通し演習12 第1問 交通・通信と国際的な結びつき — World Bank API のデータで作成
// データ: tools/data/m12_q1_connect.json（tools/build_m12_q1_connect_data.py が取得、World Bank WDI）
import { writeFileSync, readFileSync, mkdirSync } from 'node:fs';
import { map } from './figs.mjs';
const here = new URL('.', import.meta.url).pathname;
const style = readFileSync(here + 'page_style.html', 'utf-8');
const outDir = new URL('../practice/m12_q1_connect/', import.meta.url).pathname;
mkdirSync(outDir, { recursive: true });
const J = JSON.parse(readFileSync(here + 'data/m12_q1_connect.json', 'utf-8'));
const D = J.data;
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
const g = (c, k, y) => { const x = D[c]?.[k]?.[String(y)]; if (x == null) throw new Error(`missing ${c} ${k} ${y}`); return x; };
const g0 = (c, k, y) => D[c]?.[k]?.[String(y)];
const fmt = (n) => Math.round(n).toLocaleString('en-US');
const f1 = (x) => x.toFixed(1);
const svgOpen = (w, h) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}"><rect width="${w}" height="${h}" fill="#fff"/>`;
const txt = (x, y, s, { size = 11, anchor = 'middle', bold = false, fill = '#000' } = {}) =>
  `<text x="${x}" y="${y}" font-size="${size}" text-anchor="${anchor}" ${FONT}${bold ? ' font-weight="bold"' : ''} fill="${fill}">${s}</text>`;
const tbl = (head, rows) => `<table><tr>${head.map((h) => `<th>${h}</th>`).join('')}</tr>${rows.map((r) => `<tr>${r.map((c, i) => (i === 0 ? `<th>${c}</th>` : `<td>${c}</td>`)).join('')}</tr>`).join('')}</table>`;

// ---------- 問1: 航空輸送（地図＋表） ----------
// 地図: A=韓国, B=アラブ首長国連邦, C=カナダ ／ 表: ア=韓国, イ=カナダ, ウ=アラブ首長国連邦 → 正解 ②（A ア, B ウ, C イ）
// 2019年の旅客数は3か国ほぼ同じ（94.0, 92.4, 93.4、比1.02）。どの列も1か国しか切り離さない:
//   2004年の旅客数でウ（UAE）だけが切れる（韓国/カナダ＝1.18）。出発便数でイ（カナダ）が切れる（UAE/韓国＝1.29）。
//   貨物輸送量でもイ（カナダ）が切れるが、ア/ウ＝1.38で「韓国＝貨物最大」と覚えているとアとウを取り違える（⑤）。
//   ア・ウを分ける第2の手がかりは1便当たり旅客数（計算: 168人と221人、国内線〈済州島〉の有無）。
// カナダの2000〜2002年の値は統計の範囲が年によって変わり不連続なので、2004年を使う。
// 韓国・アラブ首長国連邦は小さいので、50m の地図で塗り、国の中から引き出し線を海上へ出して記号を付ける
const fig1 = map({
  width: 680, height: 300, rotate: [-150, 0], extent: [[26, 4], [-56, 72]], detail: 50,
  shaded: [
    { id: '410', fill: '#000' },
    { id: '784', fill: '#000' },
    { id: '124', fill: '#444', label: 'C', at: [-108, 47] },
  ],
  lines: [
    { coords: [[126.7, 35.1], [123.0, 30.6]], label: 'A' },
    { coords: [[55.2, 23.0], [62.5, 15.5]], label: 'B' },
  ],
});
const Q1 = [['日本', 'JPN'], ['ア', 'KOR'], ['イ', 'CAN'], ['ウ', 'ARE']];
const table1 = tbl(['', '旅客数<br>2004年（百万人）', '旅客数<br>2019年（百万人）', '出発便数<br>2019年（千便）', '貨物輸送量<br>2019年（百万トンキロ）'],
  Q1.map(([s, c]) => [s, f1(g(c, 'IS.AIR.PSGR', 2004) / 1e6), f1(g(c, 'IS.AIR.PSGR', 2019) / 1e6), fmt(g(c, 'IS.AIR.DPRT', 2019) / 1e3), fmt(g(c, 'IS.AIR.GOOD.MT.K1', 2019))]));

// ---------- 問2: 鉄道（人口1人当たりの旅客・貨物輸送量） ----------
// 下線部③が誤り（正解 ③）。1万トンキロを超えるのはロシア・カザフスタン・オーストラリア・カナダで、カザフスタンの面積は日本の約7.4倍（270÷36）。
// ②は正しい: 7,138÷17,888≒0.40、総量 2.357兆÷2.602兆≒0.91。④も正しい: 833÷3,436≒0.24、総量 1.157兆÷0.435兆≒2.7。
const Q2 = [['スイス', 'CHE'], ['日本', 'JPN'], ['韓国', 'KOR'], ['フランス', 'FRA'], ['ドイツ', 'DEU'], ['中国', 'CHN'], ['インド', 'IND'],
  ['ロシア', 'RUS'], ['カザフスタン', 'KAZ'], ['オーストラリア', 'AUS'], ['カナダ', 'CAN'], ['アメリカ合衆国', 'USA']];
const Y2 = 2019;
const pc = (c, k) => (g(c, k, Y2) * 1e6) / g(c, 'SP.POP.TOTL', Y2);
function fig2() {
  const width = 600, height = 400, C = 300, nameW = 96, T = 40, B = 34, gap = 6;
  const lw = C - nameW / 2 - 14, rw = width - C - nameW / 2 - 14; // 左右の棒の最大長
  const pMax = 4000, fMax = 20000;
  const rh = (height - T - B) / Q2.length, bh = rh - gap;
  let o = svgOpen(width, height);
  const xl0 = C - nameW / 2, xr0 = C + nameW / 2;
  const XL = (v) => xl0 - (v / pMax) * lw, XR = (v) => xr0 + (v / fMax) * rw;
  for (let v = 0; v <= pMax; v += 1000) o += `<line x1="${XL(v)}" y1="${T}" x2="${XL(v)}" y2="${height - B}" stroke="${v ? '#ddd' : '#000'}"/>` + txt(XL(v), height - B + 14, fmt(v), { size: 10 });
  for (let v = 0; v <= fMax; v += 5000) o += `<line x1="${XR(v)}" y1="${T}" x2="${XR(v)}" y2="${height - B}" stroke="${v ? '#ddd' : '#000'}"/>` + txt(XR(v), height - B + 14, fmt(v), { size: 10 });
  o += txt((xl0 + XL(pMax)) / 2, T - 22, '鉄道旅客輸送量', { size: 12, bold: true }) + txt((xl0 + XL(pMax)) / 2, T - 8, '（人キロ）', { size: 10 });
  o += txt((xr0 + XR(fMax)) / 2, T - 22, '鉄道貨物輸送量', { size: 12, bold: true }) + txt((xr0 + XR(fMax)) / 2, T - 8, '（トンキロ）', { size: 10 });
  Q2.forEach(([n, c], i) => {
    const y = T + rh * i + gap / 2;
    const p = pc(c, 'IS.RRS.PASG.KM'), f = pc(c, 'IS.RRS.GOOD.MT.K6');
    o += `<rect x="${XL(p)}" y="${y}" width="${xl0 - XL(p)}" height="${bh}" fill="#888" stroke="#000" stroke-width="0.6"/>`;
    o += `<rect x="${xr0}" y="${y}" width="${XR(f) - xr0}" height="${bh}" fill="#333" stroke="#000" stroke-width="0.6"/>`;
    o += txt(C, y + bh / 2 + 4, n, { size: n.length > 5 ? 10 : 11 });
  });
  return o + '</svg>';
}
const table2 = (() => {
  const head = ['', ...Q2.map(([n]) => n.replace('アメリカ合衆国', 'アメリカ<br>合衆国').replace('オーストラリア', 'オースト<br>ラリア').replace('カザフスタン', 'カザフ<br>スタン'))];
  return `<table style="font-size:12px">${'<tr>' + head.map((h) => `<th>${h}</th>`).join('') + '</tr>'}
<tr><th>人口<br>（百万人）</th>${Q2.map(([, c]) => `<td>${fmt(g(c, 'SP.POP.TOTL', Y2) / 1e6)}</td>`).join('')}</tr>
<tr><th>面積<br>（万km²）</th>${Q2.map(([, c]) => `<td>${fmt(g(c, 'AG.LND.TOTL.K2', Y2) / 1e4)}</td>`).join('')}</tr></table>`;
})();

// ---------- 問3: 固定電話・携帯電話・固定ブロードバンド（2000〜2023年） ----------
// ア=フィリピン, イ=ベトナム, ウ=南アフリカ共和国 → 南ア ウ・フィリピン ア・ベトナム イ ＝ ⑤
// 表3は国名を明かした表（携帯電話の契約数〈件数〉2019年・2023年、インターネット利用者の割合 2009年）。図の伏せた国と表の国名を、
// (1) 携帯電話の件数の2019→2023年の増減 ↔ 図の100人当たりの値の増減（人口の増加分を考える）:
//     件数 PHL 167.3→134.7（−19%）、VNM 136.2→131.5（−4%）、ZAF 97.0→108.4（+12%）／図 ア151→117、イ140→131、ウ163→172。
//     最初に目が行く2023年の件数は PHL 134.7 と VNM 131.5（比1.025）。件数の大小のまま線の高さに当てると②になる。
// (2) 2009年のインターネット ↔ 2009年の固定電話（スマートフォン以前は固定回線で接続）: VNM 26.6 ／ ZAF 10.0・PHL 9.0（比1.11）。
//     固定電話はイが2009年に約20でピーク。この列で切れるのはベトナムだけ。
// 2000年の所得の列は置かない（2000年の普及水準の順位だけで3か国が決まってしまうため）。
const Q3 = [['日本', 'JPN'], ['ア', 'PHL'], ['イ', 'VNM'], ['ウ', 'ZAF']];
const years = Array.from({ length: 24 }, (_, i) => 2000 + i);
const SER = [['IT.MLT.MAIN.P2', '固定電話', 'dash'], ['IT.CEL.SETS.P2', '携帯電話', 'solid'], ['IT.NET.BBND.P2', '固定ブロードバンド', 'dot']];
function panel(title, c) {
  const width = 280, height = 250, L = 36, R = 10, T = 26, B = 28, yMax = 200;
  const w = width - L - R, h = height - T - B;
  const X = (y) => L + ((y - 2000) / 23) * w, Yp = (v) => T + h - (v / yMax) * h;
  let s = svgOpen(width, height);
  s += txt(L + w / 2, 17, title, { size: 15, bold: true });
  for (let v = 10; v < 50; v += 10) s += `<line x1="${L}" y1="${Yp(v)}" x2="${L + w}" y2="${Yp(v)}" stroke="#ddd" stroke-width="0.6"/>`;
  s += txt(L - 4, Yp(10) + 3, 10, { size: 9, anchor: 'end', fill: '#555' });
  for (let v = 0; v <= yMax; v += 50) s += `<line x1="${L}" y1="${Yp(v)}" x2="${L + w}" y2="${Yp(v)}" stroke="${v ? '#ddd' : '#000'}" stroke-width="0.7"/>` + txt(L - 4, Yp(v) + 4, v, { size: 10, anchor: 'end' });
  for (const y of [2000, 2005, 2010, 2015, 2020]) s += `<line x1="${X(y)}" y1="${Yp(0)}" x2="${X(y)}" y2="${Yp(0) + 3}" stroke="#000"/>` + txt(X(y), Yp(0) + 15, y, { size: 10 });
  s += txt(L + w, Yp(0) + 26, '（年）', { size: 10, anchor: 'end' });
  for (const [k, , st] of SER) {
    const pts = years.map((y) => [y, g0(c, k, y)]).filter(([, v]) => v != null);
    const dash = st === 'dash' ? ' stroke-dasharray="6 3"' : st === 'dot' ? ' stroke-dasharray="1.5 2.5"' : '';
    s += `<polyline points="${pts.map(([y, v]) => `${X(y).toFixed(1)},${Yp(v).toFixed(1)}`).join(' ')}" fill="none" stroke="#000" stroke-width="${st === 'dot' ? 2.4 : 1.8}"${dash}/>`;
  }
  s += `<rect x="${L}" y="${T}" width="${w}" height="${h}" fill="none" stroke="#000" stroke-width="0.8"/>`;
  return s + '</svg>';
}
const legend3 = (() => {
  let s = svgOpen(470, 26);
  SER.forEach(([, n, st], i) => {
    const x = 10 + i * 140;
    const dash = st === 'dash' ? ' stroke-dasharray="6 3"' : st === 'dot' ? ' stroke-dasharray="1.5 2.5"' : '';
    s += `<line x1="${x}" y1="13" x2="${x + 34}" y2="13" stroke="#000" stroke-width="${st === 'dot' ? 2.4 : 1.8}"${dash}/>` + txt(x + 40, 17, n, { size: 12, anchor: 'start' });
  });
  return s + '</svg>';
})();
const fig3 = Q3.map(([t, c]) => panel(t, c)).join('');
const N3 = [['南アフリカ共和国', 'ZAF'], ['フィリピン', 'PHL'], ['ベトナム', 'VNM']];
const table3 = tbl(['', '携帯電話の契約数<br>2019年（百万件）', '携帯電話の契約数<br>2023年（百万件）', 'インターネット利用者<br>の割合 2009年（%）'],
  N3.map(([n, c]) => [n, f1(g(c, 'IT.CEL.SETS', 2019) / 1e6), f1(g(c, 'IT.CEL.SETS', 2023) / 1e6), f1(g(c, 'IT.NET.USER.ZS', 2009))]));

// ---------- 問4: 商品貿易額とコンテナ取扱量（両対数） ----------
// P=フィリピン, Q=メキシコ。Qの貿易額1億ドル当たりのコンテナ取扱量は日本の約2分の1（681÷1,429≒0.48）→ 正解 ③（フィリピン・カ）
// Eの選択肢は両方とも1未満（2分の1／5分の1）。Qは1,000TEUの破線のすぐ下、日本はすぐ上にあり、上下だけでは決まらない。
// 対数目盛で破線からの距離（約0.17桁と約0.16桁、計0.32桁≒2分の1。5分の1なら0.7桁）を量として読む必要がある。
// Eは「Q」で問うので、Eの選択肢からPの国名は逆算できない。P・Qを取り違える誤りはPの側（①②）で受ける。
const Y4 = 2023;
const trade = (c) => (g(c, 'TX.VAL.MRCH.CD.WT', Y4) + g(c, 'TM.VAL.MRCH.CD.WT', Y4)) / 1e8; // 億ドル
const teu = (c) => g(c, 'IS.SHP.GOOD.TU', Y4) / 1e4; // 万TEU
const pts4 = Object.keys(D).filter((c) => c !== 'WLD' && g0(c, 'IS.SHP.GOOD.TU', Y4) && g0(c, 'TX.VAL.MRCH.CD.WT', Y4) && g0(c, 'TM.VAL.MRCH.CD.WT', Y4));
function fig4() {
  const width = 560, height = 440, L = 62, R = 18, T = 20, B = 50;
  const w = width - L - R, h = height - T - B;
  const x0 = 1, x1 = 5, y0 = 0, y1 = 4.5; // log10: 10〜100,000億ドル, 1〜約31,600万TEU
  const X = (v) => L + ((Math.log10(v) - x0) / (x1 - x0)) * w;
  const Yp = (v) => T + h - ((Math.log10(v) - y0) / (y1 - y0)) * h;
  let s = svgOpen(width, height);
  s += `<defs><clipPath id="c4"><rect x="${L}" y="${T}" width="${w}" height="${h}"/></clipPath></defs>`;
  for (let d = 1; d <= 4; d++) for (let m = 1; m <= 9; m++) {
    const v = m * 10 ** d; if (v > 10 ** x1) continue;
    s += `<line x1="${X(v)}" y1="${T}" x2="${X(v)}" y2="${T + h}" stroke="${m === 1 ? '#aaa' : '#f0f0f0'}" stroke-width="0.6"/>`;
  }
  s += `<line x1="${X(1e5)}" y1="${T}" x2="${X(1e5)}" y2="${T + h}" stroke="#aaa" stroke-width="0.6"/>`;
  for (let d = 0; d <= 4; d++) for (let m = 1; m <= 9; m++) {
    const v = m * 10 ** d; if (Math.log10(v) > y1) continue;
    s += `<line x1="${L}" y1="${Yp(v)}" x2="${L + w}" y2="${Yp(v)}" stroke="${m === 1 ? '#aaa' : '#f0f0f0'}" stroke-width="0.6"/>`;
  }
  for (let d = 1; d <= 5; d++) s += txt(X(10 ** d), T + h + 15, fmt(10 ** d), { size: 10 });
  for (let d = 0; d <= 4; d++) s += txt(L - 5, Yp(10 ** d) + 4, fmt(10 ** d), { size: 10, anchor: 'end' });
  // 補助線: 貿易額1億ドル当たり r TEU → 万TEU = r × 億ドル ÷ 10,000
  const guides = [[100, '100'], [1000, '1,000'], [10000, '10,000']];
  for (const [r, lab] of guides) {
    const a = 10, b = 1e5;
    s += `<line x1="${X(a)}" y1="${Yp((r * a) / 1e4)}" x2="${X(b)}" y2="${Yp((r * b) / 1e4)}" stroke="#000" stroke-width="0.9" stroke-dasharray="5 3" clip-path="url(#c4)"/>`;
    // ラベルは線上、図の上端・右端の手前に置く
    const yl = Math.min(10 ** (y1 - 0.25), (r * 10 ** (x1 - 0.15)) / 1e4);
    const xl = (yl * 1e4) / r;
    s += `<rect x="${X(xl) - 6}" y="${Yp(yl) - 22}" width="${lab.length * 7 + 12}" height="15" fill="#fff"/>` + txt(X(xl) - 2, Yp(yl) - 11, lab, { size: 11, anchor: 'start' });
  }
  for (const c of pts4) {
    const lab = c === 'JPN' ? '日本' : c === 'PHL' ? 'P' : c === 'MEX' ? 'Q' : null;
    const cx = X(trade(c)), cy = Yp(teu(c));
    s += lab ? `<circle cx="${cx}" cy="${cy}" r="4.5" fill="#000"/>` : `<circle cx="${cx}" cy="${cy}" r="3" fill="#fff" stroke="#555" stroke-width="1"/>`;
    if (lab) s += `<rect x="${cx - (lab.length > 1 ? 34 : 22)}" y="${cy - 25}" width="${lab.length > 1 ? 32 : 16}" height="17" fill="#fff" opacity="0.9"/>` + txt(cx - (lab.length > 1 ? 18 : 14), cy - 11, lab, { size: lab.length > 1 ? 13 : 15, bold: true });
  }
  s += `<rect x="${L}" y="${T}" width="${w}" height="${h}" fill="none" stroke="#000"/>`;
  s += txt(L + w / 2, T + h + 36, '商品貿易額（輸出額＋輸入額、億ドル）', { size: 12 });
  s += `<text x="16" y="${T + h / 2}" font-size="12" text-anchor="middle" ${FONT} transform="rotate(-90 16 ${T + h / 2})">コンテナ取扱量（万TEU）</text>`;
  return s + '</svg>';
}
const table4 = tbl(['', '人口<br>（百万人）', '1人当たりGNI<br>（ドル）'], [['P', 'PHL'], ['Q', 'MEX']].map(([s, c]) => [s, f1(g(c, 'SP.POP.TOTL', Y4) / 1e6), fmt(g(c, 'NY.GNP.PCAP.CD', Y4))]));

const P = `
<h1>第1問　交通・通信と国際的な結びつき（配点 13）</h1>
<p class="meta">解答番号 1 〜 4 ／ 目標 8分 ／ 通し演習12</p>
<p class="lead">交通や通信の発達は、地域どうしの結びつきを大きく変えてきた。交通・通信と国際的な結びつきに関する次の問い（問1〜4）に答えよ。</p>

<section>
<p><span class="q">問1</span>　次の図1中のＡ〜Ｃは、いくつかの国の位置を示したものである。また、後の表1は、日本と、Ａ〜Ｃのいずれかであるア〜ウについて、航空輸送に関する指標を示したものである。Ａ〜Ｃとア〜ウとの正しい組合せを、後の①〜⑥のうちから一つ選べ。${mark(1)}</p>
<p class="figtitle">図1</p>${fig1}
<p class="figtitle">表1</p>
${table1}
<p class="src">その国に登録された航空会社による値で、国内線と国際線を含む。出発便数は、それらの航空会社が運航した便の数。<br>貨物輸送量は、運んだ貨物の重さ（トン）に輸送距離（km）を掛けた値。World Bank資料により作成。</p>
${choices(['Ａ', 'Ｂ', 'Ｃ'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問2</span>　次の図2は、いくつかの国について、人口1人当たりの鉄道旅客輸送量と鉄道貨物輸送量を示したものであり、後の表2は、それらの国の人口と面積を示したものである。図2と表2を見ながら、ハルさんとミナトさんが話した会話文中の下線部①〜④のうちから、<b>適当でないもの</b>を一つ選べ。${mark(2)}</p>
<p class="figtitle">図2</p>${fig2()}
<p class="src">旅客輸送量は旅客数に乗車距離を掛けた値、貨物輸送量は貨物の重さに輸送距離を掛けた値を、人口で割ったもの。<br>統計年次は2019年。World Bank資料により作成。</p>
<p class="figtitle">表2</p>
${table2}
<p class="src">面積は陸地の面積。統計年次は2019年。World Bank資料により作成。</p>
<div class="memo">
ハル：鉄道の使われ方は、国によってずいぶん違うね。①<u>日本は、人口1人当たりの鉄道旅客輸送量が図2中のどの国よりも多い</u>よ。大都市圏で、通勤や通学に鉄道が多く使われているからだね。<br>
ミナト：貨物では、②<u>アメリカ合衆国は、人口1人当たりの鉄道貨物輸送量はロシアの半分以下だけど、総量ではロシアの9割程度</u>になるね。<br>
ハル：③<u>人口1人当たりの鉄道貨物輸送量が1万トンキロを超える国は、いずれも面積が日本の10倍以上</u>だね。内陸で産出される鉱産資源や穀物を、港まで長い距離運んでいるんだろうね。<br>
ミナト：人口の多い国では、総量でみると印象が変わるよ。④<u>インドは、人口1人当たりの鉄道旅客輸送量は日本の4分の1程度だけど、総量では日本の2倍以上</u>になるんだ。
</div>
</section>

<section>
<p><span class="q">問3</span>　次の図3は、日本と、南アフリカ共和国、フィリピン、ベトナムのいずれかであるア〜ウについて、人口100人当たりの固定電話、携帯電話、固定ブロードバンドの契約数の推移を示したものである。また、後の表3は、南アフリカ共和国、フィリピン、ベトナムの携帯電話の契約数とインターネット利用者の割合を示したものである。ア〜ウと国名との正しい組合せを、後の①〜⑥のうちから一つ選べ。${mark(3)}</p>
<p class="figtitle">図3</p>
<div class="row" style="max-width:580px;margin:0 auto">${fig3}</div>
${legend3}
<p class="src">携帯電話は、1人で複数の契約をもつ場合があるため、100を超えることがある。固定ブロードバンドは、光ファイバーやケーブルなどの<br>有線による高速のインターネット接続で、データが得られる年から描いている。途中の年のデータが得られない場合は、<br>前後の年を直線で結んでいる。日本の固定電話の2008年から2009年にかけての増加は、統計に含める電話の範囲が<br>変わったことによる。World Bank資料（ITUの統計）により作成。</p>
<p class="figtitle">表3</p>
${table3}
<p class="src">携帯電話の契約数は、その国の契約の総数。インターネット利用者の割合は、過去3か月間にインターネットを利用した人の割合。<br>World Bank資料（ITUの統計）により作成。</p>
${choices(['南アフリカ共和国', 'フィリピン', 'ベトナム'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問4</span>　次の図4は、世界の国・地域について、商品貿易額とコンテナ取扱量を示したものであり、ＰとＱはフィリピンとメキシコのいずれかである。また、後の表4は、ＰとＱの人口と1人当たりGNI（国民総所得）を示したものである。後の文章中の空欄Ｅには、語句カとキのいずれかが当てはまる。Ｐに該当する国名と、空欄Ｅに当てはまる語句との組合せとして最も適当なものを、後の①〜④のうちから一つ選べ。${mark(4)}</p>
<p class="figtitle">図4</p>${fig4()}
<p class="src">縦軸・横軸とも対数目盛。破線は、商品貿易額1億ドル当たりのコンテナ取扱量が100TEU、1,000TEU、10,000TEUとなる位置を示す。<br>TEUは、長さ20フィートのコンテナ1個分に換算した数。コンテナ取扱量は、その国の港で積み降ろしされたコンテナの数で、<br>他国どうしの貨物を船から船へ積み替えた分を含む。統計年次は2023年。データが得られない国・地域は示していない。<br>World Bank資料（UNCTADの統計）により作成。</p>
<p class="figtitle">表4</p>
${table4}
<p class="src">統計年次は2023年。World Bank資料により作成。</p>
<div class="memo">ＰとＱは、コンテナ取扱量はほぼ同じであるが、商品貿易額は大きく異なる。図4から読み取ると、Ｑの商品貿易額1億ドル当たりのコンテナ取扱量は、日本の約（　Ｅ　）である。</div>
<p>Ｅ　カ　2分の1　　キ　5分の1</p>
${two2('Ｐ', ['メキシコ', 'フィリピン'], 'Ｅ', ['カ', 'キ'])}
</section>
<p class="src" style="margin-top:32px">統計の出典：World Bank, World Development Indicators（2026年12月取得。航空・鉄道は ICAO・各国資料、通信は ITU、コンテナは UNCTAD による）。地図：Natural Earth（world-atlas）。</p>`;

const html = `<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>通し演習12 第1問 交通・通信</title>
${style}
<style>u{text-decoration:none;border-bottom:1.5px solid #000}.row svg{width:280px}</style>
</head><body><main>${P}</main></body></html>`;
writeFileSync(outDir + 'index.html', html);
console.log('wrote', (html.length / 1024).toFixed(0), 'KB');
