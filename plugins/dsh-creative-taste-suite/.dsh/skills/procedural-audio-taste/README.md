# procedural-audio-taste · 程序生成音频审美技能包

一个给 AI 编码 Agent 用的 **SKILL.md 技能包**：把程序化音频（Web Audio / DSP / 合成器 / 算法作曲）的听觉判断，变成可写下来、可机械检查、可跨会话复用的约束。

它不教"怎么调出好听的音色"，解决的是真正让代码生成的声音翻车的问题——**平均化**：完美等分节拍、纯正弦裸奔、逐样本相同的重复、全站一个大厅混响、听三十秒就发现一直在循环。

**适用范围**：用代码/算法/DSP 合成声音。不覆盖文生音乐服务（Suno 一类）、录音棚拾音、完整混音母带工程。

**配套关系**：与 `game-dev-taste` 是同一套体系——`ART_BIBLE.md` 管画面，`AUDIO_BIBLE.md` 管声音，两者共用同一世界观、同一张黄金样本。`assets/example-audio-bible.md` 就是《雾邮局》v0.1 的听觉侧，可直接与视觉侧示例配对使用。

## 适用环境

- **DeepSeek Harness（DSH）**：`~/.dsh/skills/procedural-audio-taste/SKILL.md`
- 项目级：`<项目根>/.dsh/skills/procedural-audio-taste/SKILL.md`
- 任何支持 Agent Skill 格式（YAML frontmatter + `SKILL.md` + `references/`）的编码 Agent 均可直接使用

纯 Markdown + 一个零依赖 Node 脚本，**不联网、不装包、不改宿主源码、删目录即卸载**。

## 安装

```bash
# 用户级（所有项目生效，推荐）
mkdir -p ~/.dsh/skills/procedural-audio-taste
cp -r /path/to/procedural-audio-taste/* ~/.dsh/skills/procedural-audio-taste/

# 或项目级
mkdir -p .dsh/skills/procedural-audio-taste
cp -r /path/to/procedural-audio-taste/* .dsh/skills/procedural-audio-taste/
```

复制完**重启 `dsh web`**（开了 HMR 的 profile 会热加载）。新会话直接说需求即可自动命中，也可显式说「用 procedural-audio-taste 规范来做」。

验证是否加载：新会话问「给一个 2D 解谜游戏定音效方向」，模型应先报声音家族 + 对应视觉家族 + 选型依据，而不是直接开始写 `OscillatorNode`。

## 目录结构

```
procedural-audio-taste/
├── SKILL.md                              主入口：原则、六步工作流、渐进式披露表
├── README.md                             本文件
├── references/
│   ├── sound-palettes.md                 12 个声音家族 + 频段分工表 + 与视觉家族对齐
│   ├── synthesis-aesthetics.md          三维音色模型、7 种合成方法、塑料音 10 来源、包络与微扰数值
│   ├── audio-bible-template.md          可直接填写的声音宪法模板
│   ├── sfx-and-juice.md                 程序化 SFX 配方表、与视觉反馈同帧对齐、变体池
│   ├── adaptive-music.md                算法作曲约束、stem 分层、状态过渡、seed 可复现
│   ├── mix-space-and-master.md          掩蔽、空间三档、LUFS/动态、性能预算、四档设备
│   └── anti-slop-audio-checklist.md     听觉 AI 味 12 症状、五维评分、交付前硬性自检、试听方法
├── assets/
│   └── example-audio-bible.md           一份填好的完整示例（《雾邮局》v0.1）
└── scripts/
    └── check-audio-bible.mjs            AUDIO BIBLE 机械校验（PASS 才允许写合成代码）
```

## 工作流（六步，不许跳步）

1. **定声音家族** → 报出家族 + 情绪层 + 对应视觉家族 + 选型依据，等确认
2. **写 AUDIO_BIBLE.md** → 频段、包络、微扰、响度、空间、过渡、性能预算全给数值
3. **跑校验** → `node scripts/check-audio-bible.mjs ./AUDIO_BIBLE.md`，FAIL 就补齐
4. **出黄金音色** → 一个带瞬态 + 主体 + 尾 + 空间的基准音 + 参数快照 + seed
5. **批量产音效 / 分层音乐 + 同场检查** → SFX、BGM、环境声放进同一段实机录屏
6. **试听验收** → 四档设备、单声道折叠、长时间听，逐条勾选

## 校验脚本用法

把 `assets/example-audio-bible.md` 复制到项目根改名 `AUDIO_BIBLE.md`，改成自己的设定后：

```bash
node ~/.dsh/skills/procedural-audio-taste/scripts/check-audio-bible.mjs ./AUDIO_BIBLE.md
# ✓ PASS：声音规范可机械检查，允许进入黄金音色阶段。
```

它检查：占位符是否填实、声音家族与视觉家族对齐、排除家族、量产评级、固定 seed、黄金音色覆盖范围、参数集中模块、5 段频段分工与 Hz 数值、包络 ms 档位、微扰量纲、噪声占比、LUFS / dBTP / 动态余量 / 湿声 / pre-delay、反馈三层与 stem、采样率与 voice 预算、禁止项 ≥6 条、四档试听设备、修订记录。退出码 0 = PASS，1 = FAIL，可接进 CI 或 pre-commit。

## 触发词

程序化音频、Web Audio、合成器、振荡器、波形、ADSR 包络、FM、波表、颗粒合成、物理建模、噪声整形、chiptune、音效设计、SFX、点击音、脚步音、命中音、环境音、自适应音乐、算法作曲、stem 分层、状态过渡、节拍同步、音色设计、频段掩蔽、混响、LUFS、动态余量、声音塑料感 / 廉价 / 机械 / 有 AI 味、AUDIO_BIBLE、试听验收、three.js / Phaser / Godot / Unity 音频规范。

## 设计取舍

- **规范优先于调参**：先锁声音家族再写振荡器，禁止未定规范就挑波形。
- **能检查才叫规则**：形容词一律换成 Hz / ms / dB / LUFS / %，机械校验兜底。
- **不完美是设计**：微失谐、时值抖动、噪声层、呼吸感必须写成数值。
- **可复现优先于随机**：固定 seed PRNG，`Math.random()` 是禁止项。
- **声画同源**：声音家族直接映射视觉风格家族，共用黄金样本。
- **渐进式披露**：主文件只给概览，命中任务才加载对应 reference，省上下文。

## 边界与许可

不管音频引擎 API 手册、编解码与流式加载、平台自动播放策略、性能 profiling 工具、录音棚拾音与母带全流程、文生音乐服务调用。声音与画面的最终凝聚力仍由人耳拍板——**算法出草稿，人耳做成品**。

技能内文本为原创整理，可自由修改用于个人或商业项目；声音家族与作品举例仅用于定位听觉坐标，不涉及任何商标资产或背书。

MIT。
