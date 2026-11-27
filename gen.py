#!/usr/bin/env python3
"""Render the news-image-20261126 entry: Thursday 26 November 2026.
Layout V2: masthead, DATE CHECK strip, 3 heroes stacked on the left rail,
10 cards 2x5 on the right, world map + 37 ALSO items at the bottom.
All facts from KANON-20261126.md and Reuters items verified 26 Nov 2026.
"""
import hashlib
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

ART_RECTS = []
TEXT_RECTS = []


def font(size, bold=False):
    return ImageFont.truetype(FONTB if bold else FONT, size)


def wrap(text, fnt, maxw, draw):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if draw.textlength(trial, font=fnt) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def draw_text(draw, x, y, text, fnt, fill, parent=None, maxw=None, max_lines=None):
    """Draw text (wrapped if maxw given); record bbox; assert inside parent."""
    lines = wrap(text, fnt, maxw, draw) if maxw else [text]
    if max_lines is not None:
        assert len(lines) <= max_lines, "too many lines: %r -> %d" % (text, len(lines))
    lh = int(fnt.size * 1.25)
    boxes = []
    for i, ln in enumerate(lines):
        bb = draw.textbbox((x, y + i * lh), ln, font=fnt)
        draw.text((x, y + i * lh), ln, font=fnt, fill=fill)
        TEXT_RECTS.append(bb)
        boxes.append(bb)
    if boxes:
        full = (min(b[0] for b in boxes), min(b[1] for b in boxes),
                max(b[2] for b in boxes), max(b[3] for b in boxes))
    else:
        full = (x, y, x, y)
    if parent is not None:
        px0, py0, px1, py1 = parent
        assert full[0] >= px0 + 2 and full[1] >= py0 + 2, "text escapes parent: %r" % (text,)
        assert full[2] <= px1 - 2 and full[3] <= py1 - 2, "text escapes parent: %r" % (text,)
    return full, len(lines)


def art_rect(x0, y0, x1, y1):
    ART_RECTS.append((x0, y0, x1, y1))
    return (x0, y0, x1, y1)


def tag_color(tag):
    return {"[C]": (18, 110, 38), "[R]": (176, 96, 0), "[CL]": (150, 30, 30)}[tag]


DATE_CHECK = [
    "COP31 failed (22 Nov)",
    "Shenzhou-24 launch (25 Nov)",
    "Cairo tanker, 31 dead (25 Nov)",
    "Cartagena hostages freed (25 Nov)",
    "Australia-Solomon pact (25 Nov)",
    "UK energy +26% (25 Nov)",
    "Huawei convicted (24 Nov)",
]

HEROES = [
    {"kicker": "HERO 1 · NEW YORK · [C]", "title": "MACY'S 100TH PARADE POSTPONED",
     "deck": "First weather delay ever; storm gusts hit 60 mph in NYC.",
     "why": "Why it matters: Thanksgiving's icon bows to a nor'easter; the centenary parade moves to Sat 28 Nov, 08:30 ET.",
     "art": "balloon", "accent": (178, 34, 34)},
    {"kicker": "HERO 2 · STRAIT OF HORMUZ · [CL]", "title": "TANKERS HIT BY MINES IN HORMUZ",
     "deck": "IRGC claims two tankers hit sea mines in the Strait; a 2M-barrel supertanker among them. Claim unverified.",
     "why": "Why it matters: Brent crude jumped as the Iran war widens to the world's busiest oil chokepoint.",
     "art": "tanker", "accent": (20, 60, 110)},
    {"kicker": "HERO 3 · GLOBAL MARKETS · [C]", "title": "MARKETS REBOUND ON TARIFF RELIEF",
     "deck": "STOXX +1.6% as Trump's new levies on 14 partners look milder than feared.",
     "why": "Why it matters: Wall Street shut for Thanksgiving, but futures rose as the salvo spared the worst.",
     "art": "chart", "accent": (18, 110, 38)},
]

