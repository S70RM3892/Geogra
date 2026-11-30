// 通し演習10 第1問 世界のエネルギー消費と人々の生活 — World Bank API のデータで作成
import { writeFileSync, readFileSync, mkdirSync } from 'node:fs';
import { map, lineChart } from './figs.mjs';
const here = new URL('.', import.meta.url).pathname;
const style = readFileSync(here + 'page_style.html', 'utf-8');
const outDir = new URL('../practice/m10_q1_energy/', import.meta.url).pathname;
mkdirSync(outDir, { recursive: true });
const W = JSON.parse(readFileSync(here + 'data/m10_q1_energy.json', 'utf-8')).data;
const nums = ['①', '②', '③', '④', '⑤', '⑥'];
const FONT = `font-family="'Hiragino Mincho ProN','Yu Mincho','IPAMincho',serif"`;
const choices = (head, rows) => {
  let t = `<table class="ch"><tr><th></th>${rows[0].map((_, i) => `<th>${nums[i]}</th>`).join('')}</tr>`;
  head.forEach((h, r) => { t += `<tr><th>${h}</th>${rows[r].map((c) => `<td>${c}</td>`).join('')}</tr>`; });
  return t + '</table>';
};
const perm3 = (a, b, c) => [[a, a, b, b, c, c], [b, c, a, c, a, b], [c, b, c, a, b, a]];
const mark = (n) => `<span class="mark">${n}</span>`;
const g = (c, k, y) => { const x = W[c]?.[k]?.[String(y)]; if (x == null) throw new Error(`missing ${c} ${k} ${y}`); return x; };
const tbl = (head, rows) => `<table><tr>${head.map((h) => `<th>${h}</th>`).join('')}</tr>${rows.map((r) => `<tr>${r.map((c, i) => (i === 0 ? `<th>${c}</th>` : `<td>${c}</td>`)).join('')}</tr>`).join('')}</table>`;
const fmt = (n) => Math.round(n).toLocaleString('en-US');

