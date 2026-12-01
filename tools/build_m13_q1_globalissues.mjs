// 通し演習13 第1問 地球的課題と国際協力 — World Bank API のデータで作成
// データ: tools/data/m13_q1_globalissues.json（tools/build_m13_q1_globalissues_data.py が取得、World Bank WDI）
import { writeFileSync, readFileSync, mkdirSync } from 'node:fs';
import { map } from './figs.mjs';
const here = new URL('.', import.meta.url).pathname;
const style = readFileSync(here + 'page_style.html', 'utf-8');
const outDir = new URL('../practice/m13_q1_globalissues/', import.meta.url).pathname;
mkdirSync(outDir, { recursive: true });
const J = JSON.parse(readFileSync(here + 'data/m13_q1_globalissues.json', 'utf-8'));
const D = J.data;
const nums = ['①', '②', '③', '④', '⑤', '⑥', '⑦', '⑧'];
const FONT = `font-family="'Hiragino Mincho ProN','Yu Mincho','IPAMincho',serif"`;
const choices = (head, rows) => {
  let t = `<table class="ch"><tr><th></th>${rows[0].map((_, i) => `<th>${nums[i]}</th>`).join('')}</tr>`;
  head.forEach((h, r) => { t += `<tr><th>${h}</th>${rows[r].map((c) => `<td>${c}</td>`).join('')}</tr>`; });
  return t + '</table>';
};
// 縦に並べる選択肢の表（8択など）
const vchoices = (head, rows) => `<table class="ch vch"><tr><th></th>${head.map((h) => `<th>${h}</th>`).join('')}</tr>${rows.map((r, i) => `<tr><th>${nums[i]}</th>${r.map((c) => `<td>${c}</td>`).join('')}</tr>`).join('')}</table>`;
const perm3 = (a, b, c) => [[a, a, b, b, c, c], [b, c, a, c, a, b], [c, b, c, a, b, a]];
const mark = (n) => `<span class="mark">${n}</span>`;
const g = (c, k, y) => { const x = D[c]?.[k]?.[String(y)]; if (x == null) throw new Error(`missing ${c} ${k} ${y}`); return x; };
const f1 = (x) => x.toFixed(1);
const svgOpen = (w, h) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}"><rect width="${w}" height="${h}" fill="#fff"/>`;
const txt = (x, y, s, { size = 11, anchor = 'middle', bold = false, fill = '#000' } = {}) =>
  `<text x="${x}" y="${y}" font-size="${size}" text-anchor="${anchor}" ${FONT}${bold ? ' font-weight="bold"' : ''} fill="${fill}">${s}</text>`;
const lbl = (x, y, s, size = 15) => {
  const w = s.length * size * 0.95 + 6, hh = size + 4;
  return `<rect x="${x - w / 2}" y="${y - hh + 4}" width="${w}" height="${hh}" fill="#fff" opacity="0.92"/>` + txt(x, y, s, { size, bold: true });
};
const tbl = (head, rows) => `<table><tr>${head.map((h) => `<th>${h}</th>`).join('')}</tr>${rows.map((r) => `<tr>${r.map((c, i) => (i === 0 ? `<th>${c}</th>` : `<td>${c}</td>`)).join('')}</tr>`).join('')}</table>`;

