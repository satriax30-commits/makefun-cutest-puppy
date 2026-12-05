#!/usr/bin/env python3
"""Draw the Cutest Puppy — Milo's puddle jump.

A tiny cream puppy in a light-blue raincoat, mid-jump over a garden
puddle, one paw raised, a little yellow butterfly on his nose, warm
morning light. Drawn entirely with code (Python + Pillow): layered
shapes, gradients, seeded strokes — no photo, no copied artwork.

Deterministic: fixed seed, no clock, no network, no unseeded random.
Rendered at 2x and downscaled for smooth edges; saved as a 1024x1024
PNG under the 1 MiB gate.

Usage: python3 draw_puppy.py [output-path]   (default: assets/entry.png)
"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

SEED = 20261206
S = 2                      # supersample factor
W, H = 1024 * S, 1024 * S
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "assets", "entry.png")
if len(sys.argv) > 1:
    OUT = sys.argv[1]

rng = random.Random(SEED)

# ---------------------------------------------------------------- palette
SKY_TOP = (255, 205, 140)
SKY_MID = (255, 233, 190)
SKY_LOW = (255, 246, 220)
SUN = (255, 236, 170)
CLOUD = (255, 252, 244)
BUSH_D = (122, 178, 110)
BUSH_L = (158, 205, 138)
GRASS_D = (110, 168, 96)
GRASS_L = (150, 205, 120)
GRASS_TIP = (178, 224, 140)
FLOWER = [(255, 170, 190), (255, 214, 90), (255, 255, 255),
          (255, 150, 130), (190, 160, 255)]
PUDDLE = (168, 208, 228)
PUDDLE_D = (120, 172, 205)
PUDDLE_L = (205, 232, 244)
CREAM = (250, 230, 196)
CREAM_D = (238, 210, 168)
CREAM_L = (255, 244, 220)
COAT = (150, 205, 232)
COAT_D = (110, 175, 212)
COAT_L = (190, 228, 245)
COAT_LINE = (88, 150, 190)
BUTTON = (255, 205, 60)
EAR = (232, 196, 148)
EAR_D = (214, 172, 120)
BROWN = (88, 58, 36)
EYE = (52, 32, 20)
NOSE = (74, 44, 34)
TONGUE = (255, 150, 168)
TONGUE_D = (240, 120, 145)
BLUSH = (255, 175, 175)
COLLAR = (214, 72, 72)
TAG = (255, 205, 90)
BFLY = (255, 214, 60)
BFLY_D = (240, 180, 30)

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(img, top, bottom, y0=0, y1=None):
    """Vertical gradient painted onto img (RGB)."""
    y1 = H if y1 is None else y1
    w, h = img.size
    strip = Image.new("RGB", (1, y1 - y0))
    px = strip.load()
    for y in range(y1 - y0):
        px[0, y] = lerp(top, bottom, y / max(1, y1 - y0 - 1))
    strip = strip.resize((w, y1 - y0))
    img.paste(strip, (0, y0))


def ellipse(d, box, fill=None, outline=None, width=1):
    d.ellipse(box, fill=fill, outline=outline, width=width)


def blob(d, cx, cy, rx, ry, fill, squash=1.0):
    d.ellipse([cx - rx, cy - ry * squash, cx + rx, cy + ry * squash], fill=fill)


def soft_shadow(layer, box, blur, alpha):
    """Draw a blurred dark ellipse onto an RGBA layer."""
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.ellipse(box, fill=(60, 40, 30, alpha))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    layer.alpha_composite(sh)


def fur_strokes(d, cx, cy, rx, ry, n, color, length, arc_span=360, arc0=0):
    """Seeded short fur strokes around an ellipse edge."""
    for _ in range(n):
        a = math.radians(arc0 + rng.random() * arc_span)
        ex = cx + math.cos(a) * rx
        ey = cy + math.sin(a) * ry
        ang = a + math.radians(rng.uniform(-25, 25))
        x2 = ex + math.cos(ang) * length
        y2 = ey + math.sin(ang) * length
        d.line([ex, ey, x2, y2], fill=color, width=3)


def paw(d, cx, cy, r, fur, pad, toe_lines=True):
    """A round puppy paw: main pad + three toe beans + toe lines."""
    blob(d, cx, cy, r, r * 0.92, fur)
    for dx, dy in ((-r * 0.52, -r * 0.42), (0, -r * 0.62),
                   (r * 0.52, -r * 0.42)):
        blob(d, cx + dx, cy + dy, r * 0.26, r * 0.24, pad)
    if toe_lines:
        for dx in (-r * 0.34, 0, r * 0.34):
            d.line([cx + dx, cy - r * 0.15, cx + dx, cy + r * 0.45],
                   fill=(200, 165, 125), width=3)


def droplet(d, cx, cy, r, color=PUDDLE_L):
    blob(d, cx, cy, r, r * 1.25, color)
    blob(d, cx - r * 0.3, cy - r * 0.4, r * 0.28, r * 0.28,
         (255, 255, 255))


def sparkle(d, cx, cy, r, color=(255, 244, 190)):
    d.polygon([(cx, cy - r), (cx + r * 0.28, cy - r * 0.28),
               (cx + r, cy), (cx + r * 0.28, cy + r * 0.28),
               (cx, cy + r), (cx - r * 0.28, cy + r * 0.28),
               (cx - r, cy), (cx - r * 0.28, cy - r * 0.28)], fill=color)


# ---------------------------------------------------------------- canvas
img = Image.new("RGB", (W, H), SKY_LOW)
vgrad(img, SKY_TOP, SKY_MID, 0, int(H * 0.62))
vgrad(img, SKY_MID, SKY_LOW, int(H * 0.62), H)
base = ImageDraw.Draw(img)

# Warm sun glow, top-left
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
gd.ellipse([40 * S, 20 * S, 420 * S, 400 * S], fill=(255, 240, 180, 90))
glow = glow.filter(ImageFilter.GaussianBlur(90 * S))
img.paste(Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB"),
          (0, 0))
base = ImageDraw.Draw(img)
blob(base, 165 * S, 145 * S, 62 * S, 62 * S, SUN)
blob(base, 150 * S, 132 * S, 34 * S, 30 * S, (255, 250, 215))

# Soft clouds
for (cx, cy, rx) in ((780, 130, 120), (860, 165, 80), (330, 90, 90),
                     (620, 70, 70)):
    blob(base, cx * S, cy * S, rx * S, rx * 0.42 * S, CLOUD)
    blob(base, (cx + 55) * S, (cy + 12) * S, rx * 0.55 * S,
         rx * 0.3 * S, CLOUD)

# ---------------------------------------------------------------- garden
# Hedge bushes (soft, blurred layer for depth)
bush_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
bd = ImageDraw.Draw(bush_layer)
for cx in range(60, 1025, 130):
    r = rng.randint(95, 135)
    blob(bd, cx * S, 660 * S, r * S, (r * 0.62) * S, BUSH_D + (255,))
    blob(bd, (cx + 40) * S, 640 * S, (r * 0.7) * S, (r * 0.45) * S,
         BUSH_L + (255,))
bush_layer = bush_layer.filter(ImageFilter.GaussianBlur(6 * S))
img = Image.alpha_composite(img.convert("RGBA"), bush_layer)
base = ImageDraw.Draw(img)

# Flowers dotted along the hedge
for _ in range(46):
    fx = rng.randint(20, 1004)
    fy = rng.randint(600, 690)
    c = rng.choice(FLOWER)
    r = rng.randint(5, 9) * S
    blob(base, fx * S, fy * S, r, r, c)
    blob(base, fx * S, fy * S, r * 0.4, r * 0.4, (255, 240, 120))

# Grass band
vgrad(img, GRASS_L, GRASS_D, int(H * 0.68), H)
base = ImageDraw.Draw(img)
for _ in range(240):
    gx = rng.randint(0, 1024)
    gy = rng.randint(700, 1010)
    ln = rng.randint(10, 26) * S
    base.line([gx * S, gy * S, (gx + rng.randint(-6, 6)) * S,
               (gy - ln // S) * S],
              fill=rng.choice([GRASS_TIP, GRASS_L, (90, 150, 80)]), width=3)

# A few tulips + daisies in the grass
for _ in range(14):
    tx = rng.choice([rng.randint(30, 180), rng.randint(850, 1000)])
    ty = rng.randint(730, 960)
    col = rng.choice(FLOWER)
    blob(base, tx * S, ty * S, 9 * S, 13 * S, col)
    base.line([tx * S, ty * S, tx * S, (ty + 34) * S],
              fill=(80, 140, 70), width=4)
    blob(base, tx * S, ty * S, 4 * S, 4 * S, (255, 240, 120))

# Distant butterfly (small, top-right)
def butterfly(d, cx, cy, s, flap=1.0, body_c=BROWN):
    """A small butterfly, wings up. s = wing size in px."""
    d.ellipse([cx - 3 * S, cy - 8 * S, cx + 3 * S, cy + 8 * S], fill=body_c)
    for sgn in (-1, 1):
        d.polygon([(cx, cy - 4 * S),
                   (cx + sgn * s * 1.1, cy - s * (0.9 + 0.25 * flap)),
                   (cx + sgn * s * 0.9, cy + s * 0.35),
                   (cx, cy + 2 * S)], fill=BFLY)
        d.polygon([(cx, cy + 4 * S),
                   (cx + sgn * s * 0.75, cy + s * 0.7),
                   (cx + sgn * s * 0.55, cy + s * 0.15),
                   (cx, cy + 6 * S)], fill=BFLY_D)


butterfly(base, 855 * S, 300 * S, 16 * S, flap=0.7)
butterfly(base, 150 * S, 260 * S, 11 * S, flap=1.0)

# ---------------------------------------------------------------- puddle
pud_cx, pud_cy, pud_rx, pud_ry = 512 * S, 884 * S, 335 * S, 92 * S
pud = Image.new("RGBA", (W, H), (0, 0, 0, 0))
pd = ImageDraw.Draw(pud)
pd.ellipse([pud_cx - pud_rx, pud_cy - pud_ry, pud_cx + pud_rx,
            pud_cy + pud_ry], fill=PUDDLE + (255,))
pd.ellipse([pud_cx - pud_rx * 0.82, pud_cy - pud_ry * 0.55,
            pud_cx + pud_rx * 0.55, pud_cy + pud_ry * 0.45],
           fill=PUDDLE_L + (255,))
pd.ellipse([pud_cx - pud_rx * 0.35, pud_cy + pud_ry * 0.1,
            pud_cx + pud_rx * 0.7, pud_cy + pud_ry * 0.8],
           fill=PUDDLE_D + (200,))
# sky reflection streaks
for (rx0, ry0, rx1, ry1) in ((0.55, 0.35, 0.85, 0.42),
                             (0.15, 0.55, 0.45, 0.62)):
    pd.ellipse([pud_cx - pud_rx * rx0, pud_cy - pud_ry * ry0,
                pud_cx - pud_rx * (rx0 - 0.3), pud_cy + pud_ry * ry1],
               fill=(255, 255, 255, 90))
pud = pud.filter(ImageFilter.GaussianBlur(2 * S))
img = Image.alpha_composite(img.convert("RGBA"), pud)
base = ImageDraw.Draw(img)

# Ripple rings on the puddle
for (rx, ry, wd, col) in ((250, 62, 5, (255, 255, 255)),
                           (190, 46, 4, (230, 245, 252)),
                           (300, 76, 4, (255, 255, 255))):
    base.ellipse([pud_cx - rx * S, pud_cy - ry * S, pud_cx + rx * S,
                  pud_cy + ry * S], outline=col, width=wd)

# Puppy's soft shadow on the puddle
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
soft_shadow(sh, [350 * S, 820 * S, 680 * S, 900 * S], 14 * S, 45)
img = Image.alpha_composite(img.convert("RGBA"), sh)
base = ImageDraw.Draw(img)

# ---------------------------------------------------------------- puppy
# Milo, mid-jump: body tilted, front-left paw raised high, front-right
# paw stretched down to the puddle, hind paws tucked, tail wagging.
# Puppy layer (own RGBA sheet so the coat/hood can sit behind the head).
pup = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(pup)

# ---- tail (behind body): soft S-curve wagging up-right, fluffy tip
tail_pts = [(640, 668), (700, 630), (740, 578), (752, 518), (740, 468)]
for i in range(len(tail_pts) - 1):
    x0, y0 = tail_pts[i]
    x1, y1 = tail_pts[i + 1]
    wdt = (46 - i * 6) * S
    d.line([(x0 * S, y0 * S), (x1 * S, y1 * S)], fill=CREAM_D, width=wdt)
    d.line([(x0 * S, y0 * S), (x1 * S, y1 * S)], fill=CREAM,
           width=max(8 * S, wdt - 10 * S))
blob(d, 738 * S, 458 * S, 26 * S, 30 * S, CREAM)
blob(d, 742 * S, 444 * S, 14 * S, 16 * S, CREAM_L)

# ---- hind legs tucked under the body
for (hx, hy, hr) in ((392, 690, 52), (620, 692, 52)):
    blob(d, hx * S, hy * S, hr * S, (hr * 0.78) * S, CREAM)
    paw(d, hx * S, (hy + 34) * S, 34 * S, CREAM_L, (255, 244, 224))
    fur_strokes(d, hx * S, hy * S, hr * S, hr * 0.78 * S, 10, CREAM_D,
                12 * S, arc_span=200, arc0=200)

# ---- body (cream) with light-blue raincoat over it
body_cx, body_cy = 512 * S, 640 * S
blob(d, body_cx, body_cy, 150 * S, 118 * S, CREAM)
blob(d, body_cx, body_cy + 30 * S, 118 * S, 84 * S, CREAM_L)
# coat: rounded torso cover, slightly wider at the bottom
d.rounded_rectangle([body_cx - 148 * S, body_cy - 62 * S,
                     body_cx + 148 * S, body_cy + 112 * S],
                    radius=90 * S, fill=COAT)
d.rounded_rectangle([body_cx - 148 * S, body_cy + 40 * S,
                     body_cx + 148 * S, body_cy + 112 * S],
                    radius=60 * S, fill=COAT_D)
# coat shading + seam
d.arc([body_cx - 148 * S, body_cy - 62 * S, body_cx + 148 * S,
       body_cy + 112 * S], start=200, end=340, fill=COAT_L, width=10)
d.line([(body_cx, body_cy - 40 * S), (body_cx, body_cy + 104 * S)],
       fill=COAT_LINE, width=5)
# yellow buttons down the coat
for by in (592, 640, 688):
    blob(d, body_cx, by * S, 13 * S, 13 * S, BUTTON)
    blob(d, (body_cx - 4) * S, (by - 4) * S, 4 * S, 4 * S, (255, 235, 150))
# coat hem
d.arc([body_cx - 148 * S, body_cy + 60 * S, body_cx + 148 * S,
       body_cy + 118 * S], start=0, end=180, fill=COAT_L, width=8)

# ---- front leg stretched down toward the puddle (viewer right)
d.line([(572 * S, 606 * S), (612 * S, 700 * S)], fill=COAT, width=52 * S)
d.line([(612 * S, 700 * S), (636 * S, 786 * S)], fill=CREAM, width=44 * S)
paw(d, 640 * S, 800 * S, 36 * S, CREAM_L, (255, 244, 224))

# ---- raincoat hood bunched behind the head
d.ellipse([352 * S, 330 * S, 672 * S, 560 * S], fill=COAT_D)
d.ellipse([372 * S, 350 * S, 652 * S, 540 * S], fill=COAT)
d.ellipse([392 * S, 372 * S, 632 * S, 520 * S], fill=COAT_L)

# ---- head
head_cx, head_cy = 512 * S, 452 * S
blob(d, head_cx, head_cy, 168 * S, 152 * S, CREAM)
blob(d, head_cx, head_cy - 18 * S, 128 * S, 104 * S, CREAM_L)
fur_strokes(d, head_cx, head_cy, 168 * S, 152 * S, 26, CREAM_D, 13 * S,
            arc_span=170, arc0=190)

# ---- ears: soft floppy curves (thick round-capped lines).
# Left ear flies up with the jump; right ear hangs along the cheek.
def floppy_ear(points, w0, w1):
    """A tapered ribbon along a curved centerline: wide at the base,
    narrower at the tip, with a darker inner stripe."""
    def ribbon(pts, wa, wb, shift=0.0):
        left, right = [], []
        n = len(pts)
        for i, (x, y) in enumerate(pts):
            if i == 0:
                dx, dy = pts[1][0] - x, pts[1][1] - y
            elif i == n - 1:
                dx, dy = x - pts[i - 1][0], y - pts[i - 1][1]
            else:
                dx, dy = pts[i + 1][0] - pts[i - 1][0], \
                    pts[i + 1][1] - pts[i - 1][1]
            ln = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / ln, dx / ln
            t = i / (n - 1)
            hw = (wa + (wb - wa) * t) / 2
            cx, cy = x + nx * shift, y + ny * shift
            left.append(((cx + nx * hw) * S, (cy + ny * hw) * S))
            right.append(((cx - nx * hw) * S, (cy - ny * hw) * S))
        return left + right[::-1]

    d.polygon(ribbon(points, w0, w1), fill=EAR)
    d.polygon(ribbon(points, w0 * 0.52, w1 * 0.52, shift=6), fill=EAR_D)


floppy_ear([(400, 380), (356, 312), (326, 240), (308, 180)], 68, 34)
floppy_ear([(624, 388), (672, 448), (686, 530), (660, 600)], 72, 38)

# ---- muzzle, nose, mouth, tongue
blob(d, head_cx, 528 * S, 92 * S, 62 * S, (255, 246, 226))
blob(d, head_cx, 546 * S, 62 * S, 40 * S, (255, 250, 236))
# nose (rounded triangle)
d.polygon([(head_cx - 34 * S, 496 * S), (head_cx + 34 * S, 496 * S),
           (head_cx, 534 * S)], fill=NOSE)
blob(d, head_cx, 508 * S, 34 * S, 16 * S, NOSE)
blob(d, (head_cx - 12) * S, 502 * S, 8 * S, 5 * S, (255, 255, 255))
# happy open mouth + tongue
d.pieslice([head_cx - 50 * S, 530 * S, head_cx + 50 * S, 616 * S],
           start=0, end=180, fill=(122, 62, 52))
d.ellipse([head_cx - 24 * S, 550 * S, head_cx + 24 * S, 612 * S],
          fill=TONGUE)
d.line([(head_cx, 554 * S), (head_cx, 608 * S)], fill=TONGUE_D, width=4)
# smile lines from nose to mouth corners
d.arc([head_cx - 52 * S, 512 * S, head_cx - 4 * S, 566 * S], start=20,
      end=110, fill=BROWN, width=5)
d.arc([head_cx + 4 * S, 512 * S, head_cx + 52 * S, 566 * S], start=70,
      end=160, fill=BROWN, width=5)

# ---- big glossy eyes + lashes + blush
for ex in (436, 588):
    blob(d, ex * S, 428 * S, 44 * S, 48 * S, (255, 255, 255))
    blob(d, ex * S, 430 * S, 36 * S, 40 * S, EYE)
    blob(d, ex * S, 434 * S, 22 * S, 26 * S, (28, 16, 10))
    blob(d, (ex - 12) * S, 414 * S, 12 * S, 12 * S, (255, 255, 255))
    blob(d, (ex + 10) * S, 446 * S, 5 * S, 5 * S, (255, 255, 255))
    # upper lashes
    for (lx, ly, ax, ay) in ((-26, -40, -38, -56), (0, -46, 0, -64),
                             (26, -40, 38, -56)):
        d.line([(ex + lx) * S, (428 + ly) * S, (ex + ax) * S,
                (428 + ay) * S], fill=BROWN, width=5)
# happy eye-brow arcs
d.arc([408 * S, 356 * S, 468 * S, 396 * S], start=200, end=340,
      fill=BROWN, width=6)
d.arc([556 * S, 356 * S, 616 * S, 396 * S], start=200, end=340,
      fill=BROWN, width=6)
# blush cheeks
for bx in (392, 632):
    blob(d, bx * S, 512 * S, 30 * S, 18 * S, BLUSH + (170,))

# ---- red collar + gold "Milo" tag (peeking under the coat)
d.arc([head_cx - 96 * S, 540 * S, head_cx + 96 * S, 640 * S], start=20,
      end=160, fill=COLLAR, width=22 * S)
tag_cx, tag_cy = 566 * S, 636 * S
d.rounded_rectangle([tag_cx - 52 * S, tag_cy - 26 * S,
                     tag_cx + 52 * S, tag_cy + 26 * S], radius=18 * S,
                    fill=TAG, outline=(200, 150, 30), width=4)
d.line([(540 * S, 612 * S), (552 * S, 612 * S)], fill=(200, 150, 30),
       width=6)
try:
    font = ImageFont.truetype(FONT_BOLD, 34 * S)
except Exception:
    font = ImageFont.load_default()
d.text((tag_cx, tag_cy), "Milo", font=font, fill=(96, 58, 20),
       anchor="mm")

# ---- butterfly perched on the nose
butterfly(d, head_cx, 478 * S, 22 * S, flap=1.0)
# tiny antennae
d.line([(head_cx - 4) * S, 470 * S, (head_cx - 12) * S, 452 * S],
       fill=BROWN, width=3)
d.line([(head_cx + 4) * S, 470 * S, (head_cx + 12) * S, 452 * S],
       fill=BROWN, width=3)

# ---- raised front leg (viewer left), drawn in front of the head so
# the paw shows clearly beside the face, mid-wave
d.line([(448 * S, 606 * S), (384 * S, 516 * S)], fill=COAT, width=52 * S)
d.line([(384 * S, 516 * S), (330 * S, 436 * S)], fill=CREAM, width=44 * S)
d.line([(424 * S, 572 * S), (392 * S, 528 * S)], fill=COAT_D, width=58 * S)
paw(d, 322 * S, 420 * S, 37 * S, CREAM_L, (255, 244, 224))

if os.environ.get("DEBUG_PUPPY"):
    pup.save("/tmp/pup_layer.png")
img = Image.alpha_composite(img.convert("RGBA"), pup)
base = ImageDraw.Draw(img)

# ---------------------------------------------------------------- splash
# Water bursting where the stretched paw meets the puddle + droplets
splash_cx, splash_cy = 640 * S, 822 * S
for ang in range(200, 341, 14):
    a = math.radians(ang)
    ln = rng.randint(28, 62) * S
    ex = splash_cx + math.cos(a) * ln
    ey = splash_cy + math.sin(a) * ln * 0.7
    base.line([splash_cx, splash_cy, ex, ey], fill=PUDDLE_L, width=6)
    droplet(base, ex, ey, rng.randint(5, 9) * S)
for _ in range(16):
    droplet(base,
            (splash_cx + rng.randint(-90, 90)) * S,
            (splash_cy + rng.randint(-70, 10)) * S,
            rng.randint(4, 10) * S)
# droplets flying off the raised paw (kept clear of the face)
for _ in range(8):
    droplet(base, (322 + rng.randint(-80, 20)) * S,
            (420 + rng.randint(30, 130)) * S, rng.randint(4, 8) * S)
# splash crown arcs at the paw
for r in (46, 66):
    base.arc([splash_cx - r * S, splash_cy - r * S, splash_cx + r * S,
              splash_cy + r * S], start=180, end=360,
             fill=(255, 255, 255), width=5)

# sparkles in the warm light
for (sx, sy, sr) in ((250, 200, 14), (830, 430, 12), (700, 180, 10),
                     (180, 560, 10), (880, 700, 12)):
    sparkle(base, sx * S, sy * S, sr * S)

# gentle warm vignette
vig = Image.new("RGBA", (W, H), (0, 0, 0, 0))
vd = ImageDraw.Draw(vig)
vd.ellipse([-120 * S, -120 * S, (W + 120 * S), (H + 120 * S)],
           outline=(255, 190, 110, 46), width=130 * S)
vig = vig.filter(ImageFilter.GaussianBlur(40 * S))
img = Image.alpha_composite(img.convert("RGBA"), vig)

# ---------------------------------------------------------------- save
out = img.convert("RGB").resize((1024, 1024), Image.LANCZOS)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
out.save(OUT, format="PNG", optimize=True)
print(f"wrote {OUT} {os.path.getsize(OUT)} bytes")
