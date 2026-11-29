# 像素画人物审美技能包

一套能**直接跑通**的像素人物设计 + 质检方案：参数化渲染四个角色（骑士 / 法师 / 盗贼 / 旅人），
用十项量化指标证明它「剪影可读、配色有主次、造型不脏」，配 1bit 剪影测试、
六种反面图鉴和一个离线单文件画廊。

不靠玄学审美，靠造型规则 + 可复现的数字。

---

## 快速开始

依赖只有 Pillow：

```bash
pip install Pillow

python scripts/render_portraits.py --out examples --scale 5
python scripts/check_character.py --examples examples --out examples
python scripts/make_preview.py --examples examples --out examples/preview.html
```

看到 `[PASS] 40/40 checks` 就说明四个角色通过了全部审美检查。
`examples/preview.html` 双击即可打开，所有图片已内嵌，离线可用。

## 产物

| 文件 | 内容 |
|---|---|
| `characters/{knight,mage,rogue,traveler}.png` | 48×64 原始帧，P 模式固定调色板，可继续手改 |
| `character_lineup.png` | 四人对照 + 形状语言标注 + 48/24/12px 尺度退化演示 |
| `silhouette_test.png` | 彩色 / 1bit 纯白剪影上下对照 |
| `anti_patterns.png` | 1 个 GOOD + 6 个 BAD 反面图鉴 |
| `character_check.png` | 彩色/剪影缩略图 + 十项指标表（绿=通过 红=打回） |
| `character_report.json` | 4 角色 × 10 项指标 + 判定规则 |
| `bad_case_evidence.json` | 同一套指标跑 6 个 BAD 变体的量化证据 |
| `preview.html` | 四视图画廊：对照 / 剪影 / 反面图鉴 / 指标报告，单文件自包含 |
| `manifest.json` | 每角色头身框、色阶索引、点睛色、锚点、头身比 |

## 本示例的实测结果

```
[PASS] 40/40 checks
  knight    head=0.212 comps=1 gaps=0 buried=8 accent=1.4% tiny=0 ramp=38 contrast=83 asym=1.4% purity=0
  mage      head=0.212 comps=1 gaps=0 buried=9 accent=1.7% tiny=0 ramp=33 contrast=60 asym=14.9% purity=0
  rogue     head=0.212 comps=1 gaps=0 buried=9 accent=2.4% tiny=0 ramp=34 contrast=64 asym=2.7% purity=0
  traveler  head=0.212 comps=1 gaps=0 buried=8 accent=0.5% tiny=0 ramp=34 contrast=66 asym=5.3% purity=0
```

十项：头身比、剪影连通域、外轮廓断点、内部描线、点睛色占比、孤立碎点、
色阶明度差、角色/背景明度差、重心偏移、越界/禁用色。

反面图鉴里的六个错误也都有数字兜底，不是靠肉眼说说：

| 变体 | 触发的失败项 | 关键数字 |
|---|---|---|
| 抗锯齿中间色 | 越界 / 禁用色 | 217 px |
| 内部也描线 | 内部描线、明度差、禁用色 | 内部描线 43 px（规范稿 8） |
| 完全对称立正 | 内部描线、重心偏移 | 重心偏移 0.35%（规范稿 5.3%） |
| 点睛色滥用 | 点睛色占比 | 29.2%（规范稿 0.5%） |
| 五官塞满 | 内部描线 | 13 px（规范稿 8） |
| 孤立单像素 | 剪影连通域、孤立碎点 | 连通域 5 块（规范稿 1） |

一个值得记住的踩坑：判定「内部描线」时，如果简单用「轮廓像素四周都是角色像素」，
两腿之间 1px 凹口的两侧轮廓会被大量误报成 50~88 px。改成「夹在两个**非描线**色块之间」后，
规范稿只剩 8~9 px（眼睛这类有语义的点）。判定口径错了，指标会反过来冤枉好稿子 ——
详见 `references/review-metrics.md` 第 3 节。

## 改成你自己的角色

1. **加角色**：在 `scripts/render_portraits.py` 的 `PROFILES` 里加一项，
   声明 `shape / anchor / ramp / shoulder / hat / gear` 等，渲染与检查会自动带上它。
2. **改造型**：改 `build_character()` 里的部件。部件就是
   `(layer, x, y, w, h, 颜色索引)` 元组，按 layer 从小到大叠放；轮廓自动求外缘，加部件不用手描边。
3. **换配色**：改 `PALETTE`。每种材质留 3 档色阶，点睛色单独一组，全组角色共用一张表。
4. **换尺度**：改 `W, H` 与 `base_body()`；**阈值必须重新校准**（十项里多数是 48×64 经验区间）。
5. **检查外部图**：把同尺寸、同调色板的 PNG 放进 `characters/`，在 `manifest.json` 里
   为每个角色声明 `ramp / accent_indices / head_body_ratio` 等，直接跑 `check_character.py`。

## 两份规范 + 一份指标说明

- `references/portrait-rules.md` — 尺度与头身比、五官语法、方/尖/斜/圆形状语言、单侧锚点、重心。
- `references/palette-and-outline.md` — 固定调色板、三档色阶、点睛色 <5%、明度分离、只描外缘、网格纯净。
- `references/review-metrics.md` — 十项指标定义与阈值、反面图鉴证据、三个判据口径的误报修复、排错表。

## 与动画技能的配合

`pixel-frame-animation` 管**帧与帧之间**的连贯、循环闭合与节奏；本技能管**单帧人物**站得住。
做动画人物时先在这里把角色造型定死（剪影、配色、锚点），再把角色搬去那边拆关键帧表，
两边共用「一张固定调色板 + 只描外缘 + NEAREST」这套底层红线。

## 目录

```
pixel-character-aesthetics/
├── SKILL.md                    技能定义、工作流、硬约束、验收清单
├── README.md                   本文件
├── references/{portrait-rules,palette-and-outline,review-metrics}.md
├── scripts/{render_portraits,check_character,make_preview}.py
└── examples/                   完整可运行示例产物
```
