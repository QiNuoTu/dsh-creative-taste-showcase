# pixel-art-taste · 自绘像素画美学技能包

一个给 AI 编码 Agent 用的 **SKILL.md 技能包**：把逐像素代码绘制的审美判断，变成可写下来、可机械检查、可跨会话复用的约束。

它不教"怎么画出好看的像素图"，解决的是代码生成像素画特有的翻车——**没有网格纪律**：把高清图降采样当像素画、双线性缩放糊出半透明边、色板随手写几十个中间色、明暗只靠加黑加白、斜线阶梯忽 1 忽 3、满地孤立噪点、32×32 直接拉到 37px。核心主张是：**像素不是"低分辨率的图"，是"每个格子都要负责任的图"。**

**适用范围**：`set_px` / 字符网格 / 索引色板 / 1:1 原生分辨率输出。不覆盖 AI 文生图、位图降采样、滤镜式"像素化"后期、Aseprite 完整工作流。

**四件套关系**（共用《雾邮局》v0.1 世界观与同一张黄金样本）：

| 宪法 | 技能包 | 管什么 |
|---|---|---|
| `ART_BIBLE.md` | `game-dev-taste` | 画面 |
| `AUDIO_BIBLE.md` | `procedural-audio-taste` | 声音 |
| `SVG_BIBLE.md` | `hand-drawn-svg-taste` | 自绘矢量 |
| `PIXEL_BIBLE.md` | 本包 | 自绘像素 |

像素侧从 `ART_BIBLE.md` 的 16 色有限色板收敛到 8 色，是同一条规则的更严版本。`assets/golden-sprite.png` 是一张真渲染出来的 32×32 索引 PNG，配套 `golden-sprite.preview.png` 可直接打开看。

## 适用环境

- **DeepSeek Harness（DSH）**：`~/.dsh/skills/pixel-art-taste/SKILL.md`
- 项目级：`<项目根>/.dsh/skills/pixel-art-taste/SKILL.md`
- 任何支持 Agent Skill 格式（YAML frontmatter + `SKILL.md` + `references/`）的编码 Agent 均可直接使用

纯 Markdown + 两个零依赖 Node 校验脚本 + 一个渲染脚本（需 Pillow，仅生成示例时用）+ 真 PNG 产物。**不联网、不改宿主源码、删目录即卸载**；日常使用只需要两个 `.mjs`，不需要 Python。

## 安装

```bash
mkdir -p ~/.dsh/skills/pixel-art-taste
cp -r /path/to/pixel-art-taste/* ~/.dsh/skills/pixel-art-taste/
# 重启 dsh web
```

验证是否加载：新会话问「画一套 32×32 的像素图标」，模型应先报像素家族、色板上限、ramp 与阶梯比，而不是直接开始写绘制代码。

## 目录结构

```
pixel-art-taste/
├── SKILL.md                                  主入口：原则、六步工作流、渐进式披露表
├── README.md                                 本文件
├── references/
│   ├── pixel-style-families.md                9 个像素家族 + 与视觉家族对齐 + S/M/L 三档密度
│   ├── palette-and-color.md                  色板纪律、ramp、hue shifting、Bayer 抖动
│   ├── grid-and-linework.md                  格/线/簇三维、2:1 干净斜线、孤立像素、选择性描边
│   ├── pixel-bible-template.md               可直接填写的像素宪法模板
│   ├── sprites-tiles-and-animation.md        剪影同场检查、tile 接缝、帧节奏、整数格形变
│   ├── engineering-and-export.md             整数倍 nearest、索引 PNG、禁 chunk、CSS/引擎设置
│   └── anti-slop-pixel-checklist.md          AI 味 14 症状、五维评分、交付前硬性自检
├── assets/
│   ├── example-pixel-bible.md                一份填好的完整示例（《雾邮局》v0.1）
│   ├── golden-sprite.json                    32×32 字符网格快照（可读的源）
│   ├── golden-sprite.png                     1:1 索引 PNG（8 色 + tRNS）
│   ├── golden-sprite.preview.png             8× nearest 预览 + 色板条
│   └── golden-sprite.params.json             色板 / ramp / 抖动 / 4 轮迭代记录
└── scripts/
    ├── render-sprite.py                      逐像素绘制原语 → PNG / 网格快照 / 预览
    ├── check-pixel-bible.mjs                 PIXEL_BIBLE.md 机械校验
    └── check-pixel.mjs                       真实 PNG 像素校验（自带零依赖 PNG 解码器）
```

## 工作流（六步，不许跳步）

