// 通し演習11 第4問 工業の立地と国際分業 — World Bank API のデータで作成
// データ: tools/data/m11_q4_industry.json（tools/build_m11_q4_industry_data.py が取得、World Bank WDI）
import { writeFileSync, readFileSync, mkdirSync } from 'node:fs';
import { map } from './figs.mjs';
const here = new URL('.', import.meta.url).pathname;
const style = readFileSync(here + 'page_style.html', 'utf-8');
const outDir = new URL('../practice/m11_q4_industry/', import.meta.url).pathname;
mkdirSync(outDir, { recursive: true });
const D = JSON.parse(readFileSync(here + 'data/m11_q4_industry.json', 'utf-8')).data;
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
const g = (c, k, y) => { const x = D[c]?.[k]?.[String(y)]; if (x == null) throw new Error(`missing ${c} ${k} ${y}`); return x; };
const f1 = (x) => x.toFixed(1);
const tbl = (head, rows) => `<table><tr>${head.map((h) => `<th>${h}</th>`).join('')}</tr>${rows.map((r) => `<tr>${r.map((c, i) => (i === 0 ? `<th>${c}</th>` : `<td>${c}</td>`)).join('')}</tr>`).join('')}</table>`;
const svgOpen = (w, h) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}"><rect width="${w}" height="${h}" fill="#fff"/>`;
const txt = (x, y, s, { size = 11, anchor = 'middle', bold = false, fill = '#000' } = {}) =>
  `<text x="${x}" y="${y}" font-size="${size}" text-anchor="${anchor}" ${FONT}${bold ? ' font-weight="bold"' : ''} fill="${fill}">${s}</text>`;
const lbl = (x, y, s, size = 16) => {
  const w = s.length * size * 0.95 + 6, hh = size + 4;
  return `<rect x="${x - w / 2}" y="${y - hh + 4}" width="${w}" height="${hh}" fill="#fff" opacity="0.9"/>` + txt(x, y, s, { size, bold: true });
};

// ---------- 問1: 輸出に占める工業製品と燃料の割合（2000年→2023年） ----------
// ①インドネシア ②メキシコ ③アメリカ合衆国 ④ブラジル（正解 ③）
const Q1 = [['①', 'IDN'], ['②', 'MEX'], ['③', 'USA'], ['④', 'BRA']];
const q1v = (c) => ({
  m0: g(c, 'TX.VAL.MANF.ZS.UN', 2000), m1: g(c, 'TX.VAL.MANF.ZS.UN', 2023),
  f0: g(c, 'TX.VAL.FUEL.ZS.UN', 2000), f1: g(c, 'TX.VAL.FUEL.ZS.UN', 2023),
  ix: (g(c, 'TX.VAL.MRCH.CD.WT', 2023) / g(c, 'TX.VAL.MRCH.CD.WT', 2000)) * 100,
});
function fig1() {
  const width = 560, height = 360, L = 56, R = 20, T = 20, B = 48;
  const w = width - L - R, h = height - T - B;
  const x = (v) => L + (v / 100) * w, y = (v) => T + h - (v / 30) * h;
  let o = svgOpen(width, height);
  o += `<defs><marker id="ah1" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#000"/></marker></defs>`;
  for (let v = 0; v <= 100; v += 20) o += `<line x1="${x(v)}" y1="${T}" x2="${x(v)}" y2="${T + h}" stroke="#ddd"/>` + txt(x(v), T + h + 16, v);
  for (let v = 0; v <= 30; v += 10) o += `<line x1="${L}" y1="${y(v)}" x2="${L + w}" y2="${y(v)}" stroke="#ddd"/>` + txt(L - 6, y(v) + 4, v, { anchor: 'end' });
  o += `<rect x="${L}" y="${T}" width="${w}" height="${h}" fill="none" stroke="#000"/>`;
  // ②（メキシコ）の終点は③の線の近くにあるため、ラベルは③の線から離れた右下に置く
  const pos = { IDN: [-16, -8], MEX: [24, 14], USA: [-14, -10], BRA: [-16, -6] };
  for (const [s, c] of Q1) {
    const v = q1v(c);
    o += `<line x1="${x(v.m0)}" y1="${y(v.f0)}" x2="${x(v.m1)}" y2="${y(v.f1)}" stroke="#000" stroke-width="1.8" marker-end="url(#ah1)"/>`;
    o += `<circle cx="${x(v.m0)}" cy="${y(v.f0)}" r="3.5" fill="#fff" stroke="#000" stroke-width="1.5"/>`;
    const [dx, dy] = pos[c];
    o += lbl(x(v.m1) + dx, y(v.f1) + dy, s, 15);
  }
  o += txt(L + w / 2, T + h + 36, '商品輸出額に占める工業製品の割合（%）', { size: 12 });
  o += `<text x="16" y="${T + h / 2}" font-size="12" text-anchor="middle" ${FONT} transform="rotate(-90 16 ${T + h / 2})">商品輸出額に占める燃料の割合（%）</text>`;
  // 凡例
  o += `<rect x="${L + w - 196}" y="${T + 8}" width="188" height="26" fill="#fff" stroke="#000"/>`;
  o += `<circle cx="${L + w - 180}" cy="${T + 21}" r="3.5" fill="#fff" stroke="#000" stroke-width="1.5"/>`;
  o += `<line x1="${L + w - 176}" y1="${T + 21}" x2="${L + w - 136}" y2="${T + 21}" stroke="#000" stroke-width="1.8" marker-end="url(#ah1)"/>`;
  o += txt(L + w - 128, T + 25, '2000年 → 2023年', { size: 11, anchor: 'start' });
  return o + '</svg>';
}

