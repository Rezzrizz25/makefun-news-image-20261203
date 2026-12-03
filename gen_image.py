#!/usr/bin/env python3
"""Paint the front page for Thursday 3 December 2026.

One 1024x1024 PNG, drawn with Pillow only. Every headline below was
reported on 3 December 2026 (events of that day, or first reported then):
the Kyiv strikes, Kim Jong Un's Beijing visit ending, the southern
Mexico quake, the Pentagon on China's space-weapon test, the Gaza
clinic strike, and the shadow-fleet boarding. The two deaths named in
the footer strip (Buffett, Caine) happened on Tuesday 1 December and
are worded as tributes continuing, not as deaths on the 3rd.
Deterministic: same input, same bytes, every run.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

PAPER = (248, 244, 232)
INK = (18, 18, 18)
RED = (178, 34, 34)
DARK = (28, 30, 38)
SLATE = (52, 58, 74)
GOLD = (198, 148, 52)
CREAM = (248, 244, 232)
MUTED = (96, 92, 82)
ORANGE = (232, 122, 34)
SKY = (70, 110, 160)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap; returns a list of lines that fit in `width` px."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(draw, xy, text, fnt, fill, width, leading=None):
    """Draw a wrapped paragraph; returns the y just below the last line."""
    x, y = xy
    leading = leading or int(fnt.size * 1.28)
    for line in wrap(draw, text, fnt, width):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def burst(draw, cx, cy, r_out, r_in, points, fill):
    """Starburst polygon centred on (cx, cy)."""
    pts = []
    for i in range(points * 2):
        r = r_out if i % 2 == 0 else r_in
        a = math.pi * i / points - math.pi / 2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    draw.polygon(pts, fill=fill)


def skyline(draw, x0, y_base, x1, colour, max_h):
    """A low city silhouette along y_base between x0 and x1."""
    heights = [30, 44, 34, 50, 26, 40, 48, 32, 42, 28, 46, 34]
    n = len(heights)
    step = (x1 - x0) / n
    for i, h in enumerate(heights):
        h = min(h, max_h)
        bx = x0 + i * step
        draw.rectangle([bx + 2, y_base - h, bx + step - 2, y_base],
                       fill=colour)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    m = 36  # outer margin

    # ---- Masthead -----------------------------------------------------
    d.text((W // 2, 22), "THE WORLD TODAY", font=font(SERIF, 86),
           fill=INK, anchor="ma")
    d.line([(m, 128), (W - m, 128)], fill=INK, width=4)
    d.line([(m, 136), (W - m, 136)], fill=RED, width=2)
    d.text((W // 2, 148), "THURSDAY 3 DECEMBER 2026",
           font=font(SANS_B, 40), fill=RED, anchor="ma")
    d.text((W // 2, 198), "ONE DAY  •  ONE PICTURE  •  THE WORLD'S NEWS",
           font=font(SANS, 22), fill=MUTED, anchor="ma")

    # ---- Lead story: Kyiv under fire ----------------------------------
    ly0, ly1 = 238, 500
    d.rectangle([m, ly0, W - m, ly1], fill=DARK)
    d.rectangle([m, ly0, W - m, ly0 + 6], fill=RED)
    d.text((m + 26, ly0 + 18), "LEAD STORY  —  UKRAINE",
           font=font(SANS_B, 24), fill=(232, 122, 34))
    d.text((m + 26, ly0 + 52), "KYIV UNDER FIRE",
           font=font(SERIF, 76), fill=CREAM)
    deck = ("Russian strikes kill 25 people across Ukraine. Drones hit "
            "the capital — damaging the German embassy and an opera "
            "house.")
    para(d, (m + 26, ly0 + 140), deck, font(SANS, 27),
         (216, 214, 204), 900, 36)
    # Burning skyline strip at the bottom of the lead panel.
    skyline(d, m + 26, ly1 - 8, W - m - 26, (12, 12, 16), 44)
    burst(d, 150, ly1 - 20, 26, 12, 9, ORANGE)
    burst(d, 150, ly1 - 20, 14, 7, 9, (250, 200, 80))
    burst(d, 880, ly1 - 24, 24, 11, 9, ORANGE)
    burst(d, 880, ly1 - 24, 13, 7, 9, (250, 200, 80))

    # ---- Second row: two stories --------------------------------------
    ry0, ry1 = 518, 722
    col_w = (W - 2 * m - 24) // 2
    left = (m, ry0, m + col_w, ry1)
    right = (m + col_w + 24, ry0, W - m, ry1)

    for box, accent in ((left, RED), (right, SKY)):
        d.rectangle(box, outline=INK, width=3)
        d.rectangle([box[0], box[1], box[2], box[1] + 8], fill=accent)

    k2 = font(SANS_B, 22)
    h2 = font(SERIF, 34)
    b2 = font(SANS, 22)

    d.text((left[0] + 20, ry0 + 18), "DIPLOMACY  —  BEIJING", font=k2,
           fill=RED)
    d.text((left[0] + 20, ry0 + 48), "Kim's visit ends", font=h2,
           fill=INK)
    para(d, (left[0] + 20, ry0 + 94),
         "Kim Jong Un ends his first state visit to China and heads "
         "home Thursday.", b2, INK, col_w - 40, 29)
    # Little armoured train pictogram.
    tx, ty = left[0] + 20, ry0 + 164
    d.rectangle([tx, ty, tx + 150, ty + 16], fill=DARK)
    d.rectangle([tx + 150, ty + 4, tx + 190, ty + 16], fill=DARK)
    for wx in (tx + 22, tx + 62, tx + 102, tx + 168):
        d.ellipse([wx, ty + 16, wx + 13, ty + 27], fill=INK)
    d.text((tx + 206, ty - 2), "XI PLEDGED SUPPORT", font=font(SANS_B, 19),
           fill=MUTED)

    d.text((right[0] + 20, ry0 + 18), "EARTHQUAKE  —  MEXICO", font=k2,
           fill=SKY)
    d.text((right[0] + 20, ry0 + 48), "Mexico shaken: 6.8", font=h2,
           fill=INK)
    para(d, (right[0] + 20, ry0 + 94),
         "Magnitude 6.8 quake rattles southern Mexico, felt in the "
         "capital.", b2, INK, col_w - 40, 29)
    # Seismograph zig-zag (headline already carries the magnitude).
    sx, sy = right[0] + 20, ry0 + 182
    pts = [(sx, sy)]
    spikes = [0, 0, 2, -3, 11, -14, 5, -3, 1, 0, 0, -6, 8, -2, 0, 0]
    for i, dy in enumerate(spikes):
        pts.append((sx + (i + 1) * 26, sy + dy))
    d.line(pts, fill=RED, width=3)

    # ---- Third row: three stories -------------------------------------
    ty0, ty1 = 740, 920
    cw = (W - 2 * m - 48) // 3
    cards = [
        ("SPACE  —  WASHINGTON", "China's space weapon",
         "Pentagon: China tested an in-orbit space weapon.",
         GOLD),
        ("GAZA  —  AID UNDER FIRE", "Two MSF staff killed",
         "Israeli strike on a Gaza clinic kills two MSF staff.",
         RED),
        ("AT SEA  —  ARABIAN SEA", "Shadow fleet boarded",
         "EU boards a suspected Russian shadow-fleet ship.",
         SKY),
    ]
    for i, (kick, head, body, accent) in enumerate(cards):
        x0 = m + i * (cw + 24)
        x1 = x0 + cw
        d.rectangle([x0, ty0, x1, ty1], outline=INK, width=3)
        d.rectangle([x0, ty0, x1, ty0 + 8], fill=accent)
        d.text((x0 + 16, ty0 + 16), kick, font=k2, fill=accent)
        y = para(d, (x0 + 16, ty0 + 44), head, font(SERIF, 27), INK,
                 cw - 32, 32)
        para(d, (x0 + 16, y + 6), body, font(SANS, 20), INK, cw - 32, 25)

    # ---- Footer strip --------------------------------------------------
    fy0, fy1 = 934, 996
    d.rectangle([m, fy0, W - m, fy1], fill=INK)
    foot = ("ALSO TODAY:  Tributes continue for Warren Buffett, 96, and "
            "Michael Caine, 93 — both died Tuesday  •  Rubio warns the "
            "Ukraine war could spread")
    para(d, (m + 18, fy0 + 5), foot, font(SANS, 21), CREAM,
         W - 2 * m - 36, 27)

    img.save(OUT, "PNG", optimize=False)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
