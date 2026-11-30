// 演習08 第2問（浦安）改訂版 — 独立判定の指摘を反映
import { writeFileSync, readFileSync } from 'node:fs';
const here = new URL('.', import.meta.url).pathname;
const style = readFileSync(here + 'page_style.html', 'utf-8');
const outDir = new URL('../practice/08_dai2mon_urayasu/', import.meta.url).pathname;
const img = (f) => `<img src="data:image/png;base64,${readFileSync(outDir + f).toString('base64')}" style="max-width:100%;display:block;margin:8px auto">`;
const nums = ['①', '②', '③', '④', '⑤', '⑥'];
const choices = (head, rows) => {
  let t = `<table class="ch"><tr><th></th>${rows[0].map((_, i) => `<th>${nums[i]}</th>`).join('')}</tr>`;
  head.forEach((h, r) => { t += `<tr><th>${h}</th>${rows[r].map((c) => `<td>${c}</td>`).join('')}</tr>`; });
  return t + '</table>';
};
const two2 = (h1, a, h2, b) => choices([h1, h2], [[a[0], a[0], a[1], a[1]], [b[0], b[1], b[0], b[1]]]);
const two3 = (h1, a, h2, b) => choices([h1, h2], [[a[0], a[0], a[0], a[1], a[1], a[1]], [b[0], b[1], b[2], b[0], b[1], b[2]]]);
const mark = (n) => `<span class="mark">${n}</span>`;

const html = `<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>演習08 第2問 浦安</title>
${style}
<style>u{text-decoration:none;border-bottom:1.5px solid #000}.pair{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,340px),1fr));gap:8px}.pair img{margin:0}.tri{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,230px),1fr));gap:6px}.tri img{margin:0}</style>
</head><body><main>
<h1>第2問　地域調査（配点 12）</h1>
<p class="meta">解答番号 1 〜 4 ／ 目標 10分 ／ 演習08（新しい作問手順の試作・改訂版）</p>
<p class="lead">高校生のソウタさんは、東京湾に面した千葉県浦安市の変化について調べた。浦安市では、古くからの市街地を「元町」、1960年代後半から70年代前半にかけての第1期埋立地を「中町」、1970年代以降の第2期埋立地を「新町」とよんでいる。この地域に関する次の問い（問1〜4）に答えよ。</p>
<p class="figtitle">図1</p>
<div class="pair">${img('fig_1960s.png')}${img('fig_1970s.png')}</div>
${img('fig_now.png')}
<p class="src">1960年代と1970年代後半は空中写真、現在は地理院地図（標準地図）。いずれも同じ範囲・縮尺で、白黒にして地点A〜Dを加筆した。写真の黒い部分は撮影範囲の外。国土地理院の資料により作成。</p>

<section>
<p><span class="q">問1</span>　図1中の地点A〜Dを、陸地になった時期の古いものから順に並べたものとして最も適当なものを、次の①〜④のうちから一つ選べ。${mark(1)}</p>
<ol class="opts"><li>①　A → B → C → D</li><li>②　C → A → B → D</li><li>③　A → C → B → D</li><li>④　A → C → D → B</li></ol>
</section>

<section>
<p><span class="q">問2</span>　ソウタさんは、市内の地区ごとの高齢化率（65歳以上人口の割合）を調べ、次の表1を作成した。表1中のア〜ウは、元町、中町、新町のいずれかである。また、下の文ｆとｇは、高齢化率の違いが生じた理由について述べたものである。中町に該当するものと、その理由として最も適当な文との組合せとして最も適当なものを、下の①〜⑥のうちから一つ選べ。${mark(2)}</p>
<p class="figtitle">表1</p>
<table><tr><th></th><th>高齢化率（%）</th></tr><tr><th>浦安市全体</th><td>18.4</td></tr><tr><th>ア</th><td>14.1</td></tr><tr><th>イ</th><td>24.3〜31.0</td></tr><tr><th>ウ</th><td>13.8</td></tr></table>
<p class="src">2023年4月1日現在。イは地区を北部と南部に分けた二つの値を示した。浦安市資料により作成。</p>
<p>ｆ　1970〜80年代に、同じ年代の家族が集合住宅や住宅地へ一斉に入居し、その世代がそろって高齢期を迎えている。<br>
ｇ　2000年代以降も住宅の建設が続き、子育て世代が流入し続けている。</p>
${two3('理由', ['ｆ', 'ｇ'], '中町', ['ア', 'イ', 'ウ'])}
</section>

<section>
<p><span class="q">問3</span>　ソウタさんは、浦安市全体の人口の変化を調べ、次の表2を作成した。表2から読み取れることについて述べた下の文章中の空欄Ａには語句カかキのいずれか、空欄Ｂには文ｆかｇのいずれかが当てはまる。空欄Ａ・Ｂに当てはまるものの組合せとして最も適当なものを、下の①〜④のうちから一つ選べ。${mark(3)}</p>
<p class="figtitle">表2</p>
<table><tr><th></th><th>総人口（人）</th><th>65歳以上人口の割合（%）</th></tr>
<tr><th>2010年</th><td>164,877</td><td>11.7</td></tr>
<tr><th>2020年</th><td>171,362</td><td>17.7</td></tr></table>
<p class="src">国勢調査により作成。</p>
<div class="memo">2010年から2020年にかけて、浦安市の65歳以上人口は約（　Ａ　）増加した。このことと総人口の変化をあわせると、（　Ｂ　）ことがわかる。</div>
<p>Ａ　カ　1万1,000人　　キ　6,500人<br>
Ｂ　ｆ　65歳未満の人口は減少した<br>
　　ｇ　65歳未満の人口も増加した</p>
${two2('Ａ', ['カ', 'キ'], 'Ｂ', ['ｆ', 'ｇ'])}
</section>

<section>
<p><span class="q">問4</span>　ソウタさんは、高潮による浸水の危険性を調べた。次の図2は、図1と同じ範囲の標高を示したものである。図3中のサ〜スのうち一つは、想定される最大規模の高潮による浸水の深さを示した実際の想定図であり、残りの二つは実際とは異なる。また、下の文ｆとｇは、浸水の深さに差が生じる理由について述べたものである。実際の想定図と、正しい文との組合せとして最も適当なものを、下の①〜⑥のうちから一つ選べ。${mark(4)}</p>
<p class="figtitle">図2</p>${img('fig_elev.png')}
<p class="src">地理院タイル（標高タイル、5mメッシュ）により作成。</p>
<p class="figtitle">図3</p><div class="tri">${img('fig_hz_サ.png')}${img('fig_hz_シ.png')}${img('fig_hz_ス.png')}</div>
<p class="src">実際の想定図は千葉県の高潮浸水想定区域（重ねるハザードマップ）により作成。</p>
<p>ｆ　古くからの陸地は標高が低いため、高潮で入り込んだ水がたまり、深く浸水しやすい。<br>
ｇ　埋立地は造成された後に地盤沈下が進んで古くからの陸地より低くなったため、深く浸水しやすい。</p>
${two3('文', ['ｆ', 'ｇ'], '実際の想定図', ['サ', 'シ', 'ス'])}
</section>
<p class="src" style="margin-top:32px">地図・写真の出典：国土地理院（地理院タイル）、重ねるハザードマップ。</p>
</main></body></html>`;
writeFileSync(outDir + 'index.html', html);
console.log('wrote', (html.length / 1024).toFixed(0), 'KB');
