#!/usr/bin/env node
/**
 * PIXEL BIBLE 机械校验：把"网格与色板写死"变成可检查的门槛。
 * 零依赖，Node 18+。用法：
 *   node check-pixel-bible.mjs [PIXEL_BIBLE.md 路径]   默认 ./PIXEL_BIBLE.md
 * 退出码 0 = PASS，1 = FAIL。
 */
import fs from 'node:fs';
import path from 'node:path';

const file = path.resolve(process.argv[2] || 'PIXEL_BIBLE.md');
if (!fs.existsSync(file)) {
  console.error(`✗ 找不到文件：${file}\n  先按 references/pixel-bible-template.md 建立 PIXEL_BIBLE.md`);
  process.exit(1);
}
const text = fs.readFileSync(file, 'utf8');
const results = [];
const add = (ok, label, hint = '') => results.push({ ok, label, hint });

function section(n) {
  const lines = text.split('\n');
  const start = lines.findIndex(l => new RegExp(`^##\\s*${n}\\.`).test(l));
  if (start < 0) return '';
  let end = lines.length;
  for (let i = start + 1; i < lines.length; i++) {
    if (/^##\s/.test(lines[i])) { end = i; break; }
  }
  return lines.slice(start + 1, end).join('\n');
}
const s = {};
for (let i = 0; i <= 11; i++) s[i] = section(i);

// 1. 占位符
const placeholders = text.match(/\{[^}\n]*[A-Za-z\u4e00-\u9fa5][^}\n]*\}/g) || [];
add(placeholders.length === 0, '模板占位符已全部填实',
  placeholders.length ? `仍有 ${placeholders.length} 处，例如 ${placeholders[0]}` : '');

// 2. 像素声明 §0
add(/像素家族\s*[:：]/.test(s[0]), '已声明唯一像素家族');
add(/情绪\s*\/?\s*主题层|情绪层/.test(s[0]), '已声明情绪 / 主题层');
add(/对应视觉家族/.test(s[0]), '已对应视觉家族（与 ART_BIBLE.md 同源）');
add(/量产稳定性评级\s*[:：]\s*[ABC]/.test(s[0]), '已评估量产稳定性 A/B/C');
add(/原生分辨率\s*[:：].*\d+×\d+|\d+[xX]\d+/.test(s[0]), '原生分辨率给 W×H');
add(/色板上限\s*[:：]\s*\d+/.test(s[0]), '色板上限给数字');
add(/ramp 阶数\s*[:：]\s*\d/.test(s[0]), 'ramp 阶数给数字');
add(/主光方向\s*[:：]/.test(s[0]), '主光方向已声明');
add(/描边策略\s*[:：]/.test(s[0]), '描边策略已声明');
add(/阶梯节奏\s*[:：].*\d:\d/.test(s[0]), '阶梯节奏给比例（如 2:1）');
add(/抖动矩阵\s*[:：].*Bayer|抖动矩阵\s*[:：].*禁用/.test(s[0]), '抖动矩阵已声明');
add(/最小目标尺寸\s*[:：]\s*\d+\s*px/.test(s[0]), '最小目标尺寸已定 px');
const ex = (s[0].match(/明确排除\s*[:：]([^\n]*)/) || [])[1] || '';
add(ex.split(/[、,，\/]/).filter(x => x.trim()).length >= 2, '明确排除 ≥ 2 个易混像素家族');

// 3. 黄金精灵 §2
add(/唯一标准图/.test(s[2]), '已引用视觉黄金样本（四件套共用一个锚点）');
add(/golden-sprite\.png/.test(s[2]), '已指定黄金精灵 PNG');
add(/\.json/.test(s[2]), '已指定字符网格 / 参数快照');
['主体','负形','ramp','斜线','抖动','描边','强调'].forEach(k =>
  add(new RegExp(k).test(s[2]), `标准件声明覆盖「${k}」`));
add(/1:1\s*\/\s*2×\s*\/\s*4×|三档/.test(s[2]), '已记录三档迭代');

// 4. 格 §3
add(/原生画布\s*[:：].*\d+×\d+/.test(s[3]), '原生画布给 W×H');
add(/基线网格\s*[:：]\s*\d+\s*px/.test(s[3]), '基线网格给 px');
add(/安全边距\s*[:：]\s*\d/.test(s[3]), '安全边距给数值');
add(/主体占画布\s*[:：]\s*\d+(\.\d+)?\s*%/.test(s[3]), '主体占比给百分比');
add(/整数/.test(s[3]) && /nearest/.test(s[3]), '整数倍 nearest 已声明');
add(/^\|\s*S\s*\|/m.test(s[3]) && /^\|\s*M\s*\|/m.test(s[3]) && /^\|\s*L\s*\|/m.test(s[3]),
  'S / M / L 三档密度表齐全');
add(/独立重画|禁止把 L 档等比缩小/.test(s[3]), 'S 档独立重画已声明');