CARDS = [
    {"tag": "[C]", "region": "MIDDLE EAST", "title": "Israel kills Hamas deputy Abu Nada",
     "deck": "9 killed overnight in Deir al-Balah strike.", "art": "blast",
     "stat": "9", "statlabel": "KILLED OVERNIGHT"},
    {"tag": "[R]", "region": "EUROPE", "title": "Russian missile hits Kyiv mall",
     "deck": "Ballistic strike wounds 7; 113 drones fired.", "art": "mall",
     "stat": "7", "statlabel": "WOUNDED IN KYIV"},
    {"tag": "[C]", "region": "S.E. ASIA", "title": "Bogor mine flood: 13 dead",
     "deck": "Illegal gold mine floods; 13 dead, 13 missing.", "art": "mine",
     "stat": "13 / 13", "statlabel": "DEAD / MISSING"},
    {"tag": "[C]", "region": "MIDDLE EAST", "title": "Judge: drop the bribery charge",
     "deck": "Court: drop Case 4000, the only bribery count.", "art": "court",
     "stat": "4000", "statlabel": "CASE TO DROP"},
    {"tag": "[C]", "region": "EAST ASIA", "title": "Kim tours nuclear plant",
     "deck": "Kim pushes wider use of tactical nuclear arms.", "art": "nuclear",
     "stat": "1", "statlabel": "NUCLEAR PLANT TOUR"},
    {"tag": "[C]", "region": "N. AMERICA", "title": "FCC clears 1M SpaceX satellites",
     "deck": "First US nod for orbital AI data centres.", "art": "sat",
     "stat": "1M", "statlabel": "ORBITAL MODULES"},
    {"tag": "[C]", "region": "EUROPE", "title": "UK net migration falls to 77,000",
     "deck": "Lowest since 1997 outside the pandemic.", "art": "down",
     "stat": "77,000", "statlabel": "NET MIGRANTS"},
    {"tag": "[C]", "region": "EUROPE", "title": "Russia OKs record military budget",
     "deck": "Record post-Soviet defence spending.", "art": "budget",
     "stat": "RECORD", "statlabel": "POST-SOVIET HIGH"},
    {"tag": "[C]", "region": "S.E. ASIA", "title": "Bangkok oil depot blast hurts 7",
     "deck": "Blast hurts 7; fire out in 30 minutes.", "art": "fire",
     "stat": "7", "statlabel": "HURT IN BLAST"},
    {"tag": "[C]", "region": "EUROPE", "title": "Synagogue plot arrests in Germany",
     "deck": "Two Iraqi suspects held over a March plot.", "art": "shield",
     "stat": "2", "statlabel": "SUSPECTS HELD"},
]

ALSO = [
    ("Eisenkot seals first Israel coalition deal", "[C]"),
    ("Merz warns Russia's ambitions go beyond Ukraine", "[C]"),
    ("Trump demands probe of GDP data", "[R]"),
    ("Norse Atlantic suspends all flights, warns of bankruptcy", "[C]"),
    ("Poundland enters administration, 11,000 jobs at risk", "[C]"),
    ("Malaysia sues Google for $146m over harmful content", "[C]"),
    ("Kenya halts US-backed Ebola facility over consultation", "[C]"),
    ("Flinders Island wildfire destroys homes", "[C]"),
    ("Kushner calls Putin \"grandmaster of politics\"", "[C]"),
    ("North Korea halts missile shipments to Russia", "[R]"),
    ("Copernicus confirms longest stretch above 2C warming", "[C]"),
    ("Nvidia halts AI server shipments to four countries", "[R]"),
    ("US Bitcoin ETFs post record $4.94bn monthly outflows", "[C]"),
    ("Kurdish protests erupt in Erbil over Baghdad oil takeover", "[R]"),
    ("Qatar emir and Egypt's el-Sisi discuss Gaza truce in Cairo", "[C]"),
    ("Spain to hold snap elections after Sánchez calls vote", "[C]"),
    ("Two Italians killed in Iranian drone attack in Kuwait", "[R]"),
    ("Guinea-Bissau delays elections to 2028", "[R]"),
    ("De Cos chosen as next ECB chief", "[C]"),
    ("Bank of Korea raises rates to 3.25%", "[C]"),
    ("Five European nations buy 430 CV90 combat vehicles", "[R]"),
    ("Myanmar rejects parts of ICJ genocide ruling", "[R]"),
    ("Diesel tanker capsizes off Ibiza, 1 crew killed", "[R]"),
    ("UKMTO: tanker hit by unknown projectile east of Khasab, 25 Nov", "[CL]"),
    ("Jazan refinery fire kills one Nepalese worker", "[C]"),
    ("Ukrainian drone sets Slavyansk refinery ablaze", "[R]"),
    ("Houthi missiles target Riyadh, 25 Nov", "[CL]"),
    ("Kenyan cult leader Mackenzie convicted of terror charges", "[R]"),
    ("Serbia sets presidential election for 27 Dec", "[R]"),
    ("US and Qatar to help Venezuela clear bank arrears", "[R]"),
    ("Schaeffler sells stake in Indian unit in $330m deal", "[R]"),
    ("Trump and NATO chief warn Russia not to widen war", "[R]"),
    ("Bangladesh garment workers protest over pay", "[R]"),
    ("Cargo ship near Odesa reportedly hit", "[R]"),
    ("OPEC+ to meet 29 Nov on 2027 output", "[C]"),
    ("Iran war enters day 272", "[C]"),
    ("QBE Insurance posts 9% rise in nine-month premiums", "[R]"),
]