// ---------- 問2: ICT財の輸入に占める割合（2000年・2023年）＋GDPに占める製造業の割合（2005年・2023年） ----------
// サ=フィリピン, シ=ベトナム, ス=アイルランド（正解 ⑤）
// 図2（輸入だけ）で分けられるのは「上がったシ」と「下がったサ・ス」の1組だけ。
// 表2（製造業の割合）で分けられるのは「下がったサ」と「上がったシ・ス」の1組だけ。両方を突き合わせて初めて3か国が決まる。
// 表2の日本の行は載せない（問4の表4に日本の2005年の製造業の割合 21.1 があり、同じ数値を2回出さないため）。
const Q2 = [['日本', 'JPN'], ['サ', 'PHL'], ['シ', 'VNM'], ['ス', 'IRL']];
const Q2T = Q2.slice(1);
function fig2() {
  const width = 560, height = 280, L = 48, R = 16, T = 30, B = 34, yMax = 50;
  const w = width - L - R, h = height - T - B;
  const y = (v) => T + h - (v / yMax) * h;
  let o = svgOpen(width, height);
  for (let v = 0; v <= yMax; v += 10) o += `<line x1="${L}" y1="${y(v)}" x2="${L + w}" y2="${y(v)}" stroke="${v ? '#ddd' : '#000'}"/>` + txt(L - 6, y(v) + 4, v, { size: 11, anchor: 'end' });
  const bw = 34, gw = w / Q2.length;
  Q2.forEach(([s, c], i) => {
    const cx = L + gw * i + gw / 2;
    [[2000, '#bbb', -bw - 2], [2023, '#333', 2]].forEach(([yy, fill, off]) => {
      const v = g(c, 'TM.VAL.ICTG.ZS.UN', yy);
      o += `<rect x="${cx + off}" y="${y(v)}" width="${bw}" height="${y(0) - y(v)}" fill="${fill}" stroke="#000" stroke-width="0.8"/>`;
      o += txt(cx + off + bw / 2, y(v) - 4, f1(v), { size: 11 });
    });
    o += txt(cx, T + h + 22, s, { size: s.length > 1 ? 13 : 15, bold: s.length === 1 });
  });
  o += `<rect x="${L}" y="${T}" width="${w}" height="${h}" fill="none" stroke="#000"/>`;
  o += txt(L - 4, T - 10, '(%)', { size: 11, anchor: 'start' });
  // 凡例
  o += `<rect x="${L + w - 170}" y="${T - 22}" width="20" height="11" fill="#bbb" stroke="#000" stroke-width="0.8"/>` + txt(L + w - 145, T - 12, '2000年', { size: 11, anchor: 'start' });
  o += `<rect x="${L + w - 90}" y="${T - 22}" width="20" height="11" fill="#333" stroke="#000" stroke-width="0.8"/>` + txt(L + w - 65, T - 12, '2023年', { size: 11, anchor: 'start' });
  return o + '</svg>';
}

