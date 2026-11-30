// 通し演習10 第3問 世界の大地形と火山・地震
// データ: tools/build_m10_q3_landforms_data.py が作る tools/data/m10_q3_landforms.json と tools/data/m10_q3/*.png
//   標高: AWS Terrain Tiles（terrarium）、陰影起伏図・標高: 地理院タイル、国境: world-atlas（Natural Earth）
import { writeFileSync, readFileSync, mkdirSync } from 'node:fs';
import { map } from './figs.mjs';
const here = new URL('.', import.meta.url).pathname;
const style = readFileSync(here + 'page_style.html', 'utf-8');
const outDir = new URL('../practice/m10_q3_landforms/', import.meta.url).pathname;
mkdirSync(outDir, { recursive: true });
const D = JSON.parse(readFileSync(here + 'data/m10_q3_landforms.json', 'utf-8'));
const png = (f) => `data:image/png;base64,${readFileSync(here + 'data/m10_q3/' + f).toString('base64')}`;
const nums = ['①', '②', '③', '④', '⑤', '⑥'];
const FONT = `font-family="'Hiragino Mincho ProN','Yu Mincho','IPAMincho',serif"`;
const choices = (head, rows) => {
  let t = `<table class="ch"><tr><th></th>${rows[0].map((_, i) => `<th>${nums[i]}</th>`).join('')}</tr>`;
  head.forEach((h, r) => { t += `<tr><th>${h}</th>${rows[r].map((c) => `<td>${c}</td>`).join('')}</tr>`; });
  return t + '</table>';
};
const perm3 = (a, b, c) => [[a, a, b, b, c, c], [b, c, a, c, a, b], [c, b, c, a, b, a]];
const two2 = (h1, a, h2, b) => choices([h1, h2], [[a[0], a[0], a[1], a[1]], [b[0], b[1], b[0], b[1]]]);
const mark = (n) => `<span class="mark">${n}</span>`;
const tbl = (head, rows) => `<table><tr>${head.map((h) => `<th>${h}</th>`).join('')}</tr>${rows.map((r) => `<tr>${r.map((c, i) => (i === 0 ? `<th>${c}</th>` : `<td>${c}</td>`)).join('')}</tr>`).join('')}</table>`;
const r10 = (v) => (Math.round(v / 10) * 10).toLocaleString('en-US');

// 断面図（共通）: xs=距離(km), ys=標高(m)。yMin<0 なら海面下も描く。
function prof({ title = '', xs, ys, yMin = 0, yMax, yStep, width = 330, height = 180, left = '西', right = '東', note = '', marks = [], xTicks = null }) {
  const L = 50, R = 12, T = title ? 26 : 12, B = note ? 34 : 22;
  const w = width - L - R, h = height - T - B, x0 = xs[0], x1 = xs[xs.length - 1];
  const x = (v) => L + ((v - x0) / (x1 - x0)) * w;
  const y = (v) => T + h - ((Math.max(yMin, Math.min(yMax, v)) - yMin) / (yMax - yMin)) * h;
  let o = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}"><rect width="${width}" height="${height}" fill="#fff"/>`;
  if (title) o += `<text x="${L + w / 2}" y="17" font-size="15" text-anchor="middle" ${FONT} font-weight="bold">${title}</text>`;
  if (yMin < 0) o += `<rect x="${L}" y="${y(0)}" width="${w}" height="${y(yMin) - y(0)}" fill="#e8e8e8"/>`;
  for (let v = yMin; v <= yMax; v += yStep) {
    o += `<line x1="${L}" y1="${y(v)}" x2="${L + w}" y2="${y(v)}" stroke="${v === 0 ? '#000' : '#bbb'}" stroke-width="${v === 0 ? 1 : 0.6}"/>`;
    o += `<text x="${L - 4}" y="${y(v) + 4}" font-size="10" text-anchor="end" ${FONT}>${v}</text>`;
  }
  o += `<text x="${L - 4}" y="${T - 4}" font-size="10" text-anchor="end" ${FONT}>(m)</text>`;
  o += `<polygon points="${x(x0)},${y(yMin)} ${xs.map((d, i) => `${x(d)},${y(ys[i])}`).join(' ')} ${x(x1)},${y(yMin)}" fill="#8a8a8a" stroke="#000" stroke-width="0.8"/>`;
  o += `<rect x="${L}" y="${T}" width="${w}" height="${h}" fill="none" stroke="#000"/>`;
  if (xTicks) for (const t of xTicks) {
    o += `<line x1="${x(t)}" y1="${T + h}" x2="${x(t)}" y2="${T + h + 4}" stroke="#000"/><text x="${x(t)}" y="${T + h + 14}" font-size="10" text-anchor="middle" ${FONT}>${t}</text>`;
  }
  const ly = T + h + (xTicks ? 26 : 14);
  o += `<text x="${L}" y="${ly}" font-size="11" ${FONT}>${left}</text><text x="${L + w}" y="${ly}" font-size="11" text-anchor="end" ${FONT}>${right}</text>`;
  if (note) o += `<text x="${L + w / 2}" y="${ly + (xTicks ? 0 : 12)}" font-size="10" text-anchor="middle" ${FONT}>${note}</text>`;
  for (const m of marks) {
    const mx = x(xs[m.i]), my = y(ys[m.i]) - 6;
    o += `<polygon points="${mx - 6},${my - 12} ${mx + 6},${my - 12} ${mx},${my}" fill="#000"/>`;
    o += `<text x="${mx}" y="${my - 16}" font-size="15" text-anchor="middle" ${FONT} font-weight="bold">${m.label}</text>`;
  }
  return o + '</svg>';
}

