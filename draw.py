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
PANEL_HI = (24, 38, 55)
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
HEAD = font("Arial Bold.ttf", 16)
HEAD_SM = font("Arial Bold.ttf", 14)
BODY = font("Arial.ttf", 12)
BODY_SM = font("Arial.ttf", 11)
KICK = font("Arial Bold.ttf", 11)
KICK_SM = font("Arial Bold.ttf", 9)
SRC = font("Arial Bold.ttf", 9)
SRC_SM = font("Arial Bold.ttf", 8)
NUM = font("Arial Bold.ttf", 13)
NUM_SM = font("Arial Bold.ttf", 9)

# ── Band budget ──────────────────────────────────────────────────────────
# 0-8      the red rule at the very top
# 8-118    the masthead: kicker, the date in large type, the day in one line
# 118-176  the timeline of the day, hour by hour in UTC
# 184-380  the three lead scene cards
# 390-628  the ten smaller scene cards, five across in two rows
# 634-828  the world map on the left, the remaining headlines on the right
# 834-1024 the closing band: what this day was, and what it was not
MAST_H = 118
TIMELINE_TOP, TIMELINE_H = 118, 58
CARDS_TOP = 184
CARDS_H = 444
MAP_TOP = 634
MAP_H = 194
FOOT_TOP = 834

CARD_W = (CANVAS - 2 * MARGIN - 2 * 10) / 3
CARD_H = 196
SMALL_W = (CANVAS - 2 * MARGIN - 4 * 9) / 5
SMALL_H = 114
SMALL_ROW2 = CARDS_TOP + CARD_H + 10
SMALL_GAP = 10

MAP_W = 400
LIST_X = MARGIN + MAP_W + 14
LIST_W = CANVAS - MARGIN - LIST_X
STATUS_COLOURS = {
    "OFFICIAL": (32, 96, 62),
    "CONFIRMED": (34, 66, 122),
    "REPORTED": (150, 100, 28),
    "CLAIM": (176, 32, 28),
}

# ── Content ──────────────────────────────────────────────────────────────
LEADS = [
    dict(no=1, kick="EUROPE / WAR", colour=RED, art="kyiv",
         head="Russian strikes kill at least 25 across Ukraine",
         body="Daylight missiles and drones hit the German embassy in Kyiv and a "
              "Kharkiv bus terminal.",
         src="BBC / REUTERS / DW", badge="25 KILLED", status="CONFIRMED"),
    dict(no=2, kick="AFRICA / MIGRATION", colour=VIOLET, art="boat",
         head="Boat sinks off Mauritania: 224 dead, 171 saved",
         body="The boat left Bargny in Senegal with some 300 people aboard.",
         src="BBC / AFP / EURONEWS", badge="224 DEAD", status="OFFICIAL"),
    dict(no=3, kick="EAST ASIA / DIPLOMACY", colour=GREEN, art="flags",
         head="Kim ends Beijing visit; Xi and Kim pledge closer ties",
         body="Kim Jong Un closed his first state visit to China in 15 years.",
         src="REUTERS / KYODO / DW", badge="STATE VISIT", status="CONFIRMED"),
]

