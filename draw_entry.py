#!/usr/bin/env python3
"""Draw the original entry: an innocent cat, one blue paw, and a pawprint
trail leading straight from a tipped-over paint can to that paw.
Rendered at 2x with flat shapes, then downscaled to 1024x1024."""
import math
from PIL import Image, ImageDraw

S = 2  # supersample factor
W = H = 1024 * S
BLUE = (11, 92, 255)
BLUE_D = (8, 64, 190)
ORANGE = (245, 146, 52)
ORANGE_D = (205, 105, 28)
CREAM = (255, 238, 214)
INK = (43, 32, 28)

img = Image.new("RGB", (W, H), (255, 243, 214))
d = ImageDraw.Draw(img, "RGBA")

# wall / floor
d.rectangle([0, 1420, W, H], fill=(238, 196, 140))
d.line([0, 1420, W, 1420], fill=(214, 164, 105), width=10)
# soft rug under the cat
d.ellipse([560, 1560, 1960, 2020], fill=(250, 222, 178))
d.ellipse([560, 1560, 1960, 2020], outline=(226, 182, 120), width=8)


def pawprint(cx, cy, size, angle_deg, color=BLUE):
    """One bold pawprint: big pad + four toes, rotated as a unit."""
    layer = Image.new("RGBA", (size * 2, size * 2), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    c = size
    ld.ellipse([c - size * 0.48, c - size * 0.12, c + size * 0.48, c + size * 0.62], fill=color + (255,))
    for dx, dy, r in [(-0.56, -0.22, 0.21), (-0.20, -0.42, 0.23),
                      (0.20, -0.42, 0.23), (0.56, -0.22, 0.21)]:
        ld.ellipse([c + dx * size - r * size, c + dy * size - r * size,
                    c + dx * size + r * size, c + dy * size + r * size], fill=color + (255,))
    layer = layer.rotate(angle_deg, resample=Image.BICUBIC, center=(c, c))
    img.paste(layer, (int(cx - c), int(cy - c)), layer)


# --- tipped-over paint can, bottom left ---
# blue spill puddle first (under everything)
d.ellipse([60, 1680, 640, 1920], fill=BLUE)
d.ellipse([420, 1760, 700, 1900], fill=BLUE)
for x, y, r in [(180, 1620, 26), (120, 1880, 18)]:
    d.ellipse([x - r, y - r, x + r, y + r], fill=BLUE)

can = Image.new("RGBA", (640, 640), (0, 0, 0, 0))
cd = ImageDraw.Draw(can)
# can body lying on its side, open end facing right
cd.rounded_rectangle([90, 190, 470, 470], radius=36, fill=(196, 202, 212, 255),
                     outline=(120, 128, 140, 255), width=10)
cd.rectangle([90, 262, 470, 398], fill=BLUE + (255,))          # label band
cd.ellipse([400, 190, 540, 470], fill=(225, 230, 238, 255),
           outline=(120, 128, 140, 255), width=10)             # rim
cd.ellipse([432, 222, 508, 438], fill=BLUE_D + (255,))         # paint inside
cd.ellipse([448, 248, 492, 412], fill=BLUE + (255,))
can = can.rotate(14, resample=Image.BICUBIC, center=(320, 320))
img.paste(can, (40, 1240), can)
d = ImageDraw.Draw(img, "RGBA")

# --- the incriminating trail: can -> cat's blue paw ---
trail = [(750, 1855, 122, -28), (850, 1795, 128, -42), (1025, 1885, 134, -30)]
for x, y, s, a in trail:
    pawprint(x, y, s, a)

# --- cat, sitting upright, centre-right ---
CX = 1360
# tail curling round the right side, tip dipped in blue
d.arc([CX + 240, 1220, CX + 630, 1860], start=-80, end=140, fill=ORANGE, width=105)

# body
d.ellipse([CX - 400, 880, CX + 400, 1780], fill=ORANGE)
d.ellipse([CX - 215, 1080, CX + 215, 1760], fill=CREAM)  # belly
# haunches
d.ellipse([CX - 480, 1400, CX - 120, 1820], fill=ORANGE)
d.ellipse([CX + 120, 1400, CX + 480, 1820], fill=ORANGE)
# body stripes

# front legs: left one (viewer side) ends in the guilty blue paw
d.rounded_rectangle([CX - 265, 1300, CX - 105, 1760], radius=78, fill=ORANGE)
d.rounded_rectangle([CX + 105, 1300, CX + 265, 1760], radius=78, fill=ORANGE)
# clean paw (cream) on the right
d.ellipse([CX + 70, 1680, CX + 310, 1830], fill=CREAM, outline=ORANGE_D, width=8)
for dx in (140, 190, 240):
    d.line([CX + dx, 1755, CX + dx, 1815], fill=ORANGE_D, width=10)
# GUILTY paw: solid bright blue, planted at the end of the trail
d.ellipse([CX - 330, 1660, CX - 60, 1850], fill=BLUE, outline=BLUE_D, width=8)
for dx in (-265, -200, -135):
    d.line([CX + dx, 1760, CX + dx, 1830], fill=BLUE_D, width=12)

# ears
for sgn in (-1, 1):
    ex = CX + sgn * 300
    d.polygon([(ex - 170, 520), (ex + sgn * 60, 130), (ex + 190, 470)], fill=ORANGE)
    d.polygon([(ex - 95, 470), (ex + sgn * 45, 245), (ex + 115, 445)], fill=(250, 170, 170))

# head
d.ellipse([CX - 440, 300, CX + 440, 1080], fill=ORANGE)
# forehead stripes
for dx in (-150, 0, 150):
    d.line([CX + dx, 330, CX + dx, 470], fill=ORANGE_D, width=36)
# muzzle
d.ellipse([CX - 250, 700, CX + 250, 1030], fill=CREAM)
# one blue smudge on the cheek -- same paint, same crime
d.ellipse([CX - 395, 760, CX - 285, 850], fill=BLUE)
d.ellipse([CX - 330, 820, CX - 270, 880], fill=BLUE)

# eyes: wide, looking up and away from the evidence (who, me?)
for sgn in (-1, 1):
    ex = CX + sgn * 185
    d.ellipse([ex - 95, 540, ex + 95, 730], fill=(255, 255, 255))
    d.ellipse([ex - 95, 540, ex + 95, 730], outline=INK, width=10)
    # pupils pushed up-right, away from the can
    d.ellipse([ex + 5, 555, ex + 85, 645], fill=INK)
    d.ellipse([ex + 45, 565, ex + 75, 600], fill=(255, 255, 255))
    # raised innocent brows
    d.arc([ex - 105, 450, ex + 105, 570], start=200, end=340, fill=INK, width=16)

# nose + tiny "o" mouth of total innocence
d.polygon([(CX - 48, 790), (CX + 48, 790), (CX, 845)], fill=(240, 110, 130))
d.ellipse([CX - 34, 875, CX + 34, 945], outline=INK, width=14)
# whiskers
for sgn in (-1, 1):
    for i, dy in enumerate((-30, 25, 80)):
        d.line([CX + sgn * 230, 810 + dy, CX + sgn * 520, 770 + dy * 2],
               fill=(255, 255, 255), width=14)

# halo, slightly tilted -- butter wouldn't melt
halo = Image.new("RGBA", (760, 300), (0, 0, 0, 0))
hd = ImageDraw.Draw(halo)
hd.ellipse([40, 60, 720, 240], outline=(250, 190, 40, 255), width=42)
halo = halo.rotate(9, resample=Image.BICUBIC, center=(380, 150))
img.paste(halo, (CX - 380, 30), halo)

out = img.resize((1024, 1024), Image.LANCZOS)
out.save("entry.png", optimize=True)
print("wrote entry.png", out.size)
