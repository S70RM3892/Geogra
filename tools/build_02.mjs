// 演習02 第5問 人口と都市 を HTML に組み立てる
import { writeFileSync, mkdirSync } from 'node:fs';
import { map, pyramid, lineChart } from './figs.mjs';

const outDir = new URL('../practice/02_dai5mon_jinko_toshi/', import.meta.url).pathname;
mkdirSync(outDir, { recursive: true });

// ---- 図1 世界地図（国を塗る）
const fig1 = map({
  width: 680, height: 350,
  shaded: [
    { id: '076', fill: '#777', label: 'A', at: [-52, -10] },
    { id: '356', fill: '#777', label: 'B', at: [78, 21] },
    { id: '156', fill: '#777', label: 'C', at: [102, 35] },
    { id: '360', fill: '#777', label: 'D', at: [116, -3] },
  ],
});

// ---- 図2 人口ピラミッド（概形）
const cohortsTotal = {
  // 総人口に占める各5歳階級の割合（男女計、%）
  uae: [6, 6, 5, 4.5, 7.5, 12, 13.5, 12, 9.5, 7.5, 5.5, 4, 2.5, 1.2, 0.6, 0.3, 0.2, 0.1],
  jpn: [3.5, 3.9, 4.2, 4.4, 4.8, 4.9, 5.2, 5.9, 6.6, 7.7, 7.0, 6.2, 5.9, 7.2, 7.4, 5.9, 4.8, 5.0],
};
const maleShare = {
  uae: [0.51, 0.51, 0.51, 0.53, 0.68, 0.75, 0.75, 0.75, 0.75, 0.75, 0.75, 0.74, 0.7, 0.65, 0.6, 0.55, 0.5, 0.45],
  jpn: [0.51, 0.51, 0.51, 0.51, 0.51, 0.51, 0.51, 0.51, 0.505, 0.505, 0.5, 0.5, 0.495, 0.48, 0.47, 0.45, 0.4, 0.3],
};
const split = (k) => ({
  male: cohortsTotal[k].map((v, i) => v * maleShare[k][i]),
  female: cohortsTotal[k].map((v, i) => v * (1 - maleShare[k][i])),
});
const nga = {
  male: Array.from({ length: 18 }, (_, i) => 8.3 * Math.pow(0.86, i) * (i > 12 ? 0.8 : 1)),
  female: Array.from({ length: 18 }, (_, i) => 8.0 * Math.pow(0.865, i) * (i > 12 ? 0.85 : 1)),
};
const fig2 =
  `<div class="row">` +
  pyramid({ ...split('uae'), title: 'ア', max: 12 }) +
  pyramid({ ...nga, title: 'イ', max: 10 }) +
  pyramid({ ...split('jpn'), title: 'ウ', max: 5 }) +
  `</div>`;

// ---- 図3 地図（地点P・Q）
const fig3 = map({
  width: 520, height: 400, detail: 50, extent: [[88, -42], [160, 24]], rotate: [-125, 0],
  points: [
    { lon: 100.5, lat: 13.75, label: 'P', dx: 14, dy: -6 },
    { lon: 151.2, lat: -33.87, label: 'Q', dx: 14, dy: -6 },
  ],
});

// ---- 図4 都市人口率の推移（概数）
const fig4 = lineChart({
  xs: [1960, 1970, 1980, 1990, 2000, 2010, 2020],
  yLabel: '（%）',
  series: [
    { name: 'ア', values: [16.2, 17.4, 19.4, 26.4, 35.9, 49.2, 61.4], labelDy: -6 },
    { name: 'イ', values: [15.4, 17.8, 22.0, 29.7, 34.8, 43.5, 52.0], dash: '7 4', labelDy: 8 },
    { name: 'ウ', values: [63.3, 71.9, 76.2, 77.3, 78.6, 90.8, 91.8], dash: '2 3' },
  ],
});

const choices6 = (head, rows) => {
  const nums = ['①', '②', '③', '④', '⑤', '⑥', '⑦', '⑧'];
  let t = `<table class="ch"><tr><th></th>${rows[0].map((_, i) => `<th>${nums[i]}</th>`).join('')}</tr>`;
  head.forEach((h, r) => { t += `<tr><th>${h}</th>${rows[r].map((c) => `<td>${c}</td>`).join('')}</tr>`; });
  return t + '</table>';
};