// ---------- 問1: 地図＋両対数の散布図 ----------
// 地図の記号: A=イギリス, B=フィンランド, C=カナダ, D=サウジアラビア（面で塗り、湾岸の小国と取り違えないようにする）
const fig1 = map({
  width: 600, height: 300, extent: [[-142, 14], [58, 72]], rotate: [42, 0], detail: 110,
  shaded: [
    { id: '826', fill: '#555', label: 'A', at: [-17, 54] },
    { id: '246', fill: '#555', label: 'B', at: [36, 66] },
    { id: '124', fill: '#555', label: 'C', at: [-86, 58.5] },
    { id: '682', fill: '#555', label: 'D', at: [45, 24] },
  ],
});
// 図2・表1の①〜④: ①イギリス ②サウジアラビア ③フィンランド ④カナダ（GNIは③と④、消費量は②と④、純輸入率は①と③がほぼ同じ）
const Q1Y = 2022;
const q1pts = [['①', 'GBR'], ['②', 'SAU'], ['③', 'FIN'], ['④', 'CAN']];
function scatterLog() {
  const width = 520, height = 400, L = 62, R = 18, T = 26, B = 50;
  const w = width - L - R, h = height - T - B;
  const x0 = Math.log10(200), x1 = Math.log10(200000), y0 = Math.log10(50), y1 = Math.log10(50000);
  const X = (v) => L + ((Math.log10(v) - x0) / (x1 - x0)) * w;
  const Y = (v) => T + h - ((Math.log10(v) - y0) / (y1 - y0)) * h;
  let s = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}"><rect width="${width}" height="${height}" fill="#fff"/>`;
  // 補助目盛
  for (let d = 2; d <= 5; d++) for (let m = 1; m <= 9; m++) {
    const v = m * 10 ** d; if (v < 200 || v > 200000) continue;
    s += `<line x1="${X(v)}" y1="${T}" x2="${X(v)}" y2="${T + h}" stroke="${m === 1 ? '#bbb' : '#eee'}" stroke-width="0.6"/>`;
  }
  for (let d = 1; d <= 4; d++) for (let m = 1; m <= 9; m++) {
    const v = m * 10 ** d; if (v < 50 || v > 50000) continue;
    s += `<line x1="${L}" y1="${Y(v)}" x2="${L + w}" y2="${Y(v)}" stroke="${m === 1 ? '#bbb' : '#eee'}" stroke-width="0.6"/>`;
  }
  for (const v of [1000, 10000, 100000]) s += `<text x="${X(v)}" y="${T + h + 16}" font-size="11" text-anchor="middle" ${FONT}>${fmt(v)}</text>`;
  for (const v of [100, 1000, 10000]) s += `<text x="${L - 5}" y="${Y(v) + 4}" font-size="11" text-anchor="end" ${FONT}>${fmt(v)}</text>`;
  s += `<text x="${L + w / 2}" y="${T + h + 36}" font-size="12" text-anchor="middle" ${FONT}>1人当たりGNI（ドル）</text>`;
  s += `<text x="${L - 4}" y="${T - 10}" font-size="11" text-anchor="start" ${FONT}>1人当たり一次エネルギー消費量（石油換算kg）</text>`;
  s += `<rect x="${L}" y="${T}" width="${w}" height="${h}" fill="none" stroke="#000"/>`;
  const special = new Set(q1pts.map((p) => p[1]));
  for (const c of Object.keys(W)) {
    if (special.has(c)) continue;
    const e = W[c]['EG.USE.PCAP.KG.OE']?.[Q1Y], gni = W[c]['NY.GNP.PCAP.CD']?.[Q1Y];
    if (e == null || gni == null) continue;
    s += `<circle cx="${X(gni)}" cy="${Y(e)}" r="2.6" fill="#fff" stroke="#888" stroke-width="0.9"/>`;
  }
  const lab = (x, y, t, dx, dy) => `<rect x="${x + dx - 2}" y="${y + dy - 13}" width="${t.length * 13 + 4}" height="17" fill="#fff" opacity="0.85"/><text x="${x + dx}" y="${y + dy}" font-size="14" font-weight="bold" ${FONT}>${t}</text>`;
  const offs = { GBR: [7, 16], SAU: [-24, -6], FIN: [8, 14], CAN: [8, -4] };
  for (const [t, c] of q1pts) {
    const x = X(g(c, 'NY.GNP.PCAP.CD', Q1Y)), y = Y(g(c, 'EG.USE.PCAP.KG.OE', Q1Y));
    s += `<circle cx="${x}" cy="${y}" r="4.6" fill="#000"/>`;
    s += lab(x, y, t, ...offs[c]);
  }
  s += `<circle cx="${L + 12}" cy="${T + h - 14}" r="2.6" fill="#fff" stroke="#888" stroke-width="0.9"/><text x="${L + 20}" y="${T + h - 10}" font-size="11" ${FONT}>その他の国</text>`;
  return s + '</svg>';
}

const q1tbl = tbl(['', 'エネルギーの純輸入率（%）'], q1pts.map(([t, c]) => [t, g(c, 'EG.IMP.CONS.ZS', Q1Y).toFixed(1).replace('-', '−')]));

// ---------- 問2: 表2 ----------
const q2c = [['カンボジア', 'KHM'], ['ケニア', 'KEN'], ['スリランカ', 'LKA'], ['エチオピア', 'ETH'], ['日本', 'JPN']];
const table2q2 = `<table>
<tr><th rowspan="2"></th><th rowspan="2">電力にアクセスできる<br>人口の割合（%）</th><th colspan="2">クリーンな調理用燃料・<br>技術を利用できる人口の割合（%）</th><th rowspan="2">最終エネルギー消費に<br>占める再生可能<br>エネルギーの割合（%）</th></tr>
<tr><th>都市部</th><th>農村部</th></tr>
${q2c.map(([n, c]) => `<tr><th>${n}</th><td>${g(c, 'EG.ELC.ACCS.ZS', 2022).toFixed(0)}</td><td>${g(c, 'EG.CFT.ACCS.UR.ZS', 2022).toFixed(0)}</td><td>${g(c, 'EG.CFT.ACCS.RU.ZS', 2022).toFixed(0)}</td><td>${g(c, 'EG.FEC.RNEW.ZS', 2021).toFixed(1)}</td></tr>`).join('\n')}
</table>`;

