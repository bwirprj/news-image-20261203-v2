"""Render the 3 December 2026 news poster with Pillow.

Creates a 1024×1024 PNG at under 1 MiB containing 12 illustrated story cards,
each with a scene, headline, and outlet credit. No publisher artwork or photography
is reused — every scene is drawn from scratch.
"""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

CANVAS = 1024
MARGIN = 34
CARD_W = 316
CARD_H = 190
CARD_GAP = 8
GRID_TOP = 156
FONT_FOLDER = Path("/System/Library/Fonts/Supplemental")

# Shared palette: night background, panel cards, border, paper text, quiet accents
NIGHT = (9, 16, 25)
PANEL = (19, 30, 43)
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


class Story:
    __slots__ = ("region", "color", "scene", "headline", "sources")

    def __init__(self, region, color, scene, headline, sources):
        self.region = region
        self.color = color
        self.scene = scene
        self.headline = headline
        self.sources = sources


STORIES = (
    Story("UKRAINE", RED, "drone",
          "Russian drone wave hits central Kyiv; German embassy hit",
          "BBC / Reuters / DW"),
    Story("NATO", GOLD, "talks",
          "Rubio warns the war could spread as NATO ministers meet",
          "Guardian / Bloomberg"),
    Story("GAZA", TEAL, "tents",
          "Storm floods tents sheltering displaced Palestinians",
          "Reuters / Gaza media office"),
    Story("HORMUZ", BLUE, "tanker",
          "Iran says two oil tankers hit naval mines in Hormuz",
          "Xinhua / IRIB"),
    Story("MAURITANIA", VIOLET, "boat",
          "At least 224 migrants dead as boat capsizes off Mauritania",
          "BBC / AFP / Euronews"),
    Story("BEIJING", GREEN, "flags",
          "Xi and Kim seek stronger ties at Kim's China visit",
          "Reuters / DW / Kyodo"),
    Story("SPACE", ORANGE, "space",
          "Europa Clipper swings by Earth on its way to Jupiter",
          "NASA / JPL"),
    Story("LEBANON", RED, "rubble",
          "UN report accuses Israel of war crimes in Lebanon",
          "OHCHR / UN News / CNN"),
    Story("CALIFORNIA", BLUE, "flood",
          "Storm pounds Southern California with floods and mudslides",
          "AP / LA Times / LAist"),
    Story("BASEBALL", GREEN, "field",
          "MLB owners lock out players in the 10th work stoppage",
          "CBS Sports / USA Today"),
    Story("UKRAINE", GOLD, "drone",
          "Russia says 850+ Ukrainian drones shot down overnight",
          "Al Jazeera / France 24"),
    Story("LANGUAGE", VIOLET, "books",
          "Oxford names 'slopaganda' its Word of the Year",
          "Oxford University Press"),
)


def _load_font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_FOLDER / name), size)


