---
name: pixel-character-aesthetics
description: 设计或评审「像素画人物角色」，用形状语言、比例/细节预算、固定调色板与 10 项可量化指标，保证单帧人物剪影可读、配色有主次、造型不脏不糊。当用户要画像素角色 / 立绘 / 头像 / 职业设定 / sprite 人物，或抱怨人物「认不出是谁、立正呆板、五官糊、配色脏、边缘发糊」时使用。
trigger:
  - 像素人物 / 像素角色 / 像素立绘 / 像素头像 / sprite 人物
  - 角色设定 / 职业形象 / Q 版人物 / 头身比
  - 剪影 / 形状语言 / 视觉锚点 / 重心 / 立正呆板
  - 人物审美 / 配色脏 / 五官糊 / 描边脏 / 抗锯齿
  - 像素画审核 / 角色质检 / 调色板规范
---

# 像素画人物审美 · 造型与质检

## 这个技能解决什么

像素人物翻车几乎从不因为「颜色不够多」，而因为**外轮廓没被设计**：
压成 1bit 认不出职业、头身比和画布不匹配、五官塞满 6px 连成折线、
点睛色铺满全身、配饰飘在身体外、肩平腿齐像证件照、每个色块都描一圈黑框。
本技能把「好看」拆成**一套造型规则 + 10 项可从像素直接算出的指标**，
并用参数化渲染器一次性产出四个角色、剪影测试、反面图鉴和质检报告。

与 `pixel-frame-animation` 的分工：**本技能管单帧人物造型**，那个技能管帧与帧之间的连贯与循环闭合。
做动画人物时两个一起用：先这里把角色定死，再去那边拆关键帧表。

## 何时使用

- 从零设计像素角色 / 一组职业形象 / 头像立绘。
- 已有人物图，要诊断「认不出、呆板、糊、脏、发灰」。
- 要交付角色表 + 1bit 剪影测试 + 可复核的审美检查报告。

不适用：帧序列的连贯性与循环（→ `pixel-frame-animation`）、单张场景/道具插画、高清插画。

## 输入 / 输出

| 输入 | 输出 |
|---|---|
| 画布尺寸（默认 48×64）、头身比、角色数量 | `characters/*.png` 原始帧（P 模式固定调色板） |
| 形状语言 / 锚点 / 配色（写在 `PROFILES`） | `character_lineup.png` 四人对照 + 尺度退化演示 |
| 可选：外部人物帧 + `manifest.json` | `silhouette_test.png` 彩色 / 1bit 剪影对照 |
| | `anti_patterns.png` 1 个 GOOD + 6 个 BAD 反面图鉴 |
| | `character_check.png` 十项指标表（绿=通过 红=打回） |
| | `character_report.json` / `bad_case_evidence.json` |
| | `preview.html` 单文件四视图画廊，离线可用 |
| | `manifest.json` 每角色头身框、色阶、点睛色、锚点 |

## 工作流（五步，不可跳步）

1. **定尺度与比例** — 先按 `references/portrait-rules.md` 第 1 节选头身比和五官预算。
   48×64 用 4~5 头身（本例 4.7），只画双 1×2 竖眼 + 1px 鼻，**不画嘴、不画五指**。
2. **先做剪影，再做颜色** — 用方 / 尖 / 斜 / 圆四种形状语言区分身份；
   每角色只留一个视觉锚点且偏心放置；手持物加握持横条，保证 1bit 剪影是单一连通体。
3. **参数化渲染** — 角色拆成部件矩形按 layer 叠放；`ramp()` 一次给出三档色阶；
   轮廓由「实体像素四邻域 − 实体像素」自动求出，只描外缘。运行 `scripts/render_portraits.py`。
4. **量化检查** — 运行 `scripts/check_character.py`：10 项指标 × 每个角色，
   并用同一套指标把 6 个 BAD 变体逐项抓出来。不通过就回到第 1~2 步改设计，不要靠「感觉还行」。
5. **交付与复核** — 生成 `preview.html`，四个视图走一遍；把图放大 800%，
   只允许看到调色板里已有的颜色；找个人看 1bit 剪影猜职业。

## 硬约束

**造型红线**（详见 `references/portrait-rules.md`）
- 尺度决定细节预算：小尺寸必须主动省略，不能把大稿硬缩小。
- 剪影压成 1bit 仍能分辨身份；连通域必须 = 1。
- 每角色一个偏心锚点；点睛色 <5%；拒绝肩平腿齐的立正对称。
- 压在躯干之上的部件 layer 必须高于躯干，否则锚点会被吞掉。

**配色与网格红线**（详见 `references/palette-and-outline.md`）
- 一张固定调色板走完全组角色，禁止逐帧/逐角色自适应量化。
- 每种材质 3 档色阶，相邻明度差 ≥12；光源统一左上。
- 轮廓用偏冷深色，**只描外缘 1px**，内部不描线；禁用纯黑与中间灰紫色。
- 整数坐标、NEAREST 整数倍放大；禁止抗锯齿、模糊、半透明、任意角度旋转。

**质检红线**（详见 `references/review-metrics.md`）
- 10 项指标全部通过才算交付；阈值是 48×64 经验区间，换尺度必须重校准。
- 内部描线判据必须是「夹在两个非描线色块之间」，用「4 邻域全是角色」会把两腿凹口误报成 50+ px。
- 孤立碎点按面积 ≤5px 的连通域统计，不按 8 邻域空旷度。

## 脚本

```bash
python scripts/render_portraits.py --out examples --scale 5
python scripts/check_character.py --examples examples --out examples
python scripts/make_preview.py --examples examples --out examples/preview.html
```

`render_portraits.py` 是**模板**不是黑盒：改 `PROFILES` 加角色，改 `build_character()` 加部件与配饰，
改 `PALETTE` 换配色。`measure()` 既吃文件路径也吃 PIL 图像，所以检查器也能直接审外部图，
或在内存里批量跑变体（反面图鉴的证据就是这么来的）。

## 验收清单

- [ ] `character_report.json` → `verdict.pass == true`，40 项逐条对表
- [ ] 1bit 剪影能分辨四个身份，连通域全部 = 1
- [ ] 点睛色占比 <5%，角色/背景明度差 ≥40，色阶明度差 ≥12
- [ ] 内部描线 ≤12 px，孤立碎点 = 0，禁用色 = 0
- [ ] 800% 放大后只允许看到调色板里已有的颜色
- [ ] `bad_case_evidence.json` 里 6 个 BAD 变体各有对应失败项
- [ ] `preview.html` 可离线单文件打开，四视图无缺图

## 目录

```
pixel-character-aesthetics/
├── SKILL.md
├── README.md
├── references/
│   ├── portrait-rules.md        # 尺度/头身比、五官、形状语言、锚点、重心
│   ├── palette-and-outline.md   # 固定调色板、3 档色阶、点睛色、只描外缘
│   └── review-metrics.md        # 10 项指标、阈值、误报修复、排错表
├── scripts/
│   ├── render_portraits.py      # 参数化渲染 + 四人表 + 剪影 + 反面图鉴
│   ├── check_character.py       # 10 项量化检查 + BAD 证据审计
│   └── make_preview.py          # 单文件交互画廊
└── examples/                    # 完整可运行产物
```