// ---------- 問1: 援助国の二国間ODA（純額）の地域別配分（2000年・2023年） ----------
// ア=フランス, イ=ドイツ, ウ=イギリス（正解 ⑤）。3か国は2000年の二国間ODAの総額がほぼ同じ（27.8, 28.7, 27.5億ドル）。
// 凡例のＸ（南アジア）とＹ（中東・北アフリカ）を伏せる。Ｘ・Ｙの解読には、2023年にＹがどの国でも大きいこと、
// 注（アフガニスタン・パキスタンは中東・北アフリカに含む）と表1（アフガニスタン・イエメン向けの急増）の突き合わせが要る。
// 解読を逆にすると、イギリスとフランスが入れ替わった ② になる。
const REG = [
  ['SSF', 'サハラ以南アフリカ'], ['SAS', 'Ｘ'], ['MEA', 'Ｙ'],
  ['EAS', '東アジア・太平洋'], ['LCN', 'ラテンアメリカ・カリブ'], ['ECA', 'ヨーロッパ・中央アジア'],
];
const Q1 = [['ア', 'FRA'], ['イ', 'DEU'], ['ウ', 'GBR']];
const Q1Y = [2000, 2023];
const Q1T = [['バングラデシュ', 'BGD'], ['ネパール', 'NPL'], ['アフガニスタン', 'AFG'], ['イエメン', 'YEM']];
const sum3 = (c, y) => Q1.reduce((a, [, d]) => a + g(c, `DC.DAC.${d}L.CD`, y), 0) / 1e8; // 億ドル
const alloc3 = (y) => Q1.reduce((a, [, d]) => a + REG.reduce((b, [r]) => b + g(r, `DC.DAC.${d}L.CD`, y), 0), 0) / 1e8;
// 地域別の額の合計を100とした割合（整数、最大剰余法で合計100にそろえる）
function shares(donor, y) {
  const k = `DC.DAC.${donor}L.CD`;
  const v = REG.map(([r]) => g(r, k, y));
  if (v.some((x) => x < 0)) throw new Error(`negative share ${donor} ${y}`);
  const s = v.reduce((a, b) => a + b, 0);
  const raw = v.map((x) => (x / s) * 100);
  const fl = raw.map(Math.floor);
  let rest = 100 - fl.reduce((a, b) => a + b, 0);
  raw.map((x, i) => [x - Math.floor(x), i]).sort((a, b) => b[0] - a[0]).forEach(([, i]) => { if (rest > 0) { fl[i]++; rest--; } });
  return { raw, int: fl };
}
const FILLS = ['#222', '#888', 'url(#hatch)', '#fff', '#c8c8c8', 'url(#dots)'];
const TEXTFILL = ['#fff', '#fff', '#000', '#000', '#000', '#000'];
function fig1() {
  const width = 640, L = 92, R = 16, T = 70, rowH = 26, gapIn = 4, gapOut = 18;
  const w = width - L - R;
  const height = T + Q1.length * (rowH * 2 + gapIn + gapOut) + 30;
  let o = svgOpen(width, height);
  o += `<defs><pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="6" height="6" fill="#fff"/><line x1="0" y1="0" x2="0" y2="6" stroke="#000" stroke-width="2"/></pattern>`;
  o += `<pattern id="dots" width="5" height="5" patternUnits="userSpaceOnUse"><rect width="5" height="5" fill="#fff"/><circle cx="2.5" cy="2.5" r="1" fill="#000"/></pattern></defs>`;
  // 凡例（2行×3）
  REG.forEach(([, name], i) => {
    const col = i % 3, row = Math.floor(i / 3);
    const x = 20 + col * 205, y = 10 + row * 24;
    o += `<rect x="${x}" y="${y}" width="22" height="14" fill="${FILLS[i]}" stroke="#000" stroke-width="0.8"/>`;
    o += txt(x + 28, y + 12, name, { size: 12, anchor: 'start' });
  });
  let y = T;
  for (const [s, c] of Q1) {
    o += txt(22, y + rowH + gapIn / 2 + 6, s, { size: 17, bold: true });
    for (const yy of Q1Y) {
      const { int } = shares(c, yy);
      o += txt(L - 8, y + rowH / 2 + 4, `${yy}年`, { size: 12, anchor: 'end' });
      let x = L;
      int.forEach((v, i) => {
        const bw = (v / 100) * w;
        o += `<rect x="${x}" y="${y}" width="${bw}" height="${rowH}" fill="${FILLS[i]}" stroke="#000" stroke-width="0.8"/>`;
        if (v >= 3) {
          const lw = Math.min(20, bw - 3);
          if (FILLS[i].startsWith('url')) o += `<rect x="${x + bw / 2 - lw / 2}" y="${y + rowH / 2 - 8}" width="${lw}" height="15" fill="#fff"/>`;
          o += txt(x + bw / 2, y + rowH / 2 + 4, v, { size: 11, fill: TEXTFILL[i] });
        }
        x += bw;
      });
      y += rowH + gapIn;
    }
    y += gapOut - gapIn;
  }
  const yb = y - gapOut + 10;
  for (let v = 0; v <= 100; v += 20) {
    const x = L + (v / 100) * w;
    o += `<line x1="${x}" y1="${yb - 4}" x2="${x}" y2="${yb}" stroke="#000"/>` + txt(x, yb + 13, v, { size: 10 });
  }
  o += `<line x1="${L}" y1="${yb}" x2="${L + w}" y2="${yb}" stroke="#000"/>` + txt(L + w, yb + 26, '（%）', { size: 10, anchor: 'end' });
  return o + '</svg>';
}

