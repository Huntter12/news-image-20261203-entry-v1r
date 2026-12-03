#!/usr/bin/env python3
"""Render the news-image-20261203 front page: one 1024x1024 PNG.

Thursday 3 December 2026, 13 verified stories. Newspaper front page:
navy masthead, three pictured leads, a numbers strip, a 5x2 brief
grid ("THE DAY IN TEN"), a pin map and a DATE CHECK footer.

Stdlib + Pillow only. Deterministic: no timestamps, no randomness,
fonts resolved from fixed paths, so repeated runs are byte-identical.

Usage: python3 build.py            # writes entry.png beside this file
       python3 build.py --report   # also prints a JSON build report
"""
import hashlib
import json
import os
import sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
M = 16                      # page margin
CW = W - 2 * M              # 992 content width

CREAM = (247, 240, 220)
PAPER = (255, 253, 246)
NAVY = (20, 38, 78)
NAVY_DK = (13, 26, 54)
GOLD = (212, 164, 65)
RED = (158, 28, 28)
INK = (24, 24, 24)
GREY = (110, 110, 105)
LINE = (60, 60, 60)
SEA = (214, 232, 230)
LAND = (228, 208, 164)
LAND_EDGE = (190, 168, 120)
GREEN = (28, 110, 60)
GREEN_BG = (214, 240, 220)
TEAL = (24, 110, 110)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF = os.path.join(FONT_DIR, "DejaVuSerif.ttf")
SERIF_B = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def wrap(draw, s, f, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = s.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if text_w(draw, trial, f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_size(draw, s, path, start, max_w, minimum=7):
    """Largest size <= start whose text fits max_w."""
    size = start
    while size > minimum and text_w(draw, s, font(path, size)) > max_w:
        size -= 1
    return size


def draw_center(draw, cx, y, s, f, fill):
    w = text_w(draw, s, f)
    draw.text((cx - w / 2, y), s, font=f, fill=fill)
    return w


def pill(draw, x, y, w, h, fill, outline=None):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=h // 2,
                           fill=fill, outline=outline)


# ---------------------------------------------------------------- data
LEADS = [
    dict(n=1, tag="SUMMIT", place="BEIJING", badge="CONFIRMED",
         headline="Kim rolls into Beijing by armoured train",
         deck="First state visit to China in 15 years. Kim meets Xi "
              "Jinping, who pledges stronger ties.",
         why="Pyongyang's closest ally, in person.",
         source="Source: KCNA · Reuters", scene="train"),
    dict(n=2, tag="OBITUARY", place="OMAHA", badge="CONFIRMED",
         headline="Warren Buffett dies aged 96",
         deck="The legendary investor led Berkshire Hathaway for six "
              "decades. Tributes pour in worldwide.",
         why="The greatest investor of his age.",
         source="Source: Berkshire Hathaway · Reuters", scene="ledger"),
    dict(n=3, tag="QUAKE", place="ALEUTIAN ISLANDS", badge="CONFIRMED",
         headline="M7.5 quake shakes Alaska's Aleutians",
         deck="A magnitude 7.5 earthquake strikes near the Aleutian "
              "Islands. A tsunami warning is issued.",
         why="A Pacific warning, watched closely.",
         source="Source: USGS · Reuters", scene="quake"),
]

BRIEFS = [
    dict(n=4, tag="WAR CRIMES", place="LEBANON", badge="REPORTED",
         headline="UN finds grounds for war-crimes case",
         deck="UN cites reasonable grounds of war crimes in Lebanon.",
         source="UN · Reuters", scene="un"),
    dict(n=5, tag="DISASTER", place="MAURITANIA", badge="CONFIRMED",
         headline="224 migrants dead as boat capsizes",
         deck="At least 224 dead after a migrant boat capsizes off Mauritania.",
         source="Reuters · AP", scene="boat"),
    dict(n=6, tag="WAR", place="KYIV", badge="REPORTED",
         headline="Strikes damage British envoy's residence",
         deck="Russian strikes hit Kyiv and damage the envoy's residence.",
         source="Reuters · BBC", scene="kyiv"),
    dict(n=7, tag="OBITUARY", place="LONDON", badge="CONFIRMED",
         headline="Michael Caine, 93, dies",
         deck="The British screen legend dies aged 93 after a six-decade career.",
         source="BBC · Reuters", scene="film"),
    dict(n=8, tag="POLITICS", place="WASHINGTON", badge="CONFIRMED",
         headline="House votes to force out Epstein files",
         deck="House approves a bill to force release of more Epstein files.",
         source="AP · Reuters", scene="capitol"),
    dict(n=9, tag="WAR", place="TEHRAN", badge="REPORTED",
         headline="Iran used Starlink in attacks, Post reports",
         deck="Post reports Iran used Starlink in attacks on US forces.",
         source="Washington Post", scene="satellite"),
    dict(n=10, tag="POLITICS", place="NEW DELHI", badge="CONFIRMED",
         headline="Lok Sabha passes Delimitation Bill",
         deck="Passed by 363 votes: 850 seats, a 33% quota for women.",
         source="Reuters · The Hindu", scene="parliament"),
    dict(n=11, tag="ENERGY", place="HORMUZ", badge="REPORTED",
         headline="Brent tops $96 as Hormuz fears grow",
         deck="Brent climbs above $96 as Hormuz shipping fears grow.",
         source="Reuters", scene="oil"),
    dict(n=12, tag="WEATHER", place="CALIFORNIA", badge="REPORTED",
         headline="Storm threatens Southern California",
         deck="A powerful storm brings flash-flood fears to Southern California.",
         source="NWS · AP", scene="storm"),
    dict(n=13, tag="CRICKET", place="INDIA", badge="CONFIRMED",
         headline="India–NZ Test drawn; series 0–0",
         deck="The India–New Zealand Test ends in a draw; the series stands at 0–0.",
         source="Reuters · ESPNcricinfo", scene="cricket"),
]

STATS = [
    ("96", "WARREN BUFFETT'S AGE"),
    ("7.5", "MAGNITUDE, ALEUTIAN QUAKE"),
    ("224", "MIGRANTS DEAD OFF MAURITANIA"),
    ("363", "VOTES FOR DELIMITATION BILL"),
    ("$96+", "BRENT CRUDE, ABOVE"),
    ("15", "YRS SINCE KIM'S LAST VISIT"),
]

REGIONS = [
    ("EAST ASIA 1", NAVY), ("N. AMERICA 4", TEAL),
    ("MIDDLE EAST 3", RED), ("EUROPE 2", (58, 92, 140)),
    ("S. & C. ASIA 1", (122, 84, 32)), ("AFRICA 1", (96, 110, 44)),
    ("OCEANIA 1", (110, 64, 130)),
]

# (lon, lat) per story number; nudged so no two pins collide.
PINS = {
    1: (116, 40), 2: (-96, 41), 3: (-170, 52), 4: (35, 33),
    5: (-16, 20), 6: (30, 50), 7: (0, 51), 8: (-77, 39),
    9: (54, 36), 10: (78, 29), 11: (57, 25), 12: (-119, 34),
    13: (80, 12),
}

DATE_CHECK = [
    ("Not today's news: ",
     "the US House energy permitting bill (passed 1 Dec); Britain's ban "
     "on smart glasses in parliament (announced 2 Dec); the French bank "
     "cyberattack (1 Dec); the Mexico electoral-authority protest (2 Dec)."),
    ("Everything on this page ",
     "happened, or was first reported, on Thursday 3 December 2026."),
    ("Correction: ",
     "the Iran–Starlink report is the Washington Post's, citing US "
     "officials — not a US government statement. The Epstein bill forces "
     "release; the files themselves are not yet public. The UN finding is "
     "“reasonable grounds”, not a court verdict."),
    ("Still to come: ",
     "the tsunami warning's all-clear; the Epstein files' release "
     "timetable; the full Beijing schedule."),
]

LEGEND = ("HOW SURE: CONFIRMED = official count or several outlets · "
          "REPORTED = a named outlet · CLAIM = one side's word · "
          "OFFICIAL = an authority's own word · ONGOING = still developing.")

SOURCES = ("Sources: Reuters, KCNA, AP, BBC, AFP, UN, USGS, NWS, "
           "Washington Post, The Hindu, ESPNcricinfo, Berkshire Hathaway. "
           "Drawn scenes — no AI images.")

# ------------------------------------------------------------- scenes
def scene_train(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(38, 58, 94))
    d.rectangle([x, y + h - 14, x + w, y + h], fill=(24, 38, 64))
    for i in range(3):
        cx = x + 18 + i * (w // 3)
        d.rectangle([cx, y + 12, cx + w // 3 - 14, y + h - 18],
                    fill=(30, 84, 46), outline=GOLD)
        for wx in range(3):
            d.rectangle([cx + 8 + wx * 16, y + 18, cx + 18 + wx * 16,
                         y + 28], fill=(255, 226, 130))
    d.polygon([(x + w - 26, y + 6), (x + w - 6, y + 12),
               (x + w - 26, y + 14)], fill=RED)
    d.rectangle([x + w - 28, y + 6, x + w - 26, y + 30], fill=(200, 200, 200))
    for sx in range(x + 8, x + w - 8, 26):
        d.ellipse([sx, y + h - 12, sx + 10, y + h - 2], fill=(15, 15, 15))


def scene_ledger(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 222, 196))
    d.rectangle([x, y + h - 16, x + w, y + h], fill=(190, 170, 130))
    for i, (bx, bw) in enumerate([(14, 12), (52, 18), (104, 26), (176, 34)]):
        d.rectangle([x + bx, y + h - 16 - bw, x + bx + 22, y + h - 16],
                    fill=(30, 84, 46) if i % 2 == 0 else (212, 164, 65))
    d.line([(x + 8, y + 12), (x + w - 8, y + 26)], fill=RED, width=3)
    d.ellipse([x + w - 46, y + 8, x + w - 22, y + 32], fill=GOLD,
              outline=(150, 110, 30))
    d.text((x + w - 38, y + 12), "$", font=font(SANS_B, 14), fill=NAVY_DK)


def scene_quake(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(52, 84, 116))
    d.rectangle([x, y + h - 18, x + w, y + h], fill=(30, 56, 84))
    d.polygon([(x + 20, y + h - 18), (x + 90, y + 8), (x + 150, y + h - 18)],
              fill=(96, 96, 100))
    d.polygon([(x + 130, y + h - 18), (x + 210, y + 16), (x + 270, y + h - 18)],
              fill=(120, 120, 126))
    for i, wy in enumerate([h - 12, h - 8, h - 4]):
        d.arc([x + 10, y + wy - 8, x + w - 10, y + wy + 8], 180, 360,
              fill=(255, 255, 255), width=2)
    d.line([(x + 88, y + 10), (x + 96, y + 22), (x + 104, y + 12),
            (x + 112, y + 26)], fill=(255, 220, 80), width=3)


def scene_un(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 226, 232))
    d.rectangle([x + 30, y + 12, x + w - 30, y + h - 8], fill=(240, 240, 236),
                outline=(140, 140, 130))
    for r in range(5):
        for c in range(8):
            d.rectangle([x + 38 + c * 15, y + 18 + r * 7,
                         x + 48 + c * 15, y + 23 + r * 7],
                        fill=(90, 140, 170))
    d.rectangle([x + 8, y + h - 8, x + w - 8, y + h], fill=(120, 120, 110))
    d.ellipse([x + w - 26, y + 6, x + w - 12, y + 20], fill=(240, 240, 230),
              outline=(90, 140, 170))


def scene_boat(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(40, 90, 130))
    for wy in (h - 12, h - 6):
        d.arc([x + 6, y + wy - 7, x + w - 6, y + wy + 7], 180, 360,
              fill=(255, 255, 255), width=2)
    d.polygon([(x + 60, y + 8), (x + 120, y + 22), (x + 70, y + 26)],
              fill=(140, 60, 40))
    d.rectangle([x + 84, y + 14, x + 88, y + 30], fill=(90, 50, 30))
    d.ellipse([x + 130, y + 10, x + 142, y + 22], fill=(255, 220, 90))


def scene_kyiv(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 24, 52))
    for bx, bh in [(10, 18), (34, 26), (62, 14), (90, 24), (120, 18),
                   (148, 26)]:
        d.rectangle([x + bx, y + h - bh, x + bx + 20, y + h], fill=(40, 48, 80))
        for wy in range(y + h - bh + 3, y + h - 2, 6):
            d.rectangle([x + bx + 4, wy, x + bx + 8, wy + 3],
                        fill=(255, 220, 110))
    d.line([(x + 20, y + 6), (x + 60, y + 14), (x + 100, y + 5),
            (x + 150, y + 12)], fill=(255, 170, 60), width=2)
    d.ellipse([x + w - 30, y + 4, x + w - 16, y + 18], fill=(240, 240, 220))


