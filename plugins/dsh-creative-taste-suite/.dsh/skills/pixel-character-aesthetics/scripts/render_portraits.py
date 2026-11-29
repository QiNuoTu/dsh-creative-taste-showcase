#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
参数化像素人物渲染器 / Parametric pixel character renderer

本技能管的是「单帧人物造型审美」，不是帧间动画。四条设计主张直接写进代码：
  1. 一张固定调色板走完全部角色，每种材质 3 档色阶，光源统一左上；
  2. 轮廓由「实体像素四邻域 - 实体像素」自动求出，只描外缘，内部不描线；
  3. 形状语言决定身份：方=骑士 / 尖=法师 / 斜=盗贼 / 圆=旅人，压成 1bit 仍可读；
  4. 每个角色只有一个视觉锚点（配饰），且放在身体一侧，制造重心偏移。

用法：
  python render_portraits.py --out examples --scale 5
输出：
  characters/*.png            48x64 原始帧（P 模式，固定调色板）
  character_lineup.png        四人对照 + 形状语言标注 + 尺度退化演示
  silhouette_test.png         彩色 / 1bit 剪影对照
  anti_patterns.png           1 个 GOOD + 6 个 BAD 的错误图鉴
  manifest.json               每角色的头身框、色阶、点睛色、锚点，供量化检查
"""

import argparse
import json
import math
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 48, 64
GROUND_Y = 60

# ---------------------------------------------------------------- 固定调色板
# 全部角色共用这一张表；顺序即索引，任何产物都不逐帧/逐角色自适应量化。
PALETTE = [
    (26, 24, 38),    # 0  背景
    (32, 30, 46),    # 1  地面线 / 星点
    (18, 14, 26),    # 2  影子
    (42, 32, 56),    # 3  外轮廓（偏冷深紫，不用纯黑）
    (0, 0, 0),       # 4  纯黑（仅错误示范用）
    (244, 193, 150), # 5  皮肤 主
    (201, 138, 106), # 6  皮肤 暗
    (255, 218, 180), # 7  皮肤 亮
    (86, 54, 46),    # 8  棕发/皮革 主
    (128, 82, 58),   # 9  棕发/皮革 亮
    (168, 184, 200), # 10 钢/银 主
    (110, 129, 150), # 11 钢/银 暗
    (216, 228, 238), # 12 钢/银 亮
    (58, 124, 165),  # 13 蓝 主
    (36, 82, 118),   # 14 蓝 暗
    (100, 168, 200), # 15 蓝 亮
    (107, 78, 155),  # 16 紫 主
    (70, 48, 105),   # 17 紫 暗
    (155, 122, 206), # 18 紫 亮
    (62, 107, 79),   # 19 绿 主
    (39, 70, 49),    # 20 绿 暗
    (107, 155, 114), # 21 绿 亮
    (138, 90, 60),   # 22 棕 主
    (92, 58, 40),    # 23 棕 暗
    (185, 132, 86),  # 24 棕 亮
    (240, 196, 92),  # 25 点睛：金
    (198, 72, 70),   # 26 点睛：红
    (111, 210, 216), # 27 点睛：青
    (66, 52, 58),    # 28 靴/带 通用暗
    (106, 84, 82),   # 29 靴/带 通用亮
    (255, 255, 255), # 30 标注白
    (122, 110, 136), # 31 抗锯齿中间色（仅错误示范用）
    (255, 96, 96),   # 32 差异：新增
    (96, 160, 255),  # 33 差异：消失
]
C = {name: i for i, name in enumerate([
    "bg", "bg_alt", "shadow", "outline", "black",
    "skin", "skin_sh", "skin_hl", "leather", "leather_hl",
    "steel", "steel_sh", "steel_hl", "blue", "blue_sh", "blue_hl",
    "purple", "purple_sh", "purple_hl", "green", "green_sh", "green_hl",
    "brown", "brown_sh", "brown_hl", "gold", "red", "cyan",
    "boot", "boot_hl", "white", "aa", "diff_add", "diff_del",
])}

FLAT = []
for rgb in PALETTE:
    FLAT.extend(rgb)
FLAT.extend([0, 0, 0] * (256 - len(PALETTE)))

BG_IDX = {C["bg"], C["bg_alt"], C["shadow"]}
ACCENT_IDX = {C["gold"], C["red"], C["cyan"]}


def get_font(size):
    for path in [
        "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]:
        if os.path.exists(path):
            return ImageFont.truetype(path, size), True
    return ImageFont.load_default(), False


# ---------------------------------------------------------------- 部件系统
def add(parts, layer, x, y, w, h, color):
    parts.append((layer, int(x), int(y), int(w), int(h), color))


def stairs(parts, layer, x0, y0, x1, y1, color, thickness=3, steps=6):
    """整数阶梯线，用来做斜向的肩、袍摆、兜帽尖角。"""
    for t in range(steps + 1):
        x = round(x0 + (x1 - x0) * t / steps)
        y = round(y0 + (y1 - y0) * t / steps)
        add(parts, layer, x - 1, y, thickness, 2, color)


def ramp(parts, layer, x, y, w, h, main, dark, light):
    """一块材质 = 主色 + 左侧 1px 亮列 + 右侧 1px 暗列，三档色阶一次到位。"""
    add(parts, layer, x, y, w, h, main)
    add(parts, layer + 0.01, x, y, 1, h, light)
    add(parts, layer + 0.01, x + w - 1, y, 1, h, dark)
    add(parts, layer + 0.02, x, y, w, 1, light)


# ---------------------------------------------------------------- 四个角色
# shape  = 形状语言；anchor = 唯一视觉锚点；ramps = 声明的 3 档色阶（检查器会核验）
PROFILES = {
    "knight": dict(
        label="骑士 KNIGHT", shape="方 · 宽肩 / 稳重", anchor="左盾 + 金十字",
        main="blue", ramp=(13, 14, 15), metal=(10, 11, 12), accent=(25,),
        shoulder=20, skirt=0, hat=None, hood=False, gear="shield_sword",
        desc=["宽肩方甲，轮廓全是水平/垂直线", "点睛只用在盾上 2×2 金扣", "重心：盾侧偏重，右腿前踏 1px"],
    ),
    "mage": dict(
        label="法师 MAGE", shape="尖 · 三角 / 神秘", anchor="右侧法杖 + 青宝石",
        main="purple", ramp=(16, 17, 18), metal=None, accent=(25, 27),
        shoulder=14, skirt=6, hat="pointy", hood=False, gear="staff",
        desc=["尖帽 + A 字袍摆，剪影是个三角", "宝石 3×3 青色，占全角色 < 5%", "重心：杖侧偏重，袍摆外扩 6px"],
    ),
    "rogue": dict(
        label="盗贼 ROGUE", shape="斜 · 锐角 / 机敏", anchor="红围巾 + 短匕首",
        main="green", ramp=(19, 20, 21), metal=(10, 11, 12), accent=(26,),
        shoulder=13, skirt=0, hat=None, hood=True, gear="dagger_cape",
        desc=["兜帽尖角 + 斜披风，轮廓全是斜线", "唯一高饱和色是 12×3 红围巾", "重心：肩线斜 1px，左腿前伸 2px"],
    ),
    "traveler": dict(
        label="旅人 TRAVELER", shape="圆 · 软廓 / 亲和", anchor="宽檐帽 + 背包",
        main="brown", ramp=(22, 23, 24), metal=None, accent=(25,),
        shoulder=16, skirt=0, hat="wide", hood=False, gear="pack",
        desc=["帽檐与背包都是圆角矩形块", "金扣只有 2×2，不做第二记忆点", "重心：背包在左，身体微右倾"],
    ),
}


def base_body(parts, P, symmetric=False, lean=1):
    """统一骨架：5 头身；不对称由肩线、腿与配饰共同给出。"""
    sw = P["shoulder"]
    cx = 24
    x0 = cx - sw // 2
    main, dark, light = P["ramp"]

    # 腿：6px 宽 + 2px 中缝，一条前踏，避免立正式完全对称
    add(parts, 2, cx - 7, 40, 6, 17, C["boot"])
    add(parts, 2.01, cx - 7, 40, 1, 17, main)
    add(parts, 2, cx + 1, 40, 6, 17, C["boot"])
    add(parts, 2.01, cx + 1, 40, 1, 17, main)
    add(parts, 3, cx - 8 if not symmetric else cx - 7, 56, 7, 4, C["boot"])
    add(parts, 3.01, cx - 8 if not symmetric else cx - 7, 56, 2, 1, C["boot_hl"])
    add(parts, 3, cx + 1, 56, 7, 4, C["boot"])
    add(parts, 3.01, cx + 1, 56, 2, 1, C["boot_hl"])

    # 躯干：三档色阶
    ramp(parts, 4, x0, 20, sw, 20, main, dark, light)
    # 肩线微斜（symmetric 时压平，用于错误示范）
    if not symmetric and lean:
        add(parts, 4.1, x0, 19, sw // 2, 1, light)
        add(parts, 4.1, x0 + sw // 2, 20, sw // 2, 1, dark)
    # 腰带 + 唯一金扣
    add(parts, 5, x0, 38, sw, 3, C["boot"])
    add(parts, 5.1, cx - 1, 38, 2, 2, C["gold"])

    # 手臂：外侧各 4px，手部肤色 2×2
    add(parts, 1, x0 - 4, 22, 4, 14, dark)
    add(parts, 1.01, x0 - 4, 22, 1, 14, light)
    add(parts, 1.1, x0 - 4, 36, 4, 3, C["skin"])
    add(parts, 1, x0 + sw, 22, 4, 14, main)
    add(parts, 1.01, x0 + sw, 22, 1, 14, light)
    add(parts, 1.1, x0 + sw, 36, 4, 3, C["skin"])

    # 颈 / 头
    add(parts, 6, cx - 2, 17, 4, 4, C["skin_sh"])
    add(parts, 7, cx - 6, 8, 12, 11, C["skin"])
    add(parts, 7.01, cx - 6, 8, 1, 11, C["skin_hl"])
    add(parts, 7.02, cx - 6, 8, 12, 1, C["skin_hl"])
    # 五官语法：两枚 1×2 竖眼 + 1px 鼻尖；不画眉、不画嘴（48px 以下细节预算不够）
    add(parts, 8, cx - 3, 12, 1, 2, C["outline"])
    add(parts, 8, cx + 2, 12, 1, 2, C["outline"])
    add(parts, 8, cx, 15, 1, 1, C["skin_sh"])
    return x0, cx


def build_character(kind, variant=None):
    """variant 仅用于生成错误示范：symmetric / accent_overload / face_clutter / isolated / inner_lines / aa"""
    P = PROFILES[kind]
    parts, meta = [], {
        "kind": kind, "label": P["label"], "shape": P["shape"], "anchor": P["anchor"],
        "head_box": [18, 8, 29, 18], "body_box": [0, 8, 47, 60],
        "ramp": list(P["ramp"]), "accent_indices": list(P["accent"]),
        "head_body_ratio": round(11 / 52, 3),  # 4.7 头身：48x64 下的 Q 版甜点区
        "desc": P["desc"],
    }
    symmetric = variant == "symmetric"
    x0, cx = base_body(parts, P, symmetric=symmetric)
    main, dark, light = P["ramp"]

    if kind == "knight" and not symmetric:
        # 单侧肩甲：形状语言「方」的延伸，同时把视觉质量压到左侧
        add(parts, 4.5, x0 - 2, 19, 6, 4, C["steel"])
        add(parts, 4.51, x0 - 2, 19, 6, 1, C["steel_hl"])

    # ---- 头发 / 帽 / 兜帽：形状语言的主要来源
    if P["hat"] == "pointy":                       # 法师：8 行阶梯三角，尖顶必须高出帽檐
        for k in range(8):
            w = 2 + round(k * 1.5)
            y = k
            add(parts, 9, 24 - w // 2, y, w, 1, main)
            add(parts, 9.01, 24 - w // 2, y, 1, 1, light)
        add(parts, 9.1, 16, 7, 16, 2, dark)       # 帽檐（明显外扩）
        add(parts, 9.2, 16, 7, 16, 1, light)
        add(parts, 10, 23, 0, 2, 2, C["gold"])    # 帽尖小扣
    elif P["hat"] == "wide":                       # 旅人：宽檐圆帽
        add(parts, 9, 14, 5, 20, 3, main)
        add(parts, 9.1, 14, 5, 20, 1, light)
        add(parts, 9, 18, 2, 12, 4, dark)
        add(parts, 9.1, 18, 2, 12, 1, light)
    elif P["hood"]:                                # 盗贼：兜帽 + 尖角
        add(parts, 9, 17, 4, 14, 5, main)
        add(parts, 9.1, 17, 4, 14, 1, light)
        add(parts, 9.2, 16, 9, 2, 9, main)
        add(parts, 9.2, 30, 9, 2, 9, dark)
        # 向左上伸出的实心尖角：斜向形状语言的主来源，不是一根细天线
        for k, (xx, yy, ww, cc) in enumerate([
            (16, 6, 4, dark), (15, 5, 4, dark), (14, 4, 4, main), (13, 3, 3, main),
        ]):
            add(parts, 9.3 + k * 0.001, xx, yy, ww, 1, cc)
    else:                                          # 骑士：钢盔
        add(parts, 9, 17, 5, 14, 5, C["steel"])
        add(parts, 9.1, 17, 5, 14, 1, C["steel_hl"])
        add(parts, 9.2, 17, 9, 14, 2, C["steel_sh"])
        add(parts, 9.3, 22, 5, 4, 5, C["steel_hl"])

    # ---- 袍摆 / 披风
    if P["skirt"]:
        for k in range(P["skirt"]):
            add(parts, 0.5, x0 - k, 40 + k, P["shoulder"] + 2 * k, 1,
                dark if k % 2 else main)
        add(parts, 0.6, x0 - P["skirt"] + 1, 40 + P["skirt"] - 1,
            P["shoulder"] + 2 * P["skirt"] - 2, 1, light)
    if kind == "rogue":                            # 斜披风，阶梯线
        for k in range(11):
            add(parts, 0.4, x0 - 3 - k, 21 + k, 6, 1, dark if k > 5 else main)
        add(parts, 0.45, x0 - 3, 21, 6, 1, light)

    # ---- 唯一视觉锚点（全部偏在身体一侧，天然制造重心偏移）
    gear_enabled = variant != "symmetric"   # 错误示范：去掉锚点 = 彻底立正式对称
    if gear_enabled and P["gear"] == "shield_sword":
        add(parts, 2.5, 8, 26, 7, 14, C["steel"])          # 左盾
        add(parts, 2.6, 8, 26, 7, 1, C["steel_hl"])
        add(parts, 2.6, 8, 39, 7, 1, C["steel_sh"])
        add(parts, 2.7, 11, 26, 1, 14, C["steel_sh"])
        add(parts, 2.7, 10, 32, 3, 2, C["gold"])           # 金十字
        add(parts, 3, 36, 20, 2, 22, C["steel"])           # 右剑（短，避免两侧配平）
        add(parts, 3.1, 36, 20, 1, 22, C["steel_hl"])
        add(parts, 3.2, 35, 41, 4, 2, C["gold"])
        add(parts, 3.3, 33, 36, 4, 2, C["steel_sh"])       # 握持：手与剑连成一体
    elif gear_enabled and P["gear"] == "staff":
        add(parts, 2.5, 37, 16, 2, 42, C["leather"])       # 右杖
        add(parts, 2.6, 37, 16, 1, 42, C["leather_hl"])
        add(parts, 2.7, 36, 13, 4, 4, C["cyan"])           # 3×3 宝石（含亮边）
        add(parts, 2.8, 37, 14, 2, 1, C["steel_hl"])
        add(parts, 2.9, 36, 13, 4, 1, C["gold"])
        add(parts, 2.95, 32, 36, 6, 2, C["leather"])       # 握持：手与杖连成一体
    elif gear_enabled and P["gear"] == "dagger_cape":
        # 围巾必须压在躯干领口之上（layer > 躯干的 4/5），否则会被埋掉
        add(parts, 5.5, 18, 19, 12, 3, C["red"])            # 唯一高饱和块
        add(parts, 5.6, 18, 19, 4, 1, C["skin_hl"])
        add(parts, 3.5, 33, 33, 2, 8, C["steel"])          # 右匕首
        add(parts, 3.6, 33, 33, 1, 8, C["steel_hl"])
        add(parts, 3.7, 32, 40, 4, 2, C["boot"])
    elif gear_enabled and P["gear"] == "pack":
        add(parts, 0.6, 8, 22, 8, 14, C["leather"])        # 左背包
        add(parts, 0.7, 8, 22, 8, 1, C["leather_hl"])
        add(parts, 0.7, 8, 35, 8, 1, C["boot"])
        add(parts, 0.8, 11, 28, 2, 2, C["gold"])           # 2×2 金扣
        add(parts, 0.9, 9, 24, 1, 9, C["boot_hl"])

    # ---- 错误示范变体
    if variant == "accent_overload":
        for i, (l, x, y, w, h, c) in enumerate(parts):
            if c == main:
                parts[i] = (l, x, y, w, h, P["accent"][0])
    if variant == "face_clutter":
        add(parts, 8.5, 20, 10, 3, 1, C["leather"])       # 眉
        add(parts, 8.5, 26, 10, 3, 1, C["leather"])
        add(parts, 8.5, 22, 16, 5, 1, C["outline"])       # 嘴
        add(parts, 8.5, 24, 14, 1, 2, C["skin_sh"])       # 鼻梁
    if variant == "isolated":
        for px, py in [(5, 12), (42, 10), (6, 45), (40, 50), (12, 5), (35, 6)]:
            add(parts, 12, px, py, 1, 1, C["skin"])
    if variant == "inner_lines":
        # 每个部件都描一圈：内部接缝全被线切割，画面瞬间变脏
        extra = []
        for l, x, y, w, h, c in list(parts):
            if w < 2 or h < 2:
                continue
            top = 12 + l * 0.0001        # 压在所有部件之上，模拟「每个色块都描一圈」
            extra.append((top, x, y, w, 1, C["black"]))
            extra.append((top, x, y + h - 1, w, 1, C["black"]))
            extra.append((top, x, y, 1, h, C["black"]))
            extra.append((top, x + w - 1, y, 1, h, C["black"]))
        parts.extend(extra)

    return parts, meta


# ---------------------------------------------------------------- 光栅化
def collect(parts):
    body = set()
    for _, x, y, w, h, _ in parts:
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                if 0 <= xx < W and 0 <= yy < H:
                    body.add((xx, yy))
    return body


def paint(parts, aa_edges=False):
    img = Image.new("P", (W, H))
    img.putpalette(FLAT)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W - 1, H - 1], fill=C["bg"])
    d.line([(0, GROUND_Y), (W - 1, GROUND_Y)], fill=C["bg_alt"])
    for sx, sy in [(4, 7), (43, 11), (7, 30)]:
        d.point((sx, sy), fill=C["bg_alt"])
    d.ellipse([13, GROUND_Y - 1, 35, GROUND_Y + 2], fill=C["shadow"])

    body = collect(parts)
    edge = set()
    for _, x, y, w, h, _ in parts:
        for yy in range(y, y + h):
            edge.add((x - 1, yy)); edge.add((x + w, yy))
        for xx in range(x, x + w):
            edge.add((xx, y - 1)); edge.add((xx, y + h))

    edge_color = C["aa"] if aa_edges else C["outline"]
    for xx, yy in edge - body:
        if 0 <= xx < W and 0 <= yy < H:
            d.point((xx, yy), fill=edge_color)
    for _, x, y, w, h, color in sorted(parts, key=lambda q: q[0]):
        d.rectangle([x, y, x + w - 1, y + h - 1], fill=color)
    return img


def build_all(variant_map=None):
    out = {}
    for kind in PROFILES:
        variant = (variant_map or {}).get(kind)
        parts, meta = build_character(kind, variant)
        out[kind] = (paint(parts, aa_edges=(variant == "aa")), meta, parts)
    return out


def silhouette(im):
    """1bit 剪影：角色像素全白，其余全黑。"""
    s = Image.new("P", (W, H))
    s.putpalette(FLAT)
    d = ImageDraw.Draw(s)
    d.rectangle([0, 0, W - 1, H - 1], fill=C["black"])
    a = list(im.getdata())
    for y in range(H):
        for x in range(W):
            if a[y * W + x] not in BG_IDX:
                d.point((x, y), fill=C["white"])
    return s


# ---------------------------------------------------------------- 展示图
def paste_cell(canvas, im, x, y, scale, label=None, font=None, fill=(36, 32, 52)):
    rgb = im.convert("RGB").resize((W * scale, H * scale), Image.NEAREST)
    canvas.paste(rgb, (x, y))
    d = ImageDraw.Draw(canvas)
    d.rectangle([x, y, x + W * scale - 1, y + H * scale - 1], outline=(58, 52, 78))
    if label and font:
        d.text((x + 6, y + 4), label, fill=(240, 196, 92), font=font)
    return d


def render_lineup(allc, path, scale=5):
    font, cjk = get_font(15)
    small, _ = get_font(12)
    cellw, cellh = W * scale, H * scale
    gap, bar, infoh = 10, 24, 62
    ladder_h = 200
    Wc = 4 * cellw + 5 * gap
    Hc = 46 + bar + cellh + infoh + 20 + 24 + ladder_h + 26 + 34
    cv = Image.new("RGB", (Wc, Hc), (14, 12, 22))
    d = ImageDraw.Draw(cv)
    title = "像素人物造型 · 四人对照  |  48×64 / 4.7 头身 / 固定调色板 / 只描外缘" if cjk else \
            "PIXEL CHARACTER LINEUP  |  48x64  |  4.7-HEAD  |  FIXED PALETTE  |  OUTER OUTLINE ONLY"
    d.text((16, 14), title, fill=(236, 228, 248), font=font)

    for i, kind in enumerate(PROFILES):
        im, meta, _ = allc[kind]
        x = gap + i * (cellw + gap)
        y = 46 + bar
        d.rectangle([x, 46, x + cellw - 1, 46 + bar - 1], fill=(36, 32, 52))
        d.text((x + 6, 49), f"{i+1:02d}  {meta['label']}", fill=(240, 196, 92), font=small)
        cv.paste(im.convert("RGB").resize((cellw, cellh), Image.NEAREST), (x, y))
        d.rectangle([x, y, x + cellw - 1, y + cellh - 1], outline=(58, 52, 78))
        ty = y + cellh + 8
        px = list(im.getdata())
        body_n = sum(1 for v in px if v not in BG_IDX)
        acc_n = sum(1 for v in px if v in ACCENT_IDX)
        acc_pct = acc_n / max(body_n, 1) * 100
        d.text((x + 4, ty), meta["shape"], fill=(150, 220, 255), font=small)
        d.text((x + 4, ty + 18), "锚点：" + meta["anchor"], fill=(200, 192, 220), font=small)
        d.text((x + 4, ty + 36),
               f"头身比 1:{round(1/meta['head_body_ratio'],1)}   点睛色实测 {acc_pct:.1f}%",
               fill=(140, 134, 164), font=small)

    ly = 46 + bar + cellh + infoh + 20
    hint = "尺度决定细节预算：同一张 48px 稿硬缩到 24 / 12，五官立刻糊成团 —— 小尺寸必须主动省略，不能靠缩放" \
        if cjk else "SCALE SETS THE DETAIL BUDGET: downscaling a 48px sheet to 24/12 melts the face. Omit details, never just resize."
    d.text((16, ly), hint, fill=(176, 170, 200), font=small)
    base = allc["rogue"][0].convert("RGB")
    for j, (tag, w, h) in enumerate([("原稿 48px", W, H), ("硬缩 24px", 24, 32), ("硬缩 12px", 12, 16)]):
        x = 16 + j * 190
        y = ly + 24
        tile = base.resize((w, h), Image.NEAREST).resize((150, 200), Image.NEAREST)
        cv.paste(tile, (x, y))
        d.rectangle([x, y, x + 149, y + 199], outline=(58, 52, 78))
        d.text((x + 4, y + 202), tag, fill=(200, 192, 220), font=small)
    foot = "形状语言：方=稳重 / 尖=神秘 / 斜=机敏 / 圆=亲和　·　每角色只留一个视觉锚点，且放在身体一侧" \
        if cjk else "SHAPE LANGUAGE: square=solid / point=mystic / diagonal=agile / round=friendly | ONE anchor, off-center"
    d.text((16, Hc - 26), foot, fill=(150, 144, 176), font=small)
    d.text((600, ly + 30), "48px：眼 1×2 + 鼻 1px，可读" if cjk else "48px: 1x2 eyes + 1px nose, readable",
           fill=(140, 134, 164), font=small)
    d.text((600, ly + 56), "24px：五官开始粘连" if cjk else "24px: features start merging",
           fill=(140, 134, 164), font=small)
    d.text((600, ly + 82), "12px：脸糊成一块，必须重画而非缩放" if cjk else "12px: face melts; redraw, never resize",
           fill=(140, 134, 164), font=small)
    cv.save(path)


def render_silhouettes(allc, path, scale=4):
    font, cjk = get_font(15)
    small, _ = get_font(12)
    cw, ch = W * scale, H * scale
    gap, bar = 10, 24
    Wc = 4 * cw + 5 * gap
    Hc = 46 + 2 * (bar + ch) + 4 * gap + 96
    cv = Image.new("RGB", (Wc, Hc), (14, 12, 22))
    d = ImageDraw.Draw(cv)
    d.text((16, 14), "剪影测试 · 压成 1bit 还能认出谁是谁吗？" if cjk else
           "SILHOUETTE TEST  |  Can you still tell who is who in 1 bit?", fill=(236, 228, 248), font=font)
    for i, kind in enumerate(PROFILES):
        im, meta, _ = allc[kind]
        x = gap + i * (cw + gap)
        for row, (src, tag) in enumerate([(im, "彩色 COLOR"), (silhouette(im), "1bit 剪影 SILHOUETTE")]):
            y = 46 + gap + row * (bar + ch + gap)
            d.rectangle([x, y, x + cw - 1, y + bar - 1], fill=(36, 32, 52))
            d.text((x + 6, y + 4), f"{meta['label']}  /  {tag}", fill=(240, 196, 92), font=small)
            cv.paste(src.convert("RGB").resize((cw, ch), Image.NEAREST), (x, y + bar))
            d.rectangle([x, y, x + cw - 1, y + bar + ch - 1], outline=(58, 52, 78))
    lines = [
        "判定：把角色压成纯白剪影后，若仍能分辨职业 / 性格，造型就成立；加颜色也救不回一团糊的剪影。" if cjk else
        "RULE: if the pure-white silhouette still reads as a distinct identity, the design works. Color cannot rescue a blob.",
        "四个剪影靠外轮廓形状区分：宽肩方甲 / 尖帽 A 字袍 / 兜帽斜披风 / 宽檐帽圆背包。" if cjk else
        "Four distinct outer contours: square pauldrons / pointy hat + A-robe / hood + diagonal cape / wide brim + round pack.",
        "配饰全部偏心放置，既当视觉锚点，也让左右像素质量不相等（避免立正式呆板对称）。" if cjk else
        "Every anchor sits off-center: one memory point AND a deliberate left/right weight offset.",
    ]
    for j, t in enumerate(lines):
        d.text((16, Hc - 88 + j * 24), t, fill=(150, 144, 176), font=small)
    cv.save(path)


BAD_CASES = [
    ("aa", "抗锯齿 / 中间色", "边缘冒出灰紫中间色，放大后发糊"),
    ("inner_lines", "内部也描线", "每个色块都描黑框，接缝被切碎"),
    ("symmetric", "完全对称立正", "肩平腿齐、去掉锚点，重心 50/50"),
    ("accent_overload", "点睛色滥用", "主衣整块换成金色，高饱和 >30%"),
    ("face_clutter", "五官塞满", "眉眼鼻嘴挤在 6px 内，连成折线"),
    ("isolated", "孤立单像素", "1px 碎点散布，缩小时变成噪点"),
]


def render_antipatterns(path, scale=4):
    font, cjk = get_font(15)
    small, _ = get_font(12)
    cw, ch = W * scale, H * scale
    gap, bar, txt = 10, 24, 54
    cols = 4
    Wc = cols * cw + (cols + 1) * gap
    Hc = 46 + 2 * (bar + ch + txt) + 3 * gap + 44
    cv = Image.new("RGB", (Wc, Hc), (14, 12, 22))
    d = ImageDraw.Draw(cv)
    d.text((16, 14), "像素人物审美反面图鉴 · GOOD vs 6 个 BAD" if cjk else
           "PIXEL CHARACTER ANTI-PATTERNS  |  1 GOOD vs 6 BAD", fill=(236, 228, 248), font=font)

    good_parts, _ = build_character("traveler")
    items = [("GOOD · 规范稿", paint(good_parts), "只描外缘 / 3 档色阶 / 一个锚点", (120, 226, 164))]
    for var, name, desc in BAD_CASES:
        parts, _ = build_character("traveler", variant=var)
        items.append(("BAD · " + name, paint(parts, aa_edges=(var == "aa")), desc, (255, 130, 120)))

    for i, (label, im, desc, col) in enumerate(items):
        x = gap + (i % cols) * (cw + gap)
        y = 46 + gap + (i // cols) * (bar + ch + txt + gap)
        d.rectangle([x, y, x + cw - 1, y + bar - 1], fill=(36, 32, 52))
        d.text((x + 6, y + 4), label, fill=col, font=small)
        cv.paste(im.convert("RGB").resize((cw, ch), Image.NEAREST), (x, y + bar))
        d.rectangle([x, y, x + cw - 1, y + bar + ch - 1], outline=(58, 52, 78))
        lines = [desc[i:i + 13] for i in range(0, len(desc), 13)][:2]
        for k, line in enumerate(lines):
            d.text((x + 4, y + bar + ch + 6 + k * 18), line,
                   fill=(176, 170, 200), font=small)
    d.text((16, Hc - 28), "红线：出现任一 BAD 即打回。放大到 800% 自检：只允许看到调色板里已有的颜色。" if cjk else
           "RED LINE: any BAD = redo. Zoom to 800%: only palette colors may exist.",
           fill=(150, 144, 176), font=small)
    cv.save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="examples")
    ap.add_argument("--scale", type=int, default=5)
    args = ap.parse_args()

    os.makedirs(os.path.join(args.out, "characters"), exist_ok=True)
    allc = build_all()
    for kind, (im, meta, _) in allc.items():
        im.save(os.path.join(args.out, "characters", f"{kind}.png"))
    render_lineup(allc, os.path.join(args.out, "character_lineup.png"), args.scale)
    render_silhouettes(allc, os.path.join(args.out, "silhouette_test.png"), 4)
    render_antipatterns(os.path.join(args.out, "anti_patterns.png"), 4)
    with open(os.path.join(args.out, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump({"canvas": [W, H], "palette_size": len(PALETTE),
                   "accent_indices": sorted(ACCENT_IDX),
                   "characters": [allc[k][1] for k in PROFILES]}, f, ensure_ascii=False, indent=2)
    print(f"[ok] {len(allc)} characters -> {args.out}")


if __name__ == "__main__":
    main()
