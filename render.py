#!/usr/bin/env python3
"""Render 'Our World Today: 4 December 2026' — warm collage news image.

Local-only renderer (PIL). The shipped entry is the baked entry.png;
main.py copies it without PIL. Facts come only from the verified
news-20261204 facts file.
"""
import math
import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
HERE = os.path.dirname(os.path.abspath(__file__))
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

INK = (59, 42, 32)
SOFT = (96, 74, 58)
CREAM = (255, 246, 233)


def font(size, bold=True):
    return ImageFont.truetype(BOLD if bold else REG, size)


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_centered(draw, cx, y, text, fnt, fill, max_w, leading=1.12):
    for line in wrap(draw, text, fnt, max_w):
        w = draw.textlength(line, font=fnt)
        draw.text((cx - w / 2, y), line, font=fnt, fill=fill)
        y += fnt.size * leading
    return y


# ---------- icons (all hand-drawn) ----------

def icon_flame(d, cx, cy, s):
    d.polygon([(cx, cy - s), (cx + s * 0.62, cy + s * 0.25),
               (cx + s * 0.45, cy + s * 0.85), (cx - s * 0.45, cy + s * 0.85),
               (cx - s * 0.62, cy + s * 0.25)], fill=(232, 98, 44))
    d.polygon([(cx, cy - s * 0.35), (cx + s * 0.34, cy + s * 0.35),
               (cx + s * 0.22, cy + s * 0.82), (cx - s * 0.22, cy + s * 0.82),
               (cx - s * 0.34, cy + s * 0.35)], fill=(247, 176, 65))
    d.ellipse([cx - s * 0.16, cy + s * 0.35, cx + s * 0.16, cy + s * 0.85],
              fill=(255, 224, 130))


def icon_atom(d, cx, cy, s):
    for angle in (0, 60, 120):
        layer = Image.new("RGBA", (int(s * 2.4), int(s * 2.4)), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.ellipse([s * 0.15, s * 0.85, s * 2.25, s * 1.55],
                   outline=(122, 82, 160), width=5)
        layer = layer.rotate(angle, resample=Image.BICUBIC)
        # paste via a temp on the main image is handled by caller trick:
        d._image.paste(layer, (int(cx - s * 1.2), int(cy - s * 1.2)), layer)
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=(232, 98, 44))


def icon_shield(d, cx, cy, s):
    pts = [(cx, cy - s), (cx + s * 0.75, cy - s * 0.65),
           (cx + s * 0.75, cy + s * 0.15), (cx, cy + s),
           (cx - s * 0.75, cy + s * 0.15), (cx - s * 0.75, cy - s * 0.65)]
    d.polygon(pts, fill=(74, 140, 110))
    d.line([(cx - s * 0.38, cy), (cx - s * 0.1, cy + s * 0.32),
            (cx + s * 0.45, cy - s * 0.38)], fill=(255, 255, 255), width=9,
           joint="curve")


def icon_plane(d, cx, cy, s):
    # dotted homeward trail
    for i in range(7):
        t = i / 6
        x = cx - s * 1.05 + t * s * 1.1
        y = cy + s * 0.85 - math.sin(t * math.pi * 0.7) * s * 0.55
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(90, 130, 170))
    # simple paper-plane / jet silhouette pointing up-right
    d.polygon([(cx + s * 0.95, cy - s * 0.85), (cx - s * 0.55, cy + s * 0.1),
               (cx - s * 0.05, cy + s * 0.28), (cx - s * 0.25, cy + s * 0.85),
               (cx + s * 0.18, cy + s * 0.42)], fill=(58, 110, 165))
    d.polygon([(cx + s * 0.95, cy - s * 0.85), (cx - s * 0.05, cy + s * 0.28),
               (cx + s * 0.18, cy + s * 0.42)], fill=(120, 175, 220))


