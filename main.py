#!/usr/bin/env python3
"""Draw a one-page world news summary for Sunday 29 November 2026.

Pure standard library: the PNG is encoded with zlib and struct only.
The program writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).
"""
import binascii
import os
import struct
import zlib

W, H = 1024, 1024

# Palette
PAPER = (247, 243, 234)
INK = (26, 26, 46)
NAVY = (18, 32, 64)
GOLD = (216, 164, 65)
WHITE = (255, 255, 255)
GREY = (90, 90, 100)
RED = (178, 44, 44)
TEAL = (18, 110, 110)
ORANGE = (204, 110, 30)
PURPLE = (92, 60, 140)
GREEN = (52, 120, 70)
BLUE = (40, 90, 160)

# 5x7 bitmap font: each glyph is 7 rows of 5 bits.
FONT = {
    "A": [0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11],
    "B": [0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E],
    "C": [0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E],
    "D": [0x1C, 0x12, 0x11, 0x11, 0x11, 0x12, 0x1C],
    "E": [0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F],
    "F": [0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10],
    "G": [0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F],
    "H": [0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11],
    "I": [0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E],
    "J": [0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C],
    "K": [0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11],
    "L": [0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F],
    "M": [0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11],
    "N": [0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11],
    "O": [0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E],
    "P": [0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10],
    "Q": [0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D],
    "R": [0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11],
    "S": [0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E],
    "T": [0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04],
    "U": [0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E],
    "V": [0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04],
    "W": [0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11],
    "X": [0x11, 0x0A, 0x04, 0x04, 0x04, 0x0A, 0x11],
    "Y": [0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04],
    "Z": [0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F],
    "0": [0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E],
    "1": [0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E],
    "2": [0x0E, 0x11, 0x01, 0x02, 0x04, 0x08, 0x1F],
    "3": [0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E],
    "4": [0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02],
    "5": [0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E],
    "6": [0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E],
    "7": [0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08],
    "8": [0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E],
    "9": [0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C],
    " ": [0, 0, 0, 0, 0, 0, 0],
    ".": [0, 0, 0, 0, 0, 0x0C, 0x0C],
    ",": [0, 0, 0, 0, 0x0C, 0x04, 0x08],
    ":": [0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0],
    ";": [0, 0x0C, 0x0C, 0, 0x0C, 0x04, 0x08],
    "-": [0, 0, 0, 0x1F, 0, 0, 0],
    "'": [0x04, 0x04, 0x08, 0, 0, 0, 0],
    "!": [0x04, 0x04, 0x04, 0x04, 0x04, 0, 0x04],
    "?": [0x0E, 0x11, 0x01, 0x02, 0x04, 0, 0x04],
    "/": [0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10],
    "(": [0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02],
    ")": [0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08],
    "%": [0x18, 0x19, 0x02, 0x04, 0x08, 0x13, 0x03],
    "$": [0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04],
    "+": [0, 0x04, 0x04, 0x1F, 0x04, 0x04, 0],
    "&": [0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D],
    '"': [0x0A, 0x0A, 0x0A, 0, 0, 0, 0],
}


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        row = bytes(color) * w
        for yy in range(y, y + h):
            if 0 <= yy < self.h:
                i = (yy * self.w + x) * 3
                self.px[i:i + w * 3] = row

    def frame(self, x, y, w, h, color, t=3):
        self.rect(x, y, w, t, color)
        self.rect(x, y + h - t, w, t, color)
        self.rect(x, y, t, h, color)
        self.rect(x + w - t, y, t, h, color)

    def circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, color)

    def line(self, x0, y0, x1, y1, color, t=3):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            x = x0 + (x1 - x0) * s // steps
            y = y0 + (y1 - y0) * s // steps
            self.rect(x - t // 2, y - t // 2, t, t, color)

    def text(self, x, y, s, color, scale=3, bold=False):
        cx = x
        for ch in s.upper():
            glyph = FONT.get(ch, FONT["?"])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits & (0x10 >> col):
                        self.rect(cx + col * scale, y + row * scale, scale, scale, color)
                        if bold:
                            self.rect(cx + col * scale + 1, y + row * scale, scale, scale, color)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale=3):
        return len(s) * 6 * scale

    def text_c(self, cx, y, s, color, scale=3, bold=False):
        self.text(cx - self.text_w(s, scale) // 2, y, s, color, scale, bold)


def wrap(s, max_chars):
    words, lines, cur = s.split(), [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > max_chars:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    return lines


def draw_ballot(cv, x, y, color):
    cv.frame(x, y + 18, 64, 40, color, 4)
    cv.rect(x + 14, y + 10, 36, 8, color)
    cv.rect(x + 22, y - 16, 20, 26, WHITE)
    cv.frame(x + 22, y - 16, 20, 26, color, 3)
    cv.line(x + 27, y - 4, x + 31, y + 2, color, 3)
    cv.line(x + 31, y + 2, x + 38, y - 10, color, 3)


def draw_ship(cv, x, y, color):
    cv.rect(x, y + 26, 70, 10, color)
    cv.line(x, y + 36, x + 10, y + 46, color, 4)
    cv.line(x + 70, y + 36, x + 60, y + 46, color, 4)
    cv.rect(x + 10, y + 36, 50, 10, color)
    cv.rect(x + 14, y + 12, 18, 14, color)
    cv.rect(x + 36, y + 16, 22, 10, color)
    for dx in (4, 24, 44):
        cv.line(x + dx, y + 56, x + dx + 8, y + 50, TEAL, 3)
        cv.line(x + dx + 8, y + 50, x + dx + 16, y + 56, TEAL, 3)


def draw_quake(cv, x, y, color):
    pts = [(0, 30), (12, 30), (20, 8), (30, 46), (38, 18), (46, 34), (54, 30), (70, 30)]
    for a, b in zip(pts, pts[1:]):
        cv.line(x + a[0], y + a[1], x + b[0], y + b[1], color, 4)


def draw_burst(cv, x, y, color):
    cv.circle(x + 35, y + 28, 12, color)
    for dx, dy in [(-30, -16), (30, -16), (-34, 8), (34, 8), (-18, 26), (18, 26), (0, -28)]:
        cv.line(x + 35, y + 28, x + 35 + dx, y + 28 + dy, color, 4)


def draw_columns(cv, x, y, color):
    cv.rect(x, y, 70, 8, color)
    for dx in (4, 22, 40, 58):
        cv.rect(x + dx, y + 14, 8, 32, color)
    cv.rect(x, y + 50, 70, 8, color)


def draw_chart(cv, x, y, color):
    cv.line(x + 2, y + 52, x + 2, y + 2, color, 4)
    cv.line(x + 2, y + 52, x + 68, y + 52, color, 4)
    pts = [(6, 44), (22, 34), (36, 38), (52, 18), (66, 8)]
    for a, b in zip(pts, pts[1:]):
        cv.line(x + a[0], y + a[1], x + b[0], y + b[1], color, 4)
    cv.line(x + 66, y + 8, x + 56, y + 8, color, 4)
    cv.line(x + 66, y + 8, x + 66, y + 18, color, 4)


def card(cv, x, y, w, h, accent, region, headline, body, icon):
    cv.rect(x, y, w, h, WHITE)
    cv.frame(x, y, w, h, INK, 3)
    cv.rect(x, y, w, 28, accent)
    cv.text(x + 12, y + 4, region, WHITE, 3, bold=True)
    icon(cv, x + w - 82, y + 40, accent)
    hy = y + 40
    for ln in wrap(headline, 19)[:3]:
        cv.text(x + 14, hy, ln, INK, 3, bold=True)
        hy += 25
    by = hy + 4
    for ln in wrap(body, 33)[:3]:
        cv.text(x + 14, by, ln, GREY, 2)
        by += 18


def build():
    cv = Canvas(W, H, PAPER)
    # Masthead
    cv.rect(0, 0, W, 148, NAVY)
    cv.text_c(W // 2, 18, "WORLD NEWS", WHITE, 9, bold=True)
    cv.text_c(W // 2, 96, "SUNDAY 29 NOVEMBER 2026", GOLD, 4, bold=True)
    cv.rect(0, 148, W, 6, GOLD)

    # Lead story: Spain election
    cv.rect(24, 166, 976, 196, WHITE)
    cv.frame(24, 166, 976, 196, INK, 3)
    cv.rect(24, 166, 976, 32, RED)
    cv.text(38, 172, "EUROPE - LEAD STORY", WHITE, 3, bold=True)
    draw_ballot(cv, 884, 226, RED)
    cv.text(44, 212, "SPAIN VOTES IN", INK, 7, bold=True)
    cv.text(44, 266, "SNAP ELECTION", INK, 7, bold=True)
    lead = ("38.6 MILLION VOTERS CHOOSE BETWEEN PM SANCHEZ AND FEIJOO. "
            "POLLS PUT PP PLUS FAR-RIGHT VOX NEAR A MAJORITY.")
    ly = 322
    for ln in wrap(lead, 66)[:2]:
        cv.text(44, ly, ln, GREY, 2)
        ly += 18

    # Grid of six stories
    stories = [
        (PURPLE, "MIDDLE EAST", "NETANYAHU OFFERS UNITY DEAL",
         "ISRAEL'S PM SAYS RIVAL EISENKOT COULD LEAD A UNITY GOVERNMENT FIRST.", draw_columns),
        (TEAL, "GULF", "IRAN: HORMUZ STAYS CLOSED",
         "ARMY CHIEF SAYS THE STRAIT STAYS SHUT UNTIL IRAN'S CONDITIONS ARE MET.", draw_ship),
        (ORANGE, "ASIA", "BLAST AT AFGHAN SCHOOL",
         "EXPLOSION NEAR A KUNAR SCHOOL KILLS AT LEAST 10, INJURES ABOUT 110.", draw_burst),
        (BLUE, "AMERICAS", "M5.0 QUAKE SHAKES LOS ANGELES",
         "OFFSHORE TREMOR TRIGGERS 40+ AFTERSHOCKS; LAX WINDOWS CRACK.", draw_quake),
        (GREEN, "ASIA", "TAIWAN LOCAL VOTE SHIFTS MAP",
         "RULING DPP GAINS SIX CITY AND COUNTY POSTS; KMT HOLDS TAIPEI.", draw_ballot),
        (RED, "ECONOMY", "BLACK FRIDAY ONLINE RECORD",
         "US ONLINE SPENDING JUMPS 11% TO $13.1 BILLION, A NEW HIGH.", draw_chart),
    ]
    gx, gy, gw, gh, gap = 24, 374, 480, 176, 12
    for i, (accent, region, head, body, icon) in enumerate(stories):
        x = gx + (i % 2) * (gw + gap)
        y = gy + (i // 2) * (gh + gap)
        card(cv, x, y, gw, gh, accent, region, head, body, icon)

    # Footer ticker
    fy = gy + 3 * (gh + gap) + 4
    cv.rect(24, fy, 976, 64, NAVY)
    cv.text(38, fy + 8, "ALSO TODAY: ALCARAZ SENDS SPAIN INTO THE DAVIS CUP FINAL, 2-0 OVER BRITAIN.", WHITE, 2)
    cv.text(38, fy + 32, "WHO WARNS OF MEASLES IMMUNITY GAPS ACROSS SOUTH-EAST ASIA.", GOLD, 2)
    return cv


def encode_png(cv):
    raw = b"".join(b"\x00" + bytes(cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]) for y in range(cv.h))

    def chunk(kind, data):
        c = struct.pack(">I", len(data)) + kind + data
        return c + struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = encode_png(build())
    with open(os.path.join(out_dir, "entry.png"), "wb") as fh:
        fh.write(data)


if __name__ == "__main__":
    main()
