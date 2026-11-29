# v2.0.0

发布日期：2026-11-29 · 状态：Latest

## 插件版本说明

- 包名：`dsh-creative-taste-showcase`，适配 DSH 0.2.2+。
- 一个 bundle 提供六个可独立开关的组件，对应 `game-dev-taste`、`pixel-art-taste`、`pixel-character-aesthetics`、`pixel-frame-animation`、`pixel-rpg-assets`、`procedural-audio-taste`。
- 六个组件共用一个设置面板：开关与参数写回该行配置，保存后注入技能正文，跨会话复用。

## 本次修复

- 设置页槽位 key 从「行 id # 行 id」修正为「包名 # 行 id」，插件页的设置入口可以正常打开。
- 表单不再依赖插件管理器未提供的 `props.form`；改为从 `configForms` / `settingsScope` 延迟取 scope，并通过稳定 holder 注入组件。
- 兼容以包名或行 id 作为设置 namespace；服务不可用时给出可诊断的提示。
- 校验脚本同步改成检查正确的槽位 key、scope 注入与表单读写，并新增客户端接线 mock 测试。
- 清理 bundle 内已失效的旧双包脚手架；生成音乐脚本改用相对路径。

## 本次包含

- 十二个可复核展示：六个技能各两个，包含 PNG、GIF、WAV 与两份通过机械校验的 Bible。
- 程序生成的小曲示范：8 小节 / 110 BPM，四个 stem，固定 seed 42。
- 苹果像素画练习原图、《雾灯守卫》原文件与三张实机截图。
- GitHub Pages 首页与自动部署工作流。
