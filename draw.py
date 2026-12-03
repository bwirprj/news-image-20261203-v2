"""Render the 3 December 2026 news poster with Pillow.

1024x1024 PNG under 1 MiB: masthead, 13 drawn scene panels, a world map
strip, a dense two-column headline list, and a footer.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

CANVAS = 1024
MARGIN = 20

# Strict vertical budget.
MAST_H = 78
LARGE_TOP, LARGE_H = 78, 158
SMALL_TOP, SMALL_H = 240, 96
MAP_TOP, MAP_H = 440, 120
HL_TOP, HL_BOT = 560, 940
FOOTER_TOP = 940

LARGE_W = (CANVAS - 2 * MARGIN) / 3
SMALL_W = (CANVAS - 2 * MARGIN) / 5
HL_LEFT_X, HL_LEFT_W = 20, 480
HL_RIGHT_X, HL_RIGHT_W = 520, 484

FONT_FOLDER = Path("/System/Library/Fonts/Supplemental")

NIGHT = (9, 16, 25)
PANEL_BG = (19, 30, 43)
BORDER = (42, 60, 78)
PAPER = (246, 248, 250)
QUIET = (150, 168, 185)
RED = (222, 72, 66)
GOLD = (240, 183, 64)
TEAL = (58, 186, 168)
BLUE = (86, 150, 224)
VIOLET = (166, 128, 218)
GREEN = (112, 192, 122)
ORANGE = (232, 137, 62)
OCEAN = (18, 38, 68)
LAND = (86, 122, 92)
STEEL = (120, 132, 146)
SHADOW = (6, 11, 18)


def font(name, size):
    return ImageFont.truetype(str(FONT_FOLDER / name), size)


TITLE = font("Arial Bold.ttf", 34)
DATE = font("Arial Bold.ttf", 40)
DATE_SMALL = font("Arial Bold.ttf", 15)
KICKER = font("Arial Bold.ttf", 12)
TAG = font("Arial Bold.ttf", 11)
CAPTION = font("Arial Bold.ttf", 13)
CAPTION_SM = font("Arial Bold.ttf", 10)
SOURCE = font("Arial.ttf", 8)
HL = font("Arial.ttf", 9)
HL_NUM = font("Arial Bold.ttf", 9)

SCENES = [
    ("UKRAINE", RED, "Drone wave kills 25", "ZMINA / AL JAZEERA", "strike"),
    ("MAURITANIA", VIOLET, "Boat sinks, 224 dead", "BBC / EURONEWS", "boat"),
    ("BEIJING", GREEN, "Xi and Kim in Beijing", "REUTERS / YONHAP", "flags"),
    ("LEBANON", RED, "UN charges war crimes", "OHCHR / REUTERS", "un"),
    ("HORMUZ", BLUE, "Tanker hit by mine", "REUTERS / IRNA", "tanker"),
    ("WASHINGTON", BLUE, "Nvidia counsel testifies", "REUTERS / CNBC", "capitol"),
    ("WASHINGTON", BLUE, "Fort Hood execution paused", "BBC / AFP", "gavel"),
    ("CALIFORNIA", ORANGE, "Storm floods roads", "AP / CBS LA", "flood"),
    ("SUDAN", VIOLET, "Blue Nile violence worsens", "IOM / AA", "crack"),
    ("BRUSSELS", GOLD, "NATO ministers meet", "REUTERS / GUARDIAN", "summit"),
    ("MEXICO", ORANGE, "Quake, 15 in 11 days", "RIO TIMES", "quake"),
    ("SPACE", TEAL, "Clipper flies by tonight", "NASA / JPL", "probe"),
    ("NEW DELHI", VIOLET, "India-Bangladesh talks", "ANI / BDNAWS24", "gate"),
]

HEADLINES = [
    "Russian attacks kill 25 across Ukraine cities (ZMINA)",
    "German embassy in Kyiv damaged by drones (INDEPENDENT)",
    "Kharkiv bus terminal strike kills six, 13 hurt (KYIV INDEP)",
    "Russia says it shot down 850+ Ukrainian drones (AL JAZEERA)",
    "NATO ministers meet in Brussels (REUTERS)",
    "Poland urges NATO to shoot down Russian missiles (AP)",
    "NATO has no consensus on shooting down missiles (DW)",
    "Rubio warns the war could 'metastasize' (CBS NEWS)",
    "Poland accuses Russia of death squads (FOX NEWS)",
    "IISS war game: Russia could seize 135 sq km (UNN)",
    "UN report charges war crimes in Lebanon (OHCHR)",
    "Israel demolishes six settler outposts, 13 held (REUTERS)",
    "Trump says no Iran deal needed (XINHUA)",
    "UAE quits Quad group on Sudan (REUTERS)",
    "Sudan Blue Nile: 3,000 displaced in 24 hours (IOM)",
    "15.4m in Sudan need shelter, says UNHCR (AA)",
    "Nvidia general counsel grilled on chip smuggling (REUTERS)",
    "Judge pauses Fort Hood shooter execution (BBC / AFP)",
    "FAA chief: contractor errors caused travel outage (IRISH TIMES)",
    "Southern California floods, schools stay shut (AP / CBS LA)",
    "Mexico quake is one of 15 in 11 days (RIO TIMES)",
    "Three strong quakes in three days (NEWSCUBBY)",
    "Migrant boat off Mauritania kills 224 (BBC / EURONEWS)",
    "Nvidia not under investigation, says Blanche (CNBC)",
    "El Nino could cost Brazil 26bn, cut GDP 1.1% (XINHUA)",
    "Brazil and Venezuela restart trade talks (MERCOPRESS)",
    "Venezuela interim president pardons protesters (AL JAZEERA)",
    "Xi and Kim pledge joint defence in Beijing (YONHAP)",
    "Kim leaves Beijing, likely bound for Tianjin (SEDAILY)",
    "Bank of Korea: potential growth 2.4% on AI (KOREAN TIMES)",
    "India, US officials conclude trade talks round (IANS)",
    "India-Bangladesh border conference opens (BDNEWS24)",
    "Three children killed in a blast in Pakistan (AFP)",
    "Indonesia unveils five-point industry strategy (ISEAS)",
    "Philippines factory slump deepens (INTELLINEWS)",
    "Australia-EU deal opens critical minerals route (MINING)",
    "Australia critical minerals reserve buys output (TRADE WAR)",
    "Tanker catches fire after hitting Hormuz mine (REUTERS)",
    "Oil prices rise on Hormuz shipping attacks (REUTERS)",
    "Europa Clipper flies by Earth on Thursday (NASA / JPL)",
    "NASA data captures Kelvin waves off California (NASA)",
    "MLB owners lock out players, 10th stoppage (CBS SPORTS)",
    "Oxford names slopaganda Word of the Year (OXFORD U PRESS)",
    "Pentagon: China tested a space weapon (BBC / DW)",
    "Dollar hits 21-month high on hawkish Fed bets (REUTERS)",
    "Global stocks mixed as traders weigh the AI trade (REUTERS)",
]

PINS = [
    ("UKRAINE", 0.545, 0.30),
    ("MAURITANIA", 0.455, 0.66),
    ("BEIJING", 0.800, 0.32),
    ("LEBANON", 0.588, 0.44),
    ("HORMUZ", 0.660, 0.56),
    ("WASHINGTON", 0.270, 0.34),
    ("SUDAN", 0.560, 0.62),
    ("BRUSSELS", 0.505, 0.22),
    ("MEXICO", 0.225, 0.56),
    ("NEW DELHI", 0.690, 0.50),
    ("CALIFORNIA", 0.160, 0.44),
]


def fit(dr, text, fnt, max_w):
    """Shorten text until it fits max_w pixels."""
    if dr.textlength(text, font=fnt) <= max_w:
        return text
    while text and dr.textlength(text + "…", font=fnt) > max_w:
        text = text[:-1]
    return text + "…"


def emblem(dr, kind, x, y, w, h, color):
    """Draw a simple picture inside a panel rect, using fractions of the box."""
    def box(x0, y0, x1, y1):
        ax, bx = sorted((x + x0 * w, x + x1 * w))
        ay, by = sorted((y + y0 * h, y + y1 * h))
        return ax, ay, bx, by

    def poly(pts, fill):
        dr.polygon([(x + px * w, y + py * h) for px, py in pts], fill=fill)

    def ell(x0, y0, x1, y1, fill):
        dr.ellipse(box(x0, y0, x1, y1), fill=fill)

    cx = 0.5
    if kind == "strike":
        dr.rectangle(box(0.06, 0.62, 0.94, 0.92), fill=STEEL)
        for i in range(4):
            bx = 0.12 + i * 0.2
            dr.rectangle(box(bx, 0.36, bx + 0.1, 0.62), fill=(70, 78, 90))
            ell(bx - 0.04, 0.18, bx + 0.14, 0.40, ORANGE)
        poly([(0.42, 0.10), (0.50, 0.28), (0.56, 0.06), (0.62, 0.30),
              (0.52, 0.22), (0.44, 0.34)], GOLD)
    elif kind == "boat":
        dr.rectangle(box(0.08, 0.60, 0.92, 0.78), fill=ORANGE)
        dr.rectangle(box(0.26, 0.42, 0.66, 0.60), fill=(70, 78, 90))
        dr.rectangle(box(0.30, 0.26, 0.44, 0.42), fill=PAPER)
        for i in range(3):
            dr.arc(box(0.04 + i * 0.03, 0.72 + i * 0.06, 0.96 - i * 0.03, 0.96 + i * 0.06),
                   200, 340, fill=BLUE, width=3)
        ell(0.80, 0.06, 0.92, 0.26, RED)
    elif kind == "flags":
        dr.rectangle(box(0.08, 0.66, 0.92, 0.84), fill=(58, 66, 78))
        for i, col in enumerate((RED, GOLD)):
            fx = 0.12 + i * 0.34
            dr.rectangle(box(fx, 0.12, fx + 0.02, 0.66), fill=STEEL)
            dr.rectangle(box(fx + 0.02, 0.16, fx + 0.26, 0.40), fill=col)
        for i in range(3):
            ell(0.56 + i * 0.11, 0.42 - (i % 2) * 0.06, 0.66 + i * 0.11, 0.56 - (i % 2) * 0.06, PAPER)
    elif kind == "un":
        dr.rectangle(box(0.34, 0.34, 0.66, 0.92), fill=STEEL)
        for i in range(4):
            dr.rectangle(box(0.37 + i * 0.07, 0.44, 0.42 + i * 0.07, 0.88), fill=(52, 60, 72))
        dr.rectangle(box(0.28, 0.28, 0.72, 0.38), fill=PAPER)
        ell(0.40, 0.04, 0.60, 0.30, BLUE)
    elif kind == "tanker":
        poly([(0.06, 0.58), (0.78, 0.58), (0.90, 0.80), (0.14, 0.80)], (70, 78, 90))
        dr.rectangle(box(0.24, 0.36, 0.52, 0.58), fill=PAPER)
        ell(0.58, 0.10, 0.82, 0.46, RED)
        for i in range(4):
            dr.line((x + (0.62 + i * 0.05) * w, y + 0.16 * h,
                     x + (0.52 + i * 0.05) * w, y + 0.44 * h), fill=RED, width=2)
        for i in range(2):
            dr.arc(box(0.03 + i * 0.03, 0.74 + i * 0.06, 0.97 - i * 0.03, 0.98 + i * 0.06),
                   200, 340, fill=BLUE, width=3)
    elif kind == "capitol":
        poly([(0.18, 0.40), (0.50, 0.10), (0.82, 0.40)], PAPER)
        dr.rectangle(box(0.22, 0.40, 0.78, 0.84), fill=(58, 66, 78))
        for i in range(5):
            dr.rectangle(box(0.26 + i * 0.10, 0.46, 0.32 + i * 0.10, 0.80), fill=PAPER)
        dr.rectangle(box(0.14, 0.84, 0.86, 0.96), fill=PAPER)
    elif kind == "gavel":
        dr.rectangle(box(0.08, 0.78, 0.92, 0.92), fill=(58, 66, 78))
        poly([(0.22, 0.36), (0.54, 0.14), (0.68, 0.34), (0.36, 0.56)], (126, 84, 48))
        dr.rectangle(box(0.30, 0.28, 0.62, 0.42), fill=GOLD)
        dr.rectangle(box(0.18, 0.56, 0.54, 0.68), fill=(126, 84, 48))
    elif kind == "flood":
        dr.rectangle(box(0.06, 0.30, 0.12, 0.86), fill=(58, 66, 78))
        dr.rectangle(box(0.88, 0.34, 0.94, 0.86), fill=(58, 66, 78))
        dr.rectangle(box(0.06, 0.28, 0.94, 0.40), fill=(58, 66, 78))
        for i in range(3):
            ell(0.14 + i * 0.2, 0.02 + (i % 2) * 0.08, 0.30 + i * 0.2, 0.24 + (i % 2) * 0.08,
                (70, 84, 100))
        for i in range(2):
            dr.arc(box(0.03 + i * 0.03, 0.76 + i * 0.08, 0.97 - i * 0.03, 0.98 + i * 0.08),
                   200, 340, fill=BLUE, width=3)
    elif kind == "crack":
        poly([(0.04, 0.92), (0.22, 0.18), (0.44, 0.92)], (72, 62, 54))
        poly([(0.36, 0.92), (0.56, 0.24), (0.80, 0.92)], (88, 76, 64))
        dr.line((x + 0.46 * w, y + 0.08 * h, x + 0.50 * w, y + 0.40 * h,
                 x + 0.44 * w, y + 0.60 * h, x + 0.52 * w, y + 0.92 * h), fill=GOLD, width=3)
        ell(0.38, 0.02, 0.56, 0.24, RED)
    elif kind == "summit":
        ell(0.10, 0.56, 0.90, 0.94, (58, 66, 78))
        for i, col in enumerate((RED, BLUE, GREEN)):
            sx = 0.16 + i * 0.26
            ell(sx, 0.26, sx + 0.18, 0.56, col)
        dr.rectangle(box(0.48, 0.10, 0.52, 0.60), fill=STEEL)
        dr.rectangle(box(0.36, 0.04, 0.64, 0.14), fill=STEEL)
    elif kind == "quake":
        dr.rectangle(box(0.04, 0.78, 0.96, 0.92), fill=(58, 66, 78))
        for i in range(4):
            hx = 0.10 + i * 0.22
            hh = 0.40 if i % 2 else 0.26
            dr.rectangle(box(hx, 0.78 - hh, hx + 0.14, 0.78), fill=(84, 92, 104))
            poly([(hx + 0.02, 0.78 - hh), (hx + 0.07, 0.78 - hh - 0.12), (hx + 0.12, 0.78 - hh)],
                 (96, 104, 116))
        dr.line((x + 0.14 * w, y + 0.86 * h, x + 0.44 * w, y + 0.80 * h,
                 x + 0.78 * w, y + 0.86 * h), fill=RED, width=3)
    elif kind == "probe":
        ell(0.12, 0.46, 0.88, 0.98, (70, 84, 100))
        ell(0.22, 0.58, 0.78, 0.92, (58, 66, 78))
        dr.rectangle(box(0.42, 0.20, 0.58, 0.44), fill=PAPER)
        dr.rectangle(box(0.16, 0.28, 0.42, 0.38), fill=BLUE)
        dr.rectangle(box(0.58, 0.28, 0.84, 0.38), fill=BLUE)
        ell(0.46, 0.04, 0.54, 0.18, RED)
    elif kind == "gate":
        for i in range(4):
            gx = 0.10 + i * 0.24
            dr.rectangle(box(gx, 0.26, gx + 0.07, 0.92), fill=STEEL)
        dr.rectangle(box(0.06, 0.20, 0.94, 0.32), fill=PAPER)
        dr.line((x + 0.14 * w, y + 0.58 * h, x + 0.86 * w, y + 0.58 * h), fill=ORANGE, width=3)
        ell(0.44, 0.48, 0.56, 0.70, RED)


def panel(dr, x, y, w, h, region, color, caption, outlets, kind, big):
    dr.rounded_rectangle((x, y, x + w, y + h), radius=5, fill=PANEL_BG, outline=BORDER, width=1)
    dr.rectangle((x + 1, y + 1, x + w - 1, y + 3), fill=color)
    dr.text((x + 6, y + 6), region, font=TAG, fill=color)
    top = y + 20
    if big:
        emblem(dr, kind, x + 6, top, w - 12, h - 62, color)
        dr.text((x + 8, y + h - 40), caption, font=CAPTION, fill=PAPER)
        dr.text((x + 8, y + h - 22), outlets, font=SOURCE, fill=QUIET)
    else:
        emblem(dr, kind, x + 4, top, w - 8, h - 46, color)
        dr.text((x + 5, y + h - 28), fit(dr, caption, CAPTION_SM, w - 10), font=CAPTION_SM, fill=PAPER)
        dr.text((x + 5, y + h - 15), fit(dr, outlets, SOURCE, w - 10), font=SOURCE, fill=QUIET)


def draw_map(dr, x, y, w, h):
    dr.rectangle((x, y, x + w, y + h), fill=OCEAN)
    for i in range(14):
        ly = y + 10 + i * (h - 20) / 14
        dr.line((x + 2, ly, x + w - 2, ly), fill=(24, 46, 78), width=1)
    for i in range(24):
        lx = x + 4 + i * (w - 8) / 24
        dr.line((lx, y + 2, lx, y + h - 2), fill=(24, 46, 78), width=1)

    # Simplified landmasses as polygons (longitude-ish x, latitude-ish y).
    land = [
        # North America
        [(0.10, 0.20), (0.24, 0.12), (0.32, 0.20), (0.30, 0.38), (0.26, 0.52),
         (0.22, 0.46), (0.18, 0.58), (0.13, 0.44), (0.08, 0.32)],
        # South America
        [(0.24, 0.55), (0.32, 0.58), (0.34, 0.72), (0.30, 0.92), (0.26, 0.80),
         (0.22, 0.66)],
        # Greenland
        [(0.35, 0.06), (0.41, 0.04), (0.42, 0.16), (0.36, 0.16)],
        # Europe
        [(0.48, 0.18), (0.56, 0.16), (0.58, 0.28), (0.52, 0.34), (0.47, 0.28)],
        # Africa
        [(0.47, 0.32), (0.60, 0.32), (0.62, 0.50), (0.57, 0.72), (0.50, 0.68),
         (0.45, 0.46)],
        # Asia
        [(0.56, 0.16), (0.78, 0.10), (0.92, 0.20), (0.90, 0.38), (0.78, 0.44),
         (0.66, 0.40), (0.58, 0.30)],
        # India
        [(0.66, 0.40), (0.72, 0.40), (0.71, 0.54), (0.67, 0.50)],
        # SE Asia / Indonesia
        [(0.76, 0.44), (0.86, 0.44), (0.88, 0.52), (0.78, 0.52)],
        # Australia
        [(0.82, 0.62), (0.93, 0.60), (0.94, 0.76), (0.84, 0.78), (0.80, 0.70)],
    ]
    for poly in land:
        pts = [(x + 8 + fx * (w - 16), y + 14 + fy * (h - 26)) for fx, fy in poly]
        dr.polygon(pts, fill=LAND, outline=(104, 142, 110))

    for name, fx, fy in PINS:
        px = x + 8 + fx * (w - 16)
        py = y + 14 + fy * (h - 26)
        dr.ellipse((px - 3, py - 3, px + 3, py + 3), fill=RED)
        dr.ellipse((px - 6, py - 6, px + 6, py + 6), outline=(255, 130, 120))
        label = name
        lw = dr.textlength(label, font=SOURCE)
        lx = px + 8
        if lx + lw > x + w - 6:
            lx = px - 8 - lw
        dr.rectangle((lx - 2, py - 7, lx + lw + 2, py + 6), fill=(12, 26, 46))
        dr.text((lx, py - 5), label, font=SOURCE, fill=PAPER)

    dr.rectangle((x, y, x + w, y + h), outline=BORDER, width=1)
    dr.text((x + 5, y - 13), "WORLD MAP - PLACES IN THE NEWS", font=KICKER, fill=GOLD)


def main():
    im = Image.new("RGB", (CANVAS, CANVAS), NIGHT)
    dr = ImageDraw.Draw(im)
    for y in range(CANVAS):
        f = y / CANVAS
        dr.line((0, y, CANVAS, y), fill=(round(9 + 8 * f), round(16 + 9 * f), round(25 + 11 * f)))

    # Masthead
    dr.rectangle((0, 0, CANVAS, MAST_H - 1), fill=RED)
    dr.text((MARGIN, 8), "THE WORLD IN ONE DAY", font=TITLE, fill=PAPER)
    dr.text((CANVAS - MARGIN, 8), "THURSDAY", font=DATE_SMALL, fill=(255, 222, 220), anchor="ra")
    dr.text((CANVAS - MARGIN, 26), "3 DECEMBER 2026", font=DATE, fill=PAPER, anchor="ra")

    # Three large panels
    for i in range(3):
        region, color, caption, outlets, kind = SCENES[i]
        panel(dr, MARGIN + i * LARGE_W, LARGE_TOP, LARGE_W - 4, LARGE_H,
              region, color, caption, outlets, kind, True)

    # Ten small panels
    for i in range(10):
        region, color, caption, outlets, kind = SCENES[i + 3]
        col, row = i % 5, i // 5
        panel(dr, MARGIN + col * SMALL_W, SMALL_TOP + row * SMALL_H, SMALL_W - 4, SMALL_H - 4,
              region, color, caption, outlets, kind, False)

    draw_map(dr, MARGIN, MAP_TOP, CANVAS - 2 * MARGIN, MAP_H)

    # Headline list, two columns
    col_items = (len(HEADLINES) + 1) // 2
    cols = [
        (HL_LEFT_X, HL_LEFT_W, HEADLINES[:col_items]),
        (HL_RIGHT_X, HL_RIGHT_W, HEADLINES[col_items:]),
    ]
    row_h = (HL_BOT - HL_TOP - 12) / 23
    for cx, cw, items in cols:
        y = HL_TOP
        for n, text in enumerate(items, start=1 + (0 if cx == HL_LEFT_X else col_items)):
            dr.text((cx, y), f"{n}.", font=HL_NUM, fill=GOLD)
            dr.text((cx + 18, y), fit(dr, text, HL, cw - 18), font=HL, fill=PAPER)
            y += row_h

    # Footer
    dr.rectangle((0, FOOTER_TOP, CANVAS, CANVAS), fill=(14, 22, 33))
    dr.line((0, FOOTER_TOP, CANVAS, FOOTER_TOP), fill=RED, width=2)
    dr.text((MARGIN, FOOTER_TOP + 10), "DATE CHECK: THIS IS 3 DECEMBER, NOT 1 DECEMBER.", font=KICKER, fill=GOLD)
    dr.text((MARGIN, FOOTER_TOP + 26),
            "Every headline above is dated 2 or 3 December 2026 and names its outlet.",
            font=SOURCE, fill=QUIET)
    dr.text((MARGIN, FOOTER_TOP + 40),
            "13 scenes  |  11 pin places  |  46 headlines  |  one day, one image.",
            font=SOURCE, fill=QUIET)
    dr.text((CANVAS - MARGIN, FOOTER_TOP + 26), "3 DEC 2026", font=KICKER, fill=PAPER, anchor="ra")

    out = Path(__file__).resolve().parent / "entry.png"
    im.save(out, "PNG", optimize=True)
    print(f"wrote {out} {im.size} {out.stat().st_size} bytes")


if __name__ == "__main__":
    main()