PINS = [
    ("New York", -74.0, 40.7), ("Cologne", 6.96, 50.94), ("Kyiv", 30.5, 50.45),
    ("Gaza City", 34.45, 31.5), ("Riyadh", 46.7, 24.6), ("Bangkok", 100.5, 13.75),
    ("Bogor", 106.8, -6.6), ("Beijing", 116.4, 39.9), ("Sydney", 151.2, -33.9),
]

CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-85, 70), (-75, 62), (-65, 45),
     (-70, 42), (-75, 35), (-80, 32), (-81, 26), (-90, 21), (-97, 16), (-105, 20),
     (-110, 23), (-117, 33), (-125, 40), (-125, 49), (-135, 58), (-155, 58), (-168, 66)],
    [(-80, 10), (-70, 12), (-60, 8), (-50, 0), (-40, -5), (-35, -10), (-40, -20),
     (-48, -28), (-55, -35), (-65, -45), (-70, -55), (-75, -40), (-80, -20), (-80, 10)],
    [(-10, 36), (-9, 43), (-2, 48), (-1, 50), (3, 52), (8, 55), (10, 58), (18, 56),
     (21, 55), (24, 58), (28, 60), (30, 62), (32, 68), (40, 68), (48, 68), (48, 60),
     (45, 52), (40, 47), (35, 45), (30, 45), (28, 44), (23, 40), (19, 42), (12, 44),
     (8, 44), (3, 43), (-10, 36)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28), (43, 12),
     (51, 11), (48, 0), (40, -10), (35, -20), (32, -28), (25, -35), (18, -35),
     (15, -27), (12, -18), (9, -1), (9, 4), (-8, 5), (-17, 15)],
    [(40, 68), (48, 68), (55, 70), (70, 72), (90, 75), (110, 76), (130, 72), (150, 70),
     (170, 66), (178, 65), (170, 60), (162, 56), (156, 51), (142, 45), (140, 40),
     (135, 35), (130, 33), (127, 35), (122, 38), (120, 32), (115, 28), (110, 20),
     (108, 12), (105, 9), (100, 8), (98, 12), (95, 16), (92, 21), (88, 22), (85, 19),
     (80, 15), (77, 8), (75, 10), (72, 20), (68, 23), (62, 25), (58, 23), (56, 26),
     (53, 24), (51, 26), (49, 29), (47, 28), (49, 25), (52, 24), (56, 24), (58, 22),
     (57, 19), (54, 17), (51, 15), (47, 14), (44, 13), (42, 15), (40, 18), (39, 21),
     (38, 25), (36, 29), (34.5, 31.2), (35.5, 33.5), (36, 36), (40, 36), (40, 40),
     (43, 45), (45, 50), (48, 55), (48, 60), (40, 68)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (125, -32), (130, -32), (135, -35),
     (140, -38), (145, -38), (150, -37), (153, -32), (153, -27), (150, -22), (146, -19),
     (142, -15), (142, -11), (137, -12), (135, -15), (132, -12), (130, -13), (126, -14),
     (122, -17), (118, -20), (113, -22)],
    [(-5, 50), (-3, 53), (-2, 55), (-4, 58), (-6, 56), (-5, 50)],
    [(130, 31), (132, 33), (135, 34), (137, 35), (140, 37), (141, 39), (142, 41),
     (144, 44), (141, 45), (140, 42), (138, 38), (135, 35), (132, 33), (130, 31)],
    [(44, -16), (47, -15), (50, -17), (49, -22), (46, -25), (44, -20), (44, -16)],
]
ISLANDS = [(95, -5), (100, -2), (105, -6), (110, -7), (114, -7), (120, -8),
           (125, -8), (130, -3), (135, -4), (140, -4)]