// ---------- 問2: 日本の二国間ODA（純額）の推移（4か国） ----------
// ア インド　イ ベトナム　ウ 中国　エ インドネシア。ベトナムとインドネシアの組合せを問う（正解 ④＝イ・エ）
// ウとエの判別（2020年代に正へ戻るか、表2の2023年の所得）を必須にする。
const Q2 = [['ア', 'IND'], ['イ', 'VNM'], ['ウ', 'CHN'], ['エ', 'IDN']];
const Q2T = [['中国', 'CHN'], ['インドネシア', 'IDN'], ['ベトナム', 'VNM'], ['インド', 'IND']];
const jp = (c, y) => g(c, 'DC.DAC.JPNL.CD', y) / 1e8; // 億ドル
function fig2() {
  const width = 620, height = 360, L = 52, R = 22, T = 18, B = 40, y0 = 2000, y1 = 2023, vMin = -15, vMax = 35;
  const w = width - L - R, h = height - T - B;
  const X = (yr) => L + ((yr - y0) / (y1 - y0)) * w, Y = (v) => T + h - ((v - vMin) / (vMax - vMin)) * h;
  let o = svgOpen(width, height);
  for (let v = vMin; v <= vMax; v += 5) {
    o += `<line x1="${L}" y1="${Y(v)}" x2="${L + w}" y2="${Y(v)}" stroke="${v === 0 ? '#000' : '#ddd'}" stroke-width="${v === 0 ? 1.2 : 0.8}"/>`;
    o += txt(L - 6, Y(v) + 4, v, { size: 11, anchor: 'end' });
  }
  for (let yr = y0; yr <= y1; yr += 1) {
    o += `<line x1="${X(yr)}" y1="${T + h}" x2="${X(yr)}" y2="${T + h + 4}" stroke="#000"/>`;
    if (yr % 5 === 0) o += txt(X(yr), T + h + 17, yr, { size: 11 });
  }
  o += txt(X(y1), T + h + 17, `${y1}`, { size: 11 });
  o += `<rect x="${L}" y="${T}" width="${w}" height="${h}" fill="none" stroke="#000"/>`;
  o += txt(L + w / 2, T + h + 34, '（年）', { size: 11 });
  o += `<text x="14" y="${T + h / 2}" font-size="12" text-anchor="middle" ${FONT} transform="rotate(-90 14 ${T + h / 2})">億ドル</text>`;
  const style = {
    IDN: { dash: '', mk: 'square' }, VNM: { dash: '7 4', mk: 'circle' },
    IND: { dash: '', mk: 'tri' }, CHN: { dash: '2 3', mk: 'open' },
  };
  const marker = (k, x, y) => {
    if (k === 'square') return `<rect x="${x - 3}" y="${y - 3}" width="6" height="6" fill="#000"/>`;
    if (k === 'circle') return `<circle cx="${x}" cy="${y}" r="3.2" fill="#000"/>`;
    if (k === 'tri') return `<path d="M${x},${y - 4} L${x + 4},${y + 3} L${x - 4},${y + 3} z" fill="#fff" stroke="#000" stroke-width="1.2"/>`;
    return `<circle cx="${x}" cy="${y}" r="3.2" fill="#fff" stroke="#000" stroke-width="1.2"/>`;
  };
  for (const [, c] of Q2) {
    const pts = [];
    for (let yr = y0; yr <= y1; yr++) pts.push([X(yr), Y(jp(c, yr))]);
    o += `<polyline points="${pts.map((p) => p.map((v) => v.toFixed(1)).join(',')).join(' ')}" fill="none" stroke="#000" stroke-width="1.6" ${style[c].dash ? `stroke-dasharray="${style[c].dash}"` : ''}/>`;
    pts.forEach(([x, y]) => { o += marker(style[c].mk, x, y); });
  }
  // 記号の位置（線が重ならない場所に置く）
  const at = { IDN: [2014, -11.9, 0, 20], VNM: [2012, 16.5, -4, -10], IND: [2023, 28.9, -14, -10], CHN: [2022, -6.1, 0, 22] };
  for (const [s, c] of Q2) {
    const [yr, , dx, dy] = at[c];
    const v = jp(c, yr);
    o += lbl(X(yr) + dx, Y(v) + dy, s, 15);
  }
  return o + '</svg>';
}

