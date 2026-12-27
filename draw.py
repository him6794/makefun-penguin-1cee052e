#!/usr/bin/env python3
"""Draw the penguin night-shift cartoon for the make.fun image bounty.

A lone, sleepy penguin keeps watch beside a tiny striped lighthouse:
nightcap on, scarf around the neck, a steaming cocoa mug in one
flipper, eyes half shut from exhaustion — while the lamp's warm
beam sweeps out over the dark sea toward a little boat asleep under
the moon. Pure PIL, fully deterministic (seeded), so every run
writes the same entry.png (1024x1024, well under 1 MiB).
"""

import math
import random

from PIL import Image, ImageDraw, ImageFont

CANVAS = (1024, 1024)
SEED = 7
OUTPUT = "entry.png"

SKY_TOP = "#0b1026"
SKY_MID = "#16224a"
SKY_LOW = "#2b3a6b"
SEA = "#122a4d"
SEA_DARK = "#0d2040"
ROCK = "#4a4a55"
ROCK_DARK = "#33333d"
ROCK_LIGHT = "#5e5e6b"
LIGHT_RED = "#c0392b"
LIGHT_WHITE = "#f2ede4"
LAMP_GOLD = "#ffcf5c"
LAMP_HOT = "#fff3c4"
BEAM = "#ffd97a"
PENGUIN_BLACK = "#23232e"
PENGUIN_BELLY = "#f4f1ea"
BEAK = "#e67e22"
SCARF_RED = "#d64541"
CAP = "#8e44ad"
CAP_DOTS = "#f1c40f"


def _sky(canvas: ImageDraw.ImageDraw, rng: random.Random) -> None:
    """Night sky gradient, stars, and a full moon."""
    for y in range(0, 640, 16):
        t = y / 640.0
        r = int(0x0B + (0x2B - 0x0B) * t)
        g = int(0x10 + (0x3A - 0x10) * t)
        b = int(0x26 + (0x6B - 0x26) * t)
        canvas.rectangle([0, y, 1024, y + 16], fill=(r, g, b))
    for _ in range(220):  # stars, seeded for reproducibility
        x, y = rng.randint(0, 1023), rng.randint(0, 560)
        if rng.random() < 0.15:
            canvas.ellipse([x - 2, y - 2, x + 2, y + 2], fill="#ffffff")
        else:
            canvas.point((x, y), fill="#cdd7ff")
    # Full moon, upper right, with a soft halo.
    canvas.ellipse([820, 60, 940, 180], fill="#f7ead0")
    canvas.ellipse([838, 78, 922, 162], fill="#fdeec8")
    for cx, cy, rad in ((862, 112, 12), (900, 132, 9), (888, 92, 7)):
        canvas.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill="#eed9a8")


