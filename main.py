"""News image for Thursday 3 December 2026.

Draws one 1024x1024 PNG front page with the Python standard
library only. No network, no randomness, no clock: two runs
write identical bytes to /output/entry.png.
"""

import binascii
import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (247, 243, 232)
INK = (24, 28, 38)
NAVY = (18, 32, 64)
RED = (190, 32, 40)
GOLD = (214, 154, 32)
TEAL = (16, 110, 110)
PLUM = (96, 44, 92)
RUST = (172, 84, 32)
SLATE = (64, 76, 92)
GREEN = (44, 110, 64)
SKY = (86, 140, 180)
WHITE = (255, 255, 255)
GREY = (110, 110, 104)
LIGHT = (236, 230, 214)

# 5x7 bitmap font. Each glyph is 7 rows of 5 pixels, '#' is ink.
FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    " ": [".....", ".....", ".....", ".....", ".....", ".....", "....."],
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    ",": [".....", ".....", ".....", ".....", ".##..", ".#...", "#...."],
    ":": [".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."],
    ";": [".....", ".##..", ".##..", ".....", ".##..", ".#...", "#...."],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "/": ["....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."],
    "(": ["...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."],
    ")": [".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    "?": [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
    "%": ["##..#", "##.#.", "....#", "...#.", "..#..", ".#...", "#..##"],
    "&": [".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"],
}