1. **定像素家族** → 报出家族 + 情绪层 + 对应视觉家族 + 选型依据，等确认
2. **写 PIXEL_BIBLE.md** → 格 / 线 / 簇三维、色板 HEX 与 ramp、阶梯比、抖动、剪影、帧与导出全给数值
3. **跑校验** → `node scripts/check-pixel-bible.mjs ./PIXEL_BIBLE.md`，FAIL 就补齐
4. **出黄金精灵** → 用 `set_px` / `stepped_line` / `bayer_row` 原语逐像素摆，再跑 `node scripts/check-pixel.mjs assets/golden-sprite.png`
5. **成套 + 同场检查** → 精灵 / 图块 / 动画帧放进同一场景、同一整数倍并排
6. **交付验收** → 1:1 / 2× / 4× + 剪影 + 单色 + 暗底 + 翻转逐条勾选

## 校验脚本

```bash
# 规范层：PASS 才允许摆第一个像素
node scripts/check-pixel-bible.mjs ./PIXEL_BIBLE.md

# 文件层：检查真实 PNG 像素；可一次传多个，可接 CI / pre-commit
node scripts/check-pixel.mjs assets/golden-sprite.png --spec assets/golden-sprite.params.json
node scripts/check-pixel.mjs dist/*.png --spec assets/golden-sprite.params.json
```

`check-pixel.mjs` 自带轻量 PNG 解码器（8-bit、color type 0/2/3/4/6、filter 0–4），零依赖，检查：

- chunk 清洁度（禁 `iCCP` / `gAMA` / `cHRM` / `sRGB` / 文本元数据）
- 尺寸必须是声明网格的整数倍且横纵同倍
- 唯一颜色数 ≤ 上限，且**每个颜色都必须属于声明色板**（一招挡住降采样、插值、有损压缩）
- 无 `#000` / `#fff`；**alpha 只能是 0 或 255**（挡住抗锯齿半透明边）
- **孤立像素四邻扫描 = 0**
- 放大版验证每个 N×N 块颜色单一（确认 nearest，而非双线性）
- 声明色板全部被使用；2×2 对角双拐角数量作软告警

**实测判别力**：1:1 黄金精灵 11 项全过；4× nearest 放大版全过；故意用双线性放大的版本被抓出 548 个中间色、475 个插值块、纯黑 `#000000`，返回 FAIL。两个脚本退出码 0 = PASS，1 = FAIL。

`render-sprite.py` 只在需要重新生成示例产物时运行（需 Pillow）：

```bash
python3 scripts/render-sprite.py
```

它演示了四个绘制原语 `px / rect / stepped_line(run=2) / bayer_row` 与"字符网格是源、PNG 是渲染结果"的组织方式；改色板只改 `PALETTE` 一处并整体重渲染。

## 触发词

自绘像素画、逐像素绘制、字符网格、精灵 sprite、tileset、有限色板、ramp 色阶、hue shifting、Bayer 抖动、有序抖动、1-bit 双色、8-bit / 16-bit / 高密度现代像素 / HD-2D / 等距像素、原生分辨率、整数倍 nearest、干净斜线、2:1 阶梯、孤立像素、像素簇、选择性描边、剪影可读性、tile 接缝、autotile、精灵动画帧、索引 PNG、tRNS、image-rendering: pixelated、像素画很脏 / 有噪点 / 像降采样 / 缩放后崩了 / AI 味重、PIXEL_BIBLE、成套验收。

## 设计取舍

- **规范优先于摆格子**：先锁像素家族与色板，禁止未定规范就挑颜色。
- **原生分辨率是唯一真源**：只在 1:1 创作，放大仅整数倍 nearest。放大图会骗人。
- **明暗靠换色相**：ramp 三阶，暗偏冷、亮偏暖，禁止纯加黑加白。
- **每个像素都要有邻居**：孤立点 = 0，簇 ≥2×2，抖动有序且只在过渡带。
- **能检查才叫规则**：形容词换成 px / 色数 / HEX / 阶梯比，两个机械脚本兜底。
- **S 档独立重画**：三档密度表分别定义，禁止等比缩小。
- **渐进式披露**：主文件只给概览，命中任务才加载对应 reference。

## 边界与许可

不管 Aseprite 等专业软件的完整工作流、引擎的图块与动画系统实现、图像压缩工具链、复杂逐帧手绘功底。像素画最终只能在 1:1 下拍板——**代码摆格子出草稿，人眼做成品**。

技能内文本、示例 PNG 与渲染脚本为原创整理，可自由修改用于个人或商业项目；风格家族与作品举例仅用于定位视觉坐标，不涉及任何商标资产或背书。

MIT。
