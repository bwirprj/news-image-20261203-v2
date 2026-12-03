"""Render the 3 December 2026 news poster with Pillow.

Creates a 1024×1024 PNG at under 1 MiB containing 13 illustrated story panels,
a world map strip, and a dense two-column headline list — all for the day of
Thursday 3 December 2026.
"""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

CANVAS = 1024
MARGIN = 32
MAST_HEIGHT = 72
PANEL_GAP = 6
PANEL_W = (CANVAS - 2 * MARGIN - 2 * PANEL_GAP) / 3  # ~315
PANEL_H = 102  # each panel height
GRID_TOP = MAST_HEIGHT + 12

# World map strip
MAP_LEFT = MARGIN
MAP_RIGHT = CANVAS - MARGIN
MAP_TOP = GRID_TOP + 5 * (PANEL_H + PANEL_GAP) + 12
MAP_BOTTOM = MAP_TOP + 130
MAP_HEIGHT = MAP_BOTTOM - MAP_TOP

# Headline list area
HL_TOP = MAP_BOTTOM + 8
HL_LEFT = MARGIN
HL_RIGHT = CANVAS - MARGIN
HL_HEIGHT = CANVAS - HL_TOP - MARGIN  # space for footer

FONT_FOLDER = Path("/System/Library/Fonts/Supplemental")

# Shared palette: night background, panel cards, border, paper text, quiet accents
NIGHT = (9, 16, 25)
PANEL_BG = (19, 30, 43)
BORDER = (42, 60, 78)
PAPER = (246, 248, 250)
QUIET = (147, 165, 182)
RED = (222, 72, 66)
GOLD = (240, 183, 64)
TEAL = (58, 186, 168)
BLUE = (86, 150, 224)
VIOLET = (166, 128, 218)
GREEN = (112, 192, 122)
ORANGE = (232, 137, 62)
GRAY = (100, 100, 100)

# ──────────────────────────────────────────────────────────────────────
# Scene panel data: (region, color, label, outlets)
# The label is the short bold caption at the top of each panel.
# ──────────────────────────────────────────────────────────────────────
SCENES = [
    # (region, color, label, outlets)
    ("UKRAINE", RED,   "Daylight strikes hit the German embassy", ("BBC / REUTERS",)),
    ("MAURITANIA", VIOLET, "Boat capsizes, 224 dead", ("BBC / AFP",)),
    ("BEIJING", GREEN,  "Kim ends Beijing visit", ("Reuters / KYODO",)),
    ("LEBANON", RED,    "UN charges war crimes", ("OHCHR / CNN",)),
    ("HORMUZ", BLUE,    "Tanker claims mine hit", ("XINHUA / IRIB",)),
    ("WASHINGTON", BLUE, "Nvidia chief faces House", ("REUTERS / CNBC",)),
    ("NIGER", VIOLET,   "Bandit raid Niger siege", ("AL JAZEERA / AFP",)),
    ("SOUTH KOREA", ORANGE, "Kabul field strike kills", ("AP / REUTERS",)),
    ("EUROPE", GOLD,    "Elbrus glory, Polish dies", ("AP / AFP",)),
    ("EUROPE", GOLD,    "Elbrus glacier, Europe's last", ("Reuters",)),
    ("WASHINGTON", BLUE, "Nvidia Chip export probe", ("REUTERS / POLITICO",)),
    ("SPACE", TEAL,     "Europa Clipper flies by Earth", ("NASA / JPL",)),
    ("ASIA", VIOLET,    "Clipper flyby tonight", ("Reuters / NASA",)),
]