class Canvas:
    def __init__(self, width, height, colour):
        self.width = width
        self.height = height
        self.pixels = bytearray(width * height * 3)
        for i in range(width * height):
            self.pixels[i * 3] = colour[0]
            self.pixels[i * 3 + 1] = colour[1]
            self.pixels[i * 3 + 2] = colour[2]

    def set_px(self, x, y, colour):
        if 0 <= x < self.width and 0 <= y < self.height:
            j = (y * self.width + x) * 3
            self.pixels[j] = colour[0]
            self.pixels[j + 1] = colour[1]
            self.pixels[j + 2] = colour[2]

    def fill_rect(self, x, y, w, h, colour):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set_px(xx, yy, colour)

    def frame_rect(self, x, y, w, h, colour, thick=3):
        self.fill_rect(x, y, w, thick, colour)
        self.fill_rect(x, y + h - thick, w, thick, colour)
        self.fill_rect(x, y, thick, h, colour)
        self.fill_rect(x + w - thick, y, thick, h, colour)

    def fill_circle(self, cx, cy, radius, colour):
        for yy in range(cy - radius, cy + radius + 1):
            for xx in range(cx - radius, cx + radius + 1):
                dx = xx - cx
                dy = yy - cy
                if dx * dx + dy * dy <= radius * radius:
                    self.set_px(xx, yy, colour)

    def draw_line(self, x0, y0, x1, y1, colour, thick=3):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            x = x0 + (x1 - x0) * i // steps
            y = y0 + (y1 - y0) * i // steps
            half = thick // 2
            self.fill_rect(x - half, y - half, thick, thick, colour)

    def text_width(self, text, scale):
        if not text:
            return 0
        return len(text) * 6 * scale - scale

    def draw_text(self, x, y, text, colour, scale=2):
        cx = x
        for ch in text.upper():
            glyph = FONT.get(ch, FONT["?"])
            for row in range(7):
                line = glyph[row]
                for col in range(5):
                    if line[col] == "#":
                        self.fill_rect(
                            cx + col * scale, y + row * scale, scale, scale, colour
                        )
            cx += 6 * scale
        return cx

    def draw_text_centred(self, cx, y, text, colour, scale=2):
        w = self.text_width(text, scale)
        self.draw_text(cx - w // 2, y, text, colour, scale)

    def wrap_text(self, text, scale, max_width):
        words = text.split()
        lines = []
        current = ""
        for word in words:
            trial = word if not current else current + " " + word
            if self.text_width(trial, scale) <= max_width:
                current = trial
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
        return lines

    def draw_wrapped(self, x, y, text, colour, scale, max_width, leading=None):
        if leading is None:
            leading = 9 * scale
        lines = self.wrap_text(text, scale, max_width)
        yy = y
        for line in lines:
            self.draw_text(x, yy, line, colour, scale)
            yy += leading
        return yy


def png_chunk(kind, data):
    body = kind + data
    crc = binascii.crc32(body) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + body + struct.pack(">I", crc)


def encode_png(canvas):
    raw = bytearray()
    row_bytes = canvas.width * 3
    for y in range(canvas.height):
        raw.append(0)
        start = y * row_bytes
        raw.extend(canvas.pixels[start:start + row_bytes])
    compressed = zlib.compress(bytes(raw), 9)
    ihdr = struct.pack(">IIBBBBB", canvas.width, canvas.height, 8, 2, 0, 0, 0)
    out = bytearray()
    out.extend(b"\x89PNG\r\n\x1a\n")
    out.extend(png_chunk(b"IHDR", ihdr))
    out.extend(png_chunk(b"IDAT", compressed))
    out.extend(png_chunk(b"IEND", b""))
    return bytes(out)


def draw_icon(canvas, kind, x, y, colour):
    if kind == "kyiv":
        canvas.fill_rect(x, y + 12, 54, 26, colour)
        canvas.fill_rect(x + 6, y + 18, 8, 8, WHITE)
        canvas.fill_rect(x + 20, y + 18, 8, 8, WHITE)
        canvas.fill_rect(x + 34, y + 18, 8, 8, WHITE)
        canvas.draw_line(x + 66, y + 2, x + 82, y + 18, RED, 4)
        canvas.draw_line(x + 82, y + 2, x + 66, y + 18, RED, 4)
        canvas.fill_circle(x + 74, y + 10, 4, RED)
    elif kind == "hormuz":
        canvas.fill_rect(x, y + 24, 84, 12, colour)
        canvas.fill_rect(x + 14, y + 12, 34, 12, colour)
        canvas.fill_circle(x + 64, y + 8, 9, RED)
        canvas.fill_circle(x + 64, y + 8, 4, GOLD)
        canvas.draw_line(x, y + 40, x + 84, y + 40, SKY, 4)
    elif kind == "nepal":
        canvas.draw_line(x, y + 36, x + 26, y + 6, colour, 5)
        canvas.draw_line(x + 26, y + 6, x + 52, y + 36, colour, 5)
        canvas.draw_line(x + 34, y + 36, x + 56, y + 14, colour, 5)
        canvas.draw_line(x + 56, y + 14, x + 78, y + 36, colour, 5)
        canvas.fill_circle(x + 26, y + 8, 5, WHITE)
        canvas.draw_line(x, y + 40, x + 84, y + 40, SKY, 4)
    elif kind == "nvidia":
        canvas.fill_rect(x + 18, y + 6, 48, 32, colour)
        canvas.fill_rect(x + 30, y + 14, 24, 16, WHITE)
        for px in (x + 8, x + 30, x + 52, x + 72):
            canvas.fill_rect(px, y + 14, 6, 6, colour)
            canvas.fill_rect(px, y + 26, 6, 6, colour)
    elif kind == "gaza":
        canvas.draw_line(x + 8, y + 36, x + 42, y + 8, colour, 5)
        canvas.draw_line(x + 42, y + 8, x + 76, y + 36, colour, 5)
        canvas.draw_line(x + 8, y + 36, x + 76, y + 36, colour, 5)
        for rx in (x + 4, x + 24, x + 60, x + 78):
            canvas.draw_line(rx, y, rx - 5, y + 12, SKY, 3)
        canvas.draw_line(x, y + 40, x + 84, y + 40, SKY, 4)
    elif kind == "planet":
        canvas.fill_circle(x + 22, y + 20, 14, GOLD)
        canvas.fill_circle(x + 22, y + 20, 8, RED)
        canvas.fill_rect(x + 52, y + 4, 10, 28, colour)
        canvas.fill_circle(x + 57, y + 36, 8, RED)
        canvas.draw_line(x + 62, y + 10, x + 78, y + 10, colour, 3)
        canvas.draw_line(x + 62, y + 20, x + 78, y + 20, colour, 3)


def draw_panel(canvas, x, y, w, h, accent, place, headline, body, icon):
    canvas.fill_rect(x, y, w, h, WHITE)
    canvas.frame_rect(x, y, w, h, INK, 3)
    canvas.fill_rect(x, y, w, 44, accent)
    canvas.draw_text(x + 14, y + 10, place, WHITE, 3)
    canvas.draw_wrapped(x + 14, y + 56, headline, INK, 3, w - 28, 30)
    canvas.draw_wrapped(x + 14, y + 122, body, SLATE, 2, w - 28, 20)
    canvas.fill_rect(x + w - 108, y + h - 52, 96, 44, WHITE)
    draw_icon(canvas, icon, x + w - 104, y + h - 50, accent)


def build_image():
    canvas = Canvas(W, H, PAPER)
    # Header band.
    canvas.fill_rect(0, 0, W, 150, NAVY)
    canvas.fill_rect(0, 150, W, 8, RED)
    canvas.draw_text_centred(W // 2, 18, "THURSDAY 3 DECEMBER 2026", WHITE, 4)
    canvas.draw_text_centred(W // 2, 62, "THE WORLD IN ONE IMAGE", GOLD, 3)
    canvas.draw_text_centred(
        W // 2, 104, "WORLD NEWS SUMMED UP FOR 3 DEC 2026", WHITE, 2
    )
    # Six story panels, two columns by three rows.
    margin = 24
    gap = 16
    panel_w = (W - margin * 2 - gap) // 2
    panel_h = 214
    top = 178
    panels = [
        (
            RED,
            "KYIV, UKRAINE",
            "Drones hit shops, 6 dead",
            "Russian drones killed at least 6, hurt 53 around Kyiv, 3rd day of attacks. Shops roof hit.",
            "kyiv",
        ),
        (
            NAVY,
            "STRAIT OF HORMUZ",
            "Tanker on fire after mine",
            "Oil tanker exploded, caught fire after hitting a sea mine leaving the strait, IRGC Navy said.",
            "hormuz",
        ),
        (
            TEAL,
            "NEPAL",
            "3,915 flood missing dead",
            "Nearly 4,000 missing since August floods declared legally dead, clearing death certificates.",
            "nepal",
        ),
        (
            PLUM,
            "WASHINGTON, USA",
            "Nvidia chief faces Senate",
            "Nvidia CEO Jensen Huang was due to face Senate Banking questions on China and AI chips.",
            "nvidia",
        ),
        (
            RUST,
            "GAZA",
            "Storms flood 20,000 tents",
            "Winter rain flooded shelters. US-led force said up to 500 troops could deploy in 60 days.",
            "gaza",
        ),
        (
            GREEN,
            "THE PLANET",
            "Record heat, El Nino peak",
            "November about 2.05C above preindustrial, prelim data. Strongest El Nino on record nears peak.",
            "planet",
        ),
    ]
    for idx, (accent, place, headline, body, icon) in enumerate(panels):
        col = idx % 2
        row = idx // 2
        px = margin + col * (panel_w + gap)
        py = top + row * (panel_h + gap)
        draw_panel(
            canvas, px, py, panel_w, panel_h, accent, place, headline, body, icon
        )
    # Footer ticker.
    footer_y = top + 3 * panel_h + 2 * gap + 12
    canvas.fill_rect(margin, footer_y, W - margin * 2, 118, INK)
    canvas.draw_text(margin + 14, footer_y + 10, "ALSO ON 3 DECEMBER", GOLD, 2)
    ticker = (
        "Israel coalition fight: Eisenkot vs Netanyahu. "
        "Germany summons Russia envoy over Kyiv embassy. "
        "India redraws parliament map. China shows stealth jet. "
        "Bad Bunny tops Spotify Wrapped a 5th time."
    )
    canvas.draw_wrapped(
        margin + 14, footer_y + 34, ticker, WHITE, 2, W - margin * 2 - 28, 20
    )
    canvas.draw_text_centred(
        W // 2,
        footer_y + 96,
        "FROM REUTERS, AP AND AL JAZEERA REPORTS OF 3 DEC 2026",
        GOLD,
        2,
    )
    return canvas


def main():
    canvas = build_image()
    data = encode_png(canvas)
    target = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
        with open(target, "wb") as handle:
            handle.write(data)
    except OSError:
        with open("entry.png", "wb") as handle:
            handle.write(data)


if __name__ == "__main__":
    main()
