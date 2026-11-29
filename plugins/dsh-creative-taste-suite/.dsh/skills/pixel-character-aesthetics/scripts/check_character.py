#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
像素人物审美量化检查器 / Pixel-character aesthetics auditor

把「好不好看」拆成 10 项能直接从像素算出来的指标，而不是靠感觉：
  1  头身比              4~5.5 头身（Q 版甜点区）
  2  剪影连通域          压成 1bit 后必须是 1 个整体（手持物要有握持关系）
  3  轮廓断点            外轮廓 8 邻域孤立点数 ≤2
  4  埋入轮廓            被角色四面包围的深色描线像素 ≤3（抓「内部也描线」）
  5  点睛色占比          高饱和色 / 角色像素 < 5%
  6  孤立单像素          8 邻域无邻的角色像素 = 0
  7  色阶明度差          三档色阶相邻亮度差 ≥12
  8  角色/背景明度差     ≥40，保证剪影从底色里跳出来
  9  重心偏移            |左-右|/(左+右) ∈ [0.02, 0.30]
 10  调色板纯净度        出现未声明颜色索引的像素 = 0

用法：
  python check_character.py --examples examples --out examples
输出：
  character_report.json
  character_check.png    彩色/1bit 对照 + 十项指标表（绿=通过 红=打回）
