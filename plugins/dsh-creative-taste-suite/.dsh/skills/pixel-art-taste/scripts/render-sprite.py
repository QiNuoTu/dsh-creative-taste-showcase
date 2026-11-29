#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
黄金精灵渲染器 —— 逐像素自绘示范。

源是字符网格（每个字符一个像素），通过 set_px / rect / stepped_line /
bayer_dither 四个原语摆出来；只在 1:1 网格上创作，放大仅 nearest 整数倍。

产出：
  assets/golden-sprite.json          字符网格快照（可读的源）
  assets/golden-sprite.png           1:1 索引 PNG（color type 3 + tRNS）
  assets/golden-sprite.preview.png   8× nearest 预览 + 色板条 + 要点

依赖：Pillow（沙盒已预装）。运行：python3 scripts/render-sprite.py
"""
import json
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
os.makedirs(ASSETS, exist_ok=True)

W = H = 32

# ── 色板：唯一真源。绘制代码只引用 key，禁止内联 HEX ──────────────────
PALETTE = {
    ".": None,            # 透明
    "K": "#2B2118",       # ink · 深棕描边（带色相，不是黑）
    "D": "#4F6B4A",       # 绿 · 暗面（偏冷、更饱和）
    "G": "#7A9A6B",       # 绿 · 本色（来自 ART_BIBLE.md）
    "L": "#A8C08A",       # 绿 · 亮面（偏暖、偏黄）
    "W": "#8B6B4A",       # 木 · 本色（来自 ART_BIBLE.md）
    "P": "#C49A6B",       # 木 · 亮面
    "Y": "#E8C15A",       # 强调 · 玉米黄（面积 ≤10%）
    "C": "#BFD3D9",       # 冷光 · 雨后湿光 / 纸张
}
KEYS = [k for k in PALETTE if k != "."]

# Bayer 2×2 有序抖动矩阵
BAYER_2x2 = ((0, 2), (3, 1))

grid = [["." for _ in range(W)] for _ in range(H)]


# ── 绘制原语 ─────────────────────────────────────────────────────────
def px(x, y, key):
    """摆一个像素。越界静默忽略，坐标必须是整数。"""
    assert isinstance(x, int) and isinstance(y, int), "像素坐标必须是整数"
    assert key in PALETTE, f"未知色板 key: {key}"
    if 0 <= x < W and 0 <= y < H:
        grid[y][x] = key


def rect(x0, y0, x1, y1, key):
    """闭区间矩形。"""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(x, y, key)


def stepped_line(x0, y0, x1, y1, run, key):
    """干净斜线：每 run 列升/降 1 行，台阶等长，禁止忽 1 忽 3。"""
    dx = 1 if x1 >= x0 else -1
    dy_sign = 1 if y1 >= y0 else -1
    x, y = x0, y0
    n = 0
    while True:
        px(x, y, key)
        if x == x1:
            break
        x += dx
        n += 1
        if n % run == 0:
            y += dy_sign
        #  Safety: 不让 y 越过终点
        if (dy_sign > 0 and y > y1) or (dy_sign < 0 and y < y1):
            y = y1


def roof_top(x):
    """人字屋顶的顶边 y：2:1 阶梯，屋脊在 x=16, y=7。"""
    if x <= 16:
        return 13 - (x - 4) // 2
    return 7 + (x - 16) // 2


def bayer_row(y, x0, x1, t, key_a, key_b):
    """有序抖动过渡带：t 为亮阶占比，阈值来自 Bayer 2×2。"""
    for x in range(x0, x1 + 1):
        threshold = (BAYER_2x2[y % 2][x % 2] + 0.5) / 4.0
        px(x, y, key_a if t > threshold else key_b)


# ── 构图：雾邮局 · 屋檐下的信箱（32×32，1:1）────────────────────────
# 安全边距：y 0-3 与四边留空，主体占画布约 80%

# ① 屋顶：左坡亮面 / 右坡暗面，主光固定左上；下沿收在 y=14 平檐
for x in range(4, 29):
    top = roof_top(x)
    for y in range(top, 15):
        if x <= 15:
            px(x, y, "L" if y == top else "G")
        elif x >= 17:
            px(x, y, "G" if y == top else "D")
        else:  # 屋脊
            px(x, y, "C" if y == top else "G")

stepped_line(4, 13, 16, 7, run=2, key="L")   # 左坡顶线（2:1 节奏）
stepped_line(16, 7, 28, 13, run=2, key="G")  # 右坡顶线
# 屋脊冷光：3px 短横线，避免 1px 碎点，且每格都有下方邻居
rect(15, 7, 17, 7, "C")

# ② 选择性描边：只压屋檐底边（暗面 + 对比不足处），不全周包死
rect(4, 14, 28, 14, "K")

# ③ 箱体：木本色 + 左侧亮面 2 列 + 右/底 1px 描边
rect(9, 15, 23, 26, "W")
rect(9, 15, 10, 26, "P")     # 主光左上 → 亮面
rect(23, 15, 23, 26, "K")    # 右暗面描边
rect(9, 26, 23, 26, "K")     # 底边描边

# ④ 露出的信 + 2×2 邮票（簇 ≥2×2，强调色面积 4/1024）
rect(14, 15, 18, 17, "C")
rect(17, 15, 18, 16, "Y")

# ⑤ 投信口：黑缝 + 上沿亮边（内部细节优先用 ramp 阶差，不再加描边线）
rect(12, 17, 20, 17, "P")
rect(12, 18, 20, 18, "K")

# ⑥ 草坡：上沿亮 / 纯本色 / 2px 有序抖动过渡带 / 收敛到纯暗面
#    箱体底边直接坐在草坡上，不留悬空段；两端纯 G / 纯 D，中间才混合
rect(2, 27, 29, 27, "L")
rect(2, 28, 29, 28, "G")
bayer_row(29, 2, 29, t=0.85, key_a="G", key_b="D")  # 稀疏 D 点
bayer_row(30, 2, 29, t=0.45, key_a="G", key_b="D")  # 半混合，密度递增
rect(2, 31, 29, 31, "D")

# ── 快照：字符网格（可读的源）────────────────────────────────────────
rows = ["".join(row) for row in grid]
assert all(len(r) == W for r in rows) and len(rows) == H
with open(os.path.join(ASSETS, "golden-sprite.json"), "w", encoding="utf-8") as f:
    json.dump({"width": W, "height": H, "palette": PALETTE,
               "stepRatio": "2:1", "dither": "Bayer 2x2",
               "rows": rows}, f, ensure_ascii=False, indent=2)

# ── 渲染 1:1 索引 PNG（color type 3 + tRNS，无半透明）─────────────────
def rgb(hex_str):
    s = hex_str.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))

lut = {".": 0}
for i, k in enumerate(KEYS, start=1):
    lut[k] = i

img = Image.new("P", (W, H), 0)
pal = [0, 0, 0] * 256
for k, idx in lut.items():
    if k != ".":
        pal[idx * 3:idx * 3 + 3] = list(rgb(PALETTE[k]))
img.putpalette(pal)
img.info["transparency"] = 0  # 索引 0 = 透明；convert("RGBA") 也依赖这个标记
for y in range(H):
    for x in range(W):
        img.putpixel((x, y), lut[rows[y][x]])
png_path = os.path.join(ASSETS, "golden-sprite.png")
img.save(png_path, format="PNG", transparency=0, optimize=True)

# ── 预览：8× nearest + 1:1 对照 + 色板条 ─────────────────────────────
BG = "#F7F3E8"
INK = "#2B2118"
WOOD = "#8B6B4A"
SUN = "#E8C15A"
try:
    fp = "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc"
    f_title = ImageFont.truetype(fp, 25)
    f_sub = ImageFont.truetype(fp, 15)
    f_note = ImageFont.truetype(fp, 13)
except Exception:
    f_title = f_sub = f_note = ImageFont.load_default()

CW, CH = 780, 470
canvas = Image.new("RGB", (CW, CH), BG)
d = ImageDraw.Draw(canvas)
d.rectangle([0, 0, CW, 72], fill=INK)
d.text((28, 18), "雾邮局 · 黄金精灵 golden-sprite.png", fill=BG, font=f_title)
d.text((28, 50), "32×32 · 8 色索引 · 2:1 阶梯 · Bayer 2×2 · 选择性描边", fill=SUN, font=f_sub)

def paste_nearest(im_rgba, xy, scale=1):
    big = im_rgba.resize((im_rgba.width * scale, im_rgba.height * scale), Image.NEAREST)
    canvas.paste(big, xy, big)

rgba = img.convert("RGBA")
# 8× 放大
d.text((36, 92), "8× nearest", fill=INK, font=f_sub)
d.rectangle([34, 118, 34 + 258, 118 + 258], outline=WOOD, width=1)
paste_nearest(rgba, (35, 119), 8)

# 1:1 对照
d.text((318, 92), "1:1 唯一真源", fill=INK, font=f_sub)
d.rectangle([318, 118, 318 + 98, 118 + 98], outline=WOOD, width=1)
d.rectangle([319, 119, 319 + 96, 119 + 96], fill="#EDE6D6")
canvas.paste(rgba, (351, 151), rgba)
for i, t in enumerate(["放大图会骗人", "只在 1:1 拍板", "剪影仍可辨", "主光左上"]):
    d.text((320, 228 + i * 20), t, fill=WOOD, font=f_note)

# 色板条
d.text((450, 92), "色板 · 8 色", fill=INK, font=f_sub)
for i, k in enumerate(KEYS):
    bx = 450 + (i % 2) * 160
    by = 118 + (i // 2) * 38
    col = rgb(PALETTE[k])
    d.rectangle([bx, by, bx + 34, by + 28], fill=col, outline=INK, width=1)
    d.text((bx + 42, by + 2), f"{k}  {PALETTE[k]}", fill=INK, font=f_note)

d.line([(34, 392), (CW - 34, 392)], fill=WOOD, width=1)
notes = [
    "① 屋顶 2:1 阶梯等长；屋脊 3px 冷光，不留 1px 碎点",
    "② 明暗靠换色相：G→L 偏暖、G→D 偏冷，不是加黑加白",
    "③ 草坡 y=30 用 Bayer 2×2 有序抖动，两端收敛到纯 G / 纯 D",
    "④ 描边只压屋檐底边与箱体右/底；alpha 仅 0 / 255，无半透明边",
]
for i, t in enumerate(notes):
    d.text((36, 402 + i * 17), t, fill=INK, font=f_note)

preview = os.path.join(ASSETS, "golden-sprite.preview.png")
canvas.save(preview)

# 控制台摘要
used = {k for r in rows for k in r if k != "."}
print(f"PNG      : {png_path}  ({W}x{H}, 索引色 {len(used)} 色)")
print(f"网格快照 : {os.path.join(ASSETS, 'golden-sprite.json')}")
print(f"预览     : {preview}")
print(f"色板使用 : {' '.join(sorted(used))}  ({len(used)}/8)")