// ---------- 問3: 2指標×3時点の矢印図 ----------
// ア=ガーナ, イ=インドネシア, ウ=バングラデシュ（人口密度はインドネシアとガーナがほぼ同じ、GNIはガーナとバングラデシュが近い）
const q3 = [['ア', 'GHA'], ['イ', 'IDN'], ['ウ', 'BGD']];
const Q3Y = [2000, 2015, 2023];
function arrowChart() {
  const width = 470, height = 430, L = 54, R = 20, T = 30, B = 52;
  const w = width - L - R, h = height - T - B;
  const X = (v) => L + (v / 100) * w, Y = (v) => T + h - (v / 100) * h;
  let s = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}"><rect width="${width}" height="${height}" fill="#fff"/>`;
  s += `<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#000"/></marker></defs>`;
  for (let v = 0; v <= 100; v += 20) {
    s += `<line x1="${X(v)}" y1="${T}" x2="${X(v)}" y2="${T + h}" stroke="#ddd" stroke-width="0.6"/><line x1="${L}" y1="${Y(v)}" x2="${L + w}" y2="${Y(v)}" stroke="#ddd" stroke-width="0.6"/>`;
    s += `<text x="${X(v)}" y="${T + h + 16}" font-size="11" text-anchor="middle" ${FONT}>${v}</text><text x="${L - 6}" y="${Y(v) + 4}" font-size="11" text-anchor="end" ${FONT}>${v}</text>`;
  }
  s += `<rect x="${L}" y="${T}" width="${w}" height="${h}" fill="none" stroke="#000"/>`;
  s += `<text x="${L + w / 2}" y="${T + h + 36}" font-size="12" text-anchor="middle" ${FONT}>電力にアクセスできる人口の割合（%）</text>`;
  s += `<text x="${L - 4}" y="${T - 12}" font-size="11" ${FONT}>クリーンな調理用燃料・技術を利用できる人口の割合（%）</text>`;
  const offs = { GHA: [-26, -6], IDN: [-30, 2], BGD: [-8, 26] };
  const dashes = { GHA: '', IDN: '7 4', BGD: '2.5 2.5' };
  for (const [t, c] of q3) {
    const P = Q3Y.map((y) => [X(g(c, 'EG.ELC.ACCS.ZS', y)), Y(g(c, 'EG.CFT.ACCS.ZS', y))]);
    for (let i = 0; i < P.length - 1; i++) {
      const [ax, ay] = P[i], [bx, by] = P[i + 1];
      const d = Math.hypot(bx - ax, by - ay), sh = 6;
      s += `<line x1="${ax + ((bx - ax) * sh) / d}" y1="${ay + ((by - ay) * sh) / d}" x2="${bx - ((bx - ax) * sh) / d}" y2="${by - ((by - ay) * sh) / d}" stroke="#000" stroke-width="1.6" stroke-dasharray="${dashes[c]}" marker-end="url(#ah)"/>`;
    }
    s += `<circle cx="${P[0][0]}" cy="${P[0][1]}" r="4.2" fill="#fff" stroke="#000" stroke-width="1.4"/>`;
    s += `<circle cx="${P[1][0]}" cy="${P[1][1]}" r="3" fill="#888" stroke="#000" stroke-width="0.8"/>`;
    s += `<circle cx="${P[2][0]}" cy="${P[2][1]}" r="4.6" fill="#000"/>`;
    const [lx, ly] = P[2];
    s += `<rect x="${lx + offs[c][0] - 2}" y="${ly + offs[c][1] - 14}" width="20" height="18" fill="#fff" opacity="0.85"/><text x="${lx + offs[c][0]}" y="${ly + offs[c][1]}" font-size="15" font-weight="bold" ${FONT}>${t}</text>`;
  }
  // 凡例
  const lx = L + 14, ly = T + 16;
  s += `<rect x="${lx - 6}" y="${ly - 12}" width="200" height="42" fill="#fff" stroke="#000" stroke-width="0.6"/>`;
  [['ア', 'GHA'], ['イ', 'IDN'], ['ウ', 'BGD']].forEach(([t, c], i) => {
    const x = lx + i * 64;
    s += `<text x="${x}" y="${ly + 23}" font-size="11" ${FONT}>${t}</text><line x1="${x + 14}" y1="${ly + 19}" x2="${x + 46}" y2="${ly + 19}" stroke="#000" stroke-width="1.6" stroke-dasharray="${dashes[c]}"/>`;
  });
  s += `<circle cx="${lx + 4}" cy="${ly - 1}" r="4.2" fill="#fff" stroke="#000" stroke-width="1.4"/><text x="${lx + 12}" y="${ly + 3}" font-size="11" ${FONT}>2000年</text>`;
  s += `<circle cx="${lx + 70}" cy="${ly - 1}" r="3" fill="#888" stroke="#000" stroke-width="0.8"/><text x="${lx + 78}" y="${ly + 3}" font-size="11" ${FONT}>2015年</text>`;
  s += `<circle cx="${lx + 134}" cy="${ly - 1}" r="4.6" fill="#000"/><text x="${lx + 142}" y="${ly + 3}" font-size="11" ${FONT}>2023年</text>`;
  return s + '</svg>';
}
const table3q3 = tbl(['', '人口密度（人/km²）', '1人当たりGNI（ドル）'],
  [['インドネシア', 'IDN'], ['ガーナ', 'GHA'], ['バングラデシュ', 'BGD']].map(([n, c]) => [n, fmt(g(c, 'EN.POP.DNST', 2023)), fmt(g(c, 'NY.GNP.PCAP.CD', 2023))]));

