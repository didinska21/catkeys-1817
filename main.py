"""Deny Everything: a cat, a keyboard, and a message already sent.

One close-up frame, drawn shape by shape with a tiny standard-library
rasterizer at twice final size, then box-downsampled so the edges stay
smooth. The orange tabby fills the left of the frame, eyes wide and
innocent for the viewer, one paw raised in denial beside its cheek
while the other paw is still planted on the big ENTER key. Behind it
the screen glows with the gibberish it typed and a red MESSAGE SENT
pill: the alibi is perfect, except for the evidence.
"""

import math
import os
import struct
import zlib

SIZE = 1024
SS = 2
CW = SIZE * SS
pixels = bytearray(CW * CW * 3)

INK = (38, 30, 44)
ROOM_TOP = (24, 34, 64)
ROOM_LOW = (16, 22, 44)
SCREEN = (196, 240, 244)
SCREEN_DARK = (18, 42, 58)
ORANGE = (244, 150, 58)
ORANGE_DARK = (205, 105, 34)
CREAM = (255, 236, 205)
PINK = (244, 130, 150)
KEY = (226, 230, 240)
KEY_DARK = (52, 56, 82)
RED = (224, 52, 64)
WHITE = (255, 255, 255)


def span(y, x0, x1, rgb):
    if y < 0 or y >= CW:
        return
    x0 = max(0, int(math.ceil(x0)))
    x1 = min(CW - 1, int(math.floor(x1)))
    if x1 < x0:
        return
    start = (y * CW + x0) * 3
    pixels[start:start + (x1 - x0 + 1) * 3] = bytes(rgb) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, rgb):
    for y in range(int(y0 * SS), int(y1 * SS) + 1):
        span(y, x0 * SS, x1 * SS, rgb)


def ellipse(cx, cy, rx, ry, rgb):
    for y in range(int((cy - ry) * SS), int((cy + ry) * SS) + 1):
        dy = (y / SS - cy) / ry
        if abs(dy) > 1:
            continue
        dx = rx * math.sqrt(1 - dy * dy)
        span(y, (cx - dx) * SS, (cx + dx) * SS, rgb)


def circle(cx, cy, r, rgb):
    ellipse(cx, cy, r, r, rgb)


def polygon(points, rgb):
    ys = [p[1] for p in points]
    for y in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
        yy = y / SS
        hits = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                hits.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        hits.sort()
        for i in range(0, len(hits) - 1, 2):
            span(y, hits[i] * SS, hits[i + 1] * SS, rgb)


def thick_line(x0, y0, x1, y1, width, rgb):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0)))
    for i in range(steps + 1):
        t = i / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, rgb)


def thick_arc(cx, cy, rx, ry, start, end, width, rgb):
    steps = 90
    for i in range(steps + 1):
        a = start + (end - start) * i / steps
        circle(cx + rx * math.cos(a), cy + ry * math.sin(a), width / 2, rgb)


FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    ";": ("00000", "00100", "00100", "00000", "00100", "00100", "01000"),
    " ": ("00000",) * 7,
}


def text(x, y, s, scale, rgb):
    for ch in s:
        glyph = FONT.get(ch, FONT[" "])
        for row, line in enumerate(glyph):
            for col, bit in enumerate(line):
                if bit == "1":
                    rect(x + col * scale, y + row * scale,
                         x + (col + 1) * scale - 1, y + (row + 1) * scale - 1,
                         rgb)
        x += 6 * scale
    return x


def room():
    for y in range(SIZE):
        t = y / SIZE
        rgb = tuple(int(ROOM_TOP[i] + (ROOM_LOW[i] - ROOM_TOP[i]) * t)
                    for i in range(3))
        rect(0, y, SIZE, y, rgb)
    circle(930, 90, 120, (34, 48, 88))
    circle(80, 140, 90, (30, 42, 80))


def monitor():
    rect(548, 52, 996, 452, INK)
    rect(568, 72, 976, 402, SCREEN)
    rect(568, 72, 976, 118, SCREEN_DARK)
    circle(596, 95, 11, RED)
    circle(632, 95, 11, (250, 190, 70))
    circle(668, 95, 11, (90, 205, 130))
    text(664, 146, "ASDF;LKJ", 6, SCREEN_DARK)
    text(664, 222, "QWERTY;;", 6, (70, 110, 130))
    rect(700, 298, 964, 392, RED)
    text(728, 308, "MESSAGE", 5, WHITE)
    text(772, 350, "SENT", 5, WHITE)
    rect(742, 452, 802, 500, INK)
    rect(668, 500, 876, 522, INK)


def keyboard():
    polygon([(0, 1024), (0, 800), (1024, 736), (1024, 1024)], KEY_DARK)
    rows = [(806, 58), (876, 62), (950, 66)]
    for r, (y, h) in enumerate(rows):
        x = 18 - r * 6
        while x < 660:
            rect(x, y - (x * 0.045), x + 76, y + h - (x * 0.045), KEY)
            x += 88
    rect(700, 748, 1006, 896, RED)
    text(884, 754, "ENTER", 4, WHITE)
    rect(238, 958, 646, 1012, KEY)
    rect(668, 922, 1006, 1012, (196, 202, 220))


