#!/usr/bin/env python3
"""Hand-draw a 1024x1024 newspaper front page for 5 December 2026.

Everything is drawn with Pillow shapes and real rendered text; no
AI-generated imagery. Running this script twice must produce byte
identical output.
"""

import hashlib
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

PAGE = 1024
OUT_NAME = "entry.png"

INK = (17, 17, 17)
PAPER = (250, 248, 242)
RED = (185, 28, 28)
NAVY = (31, 58, 95)
AMBER = (180, 83, 9)
TEAL = (15, 118, 110)
GREY = (90, 90, 90)
SKY = (169, 198, 222)
SUN = (245, 197, 66)
BUILDING = (34, 57, 94)
WINDOW = (245, 197, 66)
YELLOW = (250, 204, 21)

SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS_REG = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"


def load_font(path, size):
    return ImageFont.truetype(path, size)


def fit_lines(draw, text, font, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    words = text.split()
    lines = []
    current = ""
    for word in words:
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=font) <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def centred_text(draw, cx, y, text, font, fill):
    width = draw.textlength(text, font=font)
    draw.text((cx - width / 2, y), text, font=font, fill=fill)


def starburst(draw, cx, cy, outer, inner, points, fill):
    coords = []
    for i in range(points * 2):
        radius = outer if i % 2 == 0 else inner
        angle = math.pi * i / points - math.pi / 2
        coords.append((cx + radius * math.cos(angle),
                       cy + radius * math.sin(angle)))
    draw.polygon(coords, fill=fill)


def draw_plane(draw, nose_x, nose_y):
    """A small white propeller plane, nose pointing right."""
    body = [
        (nose_x - 118, nose_y),
        (nose_x - 18, nose_y - 8),
        (nose_x + 10, nose_y - 3),
        (nose_x + 10, nose_y + 4),
        (nose_x - 18, nose_y + 8),
        (nose_x - 118, nose_y + 8),
    ]
    draw.polygon(body, fill=(255, 255, 255))
    wing = [
        (nose_x - 68, nose_y + 4),
        (nose_x - 44, nose_y + 34),
        (nose_x - 30, nose_y + 34),
        (nose_x - 46, nose_y + 4),
    ]
    draw.polygon(wing, fill=(255, 255, 255))
    tail = [
        (nose_x - 118, nose_y),
        (nose_x - 106, nose_y - 24),
        (nose_x - 94, nose_y - 24),
        (nose_x - 100, nose_y + 2),
    ]
    draw.polygon(tail, fill=(255, 255, 255))


def leaflet(draw, cx, cy, angle_deg):
    """One small falling white leaflet, rotated by angle_deg."""
    w, h = 16, 11
    a = math.radians(angle_deg)
    cos_a, sin_a = math.cos(a), math.sin(a)
    corners = []
    for dx, dy in ((-w / 2, -h / 2), (w / 2, -h / 2),
                   (w / 2, h / 2), (-w / 2, h / 2)):
        corners.append((cx + dx * cos_a - dy * sin_a,
                        cy + dx * sin_a + dy * cos_a))
    draw.polygon(corners, fill=(255, 255, 255), outline=(120, 120, 120))


def draw_havana_scene(draw, left, top, right, bottom):
    """Sky, sun, plane, skyline, leaflets and the HAVANA caption bar."""
    draw.rectangle([left, top, right, bottom], fill=SKY,
                   outline=INK, width=3)
    draw.ellipse([left + 28, top + 22, left + 88, top + 82], fill=SUN)
    draw_plane(draw, right - 70, top + 52)
    leaflet(draw, left + 150, top + 118, -18)
    leaflet(draw, right - 42, top + 128, 14)
    leaflet(draw, left + 250, top + 88, 24)

    base = bottom - 30
    blocks = [
        (left + 8, base - 118, left + 108, base),
        (left + 108, base - 88, left + 196, base),
        (left + 196, base - 148, left + 300, base),
        (left + 300, base - 104, right - 8, base),
    ]
    for x0, y0, x1, y1 in blocks:
        draw.rectangle([x0, y0, x1, y1], fill=BUILDING)
    # Dome on the middle tower.
    draw.pieslice([left + 226, base - 178, left + 272, base - 132],
                  start=180, end=360, fill=BUILDING)
    draw.rectangle([left + 246, base - 196, left + 252, base - 178],
                   fill=BUILDING)

    lit = [(left + 24, base - 96), (left + 52, base - 96),
           (left + 24, base - 60), (left + 80, base - 60),
           (left + 52, base - 24), (left + 130, base - 66),
           (left + 168, base - 40), (left + 130, base - 24),
           (left + 214, base - 108), (left + 258, base - 108),
           (left + 214, base - 66), (left + 258, base - 30),
           (left + 318, base - 84), (left + 356, base - 60),
           (left + 318, base - 30), (left + 356, base - 24)]
    for wx, wy in lit:
        draw.rectangle([wx, wy, wx + 9, wy + 9], fill=WINDOW)

    draw.rectangle([left, base, right, bottom], fill=INK)
    caption = load_font(SANS_BOLD, 22)
    draw.text((left + 12, base + 3), "HAVANA", font=caption,
              fill=(255, 255, 255))


