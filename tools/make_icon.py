# -*- coding: utf-8 -*-
"""視読録リスト（蔵書つき）のアプリアイコンを作る。

本棚に本が並び、その1冊が「再生マークの入った映像」になっている絵。
  本棚＝蔵書、本＝読む、再生マーク＝見る（視）、背の帯＝記録
を1枚で表す。512x512 の座標で図形を定義し、同じ数値から
  - icon.svg（ファビコン・ホーム画面）
  - apple-touch-icon.png / icon-192.png / icon-512.png
  - icon-maskable-512.png（Android の丸型切り抜き用に内容を小さめに配置）
を書き出す。

    py -3 tools/make_icon.py
"""
import os

from PIL import Image, ImageDraw

S = 512                      # 基準の座標系
SS = 4                       # 縁をなめらかにするための拡大率
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---- 配色 ----
G1 = (0x40, 0x5c, 0xd6)      # 左上（視読録リストの青）
G2 = (0x2f, 0x5a, 0xa8)
G3 = (0x1f, 0x6b, 0x5a)      # 右下（マイ本棚の緑）
SHELF = (0xff, 0xf3, 0xdc)
SHELF_EDGE = (0xe6, 0xd3, 0xae)

TILE_R = 114
BOTTOM = 372                 # 本が立つ棚の上面
# 棚板
SHELF_BOX = (84, BOTTOM, 428, BOTTOM + 26)
SHELF_R = 9
# 本：(左, 上, 右, 色, 帯の色)
BOOKS = [
    (104, 168, 158, (0xff, 0xcf, 0x5c), (0xe8, 0xa8, 0x2c)),
    (166, 128, 212, (0xff, 0x8a, 0x66), (0xe0, 0x63, 0x44)),
    (332, 148, 378, (0x7f, 0xd8, 0xbe), (0x4c, 0xb0, 0x93)),
    (386, 196, 414, (0xf4, 0xf1, 0xff), (0xc9, 0xc3, 0xee)),
]
BOOK_R = 9
BAND_H = 12                  # 背の帯の太さ
# 映像の1冊（白い板に再生マーク）
VIDEO = (220, 188, 324)      # 左, 上, 右
VIDEO_R = 14
PLAY = (0x40, 0x5c, 0xd6)
PLAY_C = (274, 282)
PLAY_W, PLAY_H = 46, 54
PLAY_ROUND = 14


def bands(left, top, right):
    """背の上と下に1本ずつ帯（題名・巻数の帯のイメージ）"""
    h = BOTTOM - top
    y1 = top + round(h * 0.16)
    y2 = BOTTOM - round(h * 0.2)
    return [(left, y1, right, y1 + BAND_H), (left, y2, right, y2 + BAND_H)]


def play_points(cx, cy, w, h):
    return [(cx - w * 0.42, cy - h / 2.0), (cx + w * 0.58, cy), (cx - w * 0.42, cy + h / 2.0)]


def tile_gradient(size):
    img = Image.new("RGB", (size, size))
    px = img.load()
    for y in range(size):
        for x in range(size):
            t = (x + y) / (2.0 * size - 2)
            if t < 0.5:
                u, a, b = t / 0.5, G1, G2
            else:
                u, a, b = (t - 0.5) / 0.5, G2, G3
            px[x, y] = tuple(int(a[i] + (b[i] - a[i]) * u) for i in range(3))
    return img


def render(px_size, content_scale=1.0, rounded=True, parts=None):
    n = px_size * SS
    k = n / float(S)
    base = tile_gradient(n).convert("RGBA")
    if rounded:
        mask = Image.new("L", (n, n), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, n - 1, n - 1], radius=TILE_R * k, fill=255)
        tile = Image.new("RGBA", (n, n), (0, 0, 0, 0))
        tile.paste(base, (0, 0), mask)
    else:
        tile = base
    layer = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cs, ctr = content_scale, S / 2.0

    def T(x, y):
        return ((ctr + (x - ctr) * cs) * k, (ctr + (y - ctr) * cs) * k)

    def rect(box, radius, fill):
        p0, p1 = T(box[0], box[1]), T(box[2], box[3])
        d.rounded_rectangle([p0[0], p0[1], p1[0], p1[1]], radius=radius * cs * k, fill=fill)

    # 本の影（棚の上にうっすら）
    for (l, t, r, c, bc) in BOOKS:
        rect((l + 5, t + 6, r + 5, BOTTOM), BOOK_R, (10, 20, 50, 60))
    rect((VIDEO[0] + 5, VIDEO[1] + 6, VIDEO[2] + 5, BOTTOM), VIDEO_R, (10, 20, 50, 60))
    # 本
    for (l, t, r, c, bc) in BOOKS:
        rect((l, t, r, BOTTOM + 4), BOOK_R, c + (255,))
        for b in bands(l, t, r):
            p0, p1 = T(b[0], b[1]), T(b[2], b[3])
            d.rectangle([p0[0], p0[1], p1[0], p1[1]], fill=bc + (255,))
    # 映像の1冊
    rect((VIDEO[0], VIDEO[1], VIDEO[2], BOTTOM + 4), VIDEO_R, (255, 255, 255, 255))
    tri = [T(x, y) for (x, y) in play_points(PLAY_C[0], PLAY_C[1], PLAY_W, PLAY_H)]
    lw = max(1, int(PLAY_ROUND * cs * k))
    d.polygon(tri, fill=PLAY + (255,))
    for i in range(3):
        d.line([tri[i], tri[(i + 1) % 3]], fill=PLAY + (255,), width=lw)
    for (x, y) in tri:
        r = lw / 2.0
        d.ellipse([x - r, y - r, x + r, y + r], fill=PLAY + (255,))
    # 棚板（本の下端を隠して、棚に立っているように見せる）
    rect(SHELF_BOX, SHELF_R, SHELF + (255,))
    p0, p1 = T(SHELF_BOX[0] + 6, SHELF_BOX[3] - 6), T(SHELF_BOX[2] - 6, SHELF_BOX[3] - 3)
    d.rectangle([p0[0], p0[1], p1[0], p1[1]], fill=SHELF_EDGE + (255,))

    if parts == "fg":
        img = layer
    elif parts == "bg":
        img = tile
    else:
        img = Image.alpha_composite(tile, layer)
    return img.resize((px_size, px_size), Image.LANCZOS)


