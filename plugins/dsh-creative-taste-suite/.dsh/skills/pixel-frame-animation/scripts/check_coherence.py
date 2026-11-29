#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
帧间连贯性检查器 / Frame-to-frame coherence auditor

把「连贯」拆成可量化的五项，而不是靠肉眼感觉：
  1. 相邻帧变化率   —— 运动幅度是否均匀，有无某一帧突然跳变；
  2. 循环闭合差     —— 第 7→0 帧的变化率应与普通相邻帧同量级，否则循环会「咔」一下；
  3. 核心区位移     —— 按整体 bob 对齐后，头/躯干中心框的像素应 100% 不变；
  4. 静止区闪动     —— 三帧里「前后相同、中间不同」的孤立像素，理想为 0（防单像素噪点抖动）；
  5. 体积守恒       —— 各帧角色像素总数波动应 < 8%，挤压拉伸不许凭空增减面积。

用法：
  python check_coherence.py --examples examples --out examples
输出：
  coherence_report.json
  coherence_check.png   上排帧 / 下排相邻差异（红=新增 蓝=消失 灰=不变）
"""

import argparse
import json
import os
import sys
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render_frames import SIZE, C, build_frames, get_font, PALETTE  # noqa: E402

BG_IDX = {C["bg"], C["bg_alt"], C["shadow"]}
CORE = (15, 5, 16, 17)  # x0,y0,x1,y1 —— 头+躯干中心，避开回摆前臂与披风


def arr_of(im):
    return list(im.getdata())


def shift(arr, dy):
    """
    只把「角色像素」按 dy 平移，地面线/星点/影子等静态背景留在原位。
    这样对齐后的差异图不会被平移伪影污染，红蓝只出现在真正运动的部件上。
    """
    if dy == 0:
        return list(arr)
    out = [v if v in BG_IDX else C["bg"] for v in arr]
    for sy in range(SIZE):
        y = sy + dy
        if not (0 <= y < SIZE):
            continue
        for x in range(SIZE):
            v = arr[sy * SIZE + x]
            if v not in BG_IDX:
                out[y * SIZE + x] = v
    return out


def core_pixels(arr, dy=0):
    a = shift(arr, dy) if dy else arr
    x0, y0, x1, y1 = CORE
    return {(x, y): a[y * SIZE + x] for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)}


def diff_stats(a, b, aligned_b):
    """
    关键区分：整体 1px 抬升是合法的「镜头级位移」，会让几乎所有像素变索引，
    不该被算成帧间不连贯。主指标一律用对齐后的帧比较，只衡量局部动作幅度；
    同时保留 raw_change_ratio 与 global_shift_px 供节奏复盘。
    """
    changed = sum(1 for k in range(SIZE * SIZE) if a[k] != aligned_b[k])
    raw_changed = sum(1 for k in range(SIZE * SIZE) if a[k] != b[k])
    body = sum(1 for v in a if v not in BG_IDX)
    core_a = core_pixels(a)
    core_b = core_pixels(aligned_b)
    core_diff = sum(1 for k in core_a if core_a[k] != core_b[k])
    return {
        "changed_px": changed,
        "raw_changed_px": raw_changed,
        "change_ratio": round(changed / max(body, 1), 4),
        "raw_change_ratio": round(raw_changed / max(body, 1), 4),
        "core_changed_px": core_diff,
    }


def flicker_count(arrs, bobs, region="core"):
    """静止区三帧闪动：前一帧与后一帧相同、中间帧不同 = 疑似噪点抖动。"""
    n = len(arrs)
    total = 0
    for i in range(n):
        prev_a = shift(arrs[(i - 1) % n], bobs[i] - bobs[(i - 1) % n]) if region == "core" else arrs[(i - 1) % n]
        cur_a = arrs[i]
        next_a = shift(arrs[(i + 1) % n], bobs[i] - bobs[(i + 1) % n]) if region == "core" else arrs[(i + 1) % n]
        if region == "core":
            x0, y0, x1, y1 = CORE
            coords = [(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)]
        else:
            coords = [(x, y) for y in range(SIZE) for x in range(SIZE)]
        for x, y in coords:
            k = y * SIZE + x
            if prev_a[k] == next_a[k] and cur_a[k] != prev_a[k]:
                total += 1
    return total


def render_check(imgs, stats, report, path, bobs, scale=6):
    font, cjk = get_font(16)
    small, _ = get_font(12)
    cell = SIZE * scale
    bar = 24
    gap = 3
    n = len(imgs)
    W = n * cell + (n + 1) * gap
    H = 46 + 2 * (bar + cell) + 3 * gap + 74
    canvas = Image.new("RGB", (W, H), (16, 14, 24))
    d = ImageDraw.Draw(canvas)
    arrs = [arr_of(im) for im in imgs]

    title = "帧间连贯性检查 · 上：原帧 / 下：相邻差异（已对齐整体抬升；红=新增 蓝=消失 灰=静止）" if cjk else \
            "COHERENCE AUDIT  |  TOP: FRAMES  |  BOTTOM: BOB-ALIGNED DELTA (red=added blue=lost gray=stable)"
    d.text((14, 14), title, fill=(236, 228, 248), font=font)

    # 上排：原帧 + 核心区框
    for i, im in enumerate(imgs):
        x = gap + i * (cell + gap)
        y0 = 46 + gap
        d.rectangle([x, y0, x + cell - 1, y0 + bar - 1], fill=(36, 32, 52))
        d.text((x + 6, y0 + 4), f"F{i:02d}", fill=(234, 196, 92), font=small)
        rgb = im.convert("RGB")
        canvas.paste(rgb.resize((cell, cell), Image.NEAREST), (x, y0 + bar))
        x0, yy0, x1, y1 = CORE
        d.rectangle([x + x0 * scale, y0 + bar + yy0 * scale,
                     x + (x1 + 1) * scale - 1, y0 + bar + (y1 + 1) * scale - 1],
                    outline=(120, 220, 160))
        d.rectangle([x, y0, x + cell - 1, y0 + bar + cell - 1], outline=(58, 52, 78))

    # 下排：差异图
    for i, st in enumerate(stats):
        a = arr_of(imgs[i])
        j = (i + 1) % n
        b = shift(arrs[j], bobs[i] - bobs[j])  # 消除整体抬升，只看局部动作
        dim = Image.new("RGB", (SIZE, SIZE), tuple(PALETTE[C["bg"]]))
        dd = ImageDraw.Draw(dim)
        for y in range(SIZE):
            for x in range(SIZE):
                va, vb = a[y * SIZE + x], b[y * SIZE + x]
                if va == vb:
                    col = (26, 24, 38) if va in BG_IDX else (74, 70, 92)
                elif vb in BG_IDX:
                    col = (96, 160, 255)      # 消失
                elif va in BG_IDX:
                    col = (255, 96, 96)       # 新增
                else:
                    col = (255, 96, 96)       # 颜色改变也计为新增
                dd.point((x, y), fill=col)
        x = gap + i * (cell + gap)
        y0 = 46 + gap + bar + cell + gap
        d.rectangle([x, y0, x + cell - 1, y0 + bar - 1], fill=(36, 32, 52))
        label = f"{i}->{((i + 1) % n)}  {st['change_ratio'] * 100:.1f}%"
        d.text((x + 6, y0 + 4), label, fill=(150, 220, 255) if i < n - 1 else (255, 190, 120), font=small)
        canvas.paste(dim.resize((cell, cell), Image.NEAREST), (x, y0 + bar))
        d.rectangle([x, y0, x + cell - 1, y0 + bar + cell - 1], outline=(58, 52, 78))

    ok = report["verdict"]["pass"]
    lines = [
        (f"平均变化率 {report['avg_change_ratio'] * 100:.1f}%   "
         f"最大/最小 {report['max_change_ratio'] * 100:.1f}% / {report['min_change_ratio'] * 100:.1f}%   "
         f"闭合差(7->0) {report['closure_ratio'] * 100:.1f}%") if cjk else
        (f"avg delta {report['avg_change_ratio'] * 100:.1f}%   "
         f"max/min {report['max_change_ratio'] * 100:.1f}% / {report['min_change_ratio'] * 100:.1f}%   "
         f"closure(7->0) {report['closure_ratio'] * 100:.1f}%"),
        (f"核心区错位 {report['core_total_changed']} px   静止区闪动 {report['flicker_core']} px   "
         f"体积波动 {report['volume_variation'] * 100:.1f}%   判定：{'通过' if ok else '需修正'}") if cjk else
        (f"core drift {report['core_total_changed']} px   flicker {report['flicker_core']} px   "
         f"volume var {report['volume_variation'] * 100:.1f}%   verdict: {'PASS' if ok else 'FIX'}"),
        "绿框 = 稳定核心区（按整体抬升对齐后应零变化）；橙标 = 循环闭合帧" if cjk else
        "green box = stable core (zero drift after bob alignment); orange label = loop closure",
    ]
    for j, line in enumerate(lines):
        d.text((14, H - 68 + j * 22), line,
               fill=(120, 226, 164) if (j == 1 and ok) else (176, 170, 200), font=small)
    canvas.save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--examples", default="examples")
    ap.add_argument("--out", default="examples")
    ap.add_argument("--frames", type=int, default=8)
    args = ap.parse_args()

    mpath = os.path.join(args.examples, "manifest.json")
    bobs = [0] * args.frames
    if os.path.exists(mpath):
        with open(mpath, encoding="utf-8") as f:
            bobs = [m["bob"] for m in json.load(f)["meta"]][:args.frames]

    imgs, _ = build_frames(args.frames)
    arrs = [arr_of(im) for im in imgs]

    stats = []
    for i in range(args.frames):
        j = (i + 1) % args.frames
        aligned = shift(arrs[j], bobs[i] - bobs[j])
        st = diff_stats(arrs[i], arrs[j], aligned)
        st["pair"] = f"{i}->{j}"
        st["global_shift_px"] = abs(bobs[j] - bobs[i])
        stats.append(st)

    ratios = [s["change_ratio"] for s in stats]
    volumes = [sum(1 for v in a if v not in BG_IDX) for a in arrs]
    vol_var = (max(volumes) - min(volumes)) / max(sum(volumes) / len(volumes), 1)
    core_total = sum(s["core_changed_px"] for s in stats)
    flick = flicker_count(arrs, bobs, "core")

    report = {
        "frames": args.frames,
        "per_pair": stats,
        "avg_change_ratio": round(sum(ratios) / len(ratios), 4),
        "max_change_ratio": round(max(ratios), 4),
        "min_change_ratio": round(min(ratios), 4),
        "closure_ratio": ratios[-1],
        "core_total_changed": core_total,
        "flicker_core": flick,
        "volume_min": min(volumes),
        "volume_max": max(volumes),
        "volume_variation": round(vol_var, 4),
        "verdict": {
            "pass": (flick == 0 and vol_var < 0.08 and
                     max(ratios) / max(min(ratios), 1e-6) < 2.0 and
                     ratios[-1] < max(ratios[:-1]) * 1.35 and
                     ratios[-1] > 0.6 * (sum(ratios) / len(ratios))),
            "rules": [
                "静止核心区零闪动（按整体抬升对齐后）",
                "角色体积波动 < 8%（32x32 下阶梯斜线固有面积抖动）",
                "对齐后相邻帧变化率最大/最小 < 2.0（保留 easing 疏密）",
                "闭合帧变化率落在 [0.6×均值, 1.35×普通帧最大值] 区间",
                "整体 1px 抬升单独记为 global_shift_px，不计入不连贯",
            ],
        },
    }
    report["global_shift_pairs"] = [s["pair"] for s in stats if s["global_shift_px"]]
    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "coherence_report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    render_check(imgs, stats, report, os.path.join(args.out, "coherence_check.png"), bobs)

    print(f"[{'PASS' if report['verdict']['pass'] else 'FIX'}] "
          f"avg={report['avg_change_ratio']*100:.1f}% "
          f"closure={report['closure_ratio']*100:.1f}% "
          f"core_drift={core_total}px flicker={flick}px vol_var={vol_var*100:.1f}%")
    for s in stats:
        print(f"  {s['pair']:>6}  delta={s['change_ratio']*100:5.1f}%  core={s['core_changed_px']}px")


if __name__ == "__main__":
    main()