// ---------- 問3: 西アジアの難民（受け入れ・出身） ----------
// 地図: A=トルコ, B=シリア, C=ヨルダン, D=イラク。グラフ: ア シリア　イ ヨルダン　ウ イラク　エ トルコ
// 凡例を伏せる: P（実線）＝その国の出身の難民の数、Q（破線）＝その国が受け入れている難民の数。
// Ｄのグラフと P の内容の組合せ（8択、正解 ⑥＝ウ・出身）
const fig3map = map({
  width: 440, height: 330, extent: [[26, 28], [49, 42.5]], rotate: [-38, 0], detail: 10,
  shaded: [
    { id: '792', fill: '#999', label: 'A', at: [33.5, 39.2] },
    { id: '760', fill: '#999', label: 'B', at: [38.6, 35.0] },
    { id: '400', fill: '#999', label: 'C', at: [36.6, 30.9] },
    { id: '368', fill: '#999', label: 'D', at: [43.6, 32.6] },
  ],
});
const fig3 = fig3map.replace('stroke="#777" stroke-width="0.4"', 'stroke="#000" stroke-width="1.1"');
const Q3 = [['ア', 'SYR'], ['イ', 'JOR'], ['ウ', 'IRQ'], ['エ', 'TUR']];
const ref = (c, k, y) => (D[c]?.[k]?.[String(y)] ?? 0) / 1e4; // 万人
function panel3(s, c) {
  const width = 300, height = 200, L = 40, R = 10, T = 26, B = 26, y0 = 2000, y1 = 2023, vMax = 700;
  const w = width - L - R, h = height - T - B;
  const X = (yr) => L + ((yr - y0) / (y1 - y0)) * w, Y = (v) => T + h - (v / vMax) * h;
  let o = svgOpen(width, height);
  o += txt(L + 14, 18, s, { size: 16, bold: true });
  for (let v = 0; v <= vMax; v += 100) {
    o += `<line x1="${L}" y1="${Y(v)}" x2="${L + w}" y2="${Y(v)}" stroke="${v ? '#ddd' : '#000'}" stroke-width="0.7"/>`;
    if (v % 200 === 0) o += txt(L - 4, Y(v) + 4, v, { size: 10, anchor: 'end' });
  }
  for (let yr = y0; yr <= y1; yr += 5) {
    o += `<line x1="${X(yr)}" y1="${T + h}" x2="${X(yr)}" y2="${T + h + 3}" stroke="#000"/>` + txt(X(yr), T + h + 14, yr, { size: 10 });
  }
  o += `<rect x="${L}" y="${T}" width="${w}" height="${h}" fill="none" stroke="#000"/>`;
  const line = (k, dash) => {
    const pts = [];
    for (let yr = y0; yr <= y1; yr++) pts.push(`${X(yr).toFixed(1)},${Y(ref(c, k, yr)).toFixed(1)}`);
    return `<polyline points="${pts.join(' ')}" fill="none" stroke="#000" stroke-width="${dash ? 1.8 : 2}" ${dash ? `stroke-dasharray="${dash}"` : ''}/>`;
  };
  o += line('SM.POP.RHCR.EO', '');
  o += line('SM.POP.RHCR.EA', '6 3');
  o += txt(width - R - 2, T - 6, '（万人）', { size: 10, anchor: 'end' });
  return o + '</svg>';
}
function legend3() {
  let o = svgOpen(260, 26);
  o += `<line x1="20" y1="13" x2="64" y2="13" stroke="#000" stroke-width="2"/>` + txt(72, 18, 'Ｐ', { size: 14, anchor: 'start', bold: true });
  o += `<line x1="140" y1="13" x2="184" y2="13" stroke="#000" stroke-width="1.8" stroke-dasharray="6 3"/>` + txt(192, 18, 'Ｑ', { size: 14, anchor: 'start', bold: true });
  return o + '</svg>';
}

