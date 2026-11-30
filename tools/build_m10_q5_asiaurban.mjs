// 通し演習10 第5問 アジアの都市化と人口移動 — World Bank API のデータで作成
// データ: tools/data/m10_q5_asiaurban.json（2026-11-30 取得、WDI 更新日 2026-11-11）
import { writeFileSync, readFileSync, mkdirSync } from 'node:fs';
import { map, lineChart } from './figs.mjs';
const here = new URL('.', import.meta.url).pathname;
const style = readFileSync(here + 'page_style.html', 'utf-8');
const outDir = new URL('../practice/m10_q5_asiaurban/', import.meta.url).pathname;
mkdirSync(outDir, { recursive: true });
const W = JSON.parse(readFileSync(here + 'data/m10_q5_asiaurban.json', 'utf-8')).data;
const nums = ['①', '②', '③', '④', '⑤', '⑥', '⑦', '⑧', '⑨'];
const choices = (head, rows) => {
  let t = `<table class="ch"><tr><th></th>${rows[0].map((_, i) => `<th>${nums[i]}</th>`).join('')}</tr>`;
  head.forEach((h, r) => { t += `<tr><th>${h}</th>${rows[r].map((c) => `<td>${c}</td>`).join('')}</tr>`; });
  return t + '</table>';
};
const perm3 = (a, b, c) => [[a, a, b, b, c, c], [b, c, a, c, a, b], [c, b, c, a, b, a]];
const three3 = (h1, a, h2, b) => choices([h1, h2], [a.flatMap((x) => [x, x, x]), [0, 1, 2].flatMap(() => b)]);
const mark = (n) => `<span class="mark">${n}</span>`;
const g = (c, k, y) => { const x = W[c]?.[k]?.[String(y)]; if (x == null) throw new Error(`missing ${c} ${k} ${y}`); return x; };
const f1 = (c, k, y) => g(c, k, y).toFixed(1);
const tbl = (head, rows) => `<table><tr>${head.map((h) => `<th>${h}</th>`).join('')}</tr>${rows.map((r) => `<tr>${r.map((c, i) => (i === 0 ? `<th>${c}</th>` : `<td>${c}</td>`)).join('')}</tr>`).join('')}</table>`;
const series = (c, k, xs) => xs.map((y) => g(c, k, y));
const range = (a, b) => Array.from({ length: b - a + 1 }, (_, i) => a + i);

// ---------- 問1: 東南アジアの地図＋都市人口率（2時点）・合計特殊出生率 ----------
// 図1の記号: A=ミャンマー, B=ラオス, C=ベトナム。表1: ア=ベトナム イ=ラオス ウ=ミャンマー
// 選択肢（A, B, C）: perm3 → ⑥ウ・イ・ア が正解
// 表示範囲の外にある国の輪郭を取り除いて、ページを軽くする（図の見た目は変わらない）
const dropOutside = (svg, w, h) => {
  const inside = (d) => {
    const n = d.match(/-?[\d.]+(?:e-?\d+)?/g)?.map(Number) ?? [];
    let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity;
    for (let i = 0; i + 1 < n.length; i += 2) { x0 = Math.min(x0, n[i]); x1 = Math.max(x1, n[i]); y0 = Math.min(y0, n[i + 1]); y1 = Math.max(y1, n[i + 1]); }
    return !(x1 < 0 || x0 > w || y1 < 0 || y0 > h);
  };
  const keep = (d) => (d.match(/M[^M]*/g) ?? []).filter(inside).join('');
  return svg
    .replace(/<path d="([^"]*)" fill="#e6e6e6" stroke="none"\/>/g, (m, d) => { const k = keep(d); return k ? `<path d="${k}" fill="#e6e6e6" stroke="none"/>` : ''; })
    .replace(/<path d="([^"]*)" fill="none" stroke="#777" stroke-width="0.4"\/>/, (m, d) => `<path d="${keep(d)}" fill="none" stroke="#777" stroke-width="0.4"/>`);
};
const fig1 = dropOutside(map({
  width: 520, height: 420, extent: [[91, -1], [121, 29]], rotate: [-106, 0], detail: 50,
  shaded: [
    { id: '104', fill: '#666', label: 'A', at: [95.8, 22.5] },
    { id: '418', fill: '#666', label: 'B', at: [102.6, 19.6] },
    { id: '704', fill: '#666', label: 'C', at: [109.9, 13.2] },
  ],
}), 520, 420);
const q1rows = [['ア', 'VNM'], ['イ', 'LAO'], ['ウ', 'MMR']].map(([s, c]) => [s, f1(c, 'SP.URB.TOTL.IN.ZS', 1990), f1(c, 'SP.URB.TOTL.IN.ZS', 2023), f1(c, 'SP.DYN.TFRT.IN', 2023)]);
const q1choices = choices(['A', 'B', 'C'], perm3('ア', 'イ', 'ウ'));