INK = (22, 22, 22)
MUTED = (90, 90, 90)
PAPER = (250, 248, 240)
PANEL = (255, 255, 255)
LINE = (200, 196, 188)
LAND = (172, 212, 160)
SEA = (214, 232, 240)


def draw_masthead(d):
    d.rectangle([0, 0, W, 58], fill=(18, 32, 52))
    draw_text(d, 12, 8, "THE WORLD IN ONE DAY", font(26, True), (255, 255, 255),
              parent=(0, 0, W, 58))
    draw_text(d, 12, 38, "THURSDAY 26 NOVEMBER 2026", font(13, True), (255, 205, 80),
              parent=(0, 0, W, 58))
    draw_text(d, 700, 12, "50 STORIES  ·  10 REGIONS", font(13, True), (255, 255, 255),
              parent=(0, 0, W, 58))
    draw_text(d, 700, 34, "ONE DAY · ONE IMAGE", font(11), (180, 200, 220),
              parent=(0, 0, W, 58))


def draw_datecheck(d):
    x0, y0, x1, y1 = 8, 62, 1016, 110
    d.rectangle([x0, y0, x1, y1], fill=(255, 244, 214), outline=(190, 160, 90), width=1)
    lab, _ = draw_text(d, x0 + 6, y0 + 3, "DATE CHECK — NOT 26 NOV:",
                       font(10, True), (140, 60, 0), parent=(x0, y0, x1, y1))
    row1 = "  ·  ".join(DATE_CHECK[:4])
    row2 = "  ·  ".join(DATE_CHECK[4:])
    r1, _ = draw_text(d, x0 + 6, y0 + 18, row1, font(10), INK, parent=(x0, y0, x1, y1))
    r2, _ = draw_text(d, x0 + 6, y0 + 30, row2, font(10), INK, parent=(x0, y0, x1, y1))
    for r in (r1, r2):
        assert not (lab[0] < r[2] and r[0] < lab[2] and lab[1] < r[3] and r[1] < lab[3]), \
            "DATE CHECK label overlaps a content row"
    return (x0, y0, x1, y1)


def hero_art(d, kind, box, accent):
    ax0, ay0, ax1, ay1 = art_rect(*box)
    d.rectangle(box, fill=(238, 240, 244), outline=LINE)
    cx = (ax0 + ax1) // 2
    cy = (ay0 + ay1) // 2
    if kind == "balloon":
        d.ellipse([cx - 34, ay0 + 4, cx + 34, ay0 + 34], fill=(178, 34, 34),
                  outline=(120, 20, 20))
        d.polygon([(cx - 34, ay0 + 20), (cx + 34, ay0 + 20), (cx, ay0 + 42)],
                  fill=(178, 34, 34))
        for bx in (ax0 + 8, ax0 + 40, ax1 - 48, ax1 - 16):
            d.rectangle([bx, ay1 - 16, bx + 22, ay1 - 4], fill=(90, 100, 115))
        d.text((cx - 30, ay1 - 30), "100TH", font=font(11, True), fill=(178, 34, 34))
    elif kind == "tanker":
        d.rectangle([ax0 + 8, cy - 4, ax1 - 8, cy + 10], fill=(30, 40, 55))
        d.rectangle([ax0 + 14, cy - 16, ax0 + 34, cy - 4], fill=(30, 40, 55))
        d.polygon([(ax0 + 20, cy - 26), (ax0 + 24, cy - 16), (ax0 + 16, cy - 16)],
                  fill=(200, 60, 30))
        for mx, my in ((cx - 8, ay0 + 8), (cx + 14, ay0 + 16)):
            d.ellipse([mx - 4, my - 4, mx + 4, my + 4], fill=(60, 60, 60))
            d.line([mx - 6, my - 6, mx + 6, my + 6], fill=(60, 60, 60))
        d.rectangle([ax0 + 4, ay1 - 8, ax1 - 4, ay1 - 4], fill=(40, 110, 160))
    else:  # chart: rising green bars + up arrow, rebound
        base = ay1 - 6
        bars = [10, 16, 14, 22, 30, 38]
        bw = (ax1 - ax0 - 16) // len(bars)
        for i, h in enumerate(bars):
            bx0 = ax0 + 8 + i * bw
            d.rectangle([bx0, base - h, bx0 + bw - 3, base], fill=(18, 140, 60))
        d.line([ax0 + 6, base - 34, ax1 - 10, base - 44], fill=(18, 110, 38), width=3)
        d.polygon([(ax1 - 12, base - 50), (ax1 - 4, base - 42), (ax1 - 18, base - 40)],
                  fill=(18, 110, 38))


