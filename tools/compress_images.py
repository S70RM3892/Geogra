"""HTMLに埋め込んだPNG画像を画質を落とさずに小さくし（可逆WebP）、SVGの長いパスの点を見た目が変わらない範囲で間引く。

使い方: python3 tools/compress_images.py <html> [<html> ...]
小さくならない画像はそのまま残す。assemble_mock.py からも呼ばれる。
"""
import base64
import io
import re
import sys

from PIL import Image

PAT = re.compile(r'data:image/png;base64,([A-Za-z0-9+/=]+)')


def _webp(m):
    raw = base64.b64decode(m.group(1))
    if len(raw) < 30_000:
        return m.group(0)
    im = Image.open(io.BytesIO(raw))
    im.load()
    buf = io.BytesIO()
    im.save(buf, 'WEBP', lossless=True, method=6, quality=100)
    out = buf.getvalue()
    if len(out) >= len(raw) * 0.95:
        return m.group(0)
    return 'data:image/webp;base64,' + base64.b64encode(out).decode()


def compress_text(s):
    return PAT.sub(_webp, s)


# ---- SVGのパスの間引き（M/L/Zだけのパスで、直前に残した点から tol px 未満の点を落とす）----
DPAT = re.compile(r'(\sd=")([MLZmlz0-9.,\s-]{4000,})(")')


def _thin(m, tol=0.5):
    """各リングで、直前に残した点から tol px 未満の点を落とす。点が4つ未満になる小さなリング（小島など）は間引かない。"""
    d = m.group(2)
    if re.search(r'[mlz]', d):
        return m.group(0)
    t2 = tol * tol
    out = []
    for ring in re.findall(r'M[^M]*', d):
        closed = ring.rstrip().endswith('Z')
        nums = [round(float(v), 1) for v in re.findall(r'-?\d+(?:\.\d+)?', ring)]
        pts = list(zip(nums[0::2], nums[1::2]))
        if not pts:
            continue
        kept = [pts[0]]
        for q in pts[1:-1]:
            if (q[0] - kept[-1][0]) ** 2 + (q[1] - kept[-1][1]) ** 2 >= t2:
                kept.append(q)
        if len(pts) > 1:
            kept.append(pts[-1])
        if len(kept) < 4 <= len(pts):
            kept = pts
        out.append('M' + 'L'.join(f'{x:g},{y:g}' for x, y in kept) + ('Z' if closed else ''))
    return m.group(1) + ''.join(out) + m.group(3)


def thin_paths(s):
    return DPAT.sub(_thin, s)


if __name__ == '__main__':
    for f in sys.argv[1:]:
        s = open(f, encoding='utf-8').read()
        t = compress_text(thin_paths(s))
        open(f, 'w', encoding='utf-8').write(t)
        print(f, len(s.encode()) // 1024, '->', len(t.encode()) // 1024, 'KB')
