// 演習05 第2問 地域調査（甲府盆地とその周辺）
import { writeFileSync, readFileSync } from 'node:fs';
import { climograph } from './figs.mjs';

const here = new URL('.', import.meta.url).pathname;
const style = readFileSync(here + 'page_style.html', 'utf-8');
const outDir = new URL('../practice/05_dai2mon_kofu/', import.meta.url).pathname;
const img = (f) => `<img src="data:image/png;base64,${readFileSync(outDir + f).toString('base64')}" style="max-width:100%;display:block;margin:8px auto">`;

const nums = ['①', '②', '③', '④', '⑤', '⑥'];
const choices = (head, rows) => {
  let t = `<table class="ch"><tr><th></th>${rows[0].map((_, i) => `<th>${nums[i]}</th>`).join('')}</tr>`;
  head.forEach((h, r) => { t += `<tr><th>${h}</th>${rows[r].map((c) => `<td>${c}</td>`).join('')}</tr>`; });
  return t + '</table>';
};
const perm3 = (a, b, c) => [[a, a, b, b, c, c], [b, c, a, c, a, b], [c, b, c, a, b, a]];

const kofu = climograph({ title: 'サ', tMin: -10, tMax: 30, pMax: 400,
  temp: [3.1, 4.7, 8.6, 14.0, 18.6, 22.2, 25.9, 27.1, 23.2, 17.0, 10.7, 5.4],
  prec: [42.7, 44.4, 87.6, 79.4, 86.9, 120.6, 141.2, 133.1, 189.7, 140.0, 58.1, 36.9] });
const shizuoka = climograph({ title: 'シ', tMin: -10, tMax: 30, pMax: 400,
  temp: [6.9, 7.7, 10.7, 15.2, 19.2, 22.4, 26.1, 27.4, 24.5, 19.4, 14.3, 9.3],
  prec: [79.6, 105.3, 207.1, 222.2, 215.3, 268.9, 296.6, 186.5, 280.6, 250.3, 134.2, 80.7] });

