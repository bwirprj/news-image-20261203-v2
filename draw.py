"""Draw the 3 December 2026 world-news poster as a 1024x1024 PNG.

Every scene is drawn here with Pillow primitives. The headlines are the day's
reported events, credited to the outlets that reported them. No photograph,
logo or artwork from any publisher is reproduced.
"""

import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
FONT_DIR = "/System/Library/Fonts/Supplemental/"


def font(name, size):
    return ImageFont.truetype(FONT_DIR + name, size)


DISPLAY = font("Arial Black.ttf", 60)
KICK = font("Arial Bold.ttf", 13)
HEAD = font("Arial Bold.ttf", 18)
SRC = font("Arial.ttf", 10)
NUM = font("Arial Bold.ttf", 12)

BG = (9, 16, 25)
PANEL = (19, 30, 43)
LINE = (42, 60, 78)
INK = (246, 248, 250)
MUTED = (147, 165, 182)
RED = (222, 72, 66)
GOLD = (240, 183, 64)
TEAL = (58, 186, 168)
BLUE = (86, 150, 224)
VIOLET = (166, 128, 218)
GREEN = (112, 192, 122)
ORANGE = (232, 137, 62)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

for y in range(H):
    t = y / H
    d.line([(0, y), (W, y)], fill=(int(9 + 8 * t), int(16 + 9 * t), int(25 + 11 * t)))
for x in range(0, W, 40):
    d.line([(x, 0), (x, H)], fill=(17, 28, 40), width=1)

d.rectangle([0, 0, W, 7], fill=RED)
d.text((34, 20), "THURSDAY  /  ONE DAY  /  ONE IMAGE", font=KICK, fill=GOLD)
d.text((32, 42), "3 DECEMBER 2026", font=DISPLAY, fill=INK)
d.text((36, 112), "THE WORLD'S NEWS OF THE DAY, AS REPORTED  /  12 STORIES  /  9 REGIONS",
       font=KICK, fill=MUTED)
d.line([(34, 138), (990, 138)], fill=LINE, width=2)


def wrap(text, fnt, maxw):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=fnt) <= maxw:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def scene_drone(x, y, w, h, color):
    d.polygon([(x + 6, y + h - 4), (x + w - 6, y + h - 4), (x + w - 20, y + 18),
               (x + 20, y + 18)], fill=(44, 58, 74))
    for i in range(4):
        bx = x + 26 + i * (w - 56) / 4
        d.rectangle([bx, y + 6, bx + 10, y + 18], fill=(70, 88, 106))
        d.line([(bx + 5, y + 6), (bx + 5, y - 4)], fill=color, width=3)
    d.ellipse([x + w / 2 - 9, y + h / 2 - 9, x + w / 2 + 9, y + h / 2 + 9], fill=color)
    d.polygon([(x + w / 2, y + h / 2 + 9), (x + w / 2 - 7, y + h / 2 + 24),
               (x + w / 2 + 7, y + h / 2 + 24)], fill=color)


def scene_talks(x, y, w, h, color):
    d.rectangle([x + 8, y + h - 16, x + w - 8, y + h - 8], fill=(88, 104, 120))
    for i in range(3):
        cx = x + 18 + i * (w - 40) / 3
        d.ellipse([cx - 7, y + 14, cx + 7, y + 28], fill=color)
        d.polygon([(cx - 10, y + 52), (cx, y + 28), (cx + 10, y + 52)], fill=color)
    d.rectangle([x + 16, y + h - 40, x + w - 16, y + h - 26], fill=(62, 78, 94))


def scene_tents(x, y, w, h, color):
    d.ellipse([x, y + h - 26, x + w, y + h + 14], fill=(48, 92, 122))
    for i in range(3):
        tx = x + 8 + i * (w - 30) / 3
        d.polygon([(tx, y + h - 12), (tx + 14, y + 22), (tx + 28, y + h - 12)],
                  fill=(210, 206, 190) if i != 1 else color)
    for i in range(4):
        d.line([(x + 6 + i * 14, y + 8), (x + 10 + i * 14, y + 26)], fill=color, width=2)


