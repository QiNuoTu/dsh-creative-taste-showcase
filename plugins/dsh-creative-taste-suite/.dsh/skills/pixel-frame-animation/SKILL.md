---
name: pixel-frame-animation
description: 生成或评审「像素画帧动画」，用一套可量化的连贯性指标 + 像素审美红线，保证帧与帧之间不断裂、循环首尾闭合、画风统一。当用户要求制作像素动画 / sprite sheet / 跑步循环 / GIF 动图，或抱怨动画「卡、抖、跳帧、不连贯、画风崩」时使用。
trigger:
  - 像素画帧动画 / pixel animation / sprite sheet / 精灵表
  - 跑步循环 / 走路循环 / 待机呼吸 / 帧动画 GIF
  - 连贯 / 不卡顿 / 首尾闭合 / 帧间抖动 / 像素抖动
  - 像素审美 / 调色板 / 描边 / 洋葱皮检查
---

# 像素画帧动画 · 连贯与审美

## 这个技能解决什么

像素动画翻车几乎从不因为「画得不好看」，而因为**帧与帧之间的关系没被设计**：
某一帧突然跨 2px、整体抬升被误当成抖动、循环第 7→0 帧动作消失、静止部件莫名闪一下、
披风和四肢同拍运动显得像纸板。本技能把「连贯」从感觉变成**五项可测指标**，把「审美」变成
**可逐条核对的红线**，并用参数化渲染器一次性产出动画、精灵表、检查图和报告。

## 何时使用

- 从零做一段像素循环动画（跑步 / 走路 / 待机 / 火焰 / 旗帜 / 史莱姆跳动）。
- 已有帧序列，要诊断「卡、抖、跳、循环咔一下」。
- 要交付 sprite sheet + GIF + 可复核的质检报告。

不适用：单张像素插画（无需帧间关系）、高清插画的逐帧动画、3D 渲染。

## 输入 / 输出

| 输入 | 输出 |
|---|---|
| 帧数（默认 8）、画布（默认 32×32）、角色部件描述、调色板 | `frames/frame_*.png` 原始 1x 帧 |
| 运动节奏（关键帧表） | `pixel_run.gif` 循环动图 |
| 可选：已有帧序列（交给检查器） | `pixel_run_sheet.png` 带帧号精灵表 |
| | `coherence_check.png` 上帧/下差异可视化 |
| | `coherence_report.json` 五项指标 + 判定 |
| | `preview.html` 单文件交互播放器（逐帧 / 调速 / 洋葱皮） |
| | `manifest.json` 每帧相位、摆幅、抬升量 |

## 工作流（五步，不可跳步）

1. **定美术基线** — 先锁死画布、固定调色板、1px 外轮廓规则、光源方向。见 `references/aesthetics.md`。
   调色板一旦定下，整段动画不许换表，也不许逐帧自适应量化。
2. **写离散关键帧表** — 用整数表（如 `SWING = [0,1,2,1,0,-1,-2,-1]`）驱动运动，
   **不要用 `round(sin(...))` 逐帧量化**：取整边界会让某帧跨 2px、某帧原地不动，节奏立刻发飘。
   所有表必须满足「每步 ≤1px」且「末帧→首帧的步长 = 普通步长」。
3. **参数化渲染** — 角色拆成部件矩形，按 layer 叠放；轮廓用「实体像素四邻域 − 实体像素」自动求外缘，
   只描边不脏内部。运行 `scripts/render_frames.py`。
4. **量化检查** — 运行 `scripts/check_coherence.py`。核心动作：**先把整体抬升对齐，再比较局部变化**。
   不通过就回到第 2 步改表，不要靠肉眼「感觉还行」。
5. **交付与复核** — 生成 `preview.html`，用洋葱皮逐帧走一遍；报告里所有指标必须可复现。

## 硬约束

**审美红线**（详见 aesthetics.md）
- 整数坐标、NEAREST 整数倍放大；禁止抗锯齿、模糊、旋转插值、半透明混色。
- 一张固定调色板走完全片；每种材质 3 档色阶（亮 / 主 / 暗），光源统一左上。
- 只描 1px 外轮廓，内部不描线；剪影压成 1bit 仍能读出动作。
- 禁止孤立单像素、1px 毛刺、逐帧颜色漂移、抖动图案爬行。

**连贯红线**（详见 coherence.md）
- 必须区分「整体位移 global shift」与「局部动作 local motion」，主指标一律用对齐后数据。
- 静止核心区（头 / 躯干中心）对齐后**零变化、零闪动**。
- 循环闭合帧的变化率要落在普通帧区间内，不能是「几乎没有动作」的一帧。
- 相邻帧变化率最大/最小 < 2.0；角色体积波动 < 8%。

## 脚本

```bash
python scripts/render_frames.py --out examples --frames 8 --scale 8 --duration 110
python scripts/check_coherence.py --examples examples --out examples
python scripts/make_preview.py --examples examples --out examples/preview.html
```

`render_frames.py` 是**模板**不是黑盒：换掉 `build_parts()` 里的部件就是另一个角色；
换掉 `SWING / BOB / WAVE` 就是另一种动作。`check_coherence.py` 直接吃 `frames/`，
所以也能检查手绘或别的工具导出的帧序列（此时需自备 `bobs`，或把 `--frames` 对齐）。

## 验收清单

- [ ] 8 帧首尾闭合，`preview.html` 循环播放看不到「咔一下」
- [ ] `coherence_report.json` 判定 `pass: true`
- [ ] 核心区错位 0px、静止区闪动 0px
- [ ] 体积波动 < 8%，相邻帧变化率最大/最小 < 2.0
- [ ] GIF 全程同一张调色板，放大后边缘硬朗无糊边
- [ ] 精灵表每格带帧号，1x 原帧可继续编辑

## 目录

```
pixel-frame-animation/
├── SKILL.md
├── README.md
├── references/
│   ├── aesthetics.md       # 像素审美规范 + 红线清单
│   └── coherence.md        # 帧间连贯方法论 + 指标 + 排错表
├── scripts/
│   ├── render_frames.py    # 参数化渲染 + GIF + 精灵表
│   ├── check_coherence.py  # 五项量化检查 + 差异可视化
│   └── make_preview.py     # 单文件交互播放器（帧内嵌 base64）
└── examples/               # 8 帧奔跑循环完整产物，可直接跑通
```