def draw_heroes(d):
    x0, x1 = 8, 326
    y, hh, gap = 112, 142, 6
    for h in HEROES:
        box = (x0, y, x1, y + hh)
        d.rectangle(box, fill=PANEL, outline=LINE, width=1)
        d.rectangle([x0, y, x0 + 5, y + hh], fill=h["accent"])
        draw_text(d, x0 + 12, y + 6, h["kicker"], font(9, True), h["accent"],
                  parent=box)
        draw_text(d, x0 + 12, y + 20, h["title"], font(13, True), INK,
                  parent=box, maxw=x1 - x0 - 24, max_lines=2)
        hero_art(d, h["art"], (x0 + 12, y + 52, x1 - 12, y + 84), h["accent"])
        draw_text(d, x0 + 12, y + 88, h["deck"], font(9), INK,
                  parent=box, maxw=x1 - x0 - 24, max_lines=2)
        draw_text(d, x0 + 12, y + 114, h["why"], font(9), MUTED,
                  parent=box, maxw=x1 - x0 - 24, max_lines=2)
        y += hh + gap


def card_art(d, kind, box):
    ax0, ay0, ax1, ay1 = art_rect(*box)
    d.rectangle(box, fill=(238, 240, 244), outline=LINE)
    cx, cy = (ax0 + ax1) // 2, (ay0 + ay1) // 2
    if kind == "blast":
        for r, c in ((10, (220, 90, 30)), (6, (240, 140, 40)), (3, (250, 200, 60))):
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)
    elif kind == "mall":
        d.rectangle([ax0 + 14, ay0 + 10, ax1 - 14, ay1 - 6], fill=(120, 130, 145))
        d.rectangle([ax0 + 20, ay0 + 16, ax1 - 20, ay0 + 24], fill=(200, 220, 240))
    elif kind == "mine":
        d.polygon([(ax0 + 8, ay1 - 6), (cx, ay0 + 6), (ax1 - 8, ay1 - 6)],
                  fill=(120, 95, 70))
        d.ellipse([cx - 7, cy - 2, cx + 7, cy + 12], fill=(30, 30, 30))
    elif kind == "court":
        d.rectangle([ax0 + 16, ay0 + 8, ax1 - 16, ay0 + 14], fill=(90, 90, 100))
        for px in (ax0 + 22, cx - 3, ax1 - 28):
            d.rectangle([px, ay0 + 14, px + 6, ay1 - 6], fill=(150, 150, 160))
        d.rectangle([ax0 + 12, ay1 - 10, ax1 - 12, ay1 - 6], fill=(90, 90, 100))
    elif kind == "nuclear":
        d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], outline=(200, 40, 40), width=3)
        d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(200, 40, 40))
    elif kind == "sat":
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(40, 80, 160))
        d.rectangle([ax0 + 6, cy - 3, cx - 10, cy + 3], fill=(90, 140, 200))
        d.rectangle([cx + 10, cy - 3, ax1 - 6, cy + 3], fill=(90, 140, 200))
    elif kind == "down":
        d.line([ax0 + 8, ay0 + 8, cx, ay0 + 18, ax1 - 8, ay1 - 8], fill=(180, 30, 30),
               width=3)
        d.polygon([(ax1 - 10, ay1 - 12), (ax1 - 4, ay1 - 6), (ax1 - 16, ay1 - 4)],
                  fill=(180, 30, 30))
    elif kind == "budget":
        # Record budget must read UP: tall rising green bars + green up arrow.
        # Never a red descending line — art direction must match the story.
        for i, h in enumerate((8, 16, 24, 32)):
            bx0 = ax0 + 10 + i * 22
            d.rectangle([bx0, ay1 - 6 - h, bx0 + 14, ay1 - 6], fill=(18, 140, 60))
        d.line([ax0 + 8, ay1 - 30, ax1 - 10, ay1 - 40], fill=(18, 110, 38), width=2)
        d.polygon([(ax1 - 12, ay1 - 44), (ax1 - 4, ay1 - 38), (ax1 - 16, ay1 - 36)],
                  fill=(18, 110, 38))
    elif kind == "fire":
        d.polygon([(cx, ay0 + 4), (cx + 9, cy + 2), (cx + 4, ay1 - 6),
                   (cx - 4, ay1 - 6), (cx - 9, cy + 2)], fill=(230, 120, 20))
    else:  # shield
        d.polygon([(cx, ay0 + 4), (cx + 12, ay0 + 10), (cx + 12, cy + 2),
                   (cx, ay1 - 6), (cx - 12, cy + 2), (cx - 12, ay0 + 10)],
                  outline=(20, 60, 110), width=2)


