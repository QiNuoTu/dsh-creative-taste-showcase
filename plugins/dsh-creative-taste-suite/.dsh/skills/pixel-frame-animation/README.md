# 像素画帧动画 · 连贯审美技能包

一套能**直接跑通**的像素动画制作 + 质检方案：参数化渲染 8 帧奔跑循环，
用五项量化指标证明它「连贯」，再配一个单文件审片台逐帧复核。

不靠玄学审美，靠红线清单 + 可复现的数字。

---

## 快速开始

依赖只有 Pillow：

```bash
pip install Pillow

python scripts/render_frames.py --out examples --frames 8 --scale 8 --duration 110
python scripts/check_coherence.py --examples examples --out examples
python scripts/make_preview.py --examples examples --out examples/preview.html
```

看到 `[PASS]` 就说明这段动画通过了全部连贯性检查。
`examples/preview.html` 双击即可打开，帧图已内嵌，离线可用。

## 产物

| 文件 | 内容 |
|---|---|
| `frames/frame_00.png … 07.png` | 32×32 原始帧，P 模式固定调色板，可继续手改 |
| `pixel_run.gif` | 8 帧循环动图，110ms/帧，×10 NEAREST |
| `pixel_run_sheet.png` | 4×2 精灵表，×8 放大，每格带帧号 |
| `coherence_check.png` | 上排原帧（绿框=稳定核心区）/ 下排对齐后差异（红新增·蓝消失·灰静止） |
| `coherence_report.json` | 逐对指标 + 判定规则 |
| `preview.html` | 播放 / 暂停 / 调速 / 逐帧 / 洋葱皮，单文件自包含 |
| `manifest.json` | 每帧相位、摆幅、抬升量、披风段坐标 |

## 本示例的实测结果

```
[PASS] avg=24.1%  closure=22.6%  core_drift=0px  flicker=0px  vol_var=7.6%
  0→1 25.1%   1→2 23.6%   2→3 30.5%   3→4 30.8%
  4→5 20.3%   5→6 21.8%   6→7 17.8%   7→0 22.6%   ← 闭合帧落在区间中段
```

八对相邻帧的变化率全部落在 **17.8%~30.8%**（最大/最小 = 1.73），
头与躯干的核心区**零错位、零闪动**，角色体积波动 7.6%。
差异图里灰色稳定区占主体，红蓝只出现在四肢、手和披风末端 —— 这就是「连贯」长什么样。

一个值得记住的对照：如果**不把整体 1px 抬升对齐**就直接比两帧，
平均变化率会虚高到 44.7%、最大/最小冲到 3.0，看起来像动画崩了；
其实动画没变，只是比较口径错了。详见 `references/coherence.md` 第 1 节。

## 改成你自己的动画

1. **换角色**：改 `scripts/render_frames.py` 的 `build_parts()`。
   部件就是 `(layer, x, y, w, h, 颜色索引)` 元组，按 layer 从小到大叠放；
   轮廓由「实体像素四邻域 − 实体像素」自动求出，加部件不用手描边。
2. **换动作**：改顶部的 `SWING / BOB / WAVE` 三张整数表。
   硬规则：每步 ≤1px、末项→首项步长等于普通步长、周期内变化量累加为 0。
3. **换配色**：改 `PALETTE`。每种材质留 3 档色阶（亮 / 主 / 暗），全片共用一张表。
4. **换尺寸**：改 `SIZE`，同步调整 `build_parts()` 里的坐标与 `check_coherence.py` 的 `CORE`。
5. **检查已有帧**：把外部工具导出的帧放进 `frames/`（同尺寸、同调色板），
   直接跑 `check_coherence.py`；有整体抬升就把每帧 `bob` 写进 `manifest.json`。

## 两份规范

- `references/aesthetics.md` — 网格纯净、固定调色板、色阶、外轮廓与剪影、色块语言、展示规范、红线清单。
- `references/coherence.md` — 两种位移分离、离散关键帧表、动作组织四规则、五项指标与阈值、差异图读法、排错表。

## 目录

```
pixel-frame-animation/
├── SKILL.md                    技能定义、工作流、硬约束、验收清单
├── README.md                   本文件
├── references/{aesthetics,coherence}.md
├── scripts/{render_frames,check_coherence,make_preview}.py
└── examples/                   完整可运行示例产物
```
