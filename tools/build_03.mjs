// 演習03 第4問 資源・エネルギーと産業
import { writeFileSync, mkdirSync, readFileSync } from 'node:fs';
import { map, lineChart, pie, bands } from './figs.mjs';

const here = new URL('.', import.meta.url).pathname;
const style = readFileSync(here + 'page_style.html', 'utf-8');
const outDir = new URL('../practice/03_dai4mon_shigen_sangyo/', import.meta.url).pathname;
mkdirSync(outDir, { recursive: true });

const nums = ['①', '②', '③', '④', '⑤', '⑥', '⑦', '⑧'];
const choices = (head, rows) => {
  let t = `<table class="ch"><tr><th></th>${rows[0].map((_, i) => `<th>${nums[i]}</th>`).join('')}</tr>`;
  head.forEach((h, r) => { t += `<tr><th>${h}</th>${rows[r].map((c) => `<td>${c}</td>`).join('')}</tr>`; });
  return t + '</table>';
};
const perm3 = (a, b, c) => [
  [a, a, b, b, c, c],
  [b, c, a, c, a, b],
  [c, b, c, a, b, a],
];

// 図1 オーストラリア（地点P・Q）
const fig1 = map({
  width: 460, height: 380, detail: 50, extent: [[111, -44], [155, -10]], rotate: [-133, 0],
  points: [
    { lon: 118.5, lat: -22.5, label: 'P', dx: 14, dy: -6 },
    { lon: 148.3, lat: -22.0, label: 'Q', dx: -14, dy: -6 },
  ],
});
// 図2 円グラフ
const fig2 = `<div class="row">` +
  pie({ title: 'カ', slices: [
    { label: 'インドネシア', value: 36 }, { label: 'オーストラリア', value: 24 },
    { label: 'ロシア', value: 14 }, { label: 'その他', value: 26 }] }) +
  pie({ title: 'キ', slices: [
    { label: 'オーストラリア', value: 54 }, { label: 'ブラジル', value: 24 },
    { label: 'その他', value: 22, fill: '#ddd' }] }) +
  `</div>`;
// 図3 自動車生産台数
const xs = [2000, 2005, 2009, 2010, 2015, 2020, 2023];
const fig3 = lineChart({
  xs, yMax: 3200, yStep: 800, yLabel: '（万台）', width: 540, height: 320,
  series: [
    { name: '日本', values: [1014, 1080, 793, 963, 928, 807, 900], dash: '1 3', labelDy: 12 },
    { name: 'ア', values: [553, 576, 521, 591, 603, 374, 411], dash: '6 3' },
    { name: 'イ', values: [207, 571, 1379, 1826, 2450, 2523, 3016] },
    { name: 'ウ', values: [1280, 1195, 571, 776, 1210, 882, 1061], dash: '10 3 2 3', labelDy: -6 },
  ],
});
// 図4 産業別就業者割合
const fig4 = bands({
  legend: ['農林水産業', 'Ｘ', 'Ｙ'],
  rows: [
    { name: '日本', values: [3, 24, 73] },
    { name: 'サ', values: [2, 19, 79] },
    { name: 'シ', values: [43, 25, 32] },
    { name: 'ス', values: [23, 29, 48] },
  ],
});