SECOND = [
    dict(no=4, kick="MIDDLE EAST / ENERGY", colour=BLUE, art="tanker",
         head="Tanker mine hits claimed; Brent tops $96",
         body="The Guards say tankers were struck in the strait.",
         src="REUTERS / IRIB", badge="$96", status="CLAIM"),
    dict(no=5, kick="N. AMERICA / TECH", colour=GOLD, art="capitol",
         head="Nvidia's Huang faces 12 hours of questions",
         body="A House hearing probed chip export controls.",
         src="REUTERS / CNBC", badge="12 HOURS", status="REPORTED"),
    dict(no=6, kick="N. AMERICA / LAW", colour=ORANGE, art="gavel",
         head="Judge pauses Fort Hood execution",
         body="The order came hours before the shooting.",
         src="BBC / DW", badge="PAUSED", status="REPORTED"),
    dict(no=7, kick="N. AMERICA / WEATHER", colour=TEAL, art="storm",
         head="Storm floods roads in Southern California",
         body="Rain swamped roads; mudslides closed highways.",
         src="AP / LA TIMES", badge="20,000+", status="REPORTED"),
    dict(no=8, kick="MIDDLE EAST / LAW", colour=RED, art="un",
         head="UN finds grounds for war crimes",
         body="It names Israel and Hezbollah both.",
         src="OHCHR / CNN", badge="UN REPORT", status="OFFICIAL"),
    dict(no=9, kick="AFRICA / WAR", colour=GREEN, art="sudan",
         head="Blue Nile fighting in Sudan worsens",
         body="The UN says fighting along the river has grown.",
         src="UN NEWS / XINHUA", badge="BLUE NILE", status="OFFICIAL"),
    dict(no=10, kick="EUROPE / DEFENCE", colour=BLUE, art="nato",
         head="NATO ministers meet in Brussels",
         body="Rubio warned the war could spread.",
         src="GUARDIAN / REUTERS", badge="MINISTERS", status="REPORTED"),
    dict(no=11, kick="N. AMERICA / DISASTER", colour=ORANGE, art="quake",
         head="Third quake in three days shakes Mexico",
         body="Tremor was felt in the capital.",
         src="CNN", badge="3 IN 3 DAYS", status="REPORTED"),
    dict(no=12, kick="SPACE / SCIENCE", colour=VIOLET, art="space",
         head="Europa Clipper flies by Earth tonight",
         body="A gravity assist on the way to Jupiter.",
         src="NASA / JPL", badge="TONIGHT", status="OFFICIAL"),
    dict(no=13, kick="ASIA / DIPLOMACY", colour=GOLD, art="gate",
         head="India and Bangladesh open border talks",
         body="Delegates met in New Delhi.",
         src="ANI / BDNAWS24", badge="TALKS", status="REPORTED"),
]

# The day as a timeline, in UTC. Each entry is when it was reported.
TIMELINE = [
    ("OVERNIGHT", "Russia drones downed", "918 drones"),
    ("EARLY", "Kim ends Beijing visit", "state visit ends"),
    ("MORNING", "Clipper reaches Earth", "flyby, 20:14 UTC"),
    ("MORNING", "NATO ministers meet", "Brussels"),
    ("DAYTIME", "Salvadoran troops out", "hardline exit"),
    ("EVENING", "Hormuz tanker hit", "Brent $96"),
]

# The remaining sourced stories: place, headline, outlet.
# The place is a short tag so the headline keeps the room it needs.
LIST_ITEMS = [
    ("KYIV", "Kharkiv bus terminal strike kills six", "REUTERS"),
    ("BERLIN", "Germany rejects downing missiles", "GUARDIAN"),
    ("US", "Rubio warns the war could spread", "GUARDIAN"),
    ("MOSCOW", "Russia says 850+ drones downed", "AL JAZEERA"),
    ("POLAND", "Poland accuses Russia of death squads", "FOX"),
    ("ESTONIA", "Simulation: Russia gains ground", "GUARDIAN"),
    ("ISRAEL", "Six settler outposts demolished", "ANEWZ"),
    ("US", "Trump rules out an Iran deal", "XINHUA"),
    ("TURKEY", "Erdogan urges peace in the Iran war", "ANEWS"),
    ("SAUDI", "Saudi and Qatar deepen defence", "GULF NEWS"),
    ("VENEZUELA", "Interim president pardons protesters", "AP"),
    ("BRAZIL", "Brazil and Venezuela restart talks", "REUTERS"),
    ("KOREA", "Central bank sees 2.4% growth", "REUTERS"),
    ("INDIA", "Exports surge as tariff hopes fade", "REUTERS"),
    ("CHINA", "Eases rare earth export controls", "REUTERS"),
    ("PAKISTAN", "Three children killed in a blast", "AFP"),
    ("PHILIPPINES", "The factory slump deepens", "INTELLINEWS"),
    ("INDONESIA", "Five-point industry strategy", "ISEAS"),
    ("AUSTRALIA", "Rare earths deal stirs China row", "REUTERS"),
    ("MLB", "Owners lock out players again", "CBS SPORTS"),
    ("SOMALIA", "US troops strike the Islamic State", "REUTERS"),
    ("SUDAN", "The UAE quit the Quad with the US", "REUTERS"),
    ("MARKETS", "Dollar near a 21-month high", "REUTERS"),
    ("MARKETS", "Global stocks mixed on AI", "BLOOMBERG"),
    ("US", "The US says China tested a space weapon", "BBC"),
    ("OXFORD", "\"Slopaganda\" is the Word of the Year", "OXFORD"),
    ("NASA", "Tracks Kelvin waves off California", "NASA"),
    ("FAA", "Chief blames contractors for the outage", "NPR"),
]