class Poster:
    def __init__(self) -> None:
        self.im = Image.new("RGB", (CANVAS, CANVAS), NIGHT)
        self.dr = ImageDraw.Draw(self.im)
        self.title_font = _load_font("Arial Black.ttf", 60)
        self.kicker_font = _load_font("Arial Bold.ttf", 13)
        self.headline_font = _load_font("Arial Bold.ttf", 18)
        self.source_font = _load_font("Arial.ttf", 10)
        self.num_font = _load_font("Arial Bold.ttf", 12)

    def _wrap(self, text: str, max_w: int) -> list[str]:
        """Wrap headline text so each line fits within max_w pixels."""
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

    def _draw_scene(self, kind: str, x: int, y: int, accent: tuple[int, int, int]) -> None:
        painter = getattr(self, f"_scene_{kind}")
        painter(x, y, 108, 66, accent)

    # ---- scene illustrations (each draws a small emblem in the card top-right) ----

    def _scene_drone(self, x: int, y: int, w: int, h: int, accent: tuple[int, int, int]) -> None:
        self.dr.polygon(
            ((x + 5, y + h - 3), (x + w - 5, y + h - 3),
             (x + w - 22, y + 18), (x + 22, y + 18)),
            fill=(44, 58, 74),
        )
        for i in range(4):
            px = x + 26 + i * (w - 56) / 4
            self.dr.rectangle((px, y + 6, px + 10, y + 18), fill=(70, 88, 106))
            self.dr.line((px + 5, y + 6, px + 5, y - 4), fill=accent, width=3)
        cx, cy = x + w / 2, y + h / 2
        self.dr.ellipse((cx - 9, cy - 9, cx + 9, cy + 9), fill=accent)
        self.dr.polygon(((cx, cy + 9), (cx - 7, cy + 24), (cx + 7, cy + 24)), fill=accent)

    def _scene_talks(self, x: int, y: int, w: int, h: int, accent: tuple[int, int, int]) -> None:
        self.dr.rectangle((x + 8, y + h - 16, x + w - 8, y + h - 8), fill=(88, 104, 120))
        for i in range(3):
            cx = x + 18 + i * (w - 40) / 3
            self.dr.ellipse((cx - 7, y + 14, cx + 7, y + 28), fill=accent)
            self.dr.polygon(((cx - 10, y + 52), (cx, y + 28), (cx + 10, y + 52)), fill=accent)
        self.dr.rectangle((x + 16, y + h - 40, x + w - 16, y + h - 26), fill=(62, 78, 94))

    def _scene_tents(self, x: int, y: int, w: int, h: int, accent: tuple[int, int, int]) -> None:
        self.dr.ellipse((x, y + h - 26, x + w, y + h + 14), fill=(48, 92, 122))
        for i in range(3):
            tx = x + 8 + i * (w - 30) / 3
            col = (210, 206, 190) if i != 1 else accent
            self.dr.polygon(((tx, y + h - 12), (tx + 14, y + 22), (tx + 28, y + h - 12)), fill=col)
        for i in range(4):
            self.dr.line((x + 6 + i * 14, y + 8, x + 10 + i * 14, y + 26),
                         fill=accent, width=2)

    def _scene_tanker(self, x: int, y: int, w: int, h: int, accent: tuple[int, int, int]) -> None:
        self.dr.rectangle((x + 4, y + h - 24, x + w - 4, y + h - 8), fill=(70, 86, 102))
        self.dr.rectangle((x + w - 30, y + h - 38, x + w - 10, y + h - 24), fill=(90, 106, 122))
        self.dr.line((x + 16, y + h - 24, x + 16, y + h - 44), fill=accent, width=4)
        self.dr.polygon(((x + 16, y + h - 44), (x + 34, y + h - 38), (x + 16, y + h - 32)), fill=accent)
        for i in range(3):
            wx = x + 10 + i * 22
            self.dr.ellipse((wx, y + h - 6, wx + 8, y + h + 2), fill=accent)

    def _scene_boat(self, x: int, y: int, w: int, h: int, accent: tuple[int, int, int]) -> None:
        self.dr.ellipse((x, y + h - 20, x + w, y + h + 10), fill=(40, 86, 118))
        self.dr.polygon(((x + 10, y + h - 16), (x + w - 8, y + h - 16),
                         (x + w - 22, y + h - 2), (x + 22, y + h - 2)), fill=(74, 92, 110))
        self.dr.ellipse((x + 16, y + h - 18, x + 30, y + h - 6), fill=accent)
        self.dr.ellipse((x + 36, y + h - 14, x + 50, y + h - 6), fill=accent)
        self.dr.line((x + 8, y + 20, x + w - 12, y + 30), fill=accent, width=3)

    def _scene_flags(self, x: int, y: int, w: int, h: int, accent: tuple[int, int, int]) -> None:
        for i, col in enumerate((RED, GOLD, accent)):
            px = x + 10 + i * 24
            self.dr.line((px, y + 8, px, y + h - 6), fill=(120, 134, 148), width=3)
            self.dr.polygon(((px, y + 10), (px + 22, y + 16), (px, y + 22)), fill=col)

    def _scene_space(self, x: int, y: int, w: int, h: int, accent: tuple[int, int, int]) -> None:
        self.dr.ellipse((x + 10, y + 4, x + w - 10, y + h - 4), fill=(38, 96, 140))
        self.dr.arc((x + 18, y + 10, x + w - 18, y + h - 10), 200, 340,
                     fill=(70, 150, 110), width=5)
        self.dr.polygon(((x + w / 2 - 8, y - 6), (x + w / 2 + 4, y - 6),
                         (x + w / 2 + 12, y + 14), (x + w / 2 - 16, y + 14)),
                         fill=(196, 202, 210))
        self.dr.rectangle((x + w / 2 - 22, y + 14, x + w / 2 + 18, y + 22),
                         fill=(160, 168, 178))
        self.dr.ellipse((x + w / 2 - 6, y + 2, x + w / 2 + 6, y + 12), fill=accent)

    def _scene_rubble(self, x: int, y: int, w: int, h: int, accent: tuple[int, int, int]) -> None:
        for i in range(5):
            bx = x + 6 + i * (w - 20) / 5
            bt = y + h - 10 - (i % 3) * 12
            self.dr.rectangle((bx, bt, bx + 16, y + h - 2), fill=(78, 84, 92))
        self.dr.rectangle((x + 8, y + 6, x + 26, y + 26), fill=accent)
        self.dr.text((x + 34, y + 8), "UN", font=self.headline_font, fill=PAPER)

    def _scene_flood(self, x: int, y: int, w: int, h: int, accent: tuple[int, int, int]) -> None:
        self.dr.polygon(((x, y + h - 18), (x + w * 0.35, y + 8), (x + w * 0.6, y + h - 18)),
                         fill=(58, 70, 86))
        self.dr.ellipse((x, y + h - 22, x + w, y + h + 6), fill=(46, 92, 124))
        self.dr.rectangle((x + w * 0.6, y + h - 44, x + w * 0.72, y + h - 18),
                         fill=(96, 104, 112))
        self.dr.polygon(((x + w * 0.55, y + h - 44), (x + w * 0.78, y + h - 44),
                         (x + w * 0.66, y + h - 58)), fill=accent)

    def _scene_field(self, x: int, y: int, w: int, h: int, accent: tuple[int, int, int]) -> None:
        self.dr.ellipse((x + 6, y + 12, x + w - 6, y + h - 8), fill=(56, 74, 92))
        self.dr.ellipse((x + 18, y + 20, x + w - 18, y + h - 16), fill=(40, 56, 72))
        self.dr.ellipse((x + w / 2 - 7, y + h / 2 - 7, x + w / 2 + 7, y + h / 2 + 7), fill=accent)
        self.dr.rectangle((x + 4, y + 4, x + 4 + w // 3, y + 12), fill=accent)

    def _scene_books(self, x: int, y: int, w: int, h: int, accent: tuple[int, int, int]) -> None:
        for i, col in enumerate((RED, GOLD, BLUE, GREEN)):
            bx = x + 8 + i * 15
            self.dr.rectangle((bx, y + 12 + i * 4, bx + 11, y + h - 8), fill=col)
        self.dr.line((x + 6, y + h - 6, x + w - 6, y + h - 6), fill=accent, width=3)

    # ---- per‑card drawing ----

    def draw_story(self, story: Story, index: int) -> None:
        col = index % 3
        row = index // 3
        left = MARGIN + col * (CARD_W + CARD_GAP)
        top = GRID_TOP + row * (CARD_H + CARD_GAP)

        self.dr.rounded_rectangle(
            (left, top, left + CARD_W, top + CARD_H),
            radius=10, fill=PANEL, outline=BORDER, width=2,
        )
        self.dr.rectangle((left, top + 10, left + 4, top + CARD_H - 10), fill=story.color)

        # Region tag
        tw = self.dr.textlength(story.region, font=self.kicker_font) + 16
        self.dr.rounded_rectangle(
            (left + 12, top + 12, left + 12 + tw, top + 33), radius=9, fill=story.color,
        )
        self.dr.text((left + 20, top + 17), story.region, font=self.kicker_font, fill=NIGHT)
        self.dr.text((left + CARD_W - 26, top + 16), f"{index + 1:02d}",
                     font=self.num_font, fill=(56, 74, 92))

        # Scene emblem
        self._draw_scene(story.scene, left + 12, top + 44, story.color)

        # Headline — max 3 lines, keep legible at 300px scale
        hl_lines = self._wrap(story.headline, CARD_W - 30)[:3]
        for li, line in enumerate(hl_lines):
            self.dr.text((left + 15, top + 122 + li * 19), line,
                         font=self.headline_font, fill=PAPER)

        # Outlet credit
        self.dr.text((left + 15, top + CARD_H - 19), story.sources,
                     font=self.source_font, fill=QUIET)

    def banner(self) -> None:
        self.dr.rectangle((0, 0, CANVAS, 7), fill=RED)
        self.dr.text((34, 20), "THURSDAY  /  ONE DAY  /  ONE IMAGE",
                     font=self.kicker_font, fill=GOLD)
        self.dr.text((32, 42), "3 DECEMBER 2026", font=self.title_font, fill=PAPER)
        self.dr.text((36, 112),
                     "THE WORLD'S NEWS OF THE DAY, AS REPORTED  /  12 STORIES  /  9 REGIONS",
                     font=self.kicker_font, fill=QUIET)
        self.dr.line((34, 138, 990, 138), fill=BORDER, width=2)

    def footer(self) -> None:
        self.dr.line((34, 1002, 990, 1002), fill=BORDER, width=2)
        self.dr.text((34, 1006), "3.12.2026", font=self.kicker_font, fill=GOLD)
        self.dr.text((820, 1006),
                     "REUTERS  /  BBC  /  AP  /  NASA  /  UN",
                     font=self.kicker_font, fill=QUIET)

    def render(self, destination: Path) -> None:
        self._background()
        self.banner()
        for idx, st in enumerate(STORIES):
            self.draw_story(st, idx)
        self.footer()
        self.im.save(destination, "PNG", optimize=True)

    def _background(self) -> None:
        for y in range(CANVAS):
            frac = y / CANVAS
            shade = (round(9 + 8 * frac), round(16 + 9 * frac), round(25 + 11 * frac))
            self.dr.line((0, y, CANVAS, y), fill=shade)
        for x in range(0, CANVAS, 40):
            self.dr.line((x, 0, x, CANVAS), fill=(17, 28, 40), width=1)


if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "entry.png"
    Poster().render(out)
    print(f"wrote poster {out}")