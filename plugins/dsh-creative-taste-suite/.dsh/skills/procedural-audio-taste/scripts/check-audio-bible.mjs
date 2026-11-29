#!/usr/bin/env node
/**
 * AUDIO BIBLE 机械校验：把"声音规范写死"变成可检查的门槛。
 * 零依赖，Node 18+。用法：
 *   node check-audio-bible.mjs [AUDIO_BIBLE.md 路径]   默认 ./AUDIO_BIBLE.md
 * 退出码 0 = PASS，1 = FAIL。
 */
import fs from 'node:fs';
import path from 'node:path';

const file = path.resolve(process.argv[2] || 'AUDIO_BIBLE.md');
if (!fs.existsSync(file)) {
  console.error(`✗ 找不到文件：${file}\n  先按 references/audio-bible-template.md 建立 AUDIO_BIBLE.md`);
  process.exit(1);
}
const text = fs.readFileSync(file, 'utf8');

const results = [];
const add = (ok, label, hint = '') => results.push({ ok, label, hint });

/** 按行切取某个二级标题下的正文，避免末尾小节被截断 */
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

const s0 = section(0), s2 = section(2), s3 = section(3), s4 = section(4);
const s5 = section(5), s6 = section(6), s7 = section(7), s8 = section(8);
const s9 = section(9), s10 = section(10), s11 = section(11);

// 1. 占位符：没填实的模板一律打回
const placeholders = text.match(/\{[^}\n]*[A-Za-z\u4e00-\u9fa5][^}\n]*\}/g) || [];
add(placeholders.length === 0, '模板占位符已全部填实',
  placeholders.length ? `仍有 ${placeholders.length} 处，例如 ${placeholders[0]}` : '');

// 2. 声音声明
add(/声音家族\s*[:：]/.test(s0), '已声明唯一声音家族');
add(/情绪\s*\/?\s*主题层|情绪层/.test(s0), '已声明情绪 / 主题层');
add(/对应视觉家族/.test(s0), '已对应视觉家族（与 ART_BIBLE.md 同源）');
add(/量产稳定性评级\s*[:：]\s*[ABC]/.test(s0), '已评估量产稳定性 A/B/C');
add(/合成主方法\s*[:：]/.test(s0), '已选合成主方法');
const excludeLine = (s0.match(/明确排除\s*[:：]([^\n]*)/) || [])[1] || '';
const excluded = excludeLine.split(/[、,，\/]/).map(x => x.trim()).filter(Boolean);
add(excluded.length >= 2, '明确排除 ≥ 2 个易混声音家族', `当前 ${excluded.length} 个`);

// 3. 黄金音色与可复现
add(/黄金音色|唯一标准音|golden[-_ ]?tone/i.test(s2), '已指定唯一标准音（黄金音色）');
add(/\.wav\b/.test(s2), '黄金音色有具体 .wav 路径');
const seed = (s2.match(/(?:固定\s*)?seed\s*[:：]\s*(\d+)/i) || [])[1];
add(!!seed, '固定 seed 为具体整数（可复现）', seed ? `seed=${seed}` : '缺失或仍是占位符');
add(/瞬态/.test(s2) && /主体/.test(s2) && /尾/.test(s2) && /空间/.test(s2),
  '基准音覆盖 瞬态 + 主体 + 尾 + 空间');
add(/唯一标准图|golden[-_ ]?sample/i.test(s2), '已引用视觉黄金样本（声画共用一个锚点）');

// 4. 参数锚
add(/模块路径|audio[-_]style/.test(s3), '参数集中在单一模块');
add(/Math\.random\(\)/.test(s3), '已明确禁止 Math.random()');
add(/PRNG|mulberry32|xorshift|固定\s*seed/.test(s3), '已指定固定 seed 的随机源');

// 5. 频段分工
const bands = ['低频', '中低', '中频', '中高', '高频'];
const missingBands = bands.filter(b => !new RegExp(`^\\|\\s*${b}\\s*\\|`, 'm').test(s4));
add(missingBands.length === 0, '频段分工表 5 段齐全',
  missingBands.length ? `缺：${missingBands.join('、')}` : '');
const hzCount = (s4.match(/\bHz\b/g) || []).length;
add(hzCount >= 4, '频段给出 ≥ 4 处 Hz 具体范围', `当前 ${hzCount} 处`);
add(/掩蔽/.test(s4), '已定义掩蔽冲突判据');
add(/单声道/.test(s4), '低频单声道规则已写明');

