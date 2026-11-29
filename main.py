#!/usr/bin/env python3
"""THE WORLD TODAY -- front page for Sunday, 29 November 2026.

Draws a one-page newspaper front page (1024x1024 PNG) summing up the
day's world news, using Pillow only. No network, no randomness, no
timestamps: running it twice writes byte-identical output.

Stories (first reported 29 November 2026, WIB):
  1. Trump meets Putin in Anchorage, Alaska (11:30 local)
  2. Spain votes in a snap general election; PP leads, Vox may enter govt
  3. Netanyahu offers Eisenkot the first PM term in a unity government
  4. M5.0 earthquake off Manhattan Beach, Los Angeles
  5. Russell takes Qatar GP pole ahead of champion Antonelli
  6. OPEC+ meets on 2027 output; Brent near $95.44
  Strip: AI labs rumoured to sit on crypto "bombshells" (Guardian)

Usage:  python3 main.py        # writes /output/entry.png
"""

import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "/output/entry.png"

PAPER = (248, 244, 232)   # warm newsprint
INK = (17, 17, 17)        # near-black
RED = (139, 26, 26)       # kicker red
GREY = (112, 106, 94)     # captions / footer
SKY = (178, 208, 226)     # lead-art sky
SKY_LO = (214, 230, 238)  # lead-art horizon
MOUNTAIN = (74, 96, 122)  # lead-art mountains
MOUNTAIN_FAR = (110, 130, 152)
GROUND = (58, 74, 60)     # lead-art ground

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    """Load a TTF font; fall back to Pillow's built-in bitmap font."""
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines fitting max_w pixels."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, x, y, lines, fnt, fill, leading):
    """Draw stacked lines starting at (x, y); returns the y below them."""
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def centred(draw, cx, y, text, fnt, fill):
    """Draw text centred on cx at height y; returns its pixel width."""
    w = draw.textlength(text, font=fnt)
    draw.text((cx - w / 2, y), text, font=fnt, fill=fill)
    return w


def rule(draw, y, x0=36, x1=988, width=1, fill=INK):
    """A horizontal rule from x0 to x1 at height y."""
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


# ---------------------------------------------------------------------------
# Small drawn thumbnails (geometric, no faces, no photographs)
# ---------------------------------------------------------------------------