// ---------- 問4: 栄養不足と安全な水（4か国、2005年・2022年） ----------
// 正解 ③（エチオピアの栄養不足の人の数は 78.4×36.4%≒2,850万人 → 125.4×20.6%≒2,580万人 で減少）
const Q4 = [['インド', 'IND'], ['ナイジェリア', 'NGA'], ['エチオピア', 'ETH'], ['コンゴ民主共和国', 'COD']];
const P = (c, y) => g(c, 'SP.POP.TOTL', y) / 1e6;

const html0 = `
<h1>第1問　地球的課題と国際協力（配点 13）</h1>
<p class="meta">解答番号 1 〜 4 ／ 目標 7分 ／ 通し演習13</p>
<p class="lead">地球的課題と国際協力に関する次の問い（問1〜4）に答えよ。</p>

<section>
<p><span class="q">問1</span>　政府開発援助（ODA）を供与する国によって、援助を配分する地域には違いがみられる。次の図1は、イギリス、フランス、ドイツのいずれかであるア〜ウについて、二国間ODA（純額）の地域別の配分を、2000年と2023年について示したものである。ア〜ウの二国間ODAの総額は、2000年にはいずれも27億〜29億ドルであった。また、表1は、ア〜ウの3か国からの二国間ODA（純額）の合計のうち、いくつかの国が受け取った額を示したものである。ア〜ウと国名との正しい組合せを、下の①〜⑥のうちから一つ選べ。${mark(1)}</p>
<p class="figtitle">図1</p>
${fig1()}
<p class="src">地域を特定できる援助額の合計を100とした割合。3%未満の数値は省略した。地域区分は世界銀行による。ＸとＹは、南アジアと中東・北アフリカのいずれかである。中東・北アフリカにはアフガニスタンとパキスタンを含み、南アジアにはこれらを含まない。ヨーロッパ・中央アジアは高所得国を除く（旧ソ連諸国、バルカン半島諸国、トルコなど）。<br>OECD（DAC）の統計をもとにしたWorld Bank資料により作成。</p>
<p class="figtitle">表1</p>
${tbl(['', ...Q1Y.map((y) => `${y}年（億ドル）`)], [...Q1T.map(([n, c]) => [n, ...Q1Y.map((y) => f1(sum3(c, y)))]), ['（参考）地域を特定できる額の合計', ...Q1Y.map((y) => f1(alloc3(y)))]])}
<p class="src">ア〜ウの3か国からの額の合計。名目値。OECD（DAC）の統計をもとにしたWorld Bank資料により作成。</p>
${choices(['イギリス', 'フランス', 'ドイツ'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問2</span>　日本のODAには、返済を必要とする資金の貸付（円借款）が多く含まれる。円借款は、所得水準が高い国ほど、供与の対象や条件が限られる。次の図2は、アジアの4か国が日本から受け取った二国間ODA（純額）の推移を示したものであり、表2は、それらの国の1人当たりGNI（国民総所得）を示したものである。図2中のア〜エは、表2中のいずれかの国である。ベトナムとインドネシアに該当するものの組合せとして最も適当なものを、下の①〜④のうちから一つ選べ。${mark(2)}</p>
<p class="figtitle">図2</p>
${fig2()}
<p class="src">純額は、供与額から、過去の貸付の元本の返済額を差し引いた額。値が負のときは、返済額が供与額を上回ったことを示す。<br>OECD（DAC）の統計をもとにしたWorld Bank資料により作成。</p>
<p class="figtitle">表2</p>
${tbl(['', ...Q2T.map(([n]) => n)], [2005, 2015, 2023].map((y) => [`${y}年（ドル）`, ...Q2T.map(([, c]) => g(c, 'NY.GNP.PCAP.CD', y).toLocaleString('en-US'))]))}
<p class="src">アトラス方式によるドル換算額。World Bank資料により作成。</p>
${choices(['ベトナム', 'インドネシア'], [['ア', 'ア', 'イ', 'イ'], ['ウ', 'エ', 'ウ', 'エ']])}
</section>

<section>
<p><span class="q">問3</span>　紛争などによって国外へ逃れた難民の多くは、周辺の国々に受け入れられている。次の図3中のＡ〜Ｄは西アジアの4か国を示したものであり、下の図4中のア〜エは、Ａ〜Ｄのいずれかの国について、その国が受け入れている難民の数と、その国の出身の難民の数の推移を示したものである。図4中のＰとＱは、その国が受け入れている難民の数と、その国の出身の難民の数のいずれかである。Ｄに該当するグラフと、Ｐが示すものとの組合せとして最も適当なものを、下の①〜⑧のうちから一つ選べ。${mark(3)}</p>
<p class="figtitle">図3</p>
${fig3}
<p class="figtitle">図4</p>
${legend3()}
<div class="row">${Q3.map(([s, c]) => panel3(s, c)).join('')}</div>
<p class="src">各年末の値。UNHCR（国連難民高等弁務官事務所）の保護の対象となっている難民の数で、UNRWA（国連パレスチナ難民救済事業機関）の保護の対象となっているパレスチナ難民は含まない。<br>UNHCRの統計をもとにしたWorld Bank資料により作成。</p>
${vchoices(['Ｄに該当するグラフ', 'Ｐが示すもの'], ['ア', 'イ', 'ウ', 'エ'].flatMap((k) => [[k, '受け入れている難民の数'], [k, '出身の難民の数']]))}
</section>

<section>
<p><span class="q">問4</span>　SDGs（持続可能な開発目標）は、飢餓をなくすことや、安全な飲料水をすべての人が利用できるようにすることを目標に掲げている。次の表3は、4か国について、栄養不足人口の割合と、基本的な飲料水を利用できる人口の割合を、2005年と2022年について示したものであり、表4は、それらの国の人口を示したものである。表3・表4をもとに述べた下の文章中の下線部①〜④のうちから、<b>適当でないもの</b>を一つ選べ。${mark(4)}</p>
<p class="figtitle">表3</p>
${tbl(['', '栄養不足人口の割合<br>2005年（%）', '栄養不足人口の割合<br>2022年（%）', '基本的な飲料水を<br>利用できる人口の割合<br>2005年（%）', '基本的な飲料水を<br>利用できる人口の割合<br>2022年（%）'],
  Q4.map(([n, c]) => [n, f1(g(c, 'SN.ITK.DEFC.ZS', 2005)), f1(g(c, 'SN.ITK.DEFC.ZS', 2022)), f1(g(c, 'SH.H2O.BASW.ZS', 2005)), f1(g(c, 'SH.H2O.BASW.ZS', 2022))]))}
<p class="src">栄養不足人口の割合は、必要な熱量（カロリー）を継続して摂取できていない人の割合で、前後の年を含む3年間の平均値。基本的な飲料水は、往復30分以内で汲みに行ける、改善された水源（水道、管理された井戸など）の水。<br>FAO、WHO・UNICEFの統計をもとにしたWorld Bank資料により作成。</p>
<p class="figtitle">表4</p>
${tbl(['', ...Q4.map(([n]) => n)], [2005, 2022].map((y) => [`${y}年（百万人）`, ...Q4.map(([, c]) => f1(P(c, y)))]))}
<p class="src">World Bank資料により作成。</p>
<div class="memo">2005年から2022年にかけて、インドでは、①<u>栄養不足人口の割合が低下し、栄養不足の人の数も5,000万人以上減少した</u>。一方、ナイジェリアでは、②<u>栄養不足人口の割合が2倍以上に上昇し、栄養不足の人の数は3倍以上に増えた</u>。エチオピアでは、③<u>栄養不足人口の割合は大きく低下したが、人口が1.5倍以上に増えたため、栄養不足の人の数は増加した</u>。また、コンゴ民主共和国では、④<u>基本的な飲料水を利用できる人口の割合はやや低下したが、利用できる人の数は1.5倍以上に増えた</u>。</div>
</section>
<p class="src" style="margin-top:32px">統計の出典：World Bank, World Development Indicators（${J.retrieved}取得、最終更新${J.lastupdated['DC.DAC.JPNL.CD']}）。地図：Natural Earth（world-atlas）。</p>`;