// ---------- 問2: モンゴルの首都への集中（計算） ----------
const man = (v) => Math.round(v / 1e4);
const q2 = tbl(['', '2000年', '2023年'], [
  ['総人口（万人）', man(g('MNG', 'SP.POP.TOTL', 2000)), man(g('MNG', 'SP.POP.TOTL', 2023))],
  ['都市人口率（%）', f1('MNG', 'SP.URB.TOTL.IN.ZS', 2000), f1('MNG', 'SP.URB.TOTL.IN.ZS', 2023)],
  ['首都の人口（万人）', man(g('MNG', 'EN.URB.LCTY', 2000)), man(g('MNG', 'EN.URB.LCTY', 2023))],
  ['自然増加率（‰）', (g('MNG', 'SP.DYN.CBRT.IN', 2000) - g('MNG', 'SP.DYN.CDRT.IN', 2000)).toFixed(1), (g('MNG', 'SP.DYN.CBRT.IN', 2023) - g('MNG', 'SP.DYN.CDRT.IN', 2023)).toFixed(1)],
]);

// ---------- 問3: 個人送金の受取額（GDP比の推移＋2024年の実額） ----------
// ア=フィリピン, イ=バングラデシュ, ウ=パキスタン, 参照=ネパール（凡例に名前入り）。正解④（バングラデシュ=イ, パキスタン=ウ, フィリピン=ア）
const ys3 = range(2000, 2024);
// 2024年のイとウの値が近く線の端の記号が重なるため、凡例で示す（グラフ上端の空き部分に横1列）
const s3 = [
  { name: 'ア', c: 'PHL', dash: '2 3' },
  { name: 'イ', c: 'BGD', dash: '' },
  { name: 'ウ', c: 'PAK', dash: '7 4' },
  { name: 'ネパール', c: 'NPL', dash: '12 3 2 3' },
];
const legend3 = (() => {
  const y = 42, xs0 = [80, 160, 240, 320];
  let t = `<rect x="70" y="${y - 15}" width="384" height="24" fill="#fff" stroke="#000" stroke-width="0.8"/>`;
  s3.forEach((r, i) => {
    const x0 = xs0[i];
    t += `<line x1="${x0}" y1="${y - 4}" x2="${x0 + 36}" y2="${y - 4}" stroke="#000" stroke-width="2" stroke-dasharray="${r.dash}"/>`;
    t += `<text x="${x0 + 42}" y="${y + 1}" font-size="${r.name.length > 1 ? 12 : 14}" font-family="'Hiragino Mincho ProN','Yu Mincho','IPAMincho',serif" font-weight="bold">${r.name}</text>`;
  });
  return t;
})();
const fig3 = lineChart({
  xs: ys3, yMax: 35, yStep: 5, yLabel: '（%）', width: 540, height: 300,
  series: s3.map((r) => ({ name: '', values: series(r.c, 'BX.TRF.PWKR.DT.GD.ZS', ys3), dash: r.dash })),
}).replace('</svg>', legend3 + '</svg>');
const perCap = (c, y) => Math.round(g(c, 'BX.TRF.PWKR.CD.DT', y) / g(c, 'SP.POP.TOTL', y));
const q3c = ['PHL', 'BGD', 'PAK', 'NPL'];
const q3tbl = tbl(['', 'ア', 'イ', 'ウ', 'ネパール'], [2012, 2024].map((y) => [`${y}年`, ...q3c.map((c) => perCap(c, y))]));