def scene_tanker(x, y, w, h, color):
    d.rectangle([x + 4, y + h - 24, x + w - 4, y + h - 8], fill=(70, 86, 102))
    d.rectangle([x + w - 30, y + h - 38, x + w - 10, y + h - 24], fill=(90, 106, 122))
    d.line([(x + 16, y + h - 24), (x + 16, y + h - 44)], fill=color, width=4)
    d.polygon([(x + 16, y + h - 44), (x + 34, y + h - 38), (x + 16, y + h - 32)], fill=color)
    for i in range(3):
        cx = x + 10 + i * 22
        d.ellipse([cx, y + h - 6, cx + 8, y + h + 2], fill=color)


def scene_boat(x, y, w, h, color):
    d.ellipse([x, y + h - 20, x + w, y + h + 10], fill=(40, 86, 118))
    d.polygon([(x + 10, y + h - 16), (x + w - 8, y + h - 16), (x + w - 22, y + h - 2),
               (x + 22, y + h - 2)], fill=(74, 92, 110))
    d.ellipse([x + 16, y + h - 18, x + 30, y + h - 6], fill=color)
    d.ellipse([x + 36, y + h - 14, x + 50, y + h - 6], fill=color)
    d.line([(x + 8, y + 20), (x + w - 12, y + 30)], fill=color, width=3)


def scene_flags(x, y, w, h, color):
    for i, c in enumerate((RED, GOLD, color)):
        fx = x + 10 + i * 24
        d.line([(fx, y + 8), (fx, y + h - 6)], fill=(120, 134, 148), width=3)
        d.polygon([(fx, y + 10), (fx + 22, y + 16), (fx, y + 22)], fill=c)


def scene_earth(x, y, w, h, color):
    d.ellipse([x + 10, y + 4, x + w - 10, y + h - 4], fill=(38, 96, 140))
    d.arc([x + 18, y + 10, x + w - 18, y + h - 10], 200, 340, fill=(70, 150, 110), width=5)
    d.polygon([(x + w / 2 - 8, y - 6), (x + w / 2 + 4, y - 6), (x + w / 2 + 12, y + 14),
               (x + w / 2 - 16, y + 14)], fill=(196, 202, 210))
    d.rectangle([x + w / 2 - 22, y + 14, x + w / 2 + 18, y + 22], fill=(160, 168, 178))
    d.ellipse([x + w / 2 - 6, y + 2, x + w / 2 + 6, y + 12], fill=color)


def scene_rubble(x, y, w, h, color):
    for i in range(5):
        bx = x + 6 + i * (w - 20) / 5
        d.rectangle([bx, y + h - 10 - (i % 3) * 12, bx + 16, y + h - 2], fill=(78, 84, 92))
    d.rectangle([x + 8, y + 6, x + 26, y + 26], fill=color)
    d.text((x + 34, y + 8), "UN", font=HEAD, fill=INK)


def scene_flood(x, y, w, h, color):
    d.polygon([(x, y + h - 18), (x + w * 0.35, y + 8), (x + w * 0.6, y + h - 18)],
              fill=(58, 70, 86))
    d.ellipse([x, y + h - 22, x + w, y + h + 6], fill=(46, 92, 124))
    d.rectangle([x + w * 0.6, y + h - 44, x + w * 0.72, y + h - 18], fill=(96, 104, 112))
    d.polygon([(x + w * 0.55, y + h - 44), (x + w * 0.78, y + h - 44),
               (x + w * 0.66, y + h - 58)], fill=color)


