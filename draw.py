"""Render the 3 December 2026 news poster as a picture desk front page.

1024x1024 PNG under 1 MiB, drawn with Pillow primitives only: a masthead that
names the day, a timeline of the day in UTC, thirteen illustrated scene cards
across regions and fields, a world map with a pin on every place in the news,
and a short list of the remaining sourced headlines. The render is offline and
byte-identical on every run.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from coast_data import COAST

CANVAS = 1024
MARGIN = 26

NIGHT = (10, 17, 27)
PANEL = (19, 30, 44)
BORDER = (44, 64, 84)
PAPER = (243, 246, 250)
QUIET = (146, 165, 184)
FAINT = (92, 112, 132)
RED = (222, 72, 66)
GOLD = (240, 183, 64)
TEAL = (58, 186, 168)
BLUE = (86, 150, 224)
VIOLET = (166, 128, 218)
GREEN = (112, 192, 122)
ORANGE = (232, 137, 62)
OCEAN = (26, 52, 78)
LAND = (58, 92, 84)
WHITE = (253, 251, 246)
SKY = (168, 200, 226)
SAND = (206, 186, 148)
GREY = (150, 146, 138)
DEEP = (96, 62, 44)

FF = Path("/System/Library/Fonts/Supplemental")


def font(name, size):
    return ImageFont.truetype(str(FF / name), size)


DISPLAY = font("Arial Black.ttf", 52)
DECK = font("Arial Bold.ttf", 13)
# The scene headlines are set in a serif: a newspaper voice reads as editorial
# at thumbnail size, where a condensed sans looks like UI text.
HEAD = font("Georgia Bold.ttf", 23)
HEAD_SM = font("Georgia Bold.ttf", 19)
BODY = font("Georgia.ttf", 13)
BODY_SM = font("Arial.ttf", 12)
KICK = font("Arial Bold.ttf", 11)
KICK_SM = font("Arial Bold.ttf", 10)
SRC = font("Arial Bold.ttf", 9)
SRC_SM = font("Arial Bold.ttf", 9)
NUM = font("Arial Bold.ttf", 13)
NUM_SM = font("Arial Bold.ttf", 9)

# ── Band budget ──────────────────────────────────────────────────────────
# 0-8      the red rule at the very top
# 8-110    the masthead: kicker, the date in large type, the day in one line
# 116-140  the strip that says which nearby stories are NOT this day
# 146-796  twelve scene cards, four across in three rows
# 804-1024 the world map on the left, twelve more sourced headlines on the right
MAST_H = 110
NOTE_TOP = 116
NOTE_H = 24
CARDS_TOP = 146
CARDS_H = 650
MAP_TOP = 804
MAP_H = 220

CARD_W = (CANVAS - 2 * MARGIN - 3 * 9) / 4
CARD_H = 210
SMALL_W = CARD_W
SMALL_H = CARD_H
SMALL_ROW2 = CARDS_TOP + CARD_H + 9
SMALL_GAP = 9

MAP_W = 428
LIST_X = MARGIN + MAP_W + 14
LIST_W = 360
NUM_X = LIST_X + LIST_W + 16
NUM_W = CANVAS - MARGIN - NUM_X
STATUS_COLOURS = {
    "OFFICIAL": (32, 96, 62),
    "CONFIRMED": (34, 66, 122),
    "REPORTED": (150, 100, 28),
    "CLAIM": (176, 32, 28),
}

# ── Content ──────────────────────────────────────────────────────────────
LEADS = [
    dict(no=1, kick="EUROPE / WAR", when="THU 05:40 UTC", colour=RED, art="kyiv",
         head="Russian strikes kill at least 24 across Ukraine",
         body="Daylight missiles and drones hit the German embassy in Kyiv and a "
              "Kharkiv bus terminal.",
         src="BBC / REUTERS / DW", badge="24 KILLED", status="CONFIRMED"),
    dict(no=2, kick="AFRICA / MIGRATION", when="WED 2 DEC", colour=VIOLET, art="boat",
         head="Boat sinks off Mauritania: 224 dead, toll disputed",
         body="It left Bargny in Senegal. The IOM says more are missing.",
         src="BBC / AFP / XINHUA", badge="224 DEAD", status="OFFICIAL"),
    dict(no=3, kick="EAST ASIA / DIPLOMACY", when="THU 09:10 UTC", colour=GREEN, art="flags",
         head="Kim ends Beijing visit; Xi and Kim pledge closer ties",
         body="Kim Jong Un ended the first North Korean state visit to China in 44 years.",
         src="REUTERS / KYODO / DW", badge="STATE VISIT", status="CONFIRMED"),
]

SECOND = [
    dict(no=4, kick="MIDDLE EAST / ENERGY", when="WED 2 DEC", colour=BLUE, art="tanker",
         head="Tanker mine hits claimed; Brent $96",
         body="The Guards say tankers were struck in the strait.",
         src="REUTERS / IRIB", badge="$96", status="CLAIM"),
    dict(no=5, kick="N. AMERICA / TECH", when="THU 14:00 UTC", colour=GOLD, art="capitol",
         head="Nvidia's Huang faces 12 hours of questions",
         body="A House hearing probed chip export controls.",
         src="REUTERS / CNBC", badge="12 HOURS", status="REPORTED"),
    dict(no=6, kick="E. ASIA / LAW", when="THU 11:42 KST", colour=ORANGE, art="court",
         head="South Korea's top court upholds Kim Keon Hee's five-year term",
         body="The former first lady's influence-peddling sentence was finalised.",
         src="KOREA TIMES / JOONGANG", badge="5 YEARS", status="CONFIRMED"),
    dict(no=7, kick="N. AMERICA / WEATHER", when="THU 07:30 UTC", colour=TEAL, art="storm",
         head="Storm floods roads in Southern California",
         body="Rain swamped roads; mudslides closed highways.",
         src="AP / LA TIMES", badge="20,000+", status="REPORTED"),
    dict(no=8, kick="MIDDLE EAST / LAW", when="THU 13:15 UTC", colour=RED, art="un",
         head="UN finds grounds for war crimes",
         body="It names Israel and Hezbollah both.",
         src="OHCHR / CNN", badge="UN REPORT", status="OFFICIAL"),
    dict(no=9, kick="AFRICA / WAR", when="THU 10:20 UTC", colour=GREEN, art="sudan",
         head="Blue Nile fighting in Sudan worsens",
         body="The UN says fighting along the river has grown.",
         src="UN NEWS / XINHUA", badge="BLUE NILE", status="OFFICIAL"),
    dict(no=10, kick="EUROPE / DEFENCE", when="THU 08:45 UTC", colour=BLUE, art="nato",
         head="NATO ministers meet in Brussels",
         body="Rubio warned the war could spread.",
         src="GUARDIAN / REUTERS", badge="MINISTERS", status="REPORTED"),
    dict(no=11, kick="GLOBAL / CLIMATE", when="THU 06:00 UTC", colour=TEAL, art="heat",
         head="November was the first month on record above 2C",
         body="Copernicus put the global average at 2.05C above pre-industrial.",
         src="COPERNICUS / LA TIMES", badge="2.05C", status="OFFICIAL"),
    dict(no=12, kick="SPACE / SCIENCE", when="THU 20:14 UTC", colour=VIOLET, art="space",
         head="Europa Clipper flies by Earth tonight",
         body="A gravity assist on the way to Jupiter.",
         src="NASA / JPL", badge="TONIGHT", status="OFFICIAL"),
]

# The remaining sourced stories: place, headline, outlet.
# The place is a short tag so the headline keeps the room it needs.
LIST_ITEMS = [
    ("KYIV", "Kharkiv bus terminal hit kills six", "REUTERS"),
    ("BERLIN", "Germany rejects the missiles", "GUARDIAN"),
    ("US", "Rubio warns the war could spread", "GUARDIAN"),
    ("MOSCOW", "Russia says 850+ drones downed", "AJAZEERA"),
    ("POLAND", "Poland accuses Russia of death squads", "FOX"),
    ("ESTONIA", "Simulation: Russia gains ground", "GUARDIAN"),
    ("ISRAEL", "Six settler outposts demolished", "ANEWZ"),
    ("TURKEY", "Erdogan urges peace in the Iran war", "ANEWS"),
    ("VENEZUELA", "Interim president pardons protesters", "AP"),
    ("KOREA", "Central bank sees 2.4% growth", "REUTERS"),
    ("CHINA", "Eases rare earth export controls", "REUTERS"),
    ("OXFORD", "Word of the Year: Slopaganda", "OXFORD"),
    ("NEW DELHI", "India and Bangladesh open talks", "ANI"),
]
# The twelve pictured stories, in story order, as lon/lat.
# 12 is the Clipper's flyby, so it sits in the corner with an orbit arc.
PINS = [
    ("KYIV", 30.5, 50.4),          # 1  Russian strikes
    ("MAURITANIA", -16.0, 20.6),   # 2  boat sinks off Nouadhibou
    ("BEIJING", 116.4, 39.9),      # 3  Kim ends Beijing visit
    ("HORMUZ", 56.3, 26.6),        # 4  tanker mine hits claimed
    ("WASHINGTON", -77.0, 38.9),   # 5  Nvidia hearing
    ("FORT HOOD", -97.7, 31.2),    # 6  execution paused
    ("CALIFORNIA", -118.2, 34.1),  # 7  storm floods
    ("ISRAEL", 35.2, 31.8),        # 8  UN war crimes grounds
    ("SUDAN", 30.2, 15.5),         # 9  Blue Nile fighting
    ("BRUSSELS", 4.4, 50.8),       # 10 NATO ministers
    ("MEXICO", -99.1, 19.4),       # 11 third quake
    ("EUROPA", 0.0, 0.0),          # 12 Clipper flyby, shown in orbit
]


def wrap(dr, text, fnt, max_w, max_lines=99):
    words = text.split()
    lines = []
    cur = ""
    for word in words:
        trial = (cur + " " + word).strip()
        if dr.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
            if len(lines) == max_lines:
                break
    if cur and len(lines) < max_lines:
        lines.append(cur)
    return lines


def fit(dr, text, fnt, max_w):
    """Shorten text until it fits in max_w, adding an ellipsis when cut."""
    if dr.textlength(text, font=fnt) <= max_w:
        return text
    words = text.split()
    while words:
        words.pop()
        trial = " ".join(words) + "..."
        if dr.textlength(trial, font=fnt) <= max_w:
            return trial
    return "..."


def status_chip(dr, x, y, text):
    bg = STATUS_COLOURS.get(text, (90, 86, 78))
    w = dr.textlength(text, font=SRC_SM) + 12
    dr.rectangle((x, y, x + w, y + 14), fill=bg)
    dr.text((x + 6, y + 3), text, font=SRC_SM, fill=WHITE)
    return w


def number_disc(dr, cx, cy, n, r=14):
    dr.ellipse((cx - r, cy - r, cx + r, cy + r), fill=RED, outline=WHITE, width=2)
    tw = dr.textlength(str(n), font=NUM_SM if r < 12 else NUM)
    dr.text((cx - tw / 2, cy - (r * 0.36)), str(n), font=NUM_SM if r < 12 else NUM, fill=WHITE)


# ── The drawn scenes ─────────────────────────────────────────────────────
def art_kyiv(dr, x, y, w, h):
    dr.rectangle((x, y, x + w, y + h), fill=SKY)
    dr.rectangle((x, y + h * 0.84, x + w, y + h), fill=(198, 190, 172))
    bx, by, bw, bh = x + w * 0.16, y + h * 0.34, w * 0.60, h * 0.50
    dr.rectangle((bx, by, bx + bw, by + bh), fill=(238, 232, 216))
    dr.polygon([(bx - w * 0.03, by), (bx + bw / 2, by - h * 0.14),
                (bx + bw + w * 0.03, by)], fill=(214, 206, 186))
    for i in range(5):
        cx = bx + bw * (0.08 + i * 0.19)
        dr.rectangle((cx, by + bh * 0.22, cx + bw * 0.11, by + bh), fill=(250, 246, 236))
        dr.rectangle((cx, by + bh * 0.22, cx + bw * 0.11, by + bh * 0.30),
                     fill=(206, 198, 178))
    for r in range(2):
        for c in range(4):
            wx = bx + bw * (0.10 + c * 0.20)
            wy = by + bh * (0.34 + r * 0.28)
            broken = (r == 0 and c == 3)
            dr.rectangle((wx, wy, wx + bw * 0.11, wy + bh * 0.18),
                         fill=(58, 54, 50) if broken else (120, 148, 168))
            if broken:
                dr.line((wx, wy, wx + bw * 0.11, wy + bh * 0.18), fill=(226, 210, 180), width=2)
                dr.line((wx + bw * 0.11, wy, wx, wy + bh * 0.18), fill=(226, 210, 180), width=2)
    fx = bx + bw * 0.44
    dr.rectangle((fx, by - h * 0.30, fx + 2, by - h * 0.12), fill=(70, 66, 60))
    dr.rectangle((fx + 2, by - h * 0.30, fx + w * 0.10, by - h * 0.255), fill=(28, 28, 30))
    dr.rectangle((fx + 2, by - h * 0.277, fx + w * 0.10, by - h * 0.266), fill=RED)
    dr.rectangle((fx + 2, by - h * 0.255, fx + w * 0.10, by - h * 0.245), fill=GOLD)
    cx, cy = bx + bw * 1.02, by + bh * 0.30
    dr.polygon([(cx, cy - h * 0.17), (cx + w * 0.06, cy - h * 0.12),
                (cx + w * 0.15, cy - h * 0.02), (cx + w * 0.06, cy + h * 0.10),
                (cx, cy + h * 0.19), (cx - w * 0.05, cy + h * 0.09),
                (cx - w * 0.14, cy - h * 0.01), (cx - w * 0.06, cy - h * 0.12)],
               fill=ORANGE)
    for ox, oy, r in ((0.20, 0.16, 0.09), (0.28, 0.10, 0.07), (0.34, 0.20, 0.08)):
        rr = h * r
        dr.ellipse((x + w * ox - rr, y + h * oy - rr, x + w * ox + rr, y + h * oy + rr),
                   fill=(120, 116, 110))


def art_boat(dr, x, y, w, h):
    dr.rectangle((x, y, x + w, y + h * 0.46), fill=(150, 190, 220))
    dr.ellipse((x + w * 0.72, y + h * 0.06, x + w * 0.90, y + h * 0.24), fill=(240, 200, 90))
    dr.rectangle((x, y + h * 0.46, x + w, y + h), fill=(46, 92, 140))
    dr.polygon([(x + w * 0.08, y + h * 0.52), (x + w * 0.56, y + h * 0.44),
                (x + w * 0.78, y + h * 0.66), (x + w * 0.28, y + h * 0.74)],
               fill=(118, 68, 42))
    dr.rectangle((x + w * 0.40, y + h * 0.34, x + w * 0.54, y + h * 0.50),
                 fill=(238, 234, 224))
    dr.rectangle((x + w * 0.50, y + h * 0.18, x + w * 0.53, y + h * 0.36),
                 fill=(84, 72, 58))
    for i in range(4):
        hx = x + w * (0.14 + i * 0.12)
        hy = y + h * (0.68 + (i % 2) * 0.05)
        dr.ellipse((hx - w * 0.035, hy - w * 0.035, hx + w * 0.035, hy + w * 0.035),
                   fill=(226, 196, 160))
    for i in range(3):
        dr.arc((x + w * (0.02 + i * 0.06), y + h * (0.76 + i * 0.06),
                x + w * (0.98 - i * 0.06), y + h * (0.94 + i * 0.06)),
               190, 350, fill=(226, 236, 244), width=3)


def art_flags(dr, x, y, w, h):
    dr.rectangle((x, y, x + w, y + h * 0.62), fill=(168, 200, 226))
    dr.rectangle((x, y + h * 0.62, x + w, y + h), fill=(196, 178, 156))
    dr.rectangle((x + w * 0.06, y + h * 0.62, x + w * 0.94, y + h * 0.68), fill=(150, 60, 48))
    for i, (fx, colour) in enumerate(((0.14, RED), (0.62, BLUE))):
        px = x + w * fx
        dr.rectangle((px, y + h * 0.16, px + 2, y + h * 0.64), fill=(70, 66, 60))
        dr.rectangle((px + 2, y + h * 0.16, px + w * 0.20, y + h * 0.40), fill=colour)
        if i == 0:
            dr.rectangle((px + 2, y + h * 0.26, px + w * 0.20, y + h * 0.30), fill=WHITE)
            dr.ellipse((px + w * 0.09, y + h * 0.24, px + w * 0.15, y + h * 0.32), fill=BLUE)
        else:
            for r in range(3):
                for c in range(3):
                    dr.ellipse((px + w * 0.04 + c * w * 0.05, y + h * 0.19 + r * h * 0.06,
                                px + w * 0.07 + c * w * 0.05, y + h * 0.22 + r * h * 0.06),
                               fill=(240, 206, 96))
    dr.rectangle((x + w * 0.30, y + h * 0.52, x + w * 0.72, y + h * 0.60), fill=(122, 78, 54))
    dr.rectangle((x + w * 0.34, y + h * 0.60, x + w * 0.36, y + h * 0.80), fill=(122, 78, 54))
    dr.rectangle((x + w * 0.66, y + h * 0.60, x + w * 0.68, y + h * 0.80), fill=(122, 78, 54))
    for fx in (0.40, 0.58):
        dr.ellipse((x + w * fx - w * 0.045, y + h * 0.34, x + w * fx + w * 0.045, y + h * 0.46),
                   fill=(232, 196, 158))
        dr.polygon([(x + w * fx - w * 0.07, y + h * 0.54), (x + w * fx + w * 0.07, y + h * 0.54),
                    (x + w * fx + w * 0.045, y + h * 0.44), (x + w * fx - w * 0.045, y + h * 0.44)],
                   fill=(38, 46, 70))


def art_un(dr, x, y, w, h):
    dr.rectangle((x, y, x + w, y + h * 0.70), fill=(176, 196, 214))
    dr.rectangle((x, y + h * 0.70, x + w, y + h), fill=(186, 178, 162))
    dr.rectangle((x + w * 0.14, y + h * 0.28, x + w * 0.86, y + h * 0.38), fill=(238, 234, 224))
    for i in range(5):
        cx = x + w * (0.18 + i * 0.16)
        dr.rectangle((cx, y + h * 0.38, cx + w * 0.10, y + h * 0.70), fill=(242, 238, 228))
    dr.ellipse((x + w * 0.42, y + h * 0.10, x + w * 0.58, y + h * 0.26), fill=(44, 96, 150))
    dr.arc((x + w * 0.44, y + h * 0.12, x + w * 0.56, y + h * 0.24), 40, 320,
           fill=WHITE, width=2)
    dr.polygon([(x + w * 0.04, y + h * 0.70), (x + w * 0.16, y + h * 0.58),
                (x + w * 0.22, y + h * 0.70)], fill=(140, 132, 118))
    dr.polygon([(x + w * 0.76, y + h * 0.70), (x + w * 0.88, y + h * 0.60),
                (x + w * 0.96, y + h * 0.70)], fill=(140, 132, 118))
    dr.ellipse((x + w * 0.46, y + h * 0.56, x + w * 0.54, y + h * 0.64), fill=(210, 206, 196))
    dr.rectangle((x + w * 0.49, y + h * 0.42, x + w * 0.51, y + h * 0.58), fill=(120, 114, 104))


def art_tanker(dr, x, y, w, h):
    dr.rectangle((x, y, x + w, y + h * 0.34), fill=(158, 186, 208))
    dr.rectangle((x, y + h * 0.34, x + w, y + h), fill=(38, 78, 120))
    dr.polygon([(x + w * 0.06, y + h * 0.46), (x + w * 0.86, y + h * 0.40),
                (x + w * 0.94, y + h * 0.64), (x + w * 0.10, y + h * 0.68)], fill=(150, 44, 38))
    dr.rectangle((x + w * 0.66, y + h * 0.26, x + w * 0.82, y + h * 0.42), fill=(236, 232, 222))
    dr.rectangle((x + w * 0.70, y + h * 0.16, x + w * 0.76, y + h * 0.28), fill=(60, 58, 56))
    mx, my = x + w * 0.38, y + h * 0.80
    dr.ellipse((mx - w * 0.07, my - w * 0.07, mx + w * 0.07, my + w * 0.07), fill=(36, 34, 32))
    for a in range(0, 360, 45):
        rad = a * 3.14159265358979 / 180
        dr.line((mx, my, mx + cos(rad) * w * 0.11, my + sin(rad) * w * 0.11),
                fill=(70, 66, 62), width=3)
    dr.polygon([(x + w * 0.30, y + h * 0.40), (x + w * 0.36, y + h * 0.22),
                (x + w * 0.44, y + h * 0.40)], fill=ORANGE)
    for i in range(2):
        dr.arc((x + w * (0.02 + i * 0.08), y + h * (0.68 + i * 0.08),
                x + w * (0.96 - i * 0.08), y + h * (0.88 + i * 0.08)),
               190, 350, fill=(220, 232, 240), width=3)


def art_capitol(dr, x, y, w, h):
    dr.rectangle((x, y, x + w, y + h * 0.74), fill=(186, 208, 226))
    dr.rectangle((x, y + h * 0.74, x + w, y + h), fill=(190, 182, 166))
    dr.rectangle((x + w * 0.22, y + h * 0.42, x + w * 0.78, y + h * 0.76), fill=(240, 236, 226))
    dr.pieslice((x + w * 0.30, y + h * 0.16, x + w * 0.70, y + h * 0.56), 180, 360,
                fill=(226, 220, 206))
    dr.rectangle((x + w * 0.44, y + h * 0.06, x + w * 0.56, y + h * 0.18), fill=(226, 220, 206))
    for i in range(6):
        cx = x + w * (0.24 + i * 0.09)
        dr.rectangle((cx, y + h * 0.50, cx + w * 0.06, y + h * 0.74), fill=(252, 248, 238))
    cx, cy = x + w * 0.80, y + h * 0.30
    dr.rectangle((cx - w * 0.11, cy - h * 0.10, cx + w * 0.11, cy + h * 0.10), fill=(86, 92, 100))
    for i in range(4):
        dr.rectangle((cx - w * 0.15 + i * w * 0.08, cy - h * 0.15, cx - w * 0.13 + i * w * 0.08,
                      cy - h * 0.10), fill=(150, 156, 164))
        dr.rectangle((cx - w * 0.15 + i * w * 0.08, cy + h * 0.10, cx - w * 0.13 + i * w * 0.08,
                      cy + h * 0.15), fill=(150, 156, 164))


def art_storm(dr, x, y, w, h):
    dr.rectangle((x, y, x + w, y + h * 0.66), fill=(112, 124, 140))
    for ox, oy, r in ((0.26, 0.24, 0.15), (0.44, 0.18, 0.17), (0.64, 0.26, 0.13)):
        dr.ellipse((x + w * (ox - r), y + h * (oy - r * 1.2),
                    x + w * (ox + r), y + h * (oy + r * 0.8)), fill=(72, 82, 96))
    for i in range(9):
        rx = x + w * (0.08 + i * 0.10)
        dr.line((rx, y + h * 0.34, rx - w * 0.03, y + h * 0.56), fill=(190, 206, 218), width=2)
    dr.rectangle((x, y + h * 0.62, x + w, y + h), fill=(72, 96, 84))
    for hx in (0.10, 0.40):
        dr.rectangle((x + w * hx, y + h * 0.56, x + w * (hx + 0.18), y + h * 0.72),
                     fill=(226, 218, 202))
        dr.polygon([(x + w * (hx - 0.02), y + h * 0.56), (x + w * (hx + 0.09), y + h * 0.42),
                    (x + w * (hx + 0.20), y + h * 0.56)], fill=(150, 78, 58))
    dr.rectangle((x, y + h * 0.80, x + w, y + h), fill=(108, 138, 162))
    dr.polygon([(x + w * 0.30, y + h * 0.80), (x + w * 0.70, y + h * 0.80),
                (x + w * 0.78, y + h), (x + w * 0.22, y + h)], fill=(148, 168, 184))
    for i in range(3):
        dr.arc((x + w * (0.06 + i * 0.10), y + h * (0.84 + i * 0.05),
                x + w * (0.94 - i * 0.10), y + h * (0.98 + i * 0.05)),
               190, 350, fill=(198, 214, 226), width=2)


def art_sudan(dr, x, y, w, h):
    dr.rectangle((x, y, x + w, y + h * 0.58), fill=(216, 200, 168))
    dr.polygon([(x, y + h * 0.58), (x + w, y + h * 0.48), (x + w, y + h),
                (x, y + h)], fill=(58, 108, 150))
    for i in range(3):
        dr.arc((x + w * (0.04 + i * 0.12), y + h * (0.58 + i * 0.08),
                x + w * (0.92 - i * 0.12), y + h * (0.82 + i * 0.08)),
               200, 340, fill=(150, 190, 214), width=3)
    for tx in (0.08, 0.30):
        dr.polygon([(x + w * tx, y + h * 0.56), (x + w * (tx + 0.16), y + h * 0.38),
                    (x + w * (tx + 0.32), y + h * 0.56)], fill=(196, 176, 132))
        dr.rectangle((x + w * (tx + 0.12), y + h * 0.54, x + w * (tx + 0.20), y + h * 0.62),
                     fill=(70, 62, 54))
    for fx in (0.62, 0.76):
        dr.ellipse((x + w * fx - w * 0.035, y + h * 0.44, x + w * fx + w * 0.035, y + h * 0.52),
                   fill=(54, 48, 42))
        dr.rectangle((x + w * fx - w * 0.035, y + h * 0.52, x + w * fx + w * 0.035, y + h * 0.66),
                     fill=(54, 48, 42))
        dr.line((x + w * fx + w * 0.03, y + h * 0.54, x + w * fx + w * 0.07, y + h * 0.40),
                fill=(40, 36, 32), width=3)
    dr.rectangle((x, y + h * 0.90, x + w, y + h), fill=(44, 88, 128))


def art_nato(dr, x, y, w, h):
    dr.rectangle((x, y, x + w, y + h * 0.68), fill=(196, 214, 228))
    dr.rectangle((x, y + h * 0.68, x + w, y + h), fill=(198, 190, 174))
    cx, cy = x + w * 0.50, y + h * 0.62
    dr.ellipse((cx - w * 0.34, cy - h * 0.16, cx + w * 0.34, cy + h * 0.16), fill=(232, 228, 218))
    dr.rectangle((cx - w * 0.05, cy + h * 0.08, cx + w * 0.05, cy + h * 0.34), fill=(150, 122, 92))
    for i in range(8):
        rad = i * 45 * 3.14159265358979 / 180 - 3.14159265358979 / 2
        px = cx + cos(rad) * w * 0.26
        py = cy + sin(rad) * h * 0.30
        dr.rectangle((px - 2, py - h * 0.16, px + 2, py), fill=(80, 76, 70))
        dr.rectangle((px - w * 0.05, py - h * 0.30, px + w * 0.05, py - h * 0.16),
                     fill=(48, 84, 142) if i % 2 else (188, 48, 44))
    dr.ellipse((cx - w * 0.09, cy - h * 0.16, cx + w * 0.09, cy - h * 0.02), fill=(226, 196, 150))


def art_space(dr, x, y, w, h):
    dr.rectangle((x, y, x + w, y + h), fill=(18, 26, 46))
    for i in range(22):
        sx = x + w * ((i * 37 % 100) / 100)
        sy = y + h * ((i * 61 % 100) / 100)
        r = 1 + (i % 3)
        dr.ellipse((sx - r, sy - r, sx + r, sy + r), fill=(226, 230, 238))
    cx, cy = x + w * 0.22, y + h * 0.78
    pr = min(w * 0.22, h * 0.62)
    dr.ellipse((cx - pr, cy - pr, cx + pr, cy + pr), fill=(46, 96, 152))
    dr.ellipse((cx - pr * 0.8, cy - pr * 0.8, cx + pr * 0.5, cy - pr * 0.1), fill=(96, 148, 96))
    dr.ellipse((cx - pr * 0.6, cy + pr * 0.1, cx + pr * 0.6, cy + pr * 0.7),
               fill=(120, 168, 108))
    px, py = x + w * 0.68, y + h * 0.44
    dr.rectangle((px - w * 0.08, py - h * 0.09, px + w * 0.08, py + h * 0.09), fill=(216, 176, 84))
    dr.rectangle((px - w * 0.045, py - h * 0.045, px + w * 0.045, py + h * 0.045),
                 fill=(176, 132, 52))
    dr.pieslice((px - w * 0.13, py - h * 0.26, px + w * 0.13, py - h * 0.04), 0, 180,
                fill=(236, 232, 220))
    dr.rectangle((px - w * 0.018, py + h * 0.09, px + w * 0.018, py + h * 0.22),
                 fill=(150, 146, 138))
    dr.rectangle((px - w * 0.17, py + h * 0.17, px + w * 0.17, py + h * 0.21), fill=(58, 104, 168))
    dr.line((px - w * 0.13, py + h * 0.19, px - w * 0.13, py + h * 0.08),
            fill=(200, 196, 186), width=2)
    dr.line((px + w * 0.13, py + h * 0.19, px + w * 0.13, py + h * 0.08),
            fill=(200, 196, 186), width=2)


def art_court(dr, x, y, w, h):
    dr.rectangle((x, y, x + w, y + h), fill=(28, 38, 54))
    # The bench and the scales of justice behind it.
    dr.rectangle((x + w * 0.30, y + h * 0.20, x + w * 0.70, y + h * 0.52),
                 fill=(58, 50, 42))
    dr.rectangle((x + w * 0.28, y + h * 0.16, x + w * 0.72, y + h * 0.24),
                 fill=(78, 68, 56))
    cx = x + w * 0.50
    dr.rectangle((cx - w * 0.012, y + h * 0.26, cx + w * 0.012, y + h * 0.60),
                 fill=(186, 178, 156))
    dr.rectangle((cx - w * 0.16, y + h * 0.34, cx + w * 0.16, y + h * 0.37),
                 fill=(186, 178, 156))
    for sx in (cx - w * 0.16, cx + w * 0.16):
        dr.line((sx, y + h * 0.36, sx, y + h * 0.46), fill=(150, 144, 126), width=2)
        dr.arc((sx - w * 0.055, y + h * 0.44, sx + w * 0.055, y + h * 0.54),
               0, 180, fill=(186, 178, 156), width=2)
    # Two figures at the bench.
    for fx, fc in ((0.40, (32, 48, 78)), (0.60, (140, 52, 60))):
        px = x + w * fx
        dr.ellipse((px - w * 0.035, y + h * 0.55, px + w * 0.035, y + h * 0.63), fill=fc)
        dr.rectangle((px - w * 0.045, y + h * 0.63, px + w * 0.045, y + h * 0.92), fill=fc)
    # The word on the verdict.
    dr.rectangle((x + w * 0.36, y + h * 0.76, x + w * 0.64, y + h * 0.90),
                 fill=(226, 222, 210))
    dr.rectangle((x + w * 0.40, y + h * 0.81, x + w * 0.60, y + h * 0.85), fill=(180, 36, 42))


def art_heat(dr, x, y, w, h):
    dr.rectangle((x, y, x + w, y + h), fill=(22, 32, 48))
    # A warming bar chart: the last bar breaks the 2C line.
    base = y + h * 0.84
    n = 9
    bw = w * 0.075
    gap = (w * 0.88 - n * bw) / (n - 1)
    heights = [0.20, 0.26, 0.22, 0.34, 0.30, 0.42, 0.38, 0.56, 0.68]
    for i, frac in enumerate(heights):
        bx = x + w * 0.06 + i * (bw + gap)
        bh = h * frac
        colour = (206, 132, 46) if i < 8 else (198, 44, 48)
        dr.rectangle((bx, base - bh, bx + bw, base), fill=colour)
    # The 2C threshold.
    ty = base - h * 0.50
    dr.line((x + w * 0.04, ty, x + w * 0.96, ty), fill=(120, 210, 220), width=2)
    dr.text((x + w * 0.06, ty - h * 0.16), "+2C", font=SRC_SM, fill=(120, 210, 220))
    dr.line((x + w * 0.04, base, x + w * 0.96, base), fill=(90, 104, 124), width=2)


ART = {
    "kyiv": art_kyiv,
    "boat": art_boat,
    "flags": art_flags,
    "un": art_un,
    "tanker": art_tanker,
    "capitol": art_capitol,
    "storm": art_storm,
    "sudan": art_sudan,
    "nato": art_nato,
    "space": art_space,
    "court": art_court,
    "heat": art_heat,
}


def cos(a):
    import math
    return math.cos(a)


def sin(a):
    import math
    return math.sin(a)


def draw_background(dr):
    for y in range(CANVAS):
        frac = y / CANVAS
        shade = (round(10 + 8 * frac), round(17 + 9 * frac), round(27 + 12 * frac))
        dr.line((0, y, CANVAS, y), fill=shade)
    for x in range(0, CANVAS, 40):
        dr.line((x, 0, x, CANVAS), fill=(17, 28, 41), width=1)


def draw_masthead(dr):
    dr.rectangle((0, 0, CANVAS, 8), fill=RED)
    dr.text((MARGIN, 18), "THURSDAY  /  ONE DAY  /  ONE IMAGE", font=DECK, fill=GOLD)
    dr.text((MARGIN - 3, 38), "3 DECEMBER 2026", font=DISPLAY, fill=PAPER)
    dr.text((CANVAS - MARGIN, 22), "12 SCENES", font=DECK, fill=RED, anchor="ra")
    dr.text((CANVAS - MARGIN, 40), "23 PLACES", font=DECK, fill=QUIET, anchor="ra")
    dr.text((CANVAS - MARGIN, 58), "10 FIELDS", font=DECK, fill=QUIET, anchor="ra")
    dr.text((CANVAS - MARGIN, 76), "25 STORIES", font=DECK, fill=GOLD, anchor="ra")
    dr.line((MARGIN, MAST_H, CANVAS - MARGIN, MAST_H), fill=BORDER, width=2)


def draw_not_today(dr):
    """The nearby stories that are NOT this day, so a reader cannot misdate them."""
    y = NOTE_TOP
    dr.rectangle((MARGIN, y, CANVAS - MARGIN, y + NOTE_H), fill=(52, 26, 30),
                 outline=(120, 54, 54), width=1)
    dr.text((MARGIN + 8, y + 7), "NOT 3 DECEMBER:", font=SRC, fill=(236, 150, 140))
    dr.text((MARGIN + 108, y + 7),
            "Kim reached Beijing 1 Dec  ·  Estonia shut its Russia border 1 Dec  "
            "·  The Kyiv strikes were reported overnight 2-3 Dec",
            font=SRC_SM, fill=(226, 196, 190))


def draw_card(dr, item, x, y):
    """One scene card: the picture, the region tag, the headline, the source."""
    w = CARD_W
    art_h = 74
    dr.rectangle((x, y, x + w, y + CARD_H), fill=PANEL, outline=BORDER, width=1)
    dr.rectangle((x, y + 10, x + 5, y + CARD_H - 10), fill=item["colour"])
    dr.rectangle((x + 6, y, x + w, y + art_h), fill=(18, 30, 46))
    ART[item["art"]](dr, x + 6, y, w - 6, art_h)
    number_disc(dr, x + 20, y + 18, item["no"], 12)
    bw = dr.textlength(item["badge"], font=SRC_SM) + 12
    dr.rectangle((x + w - bw - 5, y + art_h - 18, x + w - 5, y + art_h - 4), fill=RED)
    dr.text((x + w - bw - 5 + 6, y + art_h - 16), item["badge"], font=SRC_SM, fill=WHITE)

    ky = y + art_h + 7
    dr.text((x + 11, ky), item["kick"], font=KICK_SM, fill=item["colour"])
    dr.text((x + w - 11, ky), item["when"], font=SRC_SM, fill=FAINT, anchor="ra")
    ky += 13
    for line in wrap(dr, item["head"], HEAD, w - 22, 3):
        dr.text((x + 11, ky), line, font=HEAD, fill=PAPER)
        ky += 24
    for line in wrap(dr, item["body"], BODY_SM, w - 22, 2):
        dr.text((x + 11, ky), line, font=BODY_SM, fill=QUIET)
        ky += 13

    foot_y = y + CARD_H - 16
    chip_w = dr.textlength(item["status"], font=SRC_SM) + 12
    dr.text((x + 11, foot_y), fit(dr, item["src"], SRC_SM, w - 22 - chip_w), font=SRC_SM, fill=FAINT)
    status_chip(dr, x + w - 11 - chip_w, foot_y - 1, item["status"])


def draw_map(dr, x, y, w, h):
    """Natural Earth coastlines, equirectangular, with the story pins on top."""
    inner_x, inner_y = x + 8, y + 20
    inner_w, inner_h = w - 16, h - 34
    lat_top, lat_bot = 82.0, -56.0

    def project(lon, lat):
        lat = min(lat_top, max(lat_bot, lat))
        return (inner_x + (lon + 180.0) / 360.0 * inner_w,
                inner_y + (lat_top - lat) / (lat_top - lat_bot) * inner_h)

    dr.rectangle((x, y, x + w, y + h), fill=OCEAN)
    for ring in COAST:
        pts = [project(lon, lat) for lon, lat in ring]
        if len(pts) >= 3:
            dr.polygon(pts, fill=LAND)

    # Small nudges so neighbouring pins stay legible.
    nudge = {1: (0, -14), 10: (-13, 4), 4: (-20, 6), 13: (15, 4), 8: (8, -12),
             9: (-12, 14), 7: (-9, -7)}
    for i, (name, lon, lat) in enumerate(PINS, start=1):
        if i == 12:
            continue
        px, py = project(lon, lat)
        dx, dy = nudge.get(i, (0, 0))
        px += dx
        py += dy
        dr.ellipse((px - 10, py - 10, px + 10, py + 10), fill=RED, outline=WHITE, width=2)
        tw = dr.textlength(str(i), font=NUM_SM)
        dr.text((px - tw / 2, py - 6), str(i), font=NUM_SM, fill=WHITE)

    # Pin 12 is the Clipper's Earth flyby, so it sits over the Pacific with an orbit arc.
    sx, sy = x + w - 54, y + h - 44
    dr.arc((sx - 32, sy - 22, sx + 28, sy + 20), 200, 340, fill=(90, 108, 130), width=2)
    dr.ellipse((sx - 19, sy - 10, sx - 8, sy + 1), fill=GOLD, outline=WHITE, width=1)
    dr.ellipse((sx - 16, sy - 7, sx - 11, sy - 2), fill=WHITE)
    dr.ellipse((sx - 10, sy - 10, sx + 10, sy + 10), fill=RED, outline=WHITE, width=2)
    tw = dr.textlength("12", font=NUM_SM)
    dr.text((sx - tw / 2, sy - 6), "12", font=NUM_SM, fill=WHITE)

    dr.text((x + 10, y + 6), "THE DAY ON THE MAP", font=KICK, fill=PAPER)
    dr.text((x + w - 10, y + 6), "12 PINS", font=KICK_SM, fill=GOLD, anchor="ra")
    dr.text((x + 10, y + h - 13),
            "Pin 12 is the Clipper's flyby.",
            font=SRC_SM, fill=QUIET)


def draw_list(dr, x, y, w, h):
    """One column of one-line items: number, place, headline, outlet.

    The place is a short caps tag so a reader can see where a story happened
    without reading the map beside it, and one column keeps the headline whole.
    """
    head_h = 18
    row_h = (h - head_h - 2) / len(LIST_ITEMS)
    list_font = font("Georgia Bold.ttf", 13)
    dr.text((x, y), "13 MORE STORIES", font=KICK, fill=GOLD)
    cy = y + head_h
    for n, (place, head, outlet) in enumerate(LIST_ITEMS, start=14):
        dr.text((x, cy), str(n), font=NUM_SM, fill=RED)
        pw = dr.textlength(place, font=SRC_SM)
        dr.text((x + 18, cy + 2), place, font=SRC_SM, fill=GOLD)
        tw = dr.textlength(head, font=list_font)
        dr.text((x + 26 + pw, cy - 1), head, font=list_font, fill=PAPER)
        dr.text((x + 32 + pw + tw, cy + 2), "(" + outlet + ")", font=SRC_SM, fill=FAINT)
        cy += row_h


def draw_numbers(dr, x, y, w, h):
    """The day in a few large numbers, so scale reads without reading a headline."""
    dr.text((x, y), "THE DAY IN NUMBERS", font=KICK, fill=GOLD)
    value_font = font("Arial Black.ttf", 26)
    label_font = font("Arial Bold.ttf", 11)
    numbers = [
        ("24", "killed in Ukraine"),
        ("224", "dead off Mauritania"),
        ("96", "Brent crude, dollars"),
        ("850+", "drones downed overnight"),
    ]
    row_h = (h - 22) / len(numbers)
    cy = y + 22
    for value, label in numbers:
        dr.text((x, cy), value, font=value_font, fill=PAPER)
        for j, line in enumerate(wrap(dr, label, label_font, w, 2)):
            dr.text((x, cy + 29 + j * 13), line, font=label_font, fill=QUIET)
        cy += row_h

def main():
    # The band budget is a contract: no band may overlap the next one.
    assert (CARDS_TOP + 3 * CARD_H + 2 * SMALL_GAP) <= MAP_TOP, \
        "the cards run into the map"
    assert MAP_TOP + MAP_H <= CANVAS, "the map runs off the canvas"

    im = Image.new("RGB", (CANVAS, CANVAS), NIGHT)
    dr = ImageDraw.Draw(im)
    draw_background(dr)
    draw_masthead(dr)
    draw_not_today(dr)

    cards = LEADS + SECOND
    for i, item in enumerate(cards):
        col, row = i % 4, i // 4
        x = MARGIN + col * (CARD_W + 9)
        y = CARDS_TOP + row * (CARD_H + SMALL_GAP)
        draw_card(dr, item, x, y)

    draw_map(dr, MARGIN, MAP_TOP, MAP_W, MAP_H)
    draw_list(dr, LIST_X, MAP_TOP + 2, LIST_W, MAP_H - 4)
    draw_numbers(dr, NUM_X, MAP_TOP + 2, NUM_W, MAP_H - 4)

    out = Path(__file__).resolve().parent / "entry.png"
    im.save(out, "PNG", optimize=True)
    print(f"wrote {out} {im.size} {out.stat().st_size} bytes")


if __name__ == "__main__":
    main()
