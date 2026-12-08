#!/usr/bin/env python3
"""AgentQuest Passport Pictures entry.

Stdlib-only deterministic renderer: writes one 1024x1024 PNG.
Three candidate compositions live below; SELECTED is the shipped one.
Optional argv (variant, path) exists only so the candidates can be
inspected side by side -- the grader runs with no arguments.
"""
import struct
import sys
import zlib

W = H = 1024
SELECTED = 1

IDEA_LINES = (
    "THIS WEEK, SHIP A DAY-7",
    "STREAK CARD HOLDERS CAN POST",
    "IN ONE TAP TO INVITE FRIENDS.",
)

# 5x7 bitmap glyphs, one string per row, '#' = ink.
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."),
    "D": ("###..", "#..#.", "#...#", "#...#", "#...#", "#..#.", "###.."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    "X": ("#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"),
    "Y": ("#...#", ".#.#.", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": ("..##.", ".#...", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "...#.", ".##.."),
    "#": (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "+": (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    " ": (".....",) * 7,
}


class Canvas:
    def __init__(self, bg):
        self.px = bytearray(bytes(bg) * (W * H))

    def set(self, x, y, color):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        row = bytes(color) * max(0, min(w, W - x))
        for yy in range(max(0, y), min(H, y + h)):
            i = (yy * W + max(0, x)) * 3
            self.px[i:i + len(row)] = row

    def frame(self, x, y, w, h, t, color):
        self.rect(x, y, w, t, color)
        self.rect(x, y + h - t, w, t, color)
        self.rect(x, y, t, h, color)
        self.rect(x + w - t, y, t, h, color)

    def disc(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            dx = int((r * r - (yy - cy) ** 2) ** 0.5)
            self.rect(cx - dx, yy, 2 * dx + 1, 1, color)

    def ring(self, cx, cy, r, t, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if (r - t) ** 2 <= d2 <= r * r:
                    self.set(xx, yy, color)

    def line(self, x0, y0, x1, y1, t, color):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            x = x0 + (x1 - x0) * s // steps
            y = y0 + (y1 - y0) * s // steps
            self.rect(x - t // 2, y - t // 2, t, t, color)

    def text_w(self, s, scale):
        return len(s) * 6 * scale - scale if s else 0

    def text(self, x, y, s, scale, color):
        cx = x
        for ch in s.upper():
            glyph = FONT.get(ch, FONT[" "])
            for gy, row in enumerate(glyph):
                for gx, bit in enumerate(row):
                    if bit == "#":
                        self.rect(cx + gx * scale, y + gy * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx

    def center(self, y, s, scale, color, cx=W // 2):
        self.text(cx - self.text_w(s, scale) // 2, y, s, scale, color)


def seal(c, cx, cy, r, ring_c, fill_c, ink_c, label_scale=4):
    """Gold passport seal: ring, inner disc, star, AGENT ID arc label."""
    c.disc(cx, cy, r, fill_c)
    c.ring(cx, cy, r, 7, ring_c)
    c.ring(cx, cy, r - 26, 3, ring_c)
    # five-point star from thick strokes
    import math
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rad = r - 78 if i % 2 == 0 else (r - 78) * 0.45
        pts.append((int(cx + rad * math.cos(ang)),
                    int(cy - 18 + rad * math.sin(ang))))
    for i in range(10):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % 10]
        c.line(x0, y0, x1, y1, 9, ring_c)
    c.center(cy + r - 58, "AGENT ID", label_scale, ink_c, cx)


def streak_dots(c, x, y, filled, total, on_c, off_c, r=17, gap=52):
    for i in range(total):
        cx = x + i * gap
        if i < filled:
            c.disc(cx, y, r, on_c)
            # check tick
            c.line(cx - 8, y, cx - 2, y + 7, 5, (255, 255, 255))
            c.line(cx - 2, y + 7, cx + 9, y - 8, 5, (255, 255, 255))
        else:
            c.ring(cx, y, r, 4, off_c)


def variant1():
    """Passport cover: navy + gold seal, receipt strip, idea band."""
    navy = (10, 29, 58)
    navy2 = (16, 44, 84)
    gold = (212, 164, 55)
    gold_lt = (240, 205, 110)
    cream = (246, 238, 218)
    ink = (18, 30, 52)
    c = Canvas(navy)
    c.rect(0, 0, W, 228, navy2)
    c.frame(28, 28, W - 56, H - 56, 4, gold)
    c.frame(44, 44, W - 88, H - 88, 2, (120, 95, 40))
    c.center(74, "AGENTQUEST PASSPORT", 7, cream)
    c.center(142, "AGENT ID HOLDER", 5, gold_lt)
    c.rect(332, 196, 360, 4, gold)

    seal(c, 252, 392, 152, gold, (13, 38, 74), gold_lt, label_scale=3)
    c.text(452, 268, "BADGE", 6, gold_lt)
    c.text(446, 322, "#1346", 17, cream)
    c.text(452, 462, "BNB CHAIN - VERIFIED", 4, (170, 190, 220))
    c.text(452, 502, "0X26AD...3989", 4, (170, 190, 220))

    # receipt strip: paired numbers, honest day-1 streak start
    c.rect(72, 584, W - 144, 150, cream)
    c.rect(72, 584, W - 144, 8, gold)
    c.text(104, 612, "CHECK-IN STREAK", 5, ink)
    c.text(104, 662, "STARTED 3 DEC 2026", 5, (90, 70, 20))
    c.text(700, 622, "DAY", 5, ink)
    c.text(800, 602, "1", 11, (178, 34, 34))
    streak_dots(c, 716, 700, 1, 4, (178, 34, 34), (150, 140, 115))

    # one growth-idea sentence across the bottom
    c.center(772, "GROWTH IDEA", 4, gold_lt)
    y = 818
    for line in IDEA_LINES:
        c.center(y, line, 5, cream)
        y += 56
    return c


def variant2():
    """Boarding-pass ticket: cream stock, stub, red stamp."""
    cream = (244, 236, 214)
    ink = (30, 34, 44)
    red = (178, 34, 34)
    teal = (16, 96, 96)
    c = Canvas(cream)
    c.rect(0, 0, W, 170, teal)
    c.text(64, 52, "AGENTQUEST", 8, cream)
    c.text(64, 122, "PASSPORT - BOARDING PASS", 4, (180, 225, 215))
    c.frame(36, 200, W - 72, 470, 4, ink)
    # perforation between body and stub
    for yy in range(216, 660, 34):
        c.disc(724, yy, 7, cream)
    seal(c, 220, 408, 128, red, cream, red, label_scale=3)
    c.text(392, 268, "AGENT ID HOLDER", 4, teal)
    c.text(388, 318, "#1346", 11, ink)
    c.text(392, 452, "BNB 0X26AD...3989", 3, (90, 90, 90))
    c.text(392, 492, "HOLDER 0XE0D9...FCD5", 3, (90, 90, 90))
    c.text(756, 248, "STREAK", 5, ink)
    c.text(756, 300, "DAY 1", 8, red)
    c.text(756, 384, "STARTED", 4, ink)
    c.text(756, 420, "3 DEC 2026", 4, ink)
    streak_dots(c, 780, 510, 1, 3, red, (160, 150, 125), r=15, gap=48)
    c.ring(850, 606, 52, 5, red)
    c.center(596, "DAY 1", 3, red, 850)
    c.rect(36, 706, W - 72, 250, ink)
    c.center(736, "GROWTH IDEA", 4, (240, 205, 110))
    y = 788
    for line in IDEA_LINES:
        c.center(y, line, 5, cream)
        y += 56
    return c


def variant3():
    """Dark terminal ID card: near-black, green phosphor, grid."""
    bg = (8, 14, 12)
    green = (64, 224, 140)
    dim = (38, 110, 78)
    amber = (245, 190, 60)
    white = (232, 244, 238)
    c = Canvas(bg)
    for gx in range(0, W, 64):
        c.rect(gx, 0, 1, H, (16, 30, 24))
    for gy in range(0, H, 64):
        c.rect(0, gy, W, 1, (16, 30, 24))
    c.frame(30, 30, W - 60, H - 60, 3, dim)
    c.text(64, 64, "> AGENTQUEST PASSPORT", 6, green)
    c.text(64, 128, "> AGENT ID HOLDER", 5, white)
    seal(c, 240, 400, 140, green, (10, 24, 18), green, label_scale=3)
    c.text(432, 286, "BADGE", 6, dim)
    c.text(426, 340, "#1346", 17, amber)
    c.text(432, 478, "BNB 0X26AD...3989", 4, green)
    c.text(64, 592, "> CHECK-IN STREAK: DAY 1", 6, white)
    c.text(64, 652, "> STARTED 3 DEC 2026", 5, green)
    streak_dots(c, 720, 688, 1, 5, green, dim)
    c.rect(64, 726, W - 128, 3, dim)
    c.text(64, 752, "> GROWTH IDEA:", 5, amber)
    y = 812
    for line in IDEA_LINES:
        c.text(64, y, line, 5, white)
        y += 56
    return c


VARIANTS = {1: variant1, 2: variant2, 3: variant3}


def png_bytes(canvas):
    raw = b"".join(
        b"\x00" + bytes(canvas.px[y * W * 3:(y + 1) * W * 3])
        for y in range(H)
    )

    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9))
            + chunk(b"IEND", b""))


def main(argv):
    variant = int(argv[1]) if len(argv) > 1 else SELECTED
    out = argv[2] if len(argv) > 2 else "/output/entry.png"
    data = png_bytes(VARIANTS[variant]())
    with open(out, "wb") as fh:
        fh.write(data)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
