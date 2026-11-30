// 演習04 第6問 地中海とその周辺地域
import { writeFileSync, mkdirSync, readFileSync } from 'node:fs';
import { map, climograph, bands } from './figs.mjs';

const here = new URL('.', import.meta.url).pathname;
const style = readFileSync(here + 'page_style.html', 'utf-8');
const outDir = new URL('../practice/04_dai6mon_chichukai/', import.meta.url).pathname;
mkdirSync(outDir, { recursive: true });

const nums = ['①', '②', '③', '④', '⑤', '⑥', '⑦', '⑧'];
const choices = (head, rows) => {
  let t = `<table class="ch"><tr><th></th>${rows[0].map((_, i) => `<th>${nums[i]}</th>`).join('')}</tr>`;
  head.forEach((h, r) => { t += `<tr><th>${h}</th>${rows[r].map((c) => `<td>${c}</td>`).join('')}</tr>`; });
  return t + '</table>';
};
const perm3 = (a, b, c) => [[a, a, b, b, c, c], [b, c, a, c, a, b], [c, b, c, a, b, a]];

const fig1 = map({
  width: 680, height: 330, detail: 50, extent: [[-12, 29], [38, 47]], rotate: [-13, 0],
  points: [
    { lon: -9.14, lat: 38.72, label: 'ア', dx: -2, dy: -10 },
    { lon: -3.70, lat: 40.42, label: 'イ', dx: 0, dy: -10 },
    { lon: 12.50, lat: 41.90, label: 'ウ', dx: 0, dy: -10 },
    { lon: 23.73, lat: 37.98, label: 'エ', dx: 0, dy: -10 },
  ],
});
const fig2 = climograph({
  temp: [6.3, 7.9, 11.2, 12.9, 16.9, 22.2, 25.6, 25.1, 20.9, 15.1, 9.9, 6.9],
  prec: [33, 35, 25, 45, 50, 23, 12, 11, 26, 59, 58, 49],
  tMin: -10, tMax: 30, pMax: 200,
});
const fig3 = bands({
  legend: ['鉱物性燃料', '機械類・輸送機械', 'その他'],
  rows: [
    { name: 'ア', values: [1, 30, 69] },
    { name: 'イ', values: [90, 0, 10] },
    { name: 'ウ', values: [6, 35, 59] },
  ],
});