def icon_thermo(d, cx, cy, s):
    # sized to stay inside the icon circle (roughly cy-s .. cy+s)
    d.rounded_rectangle([cx - 11, cy - s, cx + 11, cy + s * 0.35], 11,
                        fill=(255, 255, 255), outline=(190, 70, 55), width=5)
    d.ellipse([cx - 20, cy + s * 0.18, cx + 20, cy + s * 0.18 + 40],
              fill=(255, 255, 255), outline=(190, 70, 55), width=5)
    d.rounded_rectangle([cx - 5, cy - s * 0.5, cx + 5, cy + s * 0.42], 5,
                        fill=(225, 70, 50))
    d.ellipse([cx - 13, cy + s * 0.3, cx + 13, cy + s * 0.3 + 26],
              fill=(225, 70, 50))
    for i in range(3):
        y = cy - s * 0.78 + i * s * 0.34
        d.line([(cx + 17, y), (cx + 32, y)], fill=(190, 70, 55), width=5)


def icon_chart(d, cx, cy, s):
    d.line([(cx - s * 0.85, cy - s * 0.8), (cx - s * 0.85, cy + s * 0.75),
            (cx + s * 0.9, cy + s * 0.75)], fill=(96, 74, 58), width=6)
    pts = [(cx - s * 0.7, cy - s * 0.55), (cx - s * 0.25, cy - s * 0.2),
           (cx + s * 0.1, cy - s * 0.42), (cx + s * 0.68, cy + s * 0.42)]
    d.line(pts, fill=(205, 55, 55), width=9, joint="curve")
    d.polygon([(cx + s * 0.88, cy + s * 0.55), (cx + s * 0.42, cy + s * 0.52),
               (cx + s * 0.66, cy + s * 0.12)], fill=(205, 55, 55))


PANELS = [
    # (bg, accent, icon, place, headline, detail)
    ((251, 217, 184), (232, 98, 44), icon_flame, "PAPUA, INDONESIA",
     "Riots kill at least 62",
     "11,111 displaced; 39 dead in Wamena"),
    ((226, 216, 242), (122, 82, 160), icon_atom, "SAROV, RUSSIA",
     "Blast kills 5 staff",
     "Nuclear weapons centre; no radiation leak"),
    ((216, 232, 200), (74, 140, 110), icon_shield, "GAZA",
     "Stabilisation force coming",
     "Up to 500 personnel, in 30-60 days from Rafah"),
    ((205, 230, 242), (58, 110, 165), icon_plane, "VENEZUELA",
     "Gonz\u00e1lez flies home",
     "2024 election winner returns from exile in Spain"),
    ((247, 231, 180), (190, 70, 55), icon_thermo, "SYDNEY, AUSTRALIA",
     "39\u00b0C heatwave",
     "First big summer heat; total fire ban"),
    ((246, 210, 210), (205, 55, 55), icon_chart, "WALL STREET",
     "Nvidia drops 7.8%",
     "AI shares fall; US payrolls down 6,000, jobless 4%"),
]


def draw_globe(img, d, cx, cy, r):
    # sun rays behind the globe
    for i in range(12):
        a = i * math.pi / 6
        x1, y1 = cx + math.cos(a) * (r + 14), cy + math.sin(a) * (r + 14)
        x2, y2 = cx + math.cos(a) * (r + 44), cy + math.sin(a) * (r + 44)
        d.line([(x1, y1), (x2, y2)], fill=(247, 176, 65), width=11)
    # ocean
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(126, 200, 227),
              outline=(70, 140, 175), width=5)
    # continents, clipped to the disc
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    land = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(land)
    green, earth = (110, 180, 105, 255), (214, 178, 110, 255)
    ld.ellipse([cx - r * 0.82, cy - r * 0.62, cx - r * 0.18, cy - r * 0.05], fill=green)
    ld.polygon([(cx - r * 0.55, cy + r * 0.05), (cx - r * 0.15, cy + r * 0.12),
                (cx - r * 0.3, cy + r * 0.72), (cx - r * 0.58, cy + r * 0.45)], fill=earth)
    ld.ellipse([cx + r * 0.08, cy - r * 0.7, cx + r * 0.78, cy - r * 0.18], fill=green)
    ld.polygon([(cx + r * 0.22, cy - r * 0.05), (cx + r * 0.62, cy + r * 0.02),
                (cx + r * 0.45, cy + r * 0.62), (cx + r * 0.18, cy + r * 0.35)], fill=earth)
    ld.ellipse([cx + r * 0.55, cy + r * 0.45, cx + r * 0.92, cy + r * 0.78], fill=green)
    img.paste(land, (0, 0), Image.composite(
        land.split()[3], Image.new("L", (W, H), 0), mask))
    d = ImageDraw.Draw(img)
    # latitude arcs
    for fy in (-0.45, 0.0, 0.45):
        yy = cy + fy * r
        half = math.sqrt(max(r * r - (fy * r) ** 2, 0))
        d.arc([cx - half, yy - r * 0.22, cx + half, yy + r * 0.22],
              15, 165, fill=(255, 255, 255), width=3)
    return d