def scene_stadium(x, y, w, h, color):
    d.ellipse([x + 6, y + 12, x + w - 6, y + h - 8], fill=(56, 74, 92))
    d.ellipse([x + 18, y + 20, x + w - 18, y + h - 16], fill=(40, 56, 72))
    d.ellipse([x + w / 2 - 7, y + h / 2 - 7, x + w / 2 + 7, y + h / 2 + 7], fill=color)
    d.rectangle([x + 4, y + 4, x + 4 + w // 3, y + 12], fill=color)


def scene_wind(x, y, w, h, color):
    d.rectangle([x + w / 2 - 4, y + 8, x + w / 2 + 4, y + h - 8], fill=(120, 134, 148))
    d.polygon([(x + w / 2, y + 8), (x + w - 6, y + 22), (x + w / 2, y + 28)], fill=color)
    d.polygon([(x + w / 2, y + 8), (x + 8, y + 22), (x + w / 2, y + 28)], fill=color)


def scene_books(x, y, w, h, color):
    for i, c in enumerate((RED, GOLD, BLUE, GREEN)):
        bx = x + 8 + i * 15
        d.rectangle([bx, y + 12 + i * 4, bx + 11, y + h - 8], fill=c)
    d.line([(x + 6, y + h - 6), (x + w - 6, y + h - 6)], fill=(110, 124, 138), width=3)


stories = [
    ("UKRAINE", RED, scene_drone,
     "Russian drone wave hits central Kyiv; German embassy hit",
     "BBC / Reuters / DW"),
    ("NATO", GOLD, scene_talks,
     "Rubio warns the war could spread as NATO ministers meet",
     "Guardian / Bloomberg"),
    ("GAZA", TEAL, scene_tents,
     "Storm floods tents sheltering displaced Palestinians",
     "Reuters / Gaza media office"),
    ("HORMUZ", BLUE, scene_tanker,
     "Iran says two oil tankers hit naval mines in Hormuz",
     "Xinhua / IRIB"),
    ("MAURITANIA", VIOLET, scene_boat,
     "At least 224 migrants dead as boat capsizes off Mauritania",
     "BBC / AFP / Euronews"),
    ("BEIJING", GREEN, scene_flags,
     "Xi and Kim seek stronger ties at Kim's China visit",
     "Reuters / DW / Kyodo"),
    ("SPACE", ORANGE, scene_earth,
     "Europa Clipper swings by Earth on its way to Jupiter",
     "NASA / JPL"),
    ("LEBANON", RED, scene_rubble,
     "UN report accuses Israel of war crimes in Lebanon",
     "OHCHR / UN News / CNN"),
    ("CALIFORNIA", BLUE, scene_flood,
     "Storm pounds Southern California with floods and mudslides",
     "AP / LA Times / LAist"),
    ("BASEBALL", GREEN, scene_stadium,
     "MLB owners lock out players in the 10th work stoppage",
     "CBS Sports / USA Today"),
    ("UKRAINE", GOLD, scene_drone,
     "Russia says 850+ Ukrainian drones shot down overnight",
     "Al Jazeera / France 24"),
    ("LANGUAGE", VIOLET, scene_books,
     "Oxford names 'slopaganda' its Word of the Year",
     "Oxford University Press"),
]

CW, CH = 316, 190
GX, GY = 8, 8
for i, (region, color, painter, text, source) in enumerate(stories):
    col, row = i % 3, i // 3
    x0 = 34 + col * (CW + GX)
    y0 = 156 + row * (CH + GY)
    d.rounded_rectangle([x0, y0, x0 + CW, y0 + CH], radius=10, fill=PANEL, outline=LINE, width=2)
    d.rectangle([x0, y0 + 10, x0 + 4, y0 + CH - 10], fill=color)
    painter(x0 + 12, y0 + 44, 108, 66, color)
    tag = region
    tw = d.textlength(tag, font=KICK) + 16
    d.rounded_rectangle([x0 + 12, y0 + 12, x0 + 12 + tw, y0 + 33], radius=9, fill=color)
    d.text((x0 + 20, y0 + 17), tag, font=KICK, fill=(9, 16, 25))
    d.text((x0 + CW - 26, y0 + 16), "%02d" % (i + 1), font=NUM, fill=(56, 74, 92))
    lines = wrap(text, HEAD, CW - 30)[:3]
    for j, line in enumerate(lines):
        d.text((x0 + 15, y0 + 122 + j * 19), line, font=HEAD, fill=INK)
    d.text((x0 + 15, y0 + CH - 19), source, font=SRC, fill=MUTED)

d.line([(34, 1002), (990, 1002)], fill=LINE, width=2)
d.text((34, 1006), "3.12.2026", font=KICK, fill=GOLD)
d.text((820, 1006), "REUTERS  /  BBC  /  AP  /  NASA  /  UN", font=KICK, fill=MUTED)

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
img.save(out, "PNG", optimize=True)
print("wrote poster", out)
