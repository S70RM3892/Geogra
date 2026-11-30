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

const PR = JSON.parse(readFileSync(here + 'data/andes_profiles.json', 'utf-8'));
const regionMap = map({ width: 520, height: 620, extent: [[-84, -45], [-60, 13]], rotate: [72, 0], detail: 110,
  lines: ['A', 'B', 'C', 'D'].map((k) => ({ label: k, coords: [[PR[k].lon0, PR[k].lat], [PR[k].lon1, PR[k].lat]] })) });
const FONT = `font-family="'Hiragino Mincho ProN','Yu Mincho','IPAMincho',serif"`;
function prof(title, ys) {
  const width = 330, height = 180, L = 46, R = 10, T = 24, B = 28, yMax = 6000;
  const w = width - L - R, h = height - T - B;
  const x = (i) => L + (i / (ys.length - 1)) * w, y = (v) => T + h - (Math.max(0, v) / yMax) * h;
  let o = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}"><rect width="${width}" height="${height}" fill="#fff"/>`;
  o += `<text x="${width / 2}" y="16" font-size="14" text-anchor="middle" ${FONT} font-weight="bold">${title}</text>`;
  for (let v = 0; v <= yMax; v += 2000) o += `<line x1="${L}" y1="${y(v)}" x2="${L + w}" y2="${y(v)}" stroke="${v ? '#ccc' : '#000'}"/><text x="${L - 4}" y="${y(v) + 4}" font-size="10" text-anchor="end" ${FONT}>${v}</text>`;
  o += `<text x="${L - 4}" y="${T - 6}" font-size="10" text-anchor="end" ${FONT}>(m)</text>`;
  o += `<polygon points="${L},${y(0)} ${ys.map((v, i) => `${x(i)},${y(v)}`).join(' ')} ${L + w},${y(0)}" fill="#999" stroke="#000" stroke-width="1"/>`;
  o += `<rect x="${L}" y="${T}" width="${w}" height="${h}" fill="none" stroke="#000"/>`;
  o += `<text x="${L}" y="${T + h + 14}" font-size="10" ${FONT}>西</text><text x="${L + w}" y="${T + h + 14}" font-size="10" text-anchor="end" ${FONT}>東</text>`;
  o += `<text x="${L + w / 2}" y="${T + h + 24}" font-size="10" text-anchor="middle" ${FONT}>（距離は約900km）</text>`;
  return o + '</svg>';
}
const profOrder = [['①', 'D'], ['②', 'A'], ['③', 'C'], ['④', 'B']];

