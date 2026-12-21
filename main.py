#!/usr/bin/env python3
"""One Image: Rain Starts the Second the Laundry Goes Out.

Original procedural illustration, Python standard library only.
Writes a deterministic 1024x1024 PNG to /output/entry.png by default,
or to a path given as the first command line argument.
"""
import math
import os
import struct
import sys
import zlib

W = H = 1024
buf = bytearray(W * H * 3)


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = c


def blend_px(x, y, c, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = int(buf[i] * (1 - a) + c[0] * a)
        buf[i + 1] = int(buf[i + 1] * (1 - a) + c[1] * a)
        buf[i + 2] = int(buf[i + 2] * (1 - a) + c[2] * a)


def rect(x0, y0, x1, y1, c):
    x0, x1 = max(0, int(x0)), min(W - 1, int(x1))
    y0, y1 = max(0, int(y0)), min(H - 1, int(y1))
    row = bytes(c) * (x1 - x0 + 1)
    for y in range(y0, y1 + 1):
        i = (y * W + x0) * 3
        buf[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        rect(cx - dx, y, cx + dx, y, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def poly(points, c):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            rect(xs[i], y, xs[i + 1], y, c)


def line(x1, y1, x2, y2, width, c):
    dist = max(1.0, math.hypot(x2 - x1, y2 - y1))
    steps = int(dist * 2) + 1
    r = width / 2.0
    for s in range(steps + 1):
        t = s / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, c)


def outline_poly(points, width, c):
    n = len(points)
    for i in range(n):
        x1, y1 = points[i]
        x2, y2 = points[(i + 1) % n]
        line(x1, y1, x2, y2, width, c)


def ring(cx, cy, rx, ry, width, c):
    steps = 140
    prev = None
    for s in range(steps + 1):
        a = 2 * math.pi * s / steps
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            line(prev[0], prev[1], p[0], p[1], width, c)
        prev = p


# Palette
INK = (38, 34, 52)
SKY_L = (120, 205, 245)
SKY_R = (86, 98, 132)
SUN = (255, 205, 55)
CLOUD = (62, 68, 96)
CLOUD_L = (96, 104, 138)
GRASS = (92, 184, 92)
GRASS_D = (62, 150, 76)
PATIO = (238, 214, 170)
WHITE = (255, 252, 244)
RED = (238, 64, 78)
YELLOW = (255, 190, 45)
TEAL = (25, 178, 178)
BLUE = (52, 110, 220)
PINK = (255, 130, 175)
SKIN = (255, 196, 150)
HAIR = (70, 42, 34)
DROP = (70, 175, 255)
DROP_L = (190, 235, 255)
WET = (150, 195, 225)


def background():
    # Split sky: sunny left, storm right, hard diagonal for the joke.
    for y in range(H):
        split = 560 - int(y * 0.28)
        rect(0, y, split, y, SKY_L)
        rect(split + 1, y, W - 1, y, SKY_R)
    # Sun with rays, top left, still shining.
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        line(150 + 92 * math.cos(a), 150 + 92 * math.sin(a),
             150 + 138 * math.cos(a), 150 + 138 * math.sin(a), 16, SUN)
    circle(150, 150, 88, SUN)
    ring(150, 150, 88, 88, 9, INK)
    # Small happy white cloud on the sunny side.
    for cx, cy, r in [(330, 150, 52), (390, 132, 66), (455, 152, 50)]:
        circle(cx, cy, r, WHITE)
    rect(285, 140, 500, 196, WHITE)
    line(292, 196, 498, 196, 8, INK)
    # Ground and patio.
    rect(0, 800, W - 1, H - 1, GRASS)
    poly([(0, 800), (1024, 800), (1024, 1024), (0, 1024)], GRASS)
    poly([(120, 1024), (330, 842), (880, 842), (1024, 1024)], PATIO)
    for x in (28, 92, 880, 952):
        poly([(x, 872), (x + 11, 838), (x + 22, 872)], GRASS_D)
        poly([(x + 26, 876), (x + 35, 848), (x + 44, 876)], GRASS_D)


def storm_cloud():
    # One fat dark cloud parked exactly over the laundry.
    blobs = [(520, 150, 105), (650, 105, 135), (790, 115, 140),
             (910, 160, 115), (700, 175, 130), (845, 190, 115)]
    for cx, cy, r in blobs:
        circle(cx, cy, r, CLOUD)
    rect(430, 130, 1010, 235, CLOUD)
    # Lighter belly bumps so it reads as a cloud, not a blob.
    # Only the lower arc is outlined, full rings would read as glasses.
    for cx, cy, r in [(540, 225, 62), (680, 240, 72), (825, 238, 70), (945, 222, 58)]:
        circle(cx, cy, r, CLOUD)
    for cx, cy, r in [(540, 225, 62), (680, 240, 72), (825, 238, 70), (945, 222, 58)]:
        prev = None
        for s in range(25):
            a = math.pi * (0.08 + 0.84 * s / 24.0)
            p = (cx + r * math.cos(a), cy + r * math.sin(a))
            if prev:
                line(prev[0], prev[1], p[0], p[1], 9, INK)
            prev = p
    # Angry little brow lines on the cloud for betrayal energy.
    line(640, 130, 720, 158, 13, INK)
    line(880, 130, 800, 158, 13, INK)


def drop(cx, cy, size, angle=0.0):
    # Fat teardrop: sharp tip on top, round belly below, thick outline.
    r = size * 0.62
    raw = []
    # Left flank: quadratic curve from tip down to the widest point.
    for s in range(13):
        t = s / 12.0
        x = (1 - t) ** 2 * 0 + 2 * (1 - t) * t * (-r * 0.95) + t * t * (-r)
        y = (1 - t) ** 2 * (-size) + 2 * (1 - t) * t * (-size * 0.05) + t * t * (size * 0.25)
        raw.append((x, y))
    # Round bottom: semicircle from left widest point to right.
    for s in range(1, 17):
        a = math.pi - math.pi * s / 16.0
        raw.append((r * math.cos(a), size * 0.25 + r * 0.92 * math.sin(a)))
    # Right flank back up to the tip.
    for s in range(1, 13):
        t = s / 12.0
        x = (1 - t) ** 2 * r + 2 * (1 - t) * t * (r * 0.95) + t * t * 0
        y = (1 - t) ** 2 * (size * 0.25) + 2 * (1 - t) * t * (-size * 0.05) + t * t * (-size)
        raw.append((x, y))
    ca, sa = math.cos(angle), math.sin(angle)
    pts = [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in raw]
    poly(pts, DROP)
    outline_poly(pts, 9, INK)
    ellipse(cx - size * 0.20, cy + size * 0.34, size * 0.14, size * 0.26, DROP_L)


def splash(cx, cy, r):
    # Droplets kicked up and out, like a real first hit, not a snowflake.
    for ang in (200, 235, 270, 305, 340):
        a = math.radians(ang)
        ex, ey = cx + r * math.cos(a), cy + r * 0.72 * math.sin(a)
        line(cx, cy, ex, ey, 8, DROP)
        circle(ex, ey, 10, DROP)
    ellipse(cx, cy, r * 0.5, r * 0.24, DROP)


def clothespin(x, y):
    rect(x - 9, y - 6, x + 9, y + 34, YELLOW)
    outline_poly([(x - 9, y - 6), (x + 9, y - 6), (x + 9, y + 34), (x - 9, y + 34)], 5, INK)


def shirt(cx, top, w, h, color, stripe=None):
    # Big T-shirt silhouette hanging from the line.
    pts = [(cx - w * 0.28, top), (cx - w * 0.52, top + h * 0.16),
           (cx - w * 0.38, top + h * 0.42), (cx - w * 0.30, top + h * 0.34),
           (cx - w * 0.30, top + h), (cx + w * 0.30, top + h),
           (cx + w * 0.30, top + h * 0.34), (cx + w * 0.38, top + h * 0.42),
           (cx + w * 0.52, top + h * 0.16), (cx + w * 0.28, top),
           (cx + w * 0.12, top + h * 0.10), (cx - w * 0.12, top + h * 0.10)]
    poly(pts, color)
    if stripe:
        rect(cx - w * 0.30, top + h * 0.58, cx + w * 0.30, top + h * 0.72, stripe)
    outline_poly(pts, 10, INK)
    clothespin(cx - w * 0.22, top - 4)
    clothespin(cx + w * 0.22, top - 4)


def pants(cx, top, w, h, color):
    pts = [(cx - w / 2, top), (cx + w / 2, top), (cx + w / 2, top + h),
           (cx + w * 0.14, top + h), (cx, top + h * 0.30),
           (cx - w * 0.14, top + h), (cx - w / 2, top + h)]
    poly(pts, color)
    rect(cx - w / 2, top, cx + w / 2, top + 30, INK)
    rect(cx - w / 2, top + h - 34, cx - w * 0.14, top + h, (35, 80, 180))
    rect(cx + w * 0.14, top + h - 34, cx + w / 2, top + h, (35, 80, 180))
    # Stitch seams and pockets so it reads as trousers, not a towel.
    line(cx - w * 0.32, top + 44, cx - w * 0.32, top + h - 44, 6, DROP_L)
    line(cx + w * 0.32, top + 44, cx + w * 0.32, top + h - 44, 6, DROP_L)
    line(cx - w * 0.46, top + 40, cx - w * 0.24, top + 92, 7, INK)
    line(cx + w * 0.46, top + 40, cx + w * 0.24, top + 92, 7, INK)
    outline_poly(pts, 10, INK)
    clothespin(cx - w * 0.36, top - 4)
    clothespin(cx + w * 0.36, top - 4)


def towel(cx, top, w, h):
    rect(cx - w / 2, top, cx + w / 2, top + h, TEAL)
    for i, c in enumerate([WHITE, YELLOW, WHITE, PINK]):
        y = top + 36 + i * 52
        rect(cx - w / 2, y, cx + w / 2, y + 24, c)
    outline_poly([(cx - w / 2, top), (cx + w / 2, top),
                  (cx + w / 2, top + h), (cx - w / 2, top + h)], 10, INK)
    clothespin(cx - w * 0.34, top - 4)
    clothespin(cx + w * 0.34, top - 4)


def laundry():
    # Poles
    line(96, 330, 96, 860, 20, INK)
    line(96, 330, 96, 860, 10, (150, 105, 70))
    line(948, 300, 948, 860, 20, INK)
    line(948, 300, 948, 860, 10, (150, 105, 70))
    line(58, 352, 134, 352, 14, INK)
    line(910, 322, 986, 322, 14, INK)
    # Sagging line, drawn thick so it survives thumbnail size.
    prev = None
    for s in range(81):
        t = s / 80.0
        x = 96 + (948 - 96) * t
        y = 338 + (308 - 338) * t + 46 * math.sin(math.pi * t)
        if prev:
            line(prev[0], prev[1], x, y, 9, INK)
        prev = (x, y)
    # Clothes, left to right, all oversized.
    shirt(215, 372, 210, 235, RED, stripe=WHITE)
    pants(405, 392, 165, 275, BLUE)
    towel(582, 382, 160, 250)
    shirt(768, 382, 225, 255, WHITE)          # hero white shirt, under the cloud
    # One pink sock squeezed at the far right end of the line.
    pts = [(898, 338), (946, 338), (946, 428), (978, 464), (958, 498), (898, 478)]
    poly(pts, PINK)
    outline_poly(pts, 9, INK)
    clothespin(922, 334)
    # Wet splat blooming on the white shirt: the first hit, with drips.
    for cx, cy, r in [(768, 545, 44), (734, 525, 28), (804, 528, 30),
                      (748, 580, 28), (792, 582, 30), (768, 508, 26)]:
        circle(cx, cy, r, WET)
    for x, y in [(735, 612), (768, 626), (802, 610)]:
        line(x, y - 26, x, y, 10, WET)
        circle(x, y + 6, 9, DROP)
    splash(768, 492, 54)


def owner():
    # Sprinting owner, lower centre-right, basket in arms, eyes on the sky.
    # Motion lines behind.
    for y, x1 in [(665, 235), (725, 205), (785, 245)]:
        line(x1, y, x1 + 105, y, 11, WHITE)
    # Legs mid-stride (dark trousers, big shoes).
    line(455, 800, 360, 905, 52, INK)
    line(455, 800, 360, 905, 36, (52, 58, 92))
    line(480, 805, 585, 880, 52, INK)
    line(480, 805, 585, 880, 36, (52, 58, 92))
    ellipse(335, 918, 58, 26, RED)
    ring(335, 918, 58, 26, 8, INK)
    ellipse(618, 888, 58, 26, RED)
    ring(618, 888, 58, 26, 8, INK)
    # Torso leaning forward, bright top.
    torso = [(410, 655), (545, 640), (575, 815), (440, 830)]
    poly(torso, YELLOW)
    outline_poly(torso, 11, INK)
    # Arms reaching forward to the basket.
    line(530, 690, 660, 740, 46, INK)
    line(530, 690, 660, 740, 32, SKIN)
    line(515, 730, 645, 785, 46, INK)
    line(515, 730, 645, 785, 32, SKIN)
    # Laundry basket full of clothes.
    basket = [(630, 715), (855, 715), (825, 855), (660, 855)]
    # clothes heap above rim
    for cx, cy, r, c in [(680, 700, 48, TEAL), (750, 682, 56, PINK), (818, 700, 46, WHITE)]:
        circle(cx, cy, r, c)
        ring(cx, cy, r, r, 8, INK)
    poly(basket, (245, 160, 80))
    for x in range(670, 840, 42):
        line(x, 728, x - 12, 842, 8, INK)
    line(640, 778, 845, 778, 8, INK)
    outline_poly(basket, 11, INK)
    rect(618, 700, 868, 730, (205, 120, 55))
    outline_poly([(618, 700), (868, 700), (868, 730), (618, 730)], 9, INK)
    # Head, tilted up at the cloud.
    circle(468, 565, 92, SKIN)
    ring(468, 565, 92, 92, 11, INK)
    # Hair cap swept back.
    poly([(380, 545), (392, 480), (470, 462), (548, 492), (556, 548),
          (505, 508), (440, 505), (398, 540)], HAIR)
    circle(468, 492, 34, HAIR)  # bun
    ring(468, 492, 34, 34, 7, INK)
    # Betrayed face: raised angled brows, wide eyes looking up, open mouth.
    line(408, 552, 452, 536, 13, INK)   # brow left, slanted
    line(512, 536, 556, 552, 13, INK)   # brow right, slanted
    ellipse(432, 575, 21, 26, WHITE)
    ellipse(528, 575, 21, 26, WHITE)
    circle(432, 562, 11, INK)           # pupils up
    circle(528, 562, 11, INK)
    # Nose
    line(482, 578, 470, 612, 9, INK)
    line(470, 612, 488, 616, 9, INK)
    # Open wailing mouth
    ellipse(480, 652, 30, 24, (120, 40, 45))
    ring(480, 652, 30, 24, 8, INK)
    ellipse(480, 664, 18, 10, PINK)
    # Rosy cheeks
    ellipse(408, 622, 20, 13, PINK)
    ellipse(552, 622, 20, 13, PINK)
    # THE drop, just landed on the forehead, face stays readable.
    drop(428, 508, 23)
    circle(452, 532, 7, DROP)
    circle(406, 534, 6, DROP)


def rain():
    # Only the first fat drops: this is second zero, not a downpour.
    drop(768, 428, 46)                  # the one hitting the white shirt
    drop(655, 330, 42, angle=0.12)
    drop(875, 300, 40, angle=0.10)
    drop(565, 300, 34, angle=0.12)


def draw():
    background()
    storm_cloud()
    laundry()
    owner()
    rain()


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw.extend(buf[y * W * 3:(y + 1) * W * 3])

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    parent = os.path.dirname(os.path.abspath(path))
    os.makedirs(parent, exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)


def main():
    draw()
    out = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png"
    write_png(out)


if __name__ == "__main__":
    main()
