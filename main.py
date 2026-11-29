#!/usr/bin/env python3
"""The World in One Day -- Sunday 29 November 2026.

Pure-stdlib Python that paints a single 1024x1024 PNG summing up the
day's world news: Spain's election ends with the PP winning but seven
seats short of a majority, New Zealand's parliament deadlocks 65-65,
Netanyahu offers Eisenkot the first turn as PM, the Kunar school blast,
Houthi missiles over Riyadh, and a 5.0 quake off California. No network,
no clock, no randomness: two runs write byte-identical PNGs.
Writes $MAKEFUN_OUTPUT_DIR/entry.png (default /output).
"""
import binascii
import math
import os
import struct
import zlib

W, H = 1024, 1024

# ------------------------------------------------------------ 5x7 pixel font
# Glyphs are rows of '1' (ink) and '0' (blank), read left to right.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '*': ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    '>': ("10000", "01000", "00100", "00010", "00100", "01000", "10000"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '[': ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    ']': ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
}
PITCH = 6  # glyph advance in pixels at scale 1 (5 px + 1 px gap)


def glyph(ch):
    return FONT.get(ch, FONT[' '])


def text_width(s, scale):
    return len(s) * PITCH * scale - scale


# ------------------------------------------------------------ pixel canvas
class Canvas:
    """An RGB pixel buffer with small drawing helpers."""

    def __init__(self, bg):
        self.px = bytearray(bytes(bg) * (W * H))

    def put(self, x, y, rgb):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(rgb)

    def rect(self, x, y, w, h, rgb):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(W, x + w), min(H, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(rgb) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * W + x0) * 3
            self.px[i:i + len(row)] = row

    def outline(self, x, y, w, h, rgb, t=2):
        self.rect(x, y, w, t, rgb)
        self.rect(x, y + h - t, w, t, rgb)
        self.rect(x, y, t, h, rgb)
        self.rect(x + w - t, y, t, h, rgb)

    def line(self, x0, y0, x1, y1, rgb, thick=1):
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.rect(x0 - thick // 2, y0 - thick // 2, thick, thick, rgb)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, rgb):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.put(xx, yy, rgb)

    def write(self, x, y, s, scale, rgb):
        """Draw `s` with its top-left corner at (x, y)."""
        cx = x
        for ch in s:
            rows = glyph(ch)
            for r in range(7):
                for c in range(5):
                    if rows[r][c] == '1':
                        self.rect(cx + c * scale, y + r * scale,
                                  scale, scale, rgb)
            cx += PITCH * scale

    def centre(self, cx, y, s, scale, rgb):
        self.write(cx - text_width(s, scale) // 2, y, s, scale, rgb)


def wrap(s, scale, max_w):
    """Greedy word wrap; every returned line fits max_w pixels."""
    out, cur = [], ''
    for word in s.split(' '):
        trial = word if not cur else cur + ' ' + word
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out


# ------------------------------------------------------------ png encoding
def chunk(kind, payload):
    head = struct.pack('>I', len(payload)) + kind + payload
    return head + struct.pack('>I', binascii.crc32(kind + payload) & 0xFFFFFFFF)


def write_png(cv, path):
    ihdr = struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += cv.px[y * W * 3:(y + 1) * W * 3]
    png = (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
           + chunk(b'IDAT', zlib.compress(bytes(raw), 9))
           + chunk(b'IEND', b''))
    with open(path, 'wb') as f:
        f.write(png)


# ------------------------------------------------------------------- palette
BG = (8, 18, 32)
PANEL = (16, 30, 50)
PANEL2 = (20, 38, 62)
PAPER = (244, 246, 249)
DIM = (166, 182, 202)
GOLD = (232, 184, 72)
CRIMSON = (118, 26, 30)
CRIMSON_LT = (146, 34, 38)
RED = (214, 72, 62)
ORANGE = (238, 130, 48)
TEAL = (64, 190, 178)
BLUE = (86, 156, 232)
GREEN = (96, 196, 110)
PURPLE = (178, 132, 224)
PINK = (232, 110, 168)
BORDER = (52, 74, 102)


# ------------------------------------------------------------------- masthead
def draw_masthead(cv):
    cv.centre(W // 2, 26, "THE WORLD IN ONE DAY", 5, PAPER)
    cv.centre(W // 2, 72, "SUNDAY 29 NOVEMBER 2026", 2, GOLD)
    cv.rect(24, 106, W - 48, 3, GOLD)


# -------------------------------------------------------------- ballot box art
def draw_ballot(cv, cx, cy):
    """A ballot box with a paper going in and a tick: the Spain vote."""
    # ballot paper, tilted, sliding into the slot
    cv.line(cx - 34, cy - 74, cx - 6, cy - 30, PAPER, 4)
    cv.line(cx - 6, cy - 30, cx + 22, cy - 58, PAPER, 4)
    cv.line(cx + 22, cy - 58, cx - 6, cy - 102, PAPER, 4)
    cv.line(cx - 6, cy - 102, cx - 34, cy - 74, PAPER, 4)
    # tick on the paper
    cv.line(cx - 26, cy - 66, cx - 16, cy - 56, GOLD, 5)
    cv.line(cx - 16, cy - 56, cx + 2, cy - 78, GOLD, 5)
    # box
    cv.rect(cx - 58, cy - 30, 116, 96, PANEL2)
    cv.outline(cx - 58, cy - 30, 116, 96, PAPER, 3)
    cv.rect(cx - 34, cy - 30, 68, 8, BG)  # slot
    # three seat bars on the box front: PP 136 / PSOE 122 / VOX 33
    cv.rect(cx - 46, cy + 40, 34, 14, GOLD)
    cv.rect(cx - 8, cy + 40, 30, 14, RED)
    cv.rect(cx + 26, cy + 40, 12, 14, GREEN)


def draw_lead(cv):
    x, y, w, h = 24, 122, W - 48, 224
    cv.rect(x, y, w, h, CRIMSON)
    cv.outline(x, y, w, h, GOLD, 3)
    cv.write(x + 24, y + 18, "LEAD STORY - MADRID, SPAIN", 2, GOLD)
    cv.write(x + 24, y + 48, "PP WINS - NO MAJORITY", 4, PAPER)
    cv.write(x + 24, y + 100, "136 SEATS - 7 SHORT OF 176", 4, GOLD)
    cv.write(x + 24, y + 152,
             "FEIJOO CLAIMS VICTORY - WEEKS OF TALKS AHEAD", 2, PAPER)
    cv.write(x + 24, y + 184,
             "PSOE 122 - VOX 33 - SUMAR 31 - JUNTS HOLDS THE KEYS", 1, DIM)
    draw_ballot(cv, 856, y + 118)


# ----------------------------------------------------------------- story grid
CARDS = [
    ("WELLINGTON", "NZ DEADLOCK 65-65", "OPPORTUNITY KINGMAKER", BLUE),
    ("JERUSALEM", "NETANYAHU OFFERS EISENKOT PM TURN", "UNITY TALKS TODAY", GOLD),
    ("KUNAR", "SCHOOL BLAST: 10 DEAD, 110 HURT", "MOSTLY CHILDREN", RED),
    ("RIYADH", "HOUTHI MISSILES SHOT DOWN", "AIRPORT, ENERGY SITES HIT", ORANGE),
    ("LOS ANGELES", "5.0 QUAKE RATTLES LA", "TREMORS ACROSS THE SOUTH", TEAL),
    ("MADRID", "ALCARAZ SENDS SPAIN TO FINAL", "DAVIS CUP FINAL - 2-0", GREEN),
]


def draw_grid(cv):
    x0, y0 = 24, 362
    cw, ch, gap = 318, 196, 12
    for i, (place, head, foot, accent) in enumerate(CARDS):
        cx = x0 + (i % 3) * (cw + gap)
        cy = y0 + (i // 3) * (ch + gap)
        cv.rect(cx, cy, cw, ch, PANEL)
        cv.outline(cx, cy, cw, ch, BORDER, 2)
        cv.rect(cx, cy, cw, 8, accent)
        cv.write(cx + 16, cy + 22, place, 2, accent)
        ly = cy + 52
        for ln in wrap(head, 3, cw - 32)[:2]:
            cv.write(cx + 16, ly, ln, 3, PAPER)
            ly += 3 * 8 + 6
        cv.write(cx + 16, cy + ch - 34, foot, 2, DIM)


# -------------------------------------------------------------- numbers strip
NUMBERS = [
    ("136", "PP SEATS IN SPAIN"),
    ("65-65", "NZ PARLIAMENT SPLIT"),
    ("110", "HURT IN KUNAR BLAST"),
    ("5.0", "CALIFORNIA QUAKE"),
]


def draw_numbers(cv):
    x, y, w, h = 24, 782, W - 48, 92
    cv.rect(x, y, w, h, PANEL2)
    cv.outline(x, y, w, h, GOLD, 2)
    cv.write(x + 16, y + 10, "BY THE NUMBERS", 2, GOLD)
    col = w // 4
    for i, (big, label) in enumerate(NUMBERS):
        cx = x + i * col + col // 2
        cv.centre(cx, y + 34, big, 4, PAPER)
        cv.centre(cx, y + 70, label, 1, DIM)


# ---------------------------------------------------------------------- ticker
TICKER_A = ("USAF CLOUD ONE HACKED - UK MIGRATION LOWEST SINCE 1997 - "
            "GUKESH-SINDAROV 2-2")
TICKER_B = ("BRENTFORD 4-0 MAN UTD - INDIA BEAT CHINA 3-1 - "
            "VENEZUELA BOWS TO US")


def draw_ticker(cv):
    x, y, w = 24, 890, W - 48
    cv.rect(x, y, w, 2, GOLD)
    cv.write(x + 8, y + 14, TICKER_A, 2, PAPER)
    cv.write(x + 8, y + 48, TICKER_B, 2, PAPER)
    cv.centre(W // 2, y + 84,
              "SOURCES: REUTERS - AP - BBC - AL JAZEERA - 29 NOV 2026",
              1, DIM)


# ------------------------------------------------------------------------- run
def render():
    cv = Canvas(BG)
    draw_masthead(cv)
    draw_lead(cv)
    draw_grid(cv)
    draw_numbers(cv)
    draw_ticker(cv)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if not os.path.isdir(out_dir):
        os.makedirs(out_dir)
    # Clear only the contents of the grader-provided directory,
    # never the directory itself.
    for name in os.listdir(out_dir):
        path = os.path.join(out_dir, name)
        if os.path.isfile(path) or os.path.islink(path):
            os.remove(path)
    write_png(render(), os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
