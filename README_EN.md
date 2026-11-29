<div align="center">

![Creative Taste Suite icon: a warm lantern and six component tiles](icon.png)

# Creative Taste Suite

**Six game-taste skills · Twelve verifiable showcases · One installable plugin bundle · A real playable game**

![DSH 0.2.2](https://img.shields.io/badge/DSH-0.2.2%2B-2ea44f) ![Host plugin](https://img.shields.io/badge/type-Host%20plugin-6f42c1) ![16 colors](https://img.shields.io/badge/palette-16%20colors-E8B84B) ![Seed 42](https://img.shields.io/badge/audio-seed%2042-7DB2BB) ![License MIT](https://img.shields.io/badge/license-MIT-green)

[中文 README](README.md)

> Lock the style family, palette and sound family before writing the first render call or oscillator.  
> Every rule is a machine-checkable number, not a vague adjective.

</div>

---

## ▶ Play online

[**Play Lantern Survivor**](https://qinuotu.github.io/dsh-pixel-creative-taste-suite/game/lantern-warden.html) · [GitHub Pages home](https://qinuotu.github.io/dsh-pixel-creative-taste-suite/)

<div align="center">
  <img src="screenshots/02-gameplay.png" alt="Lantern Survivor gameplay" width="860">
</div>

---

## What this is

A DeepSeek Harness bundle that merges six previously scattered taste skills into **one bundle with six independently switchable components**. Each component has its own settings page in the Plugins UI; saved values are injected into that skill body, so they stay stable across sessions.

> **Read this first:** these skills are made for **text models**, not for magically producing good art. Text models usually avoid drawing, so spell out the art style, what should be drawn and what must appear in the scene when you make a wish or write a prompt. In every development prompt, state explicitly: **textures and animation frames must be drawn directly — no placeholders, grey boxes or "replace it later" assets.**

| Component | Skill | Scope |
|---|---|---|
| Game art direction | `game-dev-taste` | Style family, Art Bible, golden sample, HUD and juice |
| Hand-drawn pixel art | `pixel-art-taste` | Grid discipline, limited palette, ramps, indexed PNG |
| Pixel characters | `pixel-character-aesthetics` | Silhouette, proportions, 10 measurable metrics |
| Pixel frame animation | `pixel-frame-animation` | Frame-to-frame coherence, loop closure, five metrics |
| RPG pixel assets | `pixel-rpg-assets` | Tiles, decorations and UI icon sheets |
| Procedural audio | `procedural-audio-taste` | Sound family, AUDIO_BIBLE, SFX and adaptive music |

---

## Twelve showcases

### Game art direction

**Showcase 1 — [HUD readability](demos/gdd-01-hud-320x180.png)**: five information layers — health, level, timer, minimap and lantern gauge — share one 320×180 frame.

<div align="center"><img src="demos/gdd-01-hud-320x180.png" alt="HUD readability test" width="640"></div>

**Showcase 2 — [ART_BIBLE.md](demos/gdd-02-ART_BIBLE.md)**: style family, mood layer, 12 visual rules, eight bans and HUD feedback tiers, all written as numbers. Passes the skill's mechanical checker.

### Hand-drawn pixel art

**Showcase 1 — [32×32 golden sprite](demos/pixel-01-golden-sprite-1x.png)** · [4× nearest](demos/pixel-01-golden-sprite-4x.png): fixed 8-colour ramp, 1px outer outline, hue-shifted shading, no isolated pixels and no antialiasing.

<div align="center">
  <img src="demos/pixel-01-golden-sprite-1x.png" alt="32x32 golden sprite at 1x" width="128">
  <img src="demos/pixel-01-golden-sprite-4x.png" alt="32x32 golden sprite at 4x" width="256">
</div>

**Showcase 2 — [Four-way seam check](demos/pixel-02-tile-seam-check.png)**: grass, stone, water and wood tiles side by side; edges match in all four directions.

<div align="center"><img src="demos/pixel-02-tile-seam-check.png" alt="Tile seam check" width="512"></div>

### Pixel characters

**Showcase 1 — [Four-character lineup](demos/char-01-lineup-4x.png)**: 48×64, 4.7 heads tall, square / pointed / round / slim shape languages; one off-centre anchor per character, accent colour under 5%.

<div align="center"><img src="demos/char-01-lineup-4x.png" alt="Four character lineup" width="828"></div>

**Showcase 2 — [1-bit silhouette test](demos/char-02-silhouette-1bit.png)**: all four remain identifiable after a single-colour reduction, with one connected component each.

<div align="center"><img src="demos/char-02-silhouette-1bit.png" alt="1-bit silhouette test" width="828"></div>

### Pixel frame animation

**Showcase 1 — [8-frame sprite sheet](demos/anim-01-spritesheet-8frames.png)**: driven by the integer keyframe table `SWING=[0,1,2,1,0,-1,-2,-1]`; every step is ≤1px and no `round(sin())` quantisation is used.

<div align="center"><img src="demos/anim-01-spritesheet-8frames.png" alt="8-frame sprite sheet" width="552"></div>

**Showcase 2 — [Seamless loop GIF](demos/anim-02-loop.gif) and [coherence report](demos/anim-02-coherence.json)**: 8 frames, 110 ms each, one fixed palette; global shift is aligned before local change is measured, and the loop point has no dead frame.

<div align="center"><img src="demos/anim-02-loop.gif" alt="8-frame seamless loop" width="256"></div>

### 16-bit RPG assets

**Showcase 1 — [6×6 terrain tileset](demos/rpg-01-tileset-6x6.png)**: 12 terrain families, 32×32 logical pixels, four-way seamless, one upper-left light source.

<div align="center"><img src="demos/rpg-01-tileset-6x6.png" alt="16-bit RPG tileset" width="656"></div>

**Showcase 2 — [8×4 UI icon sheet](demos/rpg-02-icon-sheet-8x4.png)**: 32 icons, 1px `#1A1A22` outline, warm-gold and cool-blue accents, readable at 16×16.

<div align="center"><img src="demos/rpg-02-icon-sheet-8x4.png" alt="16-bit RPG icon sheet" width="548"></div>

### Procedural audio

**Showcase 1 — [AUDIO_BIBLE.md](demos/audio-01-AUDIO_BIBLE.md)**: frequency bands, envelopes, jitter, loudness, space and performance budget all given as numbers; passes the mechanical checker.

**Showcase 2 — [Golden tone WAV](demos/audio-02-golden-tone.wav) / [parameters](demos/audio-02-params.json) / [waveform](demos/audio-02-waveform.png)**: seed 42, 440 Hz + 441.3 Hz detuned FM, 8 ms noise transient, three short reverb tails, target -16 LUFS.

<audio controls preload="none" src="demos/audio-02-golden-tone.wav"></audio>

**Showcase 3 — [Mini-suite demo](demos/audio-03-mini-suite.wav) / [parameters](demos/audio-03-params.json) / [waveform](demos/audio-03-waveform.png)**: eight bars at 110 BPM over Am–F–C–G; four stems — bass, pad, bell and noise bed; the pad uses a 180 ms crossfade between chords, seed 42 is fixed and `Math.random()` is never used.

<audio controls preload="none" src="demos/audio-03-mini-suite.wav"></audio>

---

## Apple pixel-art practice

One fixed 8-colour palette across an apple, a sword, a rabbit and a same-scene check.

<div align="center">
  <img src="extras/apple-pixel-art/apple.preview.png" alt="Apple pixel art" width="460">
  <img src="extras/apple-pixel-art/sword.preview.png" alt="Sword pixel art" width="460">
  <img src="extras/apple-pixel-art/rabbit.preview.png" alt="Rabbit pixel art" width="460">
  <img src="extras/apple-pixel-art/scene-all.png" alt="Combined apple pixel-art scene" width="460">
  <img src="extras/apple-pixel-art/scene-check.png" alt="Same-scene pixel-art check" width="460">
</div>

---

## Shared palette

| Ink | Shadow | Deep moss | Moss | Light moss | Deep wood | Wood | Light wood |
|---|---|---|---|---|---|---|---|
| `#1A1A22` | `#252B3B` | `#3D5A4C` | `#5C8064` | `#8FB083` | `#6B4A32` | `#9A7048` | `#C99B63` |

| Grey | Slate | Deep lake | Lake | Light lake | Leaf | Lantern gold | Danger red |
|---|---|---|---|---|---|---|---|
| `#4A4A55` | `#777581` | `#3E6E78` | `#7DB2BB` | `#A8D0D2` | `#C7D6A0` | `#E8B84B` | `#C0503C` |

Four rules run through every showcase:

1. **Native resolution is the only source of truth** — draw at 1:1, enlarge only by an integer factor with nearest neighbour.
2. **Palette first** — lock the palette and ramps before placing a pixel or writing an oscillator.
3. **Shift hue for shading** — cool shadows, warm highlights, never plain black or white overlays.
4. **Reproducibility** — fixed palettes and integer tables for visuals, fixed seeds for audio, no random scatter and no `Math.random()`.

---

## One-line install

Paste this single line into the DSH plugin install field:

```text
github:QiNuoTu/dsh-pixel-creative-taste-suite
```

The repository root is **one** installable bundle. Settings live on the included component's row page, following the `dsh-ops` pattern: six component cards with their own toggles and parameters, saved back to that row. No second package is needed.

---

## Regenerate the showcases

```bash
python make_icon.py      # project icon
python generate_demos.py # twelve showcases
python generate_music.py # mini-suite demo
```

Only Pillow and NumPy are used, with seed 42 fixed throughout. The two specifications can be checked separately:

```bash
node plugins/dsh-creative-taste-suite/.dsh/skills/game-dev-taste/scripts/check-art-bible.mjs demos/gdd-02-ART_BIBLE.md
node plugins/dsh-creative-taste-suite/.dsh/skills/procedural-audio-taste/scripts/check-audio-bible.mjs demos/audio-01-AUDIO_BIBLE.md
```

### Layout

```text
.
├── README.md / README_EN.md / LICENSE / icon.png
├── index.html                          GitHub Pages home
├── cordis.patch.yml                    Loader patch for one-line install
├── .github/workflows/deploy-pages.yml  Pages deployment workflow
├── make_icon.py / generate_demos.py / generate_music.py
├── plugins/                            main plugin source and six skill packages
├── demos/                              twelve showcases plus the mini-suite
├── extras/apple-pixel-art/             apple practice artwork
├── game/lantern-warden.html            Lantern Survivor source file
└── screenshots/                        gameplay screenshots
```

---

## License

[MIT](LICENSE).

---

## Real game: Lantern Survivor

<div align="center">
  <img src="screenshots/01-title.png" alt="Title screen" width="640">
  <img src="screenshots/02-gameplay.png" alt="Gameplay" width="860">
  <img src="screenshots/03-aesthetic-lab.png" alt="Aesthetic lab" width="640">
</div>

- [Title screen](screenshots/01-title.png) — 320×180 logical pixels, integer nearest, seeded audio, 12 enemies and 8 weapons.
- [Gameplay](screenshots/02-gameplay.png) — warm lantern against cold shadow, automatic attacks, readable information hierarchy.
- [Aesthetic lab](screenshots/03-aesthetic-lab.png) — palette, sprite sheets, character and hair frames, seasons and day/night parameters side by side.