# The thirteen pictured stories, in story order, as lon/lat.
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
    ("NEW DELHI", 77.2, 28.6),     # 13 India-Bangladesh talks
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


def art_gavel(dr, x, y, w, h):
    dr.rectangle((x, y, x + w, y + h * 0.72), fill=(214, 206, 190))
    dr.rectangle((x + w * 0.10, y + h * 0.22, x + w * 0.90, y + h * 0.72), fill=(232, 226, 212))
    for i in range(4):
        cx = x + w * (0.16 + i * 0.19)
        dr.rectangle((cx, y + h * 0.28, cx + w * 0.09, y + h * 0.72), fill=(96, 92, 86))
    gx, gy = x + w * 0.30, y + h * 0.32
    dr.polygon([(gx, gy), (gx + w * 0.30, gy - h * 0.16), (gx + w * 0.36, gy - h * 0.04),
                (gx + w * 0.06, gy + h * 0.12)], fill=(112, 78, 48))
    dr.rectangle((gx + w * 0.02, gy - h * 0.06, gx + w * 0.16, gy + h * 0.14), fill=(84, 58, 36))
    px, py = x + w * 0.78, y + h * 0.60
    dr.ellipse((px - w * 0.11, py - w * 0.11, px + w * 0.11, py + w * 0.11), fill=RED)
    dr.rectangle((px - w * 0.06, py - w * 0.07, px - w * 0.02, py + w * 0.07), fill=WHITE)
    dr.rectangle((px + w * 0.02, py - w * 0.07, px + w * 0.06, py + w * 0.07), fill=WHITE)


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


def art_quake(dr, x, y, w, h):
    dr.rectangle((x, y, x + w, y + h * 0.70), fill=(206, 190, 168))
    bx = x + w * 0.16
    dr.polygon([(bx, y + h * 0.70), (bx, y + h * 0.24), (x + w * 0.52, y + h * 0.30),
                (x + w * 0.52, y + h * 0.70)], fill=(226, 216, 198))
    dr.polygon([(x + w * 0.46, y + h * 0.30), (x + w * 0.52, y + h * 0.30),
                (x + w * 0.50, y + h * 0.70), (x + w * 0.44, y + h * 0.70)],
               fill=(198, 186, 166))
    dr.rectangle((x, y + h * 0.70, x + w, y + h), fill=(170, 146, 118))
    dr.line([(x, y + h * 0.74), (x + w * 0.22, y + h * 0.78), (x + w * 0.34, y + h * 0.70),
             (x + w * 0.48, y + h * 0.82), (x + w * 0.62, y + h * 0.74),
             (x + w * 0.78, y + h * 0.84), (x + w, y + h * 0.78)],
            fill=(86, 62, 44), width=3)
    for i in range(3):
        dr.ellipse((x + w * (0.60 + i * 0.10), y + h * (0.10 + i * 0.05),
                    x + w * (0.76 + i * 0.10), y + h * (0.26 + i * 0.05)),
                   fill=(206, 192, 172))
    sx = x + w * 0.06
    dr.line([(sx, y + h * 0.30), (sx + w * 0.04, y + h * 0.24), (sx, y + h * 0.18),
             (sx + w * 0.05, y + h * 0.10)], fill=RED, width=2)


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


