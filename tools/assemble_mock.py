"""大問ごとのページ（practice/m<ID>_q<k>_*/）を1本の通し演習にまとめる。
使い方: python3 tools/assemble_mock.py 10
出力: practice/mock<ID>/index.html, key.json, kaisetsu.md
"""
import glob, json, os, re, sys

ROOT = os.path.join(os.path.dirname(__file__), '..')
mid = sys.argv[1]
parts = sorted(glob.glob(os.path.join(ROOT, 'practice', f'm{mid}_q*')), key=lambda p: int(re.search(r'_q(\d)', p).group(1)))
assert len(parts) == 6, f'大問が6つそろっていない: {parts}'
style = open(os.path.join(ROOT, 'tools', 'page_style.html'), encoding='utf-8').read()

bodies, extra_styles, keys, points, ns, kai = [], [], [], [], [], []
for p in parts:
    html = open(os.path.join(p, 'index.html'), encoding='utf-8').read()
    for st in re.findall(r'<style>(.*?)</style>', html, flags=re.S):
        if st.strip() and st not in extra_styles and st not in style:
            extra_styles.append(st)
    m = re.search(r'<main>(.*)</main>', html, flags=re.S)
    body = m.group(1) if m else re.search(r'<body>(.*)</body>', html, flags=re.S).group(1)
    # 図の内部ID（clipPath・pattern・marker など）が大問どうしで重ならないよう、大問ごとに接頭辞を付ける
    pre = f'd{len(bodies) + 1}-'
    for v in set(re.findall(r'\sid="([^"]+)"', body)):
        body = body.replace(f' id="{v}"', f' id="{pre}{v}"').replace(f'url(#{v})', f'url(#{pre}{v})').replace(f'href="#{v}"', f'href="#{pre}{v}"')
    body = re.sub(r'<h1>', '<h2 class="dai">', body, count=1)
    body = re.sub(r'</h1>', '</h2>', body, count=1)
    bodies.append(f'<div class="daimon">{body}</div>')
    k = json.load(open(os.path.join(p, 'key.json'), encoding='utf-8'))
    keys += k['keys']; points += k['points']; ns += k['n']
    md = open(os.path.join(p, 'kaisetsu.md'), encoding='utf-8').read()
    # 見出しを「## 問k　解答番号N　…」にそろえる（採点画面が問ごとに解説を差し込むため）
    md = re.sub(r'^## 問(\d+)\s*[（(](\d+)[）)]\s*', r'## 問\1　解答番号\2　', md, flags=re.M)
    kai.append(md)

assert len(keys) == 30, f'マーク数が30でない: {len(keys)}'
assert sum(points) == 100, f'配点の合計が100でない: {sum(points)}'
out = os.path.join(ROOT, 'practice', f'mock{mid}')
os.makedirs(out, exist_ok=True)
page = f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>通し演習{mid} 地理総合・地理探究</title>
{style}
<style>{''.join(extra_styles)}
u{{text-decoration:none;border-bottom:1.5px solid #000}}
h2.dai{{font-size:18px;border:2px solid #000;padding:4px 10px;display:inline-block;margin-top:48px}}
.cover{{border:2px solid #000;padding:16px;margin:16px 0}}
</style></head><body><main>
<h1>通し演習{mid}　地理総合，地理探究</h1>
<div class="cover"><p><b>試験時間 60分　／　100点満点　／　解答番号 1 〜 30</b></p>
<p>大問6題（第1問13点・第2問12点・第3問21点・第4問17点・第5問20点・第6問17点）。最初から最後まで通して解くこと。</p></div>
{''.join(bodies)}
</main></body></html>'''
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compress_images import compress_text, thin_paths  # noqa: E402
page = compress_text(thin_paths(page))
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(page)
json.dump({'keys': keys, 'points': points, 'n': ns}, open(os.path.join(out, 'key.json'), 'w', encoding='utf-8'), ensure_ascii=False)
open(os.path.join(out, 'kaisetsu.md'), 'w', encoding='utf-8').write(f'# 通し演習{mid} 解答・解説\n\n' + '\n\n'.join(kai))
print('assembled', out, len(page) // 1024, 'KB')