def main():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)

    # confetti dots
    import random
    rng = random.Random(20261204)
    dot_cols = [(247, 176, 65), (232, 98, 44), (110, 180, 105),
                (126, 200, 227), (246, 180, 190)]
    for _ in range(90):
        x, y, rr = rng.uniform(8, W - 8), rng.uniform(8, H - 8), rng.uniform(2.5, 5.5)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=rng.choice(dot_cols))

    # header
    draw_centered(d, W / 2, 26, "Our World Today", font(62), INK, 980)
    pill = "4 December 2026"
    pf = font(34)
    pw = d.textlength(pill, font=pf) + 56
    d.rounded_rectangle([(W - pw) / 2, 104, (W + pw) / 2, 156], 26,
                        fill=(232, 98, 44))
    d.text(((W - d.textlength(pill, font=pf)) / 2, 111), pill, font=pf,
           fill=(255, 255, 255))

    # side panels (3 left, 3 right) surrounding the globe
    pw_, ph, gap, top = 322, 266, 16, 178
    positions = [(28, top), (674, top),
                 (28, top + ph + gap), (674, top + ph + gap),
                 (28, top + 2 * (ph + gap)), (674, top + 2 * (ph + gap))]
    for (bg, accent, icon, place, headline, detail), (x, y) in zip(PANELS, positions):
        d.rounded_rectangle([x, y, x + pw_, y + ph], 34, fill=bg,
                            outline=accent, width=4)
        cx = x + pw_ / 2
        d.ellipse([cx - 40, y + 12, cx + 40, y + 92], fill=(255, 252, 245),
                  outline=accent, width=4)
        icon(d, cx, y + 52, 30)
        d = ImageDraw.Draw(img)  # atom icon pastes layers; refresh handle
        yy = draw_centered(d, cx, y + 100, place, font(24), accent, pw_ - 24)
        yy = draw_centered(d, cx, yy + 2, headline, font(27), INK, pw_ - 24,
                           leading=1.08)
        draw_centered(d, cx, yy + 4, detail, font(20, bold=False), SOFT,
                      pw_ - 28, leading=1.12)

    # big sun-globe in the centre
    d = draw_globe(img, d, 512, 372, 138)

    # centre "also today" card under the globe
    d.rounded_rectangle([366, 566, 658, 1006], 34, fill=(255, 252, 245),
                        outline=(247, 176, 65), width=4)
    yy = draw_centered(d, 512, 584, "ALSO TODAY", font(27), (232, 98, 44), 270)
    notes = [
        "Tunisia: migrant boat sinks, at least 23 dead, including 4 children",
        "Hormuz: US says it hit an Iranian sea drone laying mines",
        "Climate: Nov 2026 first month over 2\u00b0C above pre-industrial",
    ]
    for note in notes:
        yy = draw_centered(d, 512, yy + 12, note, font(21, bold=False), INK, 258)
        yy += 6
        d.line([(452, yy), (572, yy)], fill=(247, 176, 65), width=3)
    draw_centered(d, 512, yy + 12, "World news in one picture",
                  font(19, bold=False), SOFT, 270)

    out = os.path.join(HERE, "entry.png")
    img.save(out, optimize=True)
    print(out, img.size, os.path.getsize(out))


if __name__ == "__main__":
    main()