// ---------- 問4: 1人当たりCO2の推移＋人口 ----------
// P=日本, Q=ドイツ（韓国は名前つきの参照線）
const yrs = []; for (let y = 1990; y <= 2023; y++) yrs.push(y);
const co2 = (c) => yrs.map((y) => g(c, 'EN.GHG.CO2.PC.CE.AR5', y));
function co2Chart() {
  const width = 560, height = 380, L = 50, R = 56, T = 28, B = 40;
  const w = width - L - R, h = height - T - B, yMax = 14, yMin = 4;
  const X = (v) => L + ((v - 1990) / (2023 - 1990)) * w;
  const Y = (v) => T + h - ((v - yMin) / (yMax - yMin)) * h;
  let s = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}"><rect width="${width}" height="${height}" fill="#fff"/>`;
  for (let v = yMin; v <= yMax; v += 0.5) {
    s += `<line x1="${L}" y1="${Y(v)}" x2="${L + w}" y2="${Y(v)}" stroke="${v === yMin ? '#000' : v % 1 ? '#f0f0f0' : '#bbb'}" stroke-width="${v === yMin ? 1 : 0.6}"/>`;
    if (v % 1 === 0) s += `<text x="${L - 6}" y="${Y(v) + 4}" font-size="11" text-anchor="end" ${FONT}>${v}</text>`;
  }
  for (let y = 1990; y <= 2023; y++) {
    if (y % 5 === 0) s += `<line x1="${X(y)}" y1="${T}" x2="${X(y)}" y2="${T + h}" stroke="#ddd" stroke-width="0.6"/><text x="${X(y)}" y="${T + h + 18}" font-size="11" text-anchor="middle" ${FONT}>${y}</text>`;
    s += `<line x1="${X(y)}" y1="${T + h}" x2="${X(y)}" y2="${T + h + (y % 5 === 0 ? 5 : 3)}" stroke="#000" stroke-width="0.8"/>`;
  }
  s += `<text x="${X(2023)}" y="${T + h + 18}" font-size="11" text-anchor="middle" ${FONT}>2023</text>`;
  s += `<line x1="${L}" y1="${T}" x2="${L}" y2="${T + h}" stroke="#000"/>`;
  s += `<text x="${L - 6}" y="${T - 10}" font-size="11" text-anchor="end" ${FONT}>（t）</text>`;
  s += `<text x="${L + w + 6}" y="${T + h + 18}" font-size="11" ${FONT}>（年）</text>`;
  // Q（灰色の太線）を下に描き、P（黒の破線）と重なっても見分けられるようにする
  const ser = [['Ｑ', 'DEU', '', 6, '#9a9a9a', 3.6], ['韓国', 'KOR', '', 0, '#000', 1.8], ['Ｐ', 'JPN', '7 4', -3, '#000', 2]];
  for (const [n, c, dash, dy, col, sw] of ser) {
    const v = co2(c);
    s += `<polyline points="${yrs.map((y, i) => `${X(y)},${Y(v[i])}`).join(' ')}" fill="none" stroke="${col}" stroke-width="${sw}" stroke-dasharray="${dash}" stroke-linejoin="round"/>`;
    s += `<text x="${L + w + 8}" y="${Y(v[v.length - 1]) + 5 + dy}" font-size="15" ${FONT}>${n}</text>`;
  }
  return s + '</svg>';
}
const fig3 = co2Chart();
const pop = (c, y) => fmt(g(c, 'SP.POP.TOTL', y) / 1e4);
const table4 = tbl(['', '2011年（万人）', '2013年（万人）'], [['日本', 'JPN'], ['ドイツ', 'DEU']].map(([n, c]) => [n, pop(c, 2011), pop(c, 2013)]));