const html = `<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>演習04 第6問 地中海周辺</title>
${style}
<style>u{text-decoration:none;border-bottom:1.5px solid #000}</style>
</head><body><main>
<h1>第6問　地中海とその周辺地域（配点 17）</h1>
<p class="meta">解答番号 1 〜 5 ／ 目標 10分 ／ 演習04</p>
<p class="lead">地中海とその周辺地域に関する次の問い（問1〜5）に答えよ。</p>

<section>
<p><span class="q">問1</span>　次の図2は、図1中のア〜エのいずれかの地点における月平均気温と月降水量を示したものである。図2に該当する地点として最も適当なものを、図1中のア〜エのうちから一つ選べ。<span class="mark">1</span></p>
<p class="figtitle">図1</p>
${fig1}
<p class="figtitle">図2</p>
${fig2}
<p class="src">年降水量は約430mm。平年値をもとにした概数。</p>
<ol class="opts"><li>①　ア</li><li>②　イ</li><li>③　ウ</li><li>④　エ</li></ol>
</section>

<section>
<p><span class="q">問2</span>　次の表1は、フランスと、エジプト、イタリア、トルコのいずれかであるア〜ウについて、人口と、人口に関する二つの指標ＰとＱを示したものであり、ＰとＱは、65歳以上人口の割合と都市人口率のいずれかである。65歳以上人口の割合に該当する指標と、トルコに該当するものとの組合せとして最も適当なものを、下の①〜⑥のうちから一つ選べ。<span class="mark">2</span></p>
<p class="figtitle">表1</p>
<table><tr><th></th><th>人口（万人）</th><th>Ｐ（%）</th><th>Ｑ（%）</th></tr>
<tr><th>フランス</th><td>6,820</td><td>82</td><td>22</td></tr>
<tr><th>ア</th><td>11,450</td><td>43</td><td>5</td></tr>
<tr><th>イ</th><td>5,890</td><td>72</td><td>24</td></tr>
<tr><th>ウ</th><td>8,530</td><td>77</td><td>10</td></tr></table>
<p class="src">統計年次は2023年。World Bank資料などにより作成。数値は概数。</p>
${choices(['65歳以上人口の割合', 'トルコ'], [['Ｐ', 'Ｐ', 'Ｐ', 'Ｑ', 'Ｑ', 'Ｑ'], ['ア', 'イ', 'ウ', 'ア', 'イ', 'ウ']])}
</section>

<section>
<p><span class="q">問3</span>　次の図3は、アルジェリア、イタリア、モロッコのいずれかであるア〜ウについて、輸出額の品目別の割合を示したものであり、下の表2は、ア〜ウの輸出総額を示したものである。ア〜ウと国名との正しい組合せを、下の①〜⑥のうちから一つ選べ。<span class="mark">3</span></p>
<p class="figtitle">図3</p>
${fig3}
<p class="figtitle">表2</p>
<table><tr><th></th><th>ア</th><th>イ</th><th>ウ</th></tr>
<tr><th>輸出総額（億ドル）</th><td>420</td><td>650</td><td>6,570</td></tr></table>
<p class="src">統計年次は2022年。国連資料などにより作成。数値は概数。</p>
${choices(['ア', 'イ', 'ウ'], perm3('アルジェリア', 'イタリア', 'モロッコ'))}
</section>

<section>
<p><span class="q">問4</span>　ユウトさんとミサキさんは、エジプトの人口分布について話している。次の会話文中の空欄Ａには語句PかQのいずれか、空欄Ｂには文ｆかｇのいずれかが当てはまる。空欄Ａ・Ｂに当てはまるものの組合せとして最も適当なものを、下の①〜④のうちから一つ選べ。<span class="mark">4</span></p>
<div class="memo">
<b>ユウト</b>：エジプトの面積は約100万km²、人口は約1億1,400万人だから、人口密度は1km²あたり約110人で、日本の3分の1くらいだね。<br>
<b>ミサキ</b>：でも、エジプトでは国土の約5%にすぎない地域に、人口のほぼすべて（約95%）が住んでいるんだって。<br>
<b>ユウト</b>：そうすると、その地域の人口密度は1km²あたり（　Ａ　）になるね。<br>
<b>ミサキ</b>：国土のほとんどが砂漠なのに、その地域に人が集中して農業も行われているのは、（　Ｂ　）からだね。
</div>
<p>Ａ　P　約200人　　Q　約2,000人<br>
Ｂ　ｆ　国外の湿潤な地域から流れてくる河川の水を、灌漑に利用できる<br>
　　ｇ　冬に偏西風の影響で十分な雨が降り、天水だけで小麦を栽培できる</p>
${choices(['Ａ', 'Ｂ'], [['P', 'P', 'Q', 'Q'], ['ｆ', 'ｇ', 'ｆ', 'ｇ']])}
</section>

<section>
<p><span class="q">問5</span>　地中海とその周辺地域について述べた次の文章中の下線部①〜④のうちから、<b>適当でないもの</b>を一つ選べ。<span class="mark">5</span></p>
<div class="memo">地中海沿岸の多くの地域では、①<u>夏は亜熱帯高圧帯に覆われて乾燥し、冬は偏西風や温帯低気圧の影響で降水がみられる</u>。そのため、②<u>夏の乾燥に強いオリーブやぶどう、柑橘類などの樹木作物と、冬の降水を利用した小麦の栽培が組み合わされてきた</u>。また、この地域は古くから人の移動が盛んである。③<u>スペインやイタリアなどの南ヨーロッパの国々は、第二次世界大戦後、北アフリカやトルコから多くの労働者を受け入れてきたが、自国から他国へ労働者を送り出すことはほとんどなかった</u>。地中海の南岸と東岸では、④<u>イスラームを信仰する人々が多数を占め、北アフリカの多くの国ではアラビア語が公用語となっている</u>。</div>
</section>
</main></body></html>`;
writeFileSync(outDir + 'index.html', html);
console.log('wrote');