// ---------- 問1 ----------
const Q1 = D.q1;
const q1map = map({
  width: 680, height: 360, rotate: [-10, 0], detail: 110,
  lines: [['A', 'A_scandinavia'], ['B', 'B_deccan'], ['C', 'C_alps'], ['D', 'D_eastaus']].map(([lb, k]) => ({ label: lb, coords: [[Q1[k].lon0, Q1[k].lat], [Q1[k].lon1, Q1[k].lat]] })),
});
const q1xs = Q1.A_scandinavia.prof.map((_, i, a) => (i / (a.length - 1)) * 700);
// ①東オーストラリア ②スカンディナヴィア北部 ③デカン ④アルプス
const q1order = ['D_eastaus', 'A_scandinavia', 'B_deccan', 'C_alps'];
const q1profs = q1order.map((k, i) => prof({ title: nums[i], xs: q1xs, ys: Q1[k].prof.map((v) => Math.max(0, v)), yMax: 4000, yStep: 1000, note: '（距離は700km）' })).join('');

// ---------- 問2 ----------
const Q2 = D.q2;
// ア=アパラチア（Q）, イ=カナダ楯状地（R）, ウ=ザグロス（P）
const q2panels = [['ア', 'appalachian'], ['イ', 'shield'], ['ウ', 'zagros']];
const q2img = `<div class="row">${q2panels.map(([t, k]) => `<figure style="margin:4px"><img src="${png(`q2_${k}.png`)}" width="220" height="220" alt="${t}" style="border:1px solid #000;display:block"><figcaption style="font-size:16px;font-weight:bold">${t}</figcaption></figure>`).join('')}</div>`;
const q2map = map({
  width: 680, height: 330, extent: [[-100, 12], [66, 62]], rotate: [17, 0], detail: 110,
  points: [
    { lon: Q2.zagros.lon, lat: Q2.zagros.lat, label: 'P', dx: 0, dy: -10 },
    { lon: Q2.appalachian.lon, lat: Q2.appalachian.lat, label: 'Q', dx: 14, dy: 12 },
    { lon: Q2.shield.lon, lat: Q2.shield.lat, label: 'R', dx: 14, dy: -4 },
  ],
});

// ---------- 問3 ----------
// X–Y: 北緯39.852度（岩手山＝E）、V–W: 北緯34.08度（三宅島＝F）。問2のP〜Rと重ならない記号にした。横軸の縮尺は2つの断面で異なる（注に明記）。
const Q3 = D.q3;
const T3 = Q3.tohoku, I3 = Q3.izu;
const q3map = map({
  width: 460, height: 460, extent: [[137.6, 32.6], [145.6, 41.8]], rotate: [-141.5, 0], detail: 10,
  lines: [
    { label: 'Y', coords: [[T3.w, T3.lat], [T3.e, T3.lat]] },
    { label: 'W', coords: [[I3.w, I3.lat], [I3.e, I3.lat]] },
  ],
  points: [
    { lon: 141.001, lat: 39.852, label: 'E', dx: 0, dy: -12 },
    { lon: 139.529, lat: 34.08, label: 'F', dx: 0, dy: -12 },
    { lon: T3.w, lat: T3.lat, label: 'X', dx: -6, dy: -12 },
    { lon: I3.w, lat: I3.lat, label: 'V', dx: -6, dy: -12 },
  ],
});
const q3profT = prof({
  title: '線Ｘ–Ｙ', xs: T3.km, ys: T3.prof, yMin: -10000, yMax: 3000, yStep: 2000, width: 640, height: 250, left: 'Ｘ（西）', right: 'Ｙ（東）',
  xTicks: [0, 50, 100, 150, 200, 250, 300, 350, 400, 450], note: '（km）', marks: [{ i: T3.V.i, label: 'E' }],
});
const q3profI = prof({
  title: '線Ｖ–Ｗ', xs: I3.km, ys: I3.prof, yMin: -10000, yMax: 3000, yStep: 2000, width: 640, height: 250, left: 'Ｖ（西）', right: 'Ｗ（東）',
  xTicks: [0, 50, 100, 150, 200, 250, 300], note: '（km）', marks: [{ i: I3.V.i, label: 'F' }],
});

