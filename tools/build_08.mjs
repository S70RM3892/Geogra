// 演習08 第2問（浦安）— 作問手順（difficulty_calibration.md 第5章）で作成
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
const perm3 = (a, b, c) => [[a, a, b, b, c, c], [b, c, a, c, a, b], [c, b, c, a, b, a]];
const two2 = (h1, a, h2, b) => choices([h1, h2], [[a[0], a[0], a[1], a[1]], [b[0], b[1], b[0], b[1]]]);
const mark = (n) => `<span class="mark">${n}</span>`;

const html = `<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>演習08 第2問 浦安</title>
${style}
<style>u{text-decoration:none;border-bottom:1.5px solid #000}.pair{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,340px),1fr));gap:8px}.pair img{margin:0}</style>
</head><body><main>
<h1>第2問　地域調査（配点 12）</h1>
<p class="meta">解答番号 1 〜 4 ／ 目標 10分 ／ 演習08（新しい作問手順の試作）</p>
<p class="lead">高校生のソウタさんは、東京湾に面した千葉県浦安市とその周辺の変化について調べた。この地域に関する次の問い（問1〜4）に答えよ。</p>
<p class="figtitle">図1</p>
<div class="pair">${img('fig_1960s.png')}${img('fig_1970s.png')}</div>
${img('fig_now.png')}
<p class="src">1960年代と1970年代後半は空中写真、現在は地理院地図（標準地図）。いずれも同じ範囲・縮尺で、白黒にして地点A〜Cを加筆した。国土地理院の資料により作成。</p>

<section>
<p><span class="q">問1</span>　ソウタさんは、図1の3枚を比べて、地点A〜Cの土地の成り立ちを次のア〜ウのように整理した。地点A〜Cとア〜ウとの正しい組合せを、下の①〜⑥のうちから一つ選べ。${mark(1)}</p>
<p>ア　1960年代の写真で、すでに集落や耕地がみられる。<br>
イ　1960年代の写真で、海を埋め立てて造成された土地がみられるが、建物はまだない。<br>
ウ　1960年代の写真では海であり、1970年代後半の写真では陸地になっている。</p>
${choices(['A', 'B', 'C'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問2</span>　ソウタさんは、浦安市の人口について調べ、次の表1を作成して先生と話した。会話文中の空欄Ａには語句カかキのいずれか、空欄Ｂには文ｆかｇのいずれかが当てはまる。空欄Ａ・Ｂに当てはまるものの組合せとして最も適当なものを、下の①〜④のうちから一つ選べ。${mark(2)}</p>
<p class="figtitle">表1</p>
<table><tr><th></th><th>総人口（人）</th><th>65歳以上人口の割合（%）</th></tr>
<tr><th>2010年</th><td>164,877</td><td>11.7</td></tr>
<tr><th>2020年</th><td>171,362</td><td>17.7</td></tr></table>
<p class="src">国勢調査により作成。</p>
<div class="memo">
<b>ソウタ</b>：浦安市の65歳以上人口の割合は、10年間で6ポイント上がっただけなので、高齢者の数はあまり増えていないと思います。<br>
<b>先生</b>：総人口も変わっているから、割合だけで判断してはいけません。表1から計算すると、65歳以上人口は10年間で約（　Ａ　）になっていますね。<br>
<b>ソウタ</b>：思ったより増えています。埋め立てでできた地区で高齢化が急に進んでいるのは、（　Ｂ　）からだと考えられます。
</div>
<p>Ａ　カ　1.1倍　　キ　1.6倍<br>
Ｂ　ｆ　1970〜80年代に埋立地の住宅へ一斉に入居した世代が、同じ時期にそろって高齢期を迎えている<br>
　　ｇ　埋立地に高齢者向けの施設が多く建設され、市外から高齢者が大量に移り住んできた</p>
${two2('Ａ', ['カ', 'キ'], 'Ｂ', ['ｆ', 'ｇ'])}
</section>

<section>
<p><span class="q">問3</span>　ソウタさんは、図1から読み取れることをまとめた。次の文章中の下線部①〜④のうちから、<b>適当でないもの</b>を一つ選べ。${mark(3)}</p>
<div class="memo">1960年代の写真では、①<u>旧江戸川の東岸に沿って集落や耕地が広がり、その南の海岸には干潟がみられる</u>。1970年代後半の写真では、②<u>旧江戸川の河口付近に、1960年代の写真にみられる入り組んだ干潟がそのまま残っている</u>一方、③<u>埋立地の南部には、倉庫や工場とみられる大きな建物が規則正しく並ぶ地区がある</u>。現在の地図では、④<u>1960年代に海であった範囲にも鉄道や高速道路が通り、市街地が広がっている</u>。</div>
</section>

<section>
<p><span class="q">問4</span>　ソウタさんは、高潮による浸水の危険性を調べるため、次の図2と表2を入手した。図2は、想定される最大規模の高潮による浸水の深さを示したものであり、表2は、図2中の地点PとQの標高を示したものである。下の文章中の空欄Ａには地点PかQのいずれか、空欄Ｂには文ｆかｇのいずれかが当てはまる。空欄Ａ・Ｂに当てはまるものの組合せとして最も適当なものを、下の①〜④のうちから一つ選べ。${mark(4)}</p>
<p class="figtitle">図2</p>${img('fig_hightide.png')}
<p class="src">千葉県の高潮浸水想定区域により作成。重ねるハザードマップおよび地理院地図を使用。図1と同じ範囲。</p>
<p class="figtitle">表2</p>
<table><tr><th></th><th>標高（m）</th></tr><tr><th>地点P</th><td>約1.1</td></tr><tr><th>地点Q</th><td>約3.3</td></tr></table>
<p class="src">地理院タイル（標高タイル、5mメッシュ）により計算。</p>
<div class="memo">想定される浸水がより深いのは地点（　Ａ　）である。海に近い埋立地の方が、内陸側よりも浸水が浅いと想定されているのは、（　Ｂ　）からである。</div>
<p>ｆ　古くからの陸地は標高が低いのに対し、埋立地は造成の際に土砂を高く盛ってつくられた<br>
ｇ　埋立地は海に面しているため、高潮で入り込んだ水がすぐに海へ流れ出る</p>
${two2('Ａ', ['P', 'Q'], 'Ｂ', ['ｆ', 'ｇ'])}
</section>
<p class="src" style="margin-top:32px">地図・写真の出典：国土地理院（地理院タイル）、重ねるハザードマップ。</p>
</main></body></html>`;
writeFileSync(outDir + 'index.html', html);
console.log('wrote', (html.length / 1024).toFixed(0), 'KB');