def art_gate(dr, x, y, w, h):
    dr.rectangle((x, y, x + w, y + h * 0.66), fill=(178, 206, 228))
    dr.rectangle((x, y + h * 0.66, x + w, y + h), fill=(198, 190, 172))
    for px in (0.24, 0.72):
        dr.rectangle((x + w * px, y + h * 0.22, x + w * (px + 0.05), y + h * 0.68), fill=(226, 218, 200))
    dr.rectangle((x + w * 0.22, y + h * 0.20, x + w * 0.79, y + h * 0.26), fill=(238, 232, 216))
    dr.rectangle((x + w * 0.30, y + h * 0.20, x + w * 0.71, y + h * 0.26), fill=(196, 74, 56))
    dr.rectangle((x + w * 0.14, y + h * 0.40, x + w * 0.30, y + h * 0.56), fill=(206, 148, 48))
    dr.rectangle((x + w * 0.14, y + h * 0.48, x + w * 0.30, y + h * 0.56), fill=WHITE)
    dr.rectangle((x + w * 0.14, y + h * 0.56, x + w * 0.30, y + h * 0.62), fill=(46, 118, 66))
    dr.rectangle((x + w * 0.72, y + h * 0.40, x + w * 0.88, y + h * 0.56), fill=(26, 116, 62))
    dr.rectangle((x + w * 0.72, y + h * 0.48, x + w * 0.88, y + h * 0.56), fill=(190, 34, 40))
    for fx in (0.44, 0.58):
        dr.ellipse((x + w * fx - w * 0.04, y + h * 0.56, x + w * fx + w * 0.04, y + h * 0.64),
                   fill=(214, 160, 122))
    dr.rectangle((x + w * 0.46, y + h * 0.64, x + w * 0.56, y + h * 0.80), fill=(70, 74, 92))
    dr.rectangle((x + w * 0.42, y + h * 0.80, x + w * 0.60, y + h * 0.84), fill=(120, 78, 54))