// 5. 色板与 Ramp §4
const hexes = [...new Set((s[4].match(/#[0-9a-fA-F]{6}\b/g) || []))];
add(hexes.length >= 6, '色板给 ≥6 个 HEX 具体色值', `当前 ${hexes.length} 个`);
add(/高光/.test(s[4]) && /本色/.test(s[4]) && /暗面/.test(s[4]), 'ramp 三阶表头齐全');
add(/色板总数\s*[:：]\s*\d+/.test(s[4]), '色板总数给数字');
add(/替换而非追加/.test(s[4]), '新增颜色替换而非追加');
add(/hue shifting/i.test(s[4]) && /偏\s*{?冷|偏冷|蓝紫/.test(s[4]), 'hue shifting 暗面偏冷已写明');
add(/禁止纯加黑加白|不是加黑加白|禁止.*加黑/.test(s[4]), '禁止纯加黑加白');
add(/主光\s*[:：].*左上/.test(s[4]) || /主光左上/.test(s[4]), '主光左上全项目一致');
add(/强调色面积\s*[:：]\s*≤?\s*\d+\s*%/.test(s[4]), '强调色面积上限给百分比');
add(/纯黑|#000/.test(s[4]) && /纯白|#fff/.test(s[4]), '已声明禁用纯黑纯白');
add(/色彩脚本/.test(s[4]), '色彩脚本已定义');
add(/Bayer/.test(s[4]) && /过渡带/.test(s[4]), '抖动仅用于过渡带');

// 6. 线 §5
add(/阶梯比\s*[:：].*\d:\d/.test(s[5]), '斜线阶梯比给比例');
add(/忽 1 忽 3|双拐角/.test(s[5]), '斜线禁止形态已列明');
add(/描边策略\s*[:：]/.test(s[5]) && /\d\s*px/.test(s[5]), '描边策略与 1px 宽度已写明');
add(/描边色\s*[:：]\s*#[0-9a-fA-F]{6}/.test(s[5]), '描边色给 HEX');
add(/圆弧|中点圆|预定义弧表/.test(s[5]), '圆弧算法已声明');
add(/内部细节/.test(s[5]) && /ramp/.test(s[5]), '内部细节优先用 ramp 阶差');

// 7. 簇与剪影 §6
add(/最小色块\s*[:：].*\d×\d|\d+\s*个水平/.test(s[6]), '最小色块给数值');
add(/孤立像素\s*[:：]\s*\{?0/.test(s[6]), '孤立像素 = 0');
add(/负形间距\s*[:：].*\d+\s*px/.test(s[6]), '负形间距给 px');
add(/纯黑剪影/.test(s[6]) && /翻转|暗底/.test(s[6]), '剪影 / 暗底 / 翻转测试已定义');

// 8. 精灵图块动画 §7
add(/帧数\s*[:：]?\s*\d+/.test(s[7]) || /帧数\s*\{?\d+/.test(s[7]), '动画帧数给数字');
add(/tileset|tile 尺寸/i.test(s[7]) && /接缝/.test(s[7]), 'tileset 尺寸与接缝已定义');
add(/整数格|半像素/.test(s[7]), 'squash 只做整数格形变');
add(/首末帧|循环/.test(s[7]), '循环衔接已定义');

// 9. 工程与导出 §8
add(/索引 PNG|color type 3/.test(s[8]) && /tRNS/.test(s[8]), '索引 PNG + tRNS 已声明');
add(/0\s*\/\s*255/.test(s[8]), 'alpha 仅 0 / 255 已声明');
add(/pixelated/.test(s[8]), 'CSS image-rendering: pixelated 已声明');
add(/iCCP/.test(s[8]) && /gAMA/.test(s[8]), '禁 ICC / gamma chunk 已列明');
add(/双线性|抗锯齿/.test(s[8]), '禁双线性与抗锯齿已列明');
add(/palette\.json|色板模块/.test(s[8]), '色板模块为唯一真源');
add(/check-pixel\.mjs/.test(s[8]), '导出后重跑机械校验');

// 10. 禁止项 §9
const bans = (s[9].match(/^\s*(?:\d+[.、)]|-)\s+.+/gm) || []);
add(bans.length >= 6, '禁止项 ≥ 6 条', `当前 ${bans.length} 条`);
add(!bans.some(l => /^(?:\d+[.、)]|-)\s*(不要|不许|禁止)?\s*(高级|精致|现代|好看|有质感|复古)\s*$/.test(l.trim())),
  '禁止项没有空泛形容词条目');

// 11. 验收与修订
add(/anti-slop/.test(s[10]) && /1:1/.test(s[10]), '交付验收与三档实测已定义');
add(/同场|并排/.test(s[10]), '同场并排检查已定义');
add(/check-pixel\.mjs/.test(s[10]), '逐张导出 PNG 校验已定义');
add(/修订记录|版本/.test(s[11]), '有修订记录（网格记忆可交接）');

const vague = ['高级感', '很有质感', '精致大气', '复古一点'].filter(w => text.includes(w));
if (vague.length) results.push({ ok: true, warn: true, label: '空泛形容词告警',
  hint: `建议换成 px / 色数 / HEX / 阶梯比：${vague.join('、')}` });

console.log(`\n PIXEL BIBLE 校验 · ${path.basename(file)}\n ${'─'.repeat(54)}`);
for (const r of results) {
  const tag = r.warn ? '!' : r.ok ? '✓' : '✗';
  console.log(` ${tag} ${r.label}${r.hint ? `\n     ${r.hint}` : ''}`);
}
const failed = results.filter(r => !r.ok);
console.log(` ${'─'.repeat(54)}`);
if (failed.length) {
  console.log(` ✗ FAIL：${failed.length} 项未通过。补齐后才允许摆第一个像素。\n`);
  process.exit(1);
}
console.log(' ✓ PASS：网格与色板可机械检查，允许进入黄金精灵阶段。\n');