def fmt(v):
    return ("%.2f" % v).rstrip("0").rstrip(".")


def hexc(c):
    return "#%02x%02x%02x" % c[:3]


def write_svg(path):
    out = []
    for (l, t, r, c, bc) in BOOKS:
        out.append(f'    <rect x="{l + 5}" y="{t + 6}" width="{r - l}" height="{BOTTOM - t - 6}" rx="{BOOK_R}" fill="#0a1432" opacity=".24"/>')
    out.append(f'    <rect x="{VIDEO[0] + 5}" y="{VIDEO[1] + 6}" width="{VIDEO[2] - VIDEO[0]}" height="{BOTTOM - VIDEO[1] - 6}" rx="{VIDEO_R}" fill="#0a1432" opacity=".24"/>')
    for (l, t, r, c, bc) in BOOKS:
        out.append(f'    <rect x="{l}" y="{t}" width="{r - l}" height="{BOTTOM + 4 - t}" rx="{BOOK_R}" fill="{hexc(c)}"/>')
        for b in bands(l, t, r):
            out.append(f'    <rect x="{b[0]}" y="{b[1]}" width="{b[2] - b[0]}" height="{b[3] - b[1]}" fill="{hexc(bc)}"/>')
    out.append(f'    <rect x="{VIDEO[0]}" y="{VIDEO[1]}" width="{VIDEO[2] - VIDEO[0]}" height="{BOTTOM + 4 - VIDEO[1]}" rx="{VIDEO_R}" fill="#ffffff"/>')
    tri = " ".join("%s,%s" % (fmt(x), fmt(y)) for x, y in play_points(PLAY_C[0], PLAY_C[1], PLAY_W, PLAY_H))
    out.append(f'    <polygon points="{tri}" fill="{hexc(PLAY)}" stroke="{hexc(PLAY)}" stroke-width="{PLAY_ROUND}" stroke-linejoin="round"/>')
    sb = SHELF_BOX
    out.append(f'    <rect x="{sb[0]}" y="{sb[1]}" width="{sb[2] - sb[0]}" height="{sb[3] - sb[1]}" rx="{SHELF_R}" fill="{hexc(SHELF)}"/>')
    out.append(f'    <rect x="{sb[0] + 6}" y="{sb[3] - 6}" width="{sb[2] - sb[0] - 12}" height="3" fill="{hexc(SHELF_EDGE)}"/>')
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" role="img" aria-label="視読録リスト">
  <defs>
    <linearGradient id="tile" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="512" y2="512">
      <stop offset="0" stop-color="{hexc(G1)}"/>
      <stop offset=".5" stop-color="{hexc(G2)}"/>
      <stop offset="1" stop-color="{hexc(G3)}"/>
    </linearGradient>
    <clipPath id="tileClip"><rect width="512" height="512" rx="{TILE_R}"/></clipPath>
  </defs>
  <g clip-path="url(#tileClip)">
    <rect width="512" height="512" fill="url(#tile)"/>
{chr(10).join(out)}
  </g>
</svg>
'''
    with open(path, "w", encoding="utf-8") as f:
        f.write(svg)


def main():
    write_svg(os.path.join(OUT, "icon.svg"))
    for name, size, cs, rounded in [
        ("apple-touch-icon.png", 180, 1.0, True),
        ("icon-192.png", 192, 1.0, True),
        ("icon-512.png", 512, 1.0, True),
        ("icon-maskable-512.png", 512, 0.72, False),   # 端末が好きな形に切り抜くので全面を塗る
    ]:
        img = render(size, content_scale=cs, rounded=rounded)
        img.save(os.path.join(OUT, name), optimize=True)
        print("OK", name, img.size)
    print("OK icon.svg")


if __name__ == "__main__":
    main()