def thumb_spain(draw, x, y, w, h):
    """Ballot box in Spanish red and yellow, with a ballot slip."""
    draw.rectangle([x, y, x + w, y + h], fill=(252, 209, 85))
    draw.rectangle([x, y, x + w, y + h // 3], fill=(170, 21, 27))
    draw.rectangle([x, y + 2 * h // 3, x + w, y + h], fill=(170, 21, 27))
    draw.rectangle([x + w // 4, y + h // 4, x + 3 * w // 4, y + 3 * h // 4],
                   fill=(248, 244, 232), outline=INK, width=2)
    draw.line([(x + w // 4 + 6, y + h // 2), (x + w // 2 - 4, y + 3 * h // 4 - 8),
               (x + 3 * w // 4 - 8, y + h // 4 + 10)], fill=RED, width=4)
    # Ballot slip stays inside the thumbnail (never above its top edge).
    draw.rectangle([x + w // 2 - 8, y + 4, x + w // 2 + 22, y + h // 4 + 6],
                   fill=(255, 255, 255), outline=INK, width=2)


def thumb_israel(draw, x, y, w, h):
    """Blue-and-white columns (a parliament building) under a pale sky."""
    draw.rectangle([x, y, x + w, y + h], fill=(214, 228, 240))
    draw.rectangle([x, y + 3 * h // 4, x + w, y + h], fill=(38, 68, 104))
    for i in range(4):
        cx = x + 18 + i * (w - 36) // 3
        draw.rectangle([cx - 8, y + h // 4, cx + 8, y + 3 * h // 4],
                       fill=(255, 255, 255), outline=INK, width=2)
    draw.polygon([(x + 6, y + h // 4), (x + w // 2, y + 8),
                  (x + w - 6, y + h // 4)], fill=(38, 68, 104))
    draw.rectangle([x + 6, y + h // 4 - 8, x + w - 6, y + h // 4],
                   fill=(38, 68, 104))


def thumb_quake(draw, x, y, w, h):
    """Seismograph zig-zag over cracked ground."""
    draw.rectangle([x, y, x + w, y + h], fill=(30, 30, 34))
    pts = [(x + 6, y + h // 2)]
    step = (w - 12) // 10
    for i in range(1, 10):
        dy = (-34 if i % 2 else 30) if i in (3, 4, 5, 6) else 0
        pts.append((x + 6 + i * step, y + h // 2 + dy))
    pts.append((x + w - 6, y + h // 2))
    draw.line(pts, fill=(255, 196, 0), width=3)
    draw.line([(x, y + 3 * h // 4), (x + w // 3, y + h - 6),
               (x + 2 * w // 3, y + 3 * h // 4 + 4), (x + w, y + h - 4)],
              fill=(200, 200, 200), width=2)


def thumb_race(draw, x, y, w, h):
    """Chequered flag over a racing curve."""
    draw.rectangle([x, y, x + w, y + h], fill=(16, 120, 70))
    for r in range(3):
        for c in range(6):
            if (r + c) % 2 == 0:
                draw.rectangle([x + 14 + c * 16, y + 12 + r * 16,
                                x + 30 + c * 16, y + 28 + r * 16],
                               fill=(255, 255, 255))
    # Track curve kept inside the thumbnail's own bounds.
    draw.arc([x + 4, y + h // 2, x + w - 4, y + h], 180, 360,
             fill=(255, 255, 255), width=8)
    draw.ellipse([x + w - 34, y + h - 26, x + w - 10, y + h - 2],
                 fill=(255, 196, 0), outline=INK, width=2)


def thumb_opec(draw, x, y, w, h):
    """Oil derrick silhouette against a dusk sky."""
    draw.rectangle([x, y, x + w, y + h], fill=(232, 178, 94))
    draw.polygon([(x + w // 2 - 26, y + h), (x + w // 2 - 8, y + 12),
                  (x + w // 2 + 8, y + 12), (x + w // 2 + 26, y + h)],
                 fill=(40, 40, 40))
    draw.line([(x + w // 2 - 20, y + h - 22), (x + w // 2 + 20, y + h - 22)],
              fill=(40, 40, 40), width=3)
    draw.line([(x + w // 2, y + 12), (x + w // 2 + 34, y + 26)],
              fill=(40, 40, 40), width=4)
    draw.ellipse([x + w - 34, y + 10, x + w - 10, y + 34],
                 fill=(255, 240, 200), outline=INK, width=2)


def lead_art(draw, x, y, w, h):
    """Anchorage: pale sky, sun, snow-capped ranges, two flags on poles."""
    draw.rectangle([x, y, x + w, y + h], fill=SKY)
    draw.rectangle([x, y + 2 * h // 3, x + w, y + h], fill=SKY_LO)
    draw.ellipse([x + w - 120, y + 14, x + w - 58, y + 76],
                 fill=(255, 238, 170), outline=(230, 200, 110), width=2)
    draw.polygon([(x, y + h), (x + 180, y + 30), (x + 360, y + h)],
                 fill=MOUNTAIN_FAR)
    draw.polygon([(x + 300, y + h), (x + 560, y + 8), (x + 820, y + h)],
                 fill=MOUNTAIN)
    draw.polygon([(x + 180, y + 30), (x + 150, y + 62), (x + 210, y + 62)],
                 fill=(255, 255, 255))
    draw.polygon([(x + 560, y + 8), (x + 522, y + 48), (x + 598, y + 48)],
                 fill=(255, 255, 255))
    draw.rectangle([x, y + 5 * h // 6, x + w, y + h], fill=GROUND)
    for cx, flag in ((x + 400, "us"), (x + 540, "ru")):
        draw.line([(cx, y + 52), (cx, y + 5 * h // 6)], fill=INK, width=3)
        if flag == "us":
            for i in range(7):
                draw.rectangle([cx, y + 52 + i * 6, cx + 66, y + 58 + i * 6],
                               fill=(178, 34, 52) if i % 2 == 0 else (255, 255, 255))
            draw.rectangle([cx, y + 52, cx + 28, y + 76], fill=(60, 59, 110))
        else:
            for i, col in enumerate(((255, 255, 255), (0, 57, 166), (213, 0, 50))):
                draw.rectangle([cx, y + 52 + i * 14, cx + 66, y + 66 + i * 14],
                               fill=col)
    draw.rectangle([x, y, x + w, y + h], outline=INK, width=2)


# ---------------------------------------------------------------------------
# Front page
# ---------------------------------------------------------------------------

def story_cell(draw, x, y, w, h, thumb, kicker, headline, summary):
    """One grid story: thumbnail left, kicker + headline + summary right."""
    thumb(draw, x, y, 140, h)
    tx, tw = x + 152, w - 152
    draw.text((tx, y + 2), kicker, font=font(SANS_B, 15), fill=RED)
    hl = wrap(draw, headline, font(SERIF_B, 22), tw)
    yy = draw_lines(draw, tx, y + 22, hl[:2], font(SERIF_B, 22), INK, 26)
    sm = wrap(draw, summary, font(SANS, 15), tw)
    draw_lines(draw, tx, yy + 4, sm[:3], font(SANS, 15), INK, 19)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # Frame.
    draw.rectangle([16, 16, W - 17, H - 17], outline=INK, width=2)

    # Masthead.
    centred(draw, W // 2, 34, "THE WORLD TODAY", font(SERIF_B, 84), INK)
    centred(draw, W // 2, 132,
            "S U N D A Y ,  2 9  N O V E M B E R  2 0 2 6",
            font(SANS, 20), INK)
    rule(draw, 162, width=3)
    rule(draw, 168, width=1)

    # Lead story: summit in Alaska.
    draw.text((36, 182), "SUMMIT IN ALASKA", font=font(SANS_B, 20), fill=RED)
    centred(draw, W // 2, 206, "TRUMP AND PUTIN", font(SERIF_B, 48), INK)
    centred(draw, W // 2, 258, "MEET IN ALASKA", font(SERIF_B, 48), INK)
    lead_art(draw, 36, 316, 952, 150)
    draw.text((36, 474),
              "Anchorage, Alaska \u2014 the two leaders meet at 11:30 local "
              "time. Illustration.",
              font=font(SERIF, 15), fill=GREY)
    standfirst = ("The first face-to-face talks of the year put Ukraine, "
                  "energy and Arctic security on the table \u2014 as the "
                  "world watches Anchorage.")
    sl = wrap(draw, standfirst, font(SERIF, 21), 952)
    draw_lines(draw, 36, 500, sl[:2], font(SERIF, 21), INK, 27)
    rule(draw, 556, width=1)

    # Grid: four stories in two rows of two.
    story_cell(draw, 36, 572, 466, 140, thumb_spain, "ELECTION",
               "SPAIN VOTES IN SNAP ELECTION",
               "Polls open across Spain in a snap general election. The PP "
               "leads, but Vox could enter government for the first time.")
    story_cell(draw, 522, 572, 466, 140, thumb_israel, "ISRAEL",
               "NETANYAHU OFFERS EISENKOT FIRST TERM",
               "The prime minister offers Gadi Eisenkot the first turn as "
               "premier in a unity government deal.")
    rule(draw, 726, width=1)
    draw.line([(512, 572), (512, 872)], fill=INK, width=1)
    story_cell(draw, 36, 742, 466, 140, thumb_quake, "EARTHQUAKE",
               "M5.0 QUAKE OFF LOS ANGELES",
               "A magnitude 5.0 earthquake strikes off Manhattan Beach at "
               "09:30 local time. No injuries reported.")
    story_cell(draw, 522, 742, 466, 140, thumb_race, "FORMULA 1",
               "RUSSELL ON POLE IN QATAR",
               "George Russell takes pole position for the Qatar Grand Prix, "
               "ahead of champion Kimi Antonelli.")
    rule(draw, 898, width=1)

    # OPEC+ full-width row.
    draw.text((36, 912), "ENERGY", font=font(SANS_B, 15), fill=RED)
    draw.text((36, 932), "OPEC+ MEETS ON 2027 OUTPUT",
              font=font(SERIF_B, 24), fill=INK)
    opec = wrap(draw, "Producers gather to set 2027 output policy as Brent "
                       "crude trades near $95.44 a barrel.",
                font(SANS, 16), 430)
    draw_lines(draw, 560, 916, opec[:2], font(SANS, 16), INK, 20)

    # Bottom strip: the Guardian's crypto line.
    draw.rectangle([36, 964, 988, 990], fill=INK)
    centred(draw, W // 2, 972,
            "ALSO: AI LABS RUMOURED TO BE SITTING ON CRYPTO "
            "\u2018BOMBSHELLS\u2019 \u2014 THE GUARDIAN",
            font(SANS_B, 15), (248, 244, 232))

    # Footer: sources (kept inside the frame, clear of the bottom edge).
    centred(draw, W // 2, 994,
            "Sources: CFR Daily News Brief \u2022 EU Reports \u2022 Xinhua "
            "\u2022 KTLA / AP \u2022 BBC Sport \u2022 Reuters \u2022 The "
            "Guardian",
            font(SANS, 11), GREY)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    img.save(OUT, format="PNG")
    print("wrote", OUT, img.size)


if __name__ == "__main__":
    main()