const P = `
<h1>第6問　アンデス山脈に沿った国々（配点 17）</h1>
<p class="meta">解答番号 1 〜 5 ／ 目標 10分 ／ 演習09（新しい作問手順）</p>
<p class="lead">南アメリカ大陸の西部には、アンデス山脈が南北に連なり、コロンビア、エクアドル、ペルー、ボリビア、チリなどの国々がある。この地域に関する次の問い（問1〜5）に答えよ。</p>
<p class="figtitle">図1</p>${regionMap}
<p class="src">図中の線A〜Dは問1で用いる。</p>

<section>
<p><span class="q">問1</span>　図1中の線A〜Dは、いずれも太平洋岸から東へ約900kmの区間を示している。次の①〜④は、線A〜Dのいずれかに沿った地形の断面図である。線Cに沿った断面図として最も適当なものを、次の①〜④のうちから一つ選べ。なお、断面図は左端が西（太平洋側）で、高さを強調して表現している。${mark(1)}</p>
<div class="row">${profOrder.map(([t, k]) => prof(t, PR[k].prof)).join('')}</div>
<p class="src">AWS Terrain Tiles（SRTMなど）の標高データにより作成。海面下は0mとして表示。</p>
</section>

<section>
<p><span class="q">問2</span>　次の表1は、チリと、コロンビア、ペルー、ボリビアのいずれかであるサ〜スについて、商品輸出額に占める二つの品目群ＸとＹの割合を示したものである。ＸとＹは、燃料（原油、天然ガス、石炭など）と、鉱石・金属（銅など）のいずれかである。鉱石・金属に該当するものと、ボリビアに該当するものとの組合せとして最も適当なものを、下の①〜⑥のうちから一つ選べ。${mark(2)}</p>
<p class="figtitle">表1</p>
${tbl(['', 'Ｘ（%）', 'Ｙ（%）'], [['チリ', v('CHL', 'fuel', '2022'), v('CHL', 'ores', '2022')], ['サ', v('PER', 'fuel', '2022'), v('PER', 'ores', '2022')], ['シ', v('BOL', 'fuel', '2022'), v('BOL', 'ores', '2022')], ['ス', v('COL', 'fuel', '2022'), v('COL', 'ores', '2022')]])}
<p class="src">統計年次は2022年。金（非貨幣用）は含まない。World Bank資料により作成。</p>
${two3('鉱石・金属', ['Ｘ', 'Ｙ'], 'ボリビア', ['サ', 'シ', 'ス'])}
</section>

<section>
<p><span class="q">問3</span>　次の表2は、アンデス山脈に沿った5か国と日本について、国土面積に占める森林の割合を2000年と2020年で示したものである。表2を参考に、この地域について述べた下の文章中の下線部①〜④のうちから、<b>適当でないもの</b>を一つ選べ。${mark(3)}</p>
<p class="figtitle">表2</p>
${tbl(['', '2000年（%）', '2020年（%）'], ['COL', 'ECU', 'PER', 'BOL', 'CHL', 'JPN'].map((c, i) => [['コロンビア', 'エクアドル', 'ペルー', 'ボリビア', 'チリ', '日本'][i], v(c, 'forest', '2000'), v(c, 'forest', '2020')]))}
<p class="src">World Bank資料（FAOの推計）により作成。</p>
<div class="memo">コロンビア、エクアドル、ペルー、ボリビアでは、①<u>国土のおよそ半分が森林であり、その多くはアンデス山脈の東側に広がるアマゾン川流域の熱帯林である</u>。これらの4か国ではいずれも森林の割合が低下しており、②<u>2000年から2020年にかけての低下の幅は、エクアドルが最も大きい</u>。一方、チリは、③<u>5か国の中で森林の割合が最も低く、2000年から2020年にかけても森林の割合が低下し続けた</u>。ペルーの太平洋沿岸では、④<u>沖合を流れる寒流の影響で雨がほとんど降らず、砂漠が広がっている</u>。</div>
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
<p><span class="q">問5</span>　ペルー、チリ、ボリビアの人口分布について、ナオさんとケンさんが次の表4を見ながら話している。会話文中の空欄Ａには語句カかキのいずれか、空欄Ｂには文ｆかｇのいずれかが当てはまる。空欄Ａ・Ｂに当てはまるものの組合せとして最も適当なものを、下の①〜④のうちから一つ選べ。${mark(5)}</p>
<p class="figtitle">表4</p>
${tbl(['', '総人口（万人）', '国内最大の都市の人口（万人）'], [['ペルー', (W.PER.pop['2023'] / 1e4).toFixed(0), (W.PER.lcity['2023'] / 1e4).toFixed(0)], ['チリ', (W.CHL.pop['2023'] / 1e4).toFixed(0), (W.CHL.lcity['2023'] / 1e4).toFixed(0)], ['ボリビア', (W.BOL.pop['2023'] / 1e4).toFixed(0), (W.BOL.lcity['2023'] / 1e4).toFixed(0)]])}
<p class="src">統計年次は2023年。都市の人口は都市圏の人口。World Bank資料により作成。</p>
<div class="memo">
<b>ナオ</b>：ペルーとチリでは、国内最大の都市に総人口の約（　Ａ　）が住んでいるんだね。<br>
<b>ケン</b>：ボリビアは、その割合がずっと低いね。<br>
<b>ナオ</b>：ボリビアでこの割合が低いのは、（　Ｂ　）からだと考えられるよ。
</div>
<p>Ａ　カ　3分の1　　キ　4分の1<br>
Ｂ　ｆ　憲法上の首都と政府所在地が別の都市にあり、さらに東部の低地では農業開発とともに大きな都市が成長して、人口が複数の都市に分散している<br>
　　ｇ　国土の大部分が標高4,000m以上の高原で都市が発達しにくく、国民の大部分が農村に住んでいる</p>
${two2('Ａ', ['カ', 'キ'], 'Ｂ', ['ｆ', 'ｇ'])}
</section>
<p class="src" style="margin-top:32px">統計の出典：World Bank, World Development Indicators（2026年11月取得）。標高：AWS Terrain Tiles。地図：Natural Earth（world-atlas）。</p>`;

const html = `<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>演習09 第6問 アンデス</title>
${style}
<style>u{text-decoration:none;border-bottom:1.5px solid #000}</style>
</head><body><main>${P}</main></body></html>`;
writeFileSync(outDir + 'index.html', html);
console.log('wrote', (html.length / 1024).toFixed(0), 'KB');