def draw_icon(draw, x, y, kind, colour):
    draw.rounded_rectangle([x, y, x + 88, y + 88], radius=14, fill=colour)
    cx, cy = x + 44, y + 44
    if kind == "star":
        starburst(draw, cx, cy, 34, 13, 8, (255, 255, 255))
    elif kind == "alert":
        draw.polygon([(cx, cy - 32), (cx + 32, cy + 24), (cx - 32, cy + 24)],
                     fill=(255, 255, 255))
        mark = load_font(SANS_BOLD, 46)
        label = "!"
        w = draw.textlength(label, font=mark)
        draw.text((cx - w / 2, cy - 26), label, font=mark, fill=colour)
    elif kind == "bars":
        heights = [22, 34, 46]
        for i, h in enumerate(heights):
            bx = x + 16 + i * 22
            draw.rectangle([bx, y + 70 - h, bx + 14, y + 70],
                           fill=(255, 255, 255))
    elif kind == "flag":
        draw.rectangle([x + 20, y + 16, x + 26, y + 72],
                       fill=(255, 255, 255))
        draw.polygon([(x + 26, y + 16), (x + 70, y + 26),
                      (x + 26, y + 40)], fill=(255, 255, 255))


def draw_story(draw, x, y, kind, colour, kicker, title, sub):
    draw_icon(draw, x, y, kind, colour)
    tx = x + 102
    text_w = 362
    kick_font = load_font(SANS_BOLD, 23)
    draw.text((tx, y + 2), kicker, font=kick_font, fill=colour)
    title_font = load_font(SANS_BOLD, 31)
    cursor = y + 32
    for line in fit_lines(draw, title, title_font, text_w):
        draw.text((tx, cursor), line, font=title_font, fill=INK)
        cursor += 36
    sub_font = load_font(SANS_REG, 22)
    cursor += 6
    for line in fit_lines(draw, sub, sub_font, text_w):
        draw.text((tx, cursor), line, font=sub_font, fill=GREY)
        cursor += 27


def build_page():
    img = Image.new("RGB", (PAGE, PAGE), PAPER)
    draw = ImageDraw.Draw(img)
    draw.rectangle([10, 10, PAGE - 11, PAGE - 11], outline=INK, width=4)

    masthead = load_font(SERIF_BOLD, 76)
    centred_text(draw, PAGE / 2, 36, "THE WORLD TODAY", masthead, INK)
    draw.line([(40, 140), (984, 140)], fill=INK, width=3)
    date_font = load_font(SANS_BOLD, 38)
    centred_text(draw, PAGE / 2, 152, "SATURDAY  ·  5 DECEMBER 2026",
                 date_font, RED)
    draw.line([(40, 204), (984, 204)], fill=INK, width=3)

    # ---- Lead story (left) + Havana illustration (right) ----
    kick_font = load_font(SANS_BOLD, 28)
    draw.text((40, 226), "CUBA  —  MYSTERY PLANE", font=kick_font, fill=RED)
    head_font = load_font(SERIF_BOLD, 50)
    draw.text((40, 258), "MYSTERY PLANE", font=head_font, fill=INK)
    draw.text((40, 320), "OVER HAVANA", font=head_font, fill=INK)
    deck_font = load_font(SERIF_BOLD, 38)
    draw.text((40, 392), "Leaflets rain on Havana", font=deck_font, fill=RED)
    body_font = load_font(SANS_REG, 28)
    body = ("Cuba calls it an airspace violation. The U.S. denies any "
            "role; the plane later landed in Florida, pilot unknown.")
    cursor = 440
    for line in fit_lines(draw, body, body_font, 530):
        draw.text((40, cursor), line, font=body_font, fill=INK)
        cursor += 33

    draw_havana_scene(draw, 590, 226, 984, 522)

    draw.line([(40, 550), (984, 550)], fill=INK, width=3)

    # ---- 2 x 2 story grid ----
    stories = [
        ("star", RED, "RUSSIA  ·  SAROV",
         "Blast kills 5 at Russian arms centre",
         "Gunpowder charge detonated; no radiation risk."),
        ("alert", NAVY, "INDONESIA  ·  PAPUA",
         "62 killed in Papua riots",
         "69 injured, 11,000 evacuated."),
        ("bars", AMBER, "ECONOMY  ·  INDIA",
         "India hikes rates to 6%",
         "Biggest rise since 2022 to tame inflation."),
        ("flag", TEAL, "ASIA  ·  KOREA",
         "Kim ends first state visit to China",
         "Xi and Kim agree to tighten ties."),
    ]
    positions = [(40, 570), (522, 570), (40, 746), (522, 746)]
    for (kind, colour, kicker, title, sub), (sx, sy) in zip(stories,
                                                            positions):
        draw_story(draw, sx, sy, kind, colour, kicker, title, sub)

    # ---- ALSO TODAY ticker bar ----
    draw.rectangle([40, 916, 984, 974], fill=INK)
    label_font = load_font(SANS_BOLD, 26)
    draw.text((56, 930), "ALSO TODAY", font=label_font, fill=YELLOW)
    ticker_font = load_font(SANS_REG, 22)
    ticker = ("Fort Hood execution due 1 p.m. CT · Epstein-files bill "
              "passes Senate · Trump OKs military aid to Syria · "
              "SpiceJet grounds flights Dec 5–10")
    cursor = 922
    for line in fit_lines(draw, ticker, ticker_font, 744):
        draw.text((238, cursor), line, font=ticker_font,
                  fill=(255, 255, 255))
        cursor += 27

    foot_font = load_font(SANS_BOLD, 22)
    centred_text(draw, PAGE / 2, 986,
                 "THE WORLD TODAY  ·  SATURDAY 5 DECEMBER 2026",
                 foot_font, GREY)
    return img


def main():
    page = build_page()
    here = os.path.dirname(os.path.abspath(__file__))
    target = os.path.join(here, OUT_NAME)
    page.save(target, format="PNG")
    with open(target, "rb") as fh:
        digest = hashlib.sha256(fh.read()).hexdigest()
    size = os.path.getsize(target)
    print(f"wrote {target} ({size} bytes, sha256 {digest})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