// ---------- 問3: ヨーロッパの製造業（地図＋表） ----------
// A=スペイン, B=イタリア, C=ポーランド。表のサ=スペイン, シ=イタリア, ス=ポーランド（正解 ① ｆ・サ）
// 文ｆ・ｇはどちらもスペインに一見当てはまる。ｆはサの行で正しい（103、141、11.0÷16.3≒0.67）。
// ｇはサの行では2000年の割合（16.3＜Ｂ＝シの17.7）で崩れる。サとシの行を取り違える（Ａ＝シ、Ｂ＝サと読む）と、ｇがすべて成り立ち ⑤（ｇ・シ）を選ぶ。
const fig3 = map({
  width: 520, height: 400, extent: [[-10, 36], [30, 58]], rotate: [-10, 0], detail: 50,
  shaded: [
    { id: '724', fill: '#888', label: 'A', at: [-3.7, 40.0] },
    { id: '380', fill: '#888', label: 'B', at: [12.9, 42.9] },
    { id: '616', fill: '#888', label: 'C', at: [19.3, 52.1] },
  ],
});
const Q3 = [['サ', 'ESP'], ['シ', 'ITA'], ['ス', 'POL']];
const kdIx = (c, y, k = 'NV.IND.MANF.KD') => Math.round((g(c, k, y) / g(c, k, 2000)) * 100);

// ---------- 問4: GDPと製造業の割合（2005年・2022年） ----------
const Q4 = [['中国', 'CHN'], ['日本', 'JPN'], ['韓国', 'KOR'], ['インド', 'IND']];
const gdp = (c, y) => g(c, 'NY.GDP.MKTP.CD', y) / 1e12;
function fig4() {
  const width = 560, height = 300, L = 70, R = 60, T = 16, B = 40, xMax = 20;
  const w = width - L - R, h = height - T - B;
  const x = (v) => L + (v / xMax) * w;
  let o = svgOpen(width, height);
  for (let v = 0; v <= xMax; v += 5) o += `<line x1="${x(v)}" y1="${T}" x2="${x(v)}" y2="${T + h}" stroke="${v ? '#ddd' : '#000'}"/>` + txt(x(v), T + h + 16, v, { size: 11 });
  const gh = h / Q4.length, bh = 16;
  Q4.forEach(([name, c], i) => {
    const cy = T + gh * i + gh / 2;
    o += txt(L - 8, cy + 5, name, { size: 13, anchor: 'end' });
    [[2005, '#bbb', -bh - 1], [2022, '#333', 1]].forEach(([yy, fill, off]) => {
      const v = gdp(c, yy);
      o += `<rect x="${L}" y="${cy + off}" width="${x(v) - L}" height="${bh}" fill="${fill}" stroke="#000" stroke-width="0.8"/>`;
      o += txt(x(v) + 4, cy + off + 12, v.toFixed(2), { size: 11, anchor: 'start' });
    });
  });
  o += txt(L + w / 2, T + h + 34, 'GDP（兆ドル）', { size: 12 });
  // 凡例
  o += `<rect x="${L + w - 150}" y="${T + gh * 3 + 6}" width="18" height="11" fill="#bbb" stroke="#000" stroke-width="0.8"/>` + txt(L + w - 126, T + gh * 3 + 16, '2005年', { size: 11, anchor: 'start' });
  o += `<rect x="${L + w - 150}" y="${T + gh * 3 + 24}" width="18" height="11" fill="#333" stroke="#000" stroke-width="0.8"/>` + txt(L + w - 126, T + gh * 3 + 34, '2022年', { size: 11, anchor: 'start' });
  return o + '</svg>';
}
const wld = (y) => g('WLD', 'NV.IND.MANF.CD', y) / 1e12;

// ---------- 問5: 製造業の内部構成（イタリア・トルコ） ----------
// サ=イタリア, シ=トルコ（正解 ② サ・小さい）
// 2022年の繊維・衣類の付加価値額: 正しい割り当て イタリア3,237×8.7%≒282 ＜ トルコ2,019×14.5%≒293。
// 割り当てを逆にすると イタリア3,237×14.5%≒469 ＞ トルコ2,019×8.7%≒176 となり、Ｂの答えが逆転する（③が一貫した誤り）。
const Q5 = [['日本', 'JPN'], ['サ', 'ITA'], ['シ', 'TUR']];
const okuD = (c, y) => Math.round(g(c, 'NV.IND.MANF.CD', y) / 1e8).toLocaleString('en-US');