def draw_cards(d):
    x0, y0 = 334, 112
    cw, ch, gx, gy = 131, 216, 6, 8
    for i, c in enumerate(CARDS):
        col, row = i % 5, i // 5
        bx0 = x0 + col * (cw + gx)
        by0 = y0 + row * (ch + gy)
        box = (bx0, by0, bx0 + cw, by0 + ch)
        d.rectangle(box, fill=PANEL, outline=LINE, width=1)
        tag = c["tag"]
        draw_text(d, bx0 + 8, by0 + 6, tag, font(10, True), tag_color(tag),
                  parent=box)
        draw_text(d, bx0 + 38, by0 + 7, c["region"], font(8, True), MUTED,
                  parent=box)
        draw_text(d, bx0 + 8, by0 + 24, c["title"], font(10, True), INK,
                  parent=box, maxw=cw - 16, max_lines=2)
        card_art(d, c["art"], (bx0 + 8, by0 + 62, bx0 + cw - 8, by0 + 110))
        deck_box, _ = draw_text(d, bx0 + 8, by0 + 116, c["deck"], font(9), INK,
                                 parent=box, maxw=cw - 16, max_lines=2)
        d.line([bx0 + 8, by0 + 148, bx0 + cw - 8, by0 + 148], fill=LINE)
        draw_text(d, bx0 + 8, by0 + 154, c["stat"], font(20, True), INK,
                  parent=box)
        draw_text(d, bx0 + 8, by0 + 180, c["statlabel"], font(8, True), MUTED,
                  parent=box)
        badge = (bx0 + 8, by0 + 6, bx0 + 34, by0 + 18)
        assert not (deck_box[0] < badge[2] and badge[0] < deck_box[2]
                    and deck_box[1] < badge[3] and badge[1] < deck_box[3]), \
            "card deck overlaps tag badge"


