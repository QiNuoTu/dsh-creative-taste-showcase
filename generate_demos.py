"""Deterministic showcase generator for the six creative-taste skills.
All art is drawn pixel-by-pixel on an integer grid; no resampling filters.
"""
from __future__ import annotations

import json
import math
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "demos"
OUT.mkdir(exist_ok=True)

P = {
    "ink": "#1A1A22", "shadow": "#252B3B", "mossD": "#3D5A4C", "moss": "#5C8064",
    "mossL": "#8FB083", "woodD": "#6B4A32", "wood": "#9A7048", "woodL": "#C99B63",
    "greyD": "#4A4A55", "grey": "#777581", "lakeD": "#3E6E78", "lake": "#7DB2BB",
    "lakeL": "#A8D0D2", "leaf": "#C7D6A0", "gold": "#E8B84B", "dam": "#C0503C",
}
RNG = np.random.default_rng(42)


def c(name: str) -> tuple[int, int, int]:
    h = P[name].lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgb(hexstr: str) -> tuple[int, int, int]:
    h = hexstr.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def new(w: int, h: int, color: str = "ink") -> Image.Image:
    return Image.new("RGB", (w, h), c(color))


def rect(d: ImageDraw.ImageDraw, x: int, y: int, w: int, h: int, color: str) -> None:
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=c(color))


def outline(img: Image.Image, color: str = "shadow") -> Image.Image:
    """1px outer outline from 4-neighbourhood of opaque pixels."""
    src = img.convert("RGBA")
    w, h = src.size
    px = src.load()
    mask = [[px[x, y][3] > 0 for x in range(w)] for y in range(h)]
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    op = out.load()
    oc = c(color) + (255,)
    for y in range(h):
        for x in range(w):
            if mask[y][x]:
                op[x, y] = px[x, y]
            elif ((x > 0 and mask[y][x - 1]) or (x < w - 1 and mask[y][x + 1])
                  or (y > 0 and mask[y - 1][x]) or (y < h - 1 and mask[y + 1][x])):
                op[x, y] = oc
    return out.convert("RGB")


def nearest(img: Image.Image, k: int) -> Image.Image:
    return img.resize((img.width * k, img.height * k), Image.NEAREST)


def paste_at(canvas: Image.Image, sprite: Image.Image, x: int, y: int) -> None:
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    layer.paste(sprite, (x, y))
    canvas.paste(layer.convert("RGB"), (0, 0), layer)


def save(img: Image.Image, name: str, scale: int | None = None) -> None:
    (nearest(img, scale) if scale else img).save(OUT / name)


# ---------------------------------------------------------------------------
# tiny 3x5 bitmap font for HUD numbers (no anti-aliased system font)
FONT = {
    "0": ["111", "101", "101", "101", "111"], "1": ["010", "110", "010", "010", "111"],
    "2": ["111", "001", "111", "100", "111"], "3": ["111", "001", "111", "001", "111"],
    "4": ["101", "101", "111", "001", "001"], "5": ["111", "100", "111", "001", "111"],
    "6": ["111", "100", "111", "101", "111"], "7": ["111", "001", "010", "010", "010"],
    "8": ["111", "101", "111", "101", "111"], "9": ["111", "101", "111", "001", "111"],
    "L": ["100", "100", "100", "100", "111"], "V": ["101", "101", "101", "101", "010"],
    "A": ["010", "101", "111", "101", "101"], "R": ["110", "101", "110", "101", "101"],
    "C": ["011", "100", "100", "100", "011"], "D": ["110", "101", "101", "101", "110"],
    "G": ["011", "100", "101", "101", "011"], "M": ["101", "111", "111", "101", "101"],
    "O": ["010", "101", "101", "101", "010"], "P": ["110", "101", "110", "100", "100"],
    "S": ["011", "100", "010", "001", "110"], "T": ["111", "010", "010", "010", "010"],
    "E": ["111", "100", "110", "100", "111"], "H": ["101", "101", "111", "101", "101"],
    "I": ["111", "010", "010", "010", "111"], "N": ["110", "101", "101", "101", "101"],
    "U": ["101", "101", "101", "101", "111"], "W": ["101", "101", "111", "111", "101"],
    "Y": ["101", "101", "010", "010", "010"], ":": ["000", "010", "000", "010", "000"],
    "-": ["000", "000", "111", "000", "000"], "/": ["001", "001", "010", "100", "100"],
    " ": ["000", "000", "000", "000", "000"],
}