const P = `
<h1>第4問　工業の立地と国際分業（配点 17）</h1>
<p class="meta">解答番号 15 〜 19 ／ 目標 10分 ／ 通し演習11</p>
<p class="lead">工業の立地と国際分業に関する次の問い（問1〜5）に答えよ。</p>

<section>
<p><span class="q">問1</span>　次の図1は、いくつかの国について、商品輸出額に占める工業製品と燃料の割合を、2000年と2023年について示したものであり、表1は、それらの国の2023年の商品輸出額を、2000年を100とした指数で示したものである。図1と表1中の①〜④は、アメリカ合衆国、インドネシア、ブラジル、メキシコのいずれかである。アメリカ合衆国に該当するものを、図1と表1中の①〜④のうちから一つ選べ。${mark(15)}</p>
<p class="figtitle">図1</p>
${fig1()}
<p class="src">燃料には、原油、石油製品、天然ガス、石炭などを含む。World Bank資料により作成。</p>
<p class="figtitle">表1</p>
${tbl(['', '①', '②', '③', '④'], [['商品輸出額の指数<br>（2023年、2000年＝100）', ...Q1.map(([, c]) => Math.round(q1v(c).ix))]])}
<p class="src">ドル建ての金額による。World Bank資料により作成。</p>
</section>

<section>
<p><span class="q">問2</span>　電子部品や情報通信機器の生産では、工程ごとに異なる国で生産する国際分業が進んでいる。次の図2は、日本と、アイルランド、フィリピン、ベトナムのいずれかであるサ〜スについて、商品の輸入額に占めるICT財の割合を、2000年と2023年について示したものである。また、表2は、サ〜スのGDPに占める製造業の割合を示したものである。サ〜スと国名との正しい組合せを、下の①〜⑥のうちから一つ選べ。${mark(16)}</p>
<p class="figtitle">図2</p>
${fig2()}
<p class="src">ICT財は、コンピュータ・周辺機器、通信機器、電子部品、家庭用の映像・音響機器など。World Bank資料（UNCTADの統計）により作成。</p>
<p class="figtitle">表2</p>
${tbl(['', ...Q2T.map(([s]) => s)], [
  ['GDPに占める製造業の割合<br>2005年（%）', ...Q2T.map(([, c]) => f1(g(c, 'NV.IND.MANF.ZS', 2005)))],
  ['GDPに占める製造業の割合<br>2023年（%）', ...Q2T.map(([, c]) => f1(g(c, 'NV.IND.MANF.ZS', 2023)))]])}
<p class="src">製造業には、電子部品・機械の組立のほか、医薬品などの化学工業や食品工業を含む。World Bank資料により作成。</p>
${choices(['アイルランド', 'フィリピン', 'ベトナム'], perm3('サ', 'シ', 'ス'))}
</section>

<section>
<p><span class="q">問3</span>　次の図3中のＡ〜Ｃは、ヨーロッパの3か国を示したものである。また、下の表3は、Ａ〜Ｃのいずれかであるサ〜スについて、GDPに占める製造業の割合と、製造業付加価値額およびGDPの実質値の変化を示したものである。Ａに該当するものをサ〜スのうちから選び、2000年以降のその国の変化について述べた文ｆ・ｇのうちから適当なものを選んだとき、その組合せとして最も適当なものを、下の①〜⑥のうちから一つ選べ。${mark(17)}</p>
<p class="figtitle">図3</p>
${fig3}
<p class="figtitle">表3</p>
${tbl(['', 'GDPに占める製造業の割合<br>2000年（%）', 'GDPに占める製造業の割合<br>2023年（%）', '製造業付加価値額の実質値<br>2023年（2000年＝100）', 'GDPの実質値<br>2023年（2000年＝100）'],
  Q3.map(([s, c]) => [s, f1(g(c, 'NV.IND.MANF.ZS', 2000)), f1(g(c, 'NV.IND.MANF.ZS', 2023)), kdIx(c, 2023), kdIx(c, 2023, 'NY.GDP.MKTP.KD')]))}
<p class="src">GDPに占める製造業の割合は名目値による。実質値は、物価の変動の影響を除いた値（2015年の価格によるドル換算額）。World Bank資料により作成。</p>
<p>ｆ　製造業付加価値額の実質値は2000年の水準をわずかに上回ったが、GDPの実質値がそれよりはるかに大きく伸びたため、GDPに占める製造業の割合は2000年の約3分の2に低下した。<br>
ｇ　2000年には、GDPに占める製造業の割合がＢの国を上回っていた。その後、製造業付加価値額の実質値はほとんど増えず、2023年にはＢの国との割合の差がさらに広がった。</p>
${two3('文', ['ｆ', 'ｇ'], 'Ａ', ['サ', 'シ', 'ス'])}
</section>

<section>
<p><span class="q">問4</span>　次の図4は、アジアの4か国のGDPを2005年と2022年について示したものであり、表4は、それらの国のGDPに占める製造業の割合を示したものである。図4と表4をもとに、これらの国の製造業について述べた下の文章中の下線部①〜④のうちから、<b>適当でないもの</b>を一つ選べ。${mark(18)}</p>
<p class="figtitle">図4</p>
${fig4()}
<p class="src">ドル建ての名目値。World Bank資料により作成。</p>
<p class="figtitle">表4</p>
${tbl(['', ...Q4.map(([n]) => n)], [
  ['GDPに占める製造業の割合<br>2005年（%）', ...Q4.map(([, c]) => f1(g(c, 'NV.IND.MANF.ZS', 2005)))],
  ['GDPに占める製造業の割合<br>2022年（%）', ...Q4.map(([, c]) => f1(g(c, 'NV.IND.MANF.ZS', 2022)))]])}
<p class="src">製造業の割合は、GDPに占める製造業付加価値額の割合。World Bank資料により作成。</p>
<div class="memo">世界全体の製造業付加価値額は、2005年の${wld(2005).toFixed(1)}兆ドルから2022年の${wld(2022).toFixed(1)}兆ドルへと、約2倍に増えた。中国は、①<u>製造業付加価値額が2005年には日本より少なかったが、2022年には世界全体の約3割を占めるまでになった</u>。日本は、②<u>GDPに占める製造業の割合の低下は3ポイント未満であったが、製造業付加価値額は減少した</u>。ドル建ての額であるため、この変化には為替相場の動きも影響している。韓国は、③<u>GDPに占める製造業の割合が4か国の中で唯一上昇し、製造業付加価値額は2倍近くに増えた</u>。インドは、④<u>GDPが約4倍に増えたことで、2022年には製造業付加価値額でも韓国を上回った</u>。</div>
</section>

<section>
<p><span class="q">問5</span>　製造業の中でどのような工業の割合が高いかは、国によって異なる。次の表5は、日本と、イタリア、トルコのいずれかであるサ・シについて、製造業付加価値額に占める繊維・衣類と機械・輸送機械の割合を示したものであり、表6は、イタリアとトルコの製造業付加価値額を示したものである。表5・表6をもとに述べた下の文章中の空欄Ａ・Ｂに当てはまる記号と語句との組合せとして最も適当なものを、下の①〜④のうちから一つ選べ。${mark(19)}</p>
<p class="figtitle">表5</p>
${tbl(['', '繊維・衣類<br>2000年（%）', '繊維・衣類<br>2022年（%）', '機械・輸送機械<br>2000年（%）', '機械・輸送機械<br>2022年（%）'],
  Q5.map(([s, c]) => [s, f1(g(c, 'NV.MNF.TXTL.ZS.UN', 2000)), f1(g(c, 'NV.MNF.TXTL.ZS.UN', 2022)), f1(g(c, 'NV.MNF.MTRN.ZS.UN', 2000)), f1(g(c, 'NV.MNF.MTRN.ZS.UN', 2022))]))}
<p class="src">繊維・衣類には、皮革製品（かばん・履物など）の製造を含む。World Bank資料（UNIDOの統計）により作成。</p>
<p class="figtitle">表6</p>
${tbl(['', '製造業付加価値額<br>2022年（億ドル）'], [['イタリア', okuD('ITA', 2022)], ['トルコ', okuD('TUR', 2022)]])}
<p class="src">ドル建ての名目値。World Bank資料により作成。</p>
<div class="memo">表5のサとシのうち、イタリアに該当するのは（　Ａ　）である。表6の製造業付加価値額に表5の2022年の繊維・衣類の割合を掛けて、2022年の繊維・衣類の付加価値額を概算すると、イタリアはトルコより（　Ｂ　）。</div>
<p>Ｂ　カ　大きい　　キ　小さい</p>
${two2('Ａ', ['サ', 'シ'], 'Ｂ', ['カ', 'キ'])}
</section>
<p class="src" style="margin-top:32px">統計の出典：World Bank, World Development Indicators（2026年11月取得）。地図：Natural Earth（world-atlas）。</p>`;

const html = `<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>通し演習11 第4問 工業の立地</title>
${style}
<style>u{text-decoration:none;border-bottom:1.5px solid #000}</style>
</head><body><main>${P}</main></body></html>`;
writeFileSync(outDir + 'index.html', html);
console.log('wrote', (html.length / 1024).toFixed(0), 'KB');
