"""A tiny earnest kitchen robot, dusted in flour, proudly holding a
hilariously lopsided sourdough loaf. Pure-stdlib rasterizer + PNG
encoder, 1024x1024, entry.png to MAKEFUN_OUTPUT_DIR or /output.
"""

import math
import os
import random
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)

FONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "D": ["11100", "10010", "10001", "10001", "10001", "10010", "11100"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    " ": ["00000"] * 7,
}


def px(x, y, rgb, alpha=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if alpha >= 1.0:
            buf[i], buf[i + 1], buf[i + 2] = rgb
        else:
            for k in range(3):
                buf[i + k] = int(buf[i + k] * (1 - alpha) + rgb[k] * alpha)


def rect(x0, y0, x1, y1, rgb):
    for y in range(max(0, y0), min(H, y1)):
        base = y * W * 3
        row = bytes(rgb) * (min(W, x1) - max(0, x0))
        buf[base + max(0, x0) * 3: base + min(W, x1) * 3] = row


def ellipse(cx, cy, rx, ry, rgb, alpha=1.0):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        for x in range(int(cx - dx), int(cx + dx) + 1):
            px(x, y, rgb, alpha)


def rrect(x0, y0, x1, y1, r, rgb):
    rect(x0 + r, y0, x1 - r, y1, rgb)
    rect(x0, y0 + r, x1, y1 - r, rgb)
    for cx, cy in [(x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)]:
        ellipse(cx, cy, r, r, rgb)


def line(x0, y0, x1, y1, rgb, thick=6):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(steps + 1):
        ellipse(x0 + (x1 - x0) * i / steps, y0 + (y1 - y0) * i / steps,
                thick / 2, thick / 2, rgb)


def text(cx, y, s, rgb, scale=6):
    w = len(s) * 6 * scale - scale
    x = cx - w // 2
    for ch in s:
        glyph = FONT[ch]
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "1":
                    rect(x + gx * scale, y + gy * scale,
                         x + (gx + 1) * scale, y + (gy + 1) * scale, rgb)
        x += 6 * scale


def flour(cx, cy, r, rng):
    for _ in range(10):
        ellipse(cx + rng.uniform(-r, r), cy + rng.uniform(-r, r) * 0.5,
                rng.uniform(8, r * 0.55), rng.uniform(5, r * 0.3),
                (252, 250, 244), alpha=0.85)


def main():
    rng = random.Random(7)
    # Kitchen: butter-yellow wall, tile band, wooden counter.
    rect(0, 0, W, H, (250, 232, 196))
    rect(0, 430, W, 640, (214, 232, 222))
    for x in range(0, W, 86):
        rect(x, 430, x + 4, 640, (188, 214, 202))
    rect(0, 532, W, 536, (188, 214, 202))
    rect(0, 780, W, H, (172, 118, 74))
    rect(0, 780, W, 806, (196, 142, 92))
    for i in range(4):
        rect(0, 850 + i * 46, W, 854 + i * 46, (150, 100, 60))
    # Window with morning sun, shelf with jars.
    rrect(84, 84, 340, 360, 18, (146, 104, 66))
    rect(104, 104, 320, 340, (190, 226, 240))
    ellipse(262, 168, 42, 42, (252, 214, 96))
    ellipse(168, 300, 90, 34, (150, 198, 140))
    rect(204, 104, 216, 340, (146, 104, 66))
    rect(104, 216, 320, 228, (146, 104, 66))
    rect(688, 300, 956, 320, (146, 104, 66))
    for jx, jc in [(716, (226, 120, 96)), (792, (110, 176, 196)),
                   (868, (240, 196, 92))]:
        rrect(jx, 216, jx + 58, 300, 10, jc)
        rect(jx + 6, 200, jx + 52, 218, (120, 84, 52))

    # --- the robot -------------------------------------------------
    teal, teal_d = (92, 178, 182), (64, 142, 150)
    cream, ink = (252, 246, 230), (44, 52, 58)
    # Legs and feet on the counter.
    rect(448, 716, 486, 786, teal_d)
    rect(540, 716, 578, 786, teal_d)
    ellipse(462, 792, 44, 16, ink)
    ellipse(564, 792, 44, 16, ink)
    # Body with a little apron and a heart gauge.
    rrect(396, 520, 630, 736, 46, teal)
    rrect(438, 576, 588, 736, 30, cream)
    rect(438, 576, 588, 606, (226, 120, 96))
    ellipse(513, 656, 30, 28, (226, 96, 96))
    ellipse(513, 644, 30, 16, cream)
    # Arms raised high, holding the tray overhead like a trophy.
    line(410, 560, 300, 238, teal_d, 34)
    line(616, 560, 728, 238, teal_d, 34)
    ellipse(298, 232, 30, 30, teal)
    ellipse(730, 232, 30, 30, teal)
    # Head: rounded screen face, proud closed eyes, big smile.
    rrect(380, 300, 646, 532, 70, teal)
    rrect(408, 330, 618, 504, 54, (38, 54, 66))
    for ex in (468, 558):  # happy ^ ^ eyes
        for i in range(41):
            y = 414 - int(20 * math.sin(i / 40 * math.pi))
            ellipse(ex - 20 + i, y, 5, 5, (140, 240, 220))
    for i in range(61):    # open proud smile
        x = 483 + i
        y = 444 + int(24 * math.sin(i / 60 * math.pi))
        ellipse(x, y, 5, 5, (140, 240, 220))
    ellipse(438, 448, 20, 12, (240, 150, 140), alpha=0.8)  # blush
    ellipse(588, 448, 20, 12, (240, 150, 140), alpha=0.8)
    # Ears, antenna with a wheat stalk.
    ellipse(376, 416, 22, 40, teal_d)
    ellipse(650, 416, 22, 40, teal_d)
    line(513, 300, 513, 238, teal_d, 10)
    ellipse(513, 228, 16, 16, (226, 120, 96))
    # --- tray + hilariously lopsided loaf, held overhead -----------
    ellipse(514, 224, 252, 30, (150, 156, 164))
    ellipse(514, 216, 252, 28, (196, 202, 210))
    crust, crust_d = (214, 146, 72), (178, 110, 48)
    ellipse(470, 152, 196, 78, crust)          # main slump, left-heavy
    ellipse(642, 178, 104, 48, crust)          # droopy right shoulder
    ellipse(352, 178, 74, 42, crust_d)         # collapsed left end
    ellipse(470, 126, 150, 48, (232, 172, 96))  # golden top
    for sx, sy in [(400, 124), (486, 108), (566, 130)]:  # scores
        line(sx - 34, sy + 12, sx + 34, sy - 12, (250, 226, 176), 13)
    flour(470, 112, 90, rng)                   # flour dusting on top

    # Flour everywhere: head, body, counter drifts.
    flour(430, 316, 60, rng)
    flour(430, 520, 60, rng)
    flour(600, 700, 70, rng)
    flour(250, 812, 110, rng)
    flour(790, 820, 120, rng)
    flour(513, 800, 90, rng)
    for _ in range(46):                        # airborne dust motes
        ellipse(rng.randint(60, 964), rng.randint(120, 700),
                rng.randint(3, 7), rng.randint(3, 7),
                (255, 255, 250), alpha=0.75)
    # A spilled flour sack for the story.
    rrect(120, 668, 246, 792, 22, (232, 214, 182))
    rect(120, 668, 246, 700, (206, 184, 148))
    ellipse(183, 676, 52, 18, (252, 250, 244))
    text(183, 724, "FLOUR", (150, 116, 74), scale=4)

    text(512, 902, "I BAKED IT MYSELF", (92, 58, 34), scale=7)

    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    raw = b"".join(b"\x00" + bytes(buf[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(os.path.join(out, "entry.png"), "wb") as fh:
        fh.write(png)
    print("entry.png", len(png), "bytes")


if __name__ == "__main__":
    main()