const P = `
<h1>第1問　世界のエネルギー消費と人々の生活（配点 13）</h1>
<p class="meta">解答番号 1 〜 4 ／ 目標 7分 ／ 通し演習10</p>
<p class="lead">世界のエネルギー消費と人々の生活に関する次の問い（問1〜4）に答えよ。</p>

<section>
<p><span class="q">問1</span>　エネルギーの消費量や需給の構造は、所得水準や自然環境などによって国ごとに異なる。次の図1中のA〜Dは、いくつかの国の位置を示したものである。後の図2は、世界の国々について、1人当たりGNI（国民総所得）と1人当たり一次エネルギー消費量を示したものであり、後の表1は、図2中の①〜④の国について、エネルギーの純輸入率を示したものである。①〜④はA〜Dのいずれかである。Bに該当するものを、図2・表1中の①〜④のうちから一つ選べ。${mark(1)}</p>
<p class="figtitle">図1</p>${fig1}
<p class="figtitle">図2</p>${scatterLog()}
<p class="src">縦軸・横軸とも対数目盛。データが得られない国は示していない。</p>
<p class="figtitle">表1</p>
${q1tbl}
<p class="src">純輸入率＝（エネルギーの輸入量−輸出量）÷一次エネルギー消費量×100。マイナスの値は、輸出量が輸入量を上回ることを示す。<br>統計年次は図2・表1とも2022年。World Bank資料（IEAの統計を含む）により作成。</p>
</section>

<section>
<p><span class="q">問2</span>　次の表2は、いくつかの国について、電力へのアクセスと調理用の燃料などに関する指標を示したものである。表2に関することがらについて述べた後の文章中の下線部①〜④のうちから、<b>適当でないもの</b>を一つ選べ。${mark(2)}</p>
<p class="figtitle">表2</p>
${table2q2}
<p class="src">クリーンな調理用燃料・技術は、電気、LPガス、天然ガス、バイオガス、太陽熱などを指し、薪、木炭、作物の残りかす、灯油などは含まない。<br>再生可能エネルギーの割合は2021年、それ以外は2022年。World Bank資料により作成。</p>
<div class="memo">表2の日本以外の4か国はいずれも、最終エネルギー消費に占める再生可能エネルギーの割合が日本より高い。これには、①<u>これらの国では、薪や木炭などの伝統的なバイオマス燃料が家庭の調理などに多く使われ、それが再生可能エネルギーとして数えられていること</u>が大きく影響している。<br>
次に調理用の燃料を見ると、②<u>日本以外の4か国はいずれも、農村部でクリーンな調理用燃料・技術を利用できる人の割合が、都市部より20ポイント以上低い</u>。この背景として、③<u>農村部では、LPガスなどの燃料を販売・配送する網が都市部ほど整っておらず、薪や作物の残りかすを身近で集めて燃料にしやすいこと</u>があげられる。さらに、電力の普及との関係を見ると、④<u>日本以外の4か国では、電力にアクセスできる人口の割合が高い国ほど、農村部でクリーンな調理用燃料・技術を利用できる人の割合が高い</u>。</div>
</section>

<section>
<p><span class="q">問3</span>　次の図3は、インドネシア、ガーナ、バングラデシュの3か国について、電力にアクセスできる人口の割合と、クリーンな調理用燃料・技術を利用できる人口の割合の変化を示したものであり、ア〜ウは3か国のいずれかである。また、後の表3は、3か国の人口密度と1人当たりGNIを示したものである。ア〜ウと国名との正しい組合せを、後の①〜⑥のうちから一つ選べ。${mark(3)}</p>
<p class="figtitle">図3</p>${arrowChart()}
<p class="src">クリーンな調理用燃料・技術の定義は問2の表2の注と同じ。World Bank資料により作成。</p>
<p class="figtitle">表3</p>
${table3q3}
<p class="src">統計年次は2023年。World Bank資料により作成。</p>
${choices(['ア', 'イ', 'ウ'], perm3('インドネシア', 'ガーナ', 'バングラデシュ'))}
</section>

<section>
<p><span class="q">問4</span>　次の図4は、日本、ドイツ、韓国の3か国について、1人当たり二酸化炭素排出量の推移を示したものであり、ＰとＱは日本とドイツのいずれかである。また、後の表4は、日本とドイツの人口を示したものである。後の文章中の空欄Ｅには、後の文カ〜クのいずれかが当てはまる。日本に該当するものと、空欄Ｅに当てはまる文との組合せとして最も適当なものを、後の①〜⑥のうちから一つ選べ。${mark(4)}</p>
<p class="figtitle">図4</p>${fig3}
<p class="src">二酸化炭素排出量には、土地利用の変化や林業によるものを含まない。EDGAR（World Bank資料）により作成。</p>
<p class="figtitle">表4</p>
${table4}
<p class="src">年央の推計人口。World Bank資料により作成。</p>
<div class="memo">図4と表4から、2011年から2013年にかけてのＰの二酸化炭素排出量の総量について考えると、（　Ｅ　）。</div>
<p>カ　総量は増加し、その増加率は1人当たり排出量の増加率より大きい<br>
キ　総量は増加し、その増加率は1人当たり排出量の増加率より小さい<br>
ク　総量は減少し、その減少率は1人当たり排出量の減少率より大きい</p>
${choices(['日本', 'Ｅ'], [['Ｐ', 'Ｐ', 'Ｐ', 'Ｑ', 'Ｑ', 'Ｑ'], ['カ', 'キ', 'ク', 'カ', 'キ', 'ク']])}
</section>
<p class="src" style="margin-top:32px">統計の出典：World Bank, World Development Indicators（2026年11月取得。エネルギー消費量と再生可能エネルギーの割合はIEA、電力・調理用燃料へのアクセスはTracking SDG 7、二酸化炭素排出量はEDGARによる）。地図：Natural Earth（world-atlas）。</p>`;

const html = `<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>通し演習10 第1問 エネルギーと生活</title>
${style}
<style>u{text-decoration:none;border-bottom:1.5px solid #000}</style>
</head><body><main>${P}</main></body></html>`;
writeFileSync(outDir + 'index.html', html);
console.log('wrote', (html.length / 1024).toFixed(0), 'KB');
