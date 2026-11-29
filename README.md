<div align="center">

![Creative Taste Suite 项目图标：暖灯与六色组件](icon.png)

# Creative Taste Suite

**六个游戏审美技能 · 十二个可复核展示 · 一套可直接安装的插件源码 · 一个真实游戏作品**

![DSH 0.2.2](https://img.shields.io/badge/DSH-0.2.2%2B-2ea44f) ![Host plugin](https://img.shields.io/badge/type-Host%20plugin-6f42c1) ![16 colors](https://img.shields.io/badge/palette-16%20colors-E8B84B) ![Seed 42](https://img.shields.io/badge/audio-seed%2042-7DB2BB) ![License MIT](https://img.shields.io/badge/license-MIT-green)

[English README](README_EN.md)

> 让模型先锁定风格家族、色板和声音家族，再动手写第一行渲染代码或振荡器。  
> 所有规则都写成能机器检查的数值，而不是空泛形容词。

</div>

---

## ▶ 在线试玩

[**进入《雾灯守卫 Lantern Survivor》**](https://qinuotu.github.io/dsh-pixel-creative-taste-suite/game/lantern-warden.html) · [GitHub Pages 首页](https://qinuotu.github.io/dsh-pixel-creative-taste-suite/)

<div align="center">
  <img src="screenshots/02-gameplay.png" alt="雾灯守卫实机战斗" width="860">
</div>

---

## 这是什么

这是 DeepSeek Harness 的一个本地插件包，把六个原本分散的审美技能合并成 **一个 bundle、六个可独立开关的组件**。每个组件在插件页里有自己的设置页，改完的值会注入对应技能正文，跨会话不漂移。

> **先说清楚**：这套技能主要给**文本模型**用，不是让模型自动变出好看的美术。文本模型通常不爱画画，所以许愿时要把想要的画风、要画什么、画面里有哪些东西说清楚。开发提示词里必须明确写：**贴图和序列帧都要直接绘制，不许用占位符、灰方块或「后面再换」的素材。**

| 组件 | 技能名 | 管什么 |
|---|---|---|
| 游戏开发审美 | `game-dev-taste` | 风格家族、Art Bible、黄金样本、HUD 与 juice |
| 自绘像素画 | `pixel-art-taste` | 网格纪律、有限色板、ramp、索引 PNG |
| 像素人物 | `pixel-character-aesthetics` | 剪影、头身比、10 项量化指标 |
| 像素帧动画 | `pixel-frame-animation` | 帧间连贯、循环闭合、五项指标 |
| RPG 像素素材 | `pixel-rpg-assets` | 瓦片、装饰物、UI 图标成套产出 |
| 程序生成音频 | `procedural-audio-taste` | 声音家族、AUDIO_BIBLE、SFX 与自适应音乐 |

---

## 十二个展示

### 游戏开发审美

**展示一 — [HUD 可读性测试](demos/gdd-01-hud-320x180.png)**：320×180 逻辑像素下，血量、等级、计时、小地图与灯笼刻度五层信息同框。

<div align="center"><img src="demos/gdd-01-hud-320x180.png" alt="HUD 可读性测试" width="640"></div>

**展示二 — [ART_BIBLE.md](demos/gdd-02-ART_BIBLE.md)**：把风格家族、情绪层和 12 项视觉规则，连同 8 条禁止项与 HUD 反馈分层，全部写成数值。已通过技能自带的机械校验。

### 自绘像素画

**展示一 — [32×32 黄金精灵](demos/pixel-01-golden-sprite-1x.png)**（[4 倍整数放大](demos/pixel-01-golden-sprite-4x.png)）：固定 8 色 ramp、1px 外缘、换色相做明暗，无孤立像素与抗锯齿。

<div align="center">
  <img src="demos/pixel-01-golden-sprite-1x.png" alt="32x32 黄金精灵 1 倍" width="128">
  <img src="demos/pixel-01-golden-sprite-4x.png" alt="32x32 黄金精灵 4 倍放大" width="256">
</div>

**展示二 — [四向无缝检查](demos/pixel-02-tile-seam-check.png)**：草地、石路、水面、木板四类瓦片并排，边缘像素上下左右自洽。

<div align="center"><img src="demos/pixel-02-tile-seam-check.png" alt="瓦片四向无缝拼接检查" width="512"></div>

### 像素人物造型

**展示一 — [四人造型表](demos/char-01-lineup-4x.png)**：48×64、4.7 头身，方 / 尖 / 圆 / 细长四种形状语言区分身份；每角色一个偏心锚点，点睛色不超过 5%。

<div align="center"><img src="demos/char-01-lineup-4x.png" alt="四角色造型表" width="828"></div>

**展示二 — [1bit 剪影测试](demos/char-02-silhouette-1bit.png)**：压成单色后仍能分辨四个职业，连通域单一。

<div align="center"><img src="demos/char-02-silhouette-1bit.png" alt="1bit 剪影测试" width="828"></div>

### 像素帧动画

**展示一 — [8 帧精灵表](demos/anim-01-spritesheet-8frames.png)**：用 `SWING=[0,1,2,1,0,-1,-2,-1]` 整数关键帧表驱动，每步 ≤1px，不用 `round(sin())` 逐帧量化。

<div align="center"><img src="demos/anim-01-spritesheet-8frames.png" alt="8 帧精灵表" width="552"></div>

**展示二 — [无缝循环 GIF](demos/anim-02-loop.gif) 与 [连贯性报告](demos/anim-02-coherence.json)**：8 帧、110 ms/帧、单一固定调色板；先对齐整体抬升，再比较局部变化，循环闭合处不出现空帧。

<div align="center"><img src="demos/anim-02-loop.gif" alt="8 帧无缝循环动图" width="256"></div>

### 16-bit RPG 像素素材

**展示一 — [6×6 地形瓦片集](demos/rpg-01-tileset-6x6.png)**：12 类地形、32×32 逻辑像素、四向无缝、统一左上光源。

<div align="center"><img src="demos/rpg-01-tileset-6x6.png" alt="16-bit RPG 地形瓦片集" width="656"></div>

**展示二 — [8×4 UI 图标集](demos/rpg-02-icon-sheet-8x4.png)**：32 枚图标，1px `#1A1A22` 描边，暖金与冷蓝两组点缀，缩小到 16×16 仍可辨认。

<div align="center"><img src="demos/rpg-02-icon-sheet-8x4.png" alt="16-bit RPG UI 图标集" width="548"></div>

### 程序生成音频

**展示一 — [AUDIO_BIBLE.md](demos/audio-01-AUDIO_BIBLE.md)**：频段分工、包络、微扰、响度、空间与性能预算全部给数值，已通过机械校验。

**展示二 — [黄金音色 WAV](demos/audio-02-golden-tone.wav) / [参数快照](demos/audio-02-params.json) / [波形](demos/audio-02-waveform.png)**：seed 42、440 Hz + 441.3 Hz 微失谐 FM、瞬态噪声 8 ms、三段短混响、目标 -16 LUFS。

<audio controls preload="none" src="demos/audio-02-golden-tone.wav"></audio>

**展示三 — [作曲示范小曲](demos/audio-03-mini-suite.wav) / [参数](demos/audio-03-params.json) / [波形](demos/audio-03-waveform.png)**：8 小节、110 BPM、Am–F–C–G 循环；bass / pad / bell / noise 四个 stem，pad 用 180 ms crossfade 换和弦，固定 seed 42，无 `Math.random()`。

<audio controls preload="none" src="demos/audio-03-mini-suite.wav"></audio>

---

## 苹果像素画练习

同一套 8 色有限色板下，分别产出苹果、剑、兔子与同场组合检查。

<div align="center">
  <img src="extras/apple-pixel-art/apple.preview.png" alt="苹果像素画" width="460">
  <img src="extras/apple-pixel-art/sword.preview.png" alt="剑像素画" width="460">
  <img src="extras/apple-pixel-art/rabbit.preview.png" alt="兔子像素画" width="460">
  <img src="extras/apple-pixel-art/scene-all.png" alt="苹果像素画同场组合" width="460">
  <img src="extras/apple-pixel-art/scene-check.png" alt="苹果像素画同场检查" width="460">
</div>

---

## 共用色板

| 墨 | 影 | 深绿 | 绿 | 亮绿 | 深木 | 木 | 亮木 |
|---|---|---|---|---|---|---|---|
| `#1A1A22` | `#252B3B` | `#3D5A4C` | `#5C8064` | `#8FB083` | `#6B4A32` | `#9A7048` | `#C99B63` |

| 深灰 | 灰 | 深湖 | 湖 | 亮湖 | 叶 | 灯金 | 危红 |
|---|---|---|---|---|---|---|---|
| `#4A4A55` | `#777581` | `#3E6E78` | `#7DB2BB` | `#A8D0D2` | `#C7D6A0` | `#E8B84B` | `#C0503C` |

四条贯穿全部展示的红线：

1. **原生分辨率是唯一真源**：所有绘制在 1:1 网格完成，放大只允许整数倍 nearest。
2. **色板先行**：先锁色板与 ramp，再摆第一个像素或写第一个振荡器。
3. **明暗靠换色相**：阴影偏冷紫、高光偏暖黄，禁止纯加黑加白。
4. **可复现**：视觉用固定色板与整数表，音频用固定 seed，绝不靠随机散点或 `Math.random()`。

---

## 一键安装

在 DSH 的插件安装栏粘贴下面这一行即可：

```text
github:QiNuoTu/dsh-pixel-creative-taste-suite
```

仓库根目录本身就是**一个**可安装的 bundle。设置挂在「包含的组件」那一行的设置页里，采用与 `dsh-ops` 相同的模式：六个组件卡片、各自的开关与参数，保存写回该行配置；不再需要两个插件包。

---

## 复现展示

```bash
python make_icon.py      # 生成项目图标
python generate_demos.py # 生成十二个展示
python generate_music.py # 生成作曲示范小曲
```

脚本只用 Pillow + NumPy，固定 seed 42，所有图形逐像素绘制，不依赖外部素材。两个规范可以单独校验：

```bash
node plugins/dsh-creative-taste-suite/.dsh/skills/game-dev-taste/scripts/check-art-bible.mjs demos/gdd-02-ART_BIBLE.md
node plugins/dsh-creative-taste-suite/.dsh/skills/procedural-audio-taste/scripts/check-audio-bible.mjs demos/audio-01-AUDIO_BIBLE.md
```

### 目录

```text
.
├── README.md / README_EN.md / LICENSE / icon.png
├── index.html                          GitHub Pages 首页
├── cordis.patch.yml                    一行粘贴安装用的 Loader patch
├── .github/workflows/deploy-pages.yml  自动部署工作流
├── make_icon.py / generate_demos.py / generate_music.py
├── plugins/                            主插件源码与六套技能资源
├── demos/                              十二个展示 + 示范小曲
├── extras/apple-pixel-art/             苹果像素画练习原图
├── game/lantern-warden.html            雾灯守卫原文件
└── screenshots/                        实机截图
```

---

## 许可证

[MIT](LICENSE)。

---

## 真实作品：雾灯守卫 · Lantern Survivor

<div align="center">
  <img src="screenshots/01-title.png" alt="标题界面" width="640">
  <img src="screenshots/02-gameplay.png" alt="实机战斗" width="860">
  <img src="screenshots/03-aesthetic-lab.png" alt="审美实验室" width="640">
</div>

- [标题界面](screenshots/01-title.png) — 320×180 逻辑像素、整数 nearest、固定 seed、12 种敌人 / 8 种武器。
- [实机战斗](screenshots/02-gameplay.png) — 暖灯对冷影、自动挥灯、同屏信息层级。
- [审美实验室](screenshots/03-aesthetic-lab.png) — 色板、精灵表、角色与头发帧、四季昼夜参数并排自检。
