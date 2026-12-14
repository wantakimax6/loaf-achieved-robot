#!/usr/bin/env python3
"""Deterministic renderer for "Loaf Achieved!".

A tiny earnest kitchen robot that lost a fight with a bag of flour hoists its
first, hilariously lopsided sourdough over its head. Rendered with PIL at 3x
supersampling (3072x3072) and downscaled to 1024x1024 with LANCZOS, fixed
seed, so the shipped loaf.png is byte-stable and crisp.
"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 3  # supersampling factor
W = H = 1024

# warm kitchen palette
CREAM = (255, 243, 219)
PEACH = (255, 214, 165)
WALL = (252, 226, 190)
TEAL = (38, 122, 120)
TEAL_D = (24, 84, 86)
TEAL_L = (96, 178, 168)
MINT = (196, 232, 214)
CORAL = (232, 96, 76)
CORAL_D = (196, 66, 52)
AMBER = (255, 178, 44)
WOOD = (168, 108, 62)
WOOD_D = (128, 78, 42)
WOOD_L = (205, 150, 92)
CRUST = (196, 118, 48)
CRUST_D = (150, 82, 34)
CRUMB = (246, 214, 158)
FLOUR = (255, 252, 244)
INK = (52, 42, 38)
PINK = (244, 150, 140)


def sc(v):
    return int(round(v * S))


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(seq):
    return [(sc(x), sc(y)) for x, y in seq]


def font(size, bold=True):
    names = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    ]
    for n in names:
        if os.path.exists(n):
            return ImageFont.truetype(n, sc(size))
    return ImageFont.load_default()


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W * S, H * S), CREAM)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def overlay(self, draw_fn, blur=0):
        layer = Image.new("RGBA", self.img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        draw_fn(d)
        if blur:
            layer = layer.filter(ImageFilter.GaussianBlur(sc(blur)))
        self.img.paste(Image.alpha_composite(self.img.convert("RGBA"), layer).convert("RGB"), (0, 0))
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def rr(self, b, r, **kw):
        self.d.rounded_rectangle(box(*b), radius=sc(r), **kw)

    def ell(self, b, **kw):
        self.d.ellipse(box(*b), **kw)

    def poly(self, seq, **kw):
        self.d.polygon(pts(seq), **kw)

    def line(self, seq, fill, width, joint="curve"):
        self.d.line(pts(seq), fill=fill, width=sc(width), joint=joint)

    def text(self, xy, s, size, fill, anchor="mm", bold=True, stroke=0, stroke_fill=None):
        self.d.text((sc(xy[0]), sc(xy[1])), s, font=font(size, bold), fill=fill,
                    anchor=anchor, stroke_width=sc(stroke), stroke_fill=stroke_fill)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def background(c, rng):
    # vertical warm gradient wall
    top, mid, bot = (255, 236, 199), (253, 214, 168), (244, 188, 138)
    for y in range(H):
        t = y / H
        col = lerp(top, mid, t * 2) if t < 0.5 else lerp(mid, bot, (t - 0.5) * 2)
        c.d.line([(0, sc(y)), (sc(W), sc(y))], fill=col, width=S)
    # soft sun glow upper left
    def glow(d):
        d.ellipse(box(-260, -300, 560, 520), fill=(255, 220, 140, 110))
        d.ellipse(box(620, -240, 1260, 300), fill=(255, 190, 130, 70))
    c.overlay(glow, blur=60)
    # tile backsplash band
    c.d.rectangle(box(0, 548, W, 742), fill=(214, 236, 226))
    for x in range(0, W + 64, 64):
        c.line([(x, 548), (x, 742)], (178, 216, 202), 3)
    for y in (596, 644, 692):
        c.line([(0, y), (W, y)], (178, 216, 202), 3)
    for x in range(32, W, 128):
        for y in (572, 668):
            c.ell((x - 5, y - 5, x + 5, y + 5), fill=(150, 200, 186))
    # counter + cabinets + floor
    c.d.rectangle(box(0, 742, W, 782), fill=WOOD_L)
    c.d.rectangle(box(0, 742, W, 752), fill=(226, 176, 116))
    for x in range(-40, W, 150):
        c.line([(x, 780), (x + 60, 744)], (186, 130, 76), 3)
    c.d.rectangle(box(0, 782, W, 920), fill=TEAL)
    for x in range(24, W - 120, 168):
        c.rr((x, 800, x + 140, 902), 12, outline=TEAL_D, width=sc(5))
        c.ell((x + 62, 844, x + 78, 860), fill=AMBER)
    c.d.rectangle(box(0, 920, W, H), fill=(196, 132, 84))
    for x in range(-80, W + 80, 128):
        c.line([(x, H), (x + 44, 920)], (168, 106, 62), 4)
    c.line([(0, 920), (W, 920)], WOOD_D, 5)
    # braided rug under robot
    for i, col in enumerate([CORAL, CREAM, TEAL_L, AMBER, (240, 130, 110)]):
        rx, ry = 310 - i * 30, 52 - i * 8
        c.ell((512 - rx, 952 - ry, 512 + rx, 952 + ry), fill=col)


def window(c):
    # arched morning window, left
    c.rr((56, 84, 292, 470), 90, fill=(255, 250, 238), outline=WOOD, width=sc(10))
    c.rr((76, 104, 272, 450), 76, fill=(178, 226, 240))
    # sky gradient strips + sun + hills + cloud
    for i in range(18):
        y0 = 104 + i * 19
        c.d.rectangle(box(80, y0, 268, y0 + 20), fill=lerp((150, 210, 238), (255, 224, 168), i / 17))
    c.ell((196, 128, 256, 188), fill=(255, 214, 84))
    c.ell((206, 138, 246, 178), fill=(255, 232, 140))
    for cx, cy, r in [(120, 168, 26), (150, 156, 32), (182, 170, 24)]:
        c.ell((cx - r, cy - r * 0.62, cx + r, cy + r * 0.62), fill=(255, 252, 246))
    c.poly([(76, 450), (76, 372), (150, 322), (226, 380), (272, 348), (272, 450)], fill=(140, 198, 140))
    c.poly([(76, 450), (76, 404), (170, 362), (272, 412), (272, 450)], fill=(104, 172, 112))
    c.ell((70, 368, 210, 470), fill=(128, 190, 128))
    c.ell((160, 384, 282, 470), fill=(104, 172, 112))
    # frame cross + sill + curtains
    c.line([(174, 104), (174, 450)], (255, 250, 238), 9)
    c.line([(76, 282), (272, 282)], (255, 250, 238), 9)
    c.rr((44, 452, 304, 482), 10, fill=WOOD_L, outline=WOOD_D, width=sc(4))
    for side, x0 in [(0, 56), (1, 248)]:
        for i in range(5):
            x = x0 + i * 9 if side == 0 else x0 + i * 9
            c.poly([(x, 92), (x + 14, 92), (x + 6, 300), (x - 2, 300)], fill=(240, 120, 96) if i % 2 else CORAL)
    c.line([(48, 92), (300, 92)], WOOD_D, 8)
    # plant on sill
    c.poly([(222, 452), (232, 416), (268, 416), (278, 452)], fill=CORAL_D)
    for ang in (-50, -25, 0, 25, 50):
        ex = 250 + 34 * math.sin(math.radians(ang))
        ey = 416 - 40 * math.cos(math.radians(ang))
        c.line([(250, 418), (ex, ey)], (70, 150, 84), 6)
        c.ell((ex - 11, ey - 11, ex + 11, ey + 11), fill=(92, 178, 96))


def chalkboard_and_shelf(c):
    # chalkboard right: the joke in words
    c.rr((726, 96, 972, 330), 16, fill=(52, 74, 70), outline=WOOD, width=sc(12))
    c.rr((742, 112, 956, 314), 10, outline=(240, 240, 220), width=sc(3))
    c.text((849, 152), "FIRST", 44, (255, 250, 230))
    c.text((849, 204), "LOAF!", 52, (255, 214, 110))
    c.line([(776, 238), (922, 238)], (240, 240, 220), 3)
    c.text((849, 272), "day 1  ✓", 30, (196, 232, 214), bold=False)
    # little chalk loaf doodle
    c.ell((812, 286, 886, 312), outline=(255, 250, 230), width=sc(3))
    for x in (830, 849, 868):
        c.line([(x - 7, 296), (x + 7, 290)], (255, 250, 230), 3)
    # shelf with jars under board
    c.rr((716, 452, 982, 474), 8, fill=WOOD_L, outline=WOOD_D, width=sc(4))
    jars = [(736, CORAL, "JAM"), (800, AMBER, "HON"), (864, TEAL_L, "TEA")]
    for x, col, lab in jars:
        c.rr((x, 388, x + 52, 452), 10, fill=(255, 248, 232), outline=(196, 170, 140), width=sc(3))
        c.rr((x + 4, 404, x + 48, 448), 8, fill=col)
        c.rr((x + 2, 376, x + 50, 392), 6, fill=WOOD_D)
        c.text((x + 26, 426), lab, 15, (255, 252, 244))
    # wheat vase
    c.poly([(934, 452), (940, 408), (966, 408), (972, 452)], fill=TEAL)
    for ang in (-28, -12, 4, 20):
        ex = 953 + 30 * math.sin(math.radians(ang))
        ey = 408 - 52 * math.cos(math.radians(ang))
        c.line([(953, 410), (ex, ey)], (196, 150, 62), 4)
        for t in (0.55, 0.75, 0.95):
            gx, gy = 953 + (ex - 953) * t, 410 + (ey - 410) * t
            c.ell((gx - 7, gy - 12, gx + 7, gy + 12), fill=(232, 188, 96))
    # hanging pans / utensils right of robot, left of shelf
    c.line([(690, 356), (700, 420)], INK, 6)
    c.ell((664, 418, 736, 492), fill=(120, 128, 138), outline=(84, 92, 104), width=sc(5))
    c.ell((680, 434, 720, 476), fill=(158, 166, 178))


def string_lights(c):
    for sag, y0 in [(46, 26), (34, 66)]:
        pts_line = []
        for i in range(41):
            x = -10 + i * (1044 / 40)
            y = y0 + sag * math.sin(math.pi * (i / 40)) ** 1.2
            pts_line.append((x, y))
        c.line(pts_line, (110, 84, 60), 3)
        for i in range(1, 14):
            x, y = pts_line[i * 3]
            col = [AMBER, CORAL, TEAL_L, PINK][i % 4]
            c.line([(x, y), (x, y + 12)], INK, 3)
            c.ell((x - 9, y + 12, x + 9, y + 32), fill=col)
            c.ell((x - 4, y + 16, x + 2, y + 24), fill=(255, 255, 240))


def flour_puff(c, cx, cy, r, alpha=235):
    def draw(d):
        for dx, dy, rr_ in [(0, 0, r), (-r * 0.7, r * 0.25, r * 0.66), (r * 0.7, r * 0.22, r * 0.7),
                            (-r * 0.35, -r * 0.4, r * 0.6), (r * 0.4, -r * 0.38, r * 0.58)]:
            d.ellipse(box(cx + dx - rr_, cy + dy - rr_ * 0.78, cx + dx + rr_, cy + dy + rr_ * 0.78),
                      fill=(255, 252, 244, alpha))
    c.overlay(draw, blur=3)


def sparkle(c, cx, cy, r, col=(255, 214, 110)):
    c.poly([(cx, cy - r), (cx + r * 0.28, cy - r * 0.28), (cx + r, cy), (cx + r * 0.28, cy + r * 0.28),
            (cx, cy + r), (cx - r * 0.28, cy + r * 0.28), (cx - r, cy), (cx - r * 0.28, cy - r * 0.28)], fill=col)


def heart(c, cx, cy, r, col):
    c.ell((cx - r, cy - r * 0.72, cx, cy + r * 0.28), fill=col)
    c.ell((cx, cy - r * 0.72, cx + r, cy + r * 0.28), fill=col)
    c.poly([(cx - r * 0.92, cy - r * 0.05), (cx + r * 0.92, cy - r * 0.05), (cx, cy + r)], fill=col)


def loaf(c):
    # board, tilted: right side lower (the loaf is winning)
    board = [(286, 282), (742, 318), (734, 352), (294, 318)]
    c.poly([(x, y + 10) for x, y in board], fill=WOOD_D)
    c.poly(board, fill=WOOD_L)
    for t in (0.25, 0.5, 0.75):
        y1 = 272 + (306 - 272) * t
        y2 = 308 + (340 - 308) * t
        c.line([(300, y1), (730, y2)], (186, 130, 76), 3)
    c.ell((300, 282, 330, 306), outline=WOOD_D, width=sc(4))  # handle hole end
    # lopsided loaf body: high proud left dome, sagging right
    body = []
    for i in range(61):
        t = i / 60
        x = 338 + t * 372
        # dome profile skewed left, droops at right edge
        dome = math.sin(math.pi * min(1.0, t * 1.12)) ** 0.72
        y = 300 - 142 * dome + 30 * t * t
        body.append((x, y))
    body += [(716, 306), (698, 328), (640, 322), (470, 310), (360, 306), (338, 300)]
    c.ell((618, 232, 744, 350), fill=CRUST)  # sagging lobe, seam hidden by body
    c.poly(body, fill=CRUST)
    # golden gradient-ish bands
    for i, (dy, col) in enumerate([(0, (214, 140, 62)), (26, (202, 126, 52)), (56, CRUST)]):
        band = [(x, y + dy) for x, y in body[:61] if y + dy < 300]
        if len(band) > 2:
            c.line(band, col, 16)
    c.poly(body, outline=CRUST_D, width=sc(5))
    # the sag: a droopy lobe sliding off the right edge of the board
    c.ell((648, 262, 724, 336), fill=(210, 134, 58))
    c.poly([(678, 332), (706, 332), (692, 374)], fill=CRUST, outline=CRUST_D, width=sc(4))
    # pale scoring slashes on the dome
    for cx, cy, ang in [(428, 222, -24), (500, 200, -18), (568, 210, -10), (626, 238, 2)]:
        dx, dy = 23 * math.cos(math.radians(ang)), 23 * math.sin(math.radians(ang))
        c.line([(cx - dx, cy - dy), (cx + dx, cy + dy)], CRUST_D, 15)
        c.line([(cx - dx, cy - dy - 2), (cx + dx, cy + dy - 2)], (250, 224, 176), 9)
    # flour dusting on crust + scattered seeds
    rng = random.Random(7)
    for _ in range(46):
        x = rng.uniform(360, 700)
        t = (x - 338) / 372
        dome = math.sin(math.pi * min(1.0, t * 1.12)) ** 0.72
        ytop = 300 - 142 * dome + 30 * t * t
        y = ytop + rng.uniform(4, 44)
        r = rng.uniform(3, 8)
        c.ell((x - r, y - r * 0.6, x + r, y + r * 0.6), fill=(255, 246, 226))
    # steam hearts + wisps
    for cx, cy, r, col in [(408, 118, 17, PINK), (512, 92, 21, (244, 120, 110)), (616, 122, 15, PINK)]:
        heart(c, cx, cy, r, col)
    for cx in (452, 560):
        pts_w = [(cx + 13 * math.sin(i / 2.2), 152 - i * 9) for i in range(6)]
        c.line(pts_w, (255, 252, 244), 5)
    sparkle(c, 330, 150, 20)
    sparkle(c, 706, 168, 16)
    sparkle(c, 512, 140, 13, (255, 232, 160))


def robot(c, rng):
    # soft ground shadow
    def sh(d):
        d.ellipse(box(330, 900, 700, 962), fill=(90, 52, 30, 90))
    c.overlay(sh, blur=14)

    # raised arms first (behind board, in front of body sides)
    for sx, hx, bend in [(398, 338, 348), (626, 692, 678)]:
        # upper+forearm as thick jointed tube with segment rings
        path = [(sx, 612), (bend, 470), (hx, 330)]
        c.line(path, TEAL_D, 54)
        c.line(path, MINT, 42)
        c.line([(sx, 612), (bend, 470)], TEAL_L, 42)
        for t in (0.3, 0.55, 0.8):
            # ring across forearm
            x = bend + (hx - bend) * t
            y = 470 + (330 - 470) * t
            c.line([(x - 20, y + 6), (x + 20, y - 6)], TEAL_D, 7)
        c.ell((sx - 34, 578, sx + 34, 646), fill=TEAL, outline=TEAL_D, width=sc(5))  # shoulder
        c.ell((sx - 15, 593, sx + 15, 623), fill=AMBER)
    # legs + boots (tiny, on tiptoe with effort)
    for lx in (452, 572):
        c.rr((lx - 26, 792, lx + 26, 876), 18, fill=TEAL_D)
        c.rr((lx - 26, 792, lx + 26, 830), 18, fill=TEAL)
    c.rr((396, 862, 502, 908), 20, fill=CORAL, outline=CORAL_D, width=sc(5))
    c.rr((522, 862, 628, 908), 20, fill=CORAL, outline=CORAL_D, width=sc(5))
    c.d.rectangle(box(396, 892, 502, 908), fill=CORAL_D)
    c.d.rectangle(box(522, 892, 628, 908), fill=CORAL_D)
    flour_puff(c, 448, 890, 18, 180)
    flour_puff(c, 580, 890, 16, 180)

    # body: rounded enamel torso leaning back slightly under the load
    c.rr((388, 540, 636, 822), 74, fill=MINT, outline=TEAL_D, width=sc(6))
    c.rr((388, 540, 470, 822), 74, fill=(214, 242, 226))
    c.rr((388, 700, 636, 822), 60, fill=(170, 220, 202))
    c.rr((388, 540, 636, 822), 74, outline=TEAL_D, width=sc(6))
    # belly dial + buttons peeking beside apron
    c.ell((398, 640, 442, 684), fill=(255, 250, 238), outline=TEAL_D, width=sc(4))
    c.line([(420, 662), (434, 648)], CORAL, 5)
    for i, col in enumerate([CORAL, AMBER, TEAL_L]):
        c.ell((588, 646 + i * 30, 608, 666 + i * 30), fill=col, outline=TEAL_D, width=sc(3))

    # apron: coral gingham, flour-dusted, pocket + spoon
    apron = [(446, 576), (578, 576), (606, 806), (418, 806)]
    c.poly(apron, fill=(250, 238, 224), outline=CORAL_D, width=sc(5))
    for i in range(6):
        x = 436 + i * 30
        c.line([(x, 580), (x - 8 + i * 3, 802)], (244, 170, 152), 9)
    for i in range(7):
        y = 600 + i * 30
        c.line([(442 - i * 2, y), (582 + i * 2, y)], (244, 170, 152), 9)
    c.poly(apron, outline=CORAL_D, width=sc(5))
    c.line([(446, 576), (512, 540), (578, 576)], CORAL, 13)  # neck strap
    c.line([(424, 668), (600, 668)], CORAL, 12)              # waist tie
    c.ell((598, 640, 646, 674), fill=CORAL, outline=CORAL_D, width=sc(4))  # bow loops
    c.ell((598, 664, 646, 698), fill=CORAL_D)
    c.ell((592, 656, 614, 682), fill=AMBER, outline=CORAL_D, width=sc(3))
    c.rr((470, 706, 554, 782), 12, fill=(255, 246, 230), outline=CORAL_D, width=sc(4))
    c.line([(530, 712), (556, 648)], WOOD, 11)               # wooden spoon in pocket
    c.ell((538, 616, 574, 656), fill=WOOD_L, outline=WOOD_D, width=sc(4))
    heart(c, 512, 640, 20, CORAL)                            # apron heart
    # flour handprint + splotches on apron (lost the fight, clearly)
    flour_puff(c, 468, 626, 24, 205)
    flour_puff(c, 566, 756, 22, 205)
    flour_puff(c, 512, 800, 28, 195)
    c.ell((490, 740, 518, 766), fill=FLOUR)                  # palm print
    for i, dx in enumerate([-18, -6, 6, 18]):
        c.ell((504 + dx - 5, 714 - (8 if i in (1, 2) else 0), 504 + dx + 5, 742), fill=FLOUR)

    # neck + head
    c.rr((482, 516, 542, 556), 12, fill=TEAL_D)
    c.rr((366, 322, 658, 548), 88, fill=MINT, outline=TEAL_D, width=sc(7))
    c.rr((366, 322, 452, 548), 88, fill=(220, 246, 232))
    c.rr((366, 322, 658, 548), 88, outline=TEAL_D, width=sc(7))
    # ear dials
    for ex in (366, 658):
        c.ell((ex - 30, 418, ex + 30, 478), fill=CORAL, outline=CORAL_D, width=sc(5))
        c.ell((ex - 13, 435, ex + 13, 461), fill=AMBER)
    # antenna with a wheat-star, bent from the effort
    c.line([(404, 356), (356, 330), (326, 338)], TEAL_D, 9)
    sparkle(c, 318, 342, 21, AMBER)
    # flour mound on top of head like a defeated chef hat
    flour_puff(c, 452, 330, 52, 240)
    flour_puff(c, 540, 318, 42, 240)
    flour_puff(c, 612, 344, 32, 235)

    # face visor
    c.rr((404, 360, 620, 530), 64, fill=(34, 58, 66), outline=TEAL_D, width=sc(6))
    c.rr((420, 374, 520, 430), 28, fill=(58, 92, 100))
    # ONE big glowing eye, squinting with pride, looking up at the loaf
    def eye_glow(d):
        d.ellipse(box(428, 356, 596, 524), fill=(255, 178, 44, 90))
    c.overlay(eye_glow, blur=18)
    c.ell((446, 374, 578, 506), fill=AMBER, outline=(255, 214, 110), width=sc(6))
    c.ell((446, 374, 578, 506), outline=(196, 120, 20), width=sc(3))
    # iris/pupil shifted up toward the loaf
    c.ell((480, 404, 544, 468), fill=(120, 62, 16))
    c.ell((494, 412, 530, 448), fill=(40, 26, 18))
    c.ell((502, 416, 518, 432), fill=(255, 255, 246))
    c.ell((520, 438, 531, 449), fill=(255, 240, 200))
    # proud squint: lids squeeze the glowing eye into a happy crescent,
    # pupil still visible, rolled up toward the loaf
    c.poly([(440, 368), (584, 368), (584, 390), (512, 400), (440, 392)], fill=(34, 58, 66))
    c.line([(444, 398), (512, 407), (580, 396)], (255, 214, 110), 8)
    c.poly([(440, 512), (584, 512), (584, 498), (512, 490), (440, 500)], fill=(34, 58, 66))
    c.line([(444, 497), (512, 490), (580, 497)], (255, 214, 110), 7)
    # blush + flour smears on cheeks, proud open smile
    c.ell((414, 466, 462, 498), fill=(244, 150, 140))
    c.ell((562, 466, 610, 498), fill=(244, 150, 140))
    flour_puff(c, 430, 448, 16, 200)
    flour_puff(c, 596, 444, 15, 200)
    # proud open smile inside the visor, under the eye
    c.d.pieslice(box(478, 478, 546, 534), start=10, end=170, fill=(255, 250, 238))
    c.d.pieslice(box(492, 498, 532, 532), start=10, end=170, fill=(244, 120, 110))

    # hands gripping board underside (drawn after loaf board later? hands here,
    # board is drawn before robot arms' hands in render order below)
    for hx, hy in [(338, 318), (692, 352)]:
        c.ell((hx - 30, hy - 24, hx + 30, hy + 28), fill=MINT, outline=TEAL_D, width=sc(5))
        for i in range(3):
            fx = hx - 18 + i * 18
            c.rr((fx - 8, hy - 40, fx + 8, hy - 8), 8, fill=MINT, outline=TEAL_D, width=sc(4))
        flour_puff(c, hx, hy + 4, 20, 215)


def foreground(c, rng):
    # tipped flour bag, left foreground, spilling
    c.poly([(86, 896), (96, 700), (210, 664), (272, 716), (262, 896)], fill=(246, 232, 204), outline=(196, 164, 120), width=sc(5))
    c.poly([(96, 700), (210, 664), (272, 716), (238, 748), (140, 736)], fill=(255, 250, 238), outline=(196, 164, 120), width=sc(4))
    c.rr((122, 758, 240, 836), 12, fill=CORAL)
    c.text((181, 788), "FLOUR", 34, (255, 252, 244))
    c.text((181, 818), "extra soft", 17, (255, 226, 210), bold=False)
    flour_puff(c, 196, 706, 40, 235)
    flour_puff(c, 292, 892, 44, 225)   # spill pile
    flour_puff(c, 368, 912, 32, 215)
    flour_puff(c, 150, 914, 38, 220)
    # flour footprints trailing to the robot
    for i, (x, y) in enumerate([(318, 846), (356, 872), (330, 902), (392, 924)]):
        c.ell((x - 16, y - 9, x + 16, y + 9), fill=(255, 252, 244))
    # rolling pin foreground right
    c.line([(700, 918), (930, 884)], WOOD_L, 44)
    c.line([(700, 918), (930, 884)], WOOD, 6)
    c.line([(664, 924), (706, 917)], WOOD_D, 20)
    c.line([(926, 885), (968, 878)], WOOD_D, 20)
    flour_puff(c, 812, 904, 24, 200)
    # egg bowl on counter right + cracked egg (evidence)
    c.d.pieslice(box(752, 656, 918, 756), start=0, end=180, fill=TEAL, outline=TEAL_D, width=sc(5))
    for ex, ey in [(796, 690), (836, 678), (872, 690)]:
        c.ell((ex - 22, ey - 28, ex + 22, ey + 20), fill=(255, 246, 228), outline=(214, 188, 150), width=sc(3))
    c.ell((706, 726, 748, 752), fill=(255, 246, 228), outline=(214, 188, 150), width=sc(3))
    c.ell((720, 732, 736, 746), fill=AMBER)
    # milk bottle + butter on counter left
    c.rr((300, 640, 344, 744), 14, fill=(255, 252, 246), outline=(196, 200, 206), width=sc(4))
    c.rr((310, 612, 334, 646), 8, fill=(255, 252, 246), outline=(196, 200, 206), width=sc(4))
    c.rr((308, 606, 336, 622), 6, fill=CORAL)
    c.rr((300, 682, 344, 716), 8, fill=TEAL_L)
    c.text((322, 700), "MILK", 15, (255, 252, 244))
    c.rr((352, 712, 412, 744), 8, fill=(255, 226, 130), outline=(214, 178, 84), width=sc(4))
    # oven glow right behind counter
    c.rr((928, 600, 1010, 742), 14, fill=(84, 92, 104), outline=(58, 66, 78), width=sc(5))
    c.rr((942, 634, 996, 712), 10, fill=(255, 150, 60))
    c.rr((950, 644, 988, 702), 8, fill=(255, 196, 96))
    c.line([(940, 622), (998, 622)], (200, 208, 218), 8)
    for kx in (950, 970, 990):
        c.ell((kx - 6, 602, kx + 6, 614), fill=(200, 208, 218))
    # airborne flour dust everywhere + sparkles
    for _ in range(150):
        x, y = rng.uniform(30, 994), rng.uniform(120, 920)
        r = rng.uniform(2, 6)
        a = rng.randint(90, 200)
        c.ell((x - r, y - r, x + r, y + r), fill=(255, 252, 244, a))
    for cx, cy, r in [(300, 520, 15), (716, 540, 17), (660, 250, 12), (352, 250, 12), (806, 356, 13)]:
        sparkle(c, cx, cy, r)
    # warm vignette
    def vig(d):
        d.rectangle(box(0, 0, W, H), outline=(120, 64, 32, 70), width=sc(46))
    c.overlay(vig, blur=40)


def render(out_path):
    rng = random.Random(20261214)
    c = Canvas()
    background(c, rng)
    window(c)
    chalkboard_and_shelf(c)
    string_lights(c)
    robot(c, rng)      # arms/hands first...
    loaf(c)            # ...board+loaf over the fingertips, gripped look
    # redraw fingertips over board edge so the grip reads
    for hx, hy in [(338, 300), (692, 334)]:
        for i in range(3):
            fx = hx - 18 + i * 18
            c.rr((fx - 8, hy - 26, fx + 8, hy + 10), 8, fill=MINT, outline=TEAL_D, width=sc(4))
        flour_puff(c, hx, hy + 16, 18, 210)
    foreground(c, rng)
    img = c.img.resize((W, H), Image.LANCZOS)
    img.save(out_path, "PNG", optimize=True)
    return out_path


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    print(render(os.path.join(here, "loaf.png")))