// ---------- 問4: 都市人口率の推移 × 最大の都市の人口の推移（9択） ----------
// 都市人口率: A=バングラデシュ, B=中国, C=パキスタン。最大の都市: カ=パキスタン, キ=バングラデシュ, ク=中国
const ys4 = range(1960, 2023);
const fig4a = lineChart({
  xs: ys4, yMax: 80, yStep: 20, yLabel: '（%）', width: 520, height: 270,
  series: [
    { name: 'A', values: series('BGD', 'SP.URB.TOTL.IN.ZS', ys4), dash: '2 3', labelDy: 6 },
    { name: 'B', values: series('CHN', 'SP.URB.TOTL.IN.ZS', ys4) },
    { name: 'C', values: series('PAK', 'SP.URB.TOTL.IN.ZS', ys4), dash: '7 4', labelDy: -4 },
  ],
});
const fig4b = lineChart({
  xs: ys4, yMax: 30, yStep: 5, yLabel: '百万人', width: 520, height: 270,
  series: [
    { name: 'カ', values: series('PAK', 'EN.URB.LCTY', ys4).map((v) => v / 1e6), dash: '7 4' },
    { name: 'キ', values: series('BGD', 'EN.URB.LCTY', ys4).map((v) => v / 1e6), dash: '2 3' },
    { name: 'ク', values: series('CHN', 'EN.URB.LCTY', ys4).map((v) => v / 1e6) },
  ],
});

// ---------- 問5: 外国生まれの人の割合と年齢構成 ----------
// ア=韓国, イ=タイ, ウ=マレーシア。選択肢 ①アf ②アg ③イf（正解） ④イg ⑤ウf ⑥ウg
const q5rows = [['日本', 'JPN'], ['ア', 'KOR'], ['イ', 'THA'], ['ウ', 'MYS']].map(([s, c]) => [s, f1(c, 'SP.POP.1564.TO.ZS', 2000), f1(c, 'SP.POP.1564.TO.ZS', 2024), f1(c, 'SP.POP.65UP.TO.ZS', 2000), f1(c, 'SP.POP.65UP.TO.ZS', 2024), f1(c, 'SM.POP.TOTL.ZS', 2000), f1(c, 'SM.POP.TOTL.ZS', 2024)]);

const q5tbl = `<table><tr><th rowspan="2"></th><th colspan="2">15〜64歳人口の割合（%）</th><th colspan="2">65歳以上人口の割合（%）</th><th colspan="2">外国生まれの人の割合（%）</th></tr><tr>${'<th>2000年</th><th>2024年</th>'.repeat(3)}</tr>${q5rows.map((r) => `<tr>${r.map((c, i) => (i === 0 ? `<th>${c}</th>` : `<td>${c}</td>`)).join('')}</tr>`).join('')}</table>`;

// ---------- 問6: スラム居住者の割合と都市人口の増加 ----------
const q6rows = [['インドネシア', 'IDN'], ['フィリピン', 'PHL'], ['バングラデシュ', 'BGD'], ['パキスタン', 'PAK']].map(([s, c]) => [s, Math.round((100 * g(c, 'SP.URB.TOTL', 2020)) / g(c, 'SP.URB.TOTL', 2000)), f1(c, 'EN.POP.SLUM.UR.ZS', 2000), f1(c, 'EN.POP.SLUM.UR.ZS', 2020)]);

