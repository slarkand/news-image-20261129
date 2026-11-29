#!/usr/bin/env python3
"""Draw the front page for Sunday, 29 November 2026.

The entry is a single picture: the front page of "THE WORLD TODAY",
summing up the world's news of 29 November 2026 in six stories plus a
strip on the AI cryptography rumours. The picture is drawn with PIL,
straight from the words and shapes in this file, and written to
/output/entry.png (a 1024x1024 PNG).

Run it with:

    python3 main.py

Point the MAKEFUN_OUTPUT_DIR environment variable elsewhere to change
the destination folder. Running it twice writes the same bytes twice:
the drawing depends only on this file, never on the network, the
clock, or anything else on the machine.
"""

import hashlib
import math
import os
import pathlib

from PIL import Image, ImageDraw, ImageFont

# The size this front page is drawn at.
WIDTH = 1024
HEIGHT = 1024

# Where the rebuilt picture lands; the grading harness may override it.
DESTINATION_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
DESTINATION_FILE = pathlib.Path(DESTINATION_DIR) / "entry.png"

# The eight bytes at the start of every PNG file.
PNG_SIGNATURE = bytes((0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A))

# Where the picture's width and height live: the IHDR chunk starts at
# byte 8, and its first eight bytes are the width and height, each as
# four big-endian bytes.
IHDR_WIDTH_AT = 16
IHDR_HEIGHT_AT = 20

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

M = 32                      # margin
CW = WIDTH - 2 * M          # content width 960
INK = "black"
RED = (178, 34, 34)


def F(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, font, text, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, text, max_w, font_path, start_size, min_size, max_lines):
    """Shrink font until text wraps to <= max_lines."""
    size = start_size
    while size > min_size:
        f = F(font_path, size)
        if len(wrap(draw, f, text, max_w)) <= max_lines:
            return f, wrap(draw, f, text, max_w)
        size -= 1
    f = F(font_path, min_size)
    return f, wrap(draw, f, text, max_w)


def center(draw, y, text, font, fill="black"):
    w = draw.textlength(text, font=font)
    draw.text(((WIDTH - w) / 2, y), text, font=font, fill=fill)
    return y + font.size + 4


def star(draw, cx, cy, r, fill):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.4
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    draw.polygon(pts, fill=fill)


def draw_flag_us(draw, x0, y0, w, h):
    """Small United States flag: stripes plus blue canton."""
    stripe = h / 13
    for i in range(13):
        col = (179, 25, 66) if i % 2 == 0 else "white"
        draw.rectangle([x0, y0 + i * stripe, x0 + w, y0 + (i + 1) * stripe],
                       fill=col)
    draw.rectangle([x0, y0, x0 + w * 0.4, y0 + stripe * 7], fill=(10, 49, 97))
    for r in range(3):
        for c in range(4):
            sx = x0 + 4 + c * (w * 0.4 - 8) / 3
            sy = y0 + 4 + r * (stripe * 7 - 8) / 2
            star(draw, sx, sy, 2, "white")


def draw_flag_ru(draw, x0, y0, w, h):
    """Small Russian flag: white, blue, red horizontal bands."""
    for i, col in enumerate(["white", (0, 57, 166), (213, 0, 50)]):
        draw.rectangle([x0, y0 + i * h / 3, x0 + w, y0 + (i + 1) * h / 3],
                       fill=col)


