#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
参数化像素画帧动画渲染器 / Parametric pixel frame-animation renderer

设计原则（见 references/aesthetics.md 与 references/coherence.md）：
  * 单一 1px 网格，所有坐标整数，放大一律 NEAREST，禁止抗锯齿 / 模糊；
  * 有限调色板（本例 21 色），整段动画共用一张固定调色板，颜色不随帧漂移；
  * 角色由「部件矩形」参数化生成，运动用连续周期函数驱动，保证循环首尾闭合；
  * 轮廓由「实体像素集合的四邻域 - 实体像素集合」自动求出，只描外缘，不脏内部。

用法：
  python render_frames.py --out examples --frames 8 --scale 8 --duration 110
输出：
  frames/frame_00.png ...   32x32 原始帧（P 模式，固定调色板）
  pixel_run.gif             循环 GIF
  pixel_run_sheet.png       4x2 精灵表 + 帧号
  manifest.json             帧参数（相位 / 抬升 / 摆幅），供连贯性检查使用
"""

import argparse
import json
import math
import os
from PIL import Image, ImageDraw, ImageFont

SIZE = 32

# ---------------------------------------------------------------- 离散关键帧表
# 像素动画不要用 round(sin) 逐帧量化：连续函数落在取整边界上时，某些帧会一步跨 2px、
# 某些帧原地不动，节奏立刻发飘。直接给 8 帧写死整数表，保证每步 ≤1px 且首尾闭合。
SWING = [0, 1, 2, 1, 0, -1, -2, -1]   # 四肢主摆动，7→0 与 0→1 同为 +1
BOB   = [0, -1, -1, 0, 0, -1, -1, 0]  # 每半周期一次腾空，着地/腾空各 2 帧
WAVE  = [0, 1, 1, 0, 0, -1, -1, -1]   # 披风基础波形，7→0 与 0→1 同为 +1

# ---------------------------------------------------------------- 固定调色板
# 顺序即索引；整段动画、所有产物共用这一张表，绝不逐帧自适应量化。
PALETTE = [
    (26, 24, 38),    # 0  背景
    (32, 30, 46),    # 1  地面线 / 星点
    (18, 14, 26),    # 2  影子
    (38, 28, 44),    # 3  轮廓 / 眼睛
    (244, 193, 150), # 4  皮肤
    (201, 138, 106), # 5  皮肤阴影
    (86, 54, 46),    # 6  头发
    (128, 82, 58),   # 7  头发高光
    (58, 124, 165),  # 8  上衣
    (36, 82, 118),   # 9  上衣阴影
    (100, 168, 200), # 10 上衣高光
    (52, 60, 84),    # 11 裤子
    (78, 88, 118),   # 12 裤子高光
    (116, 76, 46),   # 13 腰带
    (234, 196, 92),  # 14 带扣
    (198, 72, 70),   # 15 披风
    (140, 44, 56),   # 16 披风阴影
    (234, 112, 92),  # 17 披风高光
    (66, 48, 46),    # 18 靴子
    (102, 74, 60),   # 19 靴子高光
    (255, 255, 255), # 20 标注白
    (255, 96, 96),   # 21 差异图：新增
    (96, 160, 255),  # 22 差异图：消失
]
C = {name: idx for idx, name in enumerate([
    "bg", "bg_alt", "shadow", "outline", "skin", "skin_sh", "hair", "hair_hl",
    "tunic", "tunic_sh", "tunic_hl", "pants", "pants_hl", "belt", "buckle",
    "cape", "cape_sh", "cape_hl", "boot", "boot_hl", "white", "diff_add", "diff_del",
])}

FLAT = []
for rgb in PALETTE:
    FLAT.extend(rgb)
FLAT.extend([0, 0, 0] * (256 - len(PALETTE)))


def make_palette_image():
    p = Image.new("P", (1, 1))
    p.putpalette(FLAT)
    return p


def get_font(size):
    candidates = [
        "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size), True
    return ImageFont.load_default(), False


# ---------------------------------------------------------------- 部件系统
def add(parts, layer, x, y, w, h, color):
    """登记一个像素矩形部件；layer 小的先画、被后画的覆盖。"""
    parts.append((layer, int(x), int(y), int(w), int(h), color))


def limb(parts, layer, x0, y0, x1, y1, color, thickness=3, steps=5):
    """用阶梯状粗线连接两点，模拟倾斜的四肢（全部落在整数网格上）。"""
    for t in range(steps + 1):
        x = round(x0 + (x1 - x0) * t / steps)
        y = round(y0 + (y1 - y0) * t / steps)
        add(parts, layer, x - 1, y, thickness, 2, color)


def arm(parts, layer, sx, sy, swing, sleeve, forward=True):
    """
    弯曲摆臂：肩 -> 肘 -> 手。手抬在胸口高度，不落到腰带上，
    否则 passing 帧会看成一条横穿躯干的肤色横条。forward 决定手朝前还是朝后。
    """
    ex = sx + swing
    ey = sy + 4                                  # 肘，相对肩部恒定
    hx = ex + (1 if forward else -1)           # 手继续朝外侧伸 1px
    hy = sy + 2                                  # 手回折到胸口
    limb(parts, layer, sx, sy, ex, ey, sleeve, 3, 4)
    limb(parts, layer, ex, ey, hx, hy, sleeve, 3, 3)
    add(parts, layer + 0.1, hx - 1, hy, 3, 2, C["skin"])


def leg(parts, layer, hx, hy, swing, bob):
    """髋 -> 膝 -> 脚；swing 决定前后摆与抬腿高度。"""
    kx = hx + swing
    ky = 23 + bob
    fx = kx + (1 if swing > 0 else (-1 if swing < 0 else 0))
    fy = 26 + bob
    limb(parts, layer, hx, hy, kx, ky, C["pants"], 3, 4)
    limb(parts, layer + 0.05, kx, ky, fx, fy, C["pants"], 3, 4)
    add(parts, layer + 0.1, fx - 1, fy, 4, 2, C["boot"])
    add(parts, layer + 0.2, fx - 1, fy, 2, 1, C["boot_hl"])
    return {"knee": [kx, ky], "foot": [fx, fy]}


def build_parts(i, frames=8):
    """第 i 帧的全部部件。所有运动量都是 2π 周期函数 -> 第 frames 帧 == 第 0 帧。"""
    p = 2 * math.pi * i / frames
    slot = round(i * 8 / frames) % 8           # 8 帧关键表重采样到任意帧数
    swing = SWING[slot]
    bob = BOB[slot]
    B = bob
    parts, meta = [], {"frame": i, "phase": round(p, 4), "swing": swing, "bob": bob}

    # 1) 披风：三段各带 0.55rad 相位延迟 —— 典型的 follow-through 次级动作
    cape = []
    for k in range(3):
        wave = WAVE[(slot - (k + 1)) % 8]   # 逐段滞后 1 帧 = follow-through 拖尾
        x = 9 - 2 * k + wave
        y = 12 + 3 * k + B
        base = [C["cape"], C["cape"], C["cape_sh"]][k]
        for r in range(4):                       # 逐行收窄，做出布料斜边而非方块
            w = 5 if r < 2 else 4
            add(parts, 0, x, y + r, w, 1, base)
            add(parts, 0.01, x + w - 1, y + r, 1, 1, C["cape_sh"])
        add(parts, 0.02, x, y, 5, 1, C["cape_hl"])
        if k == 2:                               # 末端飘尖，轻一档的暗色
            add(parts, 0.03, x - 1, y + 4, 3, 1, C["cape_sh"])
            add(parts, 0.03, x - 2, y + 5, 2, 1, C["cape_sh"])
        cape.append([x, y])
    meta["cape"] = cape

    # 2) 后臂 / 后腿（画面左侧，压在躯干之下）
    arm(parts, 1, 11, 13 + B, swing, C["tunic_sh"], forward=False)
    meta["leg_back"] = leg(parts, 2, 14, 20 + B, -swing, B)

    # 3) 前腿（画面右侧）
    meta["leg_front"] = leg(parts, 2.5, 18, 20 + B, swing, B)

    # 4) 躯干：主色 + 左亮右暗两档色阶，1px 腰带与带扣作视觉锚点
    add(parts, 3, 12, 12 + B, 8, 8, C["tunic"])
    add(parts, 4, 12, 12 + B, 1, 8, C["tunic_hl"])
    add(parts, 4, 19, 12 + B, 1, 8, C["tunic_sh"])
    add(parts, 5, 12, 18 + B, 8, 2, C["belt"])
    add(parts, 6, 16, 18 + B, 2, 2, C["buckle"])
    add(parts, 5, 14, 12 + B, 4, 1, C["skin_sh"])

    # 5) 头：朝右的 3/4 侧脸，兜帽压住轮廓，单眼 + 鼻尖保证剪影可读
    add(parts, 7, 13, 7 + B, 7, 5, C["skin"])
    add(parts, 7, 14, 12 + B, 5, 1, C["skin_sh"])
    add(parts, 8, 12, 4 + B, 8, 3, C["hair"])
    add(parts, 8, 11, 6 + B, 2, 5, C["hair"])
    add(parts, 9, 13, 4 + B, 4, 1, C["hair_hl"])
    add(parts, 9, 20, 10 + B, 1, 1, C["skin"])       # 鼻尖 1px
    add(parts, 9, 20, 11 + B, 1, 1, C["skin_sh"])
    add(parts, 9, 12, 9 + B, 1, 2, C["skin_sh"])    # 耳
    add(parts, 10, 18, 9 + B, 1, 2, C["outline"])   # 眼：1x2 竖眼，侧脸最干净的做法

    # 6) 前臂（压在躯干之上；袖子用浅一档的蓝，避免和躯干糊成一块）
    arm(parts, 11, 20, 13 + B, -swing, C["tunic_hl"])

    return parts, meta


def paint(parts, scale=1, with_bg=True):
    """把部件表光栅化为 1px 网格的 P 模式图；轮廓自动求外缘。"""
    img = Image.new("P", (SIZE, SIZE))
    img.putpalette(FLAT)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, SIZE - 1, SIZE - 1], fill=C["bg"])

    # 静态背景元素：地面线与两颗星点，全程不动，作为「稳定参照」
    d.line([(0, 29), (SIZE - 1, 29)], fill=C["bg_alt"])
    for sx, sy in [(3, 5), (28, 8), (6, 16)]:
        d.point((sx, sy), fill=C["bg_alt"])

    # 影子：腾空时收窄，给出离地高度线索
    w = 8 - (1 if _bob_of(parts) < 0 else 0)
    d.ellipse([16 - w, 28, 16 + w, 30], fill=C["shadow"])

    body = set()
    for _, x, y, ww, hh, _ in parts:
        for yy in range(y, y + hh):
            for xx in range(x, x + ww):
                if 0 <= xx < SIZE and 0 <= yy < SIZE:
                    body.add((xx, yy))

    edge = set()
    for _, x, y, ww, hh, _ in parts:
        for yy in range(y, y + hh):
            edge.add((x - 1, yy))
            edge.add((x + ww, yy))
        for xx in range(x, x + ww):
            edge.add((xx, y - 1))
            edge.add((xx, y + hh))

    for xx, yy in edge - body:
        if 0 <= xx < SIZE and 0 <= yy < SIZE:
            d.point((xx, yy), fill=C["outline"])

    for _, x, y, ww, hh, color in sorted(parts, key=lambda q: q[0]):
        d.rectangle([x, y, x + ww - 1, y + hh - 1], fill=color)

    if scale > 1:
        img = img.resize((SIZE * scale, SIZE * scale), Image.NEAREST)
    return img


def _bob_of(parts):
    # 影子宽度只需知道是否腾空；从躯干矩形的 y 反推（12 + bob）
    for layer, x, y, w, h, c in parts:
        if layer == 3:
            return y - 12
    return 0


def build_frames(frames=8, scale=1):
    imgs, metas = [], []
    for i in range(frames):
        parts, meta = build_parts(i, frames)
        imgs.append(paint(parts, scale))
        metas.append(meta)
    return imgs, metas


# ---------------------------------------------------------------- 产物
def save_gif(imgs32, path, duration=110, scale=10):
    big = [im.resize((SIZE * scale, SIZE * scale), Image.NEAREST) for im in imgs32]
    big[0].save(
        path, save_all=True, append_images=big[1:], duration=duration,
        loop=0, disposal=1, optimize=False,
    )


def save_sheet(imgs32, path, scale=8, cols=4):
    font, cjk = get_font(15)
    small, _ = get_font(12)
    cell = SIZE * scale
    bar = 20
    gap = 2
    rows = math.ceil(len(imgs32) / cols)
    W = cols * cell + (cols + 1) * gap
    H = 40 + rows * (bar + cell) + (rows + 1) * gap + 34
    sheet = Image.new("RGB", (W, H), (18, 16, 28))
    d = ImageDraw.Draw(sheet)
    title = "像素奔跑循环 · 8 帧 / 固定调色板（角色 20 色）/ NEAREST 放大" if cjk else \
            "PIXEL RUN CYCLE  |  8 FRAMES  |  FIXED PALETTE  |  NEAREST UPSCALE"
    d.text((14, 12), title, fill=(234, 226, 246), font=font)
    for i, im in enumerate(imgs32):
        cx = gap + (i % cols) * (cell + gap)
        cy = 40 + gap + (i // cols) * (bar + cell + gap)
        d.rectangle([cx, cy, cx + cell - 1, cy + bar - 1], fill=(36, 32, 52))
        d.text((cx + 6, cy + 2), f"{i:02d}", fill=(234, 196, 92), font=small)
        sheet.paste(im.convert("RGB").resize((cell, cell), Image.NEAREST), (cx, cy + bar))
        d.rectangle([cx, cy, cx + cell - 1, cy + bar + cell - 1], outline=(58, 52, 78))
    foot = "帧序：0→7→0 闭合循环；四肢反相摆动、披风三段逐帧滞后、腾空帧整体上移 1px" if cjk else \
           "0->7->0 seamless loop | counter-swing limbs | 1-frame cape lag | 1px air-borne bob"
    d.text((14, H - 26), foot, fill=(150, 144, 176), font=small)
    sheet.save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="examples")
    ap.add_argument("--frames", type=int, default=8)
    ap.add_argument("--scale", type=int, default=8, help="精灵表放大倍数")
    ap.add_argument("--gif-scale", type=int, default=10)
    ap.add_argument("--duration", type=int, default=110, help="每帧毫秒")
    args = ap.parse_args()

    os.makedirs(os.path.join(args.out, "frames"), exist_ok=True)
    imgs, metas = build_frames(args.frames)

    for i, im in enumerate(imgs):
        im.save(os.path.join(args.out, "frames", f"frame_{i:02d}.png"))
    save_gif(imgs, os.path.join(args.out, "pixel_run.gif"), args.duration, args.gif_scale)
    save_sheet(imgs, os.path.join(args.out, "pixel_run_sheet.png"), args.scale)
    with open(os.path.join(args.out, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump({"size": SIZE, "frames": args.frames, "duration_ms": args.duration,
                   "palette_size": len(PALETTE), "meta": metas}, f, ensure_ascii=False, indent=2)
    print(f"[ok] {args.frames} frames -> {args.out}")


if __name__ == "__main__":
    main()