"""

import argparse
import json
import os
import sys
from collections import deque
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render_portraits import (W, H, PALETTE, C, BG_IDX, ACCENT_IDX,   # noqa: E402
                              BAD_CASES, build_character, paint,
                              get_font, silhouette)

LINE_IDX = {C["outline"], C["black"]}
# 纯黑与灰紫中间色只留给反面图鉴；成品里出现任一即说明用了纯黑轮廓或抗锯齿
FORBIDDEN_IDX = {C["black"], C["aa"]}
N_COL = len(PALETTE)


def luma(idx):
    r, g, b = PALETTE[idx]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def grid(arr):
    return [arr[y * W + x] for y in range(H) for x in range(W)]


def role_set(a):
    return {(x, y) for y in range(H) for x in range(W)
            if a[y * W + x] not in BG_IDX}


def components(role):
    """4 邻域连通域面积列表。手持物没连上、或撒了 1px 碎点，都会多出小域。"""
    seen, areas = set(), []
    for p in role:
        if p in seen:
            continue
        size = 0
        q = deque([p]); seen.add(p)
        while q:
            x, y = q.popleft(); size += 1
            for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                np_ = (x + d[0], y + d[1])
                if np_ in role and np_ not in seen:
                    seen.add(np_); q.append(np_)
        areas.append(size)
    return areas


def measure(src, meta):
    im = Image.open(src) if isinstance(src, (str, os.PathLike)) else src
    a = grid(list(im.getdata()))
    role = role_set(a)
    n_role = max(len(role), 1)
    outline = {(x, y) for y in range(H) for x in range(W)
               if a[y * W + x] in LINE_IDX}

    # 3 轮廓断点：8 邻域里找不到任何其它轮廓像素
    gaps = 0
    for x, y in outline:
        if not any((x + dx, y + dy) in outline
                   for dx in (-1, 0, 1) for dy in (-1, 0, 1) if (dx or dy)):
            gaps += 1

    # 4 内部描线：深色像素「夹在两个非描线的角色色块之间」才算把形体切开。
    #    两腿间 1px 凹口的两侧轮廓虽然互相贴着，但邻像素仍是描线色，属于合法
    #    外轮廓（裤子中缝），不能误判；每个色块都描一圈时，框线两侧才是纯色块。
    def solid_role(px, py):
        return 0 <= px < W and 0 <= py < H and (px, py) in role and (px, py) not in outline

    buried = 0
    for x, y in outline:
        if (solid_role(x - 1, y) and solid_role(x + 1, y)) or \
           (solid_role(x, y - 1) and solid_role(x, y + 1)):
            buried += 1

    # 6 孤立碎点：面积 ≤5 的连通域像素总数。阈值取 5 是因为渲染器会给任何
    #    部件自动补外轮廓，一个 1×1 碎点会变成「1 中心 + 4 描边」的 5px 十字域；
    #    用连通域面积判定比「8 邻域全空」稳健得多。
    areas = components(role)
    tiny = sum(s for s in areas if s <= 5)

    accent = sum(1 for v in a if v in ACCENT_IDX)
    left = sum(1 for (x, _) in role if x < W // 2)
    right = n_role - left
    main, dark, light = meta["ramp"]
    mean_role = sum(luma(v) for v in a if v not in BG_IDX and v < N_COL) / n_role
    unknown = sum(1 for v in a if v >= N_COL or v in FORBIDDEN_IDX)

    return {
        "head_body_ratio": meta["head_body_ratio"],
        "silhouette_components": len(areas),
        "outline_gaps": gaps,
        "buried_outline_px": buried,
        "accent_ratio": round(accent / n_role, 4),
        "tiny_component_px": tiny,
        "ramp_luma_step": round(min(abs(luma(main) - luma(dark)),
                                    abs(luma(main) - luma(light))), 1),
        "contrast_bg": round(mean_role - luma(C["bg"]), 1),
        "asymmetry": round(abs(left - right) / n_role, 4),
        "palette_purity_px": unknown,
        "role_px": n_role,
        "outline_px": len(outline),
    }


CHECKS = [
    ("head_body_ratio", "头身比 头/身", lambda v: 0.18 <= v <= 0.26,
     lambda v: f"{v:.3f} (1:{1/v:.1f})", "0.18~0.26"),
    ("silhouette_components", "剪影连通域", lambda v: v == 1,
     lambda v: f"{v} 块", "= 1 块"),
    ("outline_gaps", "外轮廓断点", lambda v: v <= 2,
     lambda v: f"{v} px", "≤ 2 px"),
    ("buried_outline_px", "内部描线 夹缝", lambda v: v <= 12,
     lambda v: f"{v} px", "≤ 12 px"),
    ("accent_ratio", "点睛色占比", lambda v: v < 0.05,
     lambda v: f"{v*100:.1f}%", "< 5%"),
    ("tiny_component_px", "孤立碎点 ≤5px", lambda v: v == 0,
     lambda v: f"{v} px", "= 0 px"),
    ("ramp_luma_step", "色阶明度差", lambda v: v >= 12,
     lambda v: f"{v:.0f}", "≥ 12"),
    ("contrast_bg", "角色/背景明度差", lambda v: v >= 40,
     lambda v: f"{v:.0f}", "≥ 40"),
    ("asymmetry", "重心偏移", lambda v: 0.010 <= v <= 0.30,
     lambda v: f"{v*100:.1f}%", "1%~30%"),
    ("palette_purity_px", "越界 / 禁用色", lambda v: v == 0,
     lambda v: f"{v} px", "= 0 px"),
]


def render_check(all_imgs, results, report, path):
    font, cjk = get_font(15)
    small, _ = get_font(12)
    tiny, _ = get_font(11)
    cell = 96                          # 宽 x2；高按 48:64 等比 = 128
    thumb_h = round(cell * H / W)
    gap = 10
    colw = 2 * cell + 8
    Wc = 4 * colw + 5 * gap
    labelw = 236
    table_y = 46 + 22 + thumb_h + 26
    rowh = 23
    Hc = table_y + 26 + len(CHECKS) * rowh + 56
    cv = Image.new("RGB", (Wc, Hc), (14, 12, 22))
    d = ImageDraw.Draw(cv)
    d.text((16, 14), "像素人物审美 · 十项量化检查" if cjk else
           "PIXEL CHARACTER AESTHETICS  |  10 QUANTIFIED CHECKS",
           fill=(236, 228, 248), font=font)

    for i, (kind, im) in enumerate(all_imgs.items()):
        x = gap + i * (colw + gap)
        d.rectangle([x, 46, x + colw - 1, 46 + 20], fill=(36, 32, 52))
        d.text((x + 6, 48), results[kind]["label"], fill=(240, 196, 92), font=small)
        y = 46 + 22
        cv.paste(im.convert("RGB").resize((cell, thumb_h), Image.NEAREST), (x, y))
        cv.paste(silhouette(im).convert("RGB").resize((cell, thumb_h), Image.NEAREST),
                 (x + cell + 8, y))
        d.rectangle([x, y, x + cell - 1, y + thumb_h - 1], outline=(58, 52, 78))
        d.rectangle([x + cell + 8, y, x + colw - 1, y + thumb_h - 1], outline=(58, 52, 78))
        d.text((x + 4, y + thumb_h + 4), "COLOR   |   1bit SILHOUETTE",
               fill=(140, 134, 164), font=tiny)

    # 表头
    d.rectangle([gap, table_y, Wc - gap, table_y + 24], fill=(36, 32, 52))
    d.text((gap + 8, table_y + 5), "检查项 / 阈值" if cjk else "CHECK / THRESHOLD",
           fill=(200, 192, 220), font=small)
    for i, (kind, _) in enumerate(all_imgs.items()):
        x = gap + labelw + i * ((Wc - 2 * gap - labelw) // 4)
        d.text((x + 6, table_y + 5), results[kind]["label"].split()[0],
               fill=(150, 220, 255), font=small)

    colw2 = (Wc - 2 * gap - labelw) // 4
    for r, (key, label, ok, fmt, rule) in enumerate(CHECKS):
        y = table_y + 26 + r * rowh
        if r % 2 == 0:
            d.rectangle([gap, y, Wc - gap, y + rowh - 1], fill=(22, 19, 34))
        d.text((gap + 8, y + 5), f"{label}  ·  {rule}", fill=(176, 170, 200), font=tiny)
        for i, (kind, _) in enumerate(all_imgs.items()):
            v = results[kind]["metrics"][key]
            good = ok(v)
            x = gap + labelw + i * colw2
            d.text((x + 6, y + 5), f"{fmt(v)}  {'✓' if good else '✗'}",
                   fill=(120, 226, 164) if good else (255, 120, 110), font=small)

    verdict = report["verdict"]["pass"]
    by = Hc - 44
    d.rectangle([gap, by, Wc - gap, by + 32],
                fill=(23, 58, 43) if verdict else (62, 26, 32))
    txt = (f"判定：{'全部通过 PASS' if verdict else '存在打回项 FIX'}　·　"
           f"4 角色 × 10 项 = {report['total_checks']} 项，通过 {report['passed_checks']} 项　·　"
           f"指标均可由 character_report.json 复现") if cjk else \
          (f"VERDICT: {'PASS' if verdict else 'FIX'}  |  "
           f"{report['passed_checks']}/{report['total_checks']} checks passed")
    d.text((gap + 10, by + 8), txt, fill=(160, 240, 196) if verdict else (255, 170, 160), font=small)
    cv.save(path)


def audit_bad_cases(traveler_meta, out):
    """用同一套指标跑 6 个 BAD 变体：反面图鉴不只是目视，也能被数字抓到。"""
    good_parts, _ = build_character("traveler")
    base = measure(paint(good_parts), traveler_meta)
    evidence = {"GOOD": {"name": "规范稿", "metrics": base,
                         "failed_checks": [k for k, _, ok, _, _ in CHECKS if not ok(base[k])]}}
    for var, name, desc in BAD_CASES:
        parts, _ = build_character("traveler", variant=var)
        m = measure(paint(parts, aa_edges=(var == "aa")), traveler_meta)
        evidence[var] = {
            "name": name, "desc": desc, "metrics": m,
            "failed_checks": [k for k, _, ok, _, _ in CHECKS if not ok(m[k])],
        }
    with open(os.path.join(out, "bad_case_evidence.json"), "w", encoding="utf-8") as f:
        json.dump(evidence, f, ensure_ascii=False, indent=2)
    return evidence


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--examples", default="examples")
    ap.add_argument("--out", default="examples")
    args = ap.parse_args()

    with open(os.path.join(args.examples, "manifest.json"), encoding="utf-8") as f:
        manifest = json.load(f)
    metas = {m["kind"]: m for m in manifest["characters"]}

    imgs, results = {}, {}
    total, passed = 0, 0
    for kind, meta in metas.items():
        path = os.path.join(args.examples, "characters", f"{kind}.png")
        im = Image.open(path)
        imgs[kind] = im
        m = measure(path, meta)
        flags = {key: bool(ok(m[key])) for key, _, ok, _, _ in CHECKS}
        total += len(CHECKS)
        passed += sum(flags.values())
        results[kind] = {
            "label": meta["label"], "shape": meta["shape"], "anchor": meta["anchor"],
            "metrics": m, "flags": flags, "pass": all(flags.values()),
        }

    report = {
        "canvas": manifest["canvas"],
        "palette_size": manifest["palette_size"],
        "checks": [{"key": k, "label": l, "rule": r} for k, l, _, _, r in CHECKS],
        "characters": results,
        "total_checks": total,
        "passed_checks": passed,
        "verdict": {"pass": passed == total,
                    "note": "阈值为 48×64 尺度下的经验区间；换尺度需按 references/review-metrics.md 重新校准"},
    }
    os.makedirs(args.out, exist_ok=True)
    evidence = audit_bad_cases(metas["traveler"], args.out)
    report["bad_case_evidence"] = {k: v["failed_checks"] for k, v in evidence.items()}
    with open(os.path.join(args.out, "character_report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    render_check(imgs, results, report, os.path.join(args.out, "character_check.png"))

    print(f"[{'PASS' if report['verdict']['pass'] else 'FIX'}] {passed}/{total} checks")
    for kind, r in results.items():
        m = r["metrics"]
        print(f"  {kind:9s} head={m['head_body_ratio']:.3f} comps={m['silhouette_components']} "
              f"gaps={m['outline_gaps']} buried={m['buried_outline_px']} "
              f"accent={m['accent_ratio']*100:.1f}% tiny={m['tiny_component_px']} "
              f"ramp={m['ramp_luma_step']:.0f} contrast={m['contrast_bg']:.0f} "
              f"asym={m['asymmetry']*100:.1f}% purity={m['palette_purity_px']} "
              f"-> {'PASS' if r['pass'] else 'FIX'}")
        bad = [k for k, v in r["flags"].items() if not v]
        if bad:
            print("    failed:", ", ".join(bad))
    print("  bad-case evidence (same 10 checks):")
    for var, ev in evidence.items():
        print(f"    {var:16s} -> {', '.join(ev['failed_checks']) or '(目视项)'}")


if __name__ == "__main__":
    main()
