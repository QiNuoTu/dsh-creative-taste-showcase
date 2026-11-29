#!/usr/bin/env node
/**
 * 像素 PNG 机械校验（零依赖，自带轻量 PNG 解码器）。
 * 检查真实像素：色板一致性、alpha、孤立像素、整数倍 nearest 块、chunk 清洁度。
 *
 * 用法：
 *   node check-pixel.mjs <file.png> [更多 .png ...] [--spec params.json] [--grid 32]
 * 退出码 0 = 全部 PASS，1 = 有 FAIL。
 */
import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';

const args = process.argv.slice(2);
const files = args.filter(a => /\.png$/i.test(a));
const specIdx = args.indexOf('--spec');
const gridIdx = args.indexOf('--grid');

const DEFAULT_SPEC = {
  grid: { width: 32, height: 32 },
  palette: { K:'#2B2118', D:'#4F6B4A', G:'#7A9A6B', L:'#A8C08A',
             W:'#8B6B4A', P:'#C49A6B', Y:'#E8C15A', C:'#BFD3D9' },
  paletteLimit: 8,
};

let spec = DEFAULT_SPEC;
if (specIdx >= 0 && args[specIdx + 1]) {
  spec = JSON.parse(fs.readFileSync(path.resolve(args[specIdx + 1]), 'utf8'));
} else {
  const guess = files.length ? path.join(path.dirname(path.resolve(files[0])), 'golden-sprite.params.json') : '';
  if (guess && fs.existsSync(guess)) spec = JSON.parse(fs.readFileSync(guess, 'utf8'));
}
const GRID_W = Number(spec.grid?.width || (gridIdx >= 0 ? args[gridIdx + 1] : 32));
const GRID_H = Number(spec.grid?.height || (gridIdx >= 0 ? args[gridIdx + 1] : 32));
const LIMIT = Number(spec.paletteLimit || Object.keys(spec.palette || {}).length);
const ALLOWED = new Set(Object.values(spec.palette || {}).filter(Boolean).map(h => h.toUpperCase()));

if (!files.length) {
  console.error('用法：node check-pixel.mjs <file.png> [更多 .png ...] [--spec params.json]');
  process.exit(1);
}

// ── 轻量 PNG 解码（8-bit, non-interlaced, color type 0/2/3/4/6）────────
function paeth(a, b, c) {
  const p = a + b - c, pa = Math.abs(p - a), pb = Math.abs(p - b), pc = Math.abs(p - c);
  return pa <= pb && pa <= pc ? a : pb <= pc ? b : c;
}