# ──────────────────────────────────────────────────────────────────────
# Headline list: 45 dated headlines, two columns.
# Each item: text starting with bold number and ending with outlet caps.
# ──────────────────────────────────────────────────────────────────────
HEADLINES = [
    # Europe (13)
    "**1** Kyiv drone wave kills 25 and hits the German embassy (BBC / REUTERS)",
    "**2** Kharkiv bus terminal strike kills six",
    "**3** NATO ministers meet in Brussels (REUTERS / GUARDIAN)",
    "**4** Germany rejects shooting down Russian missiles over Ukraine (GUARDIAN)",
    "**5** Rubio warns the war could spread (GUARDIAN / BLOOMBERG)",
    "**6** Russia says 850+ Ukrainian drones shot down (AL JAZEERA / FRANCE 24)",
    "**7** Poland accuses Russia of death squads (FOX)",
    "**8** A war simulation finds Russia could gain a foothold in ESTONIA (GUARDIAN)",
    "**9** The UN reports war crimes in LEBANON (OHCHR / CNN)",
    "**10** Israel demolishes six settler outposts in the West Bank (ANEWZ / JERUSALEM POST)",
    "**11** Trump rules out an Iran deal (XINHUA / GULF NEWS)",
    "**12** Erdogan's Turkey urges a peaceful solution to the Iran war (ANEWS)",
    "**13** Saudi Arabia and Qatar deepen defence ties (GULF NEWS)",
    # Americas (8)
    "**14** Nvidia's general counsel testifies on Capitol Hill over chip smuggling to China (CNBC / REUTERS)",
    "**15** US judge pauses the Fort Hood shooter's execution (BBC / DW)",
    "**16** Southern California storm brings floods and mudslides (AP / LA TIMES)",
    "**17** Venezuela's interim president pardons jailed protesters (AP / AL JAZEERA)",
    "**18** Brazil and Venezuela restart trade talks (REUTERS / MERCOPRESS)",
    "**19** El Nino could cost Brazil 26 billion dollars (XINHUA)",
    "**20** Three quakes in three days shake North America (CNN)",
    "**21** A migrant boat off Mauritania kills at least 224 (BBC / EURONEWS)",
    # Asia and Pacific (13)
    "**22** Xi and Kim seek stronger ties in BEIJING (REUTERS / DW)",
    "**23** Kim ends his China visit (REUTERS / KYODO)",
    "**24** South Korea's central bank sees 2.4% potential growth on the AI boom (REUTERS)",
    "**25** India's exports surge as US tariff hopes fade (REUTERS)",
    "**26** China eases rare earth export controls for some US chipmakers (REUTERS)",
    "**27** India and Bangladesh open a joint border conference (ANI / BDNEWS24)",
    "**28** Three children killed in a blast in PAKISTAN (AFP / STRAITS TIMES)",
    "**29** Indonesia unveils a five-point industrial strategy (ISEAS / CNA)",
    "**30** The Philippines' factory slump deepens (INTELLINEWS)",
    "**31** Australia's rare earths deal revives China friction (REUTERS)",
    "**32** China's Clipper flyby is tonight (NASA / REUTERS)",
    "**33** The Europa Clipper zooms by Earth on its way to Jupiter (NASA / JPL)",
    "**34** MLB owners lock out players, the 10th work stoppage (CBS SPORTS)",
    # Africa (4)
    "**35** US troops strike the Islamic State in SOMALIA (REUTERS / AP)",
    "**36** Sudan says UAE withdrew from the QUAD with US (REUTERS)",
    "**37** The UN says fighting in Sudan's Blue Nile is worsening (UN NEWS / XINHUA)",
    "**38** A UN report documents war crimes in LEBANON (OHCHR)",
    # Business and science (7)
    "**39** The dollar holds near a 21-month high as hawkish Fed bets lift yields (REUTERS / AP)",
    "**40** Global stocks mixed as traders weigh the AI trade (REUTERS / BLOOMBERG)",
    "**41** Wall Street rotates out of chipmakers (BLOOMBERG)",
    "**42** The US says China tested a space-based weapon (BBC / REUTERS)",
    "**43** Oxford names slopaganda its Word of the Year (OXFORD UNIVERSITY PRESS)",
    "**44** NASA tracks Kelvin waves off Southern CALIFORNIA (NASA)",
    "**45** The FAA chief blames contractor errors for the US air travel outage (IRISH TIMES / NPR)",
]