// ---------- 問4 ----------
const Q4 = D.q4;

// ---------- 問5 ----------
const Q5 = D.q5;
function hypso() {
  const width = 600, height = 380, L = 60, R = 70, T = 24, B = 54;
  const w = width - L - R, h = height - T - B, yMax = 5000;
  const x = (p) => L + (p / 100) * w, y = (v) => T + h - (Math.max(0, Math.min(yMax, v)) / yMax) * h;
  let o = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}"><rect width="${width}" height="${height}" fill="#fff"/>`;
  for (let v = 0; v <= yMax; v += 500) {
    o += `<line x1="${L}" y1="${y(v)}" x2="${L + w}" y2="${y(v)}" stroke="${v ? '#ccc' : '#000'}" stroke-width="0.6"/><text x="${L - 6}" y="${y(v) + 4}" font-size="11" text-anchor="end" ${FONT}>${v}</text>`;
  }
  for (let p = 0; p <= 100; p += 10) {
    o += `<line x1="${x(p)}" y1="${T}" x2="${x(p)}" y2="${T + h}" stroke="#e2e2e2" stroke-width="0.6"/><text x="${x(p)}" y="${T + h + 16}" font-size="11" text-anchor="middle" ${FONT}>${p}</text>`;
  }
  o += `<rect x="${L}" y="${T}" width="${w}" height="${h}" fill="none" stroke="#000"/>`;
  o += `<text x="${L - 6}" y="${T - 8}" font-size="11" text-anchor="end" ${FONT}>標高(m)</text>`;
  o += `<text x="${L + w / 2}" y="${T + h + 38}" font-size="12" text-anchor="middle" ${FONT}>その標高以上の土地が全体の面積に占める割合（%）</text>`;
  // ア=北アメリカ, イ=南アメリカ, ウ=アフリカ
  const ser = [['ア', 'namerica', '', 2.4], ['イ', 'samerica', '7 4', 2.4], ['ウ', 'africa', '2 3', 2.4], ['日本', 'japan', '', 1.2]];
  for (const [name, k, dash, sw] of ser) {
    const d = Q5[k];
    const pts = d.pct.map((p, i) => `${x(p)},${y(d.curve[i])}`).join(' ');
    o += `<polyline points="${pts}" fill="none" stroke="${name === '日本' ? '#666' : '#000'}" stroke-width="${sw}" stroke-dasharray="${dash}"/>`;
  }
  // ラベル（曲線の位置に合わせて置く）
  const at = (k, p) => y(Q5[k].curve[Q5[k].pct.indexOf(p)]);
  o += `<text x="${x(13) + 4}" y="${at('namerica', 13) - 8}" font-size="15" ${FONT} font-weight="bold">ア</text>`;
  o += `<text x="${x(5) + 8}" y="${at('samerica', 5) - 6}" font-size="15" ${FONT} font-weight="bold">イ</text>`;
  o += `<text x="${x(40) + 4}" y="${at('africa', 40) - 10}" font-size="15" ${FONT} font-weight="bold">ウ</text>`;
  o += `<text x="${x(10) - 4}" y="${at('japan', 10) + 20}" font-size="13" ${FONT} fill="#444">日本</text>`;
  // 凡例
  const lg = [['ア', '', 2.4, '#000'], ['イ', '7 4', 2.4, '#000'], ['ウ', '2 3', 2.4, '#000'], ['日本', '', 1.2, '#666']];
  lg.forEach(([n, dash, sw, c], i) => {
    const ly = T + 14 + i * 20;
    o += `<line x1="${L + w + 8}" y1="${ly}" x2="${L + w + 36}" y2="${ly}" stroke="${c}" stroke-width="${sw}" stroke-dasharray="${dash}"/><text x="${L + w + 40}" y="${ly + 4}" font-size="12" ${FONT}>${n}</text>`;
  });
  return o + '</svg>';
}

