#!/usr/bin/env node
/**
 * Art Bible 机械校验：把"规范写死"变成可检查的门槛。
 * 零依赖，Node 18+。用法：
 *   node check-art-bible.mjs [ART_BIBLE.md 路径]   默认 ./ART_BIBLE.md
 * 退出码 0 = PASS，1 = FAIL。
 */
import fs from 'node:fs';
import path from 'node:path';

const file = path.resolve(process.argv[2] || 'ART_BIBLE.md');
if (!fs.existsSync(file)) {
  console.error(`✗ 找不到文件：${file}\n  先按 references/art-bible-template.md 建立 ART_BIBLE.md`);
  process.exit(1);
}
const text = fs.readFileSync(file, 'utf8');

const results = [];
const add = (ok, label, hint = '') => results.push({ ok, label, hint });

/** 取某个二级标题到下一个二级标题之间的正文（按行切，避免末尾小节截断） */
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

// 1. 占位符：没填实的模板一律打回
const placeholders = text.match(/\{[^}\n]*[A-Za-z\u4e00-\u9fa5][^}\n]*\}/g) || [];
add(placeholders.length === 0, '模板占位符已全部填实',
  placeholders.length ? `仍有 ${placeholders.length} 处，例如 ${placeholders[0]}` : '');

// 2. 风格声明
const s0 = section(0);
add(/风格家族\s*[:：]/.test(s0), '已声明唯一风格家族');
add(/情绪\s*\/?\s*主题层|情绪层/.test(s0), '已声明情绪 / 主题层');
add(/量产稳定性评级\s*[:：]\s*[ABC]/.test(s0), '已评估量产稳定性 A/B/C');
const excludeLine = (s0.match(/明确排除\s*[:：]([^\n]*)/) || [])[1] || '';
const excluded = excludeLine.split(/[、,，\/]/).map(x => x.trim()).filter(Boolean);
add(excluded.length >= 2, '明确排除 ≥ 2 个易混家族', `当前 ${excluded.length} 个`);

// 3. 黄金样本
const s2 = section(2);
add(/黄金样本|唯一标准图|golden[-_ ]?sample/i.test(s2), '已指定唯一标准图（黄金样本）');
add(/assets\//.test(s2) && /\.(png|jpg|jpeg|webp)/.test(s2), '黄金样本有具体图片路径');
add(/角色/.test(s2) && /UI|界面/.test(s2) && /环境|场景|外景/.test(s2),
  '黄金样本覆盖 环境 + 角色 + 一块 UI');

// 4. 风格锚：必须是独立代码块里的固定文本
const s3 = section(3);
const anchor = (s3.match(/```[^\n]*\n([\s\S]*?)```/) || [])[1] || '';
add(anchor.trim().length >= 15, '风格锚是一段固定文本', `当前 ${anchor.trim().length} 字`);
add(anchor.trim().length <= 120, '风格锚 ≤ 120 字（便于每条 prompt 复用）', `当前 ${anchor.trim().length} 字`);
add(/只写|一个字都不提风格/.test(s3), '已声明"单条 prompt 不重写风格"');

// 5. 视觉规则必须是数值
const s4 = section(4);
const fields = ['镜头', '主光', '描边', '比例', '主色', '点缀色', '色板总量', '材质语言', '细节密度', '剪影', '字体', '渲染分辨率'];
const missing = fields.filter(f => !new RegExp(`\\|\\s*${f}\\s*\\|`).test(s4));
add(missing.length === 0, `视觉规则 ${fields.length} 项齐全且落表`,
  missing.length ? `缺：${missing.join('、')}` : '');
const hexes = [...new Set((s4.match(/#[0-9a-fA-F]{6}\b/g) || []))];
add(hexes.length >= 3, '色板给出 ≥ 3 个 HEX 具体色值', `当前 ${hexes.length} 个：${hexes.join(' ')}`);
add(/\d/.test(s4), '规则含数值而非纯形容词');

// 6. 禁止项：必须能拿来检查
const s5 = section(5);
const bans = (s5.match(/^\s*(?:\d+[.、)]|-)\s+.+/gm) || []);
add(bans.length >= 6, '禁止项 ≥ 6 条', `当前 ${bans.length} 条`);
const vagueBans = bans.filter(l => /^(?:\d+[.、)]|-)\s*(不要|不许|禁止)?\s*(高级|精致|现代|好看|有质感)\s*$/.test(l.trim()));
add(vagueBans.length === 0, '禁止项没有空泛形容词条目');

// 7. 组合检查 / UI 手感 / 验收 / 修订
const s6 = section(6);
add(/角色/.test(s6) && /场景/.test(s6) && /UI/.test(s6) && /道具/.test(s6), '跨类别同框组合检查已定义');
const s7 = section(7);
add(/反馈分层|核心/.test(s7) && /适配/.test(s7), 'UI 与手感已给分层及适配口径');
add(/验收|anti-slop/.test(section(8)), '交付验收已引用反 AI 味清单');
add(/修订记录|版本/.test(section(9)), '有修订记录（视觉记忆可交接）');

// 8. 软告警：空泛形容词
const vague = ['高级感', '很有质感', '精致大气', '现代简约风'].filter(w => text.includes(w));
if (vague.length) results.push({ ok: true, label: '空泛形容词告警', hint: `建议替换成数值：${vague.join('、')}`, warn: true });

// 输出
console.log(`\n Art Bible 校验 · ${path.basename(file)}\n ${'─'.repeat(52)}`);
for (const r of results) {
  const tag = r.warn ? '!' : r.ok ? '✓' : '✗';
  console.log(` ${tag} ${r.label}${r.hint ? `\n     ${r.hint}` : ''}`);
}
const failed = results.filter(r => !r.ok);
console.log(` ${'─'.repeat(52)}`);
if (failed.length) {
  console.log(` ✗ FAIL：${failed.length} 项未通过。补齐后才允许写渲染代码。\n`);
  process.exit(1);
}
console.log(' ✓ PASS：规范可机械检查，允许进入黄金样本阶段。\n');