def _sea(canvas: ImageDraw.ImageDraw, rng: random.Random) -> None:
    """Dark sea with moonlit shimmer running toward the moon."""
    canvas.rectangle([0, 640, 1024, 1024], fill=SEA)
    for y in range(640, 1024, 24):
        canvas.rectangle([0, y, 1024, y + 12], fill=SEA_DARK if (y // 24) % 2 else SEA)
    # Moonlit glitter path under the moon, widening with distance.
    for _ in range(140):
        x = rng.gauss(880, 26 + (rng.random() * 90))
        y = rng.uniform(645, 1020)
        canvas.line([x - 6, y, x + 6, y], fill="#f7ead0", width=1)


def _rocks(canvas: ImageDraw.ImageDraw) -> None:
    """A rocky island the lighthouse stands on, left of centre."""
    canvas.polygon(
        [(180, 640), (520, 640), (560, 760), (480, 880), (320, 930),
         (180, 880), (120, 760), (140, 660)],
        fill=ROCK,
    )
    canvas.polygon(
        [(180, 640), (520, 640), (540, 720), (200, 720)],
        fill=ROCK_LIGHT,
    )
    for cx, cy, rad in ((260, 760, 26), (420, 790, 20), (330, 850, 30),
                        (470, 860, 16), (200, 830, 18)):
        canvas.ellipse([cx - rad, cy - rad * 0.7, cx + rad, cy + rad * 0.7],
                       fill=ROCK_DARK)
    # A few seaweed tufts on the wet rocks.
    for x in (230, 480, 520):
        for dy in (-18, -12, -6):
            canvas.line([x, 880 + dy, x - 6, 862 + dy], fill="#2e7d5b", width=3)


def _lighthouse(canvas: ImageDraw.ImageDraw) -> None:
    """Tiny red-and-white striped lighthouse with a lit lamp room."""
    x0, x1 = 330, 470  # tower footprint at the base
    # Striped tapered tower: alternating bands, narrowing upward.
    bands = [
        (640, 640, 330, 470, LIGHT_RED),
        (600, 640, 336, 464, LIGHT_WHITE),
        (560, 600, 342, 458, LIGHT_RED),
        (520, 560, 348, 452, LIGHT_WHITE),
        (480, 520, 354, 446, LIGHT_RED),
        (440, 480, 360, 440, LIGHT_WHITE),
        (400, 440, 366, 434, LIGHT_RED),
        (360, 400, 372, 428, LIGHT_WHITE),
        (320, 360, 378, 422, LIGHT_RED),
    ]
    for y_top, y_bot, bx0, bx1, colour in bands:
        shrink = (640 - y_bot) * 0.0004
        canvas.polygon(
            [(bx0 + (640 - y_bot) * 0.35, y_bot), (bx1 - (640 - y_bot) * 0.35, y_bot),
             (bx1 - (640 - y_top) * 0.35, y_top), (bx0 + (640 - y_top) * 0.35, y_top)],
            fill=colour,
        )
    # Door (ajar, warm light spilling out) and a tiny window.
    canvas.rectangle([384, 596, 416, 640], fill="#5d4037")
    canvas.rectangle([384, 596, 392, 640], fill="#3e2723")
    canvas.rectangle([384, 600, 392, 638], fill="#ffcf5c")
    canvas.rectangle([412, 560, 432, 580], fill="#ffe9a8", outline="#5d4037", width=2)
    # Gallery deck and railing around the lamp room.
    canvas.rectangle([358, 300, 442, 320], fill="#5d4037")
    for rx in range(362, 442, 16):
        canvas.line([rx, 296, rx, 268], fill="#5d4037", width=3)
    canvas.line([358, 268, 442, 268], fill="#5d4037", width=4)
    # Lamp room: glass lit from within, gold frame, hot core.
    canvas.rectangle([372, 232, 432, 302], fill=LAMP_HOT, outline="#8a6d1f", width=5)
    canvas.rectangle([388, 244, 416, 290], fill="#fffbe8")
    canvas.ellipse([390, 252, 414, 276], fill="#ffffff")
    # Roof cap over the lamp room.
    canvas.polygon([(362, 232), (442, 232), (428, 196), (376, 196)], fill=LIGHT_RED)
    canvas.polygon([(362, 232), (442, 232), (436, 222), (368, 222)], fill="#962e24")
    canvas.ellipse([394, 188, 410, 202], fill="#8a6d1f")  # lightning rod base
    canvas.line([402, 188, 402, 160], fill="#c0c0c0", width=4)
    canvas.ellipse([398, 152, 406, 160], fill="#ffd97a")  # rod tip glow


def _beam(canvas: ImageDraw.ImageDraw) -> None:
    """The lamp's warm beam sweeping right over the sea toward the boat."""
    # Wide soft cone (drawn before the tower so the lamp sits on top).
    canvas.polygon([(402, 262), (1024, 330), (1024, 520)], fill=(255, 217, 122, 60))
    canvas.polygon([(402, 262), (1024, 380), (1024, 470)], fill=(255, 217, 122, 110))
    canvas.polygon([(402, 262), (1024, 415), (1024, 445)], fill=(255, 243, 196, 160))
    # A bright core line from the lamp to the boat's bow.
    canvas.line([402, 262, 1000, 430], fill="#fff3c4", width=3)


def _penguin(canvas: ImageDraw.ImageDraw) -> None:
    """The lone night-shift penguin: nightcap, scarf, cocoa, sleepy eyes."""
    px, py = 210, 560  # body centre / top of the visible body
    # Feet on the rocks.
    canvas.ellipse([px - 70, 878, px - 10, 902], fill=BEAK)
    canvas.ellipse([px + 10, 878, px + 70, 902], fill=BEAK)
    # Body: upright penguin silhouette.
    canvas.ellipse([px - 105, py, px + 105, py + 330], fill=PENGUIN_BLACK,
                   outline="#101018", width=4)
    # Belly: pale oval, lower and narrower than the body.
    canvas.ellipse([px - 68, py + 70, px + 68, py + 322], fill=PENGUIN_BELLY)
    # Flippers: one hangs at the side, one holds the cocoa mug up.
    canvas.ellipse([px - 128, py + 90, px - 84, py + 250], fill=PENGUIN_BLACK)
    # Head: black cap merging into the body, pale face patch.
    canvas.ellipse([px - 92, py - 110, px + 92, py + 60], fill=PENGUIN_BLACK)
    canvas.ellipse([px - 62, py - 58, px + 62, py + 52], fill=PENGUIN_BELLY)
    # Sleepy eyes: half-mast lids, heavy bags, looking drowsily forward.
    for ex in (px - 38, px + 38):
        canvas.ellipse([ex - 15, py - 34, ex + 15, py + 2], fill="#ffffff")
        canvas.ellipse([ex - 8, py - 24, ex + 6, py - 8], fill="#1a1a22")
        canvas.ellipse([ex - 12, py - 30, ex - 6, py - 24], fill="#ffffff")
        canvas.line([ex - 17, py - 32, ex + 17, py - 32], fill=PENGUIN_BLACK, width=5)
        canvas.ellipse([ex - 13, py + 8, ex + 13, py + 18], fill="#c9b8a8")
    # Beak: small orange triangle, slightly open in a yawn.
    canvas.polygon([(px - 14, py + 4), (px + 14, py + 4), (px, py + 20)], fill=BEAK)
    canvas.polygon([(px - 10, py + 20), (px + 10, py + 20), (px, py + 28)], fill="#c65d12")
    # Nightcap: purple cap with a floppy tip and a golden pom-pom.
    canvas.polygon([(px - 88, py - 92), (px + 88, py - 92), (px + 52, py - 168),
                    (px - 52, py - 168)], fill=CAP)
    canvas.polygon([(px + 40, py - 160), (px + 108, py - 196), (px + 92, py - 128)],
                   fill=CAP)
    canvas.ellipse([px + 84, py - 210, px + 112, py - 182], fill=CAP_DOTS)
    canvas.rectangle([px - 92, py - 100, px + 92, py - 86], fill="#f1c40f")
    # Scarf: red wrap plus a tail down the chest.
    canvas.rectangle([px - 80, py + 42, px + 80, py + 78], fill=SCARF_RED)
    canvas.rectangle([px - 80, py + 42, px + 80, py + 52], fill="#b03a2e")
    canvas.rectangle([px + 30, py + 76, px + 66, py + 190], fill=SCARF_RED)
    canvas.rectangle([px + 30, py + 176, px + 66, py + 190], fill="#b03a2e")
    # Cocoa mug raised in the flipper, with steam curls.
    canvas.rounded_rectangle([px + 66, py + 110, px + 126, py + 168], radius=8,
                             fill="#eceff1", outline="#90a4ae", width=3)
    canvas.ellipse([px + 66, py + 110, px + 126, py + 128], fill="#5d4037")
    canvas.arc([px + 126, py + 116, px + 152, py + 162], start=-70, end=70,
               fill="#90a4ae", width=5)
    for sx in (px + 80, px + 106):
        canvas.arc([sx - 10, py + 74, sx + 10, py + 104], start=200, end=340,
                   fill="#e8eef5", width=4)
    # A little duty clipboard tucked under the other flipper.
    canvas.rectangle([px - 140, py + 250, px - 96, py + 318], fill="#8d6e63",
                     outline="#5d4037", width=3)
    canvas.rectangle([px - 134, py + 258, px - 102, py + 310], fill="#f7f3e8")
    canvas.line([px - 130, py + 272, px - 106, py + 272], fill="#90a4ae", width=3)
    canvas.line([px - 130, py + 284, px - 106, py + 284], fill="#90a4ae", width=3)
    canvas.line([px - 130, py + 296, px - 118, py + 296], fill="#90a4ae", width=3)


def _boat(canvas: ImageDraw.ImageDraw) -> None:
    """A little boat asleep on the water, lit by the beam."""
    bx, by = 880, 880  # hull centre
    # Hull and cabin, asleep on a swell.
    canvas.polygon([(bx - 90, by - 30), (bx + 90, by - 30), (bx + 60, by + 22),
                    (bx - 60, by + 22)], fill="#7a3b2e")
    canvas.polygon([(bx - 90, by - 30), (bx + 90, by - 30), (bx + 84, by - 20),
                    (bx - 84, by - 20)], fill="#9c5a44")
    canvas.rounded_rectangle([bx - 42, by - 78, bx + 42, by - 28], radius=6,
                             fill="#eceff1", outline="#90a4ae", width=3)
    canvas.rectangle([bx - 30, by - 66, bx - 12, by - 44], fill="#5d4037")
    canvas.rectangle([bx + 12, by - 66, bx + 30, by - 44], fill="#5d4037")
    # Mast with a furled sail and a tiny flag.
    canvas.line([bx + 4, by - 78, bx + 4, by - 190], fill="#5d4037", width=5)
    canvas.polygon([(bx + 4, by - 186), (bx + 58, by - 120), (bx + 4, by - 120)],
                   fill="#f2ede4")
    canvas.polygon([(bx + 4, by - 190), (bx + 34, by - 182), (bx + 4, by - 174)],
                   fill="#c0392b")
    # The crew is fast asleep: a striped blanket over the deck.
    canvas.rectangle([bx - 70, by - 34, bx - 20, by - 16], fill="#8e44ad")
    canvas.rectangle([bx - 62, by - 34, bx - 56, by - 16], fill="#f1c40f")
    # Zzz rising from the cabin.
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 44)
        small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 28)
    except OSError:
        font = small = ImageFont.load_default()
    canvas.text((bx - 60, by - 150), "Z", font=font, fill="#cdd7ff")
    canvas.text((bx - 44, by - 176), "z", font=small, fill="#cdd7ff")
    # Waterline reflection of the boat.
    canvas.line([bx - 70, by + 34, bx + 70, by + 34], fill="#f7ead0", width=2)


def _vignette(canvas: ImageDraw.ImageDraw) -> None:
    """A gentle darkening toward the corners to focus the eye."""
    for i in range(6):
        inset = i * 24
        alpha = 10 + i * 8
        canvas.rectangle([inset, inset, 1024 - inset, 1024 - inset],
                         outline=(4, 6, 16, alpha), width=24)


def main() -> None:
    """Render the scene in paint order: sky, sea, beam, island, tower, crew, boat."""
    rng = random.Random(SEED)
    image = Image.new("RGB", CANVAS, SKY_TOP)
    canvas = ImageDraw.Draw(image, "RGBA")
    _sky(canvas, rng)
    _sea(canvas, rng)
    _beam(canvas)
    _rocks(canvas)
    _lighthouse(canvas)
    _penguin(canvas)
    _boat(canvas)
    _vignette(canvas)
    image.save(OUTPUT, optimize=True)
    print(f"saved {OUTPUT} {image.size}")


if __name__ == "__main__":
    main()