def scene_film(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(28, 28, 34))
    d.ellipse([x + 60, y + 4, x + 130, y + h - 4], fill=(70, 70, 78),
              outline=(200, 200, 200))
    d.ellipse([x + 84, y + h // 2 - 10, x + 106, y + h // 2 + 10],
              fill=(28, 28, 34), outline=(200, 200, 200))
    for a in range(0, 360, 60):
        import math
        ax = x + 95 + 24 * math.cos(math.radians(a))
        ay = y + h // 2 + 24 * math.sin(math.radians(a))
        d.ellipse([ax - 4, ay - 4, ax + 4, ay + 4], fill=(200, 200, 200))
    d.rectangle([x + 140, y + 8, x + w - 10, y + 20], fill=(240, 240, 235))
    for cx in range(x + 144, x + w - 12, 12):
        d.rectangle([cx, y + 8, cx + 6, y + 20], fill=(28, 28, 34))


def scene_capitol(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 220, 200))
    d.rectangle([x + 20, y + h - 10, x + w - 20, y + h - 6],
                fill=(160, 150, 130))
    d.ellipse([x + w // 2 - 18, y + 4, x + w // 2 + 18, y + 26],
              fill=(250, 250, 245), outline=(150, 140, 120))
    d.rectangle([x + w // 2 - 2, y + 1, x + w // 2 + 2, y + 8],
                fill=(150, 140, 120))
    for cx in range(x + 34, x + w - 34, 18):
        d.rectangle([cx, y + 20, cx + 6, y + h - 10], fill=(250, 250, 245),
                    outline=(150, 140, 120))
    d.rectangle([x + 24, y + h - 14, x + w - 24, y + h - 10],
                fill=(250, 250, 245))


def scene_satellite(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(14, 20, 44))
    for sx, sy in [(20, 8), (60, 20), (150, 6), (30, 24), (170, 24)]:
        d.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2], fill=(255, 255, 255))
    d.polygon([(x + 78, y + 10), (x + 112, y + 10), (x + 106, y + 22),
               (x + 84, y + 22)], fill=(180, 190, 210))
    d.rectangle([x + 88, y + 14, x + 102, y + 18], fill=(120, 130, 150))
    d.line([(x + 78, y + 16), (x + 58, y + 10)], fill=(200, 200, 200), width=2)
    d.line([(x + 112, y + 16), (x + 132, y + 10)], fill=(200, 200, 200), width=2)
    d.arc([x + 120, y + 2, x + 150, y + 26], 300, 60, fill=(255, 220, 90),
          width=2)


