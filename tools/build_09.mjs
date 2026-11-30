// 演習09 第6問 アンデス山脈に沿った国々 — World Bank API のデータで作成
import { writeFileSync, readFileSync } from 'node:fs';
import { map } from './figs.mjs';
const here = new URL('.', import.meta.url).pathname;
const style = readFileSync(here + 'page_style.html', 'utf-8');
const outDir = new URL('../practice/09_dai6mon_andes/', import.meta.url).pathname;
const W = JSON.parse(readFileSync(here + 'data/wb_andes.json', 'utf-8'));
const nums = ['①', '②', '③', '④', '⑤', '⑥'];
const choices = (head, rows) => {
  let t = `<table class="ch"><tr><th></th>${rows[0].map((_, i) => `<th>${nums[i]}</th>`).join('')}</tr>`;
  head.forEach((h, r) => { t += `<tr><th>${h}</th>${rows[r].map((c) => `<td>${c}</td>`).join('')}</tr>`; });
  return t + '</table>';
};
const perm3 = (a, b, c) => [[a, a, b, b, c, c], [b, c, a, c, a, b], [c, b, c, a, b, a]];
const two2 = (h1, a, h2, b) => choices([h1, h2], [[a[0], a[0], a[1], a[1]], [b[0], b[1], b[0], b[1]]]);
const two3 = (h1, a, h2, b) => choices([h1, h2], [[a[0], a[0], a[0], a[1], a[1], a[1]], [b[0], b[1], b[2], b[0], b[1], b[2]]]);
const mark = (n) => `<span class="mark">${n}</span>`;
const v = (c, k, y, d = 1) => { const x = W[c][k][y]; return x.toFixed(d); };
const tbl = (head, rows) => `<table><tr>${head.map((h) => `<th>${h}</th>`).join('')}</tr>${rows.map((r) => `<tr>${r.map((c, i) => (i === 0 ? `<th>${c}</th>` : `<td>${c}</td>`)).join('')}</tr>`).join('')}</table>`;

const regionMap = map({ width: 520, height: 620, extent: [[-84, -45], [-60, 13]], rotate: [72, 0], detail: 110,
  points: [
    { lon: -74.07, lat: 4.71, label: 'ア', dx: 16, dy: 0 }, { lon: -78.47, lat: -0.18, label: 'イ', dx: -18, dy: 0 },
    { lon: -77.04, lat: -12.05, label: 'ウ', dx: -18, dy: 0 }, { lon: -68.15, lat: -16.5, label: 'エ', dx: 16, dy: 0 }] });