const html = `<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>通し演習13 第1問 地球的課題と国際協力</title>
${style}
<style>u{text-decoration:none;border-bottom:1.5px solid #000}table.vch td{text-align:left;padding:2px 12px}</style>
</head><body><main>${html0}</main></body></html>`;
writeFileSync(outDir + 'index.html', html);
console.log('wrote', (html.length / 1024).toFixed(0), 'KB');

// 確認用の数値（解説に使う）
if (process.argv.includes('--check')) {
  for (const [s, c] of Q1) for (const y of Q1Y) console.log('Q1', s, c, y, shares(c, y).raw.map((x) => x.toFixed(1)).join(' '), shares(c, y).int.join(' '), 'WLD', (g('WLD', `DC.DAC.${c}L.CD`, y) / 1e8).toFixed(1));
  for (const [n, c] of Q1T) console.log('Q1T', n, Q1Y.map((y) => sum3(c, y).toFixed(2)).join(' '), Q1Y.map((y) => (100 * sum3(c, y) / alloc3(y)).toFixed(1) + '%').join(' '));
  console.log('Q1T alloc', Q1Y.map((y) => alloc3(y).toFixed(2)).join(' '));
  for (const [s, c] of Q2) console.log('Q2', s, c, Array.from({ length: 24 }, (_, i) => jp(c, 2000 + i).toFixed(1)).join(' '));
  for (const [s, c] of Q3) console.log('Q3', s, c, 'host', [2005, 2007, 2010, 2013, 2016, 2023].map((y) => ref(c, 'SM.POP.RHCR.EA', y).toFixed(0)).join(' '), 'origin', [2005, 2007, 2010, 2013, 2016, 2023].map((y) => ref(c, 'SM.POP.RHCR.EO', y).toFixed(0)).join(' '));
  for (const [n, c] of Q4) {
    const u5 = g(c, 'SN.ITK.DEFC.ZS', 2005), u22 = g(c, 'SN.ITK.DEFC.ZS', 2022), w5 = g(c, 'SH.H2O.BASW.ZS', 2005), w22 = g(c, 'SH.H2O.BASW.ZS', 2022);
    const p5 = +f1(P(c, 2005)), p22 = +f1(P(c, 2022));
    const und5 = p5 * +f1(u5) / 100, und22 = p22 * +f1(u22) / 100, wa5 = p5 * +f1(w5) / 100, wa22 = p22 * +f1(w22) / 100;
    console.log('Q4', n, `pop ${p5}→${p22} (x${(p22 / p5).toFixed(2)})`, `und ${f1(u5)}→${f1(u22)} (x${(+f1(u22) / +f1(u5)).toFixed(2)}) count ${und5.toFixed(1)}→${und22.toFixed(1)} (x${(und22 / und5).toFixed(2)}, diff ${(und22 - und5).toFixed(1)})`, `water ${f1(w5)}→${f1(w22)} count ${wa5.toFixed(1)}→${wa22.toFixed(1)} (x${(wa22 / wa5).toFixed(2)})`);
  }
}