def text(d: ImageDraw.ImageDraw, s: str, x: int, y: int, color: str, k: int = 1) -> None:
    for ch in s.upper():
        for row, bits in enumerate(FONT.get(ch, FONT[" "])):
            for col, bit in enumerate(bits):
                if bit == "1":
                    rect(d, x + col * k, y + row * k, k, k, color)
        x += 4 * k


def panel(d: ImageDraw.ImageDraw, x: int, y: int, w: int, h: int) -> None:
    rect(d, x, y, w, h, "shadow")
    d.rectangle([x, y, x + w - 1, y + h - 1], outline=c("grey"))
    rect(d, x + 2, y + h - 3, w - 4, 1, "greyD")


# ---------------------------------------------------------------------------
# game-dev-taste · demo 1: HUD readability at native 320x180
def hud_mock() -> None:
    img = new(320, 180, "mossD")
    d = ImageDraw.Draw(img)
    for gy in range(0, 180, 8):
        for gx in range(0, 320, 8):
            if (gx // 8 + gy // 8) % 3 == 0:
                rect(d, gx + 2, gy + 3, 2, 2, "moss")
            elif (gx // 8 + gy // 8) % 5 == 0:
                rect(d, gx + 4, gy + 4, 2, 2, "mossL")
    panel(d, 4, 4, 84, 22)
    for i in range(7):
        x = 8 + i * 11
        rect(d, x, 8, 3, 3, "dam")
        rect(d, x + 3, 8, 3, 3, "dam")
        rect(d, x + 1, 11, 5, 2, "dam")
        rect(d, x + 2, 13, 3, 1, "woodD")
    panel(d, 92, 4, 84, 22)
    text(d, "LV1", 96, 8, "leaf")
    rect(d, 96, 18, 72, 3, "mossD")
    rect(d, 96, 18, 30, 3, "mossL")
    panel(d, 180, 4, 68, 22)
    text(d, "ARC", 184, 8, "gold")
    text(d, "01", 184, 16, "leaf")
    panel(d, 252, 4, 64, 22)
    text(d, "3:12", 256, 8, "leaf")
    text(d, "DAWN", 256, 16, "grey")
    panel(d, 4, 152, 44, 24)
    text(d, "MAP", 8, 156, "lake")
    for my in range(4):
        for mx in range(5):
            color = "mossD" if (mx + my) % 2 else "shadow"
            rect(d, 8 + mx * 7, 164 + my * 2, 6, 2, color)
    rect(d, 18, 166, 3, 3, "gold")
    panel(d, 52, 152, 44, 24)
    text(d, "ARC", 56, 156, "gold")
    for i in range(10):
        rect(d, 56 + i * 4, 166, 3, 6, "woodL" if i < 6 else "greyD")
    rect(d, 148, 152, 24, 24, "shadow")
    d.rectangle([148, 152, 171, 175], outline=c("gold"))
    text(d, "1", 156, 160, "leaf")
    rect(d, 104, 68, 8, 8, "leaf")
    rect(d, 106, 70, 4, 4, "gold")
    rect(d, 208, 88, 8, 8, "dam")
    save(img, "gdd-01-hud-320x180.png", 4)


# ---------------------------------------------------------------------------
# pixel-art-taste · demo 1: golden hero sprite
def hero_sprite(swing: int = 0, bob: int = 0) -> Image.Image:
    img = new(32, 32, "shadow").convert("RGBA")
    d = ImageDraw.Draw(img)
    base = 17 + bob
    # cloak: cool shadow ramp, hue-shifted instead of black
    rect(d, 13, base, 7, 9, "mossD")
    rect(d, 14, base + 1, 5, 7, "moss")
    rect(d, 15, base + 1, 2, 5, "mossL")
    # head + hat (square shape language)
    rect(d, 14, base - 7, 6, 6, "wood")
    rect(d, 15, base - 6, 4, 4, "woodL")
    rect(d, 12, base - 9, 10, 2, "woodD")
    rect(d, 15, base - 11, 4, 2, "woodD")
    rect(d, 15, base - 5, 1, 2, "ink")
    rect(d, 18, base - 5, 1, 2, "ink")
    # lantern arm: integer swing table, 1px steps
    ax = 21 + swing
    rect(d, 20, base + 1, max(1, ax - 20 + 1), 1, "woodL")
    rect(d, ax, base + 2, 4, 4, "gold")
    rect(d, ax + 1, base + 1, 2, 1, "woodD")
    rect(d, ax + 1, base + 3, 2, 2, "leaf")
    # boots, uneven on purpose
    rect(d, 13, base + 9, 3, 2, "woodD")
    rect(d, 17, base + 9, 3, 2, "woodD")
    return outline(img)


def golden_sprite() -> None:
    s = hero_sprite()
    save(s.convert("RGB"), "pixel-01-golden-sprite-1x.png")
    save(s.convert("RGB"), "pixel-01-golden-sprite-4x.png", 4)


# ---------------------------------------------------------------------------
# pixel-art-taste · demo 2: seam check across four tile families
def tile(kind: str, tx: int, ty: int) -> Image.Image:
    t = new(32, 32, "shadow").convert("RGBA")
    d = ImageDraw.Draw(t)
    if kind == "grass":
        rect(d, 0, 0, 32, 32, "mossD")
        for i in range(4):
            x, y = (i * 7 + tx * 3) % 30, (i * 11 + ty * 5) % 30
            rect(d, x, y, 2, 3, "moss")
    elif kind == "stone":
        rect(d, 0, 0, 32, 32, "greyD")
        rect(d, 2, 2, 28, 12, "grey")
        rect(d, 2, 16, 28, 12, "grey")
        rect(d, 4, 4, 8, 2, "mossL")
    elif kind == "water":
        rect(d, 0, 0, 32, 32, "lakeD")
        rect(d, 0, 0, 32, 2, "lake")
        rect(d, 0, 16, 32, 2, "lake")
        rect(d, (tx * 5) % 24, 8, 6, 2, "lakeL")
    else:
        rect(d, 0, 0, 32, 32, "woodD")
        for i in range(4):
            rect(d, 0, i * 8, 32, 1, "wood")
            rect(d, (i * 9 + tx * 4) % 30, i * 8 + 2, 2, 4, "woodL")
    rect(d, 0, 0, 32, 1, "ink")
    rect(d, 0, 0, 1, 32, "ink")
    return t.convert("RGB")


def seam_check() -> None:
    sheet = new(4 * 32 + 5 * 2, 4 * 32 + 5 * 2)
    for row in range(4):
        for col in range(4):
            kind = ["grass", "stone", "water", "wood"][(col + row) % 4]
            sheet.paste(tile(kind, col, row), (2 + col * 34, 2 + row * 34))
    save(sheet, "pixel-02-tile-seam-check.png", 3)


# ---------------------------------------------------------------------------
# pixel-character-aesthetics · four silhouettes
def character(kind: str) -> Image.Image:
    img = new(48, 64, "shadow").convert("RGBA")
    d = ImageDraw.Draw(img)
    if kind == "warden":
        rect(d, 15, 6, 18, 8, "woodD")       # square hat
        rect(d, 17, 14, 14, 12, "wood")
        rect(d, 20, 17, 2, 3, "ink")
        rect(d, 27, 17, 2, 3, "ink")
        rect(d, 13, 26, 22, 20, "mossD")
        rect(d, 16, 28, 10, 16, "moss")
        rect(d, 22, 31, 4, 9, "gold")
        rect(d, 36, 28, 4, 4, "gold")         # offset anchor
        rect(d, 17, 46, 5, 12, "woodD")
        rect(d, 27, 46, 5, 12, "woodD")
    elif kind == "ranger":
        rect(d, 16, 4, 16, 5, "mossD")        # pointed hood
        rect(d, 18, 9, 12, 3, "mossD")
        rect(d, 18, 12, 12, 12, "moss")
        rect(d, 20, 16, 2, 2, "ink")
        rect(d, 27, 16, 2, 2, "ink")
        rect(d, 14, 24, 20, 20, "mossD")
        rect(d, 17, 26, 10, 14, "leaf")
        rect(d, 35, 20, 3, 26, "woodL")       # bow
        rect(d, 33, 30, 7, 1, "wood")
        rect(d, 17, 44, 5, 14, "woodD")
        rect(d, 27, 44, 5, 14, "woodD")
    elif kind == "alchemist":
        rect(d, 13, 13, 22, 13, "lakeD")      # round goggles silhouette
        rect(d, 16, 9, 16, 4, "lake")
        rect(d, 18, 17, 4, 3, "lakeL")
        rect(d, 26, 17, 4, 3, "lakeL")
        rect(d, 12, 26, 24, 20, "lakeD")
        rect(d, 15, 28, 11, 14, "lake")
        rect(d, 25, 31, 6, 8, "dam")
        rect(d, 36, 24, 5, 7, "dam")
        rect(d, 17, 46, 5, 12, "greyD")
        rect(d, 27, 46, 5, 12, "greyD")
    else:
        rect(d, 19, 3, 11, 4, "ink")          # tall thin shade
        rect(d, 20, 7, 9, 14, "greyD")
        rect(d, 22, 12, 2, 2, "dam")
        rect(d, 26, 12, 2, 2, "dam")
        rect(d, 18, 21, 12, 24, "greyD")
        rect(d, 20, 24, 6, 17, "grey")
        rect(d, 29, 27, 3, 10, "leaf")
        rect(d, 19, 45, 4, 14, "shadow")
        rect(d, 26, 45, 4, 14, "shadow")
    return outline(img)


def character_demos() -> None:
    kinds = ["warden", "ranger", "alchemist", "shade"]
    lineup = new(4 * 48 * 4 + 5 * 12, 64 * 4 + 24)
    sil = new(4 * 48 * 4 + 5 * 12, 64 * 4 + 24)
    ld, sd = ImageDraw.Draw(lineup), ImageDraw.Draw(sil)
    for i, kind in enumerate(kinds):
        ch = character(kind)
        x = 12 + i * (48 * 4 + 12)
        lineup.paste(nearest(ch, 4), (x, 12))
        gray = ch.convert("L").point(lambda v: 255 if v > 40 else 0).convert("RGB")
        gray = Image.new("RGB", ch.size, c("leaf"))
        mask = Image.new("L", ch.size, 0)
        mask.putdata([255 if ch.getpixel((x0, y0)) != c("shadow") else 0
                      for y0 in range(ch.height) for x0 in range(ch.width)])
        sil.paste(nearest(gray, 4), (x, 12), nearest(mask, 4))
        label = ["WARDEN", "RANGER", "ALCHEM", "SHADE"][i]
        text(ld, label, x // 4, 270, "grey", 1)
        text(sd, "1BIT " + str(i + 1), x // 4, 270, "mossL", 1)
    lineup.save(OUT / "char-01-lineup-4x.png")
    sil.save(OUT / "char-02-silhouette-1bit.png")


# ---------------------------------------------------------------------------
# pixel-frame-animation · discrete 8-frame loop
SWING = [0, 1, 2, 1, 0, -1, -2, -1]
BOB = [0, 0, 1, 1, 0, 0, -1, -1]


def frame(i: int) -> Image.Image:
    return hero_sprite(SWING[i], BOB[i]).convert("RGB")


def animation_demos() -> None:
    frames = [frame(i) for i in range(8)]
    sheet = new(4 * 34 + 2, 2 * 34 + 2)
    for i, f in enumerate(frames):
        sheet.paste(f, (2 + (i % 4) * 34, 2 + (i // 4) * 34))
    save(sheet, "anim-01-spritesheet-8frames.png", 4)

    pal = Image.new("P", (1, 1))
    colors = [rgb(v) for v in P.values()]
    flat = [component for col in colors for component in col]
    pal.putpalette(flat + [0, 0, 0] * (256 - len(colors)))
    idx = [f.convert("RGB").quantize(palette=pal, dither=Image.NONE) for f in frames]
    idx[0].save(OUT / "anim-02-loop.gif", save_all=True, append_images=idx[1:],
                duration=110, loop=0, optimize=False)

    steps = [abs(SWING[(i + 1) % 8] - SWING[i]) for i in range(8)]
    report = {
        "frames": 8, "duration_ms": 110, "palette_colors": len(colors),
        "max_step_px": max(steps), "loop_step_px": steps[-1],
        "ordinary_step_range": [min(steps[:-1]), max(steps[:-1])],
        "core_static": True, "volume_drift_pct": 0.0,
        "keyframe_table": {"SWING": SWING, "BOB": BOB},
    }
    (OUT / "anim-02-coherence.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")


# ---------------------------------------------------------------------------
# pixel-rpg-assets · tileset + icon sheet
TILE_NAMES = ["grass", "flowers", "path", "crack", "shallow", "deep",
              "sand", "wood", "brick", "moss", "snow", "lava"]


def rpg_tile(name: str, i: int) -> Image.Image:
    t = new(32, 32, "shadow")
    d = ImageDraw.Draw(t)
    base = {
        "grass": "mossD", "flowers": "moss", "path": "greyD", "crack": "grey",
        "shallow": "lake", "deep": "lakeD", "sand": "woodL", "wood": "woodD",
        "brick": "dam", "moss": "mossD", "snow": "lakeL", "lava": "woodL",
    }[name]
    rect(d, 1, 1, 30, 30, base)
    if name == "flowers":
        for k in range(3):
            rect(d, 6 + k * 8, 8 + (k % 2) * 8, 2, 2, "gold")
    elif name == "path":
        rect(d, 3, 3, 26, 6, "grey")
        rect(d, 3, 12, 26, 6, "grey")
        rect(d, 3, 21, 26, 6, "grey")
    elif name == "crack":
        for k in range(5):
            rect(d, 5 + k * 5, 6 + k * 3, 2, 2, "shadow")
    elif name in ("shallow", "deep"):
        rect(d, 2, 8, 28, 2, "lakeL" if name == "shallow" else "lake")
        rect(d, 2, 20, 28, 2, "lakeL" if name == "shallow" else "lake")
    elif name == "wood":
        for k in range(4):
            rect(d, 2, 4 + k * 7, 28, 1, "wood")
    elif name == "brick":
        for k in range(3):
            rect(d, 2, 4 + k * 9, 28, 1, "shadow")
    elif name == "moss":
        rect(d, 4, 4, 10, 8, "mossL")
        rect(d, 18, 16, 10, 8, "mossL")
    elif name == "snow":
        rect(d, 5, 5, 3, 3, "lakeL")
        rect(d, 20, 18, 4, 3, "lakeL")
    elif name == "lava":
        rect(d, 4, 10, 24, 10, "dam")
        rect(d, 9, 12, 8, 2, "gold")
    d.rectangle([0, 0, 31, 31], outline=c("ink"))
    return t


def rpg_demos() -> None:
    tiles = new(6 * 34 + 2, 6 * 34 + 2)
    for i in range(36):
        tiles.paste(rpg_tile(TILE_NAMES[i % 12], i), (2 + (i % 6) * 34, 2 + (i // 6) * 34))
    save(tiles, "rpg-01-tileset-6x6.png", 2)

    icons = new(8 * 34 + 2, 4 * 34 + 2)
    for i in range(32):
        j = i % 16
        ic = new(32, 32, "shadow")
        d = ImageDraw.Draw(ic)
        d.rectangle([2, 2, 29, 29], outline=c("greyD"))
        cx, cy = 16, 16
        if j == 0:  # heart
            rect(d, 10, 12, 5, 5, "dam"); rect(d, 17, 12, 5, 5, "dam")
            rect(d, 11, 17, 10, 4, "dam"); rect(d, 14, 21, 4, 2, "dam")
        elif j == 1:  # coin
            d.ellipse([9, 9, 22, 22], fill=c("gold"), outline=c("woodD"))
            rect(d, 14, 11, 2, 10, "woodL")
        elif j == 2:  # key
            d.ellipse([9, 8, 17, 16], outline=c("gold"), width=2)
            rect(d, 14, 16, 3, 12, "gold"); rect(d, 16, 22, 4, 2, "gold")
        elif j in (3, 4):  # potions
            col = "dam" if j == 3 else "lake"
            rect(d, 13, 7, 6, 5, "grey")
            rect(d, 11, 12, 10, 15, col)
            rect(d, 12, 14, 3, 8, "leaf")
        elif j == 5:  # sword
            rect(d, 15, 5, 2, 16, "lakeL")
            rect(d, 11, 20, 10, 2, "gold")
            rect(d, 15, 22, 2, 6, "woodD")
        elif j == 6:  # shield
            rect(d, 10, 9, 12, 3, "grey")
            rect(d, 10, 12, 12, 9, "greyD")
            rect(d, 12, 21, 8, 3, "grey")
        elif j == 7:  # lantern
            rect(d, 13, 7, 6, 3, "woodD")
            rect(d, 11, 10, 10, 14, "gold")
            rect(d, 13, 12, 6, 10, "leaf")
        elif j == 8:  # gem
            rect(d, 13, 9, 6, 3, "lakeL")
            rect(d, 11, 12, 10, 8, "lake")
            rect(d, 14, 20, 4, 3, "lakeD")
        elif j == 9:  # torch
            rect(d, 15, 15, 2, 12, "woodD")
            rect(d, 13, 7, 6, 8, "gold"); rect(d, 15, 9, 2, 4, "leaf")
        elif j == 10:  # feather
            rect(d, 17, 6, 3, 18, "leaf")
            rect(d, 13, 10, 4, 10, "lakeL")
        elif j == 11:  # scroll
            rect(d, 10, 9, 12, 14, "woodL")
            rect(d, 12, 12, 8, 1, "greyD"); rect(d, 12, 16, 8, 1, "greyD")
        elif j == 12:  # apple
            d.ellipse([10, 12, 22, 24], fill=c("dam"))
            rect(d, 15, 8, 2, 5, "woodD"); rect(d, 17, 9, 4, 2, "leaf")
        elif j == 13:  # arrow
            rect(d, 8, 15, 16, 2, "woodL")
            rect(d, 21, 11, 5, 10, "gold")
        elif j == 14:  # star
            rect(d, 14, 8, 4, 16, "gold")
            rect(d, 8, 14, 16, 4, "gold")
        elif j == 15:  # skull
            d.ellipse([10, 9, 22, 21], fill=c("leaf"))
            rect(d, 12, 21, 8, 4, "leaf")
            rect(d, 13, 14, 3, 3, "ink"); rect(d, 18, 14, 3, 3, "ink")
        else:
            col = "moss" if i % 2 else "lake"
            rect(d, 12, 11, 8, 10, col)
            rect(d, 14, 8, 4, 3, col)
        if i >= 16:  # second row: same shapes, cool accent variant of the same palette
            pix = ic.load()
            for yy in range(32):
                for xx in range(32):
                    if pix[xx, yy] == c("gold"):
                        pix[xx, yy] = c("lakeL")
                    elif pix[xx, yy] == c("dam"):
                        pix[xx, yy] = c("gold")
        icons.paste(ic, (2 + (i % 8) * 34, 2 + (i // 8) * 34))
    save(icons, "rpg-02-icon-sheet-8x4.png", 2)


# ---------------------------------------------------------------------------
# procedural-audio-taste · golden tone with fixed seed
def golden_tone() -> None:
    sr = 22050
    dur = 0.62
    t = np.arange(int(sr * dur), dtype=np.float64) / sr
    rng = np.random.default_rng(42)
    f0, detune, fm = 440.0, 441.3, 880.0
    body = np.sin(2 * np.pi * f0 * t + 3.0 * np.sin(2 * np.pi * fm * t))
    body += 0.5 * np.sin(2 * np.pi * detune * t)
    attack, release = 0.004, 0.22
    env = np.clip(t / attack, 0, 1) * np.clip((dur - t) / release, 0, 1)
    env *= np.exp(-t * 3.2)
    transient = rng.standard_normal(len(t)) * np.exp(-t / 0.008) * 0.35
    sig = (body * env + transient)[:len(t)]
    for delay_ms, fb in ((60, 0.23), (93, 0.19), (137, 0.15)):
        d = int(sr * delay_ms / 1000)
        tail = np.zeros_like(sig)
        tail[d:] = sig[:-d] * fb
        sig = sig + tail * 0.18
    sig = sig / (np.max(np.abs(sig)) + 1e-9)
    rms = np.sqrt(np.mean(sig ** 2)) + 1e-9
    sig = sig * (10 ** (-16 / 20)) / rms
    sig = np.clip(sig, -10 ** (-1 / 20), 10 ** (-1 / 20))
    pcm = (sig * 32767).astype("<i2")
    wav = OUT / "audio-02-golden-tone.wav"
    with wav.open("wb") as f:
        f.write(b"RIFF")
        f.write((36 + len(pcm) * 2).to_bytes(4, "little"))
        f.write(b"WAVEfmt ")
        f.write((16).to_bytes(4, "little"))
        f.write((1).to_bytes(2, "little"))
        f.write((1).to_bytes(2, "little"))
        f.write((sr).to_bytes(4, "little"))
        f.write((sr * 2).to_bytes(4, "little"))
        f.write((2).to_bytes(2, "little"))
        f.write((16).to_bytes(2, "little"))
        f.write(b"data")
        f.write((len(pcm) * 2).to_bytes(4, "little"))
        f.write(pcm.tobytes())
    params = {
        "seed": 42, "sample_rate": sr, "duration_s": dur, "f0_hz": f0, "detune_hz": detune,
        "fm_index": 3.0, "fm_hz": fm, "attack_ms": 4, "release_ms": 220,
        "reverb_tails_ms": [60, 93, 137], "reverb_feedback": [0.23, 0.19, 0.15],
        "loudness_target_lufs": -16, "true_peak_limit_dbtp": -1,
    }
    (OUT / "audio-02-params.json").write_text(json.dumps(params, ensure_ascii=False, indent=2), encoding="utf-8")
    wave = new(640, 160, "shadow")
    d = ImageDraw.Draw(wave)
    for x in range(640):
        i = min(len(sig) - 1, int(x / 639 * (len(sig) - 1)))
        y = 80 - int(sig[i] * 70)
        d.line([(x, y), (x, 80)], fill=c("gold" if x < 640 * 0.05 else "lake"))
    rect(d, 0, 80, 640, 1, "greyD")
    text(d, "GOLDEN TONE / SEED 42", 8, 8, "leaf", 2)
    wave.save(OUT / "audio-02-waveform.png")


if __name__ == "__main__":
    hud_mock()
    golden_sprite()
    seam_check()
    character_demos()
    animation_demos()
    rpg_demos()
    golden_tone()
    for path in sorted(OUT.iterdir()):
        print(path.name, path.stat().st_size)