// ---------- 問6 ----------
const Q6 = D.q6;
const q6xs = Q6.prof.map((_, i, a) => (i / (a.length - 1)) * Q6.km);
const q6prof = prof({ xs: q6xs, ys: Q6.prof, yMax: 1200, yStep: 200, width: 640, height: 230, left: 'X', right: 'Y', xTicks: [0, 10, 20, 30, 40], note: '（km）' });

const P = `
<h1>第3問　世界の大地形と火山・地震（配点 21）</h1>
<p class="meta">解答番号 9 〜 14 ／ 目標 12分 ／ 通し演習10</p>
<p class="lead">世界の大地形と火山・地震に関する次の問い（問1〜6）に答えよ。</p>

<section>
<p><span class="q">問1</span>　次の図1中の線Ａ〜Ｄは、いずれも東西方向に約700kmの区間を示している。また、後の図2中の①〜④は、線Ａ〜Ｄのいずれかに沿った地形の断面図である。線Ｂに該当するものを、図2中の①〜④のうちから一つ選べ。${mark(9)}</p>
<p class="figtitle">図1</p>${q1map}
<p class="figtitle">図2</p>
<div class="row">${q1profs}</div>
<p class="src">断面図は左端が西、右端が東。海面下は0mとして表示し、高さを強調して表現している。<br>AWS Terrain Tiles の標高データにより作成。</p>
</section>

<section>
<p><span class="q">問2</span>　次の図3中のア〜ウは、後の図4中の地点Ｐ〜Ｒのいずれかを中心とする範囲について、陰影をつけて地形の起伏を表現したものである。また、表1は、ア〜ウのそれぞれの範囲内における最も低い地点と最も高い地点の標高を示したものである。Ｐ〜Ｒとア〜ウとの正しい組合せを、後の①〜⑥のうちから一つ選べ。${mark(10)}</p>
<p class="figtitle">図3</p>${q2img}
<p class="src">範囲はいずれも約60km四方で、上が北。陰影の強調の度合いは範囲ごとに異なる。<br>AWS Terrain Tiles の標高データにより作成。</p>
<p class="figtitle">表1</p>
${tbl(['', '最も低い地点（m）', '最も高い地点（m）'], q2panels.map(([t, k]) => [t, r10(Q2[k].min), r10(Q2[k].max)]))}
<p class="figtitle">図4</p>${q2map}
${choices(['Ｐ', 'Ｑ', 'Ｒ'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問3</span>　次の図5中の線Ｘ–Ｙと線Ｖ–Ｗは、いずれも日本列島の東側の海溝を横切る東西方向の線であり、図6は、それぞれの線に沿った地形の断面図である。図5と図6中のＥとＦは、それぞれの線の上にある火山の山頂の位置を示している。図5・図6に関して、ユイさんとソウさんが話している。会話文中の空欄Ａ・Ｂに当てはまる語句の組合せとして最も適当なものを、後の①〜④のうちから一つ選べ。${mark(11)}</p>
<p class="figtitle">図5</p>${q3map}
<p class="figtitle">図6</p>${q3profT}${q3profI}
<p class="src">海面下も含めて示した。横軸（距離）の縮尺は2つの断面図で異なる。縦軸の縮尺は同じで、高さを強調して表現している。<br>AWS Terrain Tiles の標高データにより作成。</p>
<div class="memo">
<b>ユイ</b>：図6をみると、どちらの断面でも、東側に深い海溝があって、火山は海溝からかなり離れたところにあるね。<br>
<b>ソウ</b>：海溝から沈み込んだ海洋プレートが、深さ100km程度に達した付近の上方でマグマが発生しやすいからだよ。2つの断面でこのしくみが同じだとすると、海溝の最も深いところから火山までの水平距離を比べれば、海洋プレートが沈み込む角度の違いを推定できるね。<br>
<b>ユイ</b>：図6から読み取ると、その水平距離は（　Ａ　）。そうすると、海洋プレートがより急な角度で沈み込んでいるのは、（　Ｂ　）の付近だと考えられるね。
</div>
${two2('Ａ', ['線Ｘ–Ｙの方が短い', '線Ｖ–Ｗの方が短い'], 'Ｂ', ['線Ｖ–Ｗ', '線Ｘ–Ｙ'])}
</section>

<section>
<p><span class="q">問4</span>　ハワイ諸島の火山島は、位置がほとんど変わらないホットスポットの上でつくられ、島をのせたプレートの移動とともにホットスポットから離れて、火山の活動を終えていったと考えられている。次の図7はハワイ諸島の主な島々を示したものであり、図7中の▲Ｊ〜Ｌは火山の位置を示している。また、表2は、ＫとＬの火山の活動の時期を示したものである。図7と表2に関して述べた後の文章中の空欄Ａ・Ｂに当てはまる語句の組合せとして最も適当なものを、後の①〜④のうちから一つ選べ。${mark(12)}</p>
<p class="figtitle">図7</p><img src="${png('q4_map.png')}" width="640" alt="図7" style="display:block;margin:8px auto;max-width:100%">
<p class="src">陸地は陰影で起伏を表現し、海は深いほど濃く示している。AWS Terrain Tiles の標高データにより作成。</p>
<p class="figtitle">表2</p>
${tbl(['', 'Ｋ', 'Ｌ'], [['火山の活動の時期', '現在も噴火が続いている', '火山の本体は560万〜500万年前に形成']])}
<p class="src">Ｋはホットスポットのほぼ真上にある。Ｌの年代は、火山の本体（楯状火山）をつくった溶岩の年代で、アメリカ地質調査所（USGS）の資料による。Ｌの島には、これより新しい時期の小規模な噴火による溶岩もある。</p>
<div class="memo">ＫとＬの間の距離と、表2の年代から、島をのせたプレートが移動する速さを見積もると、およそ（　Ａ　）となる。また、プレートがほぼ同じ速さと向きで移動してきたとすると、Ｊの火山の本体がつくられたのは、およそ（　Ｂ　）と推定される。</div>
${two2('Ａ', ['年に7cm', '年に10cm'], 'Ｂ', ['150万年前', '400万年前'])}
</section>

<section>
<p><span class="q">問5</span>　次の図8は、アフリカ、南アメリカ、北アメリカと日本について、標高の高い土地から順に面積を積み上げたときの、面積の累積の割合と標高との関係を示したものである。たとえば、横軸が20%のときの縦軸の値は、その地域の面積の20%がその標高以上の土地であることを示している。図8中のア〜ウはアフリカ、南アメリカ、北アメリカのいずれかである。ア〜ウと地域名との正しい組合せを、後の①〜⑥のうちから一つ選べ。${mark(13)}</p>
<p class="figtitle">図8</p>${hypso()}
<p class="src">アフリカと南アメリカは、それぞれの大陸に位置する国々の領土（周辺の島を含む）を合わせたもの。北アメリカは、カナダ、アメリカ合衆国（ハワイ州を除く）、メキシコと中央アメリカの7か国の領土を合わせたもの（グリーンランドとカリブ海の島国を含まない）。日本は国土全体。<br>曲線は横軸0.5%から示した（各地域で最も高い0.5%の土地は省略した）。AWS Terrain Tiles の標高データにより作成。</p>
${choices(['アフリカ', '南アメリカ', '北アメリカ'], perm3('ア', 'イ', 'ウ'))}
</section>

<section>
<p><span class="q">問6</span>　次の図9は、九州のある火山とその周辺について、陰影をつけて地形の起伏を表現したものであり、図10は、図9中の線Ｘ–Ｙに沿った地形の断面図である。図9・図10に関して述べた後の文章中の下線部①〜④のうちから、<b>適当でないもの</b>を一つ選べ。${mark(14)}</p>
<p class="figtitle">図9</p><img src="${png('q6_aso.png')}" width="640" alt="図9" style="display:block;margin:8px auto;max-width:100%">
<p class="src">地理院タイル（陰影起伏図）により作成。</p>
<p class="figtitle">図10</p>${q6prof}
<p class="src">高さを強調して表現している。地理院タイル（標高）により作成。</p>
<div class="memo">図9の中央には、①<u>周囲を急な崖に囲まれた、南北の長さが20kmを超える大きな凹地</u>がみられる。このような凹地はカルデラとよばれ、②<u>大規模な噴火で地下のマグマが大量に噴き出したあとに、地表が陥没して形成された</u>と考えられている。図10をみると、③<u>カルデラの底は、Ｘ付近と比べると300m以上高いが、Ｙ付近と比べると100m以上低い</u>。また、④<u>外輪山の外側の斜面は内側の斜面よりも緩やかで、巨大な噴火の際に流れ下った火砕流の堆積物がつくる台地が広がっている</u>。</div>
</section>
<p class="src" style="margin-top:32px">標高：AWS Terrain Tiles（terrarium。SRTM・GMTED・ETOPO1などを合成）、地理院タイル（陰影起伏図・標高）。2026年11月取得。地図：Natural Earth（world-atlas）。</p>`;

const html = `<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>通し演習10 第3問 大地形と火山</title>
${style}
<style>u{text-decoration:none;border-bottom:1.5px solid #000}.row figure{display:inline-block}</style>
</head><body><main>${P}</main></body></html>`;
writeFileSync(outDir + 'index.html', html);
console.log('wrote', (html.length / 1024).toFixed(0), 'KB');
