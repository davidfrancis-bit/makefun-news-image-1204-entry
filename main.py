#!/usr/bin/env python3
"""Render the WORLD NEWS front page for Friday 4 December 2026.

Pure Python standard library only: the framebuffer is a plain byte
array, the PNG writer is struct + zlib, and the lettering is a small
5x7 bitmap font drawn at integer scales. No network, no randomness,
no clock, so two runs write byte-identical PNGs.

Usage: python3 main.py
Writes entry.png (1024x1024, under 1 MiB) to MAKEFUN_OUTPUT_DIR,
or to the directory holding this script.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (253, 248, 238)
INK = (24, 24, 24)
BODY = (58, 56, 50)
NAVY = (24, 40, 72)
RED = (177, 0, 8)
GOLD = (176, 132, 40)
GREEN = (34, 120, 70)
HAIR = (198, 188, 168)
DATE = (216, 210, 194)

# 5x7 bitmap font: each glyph is 7 rows of 5 bits, "1" = ink.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "\u2022": ("00000", "00000", "01110", "01110", "01110", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "x": ("00000", "10001", "01010", "00100", "01010", "10001", "00000"),
}


class Canvas:
    """An RGB framebuffer with tiny raster drawing helpers."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(bytes(bg) * (w * h))

    def rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.buf[i:i + len(row)] = row

    def disc(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(r * r - dy * dy))
            self.rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)

    def ellipse(self, cx, cy, rx, ry, color):
        for dy in range(-ry, ry + 1):
            frac = 1.0 - (dy * dy) / float(ry * ry)
            dx = int(rx * math.sqrt(max(0.0, frac)))
            self.rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)

    def poly(self, pts, color):
        ys = [p[1] for p in pts]
        top = int(math.floor(min(ys)))
        bottom = int(math.ceil(max(ys)))
        n = len(pts)
        for y in range(top, bottom + 1):
            xs = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    t = (y - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.rect(int(xs[i]), y, int(xs[i + 1]) - int(xs[i]) + 1, 1, color)

    def text(self, x, y, txt, scale, color):
        txt = txt.upper().replace("\u2014", "-").replace("\u2013", "-")
        cx = x
        for ch in txt:
            glyph = FONT.get(ch, FONT[" "])
            for r, row in enumerate(glyph):
                for c, bit in enumerate(row):
                    if bit == "1":
                        self.rect(cx + c * scale, y + r * scale, scale, scale, color)
            cx += 6 * scale
        return cx

    def text_w(self, txt, scale):
        return (len(txt) * 6 - 1) * scale if txt else 0

    def text_center(self, cx, y, txt, scale, color):
        self.text(cx - self.text_w(txt, scale) // 2, y, txt, scale, color)

    def wrap(self, txt, scale, width):
        lines = []
        cur = ""
        for word in txt.split():
            trial = word if not cur else cur + " " + word
            if self.text_w(trial, scale) <= width:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines


def icon_burst(cv, x, y, s, color):
    """Twelve-point starburst (explosion) inside an s x s box."""
    cx, cy = x + s // 2, y + s // 2
    outer = s // 2
    pts = []
    for i in range(24):
        ang = math.pi * i / 12
        r = outer if i % 2 == 0 else outer * 0.45
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    cv.poly(pts, color)
    cv.disc(cx, cy, int(outer * 0.28), PAPER)


def icon_dome(cv, x, y, s, color):
    """Parliament dome: plinth, columns, pediment and a tall dome."""
    base = y + s - 5
    cv.rect(x, base, s, 5, color)
    col_top = base - 14
    col_w = 7
    gap = (s - 2 - 5 * col_w) / 4.0
    for i in range(5):
        cx = int(x + 1 + i * (col_w + gap))
        cv.rect(cx, col_top, col_w, 14, color)
    ent = col_top - 5
    cv.rect(x + 1, ent, s - 2, 5, color)
    ped = ent - 6
    cv.poly([(x + 4, ent), (x + s - 4, ent), (x + s // 2, ped)], color)
    top = ped
    pts = []
    steps = 24
    for i in range(steps + 1):
        ang = math.pi + math.pi * i / steps
        pts.append((x + s // 2 + (s // 2 - 6) * math.cos(ang),
                    top + (s // 4) * math.sin(ang)))
    cv.poly(pts, color)
    cv.rect(x + s // 2 - 2, top - s // 4 - 5, 4, 5, color)
    cv.disc(x + s // 2, top - s // 4 - 7, 3, color)


def icon_chip(cv, x, y, s, color):
    """Microchip: pinned square body with an inner die."""
    pin = max(3, s // 10)
    body = s - 2 * pin
    for i in range(3):
        off = pin + body * (0.18 + 0.32 * i)
        cv.rect(int(x + off), y, pin, pin, color)
        cv.rect(int(x + off), y + s - pin, pin, pin, color)
        cv.rect(x, int(y + off), pin, pin, color)
        cv.rect(x + s - pin, int(y + off), pin, pin, color)
    cv.rect(x + pin, y + pin, body, body, color)
    cv.rect(x + pin + body // 4, y + pin + body // 4, body // 2, body // 2, PAPER)
    cv.rect(x + pin + body // 2 - 3, y + pin + body // 2 - 3, 6, 6, color)


def icon_flags(cv, x, y, s, color=None):
    """Two crossed flags on poles."""
    cv.rect(x + 10, y + 4, 4, s - 4, INK)
    cv.rect(x + s - 14, y + 4, 4, s - 4, INK)
    cv.disc(x + 12, y + 4, 4, GOLD)
    cv.disc(x + s - 12, y + 4, 4, GOLD)
    cv.poly([(x + 14, y + 8), (x + s // 2 + 4, y + 8),
             (x + s // 2 - 4, y + s // 2), (x + 14, y + s // 2)], RED)
    cv.poly([(x + s - 14, y + 8), (x + s // 2 - 4, y + 8),
             (x + s // 2 + 4, y + s // 2), (x + s - 14, y + s // 2)], GREEN)


def icon_chess(cv, x, y, s, color=None):
    """4x4 chessboard with two pieces."""
    n = 4
    cell = s // n
    for r in range(n):
        for c in range(n):
            fill = NAVY if (r + c) % 2 == 0 else PAPER
            cv.rect(x + c * cell, y + r * cell, cell, cell, fill)
    cv.rect(x, y, s, 3, INK)
    cv.rect(x, y + s - 3, s, 3, INK)
    cv.rect(x, y, 3, s, INK)
    cv.rect(x + s - 3, y, 3, s, INK)
    cv.disc(x + int(1.5 * cell), y + int(0.5 * cell), cell // 3, RED)
    cv.disc(x + int(2.5 * cell), y + int(2.5 * cell), cell // 3, GOLD)


def column(cv, x, y, w, icon, headline, body):
    """One grid story: small icon, headline beside it, body below."""
    icon(cv, x, y, 56, NAVY)
    yy = y + 2
    for line in cv.wrap(headline, 4, w - 68):
        cv.text(x + 68, yy, line, 4, INK)
        yy += 34
    by = y + 110
    for line in cv.wrap(body, 3, w):
        cv.text(x, by, line, 3, BODY)
        by += 24
    return by


def build():
    cv = Canvas(W, H, PAPER)
    # Frame.
    cv.rect(6, 6, W - 12, 4, NAVY)
    cv.rect(6, H - 10, W - 12, 4, NAVY)
    cv.rect(6, 6, 4, H - 12, NAVY)
    cv.rect(W - 10, 6, 4, H - 12, NAVY)
    # Masthead.
    cv.rect(10, 10, W - 20, 126, NAVY)
    cv.text_center(W // 2, 34, "WORLD NEWS", 10, PAPER)
    cv.text_center(W // 2, 108, "FRIDAY, 4 DECEMBER 2026", 3, DATE)
    cv.rect(10, 136, W - 20, 8, RED)
    # Lead story: Kyiv mall strike.
    cv.text(36, 158, "RUSSIA STRIKES KYIV MALL", 6, INK)
    yy = 216
    lead = ("Russian forces hit a Kyiv shopping mall on the third straight "
            "day of attacks, killing four people.")
    for line in cv.wrap(lead, 4, 620):
        cv.text(36, yy, line, 4, BODY)
        yy += 34
    icon_burst(cv, 800, 200, 180, RED)
    cv.rect(36, 400, 952, 2, HAIR)
    # Second row: India, Nvidia chips.
    column(cv, 36, 416, 452, icon_dome, "INDIA PASSES WOMEN'S SEATS BILL",
           "The Rajya Sabha approved the delimitation and women's "
           "reservation bills by 177 votes to 65.")
    column(cv, 536, 416, 452, icon_chip, "HUANG: AI CHIPS SMUGGLED TO CHINA",
           "Nvidia chief Jensen Huang told the US Senate that AI chips "
           "were being diverted to China.")
    cv.rect(36, 640, 952, 2, HAIR)
    # Third row: Hasina, Gukesh.
    column(cv, 36, 656, 452, icon_flags, "HASINA DELAYS RETURN HOME",
           "Bangladesh's former prime minister postponed her planned "
           "return home.")
    column(cv, 536, 656, 452, icon_chess, "GUKESH DRAWS GAME 7",
           "World champion Gukesh Dommaraju drew Game 7 against "
           "Javokhir Sindarov.")
    # Footer: also in the news.
    cv.rect(36, 900, 952, 2, HAIR)
    cv.text(36, 914, "ALSO IN THE NEWS", 3, RED)
    cv.text(36, 942, "\u2022", 3, RED)
    cv.text(54, 942, "NEPAL DECLARES 3,915 FLOOD-MISSING PEOPLE DEAD", 3, INK)
    cv.text(36, 968, "\u2022", 3, RED)
    cv.text(54, 968, "M4.0 QUAKE OFF THE LOS ANGELES COAST", 3, INK)
    return cv


def write_png(path, cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.buf[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    blob = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(blob)


if __name__ == "__main__":
    canvas = build()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        out_dir = os.path.dirname(os.path.abspath(__file__))
    write_png(os.path.join(out_dir, "entry.png"), canvas)