function decodePNG(buf) {
  const sig = Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]);
  if (!buf.subarray(0, 8).equals(sig)) throw new Error('不是合法 PNG 签名');
  let p = 8, ihdr = null, plte = null, trns = null;
  const idat = [], chunks = [];
  while (p + 12 <= buf.length) {
    const len = buf.readUInt32BE(p);
    const type = buf.toString('latin1', p + 4, p + 8);
    const data = buf.subarray(p + 8, p + 8 + len);
    chunks.push({ type, len });
    if (type === 'IHDR') ihdr = {
      w: data.readUInt32BE(0), h: data.readUInt32BE(4),
      depth: data[8], color: data[9], comp: data[10], filter: data[11], interlace: data[12],
    };
    else if (type === 'PLTE') plte = Buffer.from(data);
    else if (type === 'tRNS') trns = Buffer.from(data);
    else if (type === 'IDAT') idat.push(Buffer.from(data));
    p += 12 + len;
    if (type === 'IEND') break;
  }
  if (!ihdr) throw new Error('缺少 IHDR');
  if (ihdr.depth !== 8) throw new Error(`只支持 8-bit，当前 ${ihdr.depth}`);
  if (ihdr.interlace !== 0) throw new Error('不支持隔行扫描');
  const channels = { 0: 1, 2: 3, 3: 1, 4: 2, 6: 4 }[ihdr.color];
  if (!channels) throw new Error(`不支持 color type ${ihdr.color}`);
  const raw = zlib.inflateSync(Buffer.concat(idat));
  const stride = ihdr.w * channels, bpp = channels;
  const rows = [];
  let prev = Buffer.alloc(stride), pos = 0;
  for (let y = 0; y < ihdr.h; y++) {
    const ft = raw[pos++];
    const cur = Buffer.alloc(stride);
    for (let i = 0; i < stride; i++) {
      const x = raw[pos + i];
      const a = i >= bpp ? cur[i - bpp] : 0;
      const b = prev[i];
      const c = i >= bpp ? prev[i - bpp] : 0;
      let v = x;
      if (ft === 1) v = x + a;
      else if (ft === 2) v = x + b;
      else if (ft === 3) v = x + ((a + b) >> 1);
      else if (ft === 4) v = x + paeth(a, b, c);
      else if (ft !== 0) throw new Error(`未知 filter ${ft}`);
      cur[i] = v & 255;
    }
    pos += stride;
    rows.push(cur);
    prev = cur;
  }
  // 统一成 {r,g,b,a}[][]
  const pixels = [];
  for (let y = 0; y < ihdr.h; y++) {
    const line = [];
    for (let x = 0; x < ihdr.w; x++) {
      const o = x * channels, d = rows[y];
      let r, g, b, a = 255;
      if (ihdr.color === 3) {
        const idx = d[o];
        r = plte ? plte[idx * 3] : 0; g = plte ? plte[idx * 3 + 1] : 0; b = plte ? plte[idx * 3 + 2] : 0;
        a = trns && idx < trns.length ? trns[idx] : 255;
      } else if (ihdr.color === 6) { r = d[o]; g = d[o+1]; b = d[o+2]; a = d[o+3]; }
      else if (ihdr.color === 2) { r = d[o]; g = d[o+1]; b = d[o+2]; }
      else if (ihdr.color === 4) { r = g = b = d[o]; a = d[o+1]; }
      else { r = g = b = d[o]; }
      line.push({ r, g, b, a });
    }
    pixels.push(line);
  }
  return { ...ihdr, chunks, pixels };
}

const hex = p => '#' + [p.r, p.g, p.b].map(v => v.toString(16).padStart(2, '0')).join('').toUpperCase();
const results = [];
const add = (f, ok, label, hint = '') => results.push({ f, ok, label, hint });
const FORBIDDEN_CHUNKS = ['iCCP','gAMA','cHRM','sRGB','tEXt','iTXt','zTXt','bKGD','hIST','sBIT','pHYs'];

