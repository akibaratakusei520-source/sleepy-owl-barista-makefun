"""Sleepy owl barista's first latte art: draws /output/entry.png (1024x1024).

Pure standard library: a small scanline rasteriser plus a PNG encoder.
"""

import math
import os
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = c


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        base = y * W * 3
        for x in range(max(0, x0), min(W, x1)):
            i = base + x * 3
            buf[i], buf[i + 1], buf[i + 2] = c


def ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        rect(int(cx - dx), y, int(cx + dx) + 1, y + 1, c)


def poly(points, c):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            rect(int(nodes[i]), y, int(nodes[i + 1]) + 1, y + 1, c)


def line(x1, y1, x2, y2, w, c):
    r = w / 2
    for y in range(int(min(y1, y2) - r - 1), int(max(y1, y2) + r + 2)):
        for x in range(int(min(x1, x2) - r - 1), int(max(x1, x2) + r + 2)):
            dx, dy = x2 - x1, y2 - y1
            t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy or 1)))
            if math.hypot(x - (x1 + t * dx), y - (y1 + t * dy)) <= r:
                px(x, y, c)


def rrect(x0, y0, x1, y1, r, c):
    rect(x0 + r, y0, x1 - r, y1, c)
    rect(x0, y0 + r, x1, y1 - r, c)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
        ellipse(cx, cy, r, r, c)


FONT = {
    "Z": "11111 00001 00010 00100 01000 10000 11111",
    "z": "00000 00000 11111 00010 00100 01000 11111",
    " ": "00000 00000 00000 00000 00000 00000 00000",
}


def text(s, x, y, scale, c):
    for ch in s:
        rows = FONT[ch].split()
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == "1":
                    rect(x + rx * scale, y + ry * scale,
                         x + (rx + 1) * scale, y + (ry + 1) * scale, c)
        x += 6 * scale


CREAM = (250, 238, 214)
WALL = (246, 205, 150)
WOOD = (146, 92, 52)
DARKWOOD = (104, 62, 34)
BROWN = (133, 88, 55)
DARKBROWN = (92, 58, 34)
BELLY = (243, 222, 182)
ORANGE = (245, 145, 40)
TEAL = (38, 140, 140)
WHITE = (255, 252, 245)
COFFEE = (110, 66, 38)
PINK = (244, 160, 150)


def scene():
    rect(0, 0, W, H, WALL)
    ellipse(512, 430, 430, 400, (252, 224, 178))  # warm cafe glow
    # hanging lamps
    for x in (200, 824):
        line(x, 0, x, 110, 8, DARKWOOD)
        poly([(x - 70, 190), (x + 70, 190), (x + 34, 108), (x - 34, 108)], TEAL)
        ellipse(x, 196, 26, 16, (255, 214, 110))
    # counter
    rect(0, 800, W, H, WOOD)
    rect(0, 800, W, 836, DARKWOOD)
    # owl body, slightly slumped with sleepiness
    ellipse(430, 560, 230, 280, BROWN)
    ellipse(430, 640, 160, 200, BELLY)
    # ear tufts, one flopped over
    poly([(270, 330), (330, 210), (380, 320)], DARKBROWN)
    poly([(520, 300), (640, 250), (590, 360)], DARKBROWN)
    # face discs
    ellipse(360, 420, 96, 96, BELLY)
    ellipse(505, 420, 96, 96, BELLY)
    # one eye half-shut, one barely open, both looking down at the mug
    ellipse(360, 430, 42, 42, WHITE)
    ellipse(368, 446, 20, 20, (40, 28, 20))
    poly([(312, 392), (408, 392), (408, 438), (312, 424)], BROWN)  # heavy lid
    line(316, 430, 404, 440, 10, DARKBROWN)
    ellipse(505, 430, 42, 42, WHITE)
    ellipse(513, 448, 20, 20, (40, 28, 20))
    poly([(457, 392), (553, 392), (553, 420), (457, 412)], BROWN)
    # tiny beak, cheeks
    poly([(408, 486), (458, 486), (433, 524)], ORANGE)
    ellipse(300, 510, 34, 20, PINK)
    ellipse(568, 510, 34, 20, PINK)
    text("Z z z", 632, 176, 11, TEAL)
    # apron
    poly([(320, 600), (545, 600), (585, 830), (280, 830)], TEAL)
    rect(320, 600, 545, 632, (28, 108, 108))
    rrect(385, 700, 480, 780, 14, (28, 108, 108))  # pocket
    # left wing resting, right wing raised holding the milk pitcher
    ellipse(238, 640, 62, 150, DARKBROWN)
    poly([(590, 560), (760, 470), (800, 540), (630, 660)], DARKBROWN)
    # pitcher, tilted, pouring
    poly([(742, 392), (852, 430), (820, 548), (716, 508)], (190, 200, 212))
    poly([(742, 392), (690, 420), (742, 452)], (160, 172, 188))  # spout
    line(852, 448, 906, 500, 18, (160, 172, 188))  # handle
    ellipse(796, 410, 58, 18, WHITE)  # milk surface
    # milk stream into the mug
    line(700, 432, 716, 690, 13, WHITE)
    line(714, 440, 726, 690, 6, (238, 230, 214))
    # big ceramic mug on the counter
    poly([(600, 690), (880, 690), (848, 900), (632, 900)], (214, 74, 62))
    ellipse(740, 692, 140, 34, (238, 110, 92))
    ellipse(740, 692, 122, 27, COFFEE)
    # the hilariously crooked heart: one lobe big, one small, tip bent sideways
    ellipse(700, 682, 34, 20, CREAM)
    ellipse(762, 678, 20, 14, CREAM)
    poly([(668, 688), (784, 684), (716, 716)], CREAM)
    ellipse(716, 712, 12, 7, CREAM)  # stray blob where the tip landed
    # mug handle
    for a in range(-70, 75, 3):
        t = math.radians(a)
        ellipse(884 + 62 * math.cos(t), 792 + 78 * math.sin(t), 17, 17, (214, 74, 62))
    # steam curls
    for x0 in (660, 800):
        for i in range(46):
            t = i / 46
            ellipse(x0 + 26 * math.sin(t * 5.2), 640 - t * 150, 8, 8, (255, 255, 255))
    # scattered beans on the counter
    for x, y in [(150, 880), (230, 930), (920, 940), (90, 960)]:
        ellipse(x, y, 26, 17, COFFEE)
        line(x - 18, y, x + 18, y, 5, DARKWOOD)


def save_png(path):
    raw = b"".join(b"\x00" + bytes(buf[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    os.chmod(path, 0o644)


def main():
    scene()
    os.makedirs("/output", exist_ok=True)
    save_png("/output/entry.png")


if __name__ == "__main__":
    main()
