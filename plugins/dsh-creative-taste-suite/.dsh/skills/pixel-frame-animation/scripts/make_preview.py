#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成单文件交互审片台 / Self-contained frame-review player

把 8 帧 PNG 以 base64 内嵌进 HTML，所以 preview.html 可以脱离目录、直接双击打开，
不依赖 fetch（file:// 下会被 CORS 拦）、也不需要任何外部资源。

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
<title>像素奔跑循环 · 逐帧审片台</title>
<style>
  * { box-sizing: border-box; }
  body {
    margin: 0; padding: 32px 20px 48px;
    background: #0d0b14; color: #e9e4f5;
    font-family: "WenQuanYi Micro Hei", "PingFang SC", "Microsoft YaHei", system-ui, sans-serif;
  }
  .wrap { max-width: 1080px; margin: 0 auto; }
  h1 { font-size: 22px; margin: 0 0 6px; letter-spacing: .5px; }
  .sub { color: #8b84a6; font-size: 13px; margin-bottom: 22px; line-height: 1.7; }
  .metrics { display: grid; grid-template-columns: repeat(6, 1fr); gap: 8px; margin-bottom: 20px; }
  .metric { background: #171426; border: 1px solid #2a2540; border-radius: 8px; padding: 10px 12px; }
  .metric .k { font-size: 11px; color: #8b84a6; margin-bottom: 5px; }
  .metric .v { font-size: 17px; font-weight: 700; color: #f0d66a; font-variant-numeric: tabular-nums; }
  .badge { display: inline-block; padding: 3px 10px; border-radius: 999px; font-size: 12px;
           background: #173a2b; color: #7ce6a8; border: 1px solid #2c6b4b; margin-left: 8px; }
  .main { display: grid; grid-template-columns: 520px 1fr; gap: 20px; align-items: start; }
  .stage {
    position: relative; width: 512px; height: 512px; background: #1a1826;
    border: 1px solid #2a2540; border-radius: 10px; overflow: hidden;
  }
  .stage img { position: absolute; inset: 0; width: 512px; height: 512px;
               image-rendering: pixelated; image-rendering: crisp-edges; }
  #onion { opacity: .32; display: none; }
  .frameno { position: absolute; right: 12px; top: 10px; font-size: 12px;
             color: #8b84a6; background: rgba(13,11,20,.72); padding: 3px 8px; border-radius: 4px; }
  .panel { background: #171426; border: 1px solid #2a2540; border-radius: 10px; padding: 18px; }
  .row { display: flex; gap: 8px; align-items: center; margin-bottom: 14px; flex-wrap: wrap; }
  button {
    background: #241f3a; color: #e9e4f5; border: 1px solid #3a3358; border-radius: 7px;
    padding: 9px 14px; font-size: 13px; cursor: pointer; font-family: inherit;
  }
  button:hover { background: #322a4d; border-color: #5a4d85; }
  button.primary { background: #3a7ca5; border-color: #5aa0c8; color: #fff; font-weight: 700; min-width: 96px; }
  button.primary:hover { background: #4a90ba; }
  label.ck { display: flex; align-items: center; gap: 7px; font-size: 13px; color: #c3bcd8; cursor: pointer; }
  input[type=range] { width: 150px; accent-color: #f0d66a; }
  .big { font-size: 40px; font-weight: 800; color: #f0d66a; font-variant-numeric: tabular-nums; line-height: 1; }
  .big small { font-size: 14px; color: #8b84a6; font-weight: 400; }
  .hint { font-size: 12px; color: #8b84a6; line-height: 1.8; margin-top: 4px; }
  .strip { display: grid; grid-template-columns: repeat(8, 1fr); gap: 6px; margin-top: 14px; }
  .strip img { width: 100%; aspect-ratio: 1; image-rendering: pixelated; cursor: pointer;
               border: 2px solid transparent; border-radius: 5px; background: #1a1826; }
  .strip img.on { border-color: #f0d66a; }
  .strip span { display: block; text-align: center; font-size: 10px; color: #8b84a6; margin-top: 3px; }
  .foot { margin-top: 22px; font-size: 12.5px; color: #8b84a6; line-height: 1.9;
          border-top: 1px solid #2a2540; padding-top: 16px; }
  kbd { background: #241f3a; border: 1px solid #3a3358; border-radius: 4px; padding: 1px 6px; font-size: 11px; }
  @media (max-width: 900px) { .main { grid-template-columns: 1fr; } .metrics { grid-template-columns: repeat(3, 1fr); }
    .stage { width: 100%; height: auto; aspect-ratio: 1; } .stage img { width: 100%; height: 100%; } }
</style>
</head>
<body>
<div class="wrap">
  <h1>像素奔跑循环 · 逐帧审片台 <span class="badge" id="badge">__VERDICT__</span></h1>
  <div class="sub">8 帧 / 32×32 / 固定调色板 / NEAREST 放大　·　用洋葱皮逐帧走一遍，确认变化只落在四肢与披风上。</div>

  <div class="metrics">
    <div class="metric"><div class="k">平均变化率</div><div class="v">__AVG__%</div></div>
    <div class="metric"><div class="k">节奏比 最大/最小</div><div class="v">__RATIO__</div></div>
    <div class="metric"><div class="k">闭合差 7→0</div><div class="v">__CLOSURE__%</div></div>
    <div class="metric"><div class="k">核心区错位</div><div class="v">__CORE__ px</div></div>
    <div class="metric"><div class="k">静止区闪动</div><div class="v">__FLICKER__ px</div></div>
    <div class="metric"><div class="k">体积波动</div><div class="v">__VOL__%</div></div>
  </div>

  <div class="main">
    <div class="stage">
      <img id="cur" alt="current frame">
      <img id="onion" alt="onion skin">
      <div class="frameno" id="fn">F00 / 8</div>
    </div>

    <div class="panel">
      <div class="row">
        <button class="primary" id="play">▶ 播放</button>
        <button id="prev">⏮ 上一帧</button>
        <button id="next">下一帧 ⏭</button>
      </div>
      <div class="row">
        <span style="font-size:12px;color:#8b84a6">速度</span>
        <input type="range" id="speed" min="50" max="320" step="10" value="110">
        <span id="speedv" style="font-size:12px;color:#c3bcd8">110 ms/帧</span>
      </div>
      <div class="row">
        <label class="ck"><input type="checkbox" id="onionck"> 洋葱皮（叠加前一帧）</label>
      </div>
      <div class="row" style="margin-top:4px">
        <div class="big"><span id="bignum">00</span> <small>/ 07</small></div>
      </div>
      <div class="hint">空格 = 播放/暂停　<kbd>←</kbd> <kbd>→</kbd> = 逐帧<br>
        把速度拉到 300ms 慢放最容易暴露跳帧；洋葱皮用来看相邻帧的位移是否只有 1px。</div>
      <div class="strip" id="strip"></div>
    </div>
  </div>

  <div class="foot">
    判定口径：先按整体抬升把相邻帧对齐，再比较局部动作；灰=静止，红=新增，蓝=消失。
    完整差异图见 <b>coherence_check.png</b>，逐对指标见 <b>coherence_report.json</b>。
    本页所有帧已内嵌，可离线、单文件打开。
  </div>
</div>

<script>
const FRAMES = __FRAMES__;
const N = FRAMES.length;
let idx = 0, playing = false, timer = null, speed = 110;

const cur = document.getElementById('cur');
const onion = document.getElementById('onion');
const strip = document.getElementById('strip');

FRAMES.forEach((src, i) => {
  const box = document.createElement('div');
  const im = document.createElement('img');
  im.src = src; im.dataset.i = i; im.title = 'F' + String(i).padStart(2, '0');
  im.onclick = () => { pause(); setFrame(i); };
  const cap = document.createElement('span'); cap.textContent = String(i).padStart(2, '0');
  box.appendChild(im); box.appendChild(cap); strip.appendChild(box);
});

function setFrame(i) {
  idx = (i + N) % N;
  cur.src = FRAMES[idx];
  onion.src = FRAMES[(idx - 1 + N) % N];
  document.getElementById('fn').textContent = 'F' + String(idx).padStart(2, '0') + ' / ' + N;
  document.getElementById('bignum').textContent = String(idx).padStart(2, '0');
  [...strip.querySelectorAll('img')].forEach(im => im.classList.toggle('on', +im.dataset.i === idx));
}
function tick() { setFrame(idx + 1); timer = setTimeout(tick, speed); }
function play() { if (playing) return; playing = true; document.getElementById('play').textContent = '⏸ 暂停'; tick(); }
function pause() { playing = false; clearTimeout(timer); document.getElementById('play').textContent = '▶ 播放'; }

document.getElementById('play').onclick = () => playing ? pause() : play();
document.getElementById('prev').onclick = () => { pause(); setFrame(idx - 1); };
document.getElementById('next').onclick = () => { pause(); setFrame(idx + 1); };
document.getElementById('speed').oninput = e => {
  speed = +e.target.value;
  document.getElementById('speedv').textContent = speed + ' ms/帧';
  if (playing) { clearTimeout(timer); timer = setTimeout(tick, speed); }
};
document.getElementById('onionck').onchange = e => { onion.style.display = e.target.checked ? 'block' : 'none'; };
document.addEventListener('keydown', e => {
  if (e.code === 'Space') { e.preventDefault(); playing ? pause() : play(); }
  if (e.code === 'ArrowLeft') { pause(); setFrame(idx - 1); }
  if (e.code === 'ArrowRight') { pause(); setFrame(idx + 1); }
});

setFrame(0);
play();
</script>
</body>
</html>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--examples", default="examples")
    ap.add_argument("--out", default="examples/preview.html")
    args = ap.parse_args()

    frames = []
    fdir = os.path.join(args.examples, "frames")
    for name in sorted(os.listdir(fdir)):
        if name.lower().endswith(".png"):
            with open(os.path.join(fdir, name), "rb") as f:
                frames.append("data:image/png;base64," + base64.b64encode(f.read()).decode())
    if not frames:
        raise SystemExit("frames/ 里没有 PNG，请先运行 render_frames.py")

    rpath = os.path.join(args.examples, "coherence_report.json")
    r = {}
    if os.path.exists(rpath):
        with open(rpath, encoding="utf-8") as f:
            r = json.load(f)

    ratio = round(r.get("max_change_ratio", 0) / max(r.get("min_change_ratio", 1), 1e-6), 2)
    repl = {
        "__FRAMES__": json.dumps(frames),
        "__VERDICT__": "PASS" if r.get("verdict", {}).get("pass") else "CHECK",
        "__AVG__": f'{r.get("avg_change_ratio", 0) * 100:.1f}',
        "__RATIO__": f"{ratio:.2f}",
        "__CLOSURE__": f'{r.get("closure_ratio", 0) * 100:.1f}',
        "__CORE__": str(r.get("core_total_changed", "-")),
        "__FLICKER__": str(r.get("flicker_core", "-")),
        "__VOL__": f'{r.get("volume_variation", 0) * 100:.1f}',
    }
    html = TEMPLATE
    for k, v in repl.items():
        html = html.replace(k, v)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"[ok] {len(frames)} frames embedded -> {args.out}")


if __name__ == "__main__":
    main()
