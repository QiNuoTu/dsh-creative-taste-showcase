# dsh-creative-taste-suite

一个 DSH bundle，六个独立组件（技能），每个组件在插件页单独一行、单独开关、单独设置页。

- 包名：`@local/dsh-creative-taste-suite`，版本 `2.0.0`
- 六个 Loader 行：`creative-game-dev-taste`、`creative-pixel-art-taste`、`creative-pixel-character-aesthetics`、`creative-pixel-frame-animation`、`creative-pixel-rpg-assets`、`creative-procedural-audio-taste`
- Host：`lib/component.js` + `lib/<subpath>/index.js`（每项导出自己的 `Config`）
- Client：`client/index.js`，为六行分别注册 `plugins.row.config` 表单
- 资源：`.dsh/skills/`（六套原技能包）
- 无构建脚本；依赖 `@deepseek-ai/schemastery`（DSH 自带版本 3.19.0）

## 校验

```sh
npm run verify
```