const html = `<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>演習02 第5問 人口と都市</title>
<style>
:root{--ink:#111;--paper:#fff;--line:#000}
body{background:var(--paper);color:var(--ink);font-family:'Hiragino Mincho ProN','Yu Mincho','IPAMincho',serif;line-height:1.8;margin:0}
main{max-width:760px;margin:0 auto;padding:24px 16px 80px}
h1{font-size:20px;border:2px solid var(--line);padding:6px 12px;display:inline-block}
.lead{margin:8px 0 24px}
section{margin:32px 0;padding-top:8px;border-top:1px solid #999}
.q{font-weight:bold}
.mark{display:inline-block;border:1.5px solid var(--line);padding:0 8px;margin:0 2px;font-family:sans-serif;font-size:14px}
svg{max-width:100%;height:auto;display:block;margin:8px auto}
figure{margin:12px 0;text-align:center}
figcaption{font-size:13px;color:#333}
.figtitle{text-align:center;font-weight:bold;margin-top:12px}
.src{font-size:12px;text-align:right;color:#333}
.row{display:flex;flex-wrap:wrap;justify-content:center;gap:4px}
.row svg{margin:0}
table{border-collapse:collapse;margin:10px auto;font-size:14px}
td,th{border:1px solid var(--line);padding:3px 8px;text-align:center}
table.ch th:first-child{background:#f2f2f2}
ol.opts{list-style:none;padding-left:0}
ol.opts li{margin:6px 0;padding-left:1.6em;text-indent:-1.6em}
.memo{border:1px solid var(--line);padding:8px 14px;margin:10px 0}
.meta{font-family:sans-serif;font-size:13px;color:#444}
</style></head><body><main>
<h1>第5問　人口と都市（配点 20）</h1>
<p class="meta">解答番号 1 〜 6 ／ 目標 12分 ／ 演習02</p>
<p class="lead">人口と都市に関する次の問い（問1〜6）に答えよ。</p>

<section>
<p><span class="q">問1</span>　次の図1中のA〜Dは、人口の多いアジアと南アメリカの4か国を示したものであり、下の表1中のア〜エは、A〜Dのいずれかの国の人口に関する指標である。図1中のBに該当するものを、表1中のア〜エのうちから一つ選べ。<span class="mark">1</span></p>
<p class="figtitle">図1</p>
${fig1}
<p class="figtitle">表1</p>
<table><tr><th></th><th>総人口</th><th>65歳以上人口の割合</th><th>都市人口率</th></tr>
<tr><th>ア</th><td>約14.1億人</td><td>約14%</td><td>約65%</td></tr>
<tr><th>イ</th><td>約2.2億人</td><td>約10%</td><td>約88%</td></tr>
<tr><th>ウ</th><td>約14.4億人</td><td>約7%</td><td>約36%</td></tr>
<tr><th>エ</th><td>約2.8億人</td><td>約7%</td><td>約58%</td></tr></table>
<p class="src">統計年次は2023年ごろ。World Bank資料により作成。数値は概数。</p>
<ol class="opts"><li>①　ア</li><li>②　イ</li><li>③　ウ</li><li>④　エ</li></ol>
</section>

<section>
<p><span class="q">問2</span>　次の図2中のア〜ウは、アラブ首長国連邦、日本、ナイジェリアのいずれかの国の人口ピラミッドを示したものである。ア〜ウと国名との正しい組合せを、下の①〜⑥のうちから一つ選べ。<span class="mark">2</span></p>
<p class="figtitle">図2</p>
${fig2}
<p class="src">統計年次は2020年ごろ。国連資料などにより作成した概形。横軸は総人口に占める割合で、目盛りは図ごとに異なる。</p>
${choices6(['ア', 'イ', 'ウ'], [
  ['日本', '日本', 'ナイジェリア', 'ナイジェリア', 'アラブ首長国連邦', 'アラブ首長国連邦'],
  ['ナイジェリア', 'アラブ首長国連邦', '日本', 'アラブ首長国連邦', '日本', 'ナイジェリア'],
  ['アラブ首長国連邦', 'ナイジェリア', 'アラブ首長国連邦', '日本', 'ナイジェリア', '日本'],
])}
</section>

<section>
<p><span class="q">問3</span>　次の表2中のア〜ウは、アメリカ合衆国、イギリス、オーストラリアのいずれかの国について、その国に住む外国生まれの人の出生国を、人数の多い順に上位3か国示したものである。ア〜ウと国名との正しい組合せを、下の①〜⑥のうちから一つ選べ。<span class="mark">3</span></p>
<p class="figtitle">表2</p>
<table><tr><th></th><th>1位</th><th>2位</th><th>3位</th></tr>
<tr><th>ア</th><td>インド</td><td>ポーランド</td><td>パキスタン</td></tr>
<tr><th>イ</th><td>メキシコ</td><td>インド</td><td>中国</td></tr>
<tr><th>ウ</th><td>イングランド</td><td>インド</td><td>中国</td></tr></table>
<p class="src">統計年次は2021〜2022年。各国の国勢調査などにより作成。イギリスはイングランドとウェールズの値。</p>
${choices6(['ア', 'イ', 'ウ'], [
  ['アメリカ合衆国', 'アメリカ合衆国', 'イギリス', 'イギリス', 'オーストラリア', 'オーストラリア'],
  ['イギリス', 'オーストラリア', 'アメリカ合衆国', 'オーストラリア', 'アメリカ合衆国', 'イギリス'],
  ['オーストラリア', 'イギリス', 'オーストラリア', 'アメリカ合衆国', 'イギリス', 'アメリカ合衆国'],
])}
</section>

<section>
<p><span class="q">問4</span>　大都市について調べたサトシさんは、次のメモを作成した。メモ中の空欄Ａには図3中の都市PかQのいずれか、空欄Ｂには下の文ｆかｇのいずれかが当てはまる。空欄Ａ・Ｂに当てはまるものの組合せとして最も適当なものを、下の①〜④のうちから一つ選べ。<span class="mark">4</span></p>
<p class="figtitle">図3</p>
${fig3}
<div class="memo"><b>メモ</b><br>
国内で人口が第2位の都市と比べて、人口が何倍にもなるほど突出した都市を、プライメートシティ（首位都市）とよぶ。図3中の都市PとQのうち、プライメートシティにあたるのは（　Ａ　）である。この都市に人口が集中した背景には、（　Ｂ　）ことがある。</div>
<p>ｆ　政治・経済の機能が首都に集中し、農村から仕事を求める人々が大量に流入した<br>
ｇ　国土の大部分が乾燥しており、人々が住むのに適した湿潤な沿岸部に人口が限られる</p>
${choices6(['Ａ', 'Ｂ'], [['P', 'P', 'Q', 'Q'], ['ｆ', 'ｇ', 'ｆ', 'ｇ']])}
</section>

<section>
<p><span class="q">問5</span>　世界の都市問題について述べた次の文a〜cの正誤の組合せとして正しいものを、下の①〜⑧のうちから一つ選べ。<span class="mark">5</span></p>
<p>a　先進国の大都市では、都心周辺の古い市街地で建物の老朽化が進み、高齢者や低所得者の割合が高まって地域が衰退するインナーシティ問題がみられる。<br>
b　衰退した都心周辺の地区が再開発されると、家賃や地価が下がり、それまでより所得の低い人々が多く流入する。このような現象をジェントリフィケーションとよぶ。<br>
c　発展途上国の大都市では、流入した人々を雇用できるだけの工業が十分に発達しているため、路上での物売りなどのインフォーマルセクターで働く人はほとんどみられない。</p>
${choices6(['a', 'b', 'c'], [
  ['正', '正', '正', '正', '誤', '誤', '誤', '誤'],
  ['正', '正', '誤', '誤', '正', '正', '誤', '誤'],
  ['正', '誤', '正', '誤', '正', '誤', '正', '誤'],
])}
</section>

<section>
<p><span class="q">問6</span>　次の図4中のア〜ウは、中国、ナイジェリア、日本のいずれかの国について、都市人口率の推移を示したものである。ア〜ウと国名との正しい組合せを、下の①〜⑥のうちから一つ選べ。<span class="mark">6</span></p>
<p class="figtitle">図4</p>
${fig4}
<p class="src">World Bank資料により作成。数値は概数。</p>
${choices6(['ア', 'イ', 'ウ'], [
  ['中国', '中国', '日本', '日本', 'ナイジェリア', 'ナイジェリア'],
  ['日本', 'ナイジェリア', '中国', 'ナイジェリア', '中国', '日本'],
  ['ナイジェリア', '日本', 'ナイジェリア', '中国', '日本', '中国'],
])}
</section>
</main></body></html>`;

writeFileSync(outDir + 'index.html', html);
console.log('wrote', outDir + 'index.html');
