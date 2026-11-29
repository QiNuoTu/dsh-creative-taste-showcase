"""Draw the Creative Taste Suite icon: 64x64 logical pixels, 4x nearest export."""
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
S = 64
P = {
    'ink': '#1A1A22', 'shadow': '#252B3B', 'mossD': '#3D5A4C', 'moss': '#5C8064',
    'mossL': '#8FB083', 'woodD': '#6B4A32', 'wood': '#9A7048', 'woodL': '#C99B63',
    'greyD': '#4A4A55', 'grey': '#777581', 'lake': '#7DB2BB', 'leaf': '#C7D6A0',
    'gold': '#E8B84B', 'dam': '#C0503C',
}


def rgb(name):
    h = P[name].lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rect(d, x, y, w, h, color):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=rgb(color))


img = Image.new('RGB', (S, S), rgb('ink'))
d = ImageDraw.Draw(img)

# frame: squared corners, quiet double border
rect(d, 2, 2, 60, 60, 'shadow')
d.rectangle([2, 2, 61, 61], outline=rgb('mossD'))
for x, y in ((2, 2), (56, 2), (2, 56), (56, 56)):
    rect(d, x, y, 6, 1, 'mossL')
    rect(d, x, y, 1, 6, 'mossL')

# six component tiles, one colour per skill family
tiles = [
    (6, 6, 'moss'), (52, 6, 'lake'), (6, 52, 'woodL'),
    (52, 52, 'dam'), (6, 29, 'grey'), (52, 29, 'gold'),
]
for x, y, color in tiles:
    rect(d, x - 1, y - 1, 9, 9, 'ink')
    rect(d, x, y, 7, 7, color)
    rect(d, x, y, 7, 1, 'leaf')
    rect(d, x, y, 1, 7, 'shadow')

# lantern handle
rect(d, 31, 12, 2, 6, 'wood')
rect(d, 30, 11, 4, 2, 'woodD')

# lantern cap
rect(d, 26, 17, 12, 4, 'woodD')
rect(d, 28, 17, 8, 1, 'woodL')
rect(d, 24, 21, 16, 26, 'shadow')
rect(d, 26, 23, 12, 22, 'gold')
rect(d, 28, 25, 8, 18, 'leaf')

# flame: shifted warm core, not a flat white blob
rect(d, 30, 28, 4, 9, 'gold')
rect(d, 31, 30, 2, 5, 'dam')
rect(d, 30, 27, 2, 2, 'gold')

# lamp base and side struts
rect(d, 24, 45, 16, 3, 'woodD')
rect(d, 27, 48, 10, 2, 'wood')
rect(d, 25, 22, 1, 23, 'woodL')
rect(d, 38, 22, 1, 23, 'woodD')

# quiet rays
for x, y in ((20, 24), (44, 24), (20, 40), (44, 40)):
    rect(d, x, y, 2, 2, 'mossL')

out = ROOT / 'icon.png'
img.resize((S * 4, S * 4), Image.NEAREST).save(out)
print(out, out.stat().st_size, 'bytes')