// 6. 包络与微扰
const envRows = (s5.match(/^\|.*\d+\s*ms.*$/gm) || []);
add(envRows.length >= 4, '包络档位 ≥ 4 行且含 ms 数值', `当前 ${envRows.length} 行`);
const jitterKinds = ['ms', 'cents', 'dB', '%'].filter(
  u => new RegExp(`±\\s*\\d+\\s*${u}`).test(s5));
add(jitterKinds.length >= 3, '微扰覆盖 ≥ 3 类量纲（时值/音高/幅度/滤波）',
  `当前：${jitterKinds.join(' ') || '无'}`);
add(/噪声层占比/.test(s5) && /\d+\s*%/.test(s5), '噪声层占比已给数值');
add(/zipper|平滑|斜坡/.test(s5), '已处理跨帧参数平滑（防 zipper noise）');

// 7. 响度、动态、空间
add(/-?\d+\s*LUFS/.test(s6), '目标响度给 LUFS 数值');
add(/-?\d+\s*dBTP/.test(s6), 'True peak 上限给 dBTP 数值');
add(/动态余量/.test(s6) && /\d+\s*dB/.test(s6), '动态余量给 dB 数值');
add(/湿声\s*≤?\s*\d+\s*%/.test(s6), '湿声上限给百分比数值');
add(/pre-delay/i.test(s6) && /\d+\s*ms/.test(s6), 'pre-delay 给 ms 数值');
add(/单声道兼容/.test(s6), '单声道兼容口径已定义');

// 8. 反馈分层与自适应音乐
add(/核心/.test(s7) && /次级/.test(s7) && /氛围/.test(s7), '反馈三层模型已定义');
add(/stem/i.test(s7), 'BGM 已按 stem 分层');
add(/crossfade|状态过渡/.test(s7), '状态过渡口径已定义');
add(/动机|循环/.test(s7), '循环与演化约束已定义');

// 9. 性能预算
add(/采样率/.test(s8) && /\d{4,5}\s*Hz/.test(s8), '采样率已给数值');
add(/voices?/i.test(s8) && /\d+/.test(s8), 'voice 上限已给数值');
add(/\d+\s*ms/.test(s8), '音频线程预算已给 ms 数值');
add(/变体/.test(s8), '变体池已定义');

// 10. 禁止项
const bans = (s9.match(/^\s*(?:\d+[.、)]|-)\s+.+/gm) || []);
add(bans.length >= 6, '禁止项 ≥ 6 条', `当前 ${bans.length} 条`);
const vagueBans = bans.filter(l =>
  /^(?:\d+[.、)]|-)\s*(不要|不许|禁止)?\s*(高级|精致|现代|好听|有质感|沉浸)\s*$/.test(l.trim()));
add(vagueBans.length === 0, '禁止项没有空泛形容词条目');

// 11. 试听验收与修订
add(/anti-slop|验收/.test(s10), '交付验收已引用反 AI 味清单');
const devices = ['耳机', '手机外放', '笔记本喇叭', '单声道折叠'].filter(d => s10.includes(d));
add(devices.length === 4, '四档必测设备齐全', devices.length ? `当前 ${devices.length}/4` : '');
add(/同场|实机录屏/.test(s10), '已定义同场检查');
add(/修订记录|版本/.test(s11), '有修订记录（听觉记忆可交接）');

// 软告警
const vague = ['高级感', '很有质感', '沉浸感', '温暖高级'].filter(w => text.includes(w));
if (vague.length) results.push({ ok: true, warn: true, label: '空泛形容词告警',
  hint: `建议换成 Hz / ms / dB：${vague.join('、')}` });

// 输出
console.log(`\n AUDIO BIBLE 校验 · ${path.basename(file)}\n ${'─'.repeat(52)}`);
for (const r of results) {
  const tag = r.warn ? '!' : r.ok ? '✓' : '✗';
  console.log(` ${tag} ${r.label}${r.hint ? `\n     ${r.hint}` : ''}`);
}
const failed = results.filter(r => !r.ok);
console.log(` ${'─'.repeat(52)}`);
if (failed.length) {
  console.log(` ✗ FAIL：${failed.length} 项未通过。补齐后才允许写合成代码。\n`);
  process.exit(1);
}
console.log(' ✓ PASS：声音规范可机械检查，允许进入黄金音色阶段。\n');
