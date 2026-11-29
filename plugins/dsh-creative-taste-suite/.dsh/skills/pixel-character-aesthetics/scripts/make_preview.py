#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成单文件人物审美画廊 / Self-contained character gallery

所有 PNG 以 base64 内嵌，preview.html 可离线双击打开，不依赖 fetch / 外部资源。
用法：
  python scripts/make_preview.py --examples examples --out examples/preview.html
"""

import argparse
import base64
import json
import os

TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>像素人物审美 · 审片画廊</title>
<style>
  * { box-sizing: border-box; }
  body { margin:0; padding:26px 18px 48px; background:#0d0b14; color:#e9e4f5;
         font-family:"WenQuanYi Micro Hei","PingFang SC","Microsoft YaHei",system-ui,sans-serif; }
  .wrap { max-width:1120px; margin:0 auto; }
  h1 { font-size:21px; margin:0 0 6px; letter-spacing:.4px; }
  .sub { color:#8b84a6; font-size:13px; line-height:1.7; margin-bottom:18px; }
  .badge { display:inline-block; padding:3px 10px; border-radius:999px; font-size:12px;
           background:#173a2b; color:#7ce6a8; border:1px solid #2c6b4b; margin-left:8px; }
  .tabs { display:flex; gap:8px; flex-wrap:wrap; margin-bottom:16px; }
  button { background:#241f3a; color:#e9e4f5; border:1px solid #3a3358; border-radius:7px;
           padding:9px 15px; font-size:13px; cursor:pointer; font-family:inherit; }
  button:hover { background:#322a4d; border-color:#5a4d85; }
  button.on { background:#3a7ca5; border-color:#5aa0c8; color:#fff; font-weight:700; }
  .panel { display:none; background:#171426; border:1px solid #2a2540;
           border-radius:10px; padding:16px; }
  .panel.on { display:block; }
  .panel img { width:100%; height:auto; display:block; image-rendering:pixelated; border-radius:6px; }
  .cap { font-size:12px; color:#8b84a6; line-height:1.9; margin-top:12px; }
  table { width:100%; border-collapse:collapse; font-size:13px; margin-top:6px; }
  th, td { text-align:left; padding:8px 10px; border-bottom:1px solid #2a2540; }
  th { color:#96dcff; font-weight:600; background:#1e1930; }
  td.k { color:#c3bcd8; }
  td.v { font-variant-numeric:tabular-nums; color:#7ce6a8; }
  td.v.bad { color:#ff8070; }
  .grid2 { display:grid; grid-template-columns:1fr 1fr; gap:18px; }
  .ev { background:#1e1930; border:1px solid #2a2540; border-radius:8px; padding:12px 14px; }
  .ev h3 { margin:0 0 8px; font-size:13px; color:#f0d66a; }
  .ev div { font-size:12px; color:#b8b0d0; line-height:1.9; }
  .ev b { color:#ff9a90; font-weight:600; }
  .foot { margin-top:18px; font-size:12px; color:#8b84a6; line-height:1.9;
          border-top:1px solid #2a2540; padding-top:14px; }
  kbd { background:#241f3a; border:1px solid #3a3358; border-radius:4px; padding:1px 6px; font-size:11px; }
  @media (max-width:820px){ .grid2 { grid-template-columns:1fr; } }
</style>
</head>
<body>
<div class="wrap">
  <h1>像素人物审美 · 审片画廊 <span class="badge" id="badge">__VERDICT__</span></h1>
  <div class="sub">48×64 / 4.7 头身 / 固定调色板　·　四个角色 × 十项量化指标 = __TOTAL__ 项，通过 __PASSED__ 项。
    按 <kbd>1</kbd>~<kbd>4</kbd> 切换视图。</div>

  <div class="tabs">
    <button data-i="0" class="on">① 四人对照</button>
    <button data-i="1">② 剪影测试</button>
    <button data-i="2">③ 反面图鉴</button>
    <button data-i="3">④ 指标报告</button>
  </div>

  <div class="panel on" id="p0"><img src="__IMG_LINEUP__" alt="四人对照">
    <div class="cap">形状语言：方=稳重 / 尖=神秘 / 斜=机敏 / 圆=亲和。底部是尺度退化演示：把 48px 稿硬缩到 24 / 12，五官立刻糊成团，所以小尺寸必须主动省略细节，而不是靠缩放。</div></div>
  <div class="panel" id="p1"><img src="__IMG_SIL__" alt="剪影测试">
    <div class="cap">把角色压成 1bit 纯白剪影后仍能分辨身份，造型才成立。四个外轮廓分别靠宽肩方甲、尖帽 A 字袍、兜帽斜披风、宽檐帽圆背包区分；加颜色救不回一团糊的剪影。</div></div>
  <div class="panel" id="p2"><img src="__IMG_BAD__" alt="反面图鉴">
    <div class="cap">1 个规范稿 + 6 个错误示范。右侧「指标报告」里可以看到，这些错误不是靠肉眼说说，而是被同一套检查器逐项抓出来的。</div></div>
  <div class="panel" id="p3">
    <div class="grid2">
      <div><img src="__IMG_CHECK__" alt="量化检查表"></div>
      <div>
        <table id="metrics"><thead><tr><th>检查项</th><th>阈值</th><th id="h0">—</th><th id="h1">—</th><th id="h2">—</th><th id="h3">—</th></tr></thead><tbody></tbody></table>
        <div class="ev" style="margin-top:14px"><h3>反面图鉴的量化证据</h3><div id="evidence"></div></div>
      </div>
    </div>
    <div class="cap">完整数值见 character_report.json 与 bad_case_evidence.json，改一行参数即可复现。</div>
  </div>

  <div class="foot">审美红线：整数网格 / NEAREST 整数倍 / 一张固定调色板 / 每种材质 3 档色阶 / 只描 1px 外缘 /
    点睛色 &lt;5% / 一个偏心视觉锚点 / 剪影连通。本页所有图片已内嵌，可离线单文件打开。</div>
</div>

<script>
const R = __REPORT__;
const KEYS = R.checks;
const CH = R.characters;
const names = Object.keys(CH);
['h0','h1','h2','h3'].forEach((id,i)=>document.getElementById(id).textContent = CH[names[i]].label.split(' ')[0]);
const fmt = {
  head_body_ratio:v=>v.toFixed(3), silhouette_components:v=>v+' 块',
  outline_gaps:v=>v+' px', buried_outline_px:v=>v+' px',
  accent_ratio:v=>(v*100).toFixed(1)+'%', tiny_component_px:v=>v+' px',
  ramp_luma_step:v=>v.toFixed(0), contrast_bg:v=>v.toFixed(0),
  asymmetry:v=>(v*100).toFixed(1)+'%', palette_purity_px:v=>v+' px',
};
const tb = document.querySelector('#metrics tbody');
KEYS.forEach(c=>{
  const tr=document.createElement('tr');
  let html='<td class="k">'+c.label+'</td><td class="k">'+c.rule+'</td>';
  names.forEach(n=>{
    const m=CH[n].metrics[c.key], good=CH[n].flags[c.key];
    html+='<td class="v'+(good?'':' bad')+'">'+fmt[c.key](m)+(good?' ✓':' ✗')+'</td>';
  });
  tr.innerHTML=html; tb.appendChild(tr);
});
const ev=document.getElementById('evidence');
Object.entries(R.bad_case_evidence).forEach(([k,v])=>{
  const d=document.createElement('div');
  d.innerHTML='<b>'+k+'</b> → '+(v.length? v.join(', ') : '无打回项（规范稿）');
  ev.appendChild(d);
});
const btns=[...document.querySelectorAll('.tabs button')], panels=[...document.querySelectorAll('.panel')];
function show(i){ btns.forEach((b,j)=>b.classList.toggle('on',j===i)); panels.forEach((p,j)=>p.classList.toggle('on',j===i)); }
btns.forEach((b,i)=>b.onclick=()=>show(i));
document.addEventListener('keydown',e=>{ const n=parseInt(e.key); if(n>=1&&n<=4) show(n-1); });
</script>
</body>
</html>
"""


def b64(path):
    with open(path, "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--examples", default="examples")
    ap.add_argument("--out", default="examples/preview.html")
    args = ap.parse_args()

    with open(os.path.join(args.examples, "character_report.json"), encoding="utf-8") as f:
        report = json.load(f)

    repl = {
        "__IMG_LINEUP__": b64(os.path.join(args.examples, "character_lineup.png")),
        "__IMG_SIL__": b64(os.path.join(args.examples, "silhouette_test.png")),
        "__IMG_BAD__": b64(os.path.join(args.examples, "anti_patterns.png")),
        "__IMG_CHECK__": b64(os.path.join(args.examples, "character_check.png")),
        "__REPORT__": json.dumps(report, ensure_ascii=False),
        "__VERDICT__": "PASS" if report["verdict"]["pass"] else "FIX",
        "__TOTAL__": str(report["total_checks"]),
        "__PASSED__": str(report["passed_checks"]),
    }
    html = TEMPLATE
    for k, v in repl.items():
        html = html.replace(k, v)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"[ok] gallery -> {args.out} ({len(html)} chars)")


if __name__ == "__main__":
    main()
