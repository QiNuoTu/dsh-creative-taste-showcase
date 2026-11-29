# game-dev-taste · 游戏开发审美技能包

一个给 AI 编码 Agent 用的 **SKILL.md 技能包**：把现代游戏开发的美术判断，变成可写下来、可机械检查、可跨会话复用的约束。

它不教"怎么画得漂亮"，解决的是真正让 AI 游戏翻车的问题——**风格漂移**：单看每个素材都还行，放进同一个场景就不像同一个世界。

## 适用环境

- **DeepSeek Harness（DSH）**：`~/.dsh/skills/game-dev-taste/SKILL.md`
- 项目级：`<项目根>/.dsh/skills/game-dev-taste/SKILL.md`
- 任何支持 Agent Skill 格式（YAML frontmatter + `SKILL.md` + `references/`）的编码 Agent 均可直接使用

纯 Markdown + 一个零依赖 Node 脚本，**不联网、不装包、不改宿主源码、卸载即删目录**。

## 安装

```bash
# 用户级（所有项目生效，推荐）
mkdir -p ~/.dsh/skills/game-dev-taste
cp -r /path/to/game-dev-taste/* ~/.dsh/skills/game-dev-taste/

# 或项目级（只在这个项目生效）
mkdir -p .dsh/skills/game-dev-taste
cp -r /path/to/game-dev-taste/* .dsh/skills/game-dev-taste/
```

复制完**重启 `dsh web`**（开了 HMR 的 profile 会热加载）。新会话里直接说需求即可自动命中，也可显式说「用 game-dev-taste 规范来做」。

验证是否加载：新会话问「帮我定一个 2D 解谜游戏的美术方向」，模型应先报风格家族与选型依据，而不是直接开始写渲染代码。

## 目录结构

```
game-dev-taste/
├── SKILL.md                          主入口：原则、强制工作流、渐进式披露表
├── README.md                         本文件
├── references/
│   ├── art-style-families.md         12 个风格家族 + 像素细分 + 量产稳定性评级
│   ├── art-bible-template.md         可直接填写的美术宪法模板
│   ├── asset-consistency.md          三层一致性模型、黄金样本工作流、人工精修分工
│   ├── game-ui-hud.md                游戏 UI / HUD、可读性、适配、动效、AI 味黑名单
│   ├── juice-feel.md                 打击感参数表、反馈三层模型、验收方法
│   └── anti-slop-checklist.md        AI 味 12 症状、五维评分、交付前硬性自检
├── assets/
│   └── example-art-bible.md          一份填好的完整示例（《雾邮局》v0.1）
└── scripts/
    └── check-art-bible.mjs           Art Bible 机械校验（PASS 才允许开工）
```

## 工作流（六步，不许跳步）

1. **定风格家族** → 报出家族 + 情绪层 + 选型依据，等确认
2. **写 ART_BIBLE.md** → 镜头、主光、描边、比例、色板 HEX、禁止项全给数值
3. **跑校验** → `node scripts/check-art-bible.mjs ./ART_BIBLE.md`，FAIL 就补齐
4. **出黄金样本** → 一张带环境 + 角色 + UI 的整图，反复迭代定稿
5. **批量产资产 + 同框组合检查** → 角色 / 场景 / UI / 道具放同一画面验证
6. **交付前验收** → 逐条勾选反 AI 味清单

## 校验脚本用法

把 `assets/example-art-bible.md` 复制到项目根改名 `ART_BIBLE.md`，改成自己的设定后：

```bash
node ~/.dsh/skills/game-dev-taste/scripts/check-art-bible.mjs ./ART_BIBLE.md
# ✓ PASS：规范可机械检查，允许进入黄金样本阶段。
```

它检查：占位符是否填实、风格家族与排除家族、量产评级、黄金样本覆盖范围、风格锚长度、12 项视觉规则是否落表、HEX 色值数量、禁止项 ≥ 6 条、组合检查口径、UI 手感分层、修订记录。退出码 0 = PASS，1 = FAIL，可接进 CI 或 pre-commit。

## 触发词

做游戏、定画风、美术方向、主视觉 / 概念设计、Art Bible、游戏 UI / HUD、血条、主菜单、背包、结算界面、素材风格不统一、画面有 AI 味 / 塑料感、像素画、spritesheet、低模、体素、HD-2D、打击感、juice、震屏、顿帧、卡肉、hit flash、试玩视觉验收、three.js / Phaser / Godot / Unity 视觉规范。

## 设计取舍

- **规范优先于装饰**：先锁风格再写码，禁止未定风格就调配色。
- **能检查才叫规则**：形容词一律换成数值；机械校验兜底。
- **一张主视觉当唯一锚点**：风格描述只写一次，杜绝跨会话漂移。
- **渐进式披露**：主文件只给概览，命中任务才加载对应 reference，省上下文。
- **先成立，再成套**：统一但不好看依然是失败；不能用技术测试代替真实视觉证据。

## 边界与许可

不管引擎操作手册、物理调参、性能 profiling、打包发版、自定义 shader 编写。主视觉与角色立绘的最终成品应由人工精修把关——**AI 出草稿，人做成品**。

技能内文本为原创整理，可自由修改用于个人或商业项目；风格家族与代表作仅用于定位视觉坐标，不涉及任何商标资产，也不代表相关作品的背书。

MIT。