const html = `<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>演習05 第2問 甲府盆地</title>
${style}
<style>u{text-decoration:none;border-bottom:1.5px solid #000}</style>
</head><body><main>
<h1>第2問　地域調査（配点 12）</h1>
<p class="meta">解答番号 1 〜 4 ／ 目標 10分 ／ 演習05</p>
<p class="lead">高校生のハルカさんは、山梨県の甲府盆地とその周辺地域について調べた。この地域に関する次の問い（問1〜4）に答えよ。</p>

<section>
<p><span class="q">問1</span>　ハルカさんは、京戸川が山地から甲府盆地へ流れ出る付近の地形図（図1）を読み取り、地点ＸとＹの間の土地について次のメモにまとめた。メモ中の空欄Ａには語句カかキのいずれか、空欄Ｂには文ｆかｇのいずれかが当てはまる。空欄Ａ・Ｂに当てはまるものの組合せとして最も適当なものを、下の①〜④のうちから一つ選べ。<span class="mark">1</span></p>
<p class="figtitle">図1</p>
${img('fig1_fan.png')}
<p class="src">地理院地図（標準地図）により作成。原図を白黒にし、地点X・Yを加筆。</p>
<div class="memo"><b>メモ</b><br>
地点Ｘの標高は約439m、地点Ｙの標高は約341mである。図1の縮尺から読み取ると、ＸからＹまでの平均的な傾斜はおよそ（　Ａ　）である。ＸとＹの間には、地図記号から果樹園が広く分布していることがわかる。これは、この土地が（　Ｂ　）ためと考えられる。</div>
<p>Ａ　カ　1%　　キ　5%<br>
Ｂ　ｆ　砂や礫が厚く堆積していて水はけがよく、水を張る水田には適さない<br>
　　ｇ　地下水位が高く湿った土地であり、水を多く必要とする果樹の栽培に適している</p>
${choices(['Ａ', 'Ｂ'], [['カ', 'カ', 'キ', 'キ'], ['ｆ', 'ｇ', 'ｆ', 'ｇ']])}
</section>

<section>
<p><span class="q">問2</span>　ハルカさんは、甲府の気候の特徴を調べるため、甲府と静岡の気候を比べた。次の図2中のサとシは、甲府と静岡のいずれかの月平均気温と月降水量を示したものである。また、下の文ｆとｇは、どちらかの都市の気候の特徴とその背景を述べたものである。甲府に該当する図と、甲府に当てはまる文との組合せとして最も適当なものを、下の①〜④のうちから一つ選べ。<span class="mark">2</span></p>
<p class="figtitle">図2</p>
<div class="row">${kofu}${shizuoka}</div>
<p class="src">統計期間は1991〜2020年。気象庁資料により作成。一部は概数。</p>
<p>ｆ　周囲を山地に囲まれた内陸に位置するため、海からの湿った風が入りにくく降水量が少なく、気温の年較差が大きい。<br>
ｇ　沖合を流れる暖流や海の影響を受けるため冬でも温暖で、梅雨や台風の時期を中心に降水量が多い。</p>
${choices(['甲府', '文'], [['サ', 'サ', 'シ', 'シ'], ['ｆ', 'ｇ', 'ｆ', 'ｇ']])}
</section>

<section>
<p><span class="q">問3</span>　ハルカさんは、山梨県で栽培がさかんな果樹について調べ、次の表1を作成した。表1中のア〜ウは、ぶどう、もも、りんごのいずれかについて、全国の収穫量と、収穫量の多い上位3県およびその全国に占める割合を示したものである。ア〜ウと品目名との正しい組合せを、下の①〜⑥のうちから一つ選べ。<span class="mark">3</span></p>
<p class="figtitle">表1</p>
<table><tr><th></th><th>全国の収穫量</th><th>1位</th><th>2位</th><th>3位</th></tr>
<tr><th>ア</th><td>約11万t</td><td>山梨 31%</td><td>福島 26%</td><td>長野 9%</td></tr>
<tr><th>イ</th><td>約60万t</td><td>青森 60%</td><td>長野 18%</td><td>岩手 6%</td></tr>
<tr><th>ウ</th><td>約17万t</td><td>山梨 25%</td><td>長野 19%</td><td>岡山 9%</td></tr></table>
<p class="src">統計年次は2023年産。農林水産省資料により作成。数値は概数。</p>
${choices(['ア', 'イ', 'ウ'], perm3('ぶどう', 'もも', 'りんご'))}
</section>

<section>
<p><span class="q">問4</span>　ハルカさんは、甲府盆地の水害の危険性を調べるため、ハザードマップを入手した。次の図3は、想定される最大規模の降雨によって河川が氾濫した場合の浸水の深さを示したものである。図3から読み取れることや、ハザードマップについて述べた文として下線部が<b>適当でないもの</b>を、次の①〜④のうちから一つ選べ。<span class="mark">4</span></p>
<p class="figtitle">図3</p>
${img('fig4_flood.png')}
<p class="src">国土交通省・山梨県の洪水浸水想定区域（想定最大規模）により作成。重ねるハザードマップおよび地理院地図を使用。</p>
<ol class="opts">
<li>①　浸水が想定される区域は、<u>盆地の底の平坦な土地に広く分布しており、周囲の山地の斜面にはほとんどみられない</u>。</li>
<li>②　想定される浸水の深さが3m以上の区域は、<u>盆地の南部の笛吹川沿いの低い土地に広くみられる</u>。</li>
<li>③　この地図は、<u>過去に実際に浸水した範囲と深さを記録したものであり、記録のない場所で浸水が起こるおそれはない</u>。</li>
<li>④　甲府駅周辺の中心市街地は、<u>盆地の北側の山麓に近い場所にあり、想定される浸水の深さは盆地の南部に比べて小さい</u>。</li>
</ol>
</section>
<p class="src">地図の出典：国土地理院（地理院タイル）、重ねるハザードマップ。</p>
</main></body></html>`;
writeFileSync(outDir + 'index.html', html);
console.log('wrote');