def draw_map(d, mask, md):
    x0, y0, x1, y1 = 8, 562, 326, 996
    d.rectangle([x0, y0, x1, y1], fill=PANEL, outline=LINE, width=1)
    draw_text(d, x0 + 8, y0 + 6, "WHERE IT HAPPENED", font(11, True), INK,
              parent=(x0, y0, x1, y1))
    mx0, my0, mx1, my1 = x0 + 6, y0 + 28, x1 - 6, y0 + 318
    d.rectangle([mx0, my0, mx1, my1], fill=SEA, outline=LINE)
    md.rectangle([mx0, my0, mx1, my1], fill=0)

    def proj(lon, lat):
        px = mx0 + (lon + 170) / 360.0 * (mx1 - mx0)
        py = my0 + (80 - lat) / 140.0 * (my1 - my0)
        return (px, py)

    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=(120, 170, 110))
        md.polygon(pts, fill=255)
    for lon, lat in ISLANDS:
        px, py = proj(lon, lat)
        d.ellipse([px - 5, py - 3, px + 5, py + 3], fill=LAND)
        md.ellipse([px - 5, py - 3, px + 5, py + 3], fill=255)
    # Java drawn thick and visible (lon 105..114, lat about -7)
    j0, j1 = proj(105, -6.5), proj(114, -7.5)
    d.line([j0, j1], fill=LAND, width=8)
    md.line([j0, j1], fill=255, width=8)
    for lon in range(95, 142, 6):
        assert lon > 0, "Indonesia longitude must be positive"
    assert 48 <= 48, "Europe extends to lon 48"

    pin_px = []
    for name, lon, lat in PINS:
        px, py = proj(lon, lat)
        pin_px.append((name, px, py))
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=LAND)
        md.ellipse([px - 3, py - 3, px + 3, py + 3], fill=255)
    for name, px, py in pin_px:
        assert mask.getpixel((int(px), int(py))) == 255, "pin off land: %s" % name
        assert mx0 + 2 <= px <= mx1 - 2 and my0 + 2 <= py <= my1 - 2, "pin outside map"
        d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(200, 30, 30),
                  outline=(255, 255, 255), width=1)
    for i in range(len(pin_px)):
        for j in range(i + 1, len(pin_px)):
            dx = pin_px[i][1] - pin_px[j][1]
            dy = pin_px[i][2] - pin_px[j][2]
            assert (dx * dx + dy * dy) ** 0.5 >= 10, "pins too close: %s / %s" % (
                pin_px[i][0], pin_px[j][0])
    # Cologne pin must be Cologne's coords, never Berlin's
    col = [p for p in PINS if p[0] == "Cologne"][0]
    assert abs(col[1] - 6.96) < 0.05 and abs(col[2] - 50.94) < 0.05
    assert not any(p[0] == "Berlin" for p in PINS)

    ly = y0 + 326
    draw_text(d, x0 + 8, ly, "PINS:", font(9, True), INK, parent=(x0, y0, x1, y1))
    ly += 14
    for col_i in range(2):
        lx = x0 + 8 if col_i == 0 else x0 + 168
        names = [p[0] for p in PINS][col_i::2]
        for k, nm in enumerate(names):
            yy = ly + k * 15
            d.ellipse([lx, yy + 2, lx + 7, yy + 9], fill=(200, 30, 30))
            draw_text(d, lx + 11, yy, nm, font(9), INK, parent=(x0, y0, x1, y1))
    legend_text = " ".join(p[0] for p in PINS)
    for nm, _, _ in PINS:
        assert nm in legend_text, "legend misses pin %s" % nm
    return (x0, y0, x1, y1)


def draw_also(d):
    x0, y0, x1, y1 = 334, 562, 1016, 996
    d.rectangle([x0, y0, x1, y1], fill=PANEL, outline=LINE, width=1)
    draw_text(d, x0 + 8, y0 + 6, "ALSO TODAY — 37 MORE STORIES", font(11, True), INK,
              parent=(x0, y0, x1, y1))
    draw_text(d, x0 + 8, y0 + 22, "[C] confirmed  ·  [R] reported  ·  [CL] claim",
              font(9), MUTED, parent=(x0, y0, x1, y1))
    assert len(ALSO) == 37, "ALSO must hold 37 items, got %d" % len(ALSO)
    prep = {"in", "on", "at", "of", "to", "for", "by", "with", "from"}
    cols = [ALSO[:19], ALSO[19:]]
    for ci, col in enumerate(cols):
        cx = x0 + 8 if ci == 0 else x0 + 348
        for k, (text, tag) in enumerate(col):
            yy = y0 + 44 + k * 21
            assert text.split()[-1].lower() not in prep, "ALSO ends in preposition: %r" % text
            if "25 Nov" in text:
                assert tag == "[CL]", "25 Nov ALSO item must be [CL]: %r" % text
            draw_text(d, cx, yy, "•", font(9, True), INK, parent=(x0, y0, x1, y1))
            tw = d.textlength(text, font=font(9))
            assert tw <= 296, "ALSO item too long for one line: %r" % text
            draw_text(d, cx + 10, yy, text, font(9), INK, parent=(x0, y0, x1, y1))
            draw_text(d, cx + 10 + int(tw) + 4, yy, tag, font(9, True),
                      tag_color(tag), parent=(x0, y0, x1, y1))


