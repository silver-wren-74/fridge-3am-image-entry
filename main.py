#!/usr/bin/env python3
"""One Image: The Fridge at 3 A.M.

A secret wedding inside the fridge: a sausage groom and a pickle bride
hold hands under the fridge bulb while the eggs watch from their carton
pews, the milk carton cries happy tears, and the cake slice scatters
peas. Pure stdlib: a tiny rasterizer plus a PNG encoder, rendered at
2x and box-downsampled to 1024x1024 for clean edges.
"""
import math
import os
import struct
import zlib

S = 2            # supersample factor
W = H = 1024     # final size (design coordinates)


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w * S, h * S
        self.buf = bytearray(self.w * self.h * 3)

    def px(self, x, y, color, alpha=255):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            if alpha >= 255:
                self.buf[i:i + 3] = bytes(color)
            else:
                a = alpha / 255.0
                for k in range(3):
                    self.buf[i + k] = int(self.buf[i + k] * (1 - a) + color[k] * a)

    def rect(self, x, y, w, h, color, alpha=255):
        x0, y0 = int(x * S), int(y * S)
        x1, y1 = int((x + w) * S), int((y + h) * S)
        for yy in range(max(0, y0), min(self.h, y1)):
            base = yy * self.w
            for xx in range(max(0, x0), min(self.w, x1)):
                self.px(xx, yy, color, alpha)

    def ellipse(self, cx, cy, rx, ry, color, alpha=255):
        cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
        for yy in range(int(cy - ry), int(cy + ry) + 1):
            t = (yy - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            for xx in range(int(cx - dx), int(cx + dx) + 1):
                self.px(xx, yy, color, alpha)

    def circle(self, cx, cy, r, color, alpha=255):
        self.ellipse(cx, cy, r, r, color, alpha)

    def polygon(self, pts, color, alpha=255):
        pts = [(x * S, y * S) for x, y in pts]
        ys = [p[1] for p in pts]
        for yy in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            for i in range(len(pts)):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % len(pts)]
                if (y1 <= yy < y2) or (y2 <= yy < y1):
                    nodes.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                for xx in range(int(nodes[i]), int(nodes[i + 1]) + 1):
                    self.px(xx, yy, color, alpha)

    def line(self, x1, y1, x2, y2, width, color, alpha=255):
        dist = math.hypot(x2 - x1, y2 - y1)
        steps = max(1, int(dist * S / 2))
        for i in range(steps + 1):
            t = i / steps
            self.circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t,
                        width / 2, color, alpha)

    def rounded(self, x, y, w, h, r, color, alpha=255):
        self.rect(x + r, y, w - 2 * r, h, color, alpha)
        self.rect(x, y + r, w, h - 2 * r, color, alpha)
        for cx, cy in ((x + r, y + r), (x + w - r, y + r),
                       (x + r, y + h - r), (x + w - r, y + h - r)):
            self.circle(cx, cy, r, color, alpha)

    def capsule(self, cx, top, w, h, color, alpha=255):
        self.rounded(cx - w / 2, top, w, h, w / 2, color, alpha)

    def arc(self, cx, cy, r, a0, a1, width, color, alpha=255):
        steps = 60
        prev = None
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            p = (cx + r * math.cos(a), cy + r * math.sin(a))
            if prev:
                self.line(prev[0], prev[1], p[0], p[1], width, color, alpha)
            prev = p

    def heart(self, cx, cy, size, color, alpha=255):
        self.circle(cx - size * 0.42, cy - size * 0.25, size * 0.48, color, alpha)
        self.circle(cx + size * 0.42, cy - size * 0.25, size * 0.48, color, alpha)
        self.polygon([(cx - size * 0.86, cy - size * 0.05),
                      (cx + size * 0.86, cy - size * 0.05),
                      (cx, cy + size * 0.95)], color, alpha)

    def downsample(self):
        out = bytearray(W * H * 3)
        for y in range(H):
            for x in range(W):
                acc = [0, 0, 0]
                for dy in range(S):
                    base = ((y * S + dy) * self.w + x * S) * 3
                    for dx in range(S):
                        i = base + dx * 3
                        acc[0] += self.buf[i]
                        acc[1] += self.buf[i + 1]
                        acc[2] += self.buf[i + 2]
                j = (y * W + x) * 3
                out[j:j + 3] = bytes(v // (S * S) for v in acc)
        return out


# palette
INK = (38, 34, 54)
NIGHT = (16, 22, 48)
WALL = (116, 178, 198)
WALL_D = (66, 118, 152)
SHELF = (226, 244, 246)
GLOW = (255, 236, 170)
SAUSAGE = (176, 84, 52)
SAUSAGE_D = (140, 60, 38)
PICKLE = (92, 168, 74)
PICKLE_D = (62, 128, 52)
CREAM = (255, 248, 232)
PINK = (244, 130, 160)
RED = (214, 64, 84)
GOLD = (246, 190, 72)
MILK = (250, 250, 246)
BLUE = (84, 140, 220)
CAKE = (250, 214, 150)
CHOCO = (110, 66, 44)
EGG = (255, 252, 244)
YOLK = (250, 196, 70)
PEA = (120, 200, 90)
WHITE = (255, 255, 255)


def eyes(c, cx, cy, gap, r=7, look=0):
    for sgn in (-1, 1):
        c.circle(cx + sgn * gap, cy, r + 5, WHITE)
        c.circle(cx + sgn * gap + look, cy + 1, r, INK)
        c.circle(cx + sgn * gap + look + 2, cy - 2, 2.4, WHITE)


def smile(c, cx, cy, r=16):
    c.arc(cx, cy, r, math.radians(25), math.radians(155), 5, INK)


def blush(c, cx, cy, gap):
    for sgn in (-1, 1):
        c.ellipse(cx + sgn * gap, cy, 15, 9, PINK, 150)


def fridge(c):
    # night outside the open fridge
    for y in range(H):
        t = y / H
        col = tuple(int(NIGHT[k] * (1 - t) + (8, 12, 30)[k] * t) for k in range(3))
        c.rect(0, y, W, 1, col)
    # interior cavity with a soft vertical falloff
    for y in range(56, 968):
        t = (y - 56) / 912
        col = tuple(int(WALL[k] * (1 - t) + WALL_D[k] * t) for k in range(3))
        c.rect(86, y, 852, 1, col)
    # side walls shading
    c.rect(86, 56, 34, 912, WALL_D, 120)
    c.rect(904, 56, 34, 912, WALL_D, 120)
    # bulb glow
    for r, a in ((430, 26), (330, 34), (240, 44), (160, 56)):
        c.ellipse(512, 150, r, r * 0.72, GLOW, a)
    c.rounded(462, 66, 100, 34, 16, (255, 250, 220))
    c.circle(512, 118, 26, (255, 244, 190))
    c.circle(512, 118, 15, WHITE)
    # top shelf with sleepy jars
    c.rect(120, 268, 784, 16, SHELF)
    c.rect(120, 284, 784, 6, WALL_D, 90)
    for x, w, h, col in ((150, 74, 104, (232, 120, 110)), (248, 62, 84, GOLD),
                         (714, 62, 84, (150, 200, 120)), (800, 74, 104, (240, 170, 90))):
        c.rounded(x, 268 - h, w, h, 14, col)
        c.rounded(x + 6, 268 - h - 16, w - 12, 20, 8, INK)
        eyes(c, x + w / 2, 268 - h + 42, 13, 4)
        c.arc(x + w / 2, 268 - h + 66, 10, math.radians(20), math.radians(160), 4, INK)
    # clock on the back wall: 3:00 sharp
    c.circle(512, 196, 40, WHITE)
    c.arc(512, 196, 40, 0, math.tau, 6, INK)
    c.line(512, 196, 512, 170, 6, INK)
    c.line(512, 196, 534, 196, 6, INK)
    c.circle(512, 196, 5, RED)
    # string lights under the top shelf
    for i in range(13):
        x = 150 + i * 60
        y = 306 + 26 * math.sin(i / 12 * math.pi)
        if i:
            px = 150 + (i - 1) * 60
            py = 306 + 26 * math.sin((i - 1) / 12 * math.pi)
            c.line(px, py - 12, x, y - 12, 3, INK, 160)
        c.circle(x, y, 11, (255, 214, 120), 90)
        c.circle(x, y, 6, (255, 226, 150))
    # floor shelf the ceremony stands on
    c.rect(120, 872, 784, 18, SHELF)
    c.rect(120, 890, 784, 78, WALL_D, 70)
    # aisle runner of lettuce leaves
    c.polygon([(448, 872), (576, 872), (612, 968), (412, 968)], (96, 168, 96))
    for i in range(6):
        y = 886 + i * 14
        c.line(466 - i * 3, y, 558 + i * 3, y, 4, PICKLE_D, 120)


def officiant(c):
    # egg officiant behind a cheese-block podium, centre back
    c.ellipse(512, 444, 52, 66, EGG)
    eyes(c, 512, 430, 17, 6.5)
    smile(c, 512, 444, 12)
    c.polygon([(448, 540), (576, 540), (596, 660), (428, 660)], GOLD)
    for x, y, r in ((478, 584, 15), (540, 606, 19), (500, 634, 12)):
        c.circle(x, y, r, (226, 160, 52))
    # open book
    c.polygon([(512, 548), (448, 532), (448, 584), (512, 600)], CREAM)
    c.polygon([(512, 548), (576, 532), (576, 584), (512, 600)], CREAM)
    c.line(512, 548, 512, 600, 4, INK)
    for i in range(3):
        c.line(462, 548 + i * 13, 500, 556 + i * 13, 3, INK, 130)
        c.line(524, 556 + i * 13, 562, 548 + i * 13, 3, INK, 130)
    # little arms raised in blessing
    c.line(458, 486, 414, 440, 13, EGG)
    c.line(566, 486, 610, 440, 13, EGG)
    c.circle(412, 438, 11, EGG)
    c.circle(612, 438, 11, EGG)


def groom(c):
    cx = 392
    # legs and shoes
    c.line(cx - 26, 796, cx - 30, 856, 20, SAUSAGE_D)
    c.line(cx + 26, 796, cx + 30, 856, 20, SAUSAGE_D)
    c.ellipse(cx - 36, 864, 30, 13, INK)
    c.ellipse(cx + 36, 864, 30, 13, INK)
    # body
    c.capsule(cx, 452, 138, 372, SAUSAGE)
    c.capsule(cx - 34, 486, 34, 300, (198, 110, 72), 120)
    # shirt front and bow tie
    c.polygon([(cx - 34, 560), (cx + 34, 560), (cx, 700)], CREAM)
    c.polygon([(cx, 566), (cx - 42, 544), (cx - 42, 588)], RED)
    c.polygon([(cx, 566), (cx + 42, 544), (cx + 42, 588)], RED)
    c.circle(cx, 566, 11, (170, 44, 66))
    # face, turned toward the bride
    eyes(c, cx + 8, 512, 24, 7, look=4)
    smile(c, cx + 10, 528, 17)
    blush(c, cx + 6, 540, 44)
    # top hat, slightly tilted by joy
    c.polygon([(cx - 66, 470), (cx + 58, 446), (cx + 66, 478), (cx - 58, 502)], INK)
    c.polygon([(cx - 44, 462), (cx + 40, 442), (cx + 34, 372), (cx - 50, 392)], INK)
    c.polygon([(cx - 46, 448), (cx + 38, 428), (cx + 40, 442), (cx - 44, 462)], RED)
    # arm reaching to hold the bride's hand; other arm waving
    c.line(cx + 58, 640, 504, 688, 22, SAUSAGE)
    c.circle(508, 690, 15, SAUSAGE)
    c.line(cx - 58, 630, cx - 118, 556, 22, SAUSAGE)
    c.circle(cx - 122, 550, 15, SAUSAGE)


def bride(c):
    cx = 632
    # veil behind her: a soft triangle falling from the crown
    c.polygon([(cx - 58, 440), (cx + 62, 440), (cx + 132, 838),
               (cx + 40, 862), (cx - 96, 828)], WHITE, 105)
    c.line(cx + 132, 838, cx + 40, 862, 5, WHITE, 130)
    c.line(cx + 40, 862, cx - 96, 828, 5, WHITE, 130)
    # legs and shoes
    c.line(cx - 24, 800, cx - 28, 856, 19, PICKLE_D)
    c.line(cx + 24, 800, cx + 28, 856, 19, PICKLE_D)
    c.ellipse(cx - 34, 864, 28, 12, PINK)
    c.ellipse(cx + 34, 864, 28, 12, PINK)
    # body
    c.capsule(cx, 446, 132, 380, PICKLE)
    for x, y in ((cx - 40, 540), (cx + 38, 600), (cx - 30, 680),
                 (cx + 34, 740), (cx - 44, 770), (cx + 44, 500)):
        c.ellipse(x, y, 9, 13, PICKLE_D, 140)
    c.capsule(cx - 32, 482, 30, 310, (130, 196, 104), 130)
    # wedding gown: one cream trapezoid with lettuce-ruffle hems
    c.polygon([(cx - 58, 668), (cx + 58, 668), (cx + 104, 842),
               (cx - 104, 842)], CREAM)
    for dy, half in ((776, 88), (830, 100)):
        for i in range(7):
            x = cx - half + i * (2 * half / 6)
            c.ellipse(x, dy, 19, 12, (206, 238, 186))
    c.ellipse(cx, 672, 60, 26, CREAM)
    c.rect(cx - 58, 690, 116, 10, PINK)
    # face with lashes, turned toward the groom
    eyes(c, cx - 8, 508, 23, 7, look=-4)
    for sgn in (-1, 1):
        ex = cx - 8 + sgn * 23
        c.line(ex + sgn * 10, 500, ex + sgn * 19, 494, 3.5, INK)
        c.line(ex + sgn * 6, 494, ex + sgn * 13, 486, 3.5, INK)
    smile(c, cx - 10, 524, 16)
    blush(c, cx - 6, 538, 42)
    # flower crown
    for dx, col in ((-44, PINK), (-22, GOLD), (0, RED), (22, GOLD), (44, PINK)):
        for a in range(5):
            ang = a / 5 * math.tau
            c.circle(cx + dx + 9 * math.cos(ang), 448 + 9 * math.sin(ang), 8, col)
        c.circle(cx + dx, 448, 6, CREAM)
    # arm to the groom's hand; bouquet in the other
    c.line(cx - 56, 638, 520, 688, 21, PICKLE)
    c.circle(516, 690, 14, PICKLE)
    c.line(cx + 56, 636, cx + 104, 700, 21, PICKLE)
    bx, by = cx + 116, 716
    c.polygon([(bx, by + 58), (bx - 34, by - 6), (bx + 34, by - 6)], PICKLE_D)
    for dx, dy, col in ((-24, -18, PINK), (0, -30, RED), (24, -18, GOLD),
                        (-12, -2, CREAM), (14, -2, PINK)):
        for a in range(5):
            ang = a / 5 * math.tau
            c.circle(bx + dx + 10 * math.cos(ang), by + dy + 10 * math.sin(ang), 9, col)
        c.circle(bx + dx, by + dy, 6, GOLD)


def guests(c):
    # egg carton pews, lower left and right
    for base_x in (150, 742):
        for i in range(3):
            ex = base_x + 36 + i * 52
            c.ellipse(ex, 782, 27, 36, EGG)
            eyes(c, ex, 774, 10, 3.4)
            smile(c, ex, 784, 8)
        c.rounded(base_x, 800, 180, 66, 14, (196, 164, 120))
        for i in range(4):
            c.polygon([(base_x + 8 + i * 44, 800), (base_x + 30 + i * 44, 800),
                       (base_x + 19 + i * 44, 824)], (172, 140, 98))
    # milk carton, crying happy tears, far left
    mx, my = 196, 470
    c.polygon([(mx - 52, my + 60), (mx, my), (mx + 52, my + 60)], MILK)
    c.rounded(mx - 56, my + 56, 112, 210, 12, MILK)
    c.rect(mx - 56, my + 150, 112, 62, BLUE)
    c.circle(mx, my + 181, 24, WHITE)
    c.ellipse(mx, my + 181, 13, 17, BLUE)
    eyes(c, mx, my + 104, 20, 6)
    c.arc(mx, my + 128, 14, math.radians(25), math.radians(155), 5, INK)
    for sgn in (-1, 1):  # tears of joy
        tx = mx + sgn * 44
        c.polygon([(tx, my + 96), (tx - 9, my + 126), (tx + 9, my + 126)], (140, 200, 245))
        c.circle(tx, my + 128, 9, (140, 200, 245))
    c.line(mx + 52, my + 190, mx + 92, my + 146, 16, BLUE)  # waving sleeve
    c.circle(mx + 96, my + 142, 12, MILK)
    # cake slice flower-girl, far right, scattering peas
    kx, ky = 828, 640
    c.polygon([(kx - 74, ky + 120), (kx + 74, ky + 120), (kx, ky - 60)], CAKE)
    c.polygon([(kx - 74, ky + 120), (kx + 74, ky + 120), (kx + 56, ky + 84),
               (kx - 56, ky + 84)], CHOCO)
    c.polygon([(kx - 40, ky + 30), (kx + 40, ky + 30), (kx + 28, ky + 2),
               (kx - 28, ky + 2)], (250, 240, 220))
    c.circle(kx, ky - 66, 22, RED)  # cherry
    c.arc(kx + 4, ky - 84, 18, math.radians(-80), math.radians(40), 5, PICKLE_D)
    eyes(c, kx, ky + 52, 18, 5.5)
    smile(c, kx, ky + 66, 12)
    blush(c, kx, ky + 72, 36)
    c.line(kx - 52, ky + 92, kx - 104, ky + 52, 15, CAKE)
    for dx, dy in ((86, -6), (98, 34), (84, 74), (104, 108)):
        c.circle(kx + dx, ky + dy, 8, PEA)


def confetti(c):
    spots = [(300, 380), (724, 372), (512, 336), (408, 330), (616, 330),
             (252, 452), (772, 452), (352, 410), (672, 410), (452, 368)]
    cols = [PINK, GOLD, PEA, BLUE, RED]
    for i, (x, y) in enumerate(spots):
        c.heart(x, y, 13, cols[i % len(cols)], 200)
    for i in range(16):
        x = 170 + (i * 137) % 690
        y = 350 + (i * 89) % 300
        c.circle(x, y, 5, cols[i % len(cols)], 170)
    # gold ring on the joined hands, heart floating just above
    c.arc(512, 690, 17, 0, math.tau, 6, GOLD)
    c.polygon([(512, 656), (500, 672), (524, 672)], (190, 230, 250))
    c.heart(512, 648, 15, RED)
    c.circle(505, 641, 4, WHITE, 190)


def draw():
    c = Canvas(W, H)
    fridge(c)
    officiant(c)
    guests(c)
    groom(c)
    bride(c)
    confetti(c)
    # door frame edge, darker rim so the cavity reads as a fridge
    c.rect(0, 0, W, 40, (10, 14, 34))
    c.rect(0, H - 40, W, 40, (10, 14, 34))
    c.rect(0, 0, 58, H, (10, 14, 34))
    c.rect(W - 58, 0, 58, H, (10, 14, 34))
    return c.downsample()


def write_png(path, pixels):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += pixels[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    os.makedirs("/output", exist_ok=True)
    write_png("/output/entry.png", draw())


if __name__ == "__main__":
    main()