def scene_parliament(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 214, 170))
    d.rectangle([x + 16, y + 14, x + w - 16, y + h - 6], fill=(250, 244, 228),
                outline=(170, 150, 110))
    for cx in range(x + 26, x + w - 26, 16):
        d.rectangle([cx, y + 18, cx + 7, y + h - 10], fill=(200, 180, 140))
    d.polygon([(x + w // 2 - 16, y + 2), (x + w // 2 + 16, y + 2),
               (x + w // 2, y + 12)], fill=(158, 28, 28))
    d.rectangle([x + w // 2 - 1, y + 2, x + w // 2 + 1, y + 14],
                fill=(120, 100, 70))


def scene_oil(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(244, 214, 140))
    d.polygon([(x + 70, y + 4), (x + 110, y + 4), (x + 130, y + h - 8),
               (x + 50, y + h - 8)], fill=(90, 70, 50))
    d.line([(x + 60, y + h - 8), (x + 120, y + 10)], fill=(60, 45, 30), width=2)
    d.line([(x + 120, y + h - 8), (x + 60, y + 10)], fill=(60, 45, 30), width=2)
    d.ellipse([x + 140, y + 8, x + 168, y + 30], fill=(255, 170, 40))
    d.rectangle([x + 8, y + h - 10, x + w - 8, y + h - 6], fill=(120, 90, 50))


def scene_storm(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(52, 66, 96))
    d.ellipse([x + 20, y + 6, x + 70, y + 22], fill=(120, 130, 150))
    d.ellipse([x + 50, y + 2, x + 110, y + 20], fill=(150, 160, 180))
    d.ellipse([x + 100, y + 8, x + 150, y + 24], fill=(110, 120, 145))
    d.polygon([(x + 90, y + 20), (x + 78, y + 30), (x + 92, y + 30),
               (x + 80, y + h - 4)], fill=(255, 220, 80))
    for rx in (30, 60, 130, 160):
        d.line([(x + rx, y + h - 10), (x + rx - 3, y + h - 3)],
               fill=(170, 200, 230), width=2)


def scene_cricket(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(96, 150, 80))
    d.rectangle([x + 60, y + 4, x + w - 60, y + h - 4], fill=(214, 190, 140))
    d.line([(x + w // 2, y + 6), (x + w // 2, y + h - 6)],
           fill=(255, 255, 255), width=2)
    d.rectangle([x + 20, y + 8, x + 26, y + 22], fill=(240, 240, 235))
    d.rectangle([x + w - 26, y + 8, x + w - 20, y + 22], fill=(240, 240, 235))
    d.ellipse([x + w // 2 - 4, y + h // 2 - 4, x + w // 2 + 4,
               y + h // 2 + 4], fill=(158, 28, 28))


SCENES = {
    "train": scene_train, "ledger": scene_ledger, "quake": scene_quake,
    "un": scene_un, "boat": scene_boat, "kyiv": scene_kyiv,
    "film": scene_film, "capitol": scene_capitol,
    "satellite": scene_satellite, "parliament": scene_parliament,
    "oil": scene_oil, "storm": scene_storm, "cricket": scene_cricket,
}

# Simplified continent outlines as (lon, lat) polygons, drawn by hand.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 80),
     (-75, 73), (-60, 62), (-55, 52), (-65, 45), (-75, 35), (-80, 25),
     (-85, 20), (-90, 15), (-95, 18), (-105, 22), (-115, 28), (-125, 40),
     (-125, 49), (-140, 60), (-155, 58), (-165, 60)],
    [(-80, 10), (-70, 12), (-60, 5), (-50, 0), (-40, -5), (-35, -10),
     (-40, -20), (-50, -30), (-60, -35), (-65, -40), (-70, -50),
     (-75, -55), (-75, -35), (-80, -20), (-80, -5)],
    [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (30, 31),
     (35, 28), (40, 15), (48, 11), (51, 12), (45, 0), (40, -10),
     (35, -20), (30, -30), (20, -35), (15, -30), (12, -18), (8, -5),
     (8, 4), (-8, 5), (-15, 10)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (40, 65),
     (50, 68), (60, 69), (70, 72), (90, 75), (110, 74), (130, 72),
     (150, 70), (170, 67), (180, 65), (178, 62), (162, 60), (156, 52),
     (142, 46), (135, 43), (128, 38), (122, 31), (115, 23), (108, 18),
     (105, 9), (100, 7), (97, 10), (93, 16), (89, 22), (86, 20),
     (80, 13), (77, 8), (73, 16), (68, 22), (62, 25), (57, 26),
     (52, 28), (48, 30), (44, 29), (40, 31), (36, 36), (30, 36),
     (26, 38), (22, 37), (18, 40), (12, 44), (8, 44), (3, 43),
     (-2, 37), (-6, 36)],
    [(-45, 60), (-30, 68), (-20, 70), (-30, 76), (-55, 76), (-60, 70)],
    [(113, -22), (120, -15), (130, -12), (142, -11), (150, -20),
     (153, -27), (150, -37), (140, -38), (130, -32), (120, -34),
     (113, -26)],
    [(166, -34), (172, -37), (176, -38), (174, -42), (168, -46), (166, -40)],
    [(95, 5), (98, 8), (100, 5), (102, 2), (104, -2), (106, -6),
     (110, -7), (114, -8), (112, -5), (106, 0), (100, 2), (97, 6)],
]

# ------------------------------------------------------------- layout
def badge(d, x, y, label, h=15, fsize=9):
    f = font(SANS_B, fsize)
    w = text_w(d, label, f) + 12
    pill(d, x, y, w, h, GREEN if label == "CONFIRMED" else (30, 90, 130))
    d.text((x + 6, y + 1), label, font=f, fill=(255, 255, 255))
    return w


def draw_leads(d, y0):
    card_w = (CW - 2 * 14) // 3          # 320
    card_h = 190
    for i, lead in enumerate(LEADS):
        x = M + i * (card_w + 14)
        d.rectangle([x, y0, x + card_w, y0 + card_h], fill=PAPER,
                    outline=LINE)
        SCENES[lead["scene"]](d, x + 1, y0 + 1, card_w - 2, 57)
        d.line([(x, y0 + 58), (x + card_w, y0 + 58)], fill=LINE)
        tx = x + 8
        tw = card_w - 16
        d.text((tx, y0 + 62), "%d · %s · %s" % (lead["n"], lead["tag"],
               lead["place"]), font=font(SANS_B, 11), fill=RED)
        hl = wrap(d, lead["headline"], font(SERIF_B, 19), tw)
        assert len(hl) <= 2, "lead %d headline overflows" % lead["n"]
        yy = y0 + 76
        for line in hl:
            d.text((tx, yy), line, font=font(SERIF_B, 19), fill=INK)
            yy += 23
        deck = wrap(d, lead["deck"], font(SANS, 11), tw)
        assert len(deck) <= 2, "lead %d deck overflows" % lead["n"]
        yy = y0 + 124
        for line in deck:
            d.text((tx, yy), line, font=font(SANS, 11), fill=INK)
            yy += 14
        d.text((tx, y0 + 160),
               "WHY IT MATTERS  " + lead["why"],
               font=font(SANS_B, 9), fill=RED)
        src = lead["source"]
        d.text((tx, y0 + 178), src, font=font(SANS, 9), fill=GREY)
        bw = text_w(d, lead["badge"], font(SANS_B, 9)) + 12
        badge(d, x + card_w - 8 - bw, y0 + 176, lead["badge"], h=13)
        assert text_w(d, src, font(SANS, 9)) + bw + 20 <= tw, \
            "lead %d source collides with badge" % lead["n"]
    return y0 + card_h


def draw_stats(d, y0):
    cell_w = CW // 6
    h = 46
    d.rectangle([M, y0, M + CW, y0 + h], fill=NAVY)
    for i, (num, label) in enumerate(STATS):
        x = M + i * cell_w
        if i:
            d.line([(x, y0 + 6), (x, y0 + h - 6)], fill=(90, 110, 160))
        draw_center(d, x + cell_w // 2, y0 + 3, num,
                    font(SANS_B, 24), GOLD)
        size = fit_size(d, label, SANS_B, 9, cell_w - 12, minimum=7)
        draw_center(d, x + cell_w // 2, y0 + 30, label,
                    font(SANS_B, size), (255, 255, 255))
    return y0 + h


def draw_briefs(d, y0):
    cols, rows = 5, 2
    gap = 10
    card_w = (CW - gap * (cols - 1)) // cols   # 190
    card_h = 112
    row_gap = 8
    for r in range(rows):
        for c in range(cols):
            b = BRIEFS[r * cols + c]
            x = M + c * (card_w + gap)
            y = y0 + r * (card_h + row_gap)
            d.rectangle([x, y, x + card_w, y + card_h], fill=PAPER,
                        outline=LINE)
            SCENES[b["scene"]](d, x + 1, y + 1, card_w - 2, 31)
            d.line([(x, y + 32), (x + card_w, y + 32)], fill=LINE)
            tx, tw = x + 6, card_w - 12
            d.text((tx, y + 36), "%d · %s · %s" % (b["n"], b["tag"],
                   b["place"]), font=font(SANS_B, 8), fill=RED)
            hl = wrap(d, b["headline"], font(SANS_B, 12), tw)
            assert len(hl) <= 2, "brief %d headline overflows" % b["n"]
            yy = y + 48
            for line in hl:
                d.text((tx, yy), line, font=font(SANS_B, 12), fill=INK)
                yy += 15
            dk = wrap(d, b["deck"], font(SANS, 9), tw)
            assert len(dk) <= 2, "brief %d deck overflows" % b["n"]
            yy = y + 79
            for line in dk:
                d.text((tx, yy), line, font=font(SANS, 9), fill=INK)
                yy += 11
            d.text((tx, y + 102), b["source"], font=font(SANS, 8), fill=GREY)
            bw = text_w(d, b["badge"], font(SANS_B, 8)) + 12
            assert 6 + text_w(d, b["source"], font(SANS, 8)) + 6 + bw \
                <= card_w - 6, "brief %d source collides with badge" % b["n"]
            badge(d, x + card_w - 6 - bw, y + 98, b["badge"], h=13, fsize=8)
    return y0 + rows * card_h + (rows - 1) * row_gap


def lonlat_to_xy(lon, lat, x0, y0, w, h):
    px = x0 + (lon + 180.0) / 360.0 * w
    py = y0 + (85.0 - lat) / 145.0 * h
    return px, py


def draw_map(d, x0, y0, w, h):
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=SEA, outline=LINE)
    for poly in CONTINENTS:
        pts = [lonlat_to_xy(lon, lat, x0 + 4, y0 + 4, w - 8, h - 8)
               for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_EDGE)
    pts = {}
    for n, (lon, lat) in PINS.items():
        px, py = lonlat_to_xy(lon, lat, x0 + 4, y0 + 4, w - 8, h - 8)
        pts[n] = (px, py)
    items = sorted(pts.items())
    min_d = 1e9
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            dx = items[i][1][0] - items[j][1][0]
            dy = items[i][1][1] - items[j][1][1]
            min_d = min(min_d, (dx * dx + dy * dy) ** 0.5)
    assert min_d >= 20, "pins too close: %.1f px" % min_d
    for n, (px, py) in items:
        d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=RED,
                  outline=(255, 255, 255), width=2)
        f = font(SANS_B, 10)
        tw = text_w(d, str(n), f)
        d.text((px - tw / 2, py - 7), str(n), font=f, fill=(255, 255, 255))
    return min_d


def draw_date_check(d, x0, y0, w, h):
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=PAPER, outline=LINE)
    tx = x0 + 10
    tw = w - 20
    y = y0 + 10
    f_body = font(SANS, 12)
    for lead_in, rest in DATE_CHECK:
        para = lead_in + rest
        lines = wrap(d, para, f_body, tw)
        for li, line in enumerate(lines):
            if li == 0:
                lw = text_w(d, lead_in, font(SANS_B, 12))
                d.text((tx, y), lead_in, font=font(SANS_B, 12), fill=RED)
                d.text((tx + lw, y), line[len(lead_in):], font=f_body,
                       fill=INK)
            else:
                d.text((tx, y), line, font=f_body, fill=INK)
            y += 16
        y += 8
    y += 2
    d.line([(tx, y), (x0 + w - 10, y)], fill=LINE)
    y += 8
    for line in wrap(d, LEGEND, font(SANS, 10), tw):
        d.text((tx, y), line, font=font(SANS, 10), fill=INK)
        y += 14
    return y


def build():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)

    # Top strip.
    d.rectangle([0, 0, W, 24], fill=NAVY)
    d.text((M, 4), "THE WORLD IN ONE DAY", font=font(SANS_B, 13), fill=GOLD)
    right = "13 STORIES · 7 REGIONS · 13 DRAWN SCENES"
    f_r = font(SANS_B, 11)
    d.text((W - M - text_w(d, right, f_r), 5), right, font=f_r,
           fill=(255, 255, 255))

    # Masthead + standfirst.
    draw_center(d, W // 2, 28, "THURSDAY 3 DECEMBER 2026",
                font(SERIF_B, 54), INK)
    draw_center(d, W // 2, 92,
                "Kim in Beijing  ·  Buffett dies at 96  ·  Alaska quake M7.5",
                font(SANS_B, 15), RED)
    d.line([(M, 114), (M + CW, 114)], fill=INK, width=2)

    # Region chips.
    x = M
    y = 120
    for label, colour in REGIONS:
        f = font(SANS_B, 10)
        w = text_w(d, label, f) + 16
        pill(d, x, y, w, 20, colour)
        d.text((x + 8, y + 4), label, font=f, fill=(255, 255, 255))
        x += w + 8
    assert x - 8 <= M + CW, "region chips overflow"

    # Leads, stats, briefs.
    y = draw_leads(d, 146)
    y = draw_stats(d, y + 6)
    d.text((M, y + 8), "THE DAY IN TEN", font=font(SERIF_B, 16), fill=INK)
    r10 = "STORIES 4–13"
    d.text((M + CW - text_w(d, r10, font(SANS_B, 10)), y + 11), r10,
           font=font(SANS_B, 10), fill=RED)
    y = draw_briefs(d, y + 32)

    # Map + DATE CHECK band.
    y += 8
    d.text((M, y), "WHERE IT HAPPENED — PINS ARE STORIES 1–13",
           font=font(SANS_B, 11), fill=INK)
    draw_center(d, M + 496 + (CW - 496) // 2, y - 3, "DATE CHECK",
                font(SERIF_B, 15), RED)
    y += 18
    band_h = 292
    min_pin = draw_map(d, M, y, 488, band_h)
    end_y = draw_date_check(d, M + 496, y, CW - 496, band_h)
    y += band_h

    # Sources footer + bottom strip.
    d.text((M, y + 6), SOURCES, font=font(SANS, 9), fill=GREY)
    d.rectangle([0, 992, W, H], fill=NAVY)
    draw_center(d, W // 2, 1001,
                "THE WORLD IN ONE DAY  ·  THURSDAY 3 DECEMBER 2026  ·  ONE PAGE",
                font(SANS_B, 12), GOLD)

    img.save(OUT, format="PNG")
    report = {
        "stories": len(LEADS) + len(BRIEFS),
        "regions": len(REGIONS),
        "pictured": len(LEADS) + len(BRIEFS),
        "min_pin_distance_px": round(min_pin, 1),
        "content_end_y": y,
        "date_check_end_y": round(end_y, 1),
        "size": (W, H),
        "bytes": os.path.getsize(OUT),
        "md5": hashlib.md5(open(OUT, "rb").read()).hexdigest(),
    }
    return report


if __name__ == "__main__":
    rep = build()
    if "--report" in sys.argv:
        print(json.dumps(rep, indent=2))
    else:
        print("wrote %s (%d bytes, md5 %s)"
              % (OUT, rep["bytes"], rep["md5"]))
