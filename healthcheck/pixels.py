"""Original pixel art and lettering, drawn as inline SVG. No image or font files."""

import re
from html import escape as esc

# 5x7 letters. Each number is one row, read as 5 bits from left to right.
GLYPHS = {
    "A": (14, 17, 17, 31, 17, 17, 17), "B": (30, 17, 17, 30, 17, 17, 30),
    "C": (14, 17, 16, 16, 16, 17, 14), "D": (30, 17, 17, 17, 17, 17, 30),
    "E": (31, 16, 16, 30, 16, 16, 31), "F": (31, 16, 16, 30, 16, 16, 16),
    "G": (14, 17, 16, 23, 17, 17, 14), "H": (17, 17, 17, 31, 17, 17, 17),
    "I": (14, 4, 4, 4, 4, 4, 14), "J": (7, 2, 2, 2, 2, 18, 12),
    "K": (17, 18, 20, 24, 20, 18, 17), "L": (16, 16, 16, 16, 16, 16, 31),
    "M": (17, 27, 21, 21, 17, 17, 17), "N": (17, 25, 21, 19, 17, 17, 17),
    "O": (14, 17, 17, 17, 17, 17, 14), "P": (30, 17, 17, 30, 16, 16, 16),
    "Q": (14, 17, 17, 17, 21, 18, 13), "R": (30, 17, 17, 30, 20, 18, 17),
    "S": (15, 16, 16, 14, 1, 1, 30), "T": (31, 4, 4, 4, 4, 4, 4),
    "U": (17, 17, 17, 17, 17, 17, 14), "V": (17, 17, 17, 17, 17, 10, 4),
    "W": (17, 17, 17, 21, 21, 27, 17), "X": (17, 17, 10, 4, 10, 17, 17),
    "Y": (17, 17, 10, 4, 4, 4, 4), "Z": (31, 1, 2, 4, 8, 16, 31),
    "0": (14, 17, 17, 17, 17, 17, 14), "1": (4, 12, 4, 4, 4, 4, 14),
    "2": (14, 17, 1, 6, 8, 16, 31), "3": (31, 2, 4, 2, 1, 17, 14),
    "4": (2, 6, 10, 18, 31, 2, 2), "5": (31, 16, 30, 1, 1, 17, 14),
    "6": (6, 8, 16, 30, 17, 17, 14), "7": (31, 1, 2, 4, 8, 8, 8),
    "8": (14, 17, 17, 14, 17, 17, 14), "9": (14, 17, 17, 15, 1, 2, 12),
    "?": (14, 17, 1, 2, 4, 0, 4), "!": (4, 4, 4, 4, 4, 0, 4), "/": (1, 1, 2, 4, 8, 16, 16),
    ".": (0, 0, 0, 0, 0, 12, 12), ",": (0, 0, 0, 0, 12, 4, 8), "'": (4, 4, 8, 0, 0, 0, 0),
    "-": (0, 0, 0, 31, 0, 0, 0), "+": (0, 4, 4, 31, 4, 4, 0),
}

PALETTE = {
    "k": "#2a1a4a", "w": "#fffdf3", "b": "#3b8df5", "r": "#f0305a", "y": "#ffc933",
    "g": "#35b84b", "o": "#f07f2b", "p": "#ffb8c6", "c": "#ffffff", "s": "#d6ecfa",
}

HERO_TOP = (
    "..kkkkkkkkkkkk..", ".kbbbbbbbbbbbbk.", ".kbrbybgbbbbbbk.", ".kbbbbbbbbbbbbk.",
    ".kkkkkkkkkkkkkk.", ".kwwwwwwwwwwwwk.", ".kwwkkwwwwkkwwk.", ".kwwkkwwwwkkwwk.",
    "kkwwkkwwwwkkwwkk",
)
HERO_BOTTOM = (
    "kkwwwwwwwwwwwwkk", ".kkkkkkkkkkkkkk.", "...kwk....kwk...", "...kwk....kwk...",
    "..kook...kook...", "..kkkk...kkkk...",
)
SMILE = "kwwwkwwwwwwkwwwk"
LINE = "kwwwwkkkkkkwwwwk"
FACES = {
    "good": ("kwppwwwwwwwwppwk", SMILE, LINE),
    "mid": ("kwwwwwwwwwwwwwwk", "kwwwwwwwwwwwwwwk", LINE),
    "bad": ("kwwbwwwwwwwwwwwk", LINE, SMILE),
}
HEART = (
    "..kk...kk..", ".krrk.krrk.", "krprrkrrrrk", "krprrrrrrrk", "krrrrrrrrrk",
    ".krrrrrrrk.", "..krrrrrk..", "...krrrk...", "....krk....", ".....k.....",
)
CLOUD = (
    "......cccc......", "....cccccccc....", "..cccccccccccc..", "cccccccccccccccc",
    "cccccccccccccccc", ".ssssssssssssss.",
)

SUN = (
    "....yyy....", ".y.......y.", "...yyyyy...", "..yyyyyyy..", "y.yyyyyyy.y", "y.yyyyyyy.y",
    "y.yyyyyyy.y", "..yyyyyyy..", "...yyyyy...", ".y.......y.", "....yyy....",
)
MOON = (
    "...kkkk....", "..kkkk.....", ".kkkk......", ".kkkk......", "kkkkk......", "kkkkk......",
    "kkkkkk....k", ".kkkkkkkkkk", ".kkkkkkkkk.", "..kkkkkkk..", "....kkk....",
)


def sprite(rows, css):
    """Draw rows of palette letters. A dot is transparent."""
    paths = {}
    for y, row in enumerate(rows):
        for run in re.finditer(r"([a-z])\1*", row):
            size = len(run.group())
            paths.setdefault(run.group(1), []).append(f"M{run.start()} {y}h{size}v1h-{size}z")
    shapes = "".join(f'<path fill="{PALETTE[c]}" d="{"".join(d)}"/>' for c, d in paths.items())
    return (f'<svg class="sprite {css}" viewBox="0 0 {len(rows[0])} {len(rows)}" '
            f'aria-hidden="true">{shapes}</svg>')


def hero(mood):
    return sprite(HERO_TOP + FACES[mood] + HERO_BOTTOM, "hero")


def heart():
    return sprite(HEART, "heart")


def cloud():
    return sprite(CLOUD, "cloud")


def theme_icons():
    """The moon shows in light mode and the sun in dark mode: what a click gives you."""
    return sprite(MOON, "moon") + sprite(SUN, "sun")


def lettering(value):
    """Pixel letters, one SVG per word so lines can wrap.

    Text we have no letters for, such as Japanese, is returned as normal text.
    """
    if not set(value.upper()) <= GLYPHS.keys() | {" "}:
        return esc(value)
    words = ""
    for word in value.upper().split():
        path = "".join(
            f"M{index * 6 + column} {y}h1v1h-1z"
            for index, letter in enumerate(word)
            for y, bits in enumerate(GLYPHS[letter])
            for column in range(5) if bits >> (4 - column) & 1
        )
        words += f'<svg viewBox="0 0 {len(word) * 6 - 1} 7"><path d="{path}"/></svg>'
    return f'<span class="pixels" aria-hidden="true">{words}</span><span class="sr">{esc(value)}</span>'