const P = `
<h1>第5問　アジアの都市化と人口移動（配点 20）</h1>
<p class="meta">解答番号 20 〜 25 ／ 目標 12分 ／ 通し演習10</p>
<p class="lead">アジアの国々では、20世紀後半から都市への人口集中が急速に進み、国境を越えて働きに出る人も増えた。アジアの都市化と人口移動に関する次の問い（問1〜6）に答えよ。</p>

<section>
<p><span class="q">問1</span>　次の図1中のA〜Cは、東南アジアの3か国を示したものである。また、下の表1中のア〜ウは、図1中のA〜Cのいずれかの国について、1990年と2023年の都市人口率と、2023年の合計特殊出生率を示したものである。A〜Cとア〜ウとの正しい組合せを、下の①〜⑥のうちから一つ選べ。${mark(20)}</p>
<p class="figtitle">図1</p>${fig1}
<p class="figtitle">表1</p>
${tbl(['', '都市人口率<br>1990年（%）', '都市人口率<br>2023年（%）', '合計特殊出生率<br>2023年'], q1rows)}
<p class="src">都市人口率は各国の定義による。合計特殊出生率は、1人の女性が生涯に産む子どもの数の平均（国連の推計）。World Bank資料により作成。</p>
${q1choices}
</section>

<section>
<p><span class="q">問2</span>　モンゴルの都市化について、ハルさんとリクさんが次の表2を見ながら話している。会話文中の空欄Ａには語句カかキのいずれか、空欄Ｂには文ｆ〜ｈのいずれかが当てはまる。空欄Ａ・Ｂに当てはまるものの組合せとして最も適当なものを、下の①〜⑥のうちから一つ選べ。${mark(21)}</p>
<p class="figtitle">表2</p>
${q2}
<p class="src">首都の人口は都市圏の人口（国連の推計）。都市人口は「総人口×都市人口率」で求められる。自然増加率は、人口1000人当たりの出生数から死亡数を引いた値で、国全体の値。World Bank資料により作成。</p>
<div class="memo">
<b>ハル</b>：2000年から2023年にかけて増えた都市人口のうち、首都の人口が増えた分の占める割合を計算すると、約（　Ａ　）になるね。<br>
<b>リク</b>：では、都市ではない地域、つまり農村部の人口はどう変わったのかな。<br>
<b>ハル</b>：同じように計算すると、（　Ｂ　）。
</div>
<p>Ａ　カ　7割　　キ　8割<br>
Ｂ　ｆ　農村部の人口は2000年とほぼ同じであり、農村部で自然増加した分に当たる人々が、都市へ移ったと考えられる<br>
　　ｇ　農村部の人口は2000年とほぼ同じであり、農村部から都市への人口の移動はほとんどなかったと考えられる<br>
　　ｈ　農村部の人口は2000年の約9割に減っており、農村部で減った人口を上回る数の人々が都市へ移ったと考えられる</p>
${choices(['Ａ', 'Ｂ'], [['カ', 'カ', 'カ', 'キ', 'キ', 'キ'], ['ｆ', 'ｇ', 'ｈ', 'ｆ', 'ｇ', 'ｈ']])}
</section>

<section>
<p><span class="q">問3</span>　国外で働く人々が母国の家族などに送るお金（個人送金）は、送金を受け取る国の経済を支えている。次の図2は、バングラデシュ、パキスタン、フィリピンのいずれかであるア〜ウとネパールについて、個人送金の受取額の対GDP比の推移を示したものであり、表3は2012年と2024年の1人当たりの個人送金の受取額を示したものである。国名とア〜ウとの正しい組合せを、下の①〜⑥のうちから一つ選べ。${mark(22)}</p>
<p class="figtitle">図2</p>${fig3}
<p class="src">2000〜2024年。World Bank資料により作成。</p>
<p class="figtitle">表3　1人当たりの個人送金の受取額（ドル）</p>
${q3tbl}
<p class="src">個人送金の受取額（米ドル）を総人口で割った値。World Bank資料により作成。</p>
${choices(['バングラデシュ', 'パキスタン', 'フィリピン'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問4</span>　次の図3は、いくつかの国における都市人口率の推移を示したものであり、A〜Cは、中国、パキスタン、バングラデシュのいずれかである。また、図4中のカ〜クは、A〜Cのいずれかの国について、国内で最大の都市の人口の推移を示したものである。パキスタンに該当する都市人口率の推移と最大の都市の人口の推移との正しい組合せを、下の①〜⑨のうちから一つ選べ。${mark(23)}</p>
<p class="figtitle">図3　都市人口率</p>${fig4a}
<p class="src">都市人口率は各国の定義による。1960〜2023年。</p>
<p class="figtitle">図4　最大の都市の人口</p>${fig4b}
<p class="src">都市の人口は都市圏の人口（国連の推計）。1960〜2023年。World Bank資料により作成。</p>
${three3('都市人口率', ['A', 'B', 'C'], '最大の都市の人口', ['カ', 'キ', 'ク'])}
</section>

<section>
<p><span class="q">問5</span>　アジアには、国外から多くの人々が働きに来る国もある。次の表4は、日本と、韓国、タイ、マレーシアのいずれかであるア〜ウについて、年齢別人口の割合と、外国生まれの人が総人口に占める割合を示したものである。表4について話し合った会話文中の空欄Ａにはア〜ウのいずれか、空欄Ｂには文ｆかｇのいずれかが当てはまる。空欄Ａ・Ｂに当てはまるものの組合せとして最も適当なものを、下の①〜⑥のうちから一つ選べ。${mark(24)}</p>
<p class="figtitle">表4</p>
${q5tbl}
<p class="src">World Bank資料（国連の推計）により作成。</p>
<div class="memo">
<b>ミオ</b>：表4のア〜ウのうち、タイに当たるのは（　Ａ　）だね。<br>
<b>ソウ</b>：タイで外国生まれの人の割合が2000年から上昇したのは、（　Ｂ　）からだと考えられるよ。
</div>
<p>ｆ　国境を接する近隣の国々のうち、所得水準がより低い国から、多くの人々が働きに来るようになった<br>
ｇ　日本と同じく、2000年から2024年にかけて15〜64歳人口の割合が低下して、国内の働き手が不足するようになった</p>
${choices(['Ａ', 'Ｂ'], [['ア', 'ア', 'イ', 'イ', 'ウ', 'ウ'], ['ｆ', 'ｇ', 'ｆ', 'ｇ', 'ｆ', 'ｇ']])}
</section>

<section>
<p><span class="q">問6</span>　急速に人口が増える大都市では、居住環境の悪い地区が広がることがある。次の表5は、アジアの4か国について、都市人口の増加と、都市人口に占めるスラム居住者の割合を示したものである。表5をもとに先生と生徒が話し合った会話文中の下線部①〜④のうちから、<b>適当でないもの</b>を一つ選べ。${mark(25)}</p>
<p class="figtitle">表5</p>
${tbl(['', '2020年の都市人口<br>（2000年＝100）', 'スラム居住者の割合<br>2000年（%）', 'スラム居住者の割合<br>2020年（%）'], q6rows)}
<p class="src">スラム居住者は、安全な水、衛生的なトイレ、十分な広さ、丈夫な住居、居住の権利の保障のいずれかを欠く世帯の人。World Bank資料（国連人間居住計画の推計）により作成。</p>
<div class="memo">
<b>先生</b>：表5から、アジアの大都市の居住環境について考えてみましょう。<br>
<b>ナナ</b>：①<u>2000年には、4か国のいずれでも、都市に住む人の3分の1以上がスラムに住んでいた</u>ことになりますね。<br>
<b>ユウ</b>：その後、スラム居住者の割合はどの国でも低下しています。でも、②<u>割合が低下しても、それ以上に都市人口が増えたので、スラムに住む人の数は4か国とも増えた</u>ことになります。<br>
<b>先生</b>：都市人口の増え方と、スラム居住者の割合の変化を並べてみると、何か気づきますか。<br>
<b>ナナ</b>：③<u>4か国のうち、都市人口の増加が最も小さい国で、スラム居住者の割合の低下幅も最も小さい</u>です。都市人口の伸びが緩やかでも、居住環境の改善が進むとは限らないようですね。<br>
<b>先生</b>：スラムはどのような場所にできやすいでしょうか。<br>
<b>ユウ</b>：④<u>河川沿いの低地や鉄道の線路沿いなど、災害の危険性が高く、居住の権利が保障されていない土地</u>にできることが多いと思います。
</div>
</section>
<p class="src" style="margin-top:32px">統計の出典：World Bank, World Development Indicators（2026年11月取得）。地図：Natural Earth（world-atlas）。</p>`;

const html = `<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>通し演習10 第5問 アジアの都市化</title>
${style}
<style>u{text-decoration:none;border-bottom:1.5px solid #000}</style>
</head><body><main>${P}</main></body></html>`;
writeFileSync(outDir + 'index.html', html);
console.log('wrote', (html.length / 1024).toFixed(0), 'KB');