def cat_body():
    ellipse(330, 880, 330, 240, ORANGE)
    ellipse(330, 910, 205, 185, CREAM)
    ellipse(120, 960, 150, 90, ORANGE)
    ellipse(560, 950, 150, 95, ORANGE)
    for x in (70, 150, 500, 590):
        thick_line(x, 900, x - 18, 1000, 20, ORANGE_DARK)


def cat_head():
    polygon([(92, 300), (128, 84), (292, 196)], ORANGE)
    polygon([(470, 190), (640, 76), (664, 300)], ORANGE)
    polygon([(132, 262), (152, 140), (244, 202)], PINK)
    polygon([(518, 196), (612, 132), (626, 262)], PINK)
    ellipse(378, 438, 322, 292, ORANGE)
    for x, tilt in ((300, -14), (378, 0), (456, 14)):
        thick_line(x, 168, x + tilt, 246, 26, ORANGE_DARK)
    ellipse(378, 590, 196, 128, CREAM)
    for side in (-1, 1):
        ex = 378 + side * 142
        ellipse(ex, 408, 86, 104, WHITE)
        ellipse(ex, 424, 46, 66, INK)
        circle(ex - 18, 392, 17, WHITE)
        circle(ex + 20, 452, 9, WHITE)
        thick_arc(ex, 330, 84, 44, math.pi * 1.12, math.pi * 1.88, 17, INK)
        ellipse(378 + side * 238, 552, 58, 34, (250, 168, 140))
    polygon([(348, 548), (408, 548), (378, 584)], PINK)
    thick_arc(348, 584, 32, 26, 0.15, math.pi * 0.95, 11, INK)
    thick_arc(408, 584, 32, 26, math.pi * 0.05, math.pi * 0.85, 11, INK)
    for side in (-1, 1):
        for i, dy in enumerate((-26, 0, 26)):
            thick_line(378 + side * 150, 566 + dy,
                       378 + side * 330, 540 + dy * 2.1, 7, CREAM)


def denying_paw():
    thick_line(150, 760, 96, 600, 92, ORANGE)
    ellipse(92, 548, 76, 92, ORANGE)
    ellipse(92, 566, 42, 48, PINK)
    for dx, dy in ((-48, -62), (0, -82), (48, -62)):
        ellipse(92 + dx, 548 + dy, 21, 27, PINK)


def guilty_paw():
    thick_line(560, 700, 800, 838, 104, ORANGE)
    ellipse(838, 852, 104, 62, ORANGE)
    for dx in (-62, -21, 21, 62):
        ellipse(838 + dx, 806, 23, 27, ORANGE)
        ellipse(838 + dx, 800, 12, 14, PINK)
    ellipse(838, 862, 44, 29, PINK)


def tail():
    # The tail sneaks along the bottom row and rests on the spacebar:
    # a second, quieter culprit pressing keys of its own.
    thick_arc(430, 1036, 400, 118, math.pi * 1.04, math.pi * 1.66, 46,
              ORANGE)
    for a in (1.18, 1.36, 1.52):
        x = 430 + 400 * math.cos(math.pi * a)
        y = 1036 + 118 * math.sin(math.pi * a)
        thick_line(x - 10, y - 21, x + 10, y + 21, 17, ORANGE_DARK)
    ellipse(556, 976, 40, 20, ORANGE)


def sitting_feet():
    # Two hind feet planted on the keys: this cat is sitting on the
    # keyboard, not merely visiting it.
    for cx in (128, 612):
        ellipse(cx, 918, 92, 52, ORANGE)
        for dx in (-48, 0, 48):
            ellipse(cx + dx, 884, 21, 24, ORANGE)
            ellipse(cx + dx, 880, 10, 12, PINK)


def save_png(path):
    raw = bytearray()
    for y in range(SIZE):
        raw.append(0)
        for x in range(SIZE):
            acc = [0, 0, 0]
            for dy in range(SS):
                base = ((y * SS + dy) * CW + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    acc[0] += pixels[i]
                    acc[1] += pixels[i + 1]
                    acc[2] += pixels[i + 2]
            raw += bytes(v // (SS * SS) for v in acc)

    def chunk(kind, data):
        body = kind + data
        return (struct.pack(">I", len(data)) + body +
                struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
           chunk(b"IEND", b""))
    with open(path, "wb") as handle:
        handle.write(png)


def main():
    room()
    monitor()
    cat_body()
    cat_head()
    keyboard()
    sitting_feet()
    tail()
    denying_paw()
    guilty_paw()
    os.makedirs("/output", exist_ok=True)
    save_png("/output/entry.png")


if __name__ == "__main__":
    main()