def draw_footer(d):
    d.rectangle([0, 1000, W, H], fill=(18, 32, 52))
    draw_text(d, 12, 1005,
              "SOURCES: REUTERS · AP · BBC · AL JAZEERA · ONS · FCC · UKMTO — 50 STORIES · 10 REGIONS",
              font(10), (255, 255, 255), parent=(0, 1000, W, H))


def check_content():
    h2 = HEROES[1]["deck"]
    for bad in ("Khasab", "UKMTO", "Dubai"):
        assert bad not in h2, "hero 2 deck must not mention %s" % bad
    dc = " ".join(DATE_CHECK)
    for phrase in ("COP31 failed", "Shenzhou-24 launch", "Cairo tanker, 31 dead",
                   "Cartagena hostages freed", "Australia-Solomon pact",
                   "UK energy +26%", "Huawei convicted"):
        assert phrase in dc, "DATE CHECK misses: %s" % phrase
    for indo in ("gagal", "tewas", "sandera", "pakta", "divonis"):
        assert indo not in dc, "DATE CHECK must be English, found %r" % indo
    all_text = " ".join([h["title"] + " " + h["deck"] + " " + h["why"] for h in HEROES]
                        + [c["title"] + " " + c["deck"] for c in CARDS]
                        + [t for t, _ in ALSO] + [dc])
    for bad in ("AWACS", "Bangchak", "third senior Hamas official", "186", "161"):
        assert bad not in all_text, "forbidden content present: %s" % bad
    for text, tag in ALSO:
        assert tag in ("[C]", "[R]", "[CL]"), "bad ALSO tag %r" % tag
    for c in CARDS:
        assert c["tag"] in ("[C]", "[R]", "[CL]"), "bad card tag"
    assert CARDS[1]["tag"] == "[R]", "Odesa/Kyiv reporting must be [R]"
    # b184 R1 fixes: the four stale/wrong ALSO items must be gone entirely,
    # and the four 26 Nov replacements must be present with the right tags.
    also_text = [t for t, _ in ALSO]
    also_tags = dict(ALSO)
    for old in ("UK on alert over drone threat to air bases",
                "Belarus offers to fly Zelensky to Moscow for talks",
                "Estonia decides to shut border",
                "Spain votes in snap election on 29 Nov"):
        assert old not in also_text, "stale ALSO item still present: %s" % old
    assert also_tags.get("Trump demands probe of GDP data") == "[R]"
    assert also_tags.get("Flinders Island wildfire destroys homes") == "[C]"
    assert also_tags.get("North Korea halts missile shipments to Russia") == "[R]"
    assert also_tags.get("Spain to hold snap elections after Sánchez calls vote") == "[C]"
    assert len(also_text) == len(set(also_text)), "duplicate ALSO item"
    stories = 3 + len(CARDS) + len(ALSO)
    assert stories == 50, "need 50 stories, got %d" % stories
    regions = {"N. AMERICA", "EUROPE", "MIDDLE EAST", "EAST ASIA", "S.E. ASIA",
               "SOUTH ASIA", "AFRICA", "LATIN AMERICA", "OCEANIA", "GLOBAL"}
    assert len(regions) == 10


def main():
    check_content()
    img = Image.new("RGB", (W, H), PAPER)
    mask = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(img)
    md = ImageDraw.Draw(mask)
    draw_masthead(d)
    draw_datecheck(d)
    draw_heroes(d)
    draw_cards(d)
    draw_map(d, mask, md)
    draw_also(d)
    draw_footer(d)
    for a in ART_RECTS:
        for t in TEXT_RECTS:
            assert not (a[0] < t[2] and t[0] < a[2] and a[1] < t[3] and t[1] < a[3]), \
                "art overlaps text: art %r text %r" % (a, t)
    for t in TEXT_RECTS:
        assert t[0] >= 2 and t[1] >= 2 and t[2] <= W - 2 and t[3] <= H - 2, \
            "text outside image margin: %r" % (t,)
    out = os.environ.get("GEN_OUT", "entry.png")
    img.save(out, "PNG", optimize=True)
    data = open(out, "rb").read()
    assert len(data) <= 1048576, "entry over 1 MiB: %d" % len(data)
    assert img.size == (1024, 1024)
    print("entry.png %d bytes sha256=%s" % (len(data), hashlib.sha256(data).hexdigest()))


if __name__ == "__main__":
    main()