ART = {
    "kyiv": art_kyiv,
    "boat": art_boat,
    "flags": art_flags,
    "un": art_un,
    "tanker": art_tanker,
    "capitol": art_capitol,
    "gavel": art_gavel,
    "storm": art_storm,
    "sudan": art_sudan,
    "nato": art_nato,
    "quake": art_quake,
    "space": art_space,
    "gate": art_gate,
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
    dr.text((MARGIN, 22), "THURSDAY  /  ONE DAY  /  ONE IMAGE", font=DECK, fill=GOLD)
    dr.text((MARGIN - 3, 44), "3 DECEMBER 2026", font=DISPLAY, fill=PAPER)
    dr.text((MARGIN, 100), "THE WORLD'S NEWS OF THE DAY, AS REPORTED  /  13 SCENES  /  12 REGIONS",
            font=KICK, fill=QUIET)
    dr.line((MARGIN, MAST_H, CANVAS - MARGIN, MAST_H), fill=BORDER, width=2)


def draw_timeline(dr):
    """The day in UTC, as a row of hours with the stories that landed on them."""
    y = TIMELINE_TOP
    dr.rectangle((MARGIN, y, CANVAS - MARGIN, y + TIMELINE_H), fill=PANEL, outline=BORDER, width=1)
    dr.text((MARGIN + 10, y + 6), "THE DAY, HOUR BY HOUR", font=KICK_SM, fill=GOLD)

    hours = ["00:00", "04:00", "08:00", "12:00", "16:00", "20:00"]
    slot = (CANVAS - 2 * MARGIN - 20) / 6
    for i, hour in enumerate(hours):
        hx = MARGIN + 10 + i * slot
        dr.text((hx, y + 20), hour, font=SRC, fill=FAINT)
        if i:
            dr.line((hx - 8, y + 21, hx - 8, y + TIMELINE_H - 6), fill=BORDER, width=1)

    for i, (when, what, note) in enumerate(TIMELINE):
        hx = MARGIN + 10 + i * slot
        dr.ellipse((hx - 4, y + 33, hx + 4, y + 41), fill=RED)
        dr.text((hx + 10, y + 31), when, font=SRC, fill=GOLD)
        dr.text((hx + 10, y + 40), fit(dr, what, SRC_SM, slot - 14), font=SRC_SM, fill=PAPER)


def draw_lead(dr, idx, x):
    item = LEADS[idx]
    w = CARD_W
    y = CARDS_TOP
    art_h = 86
    dr.rectangle((x, y, x + w, y + CARD_H), fill=PANEL, outline=BORDER, width=2)
    dr.rectangle((x, y + 10, x + 5, y + CARD_H - 10), fill=item["colour"])
    dr.rectangle((x + 6, y, x + w, y + art_h), fill=(18, 30, 46))
    ART[item["art"]](dr, x + 6, y, w - 6, art_h)
    number_disc(dr, x + 22, y + 20, item["no"], 13)
    bw = dr.textlength(item["badge"], font=SRC) + 14
    dr.rectangle((x + w - bw - 6, y + art_h - 20, x + w - 6, y + art_h - 4), fill=RED)
    dr.text((x + w - bw - 6 + 7, y + art_h - 17), item["badge"], font=SRC, fill=WHITE)

    ky = y + art_h + 8
    dr.text((x + 12, ky), item["kick"], font=KICK_SM, fill=item["colour"])
    ky += 13
    for line in wrap(dr, item["head"], HEAD, w - 24, 3):
        dr.text((x + 12, ky), line, font=HEAD, fill=PAPER)
        ky += 19
    for line in wrap(dr, item["body"], BODY_SM, w - 24, 2):
        dr.text((x + 12, ky), line, font=BODY_SM, fill=QUIET)
        ky += 13

    foot_y = y + CARD_H - 17
    chip_w = dr.textlength(item["status"], font=SRC_SM) + 12
    dr.text((x + 12, foot_y), fit(dr, item["src"], SRC_SM, w - 24 - chip_w), font=SRC_SM, fill=FAINT)
    status_chip(dr, x + w - 12 - chip_w, foot_y - 1, item["status"])


def draw_second(dr, idx, x, y):
    item = SECOND[idx]
    w = SMALL_W
    art_h = 34
    dr.rectangle((x, y, x + w, y + SMALL_H), fill=PANEL, outline=BORDER, width=1)
    dr.rectangle((x, y, x + w, y + art_h), fill=(18, 30, 46))
    ART[item["art"]](dr, x, y, w, art_h)
    dr.rectangle((x, y + art_h, x + w, y + art_h + 2), fill=item["colour"])
    number_disc(dr, x + 13, y + 13, item["no"], 10)
    bw = dr.textlength(item["badge"], font=SRC_SM) + 10
    dr.rectangle((x + w - bw - 4, y + art_h - 14, x + w - 4, y + art_h - 3), fill=RED)
    dr.text((x + w - bw - 4 + 5, y + art_h - 12), item["badge"], font=SRC_SM, fill=WHITE)

    ky = y + art_h + 5
    dr.text((x + 6, ky), item["kick"], font=KICK_SM, fill=item["colour"])
    ky += 11
    for line in wrap(dr, item["head"], HEAD_SM, w - 12, 2):
        dr.text((x + 6, ky), line, font=HEAD_SM, fill=PAPER)
        ky += 16
    for line in wrap(dr, item["body"], BODY_SM, w - 12, 1):
        dr.text((x + 6, ky), line, font=BODY_SM, fill=QUIET)
        ky += 11

    foot_y = y + SMALL_H - 14
    chip_w = dr.textlength(item["status"], font=SRC_SM) + 12
    dr.text((x + 6, foot_y), fit(dr, item["src"], SRC_SM, w - 16 - chip_w), font=SRC_SM, fill=FAINT)
    status_chip(dr, x + w - 6 - chip_w, foot_y - 1, item["status"])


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
    dr.text((x + w - 10, y + 6), "13 PINS", font=KICK_SM, fill=GOLD, anchor="ra")
    dr.text((x + 10, y + h - 14),
            "Pins mark the pictured stories. Pin 12 is the Clipper's flyby.",
            font=SRC_SM, fill=QUIET)


def draw_list(dr, x, y, w, h):
    """Two columns of one-line items: number, place, headline, outlet."""
    cols = 2
    col_w = (w - 10) / cols
    per = (len(LIST_ITEMS) + cols - 1) // cols
    row_h = (h - 4) / per
    list_font = font("Arial.ttf", 10)
    tag_font = font("Arial Bold.ttf", 8)
    for c in range(cols):
        cx = x + c * (col_w + 10)
        cy = y
        for n, (place, head, outlet) in enumerate(
                LIST_ITEMS[c * per:(c + 1) * per], start=14 + c * per):
            dr.text((cx, cy), str(n), font=NUM_SM, fill=RED)
            tag = fit(dr, place, tag_font, 50)
            dr.text((cx + 15, cy), tag, font=tag_font, fill=QUIET)
            tw = dr.textlength(tag, font=tag_font)
            ow = dr.textlength(" (" + outlet + ")", font=SRC_SM)
            outlet_x = cx + col_w - 2 - ow
            dr.text((cx + 18 + tw, cy),
                    fit(dr, head, list_font, outlet_x - cx - 21 - tw), font=list_font, fill=PAPER)
            dr.text((outlet_x, cy + 1), "(" + outlet + ")", font=SRC_SM, fill=FAINT)
            cy += row_h

def draw_footer(dr):
    y = FOOT_TOP
    dr.rectangle((0, y, CANVAS, CANVAS), fill=PANEL_HI)
    dr.rectangle((0, y, CANVAS, y + 3), fill=RED)
    dr.text((MARGIN, y + 14), "THIS IS 3 DECEMBER 2026", font=DECK, fill=GOLD)
    dr.text((MARGIN, y + 36),
            "Every story above happened, or was first reported, on Thursday 3 December 2026, "
            "in any time zone.", font=BODY_SM, fill=PAPER)
    dr.text((MARGIN, y + 54),
            "It is not 1 December: Russia's border incident and Kim's arrival in Beijing "
            "were on 1 December, a day earlier.", font=BODY_SM, fill=QUIET)
    dr.text((MARGIN, y + 76),
            "Scenes are drawn, not photographs. Counts of killed, prices and figures are as "
            "reported on the day.", font=BODY_SM, fill=QUIET)
    dr.text((MARGIN, y + 94),
            "OFFICIAL · CONFIRMED · REPORTED · CLAIM · A SOURCE ON EVERY ITEM",
            font=SRC, fill=FAINT)

    dr.text((CANVAS - MARGIN, y + 14), "41 STORIES · 13 SCENES · 28 MORE", font=DECK,
            fill=RED, anchor="ra")
    dr.text((CANVAS - MARGIN, y + 36), "Reuters · BBC · AP · AFP · NASA · UN",
            font=BODY_SM, fill=PAPER, anchor="ra")
    dr.text((CANVAS - MARGIN, y + 54), "13 drawn scenes", font=BODY_SM, fill=QUIET, anchor="ra")
    dr.text((CANVAS - MARGIN, y + 76), "12 regions · 6 fields", font=BODY_SM, fill=QUIET,
            anchor="ra")
    dr.text((CANVAS - MARGIN, y + 94), "1 December 2026 is not this day",
            font=SRC, fill=FAINT, anchor="ra")

    # The day in numbers, so a reader gets the scale without reading a headline.
    band_y = y + 112
    dr.line((MARGIN, band_y, CANVAS - MARGIN, band_y), fill=BORDER, width=1)
    dr.text((MARGIN, band_y + 8), "THE DAY IN NUMBERS", font=KICK, fill=GOLD)

    numbers = [
        ("25", "killed in Ukraine"),
        ("224", "dead off Mauritania"),
        ("918", "Russian drones downed"),
        ("96", "Brent crude, dollars"),
        ("20k+", "tents flooded in Gaza"),
        ("850+", "drones downed overnight"),
        ("3", "quakes in three days in Mexico"),
        ("10th", "MLB work stoppage"),
    ]
    col_w = (CANVAS - 2 * MARGIN) / len(numbers)
    value_font = font("Arial Black.ttf", 22)
    for i, (value, label) in enumerate(numbers):
        nx = MARGIN + i * col_w
        dr.text((nx, band_y + 26), value, font=value_font, fill=PAPER)
        for j, line in enumerate(wrap(dr, label, SRC_SM, col_w - 14, 2)):
            dr.text((nx, band_y + 54 + j * 10), line, font=SRC_SM, fill=QUIET)


def main():
    # The band budget is a contract: no band may overlap the next one.
    assert SMALL_ROW2 + SMALL_H + SMALL_GAP <= MAP_TOP, "small cards run into the map"
    assert MAP_TOP + MAP_H <= FOOT_TOP, "the map runs into the footer"
    assert FOOT_TOP + 190 <= CANVAS, "the footer runs off the canvas"

    im = Image.new("RGB", (CANVAS, CANVAS), NIGHT)
    dr = ImageDraw.Draw(im)
    draw_background(dr)
    draw_masthead(dr)
    draw_timeline(dr)

    for i in range(3):
        draw_lead(dr, i, MARGIN + i * (CARD_W + 10))
    for i in range(10):
        col, row = i % 5, i // 5
        x = MARGIN + col * (SMALL_W + 9)
        y = SMALL_ROW2 + row * (SMALL_H + SMALL_GAP)
        draw_second(dr, i, x, y)

    draw_map(dr, MARGIN, MAP_TOP, MAP_W, MAP_H)
    draw_list(dr, LIST_X, MAP_TOP + 2, LIST_W, MAP_H - 4)

    draw_footer(dr)

    out = Path(__file__).resolve().parent / "entry.png"
    im.save(out, "PNG", optimize=True)
    print(f"wrote {out} {im.size} {out.stat().st_size} bytes")


if __name__ == "__main__":
    main()