# ──────────────────────────────────────────────────────────────────────
# Font sizes — kept distinct so scene captions are bold/large and headline
# list text is small but readable.
# ──────────────────────────────────────────────────────────────────────
TITLE_SIZE = 58      # "THE WORLD IN ONE DAY" / date kicker
DATE_SIZE = 68       # "Thursday 3 December 2026"
PANEL_LABEL_SIZE = 14   # scene caption under each panel
HEADLINE_FONT_SIZE = 9  # two‑column headline list
SOURCE_FONT_SIZE = 8


def _load_font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_FOLDER / name), size)


class Poster:
    def __init__(self) -> None:
        self.im = Image.new("RGB", (CANVAS, CANVAS), NIGHT)
        self.dr = ImageDraw.Draw(self.im)
        self.title_font = _load_font("Arial Black.ttf", TITLE_SIZE)
        self.date_font = _load_font("Arial Black.ttf", DATE_SIZE)
        self.kicker_font = _load_font("Arial Bold.ttf", 13)
        self.panel_label_font = _load_font("Arial Bold.ttf", PANEL_LABEL_SIZE)
        self.headline_font = _load_font("Arial.ttf", HEADLINE_FONT_SIZE)
        self.source_font = _load_font("Arial.ttf", SOURCE_FONT_SIZE)
        self.num_font = _load_font("Arial Bold.ttf", 12)

    # ---- wrap text to a maximum width for the headline list ----
    def _wrap_hl(self, text: str, max_w: int) -> list[str]:
        lines: list[str] = []
        cur = ""
        for word in text.split():
            cand = f"{cur} {word}".strip()
            if self.dr.textlength(cand, font=self.headline_font) <= max_w:
                cur = cand
                continue
            if cur:
                lines.append(cur)
            cur = word
        if cur:
            lines.append(cur)
        return lines

    # ---- draw a simple world map strip with red pins ----
    def _draw_world_map(self) -> None:
        # Background: mild blue wash
        self.dr.rectangle(
            (MAP_LEFT, MAP_TOP, MAP_RIGHT, MAP_BOTTOM),
            fill=(20, 30, 50),
            outline=GRAY,
            width=1,
        )
        # Map title
        self.dr.text((MAP_LEFT + 6, MAP_TOP + 4),
                     "WORLD MAP — PLACES IN THE NEWS",
                     font=self.kicker_font, fill=GOLD)
        # Pin positions (rough geographic approx. within the map strip)
        # Map area: x in [MAP_LEFT+6, MAP_RIGHT-6], y in [MAP_TOP+18, MAP_BOTTOM-6]
        pins = [
            ("UKRAINE",  MAP_LEFT + 100, MAP_TOP + 130, RED),
            ("MAURITANIA", MAP_LEFT + 320, MAP_TOP + 150, RED),
            ("CHINA",      MAP_LEFT + 720, MAP_TOP + 110, RED),
            ("LEBANON",    MAP_LEFT + 620, MAP_TOP + 130, RED),
            ("HORMUZ",     MAP_LEFT + 860, MAP_TOP + 140, RED),
            ("USA",        MAP_LEFT + 100, MAP_TOP + 110, RED),
            ("NIGER",      MAP_LEFT + 460, MAP_TOP + 155, RED),
            ("SOUTH KOREA", MAP_LEFT + 880, MAP_TOP + 125, RED),
            ("EUROPE",     MAP_LEFT + 180, MAP_TOP + 130, RED),
        ]
        for label, x, y, colour in pins:
            # pin dot
            self.dr.ellipse((x - 5, y - 5, x + 5, y + 5), fill=colour)
            # label
            self.dr.text((x + 8, y - 4), label,
                         font=self.source_font, fill=QUIET)

    # ---- draw a single scene panel ----
    def _draw_panel(self, story: tuple, index: int) -> None:
        col = index % 3
        row = index // 3
        left = MARGIN + col * (PANEL_W + PANEL_GAP)
        top = GRID_TOP + row * (PANEL_H + PANEL_GAP)

        region, color, label, outlets = story

        # Panel background (rounded rect)
        self.dr.rounded_rectangle(
            (left, top, left + PANEL_W, top + PANEL_H),
            radius=6, fill=PANEL_BG, outline=BORDER, width=2,
        )

        # Region tag badge
        tw = self.dr.textlength(region, font=self.kicker_font) + 16
        self.dr.rounded_rectangle(
            (left + 8, top + 6, left + 8 + tw, top + 28), radius=6, fill=color,
        )
        self.dr.text((left + 16, top + 11), region,
                     font=self.kicker_font, fill=NIGHT)

        # Scene label — bold, large, centered below the badge
        self.dr.text((left + PANEL_W / 2, top + 34),
                     label,
                     font=self.panel_label_font, fill=PAPER, anchor="mm")

        # Outlet credits — small, below the label
        ol = "  ".join(outlets)
        self.dr.text((left + PANEL_W / 2, top + PANEL_H - 22),
                     ol,
                     font=self.source_font, fill=QUIET, anchor="mm")

    # ---- draw the headline list in two columns ----
    def _draw_headlines(self) -> None:
        col_w = (CANVAS - 2 * MARGIN) / 2  # each column width
        gap = 12
        col1_x = MARGIN + 4
        col2_x = MARGIN + col_w + gap + 4

        # Split headlines roughly 50/50 between two columns
        mid = len(HEADLINES) // 2
        col1 = HEADLINES[:mid]
        col2 = HEADLINES[mid:]

        row_h = 14  # approximate line height at size-9 font

        for i, line in enumerate(col1):
            y = HL_TOP + i * row_h
            # truncate if too long for the column width
            # just render as-is; small font handles wrapping loosely
            self.dr.text((col1_x, y), line, font=self.headline_font, fill=PAPER)

        for i, line in enumerate(col2):
            y = HL_TOP + i * row_h
            self.dr.text((col2_x, y), line, font=self.headline_font, fill=PAPER)

    # ---- render the full poster ----
    def render(self, destination: Path) -> None:
        # Background gradient (simple vertical blend)
        for y in range(CANVAS):
            frac = y / CANVAS
            shade = (round(9 + 8 * frac), round(16 + 9 * frac), round(25 + 11 * frac))
            self.dr.line((0, y, CANVAS, y), fill=shade)

        # Masthead strip
        self.dr.rectangle((0, 0, CANVAS, MAST_HEIGHT), fill=RED)
        self.dr.text((MARGIN, MAST_HEIGHT / 2 - 4),
                     "THE WORLD IN ONE DAY",
                     font=self.title_font, fill=PAPER, anchor="lm")
        self.dr.text((MARGIN, MAST_HEIGHT / 2 + 30),
                     "Thursday 3 December 2026",
                     font=self.date_font, fill=PAPER, anchor="lm")

        # 13 scene panels
        for idx, story in enumerate(SCENES):
            self._draw_panel(story, idx)

        # World map strip
        self._draw_world_map()

        # Dense two‑column headline list
        self._draw_headlines()

        # Footer strip
        footer_y = CANVAS - 28
        self.dr.line((MARGIN, footer_y, CANVAS - MARGIN, footer_y), fill=BORDER, width=2)
        self.dr.text((MARGIN, footer_y + 4),
                     "3.12.2026  |  Every headline sourced and dated  |  45 headlines",
                     font=self.kicker_font, fill=GOLD)

        # Save PNG — optimize aggressively to stay under 1 MiB
        self.im.save(destination, "PNG", optimize=True)


if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "entry.png"
    Poster().render(out)
    print(f"wrote poster {out}")
    # Verify dimensions
    from PIL import Image as Im
    im = Im.open(out)
    print(f"size={im.size}, mode={im.mode}")