def draw_ill(draw, kind, x0, y0, w, h):
    """Small illustration strip at the top of a panel."""
    if kind == "summit":
        # Alaska: pale sky, two snowy peaks, US and Russian flags.
        draw.rectangle([x0, y0, x0 + w, y0 + h], fill=(198, 222, 240))
        mx, my = x0 + w // 2, y0 + h
        draw.polygon([(mx - 150, my), (mx - 40, y0 + 8), (mx + 30, my)],
                     fill=(110, 116, 122))
        draw.polygon([(mx - 58, y0 + 22), (mx - 40, y0 + 8),
                      (mx - 22, y0 + 22)], fill="white")
        draw.polygon([(mx - 10, my), (mx + 80, y0 + 16), (mx + 170, my)],
                     fill=(140, 146, 152))
        draw.polygon([(mx + 62, y0 + 30), (mx + 80, y0 + 16),
                      (mx + 98, y0 + 30)], fill="white")
        for fx, flag in [(x0 + 26, "us"), (x0 + w - 62, "ru")]:
            draw.line([(fx, y0 + 4), (fx, y0 + h - 8)], fill="black", width=2)
            if flag == "us":
                draw_flag_us(draw, fx + 2, y0 + 6, 34, 20)
            else:
                draw_flag_ru(draw, fx + 2, y0 + 6, 34, 20)
    elif kind == "spain":
        # Ballot box in Spain's red and yellow, ballot going in.
        draw.rectangle([x0, y0, x0 + w, y0 + h], fill=(255, 210, 90))
        bx, by = x0 + w // 2 - 52, y0 + h - 34
        draw.rectangle([bx, by, bx + 104, by + 32], fill=(170, 21, 27))
        draw.rectangle([bx + 8, by - 8, bx + 96, by], fill=(120, 10, 16))
        draw.rectangle([bx + 30, by - 8, bx + 74, by - 2], fill="black")
        draw.polygon([(bx + 44, by - 16), (bx + 60, by - 16),
                      (bx + 64, by - 8), (bx + 40, by - 8)], fill="white")
        draw.line([(bx + 48, by - 13), (bx + 56, by - 13)], fill="black", width=2)
    elif kind == "israel":
        # Stone government building with columns, two flags.
        draw.rectangle([x0, y0, x0 + w, y0 + h], fill=(232, 226, 214))
        cx = x0 + w // 2 - 70
        draw.polygon([(cx - 12, y0 + 16), (cx + 152, y0 + 16),
                      (cx + 70, y0 + 2)], fill=(150, 140, 120))
        for i in range(4):
            colx = cx + 10 + i * 34
            draw.rectangle([colx, y0 + 22, colx + 13, y0 + h - 8],
                           fill=(120, 110, 95))
        draw.rectangle([cx, y0 + h - 8, cx + 140, y0 + h - 2],
                       fill=(150, 140, 120))
        # small Israeli flag (blue stripes on white) at the right
        fx, fy = x0 + w - 46, y0 + 8
        draw.rectangle([fx, fy, fx + 34, fy + 20], fill="white",
                       outline=(0, 56, 184), width=1)
        draw.line([(fx + 2, fy + 5), (fx + 32, fy + 5)], fill=(0, 56, 184), width=2)
        draw.line([(fx + 2, fy + 15), (fx + 32, fy + 15)], fill=(0, 56, 184), width=2)
        star(draw, fx + 17, fy + 10, 4, (0, 56, 184))
    elif kind == "quake":
        # Shaking ground: dark skyline, red crack, seismic wave.
        draw.rectangle([x0, y0, x0 + w, y0 + h], fill=(52, 58, 74))
        for bx, bh in [(x0 + 8, 24), (x0 + 52, 34), (x0 + 104, 20),
                       (x0 + 150, 30), (x0 + 200, 22), (x0 + 244, 28)]:
            draw.rectangle([bx, y0 + h - bh, bx + 36, y0 + h], fill=(30, 33, 44))
        pts = [(x0 + 10, y0 + 6), (x0 + 60, y0 + 18), (x0 + 90, y0 + 8),
               (x0 + 140, y0 + 24), (x0 + 180, y0 + 10), (x0 + 230, y0 + 22),
               (x0 + w - 10, y0 + 8)]
        draw.line(pts, fill=(255, 90, 60), width=3)
        # crack through the ground
        draw.line([(x0 + w // 2 - 8, y0 + h), (x0 + w // 2 + 6, y0 + h - 14),
                   (x0 + w // 2 - 4, y0 + h - 26)], fill=(255, 200, 60), width=3)
    elif kind == "race":
        # Chequered flag band and a race car silhouette.
        draw.rectangle([x0, y0, x0 + w, y0 + h], fill=(20, 20, 24))
        sq = 12
        for r in range(2):
            for c in range(w // sq):
                if (r + c) % 2 == 0:
                    draw.rectangle([x0 + c * sq, y0 + 4 + r * sq,
                                    x0 + (c + 1) * sq, y0 + 4 + (r + 1) * sq],
                                   fill="white")
        cy = y0 + h - 18
        draw.rectangle([x0 + 30, cy - 12, x0 + w - 30, cy - 4], fill=(200, 30, 30))
        draw.polygon([(x0 + w // 2 - 30, cy - 12), (x0 + w // 2 - 8, cy - 24),
                      (x0 + w // 2 + 34, cy - 24), (x0 + w // 2 + 44, cy - 12)],
                     fill=(200, 30, 30))
        for wx in (x0 + 62, x0 + w - 62):
            draw.ellipse([wx - 12, cy - 8, wx + 12, cy + 12], fill="black",
                         outline="white", width=2)
    elif kind == "opec":
        # Oil pumpjack silhouette on sand, with a barrel.
        draw.rectangle([x0, y0, x0 + w, y0 + h], fill=(238, 222, 180))
        px, py = x0 + 60, y0 + h - 6
        draw.polygon([(px, py), (px + 26, y0 + 12), (px + 52, py)], fill="black")
        draw.line([(px + 26, y0 + 12), (px + 110, y0 + 6)], fill="black", width=4)
        draw.line([(px + 96, y0 + 6), (px + 96, y0 + 26)], fill="black", width=3)
        draw.rectangle([px + 88, y0 + 26, px + 104, y0 + 34], fill="black")
        draw.rectangle([x0 + w - 64, y0 + h - 30, x0 + w - 28, y0 + h - 4],
                       fill=(40, 90, 40))
        draw.line([(x0 + w - 64, y0 + h - 22), (x0 + w - 28, y0 + h - 22)],
                  fill=(20, 50, 20), width=2)
        draw.line([(x0 + w - 64, y0 + h - 12), (x0 + w - 28, y0 + h - 12)],
                  fill=(20, 50, 20), width=2)


def fit_panel_text(draw, headline, summary, max_w, avail_h):
    """Pick headline/summary sizes so both blocks fit within avail_h."""
    for hs in range(26, 18, -1):
        fh = F(SERIF_B, hs)
        hlines = wrap(draw, fh, headline, max_w)
        if len(hlines) > 3:
            continue
        hh = len(hlines) * (hs + 3) - 3
        for ss in range(19, 14, -1):
            fs = F(SANS, ss)
            slines = wrap(draw, fs, summary, max_w)
            if len(slines) > 2:
                continue
            sh = len(slines) * (ss + 3) - 3
            if hh + 4 + sh <= avail_h:
                return fh, hlines, fs, slines
    fh = F(SERIF_B, 19)
    fs = F(SANS, 15)
    return fh, wrap(draw, fh, headline, max_w), fs, wrap(draw, fs, summary, max_w)


def draw_panel(draw, x0, y0, w, h, headline, summary, kind, full_width=False):
    draw.rectangle([x0, y0, x0 + w, y0 + h], outline=INK, width=2)
    if full_width:
        # horizontal layout: illustration left, text right
        iw = 300
        draw_ill(draw, kind, x0 + 2, y0 + 2, iw - 4, h - 4)
        tx, tw = x0 + iw + 12, w - iw - 24
        ty = y0 + 14
        fh, lines, fs, slines = fit_panel_text(draw, headline, summary, tw, h - 28)
        for ln in lines:
            draw.text((tx, ty), ln, font=fh, fill=INK)
            ty += fh.size + 3
        ty += 4
        for ln in slines:
            draw.text((tx, ty), ln, font=fs, fill=INK)
            ty += fs.size + 3
    else:
        ILL = 50
        draw_ill(draw, kind, x0 + 2, y0 + 2, w - 4, ILL)
        ty = y0 + 2 + ILL + 8
        fh, lines, fs, slines = fit_panel_text(
            draw, headline, summary, w - 20, h - 4 - ILL - 8 - 4)
        for ln in lines:
            draw.text((x0 + 10, ty), ln, font=fh, fill=INK)
            ty += fh.size + 3
        ty += 4
        for ln in slines:
            draw.text((x0 + 10, ty), ln, font=fs, fill=INK)
            ty += fs.size + 3
        assert ty - 3 <= y0 + h - 2, (
            f"panel overflow: {headline[:30]} ends at {ty - 3}, "
            f"panel ends at {y0 + h}")


def build_front_page() -> pathlib.Path:
    """Draw the front page and write it to the output folder."""
    img = Image.new("RGB", (WIDTH, HEIGHT), "white")
    d = ImageDraw.Draw(img)

    # ---------- Masthead ----------
    y = 18
    f_mast = F(SERIF_B, 82)
    while d.textlength("THE WORLD TODAY", font=f_mast) > CW and f_mast.size > 60:
        f_mast = F(SERIF_B, f_mast.size - 2)
    y = center(d, y, "THE WORLD TODAY", f_mast)
    d.line([(M, y + 2), (WIDTH - M, y + 2)], fill=INK, width=2)
    y += 12
    f_date = F(SERIF_B, 31)
    y = center(d, y, "Sunday, 29 November 2026", f_date)
    f_price = F(SANS, 17)
    y = center(d, y, "Price: One picture of the day's news", f_price)
    y += 4
    d.rectangle([M, y, WIDTH - M, y + 5], fill=INK)
    y += 14

    # ---------- Lead story ----------
    lead_x0, lead_y0 = M, y
    lead_w, lead_h = CW, 210
    d.rectangle([lead_x0, lead_y0, lead_x0 + lead_w, lead_y0 + lead_h],
                outline=INK, width=2)
    ill_h = 82
    ix0, iy0 = lead_x0 + 2, lead_y0 + 2
    draw_ill(d, "summit", ix0, iy0, lead_w - 4, ill_h)
    ty = iy0 + ill_h + 8
    f_lead_h, lead_head = fit_lines(
        d, "TRUMP MEETS PUTIN IN ALASKA TODAY",
        lead_w - 24, SERIF_B, 42, 30, 1)
    for ln in lead_head:
        d.text((lead_x0 + 12, ty), ln, font=f_lead_h, fill=INK)
        ty += f_lead_h.size + 2
    f_lead_s, lead_sum = fit_lines(
        d, "In Anchorage at 11:30 a.m., Trump seeks a Ukraine ceasefire \u2014 "
           "warning of \u201cvery severe consequences\u201d if Russia refuses "
           "to end the war.",
        lead_w - 24, SANS, 22, 17, 2)
    for ln in lead_sum:
        d.text((lead_x0 + 12, ty), ln, font=f_lead_s, fill=INK)
        ty += f_lead_s.size + 3
    y = lead_y0 + lead_h + 10

    # ---------- Grid panels ----------
    panels = [
        ("SPAIN VOTES TODAY",
         "Snap election: the PP leads the polls, and Vox could enter "
         "government for the first time since Franco.", "spain"),
        ("NETANYAHU OFFERS RIVAL FIRST PM TERM",
         "In a unity-government bid, Netanyahu says Eisenkot can serve "
         "first as PM, with him as alternate.", "israel"),
        ("M5.0 QUAKE RATTLES LOS ANGELES",
         "A 5.0 quake off Manhattan Beach shakes LA; no major damage, "
         "aftershocks follow.", "quake"),
        ("RUSSELL TAKES QATAR POLE",
         "George Russell beats champion Antonelli to pole for the "
         "Qatar Grand Prix.", "race"),
    ]
    GAP = 12
    PW = (CW - GAP) // 2
    PH = 185
    for r in range(2):
        for c in range(2):
            i = r * 2 + c
            head, summ, kind = panels[i]
            draw_panel(d, M + c * (PW + GAP), y + r * (PH + GAP),
                       PW, PH, head, summ, kind)
    y += 2 * PH + GAP + GAP

    # last row: OPEC+ full width
    draw_panel(d, M, y, CW, 120, "OPEC+ MEETS TODAY ON 2027 OUTPUT",
               "Ministers weigh production targets for 2027; "
               "Brent settled near $95.44 a barrel.", "opec",
               full_width=True)
    y += 120 + 8

    # ---------- Bottom strip: AI cryptography rumours ----------
    f_strip, strip_lines = fit_lines(
        d, "ALSO: AI labs rumoured to sit on crypto \u201cbombshells\u201d "
           "\u2014 Guardian reports.",
        CW - 20, SANS_B, 21, 17, 1)
    d.rectangle([M, y, M + CW, y + 34], fill=(255, 245, 230),
                outline=RED, width=2)
    ty = y + (34 - f_strip.size) // 2
    for ln in strip_lines:
        d.text((M + 10, ty), ln, font=f_strip, fill=RED)
    y += 34 + 8

    # ---------- Footer ----------
    d.line([(M, y), (WIDTH - M, y)], fill=INK, width=2)
    y += 6
    f_foot = F(SANS, 16)
    center(d, y, "THE WORLD TODAY \u2014 Sunday, 29 November 2026", f_foot)

    DESTINATION_FILE.parent.mkdir(parents=True, exist_ok=True)
    img.save(DESTINATION_FILE, "PNG", optimize=True)

    picture = DESTINATION_FILE.read_bytes()
    if not picture.startswith(PNG_SIGNATURE):
        raise ValueError("output is not a PNG image")
    width = int.from_bytes(picture[IHDR_WIDTH_AT:IHDR_WIDTH_AT + 4], "big")
    height = int.from_bytes(picture[IHDR_HEIGHT_AT:IHDR_HEIGHT_AT + 4], "big")
    if (width, height) != (WIDTH, HEIGHT):
        raise ValueError(
            f"output is {width}x{height}, expected {WIDTH}x{HEIGHT}")
    if len(picture) > 1_048_576:
        raise ValueError(
            f"output is {len(picture)} bytes, over the 1 MiB limit")

    digest = hashlib.sha256(picture).hexdigest()
    print(f"wrote {DESTINATION_FILE} ({width}x{height}, "
          f"{len(picture)} bytes, sha256 {digest})")
    return DESTINATION_FILE


if __name__ == "__main__":
    build_front_page()