const P = `
<h1>第6問　アンデス山脈に沿った国々（配点 17）</h1>
<p class="meta">解答番号 1 〜 5 ／ 目標 10分 ／ 演習09（新しい作問手順）</p>
<p class="lead">南アメリカ大陸の西部には、アンデス山脈が南北に連なり、コロンビア、エクアドル、ペルー、ボリビア、チリなどの国々がある。この地域に関する次の問い（問1〜5）に答えよ。</p>
<p class="figtitle">図1</p>${regionMap}
<p class="src">図中のア〜エは都市を示す。</p>

<section>
<p><span class="q">問1</span>　次の文は、図1中のア〜エのいずれかの都市について述べたものである。この文に該当する都市として最も適当なものを、図1中のア〜エのうちから一つ選べ。${mark(1)}</p>
<div class="memo">赤道のすぐ近くに位置するが、標高約2,800mの高地にあるため、年間を通じて月平均気温が14℃前後とほとんど変わらない。</div>
<ol class="opts"><li>①　ア</li><li>②　イ</li><li>③　ウ</li><li>④　エ</li></ol>
</section>

<section>
<p><span class="q">問2</span>　次の表1は、チリと、コロンビア、ペルー、ボリビアのいずれかであるサ〜スについて、商品輸出額に占める二つの品目群ＸとＹの割合を示したものである。ＸとＹは、燃料（原油、天然ガス、石炭など）と、鉱石・金属（銅など）のいずれかである。鉱石・金属に該当するものと、ボリビアに該当するものとの組合せとして最も適当なものを、下の①〜⑥のうちから一つ選べ。${mark(2)}</p>
<p class="figtitle">表1</p>
${tbl(['', 'Ｘ（%）', 'Ｙ（%）'], [['チリ', v('CHL', 'fuel', '2022'), v('CHL', 'ores', '2022')], ['サ', v('PER', 'fuel', '2022'), v('PER', 'ores', '2022')], ['シ', v('BOL', 'fuel', '2022'), v('BOL', 'ores', '2022')], ['ス', v('COL', 'fuel', '2022'), v('COL', 'ores', '2022')]])}
<p class="src">統計年次は2022年。金（非貨幣用）は含まない。World Bank資料により作成。</p>
${two3('鉱石・金属', ['Ｘ', 'Ｙ'], 'ボリビア', ['サ', 'シ', 'ス'])}
</section>

<section>
<p><span class="q">問3</span>　次の表2は、アンデス山脈に沿った5か国と日本の、国土面積に占める森林の割合を示したものである。表2を参考に、この地域について述べた下の文章中の下線部①〜④のうちから、<b>適当でないもの</b>を一つ選べ。${mark(3)}</p>
<p class="figtitle">表2</p>
${tbl(['', 'コロンビア', 'エクアドル', 'ペルー', 'ボリビア', 'チリ', '日本'], [['森林の割合（%）', v('COL', 'forest', '2020'), v('ECU', 'forest', '2020'), v('PER', 'forest', '2020'), v('BOL', 'forest', '2020'), v('CHL', 'forest', '2020'), v('JPN', 'forest', '2020')]])}
<p class="src">統計年次は2020年。World Bank資料（FAOの推計）により作成。</p>
<div class="memo">エクアドルでは、①<u>国内で人口が最大の都市は首都キトではなく、太平洋岸の港湾都市グアヤキルである</u>。アンデス山脈に沿った国々は、②<u>国土の大部分が乾燥した高原や山地で占められているため、チリを除く4か国でも森林は国土の2割に満たない</u>。ペルーの太平洋沿岸では、③<u>沖合を流れる寒流の影響で雨がほとんど降らず、砂漠が広がっている</u>。チリは、④<u>銅鉱石の産出量が世界で最も多く、銅は最大の輸出品となっている</u>。</div>
</section>

<section>
<p><span class="q">問4</span>　次の表3は、コロンビアと、エクアドル、ペルー、ボリビアのいずれかであるア〜ウについて、都市人口率の変化、農林水産業就業者の割合、合計特殊出生率を示したものである。ア〜ウと国名との正しい組合せを、下の①〜⑥のうちから一つ選べ。${mark(4)}</p>
<p class="figtitle">表3</p>
${tbl(['', '都市人口率 1990年（%）', '都市人口率 2022年（%）', '農林水産業就業者の割合（%）', '合計特殊出生率'], [
  ['コロンビア', v('COL', 'urban', '1990'), v('COL', 'urban', '2022'), v('COL', 'agri', '2022'), v('COL', 'tfr', '2022')],
  ['ア', v('PER', 'urban', '1990'), v('PER', 'urban', '2022'), v('PER', 'agri', '2022'), v('PER', 'tfr', '2022')],
  ['イ', v('BOL', 'urban', '1990'), v('BOL', 'urban', '2022'), v('BOL', 'agri', '2022'), v('BOL', 'tfr', '2022')],
  ['ウ', v('ECU', 'urban', '1990'), v('ECU', 'urban', '2022'), v('ECU', 'agri', '2022'), v('ECU', 'tfr', '2022')]])}
<p class="src">農林水産業就業者の割合と合計特殊出生率は2022年。World Bank資料により作成。</p>
${choices(['ア', 'イ', 'ウ'], perm3('エクアドル', 'ペルー', 'ボリビア'))}
</section>

<section>
<p><span class="q">問5</span>　ペルーとチリの人口分布について、ナオさんとケンさんが次の表4を見ながら話している。会話文中の空欄Ａには語句カかキのいずれか、空欄Ｂには文ｆかｇのいずれかが当てはまる。空欄Ａ・Ｂに当てはまるものの組合せとして最も適当なものを、下の①〜④のうちから一つ選べ。${mark(5)}</p>
<p class="figtitle">表4</p>
${tbl(['', '都市人口率（%）', '都市人口に占める最大都市の人口の割合（%）'], [['ペルー', v('PER', 'urban', '2023'), v('PER', 'lcity_share', '2023')], ['チリ', v('CHL', 'urban', '2023'), v('CHL', 'lcity_share', '2023')]])}
<p class="src">統計年次は2023年。最大都市は都市圏の人口。World Bank資料により作成。</p>
<div class="memo">
<b>ナオ</b>：両国とも、都市人口の約4割が最大の都市に住んでいるんだね。<br>
<b>ケン</b>：総人口に占める割合に直すと、両国とも約（　Ａ　）になるよ。<br>
<b>ナオ</b>：どちらも最大の都市は首都だよね。首都にこれほど人口が集まっているのは、（　Ｂ　）からだと考えられるね。
</div>
<p>Ａ　カ　3分の1　　キ　2分の1<br>
Ｂ　ｆ　政治・経済の機能が首都に集中し、地方の農村や高地から仕事を求めて多くの人が移り住んできた<br>
　　ｇ　首都が標高3,000m以上の涼しい高地にあり、暑い低地から多くの人が移り住んできた</p>
${two2('Ａ', ['カ', 'キ'], 'Ｂ', ['ｆ', 'ｇ'])}
</section>
<p class="src" style="margin-top:32px">統計の出典：World Bank, World Development Indicators（2026年11月取得）。地図：Natural Earth（world-atlas）。</p>`;

const html = `<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>演習09 第6問 アンデス</title>
${style}
<style>u{text-decoration:none;border-bottom:1.5px solid #000}</style>
</head><body><main>${P}</main></body></html>`;
writeFileSync(outDir + 'index.html', html);
console.log('wrote', (html.length / 1024).toFixed(0), 'KB');