for (const rawPath of files) {
  const f = path.resolve(rawPath), name = path.basename(f);
  if (!fs.existsSync(f)) { add(name, false, '文件存在', '找不到'); continue; }
  let img;
  try { img = decodePNG(fs.readFileSync(f)); }
  catch (e) { add(name, false, 'PNG 解码', e.message); continue; }
  add(name, true, `PNG 解码成功（color type ${img.color}, ${img.w}×${img.h}）`);

  // 1. chunk 清洁度
  const bad = img.chunks.filter(c => FORBIDDEN_CHUNKS.includes(c.type)).map(c => c.type);
  add(name, bad.length === 0, '无 ICC / gamma / 元数据 chunk',
    bad.length ? `发现：${[...new Set(bad)].join(' ')}` : `chunks: ${img.chunks.map(c => c.type).join(' ')}`);

  // 2. 尺寸 = 网格的整数倍，且横纵倍数一致
  const sx = img.w / GRID_W, sy = img.h / GRID_H;
  const intScale = Number.isInteger(sx) && Number.isInteger(sy) && sx === sy && sx >= 1;
  add(name, intScale, `尺寸为 ${GRID_W}×${GRID_H} 的整数倍（横纵同倍）`,
    `当前 ${img.w}×${img.h} → ${sx}× / ${sy}×`);

  // 3. 色板一致性 + 无中间色
  const used = new Map();
  let semi = 0, pureBlack = 0, pureWhite = 0;
  for (const row of img.pixels) for (const p of row) {
    if (p.a === 0) continue;
    if (p.a !== 255) semi++;
    const h = hex(p);
    used.set(h, (used.get(h) || 0) + 1);
    if (h === '#000000') pureBlack++;
    if (h === '#FFFFFF') pureWhite++;
  }
  const colors = [...used.keys()];
  const outside = colors.filter(h => ALLOWED.size && !ALLOWED.has(h));
  const brief = list => list.length > 8
    ? `${list.slice(0, 8).join(' ')} … 共 ${list.length} 个`
    : list.join(' ');
  add(name, colors.length <= LIMIT, `唯一颜色数 ≤ ${LIMIT}`,
    `当前 ${colors.length}：${brief(colors)}`);
  add(name, outside.length === 0, '所有颜色都属于声明色板（无中间色）',
    outside.length ? `越界：${brief(outside)}` : '');
  add(name, pureBlack === 0 && pureWhite === 0, '无纯黑 #000 / 纯白 #fff');

  // 4. alpha 只允许 0 / 255
  add(name, semi === 0, 'alpha 仅 0 / 255（无抗锯齿半透明边）',
    semi ? `${semi} 个半透明像素 —— 通常来自双线性缩放` : '');

  // 5. 孤立像素（四邻全透明）
  const H = img.h, W = img.w, px = img.pixels;
  const visible = (x, y) => x >= 0 && y >= 0 && x < W && y < H && px[y][x].a > 0;
  const orphans = [];
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    if (!visible(x, y)) continue;
    if (!visible(x-1,y) && !visible(x+1,y) && !visible(x,y-1) && !visible(x,y+1))
      orphans.push(`(${x},${y})`);
  }
  add(name, orphans.length === 0, '孤立像素 = 0',
    orphans.length ? `${orphans.length} 个：${orphans.slice(0, 8).join(' ')}${orphans.length > 8 ? ' …' : ''}` : '');

  // 6. 整数倍块一致性（验证 nearest 而非插值）
  if (intScale && sx > 1) {
    let broken = 0;
    for (let by = 0; by < GRID_H; by++) for (let bx = 0; bx < GRID_W; bx++) {
      const base = hex(px[by * sx][bx * sx]);
      let same = true;
      for (let dy = 0; dy < sx && same; dy++) for (let dx = 0; dx < sx; dx++) {
        const p = px[by * sx + dy][bx * sx + dx];
        if (p.a === 0 ? base !== '#000000' : hex(p) !== base) { same = false; break; }
      }
      if (!same) broken++;
    }
    add(name, broken === 0, `每个 ${sx}×${sx} 块颜色单一（确认 nearest）`,
      broken ? `${broken} 个块出现插值/混合色` : '');
  } else {
    add(name, true, '整数倍块一致性（1:1 原图，跳过）');
  }

  // 7. 色板覆盖与软告警统计
  const missing = [...ALLOWED].filter(h => !used.has(h));
  add(name, missing.length === 0, '声明色板全部被使用（ramp 覆盖完整）',
    missing.length ? `未使用：${brief(missing)}` : `已用 ${ALLOWED.size - missing.length}/${ALLOWED.size} 色`);

  let doubleCorner = 0;
  for (let y = 0; y + 1 < H; y++) for (let x = 0; x + 1 < W; x++) {
    const a = visible(x,y), b = visible(x+1,y), c = visible(x,y+1), d = visible(x+1,y+1);
    if ((a && d && !b && !c) || (b && c && !a && !d)) doubleCorner++;
  }
  results.push({ f: name, ok: true, warn: true, label: '软告警 · 2×2 对角双拐角',
    hint: `${doubleCorner} 处（阶梯拐角会少量出现；突增说明斜线节奏坏了）` });
}

// ── 输出 ──────────────────────────────────────────────────────────────
let current = '';
for (const r of results) {
  if (r.f !== current) { current = r.f; console.log(`\n ${current}`); }
  const tag = r.warn ? '!' : r.ok ? '✓' : '✗';
  console.log(`  ${tag} ${r.label}${r.hint ? `\n      ${r.hint}` : ''}`);
}
const failed = results.filter(r => !r.ok);
console.log(`\n ${'─'.repeat(54)}`);
console.log(` 规范：${GRID_W}×${GRID_H} 网格 · 色板上限 ${LIMIT} · ${ALLOWED.size} 个声明色值`);
if (failed.length) {
  console.log(` ✗ FAIL：${failed.length} 项未通过（共 ${results.length} 项）。修完再交付。\n`);
  process.exit(1);
}
console.log(` ✓ PASS：${files.length} 个文件 / ${results.length} 项全过，允许进入成套阶段。\n`);