const html = `<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>演習03 第4問 資源と産業</title>
${style}
<style>u{text-decoration:none;border-bottom:1.5px solid #000}</style>
</head><body><main>
<h1>第4問　資源・エネルギーと産業（配点 17）</h1>
<p class="meta">解答番号 1 〜 5 ／ 目標 10分 ／ 演習03</p>
<p class="lead">資源・エネルギーと産業に関する次の問い（問1〜5）に答えよ。</p>

<section>
<p><span class="q">問1</span>　次の表1は、日本と、カナダ、ノルウェー、フランスのいずれかであるア〜ウについて、年間の発電量と、発電量に占めるエネルギー源別の割合を示したものである。ア〜ウと国名との正しい組合せを、下の①〜⑥のうちから一つ選べ。<span class="mark">1</span></p>
<p class="figtitle">表1</p>
<table><tr><th></th><th>発電量<br>（億kWh）</th><th>火力</th><th>水力</th><th>原子力</th><th>風力・太陽光など</th></tr>
<tr><th>日本</th><td>10,070</td><td>69</td><td>8</td><td>8</td><td>15</td></tr>
<tr><th>ア</th><td>1,540</td><td>1</td><td>89</td><td>0</td><td>10</td></tr>
<tr><th>イ</th><td>4,940</td><td>7</td><td>11</td><td>65</td><td>17</td></tr>
<tr><th>ウ</th><td>6,200</td><td>19</td><td>58</td><td>14</td><td>9</td></tr></table>
<p class="src">割合の単位は%。統計年次は2023年。Ember資料などにより作成。数値は概数。</p>
${choices(['ア', 'イ', 'ウ'], perm3('カナダ', 'ノルウェー', 'フランス'))}
</section>

<section>
<p><span class="q">問2</span>　次の図2中のカとキは、鉄鉱石と石炭のいずれかについて、世界の輸出量に占める国別の割合を示したものである。また、下の文章は、オーストラリアの鉱産資源について述べたものであり、空欄Ａには図1中の地域PかQのいずれかが当てはまる。鉄鉱石に該当する図と、空欄Ａに当てはまる地域との組合せとして最も適当なものを、下の①〜④のうちから一つ選べ。<span class="mark">2</span></p>
<p class="figtitle">図1</p>
${fig1}
<p class="figtitle">図2</p>
${fig2}
<p class="src">統計年次は2023年。輸出量（重量）による。IEA資料などにより作成。数値は概数。</p>
<div class="memo">オーストラリアは、鉄鉱石と石炭のいずれについても世界有数の輸出国である。このうち鉄鉱石の主な産地は（　Ａ　）の周辺であり、大規模な露天掘りの鉱山から鉄道で港へ運ばれ、日本や中国などに輸出されている。</div>
${choices(['鉄鉱石', 'Ａ'], [['カ', 'カ', 'キ', 'キ'], ['P', 'Q', 'P', 'Q']])}
</section>

<section>
<p><span class="q">問3</span>　次の図3は、日本と、アメリカ合衆国、中国、ドイツのいずれかであるア〜ウについて、自動車生産台数の推移を示したものである。ア〜ウと国名との正しい組合せを、下の①〜⑥のうちから一つ選べ。<span class="mark">3</span></p>
<p class="figtitle">図3</p>
${fig3}
<p class="src">乗用車と商用車の合計。OICA資料などにより作成。数値は概数。</p>
${choices(['ア', 'イ', 'ウ'], perm3('中国', 'アメリカ合衆国', 'ドイツ'))}
</section>

<section>
<p><span class="q">問4</span>　日本の工業の立地と変化について述べた次の文章中の下線部①〜④のうちから、<b>適当でないもの</b>を一つ選べ。<span class="mark">4</span></p>
<div class="memo">日本の鉄鋼業は、原料の鉄鉱石や石炭の大部分を輸入に頼っているため、①<u>大型の船が着岸できる臨海部に製鉄所が立地している</u>。セメント工業は、②<u>原料の石灰石よりも製品のセメントの方が重くなるため、大都市圏などの消費地の近くに工場が多く立地している</u>。一方、集積回路（IC）などの電子部品は、③<u>小型・軽量で価格が高く、輸送費の負担が小さいため、空港や高速道路の近くであれば地方にも工場が立地している</u>。また、1980年代後半以降の円高を背景に、④<u>生産拠点を海外へ移す企業が増え、国内の製造業が衰退する産業の空洞化が懸念されるようになった</u>。</div>
</section>

<section>
<p><span class="q">問5</span>　次の図4は、日本と、アメリカ合衆国、インド、中国のいずれかであるサ〜スについて、産業別の就業者の割合を示したものであり、ＸとＹは、鉱工業・建設業とサービス業などのいずれかである。鉱工業・建設業に該当するものとインドに該当するものとの組合せとして最も適当なものを、下の①〜⑥のうちから一つ選べ。<span class="mark">5</span></p>
<p class="figtitle">図4</p>
${fig4}
<p class="src">統計年次は2022年。ILO資料により作成。数値は概数。</p>
${choices(['鉱工業・建設業', 'インド'], [['Ｘ', 'Ｘ', 'Ｘ', 'Ｙ', 'Ｙ', 'Ｙ'], ['サ', 'シ', 'ス', 'サ', 'シ', 'ス']])}
</section>
</main></body></html>`;
writeFileSync(outDir + 'index.html', html);
console.log('wrote', outDir + 'index.html');
