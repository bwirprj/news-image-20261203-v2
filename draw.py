"""Create the 3 December 2026 news poster with Pillow primitives.

The layout is a dark editorial grid. Each of the twelve reported stories has
one original scene, a concise headline, and the outlets that carried it.
No publisher artwork or photography is reused.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw, ImageFont

CANVAS = 1024
MARGIN = 34
CARD_WIDTH = 316
CARD_HEIGHT = 190
CARD_GAP = 8
GRID_TOP = 156
FONT_FOLDER = Path("/System/Library/Fonts/Supplemental")

# Palette shared by the banner, cards, and small illustrations.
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


@dataclass(frozen=True)
class Story:
    region: str
    color: tuple[int, int, int]
    scene: str
    headline: str
    sources: str


STORIES = (
    Story(
        "UKRAINE", RED, "drone",
        "Russian drone wave hits central Kyiv; German embassy hit",
        "BBC / Reuters / DW",
    ),
    Story(
        "NATO", GOLD, "talks",
        "Rubio warns the war could spread as NATO ministers meet",
        "Guardian / Bloomberg",
    ),
    Story(
        "GAZA", TEAL, "tents",
        "Storm floods tents sheltering displaced Palestinians",
        "Reuters / Gaza media office",
    ),
    Story(
        "HORMUZ", BLUE, "tanker",
        "Iran says two oil tankers hit naval mines in Hormuz",
        "Xinhua / IRIB",
    ),
    Story(
        "MAURITANIA", VIOLET, "boat",
        "At least 224 migrants dead as boat capsizes off Mauritania",
        "BBC / AFP / Euronews",
    ),
    Story(
        "BEIJING", GREEN, "flags",
        "Xi and Kim seek stronger ties at Kim's China visit",
        "Reuters / DW / Kyodo",
    ),
    Story(
        "SPACE", ORANGE, "space",
        "Europa Clipper swings by Earth on its way to Jupiter",
        "NASA / JPL",
    ),
    Story(
        "LEBANON", RED, "rubble",
        "UN report accuses Israel of war crimes in Lebanon",
        "OHCHR / UN News / CNN",
    ),
    Story(
        "CALIFORNIA", BLUE, "flood",
        "Storm pounds Southern California with floods and mudslides",
        "AP / LA Times / LAist",
    ),
    Story(
        "BASEBALL", GREEN, "field",
        "MLB owners lock out players in the 10th work stoppage",
        "CBS Sports / USA Today",
    ),
    Story(
        "UKRAINE", GOLD, "drone",
        "Russia says 850+ Ukrainian drones shot down overnight",
        "Al Jazeera / France 24",
    ),
    Story(
        "LANGUAGE", VIOLET, "books",
        "Oxford names 'slopaganda' its Word of the Year",
        "Oxford University Press",
    ),
)


def load_font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_FOLDER / name), size)


class Poster:
    def __init__(self) -> None:
        self.image = Image.new("RGB", (CANVAS, CANVAS), NIGHT)
        self.paint = ImageDraw.Draw(self.image)
        self.title_font = load_font("Arial Black.ttf", 60)
        self.kicker_font = load_font("Arial Bold.ttf", 13)
        self.headline_font = load_font("Arial Bold.ttf", 18)
        self.source_font = load_font("Arial.ttf", 10)
        self.number_font = load_font("Arial Bold.ttf", 12)

    def background(self) -> None:
        for y in range(CANVAS):
            fraction = y / CANVAS
            shade = (
                round(9 + 8 * fraction),
                round(16 + 9 * fraction),
                round(25 + 11 * fraction),
            )
            self.paint.line((0, y, CANVAS, y), fill=shade)
        for x in range(0, CANVAS, 40):
            self.paint.line((x, 0, x, CANVAS), fill=(17, 28, 40), width=1)

    def banner(self) -> None:
        self.paint.rectangle((0, 0, CANVAS, 7), fill=RED)
        self.paint.text(
            (34, 20), "THURSDAY  /  ONE DAY  /  ONE IMAGE",
            font=self.kicker_font, fill=GOLD,
        )
        self.paint.text(
            (32, 42), "3 DECEMBER 2026", font=self.title_font, fill=PAPER,
        )
        self.paint.text(
            (36, 112),
            "THE WORLD'S NEWS OF THE DAY, AS REPORTED  /  12 STORIES  /  9 REGIONS",
            font=self.kicker_font, fill=QUIET,
        )
        self.paint.line((34, 138, 990, 138), fill=BORDER, width=2)

    def lines_for(self, text: str, maximum_width: int) -> list[str]:
        wrapped: list[str] = []
        current = ""
        for word in text.split():
            candidate = f"{current} {word}".strip()
            if self.paint.textlength(candidate, font=self.headline_font) <= maximum_width:
                current = candidate
                continue
            if current:
                wrapped.append(current)
            current = word
        if current:
            wrapped.append(current)
        return wrapped

    def draw_story(self, story: Story, index: int) -> None:
        column = index % 3
        row = index // 3
        left = MARGIN + column * (CARD_WIDTH + CARD_GAP)
        top = GRID_TOP + row * (CARD_HEIGHT + CARD_GAP)

        self.paint.rounded_rectangle(
            (left, top, left + CARD_WIDTH, top + CARD_HEIGHT),
            radius=10, fill=PANEL, outline=BORDER, width=2,
        )
        self.paint.rectangle(
            (left, top + 10, left + 4, top + CARD_HEIGHT - 10), fill=story.color,
        )

        tag_width = self.paint.textlength(story.region, font=self.kicker_font) + 16
        self.paint.rounded_rectangle(
            (left + 12, top + 12, left + 12 + tag_width, top + 33),
            radius=9, fill=story.color,
        )
        self.paint.text(
            (left + 20, top + 17), story.region,
            font=self.kicker_font, fill=NIGHT,
        )
        self.paint.text(
            (left + CARD_WIDTH - 26, top + 16), f"{index + 1:02d}",
            font=self.number_font, fill=(56, 74, 92),
        )

        self.draw_scene(story.scene, left + 12, top + 44, story.color)
        headline_lines = self.lines_for(story.headline, CARD_WIDTH - 30)[:3]
        for line_number, line in enumerate(headline_lines):
            self.paint.text(
                (left + 15, top + 122 + line_number * 19), line,
                font=self.headline_font, fill=PAPER,
            )
        self.paint.text(
            (left + 15, top + CARD_HEIGHT - 19), story.sources,
            font=self.source_font, fill=QUIET,
        )

    def draw_scene(self, kind: str, x: int, y: int, accent: tuple[int, int, int]) -> None:
        painter: Callable[..., None] = getattr(self, f"scene_{kind}")
        painter(x, y, 108, 66, accent)

    def scene_drone(self, x: int, y: int, w: int, h: int, accent: tuple[int, int, int]) -> None:
        self.paint.polygon(
            ((x + 5, y + h - 3), (x + w - 5, y + h - 3),
             (x + w - 22, y + 18), (x + 22, y + 18)),
            fill=(44, 58, 74),
        )
        for index in range(4):
            post_x = x + 26 + index * (w - 56) / 4
            self.paint.rectangle((post_x, y + 6, post_x + 10, y + 18), fill=(70, 88, 106))
            self.paint.line((post_x + 5, y + 6, post_x + 5, y - 4), fill=accent, width=3)
        center_x = x + w / 2
        center_y = y + h / 2
        self.paint.ellipse(
            (center_x - 9, center_y - 9, center_x + 9, center_y + 9), fill=accent,
        )
        self.paint.polygon(
            ((center_x, center_y + 9), (center_x - 7, center_y + 24),
             (center_x + 7, center_y + 24)), fill=accent,
        )

    def scene_talks(self, x: int, y: int, w: int, h: int, accent: tuple[int, int, int]) -> None:
        self.paint.rectangle((x + 8, y + h - 16, x + w - 8, y + h - 8), fill=(88, 104, 120))
        for index in range(3):
            center_x = x + 18 + index * (w - 40) / 3
            self.paint.ellipse((center_x - 7, y + 14, center_x + 7, y + 28), fill=accent)
            self.paint.polygon(
                ((center_x - 10, y + 52), (center_x, y + 28), (center_x + 10, y + 52)),
                fill=accent,
            )
        self.paint.rectangle((x + 16, y + h - 40, x + w - 16, y + h - 26), fill=(62, 78, 94))

    def scene_tents(self, x: int, y: int, w: int, h: int, accent: tuple[int, int, int]) -> None:
        self.paint.ellipse((x, y + h - 26, x + w, y + h + 14), fill=(48, 92, 122))
        for index in range(3):
            tent_x = x + 8 + index * (w - 30) / 3
            color = (210, 206, 190) if index != 1 else accent
            self.paint.polygon(
                ((tent_x, y + h - 12), (tent_x + 14, y + 22), (tent_x + 28, y + h - 12)),
                fill=color,
            )
        for index in range(4):
            self.paint.line(
                (x + 6 + index * 14, y + 8, x + 10 + index * 14, y + 26),
                fill=accent, width=2,
            )

    def scene_tanker(self, x: int, y: int, w: int, h: int, accent: tuple[int, int, int]) -> None:
        self.paint.rectangle((x + 4, y + h - 24, x + w - 4, y + h - 8), fill=(70, 86, 102))
        self.paint.rectangle((x + w - 30, y + h - 38, x + w - 10, y + h - 24), fill=(90, 106, 122))
        self.paint.line((x + 16, y + h - 24, x + 16, y + h - 44), fill=accent, width=4)
        self.paint.polygon(
            ((x + 16, y + h - 44), (x + 34, y + h - 38), (x + 16, y + h - 32)), fill=accent,
        )
        for index in range(3):
            wheel_x = x + 10 + index * 22
            self.paint.ellipse(
                (wheel_x, y + h - 6, wheel_x + 8, y + h + 2), fill=accent,
            )

    def scene_boat(self, x: int, y: int, w: int, h: int, accent: tuple[int, int, int]) -> None:
        self.paint.ellipse((x, y + h - 20, x + w, y + h + 10), fill=(40, 86, 118))
        self.paint.polygon(
            ((x + 10, y + h - 16), (x + w - 8, y + h - 16),
             (x + w - 22, y + h - 2), (x + 22, y + h - 2)), fill=(74, 92, 110),
        )
        self.paint.ellipse((x + 16, y + h - 18, x + 30, y + h - 6), fill=accent)
        self.paint.ellipse((x + 36, y + h - 14, x + 50, y + h - 6), fill=accent)
        self.paint.line((x + 8, y + 20, x + w - 12, y + 30), fill=accent, width=3)

    def scene_flags(self, x: int, y: int, w: int, h: int, accent: tuple[int, int, int]) -> None:
        for index, color in enumerate((RED, GOLD, accent)):
            pole_x = x + 10 + index * 24
            self.paint.line((pole_x, y + 8, pole_x, y + h - 6), fill=(120, 134, 148), width=3)
            self.paint.polygon(
                ((pole_x, y + 10), (pole_x + 22, y + 16), (pole_x, y + 22)), fill=color,
            )

    def scene_space(self, x: int, y: int, w: int, h: int, accent: tuple[int, int, int]) -> None:
        self.paint.ellipse((x + 10, y + 4, x + w - 10, y + h - 4), fill=(38, 96, 140))
        self.paint.arc(
            (x + 18, y + 10, x + w - 18, y + h - 10), 200, 340,
            fill=(70, 150, 110), width=5,
        )
        self.paint.polygon(
            ((x + w / 2 - 8, y - 6), (x + w / 2 + 4, y - 6),
             (x + w / 2 + 12, y + 14), (x + w / 2 - 16, y + 14)),
            fill=(196, 202, 210),
        )
        self.paint.rectangle(
            (x + w / 2 - 22, y + 14, x + w / 2 + 18, y + 22), fill=(160, 168, 178),
        )
        self.paint.ellipse(
            (x + w / 2 - 6, y + 2, x + w / 2 + 6, y + 12), fill=accent,
        )

    def scene_rubble(self, x: int, y: int, w: int, h: int, accent: tuple[int, int, int]) -> None:
        for index in range(5):
            block_x = x + 6 + index * (w - 20) / 5
            block_top = y + h - 10 - (index % 3) * 12
            self.paint.rectangle((block_x, block_top, block_x + 16, y + h - 2), fill=(78, 84, 92))
        self.paint.rectangle((x + 8, y + 6, x + 26, y + 26), fill=accent)
        self.paint.text((x + 34, y + 8), "UN", font=self.headline_font, fill=PAPER)

    def scene_flood(self, x: int, y: int, w: int, h: int, accent: tuple[int, int, int]) -> None:
        self.paint.polygon(
            ((x, y + h - 18), (x + w * 0.35, y + 8), (x + w * 0.6, y + h - 18)),
            fill=(58, 70, 86),
        )
        self.paint.ellipse((x, y + h - 22, x + w, y + h + 6), fill=(46, 92, 124))
        self.paint.rectangle(
            (x + w * 0.6, y + h - 44, x + w * 0.72, y + h - 18), fill=(96, 104, 112),
        )
        self.paint.polygon(
            ((x + w * 0.55, y + h - 44), (x + w * 0.78, y + h - 44),
             (x + w * 0.66, y + h - 58)), fill=accent,
        )

    def scene_field(self, x: int, y: int, w: int, h: int, accent: tuple[int, int, int]) -> None:
        self.paint.ellipse((x + 6, y + 12, x + w - 6, y + h - 8), fill=(56, 74, 92))
        self.paint.ellipse((x + 18, y + 20, x + w - 18, y + h - 16), fill=(40, 56, 72))
        self.paint.ellipse(
            (x + w / 2 - 7, y + h / 2 - 7, x + w / 2 + 7, y + h / 2 + 7), fill=accent,
        )
        self.paint.rectangle((x + 4, y + 4, x + 4 + w // 3, y + 12), fill=accent)

    def scene_books(self, x: int, y: int, w: int, h: int, accent: tuple[int, int, int]) -> None:
        for index, color in enumerate((RED, GOLD, BLUE, GREEN)):
            book_x = x + 8 + index * 15
            self.paint.rectangle((book_x, y + 12 + index * 4, book_x + 11, y + h - 8), fill=color)
        self.paint.line((x + 6, y + h - 6, x + w - 6, y + h - 6), fill=accent, width=3)

    def footer(self) -> None:
        self.paint.line((34, 1002, 990, 1002), fill=BORDER, width=2)
        self.paint.text((34, 1006), "3.12.2026", font=self.kicker_font, fill=GOLD)
        self.paint.text(
            (820, 1006), "REUTERS  /  BBC  /  AP  /  NASA  /  UN",
            font=self.kicker_font, fill=QUIET,
        )

    def render(self, destination: Path) -> None:
        self.background()
        self.banner()
        for index, story in enumerate(STORIES):
            self.draw_story(story, index)
        self.footer()
        self.image.save(destination, "PNG", optimize=True)


if __name__ == "__main__":
    output_path = Path(__file__).resolve().parent / "entry.png"
    Poster().render(output_path)
    print(f"wrote poster {output_path}")
