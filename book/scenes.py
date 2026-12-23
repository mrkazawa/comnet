# -*- coding: utf-8 -*-
"""The drawings. One opening scene per week, plus drawings inside the lessons.
Moving from (x, y) to (x + a, y - a) goes straight to the right on the page."""
from iso import Plate, P


# ------------------------------------------------------------------ parts used more than once
def txt(p, face, x, y, z, t, size=5.0, key=8000):
    """Text that lies on a wall: face 'L' (faces down-left) or 'R' (faces down-right)."""
    a, b = P(x, y, z)
    w = len(t) * size * .3
    return p.add(key, f'<text class="num" transform="translate({a:.1f} {b:.1f}) skewY({30 if face == "L" else -30})" text-anchor="middle" style="font-size:{size}px">{t}</text>', [(a - w, b - size), (a + w, b)])


def slab(p, x, y, w, d, c="f", z=0): return p.box(x, y, z - 1.6, w, d, 1.6, c, key=-1000 + (x + y) * .01)


def house(p, x, y, w=16, d=14, h=12, c="n", roof="w", z=0, door=True, win=0, num=""):
    k = x + y + (w + d) / 2
    p.box(x, y, z, w, d, h, c, key=k)
    m = y + d / 2
    p.poly([(x + w, y, z + h), (x + w, y + d, z + h), (x + w, m, z + h + 7)], c + "3 e", key=k + .1)
    p.poly([(x - 1, y - 1, z + h), (x + w + 1, y - 1, z + h), (x + w + 1, m, z + h + 7.6), (x - 1, m, z + h + 7.6)], roof + "3 e", key=k + .05)
    p.poly([(x - 1, y + d + 1, z + h), (x + w + 1, y + d + 1, z + h), (x + w + 1, m, z + h + 7.6), (x - 1, m, z + h + 7.6)], roof + "2 e", key=k + .2)
    if door: p.quad("L", x + 2, y + d, z, 4, 8, "ink", key=k + .3)
    for i in range(win): p.quad("L", x + 8.4 + i * 5, y + d, z + 4, 4, 4, "sky e", key=k + .3)
    if num: txt(p, "L", x + w * .68, y + d, z + h - 5.4, num, 4.2, k + .4)
    return p


def shop(p, x, y, w=30, d=22, h=17, awn="y", z=0, win="sky"):
    k = x + y + (w + d) / 2
    p.box(x, y, z, w, d, h, "n", key=k)
    p.quad("L", x + 2.5, y + d, z + 2.4, w * .52, 8.6, win + " e", key=k + .1)
    p.quad("L", x + w * .68, y + d, z, w * .2, 11, "w2 e", key=k + .1)
    n = 6
    for i in range(n):
        a, b = x + 1 + i * (w - 2) / n, x + 1 + (i + 1) * (w - 2) / n
        p.poly([(a, y + d, z + 14.4), (b, y + d, z + 14.4), (b, y + d + 5, z + 11.6), (a, y + d + 5, z + 11.6)], (awn + "1" if i % 2 else "paper") + " s", key=k + .3)
    p.quad("R", x + w, y + 4, z + 4, d - 9, 7, "sky e", key=k + .1)
    return p


def tower(p, x, y, w, d, h, c="n", z=0):
    k = x + y + (w + d) / 2
    p.box(x, y, z, w, d, h, c, key=k)
    for j in range(int((h - 3) // 6)):
        for i in range(int((w - 2) // 5)):
            p.quad("L", x + 2 + i * 5, y + d, z + 3 + j * 6, 3, 3.2, "sky s", key=k + .1)
        for i in range(int((d - 2) // 5)):
            p.quad("R", x + w, y + 2 + i * 5, z + 3 + j * 6, 3, 3.2, "sky s", key=k + .1)
    return p


def truck(p, x, y, z=0, c="g", s=1.0):
    k = x + y + 10
    p.box(x, y, z + 1.6, 17 * s, 7 * s, 8 * s, c, key=k)
    p.box(x + 17.6 * s, y + .4, z + 1.6, 5 * s, 6.2 * s, 6 * s, "n", key=k + 9)
    p.quad("R", x + 22.6 * s, y + 1.2, z + 4.4, 4.6 * s, 2.4 * s, "sky s", key=k + 9.1)
    for a in (3, 12, 19):
        cx, cy = P(x + a * s, y + 7 * s, z + 1.4)
        p.add(k + 9.2, f'<ellipse class="ink" cx="{cx:.1f}" cy="{cy:.1f}" rx="1.5" ry="2"/>', [(cx, cy)])
    return p


def scooter(p, x, y, z=0, c="y"):
    k = x + y + 5
    p.box(x, y, z + 1.4, 9, 3, 1.4, c, key=k)
    p.box(x, y - .3, z + 3, 4, 3.6, 4, c, key=k + .1)
    p.box(x + 8, y + .8, z + 1.4, 1, 1.4, 6, "g", key=k + .2)
    p.person(x + 6, y + 1.6, z + 2, "b", "cap", s=.62, key=k + .3)
    for a in (1.4, 8.6):
        cx, cy = P(x + a, y + 3, z + 1)
        p.add(k + .4, f'<ellipse class="ink" cx="{cx:.1f}" cy="{cy:.1f}" rx="1.2" ry="1.6"/>', [(cx, cy)])
    return p


def printer(p, x, y, z, key=None):
    k = key or x + y + 7
    p.box(x, y, z, 9, 7, 5, "g", key=k)
    p.quad("L", x + 1.6, y + 7, z + 1.2, 5.8, 1, "ink", key=k + .1)
    return p.quad("T", x + 2, y + 5.6, z + 1.8, 5, 5.4, "paper e", key=k + .2)


def tablet(p, x, y, z, screen="y1", key=None):
    k = key or x + y + 4
    p.box(x + 1.8, y - .4, z, 3, 2.4, .5, "g", key=k - .1)
    p.box(x, y, z + .4, 6.6, .7, 5.2, "g", key=k)
    return p.quad("L", x + .6, y + .7, z + 1, 5.4, 4, screen + " s", key=k + .1)


def coin(p, x, y, z, key=None): return p.cyl(x, y, z, 2, 1, "y", key=key)


# ------------------------------------------------------------------ week 1: from the phone to the server and back
def w1():
    p = Plate("A booth, an internet provider and a data centre, joined by one cable")
    slab(p, 0, 62, 48, 40)
    p.box(4, 66, 0, 26, 2, 24, "n", key=60)
    p.quad("L", 7, 68, 11, 12, 9, "ink e", key=60.1); p.rows("L", 8.6, 68, 18, 8, 3, 2.4, "tw", key=60.2)
    p.box(4, 76, 0, 26, 9, 11, "w", key=100)
    p.monitor(15, 78, 11, "y1", key=101, w=8, h=5.6)
    p.cyl(8, 80, 11, 1.4, 2.4, "n", key=101); p.cyl(11.4, 81, 11, 1.4, 2.4, "n", key=101.1)
    p.person(12, 73, 0, "v", "hijab", key=90)
    p.ap(27, 67.4, 21, key=99)
    p.router(32, 72, 0, key=99)
    p.person(40, 98, 0, "q", "long", key=138)
    p.phone(46, 95, 10, "y1", key=142)
    p.cable([(40, 74.5, .4), (58, 74.5, .4), (58, 40, .4), (66, 40, .4)])
    slab(p, 60, 18, 34, 36)
    tower(p, 64, 22, 24, 20, 30, "n")
    p.quad("L", 68, 42.1, 0, 8, 7, "ink", key=130)
    p.line([(76, 32, 30), (76, 32, 47)], "an", key=131); p.line([(72, 32, 36), (76, 32, 42), (80, 32, 36)], "an", key=131)
    a, b = P(76, 32, 48); p.add(131.2, f'<circle class="r2 e blink" cx="{a:.1f}" cy="{b:.1f}" r="1.5"/>', [(a, b - 2)])
    p.cable([(88, 30, .4), (100, 30, .4), (100, -6, .4), (112, -6, .4)])
    slab(p, 104, -30, 44, 38)
    for i in range(3): p.rack(110 + i * 11, -22, 0, 26, key=100 + i * 11)
    p.quad("L", 110, 1, 0, .1, .1, "ink", key=100)
    p.person(136, 0, 0, "b", "short", key=140)
    p.tag(1, 48, 95, 18).tag(2, 27, 68, 29).tag(3, 36, 80, 6).tag(4, 88, 44, 12).tag(5, 126, -12, 32)
    return p


def osi():
    p = Plate("Seven layers as a stack of slabs", pad=10)
    names = ["Physical", "Data link", "Network", "Transport", "Session", "Presentation", "Application"]
    col = ["n", "q", "b", "v", "y", "y", "y"]
    for i, (n, c) in enumerate(zip(names, col)):
        z = i * 9
        p.box(0, 0, z, 62, 40, 6.6, c, key=i * 10)
        a, b = P(31, 40, z + 2)
        p.add(i * 10 + .1, f'<text class="num" transform="translate({a:.1f} {b:.1f}) skewY(30)" text-anchor="middle">{i + 1}  {n}</text>', [])
    for n, z in ((1, 48), (2, 30), (3, 21), (4, 12), (5, 3)): p.tag(n, 62, 0, z)
    return p


# ------------------------------------------------------------------ week 2: behind the counter
def w2():
    p = Plate("The counter of a shop. Two tablets, a printer and a camera meet at one switch")
    p.room(104, 74, 34)
    p.window("L", 62, 12, 28, 15, mull=2)
    p.box(8, 22, 0, 66, 12, 12, "w", key=70)
    tablet(p, 14, 26, 12, key=80); tablet(p, 28, 26, 12, key=81)
    printer(p, 60, 24, 12, key=95)
    p.person(20, 15, 0, "v", "cap", key=35); p.person(36, 15, 0, "v", "hijab", key=50)
    p.camera(0, 44, 28, key=-900)
    p.box(34, 50, 0, 26, 12, 7, "w", key=100)
    p.switch(39, 53, 7, key=101, w=16)
    for x, y0, z in ((17, 34, 12), (31, 34, 12), (64, 34, 12)):
        p.line([(x, 34, 11), (x, 34, .2), (x, 46, .2), (42 + x * .12, 46, .2), (42 + x * .12, 50, .2)], "cb", key=99 if x < 60 else 99.5)
    p.cable([(1, 45, 27), (1, 45, .3), (34, 56, .3)])
    p.box(82, 1, 17, 16, 6, 1, "w", key=-980); p.router(86, 1.5, 18, key=-979)
    p.cable([(90, 3, 17), (90, 3, .3), (90, 56, .3), (60, 56, .3)])
    p.ap(46, 1.6, 27, key=-900)
    p.table(76, 46, 16, 12, 9); p.laptop(80, 48, 9, "s1", key=140); p.person(84, 63, 0, "p", "short", skin="k2", key=150)
    p.plant(97, 68, 0, 1.3)
    p.tag(1, 47, 60, 14).tag(2, 68, 31, 21).tag(3, 46, 2, 37).tag(4, 96, 2, 28)
    return p


def arp():
    p = Plate("A tablet asks everyone on the switch, and only the printer answers", pad=10)
    slab(p, 0, 0, 104, 62)
    p.table(6, 22, 16, 14, 9); tablet(p, 11, 28, 9, key=60)
    p.switch(44, 24, 0, key=80, w=18)
    p.table(82, 4, 18, 14, 9); printer(p, 86, 7, 9, key=120)
    p.table(84, 40, 16, 14, 9); p.laptop(88, 43, 9, "s1", key=160)
    p.box(20, 54, 0, 1.4, 1.4, 18, "g", key=95); p.camera(21, 54, 17, key=96)
    p.cable([(14, 37, .3), (14, 44, .3), (48, 44, .3), (48, 30, .3)]); p.cable([(62, 27, .3), (74, 27, .3), (74, 19, .3), (88, 19, .3)])
    p.cable([(60, 30, .3), (60, 58, .3), (92, 58, .3), (92, 54, .3)]); p.cable([(52, 30, .3), (52, 55, .3), (21, 55, .3)])
    p.envelope(30, 45, 3, 8, 5, "y", key=99)
    p.tag(1, 14, 30, 20).tag(2, 53, 27, 10).tag(3, 92, 10, 22).tag(4, 74, 21, 8)
    return p


# ------------------------------------------------------------------ week 3: the live sale
def w3():
    p = Plate("A live sale. The seller speaks to a phone, buyers pay, two servers answer")
    p.room(66, 74, 34)
    p.window("R", 44, 9, 20, 16, mull=1)
    p.box(5, 3, 9, 34, 6, 1, "w", key=-960); p.box(5, 3, 19, 34, 6, 1, "w", key=-959)
    for z in (10, 20):
        for i in range(4): p.box(7 + i * 8, 4, z, 5.4, 4, 4, "qybw"[(i + z // 10) % 4], key=-950 + i + z)
    p.table(16, 28, 20, 12, 11, "w"); p.box(20, 31, 12, 7, 5, 3, "y", key=66); p.box(28, 32, 12, 5, 4, 5, "q", key=67)
    p.person(26, 20, 0, "v", "long", s=1.15, key=45)
    p.box(41, 51, 0, .9, .9, 17, "g", key=100); p.box(38, 50, 17, 7, 1.2, 11, "g", key=101)
    cx, cy = P(41.5, 52, 23)
    p.add(100.5, f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="13" ry="15" fill="none" style="stroke:var(--y1);stroke-width:3"/>', [(cx - 13, cy - 15), (cx + 13, cy + 15)])
    p.table(48, 6, 14, 12, 10); tablet(p, 52, 11, 10, "y1", key=80); coin(p, 60.5, 14, 10, key=82)
    p.cable([(60, 18, .3), (60, 24, .3), (84, 24, .3), (84, 6, .3), (92, 6, .3)])
    p.cable([(84, 24, .3), (84, 38, .3), (100, 38, .3)])
    slab(p, 88, -22, 30, 32); p.sheet(97, -4, 14, 10, 11, key=130, n=5); p.box(96, -5, 0, 12, 13, 14, "b", key=110)
    slab(p, 96, 26, 30, 28); p.rack(102, 32, 0, 24, key=150); p.rack(113, 32, 0, 24, key=161)
    p.tag(1, 41, 52, 41).tag(2, 60, 15, 20).tag(3, 101, 2, 22).tag(4, 114, 40, 31)
    return p


def dns():
    p = Plate("The phone asks the resolver, the resolver asks three servers", pad=10)
    slab(p, 0, 44, 26, 24); p.bigphone(8, 54, 0, "y1", key=80)
    slab(p, 40, 18, 28, 26); p.rack(48, 24, 0, 24, key=80)
    p.cable([(26, 56, .3), (34, 56, .3), (34, 34, .3), (40, 34, .3)])
    for i, (x, y, c) in enumerate(((74, -34, "g"), (88, -6, "g"), (102, 22, "g"))):
        slab(p, x, y, 26, 22); p.rack(x + 7, y + 5, 0, 18 + i * 0, c, key=x + y + 20, units=4)
    p.cable([(68, 24, .3), (71, 24, .3), (71, -22, .3), (74, -22, .3)]); p.cable([(68, 30, .3), (80, 30, .3), (80, 6, .3), (88, 6, .3)])
    p.cable([(68, 38, .3), (102, 38, .3)])
    p.tag(1, 52, 28, 32).tag(2, 85, -25, 26).tag(3, 99, 3, 26).tag(4, 113, 31, 26)
    return p


# ------------------------------------------------------------------ week 4: poster walk
def w4():
    p = Plate("Students show their posters to each other")
    p.room(96, 66, 36)
    for i in range(3):
        x = 7 + i * 30
        p.quad("L", x, .2, 12, 23, 17, "paper e", key=-980)
        p.quad("L", x + 2, .3, 21, 4, 5, "y1 s", key=-979); p.quad("L", x + 9.6, .3, 21, 4, 5, "b1 s", key=-979); p.quad("L", x + 17, .3, 21, 4, 5, "v1 s", key=-979)
        p.line([(x + 6, .3, 23.4), (x + 9.6, .3, 23.4)], "ln", key=-978); p.line([(x + 13.6, .3, 23.4), (x + 17, .3, 23.4)], "ln", key=-978)
        p.rows("L", x + 2, .3, 18, 19, 3, 2, "t", key=-978)
    for x, y, c, h, k in ((22, 14, "v", "hijab", "k1"), (14, 30, "p", "short", "k2"), (27, 33, "q", "long", "k1"), (52, 14, "b", "short", "k2"), (47, 31, "w", "cap", "k1"), (62, 32, "q", "hijab", "k2"), (82, 15, "p", "long", "k1"), (80, 34, "g", "short", "k1")):
        p.person(x, y, 0, c, h, k)
    p.table(66, 48, 18, 11, 9, "n"); p.sheet(70, 50, 9, key=140, n=4)
    p.plant(6, 58, 0, 1.4)
    return p


# ------------------------------------------------------------------ week 5: a street with numbers
def w5():
    p = Plate("A street of houses with numbers, a gate, and the city outside")
    slab(p, 0, 0, 108, 66)
    p.quad("T", 0, 27, 0, 108, 13, "f3 s", key=-900)
    for i in range(9): p.quad("T", 4 + i * 12, 33, .1, 6, 1.2, "paper", key=-899)
    for i, c in enumerate("wqpw"): house(p, 6 + i * 24, 5, 17, 14, 11, "n", c, num=f".{i + 11}")
    for i, c in enumerate("pwq"): house(p, 16 + i * 26, 47, 17, 13, 10, "n", c, num=f".{i + 24}")
    p.box(3, 42, 0, 1, 1, 16, "g", key=48); p.quad("L", -5, 43.1, 11, 18, 7, "b1 e", key=48.2); txt(p, "L", 4, 43.2, 13, "192.168.10", 3.2, 48.3)
    p.box(108, 22, -1.6, 7, 24, 1.6, "f", key=130)
    p.box(109, 22, 0, 4, 4, 17, "b", key=133); p.box(109, 41, 0, 4, 4, 17, "b", key=156); p.box(108, 21, 17, 6, 25, 3, "b", key=157)
    slab(p, 124, 6, 48, 50)
    for x, y, w, d, h, c in ((128, 10, 14, 14, 38, "n"), (148, 12, 16, 14, 26, "n"), (132, 32, 13, 13, 22, "n"), (152, 34, 14, 14, 34, "n")): tower(p, x, y, w, d, h, c)
    p.cable([(115, 34, .2), (124, 34, .2)])
    p.person(46, 34, 0, "v", "cap", key=82); p.envelope(49, 34, 4, 6, 4, "y", key=86)
    p.tag(1, 4, 44, 23).tag(2, 40, 20, 27).tag(3, 111, 34, 25).tag(4, 150, 12, 44)
    return p


def street():
    p = Plate("One network as a row of houses, from the first address to the last", pad=10)
    slab(p, 0, 0, 168, 32)
    p.box(5, 9, 0, 1.2, 1.2, 14, "g", key=14); p.quad("L", 0, 11, 9, 15, 7, "b1 e", key=15); txt(p, "L", 7.4, 11.1, 11, ".0")
    house(p, 26, 6, 19, 15, 12, "b", "b", num=".1")
    for i, n in enumerate((".2", ".3")): house(p, 56 + i * 24, 6, 17, 14, 10, "n", "w", num=n)
    for i in range(3): p.disc(107 + i * 5, 14, 0, 1.1, "ink", key=120)
    house(p, 122, 6, 17, 14, 10, "n", "w", num=".254")
    p.box(154, 10, 0, 1.2, 1.2, 15, "g", key=165); p.cyl(155, 11, 15, 4.4, 3, "y", key=170)
    for r in (6, 9.4):
        a, b = P(155, 11, 20); p.add(171, f'<path class="wv" d="M{a-r:.1f},{b-r*.4:.1f}A{r*1.1:.1f},{r*1.1:.1f} 0 0 1 {a+r:.1f},{b-r*.4:.1f}"/>', [(a, b - r - 4)])
    p.tag(1, 7, 10, 23).tag(2, 36, 13, 29).tag(3, 77, 13, 27).tag(4, 158, 11, 33)
    return p


# ------------------------------------------------------------------ week 6: one plot, four rooms
def w6():
    p = Plate("One plot of land, cut into four equal rooms by walls with doors")
    p.room(96, 96, 0, grid=8)
    H = 13
    p.box(47, 0, 0, 2, 17, H, "b", key=42); p.box(47, 29, 0, 2, 38, H, "b", key=92); p.box(47, 79, 0, 2, 17, H, "b", key=136)
    p.box(0, 47, 0, 17, 2, H, "b", key=55); p.box(29, 47, 0, 18, 2, H, "b", key=86); p.box(49, 47, 0, 18, 2, H, "b", key=107); p.box(79, 47, 0, 17, 2, H, "b", key=136)
    p.box(10, 14, 0, 26, 8, 10, "w", key=40); p.monitor(18, 15, 10, "y1", key=42); p.person(22, 10, 0, "v", "cap", key=28); p.person(12, 32, 0, "v", "hijab", key=44)
    p.table(60, 14, 14, 12, 9); p.laptop(64, 16, 9, key=92); p.person(66, 9, 0, "q", "long", key=72); p.person(80, 30, 0, "p", "short", key=110); p.phone(84, 33, 9, "s1", key=118); p.person(62, 38, 0, "w", "short", "k2", key=100)
    p.rack(10, 60, 0, 20, key=80)
    for a, b in ((30, 64), (12, 84), (32, 84)): p.box(a, b, 0, 1.2, 1.2, 15, "g", key=a + b); p.camera(a + .6, b, 14, key=a + b + .5)
    for r in (6, 12, 18):
        a, b = P(72, 72, 0); p.add(-800, f'<ellipse class="wv" cx="{a:.1f}" cy="{b:.1f}" rx="{r*1.22:.1f}" ry="{r*.71:.1f}"/>', [])
    p.table(66, 66, 12, 12, 9); printer(p, 68, 68, 9, key=150)
    p.tag(1, 92, 6, 3).tag(2, 48, 57, 20).tag(3, 73, 48, 6).tag(4, 78, 84, 1)
    return p


# ------------------------------------------------------------------ week 7: the mall
def w7():
    p = Plate("Floor plan of a mall. One large hall, two shops, small kiosks and an empty area")
    p.room(128, 84, 0, grid=8)
    H = 15
    def cell(x, y, w, d, c, key):
        p.quad("T", x, y, .1, w, d, c + " s", key=-950); p.box(x, y, 0, w, 1.4, H, "n", key=key); p.box(x, y, 0, 1.4, d, H, "n", key=key + .1)
    cell(4, 4, 56, 50, "b1", 5); cell(66, 4, 28, 28, "y1", 60); cell(97, 4, 28, 28, "q1", 90)
    for i in range(4):
        for j in range(5): p.box(18 + i * 9, 18 + j * 7, 0, 5, 4, 4, "g", key=40 + i * 9 + j * 7)
    p.quad("L", 14, 5.6, 4, 36, 10, "paper e", key=6)
    p.box(74, 12, 0, 14, 5, 8, "w", key=92); p.person(82, 24, 0, "q", "long", key=106)
    for i in range(3): p.cyl(104 + i * 7, 16, 0, 2.4, 6 + i * 2, "q", key=118 + i * 7)
    for i, c in enumerate("vwyb"):
        x = 68 + i * 14; p.box(x, 42, 0, 9, 7, 8, c, key=x + 45); p.box(x - .8, 41, 12, 10.6, 9, 1.2, "paper1" if 0 else "n", key=x + 47)
        for a in (0, 8.2): p.box(x + a, 42, 8, .8, .8, 4, "g", key=x + 46)
    for i in range(12): p.quad("T", 6 + i * 10, 60, .1, 5, .8, "g1", key=-940); p.quad("T", 6 + i * 10, 79, .1, 5, .8, "g1", key=-940)
    p.person(30, 70, 0, "v", "hijab", key=100); p.sheet(37, 66, 8, 9, 9, key=112, n=4)
    p.tag(1, 32, 6, 23).tag(2, 80, 8, 20).tag(3, 90, 45, 18).tag(4, 84, 70, 2)
    return p


# ------------------------------------------------------------------ week 8: the plan on the table
def w8():
    p = Plate("A floor plan on a table, with an address label for every room")
    p.room(92, 70, 34)
    p.window("L", 14, 10, 30, 17, mull=2)
    p.table(20, 20, 50, 34, 12, "w")
    p.quad("T", 24, 23, 12.1, 42, 28, "paper e", key=110)
    for x, y, w, d, c in ((26, 25, 20, 24, "b1"), (48, 25, 16, 11, "y1"), (48, 38, 8, 11, "q1"), (58, 38, 6, 11, "v1")):
        p.quad("T", x, y, 12.2, w, d, c + " s", key=111)
        p.rows("T", x + 1.4, y + 2.6, 12.3, w - 2.8, 2, 2, "t", key=112)
    p.box(62, 47, 12.2, 2, 2, 6, "y", key=140)
    p.person(12, 36, 0, "v", "hijab", key=46); p.person(46, 12, 0, "p", "short", "k2", key=60); p.person(80, 44, 0, "q", "long", key=160)
    p.plant(6, 6, 0, 1.4); p.box(78, 4, 0, 10, 8, 16, "g", key=84)
    return p


# ------------------------------------------------------------------ week 9: the host at the door
def w9():
    p = Plate("The entrance of a restaurant. A host hands out table numbers to new guests")
    p.room(96, 76, 36)
    p.window("L", 58, 11, 30, 17, mull=2)
    p.quad("L", 8, .2, 11, 34, 19, "ink e", key=-985)
    for r in range(3):
        for i in range(5):
            on = (r * 5 + i) in (0, 1, 2, 5, 6)
            p.quad("L", 10.4 + i * 6.2, .3, 23.6 - r * 5.6, 4.6, 4, ("y1" if on else "n1") + " s", key=-984)
            txt(p, "L", 12.7 + i * 6.2, .3, 24.8 - r * 5.6, f"{r * 5 + i + 10}", 3, -983)
    p.box(12, 26, 0, 20, 9, 12, "w", key=52); p.router(17, 27, 12, key=54)
    p.person(20, 18, 0, "b", "cap", s=1.1, key=40)
    for x, y, c, h, k in ((50, 30, "q", "long", "k1"), (66, 30, "p", "short", "k2"), (82, 30, "w", "hijab", "k1")): p.person(x, y, 0, c, h, k)
    p.quad("L", 33, 33, 6, 8, 6, "y1 e", key=72); txt(p, "L", 37, 33.1, 7.6, ".13", 4.6, 72.1)
    p.table(20, 54, 14, 12, 9); p.person(16, 60, 0, "q", "hijab", key=70); p.phone(26, 57, 9, "y1", key=100)
    cx, cy = P(33, 66, 12); p.add(118, f'<circle class="paper e" cx="{cx:.1f}" cy="{cy:.1f}" r="4.4"/><path class="ln" d="M{cx:.1f},{cy-3:.1f}V{cy:.1f}h2.4"/>', [(cx, cy)])
    p.tag(1, 18, 32, 21).tag(2, 53, 30, 37).tag(3, 41, 1, 32).tag(4, 38, 66, 16)
    return p


# ------------------------------------------------------------------ week 10: two branches, two lines
def w10():
    p = Plate("Two shops joined by two lines. A digger has cut the main line")
    slab(p, 0, 66, 44, 40); shop(p, 6, 70, 30, 22, 17, "y"); p.router(16, 98, 0, key=130)
    slab(p, 120, -54, 44, 40); shop(p, 126, -50, 30, 22, 17, "q"); p.router(134, -22, 0, key=130)
    p.box(44, 8, -1.6, 76, 20, 1.6, "f", key=-990)
    p.cable([(22, 98, .3), (52, 98, .3), (52, 18, .3), (70, 18, .3)], "cb", key=-500)
    p.line([(96, 18, .3), (112, 18, .3), (112, -19, .3), (134, -19, .3)], "cr", key=-500)
    p.box(76, 12, 0, 13, 10, 3, "g", key=90); p.box(77, 13, 3, 9, 8, 8, "y", key=91); p.quad("L", 78.4, 21, 5.4, 5, 4, "sky e", key=92)
    p.box(86, 15, 7, 3, 3, 9, "y", key=93); p.box(89, 15.4, 13.6, 9, 2.2, 2.2, "y", key=94); p.box(96, 15, 3, 4, 3, 11, "g", key=95)
    a, b = P(72, 18, 1); p.add(96, f'<path d="M{a-3:.1f},{b-3:.1f}l6,6m0,-6l-6,6" style="stroke:var(--r2);stroke-width:2;fill:none"/>', [])
    p.person(82, 26, 0, "w", "cap", key=112)
    p.cable([(24, 103, .3), (24, 120, .3), (150, 120, .3), (176, 30, .3), (176, -34, .3), (164, -34, .3)], "cg", key=-500)
    slab(p, 92, 82, 20, 20); p.line([(102, 92, 0), (102, 92, 34)], "an", key=200); p.line([(96, 92, 0), (102, 92, 28), (108, 92, 0)], "an", key=200)
    p.ap(102, 92, 34, key=201)
    p.tag(1, 20, 80, 28).tag(2, 140, -40, 28).tag(3, 52, 74, 3).tag(4, 108, 98, 24)
    return p


# ------------------------------------------------------------------ week 11: the bouncer
def w11():
    p = Plate("The door of a club. A bouncer checks a list, and a back door has one purpose")
    slab(p, 0, 0, 128, 84)
    p.box(12, 6, 0, 84, 34, 36, "g", key=60)
    p.quad("L", 24, 40.1, 0, 14, 22, "ink", key=70); p.quad("L", 18, 40.1, 26, 44, 7, "y1 e", key=70); txt(p, "L", 40, 40.2, 28, "203.0.113.5", 5.4, 71)
    p.quad("L", 48, 40.1, 6, 20, 13, "b1 e", key=70)
    p.person(31, 48, 0, "v", "short", "k2", s=1.35, key=85)
    p.sheet(37, 47, 13, 7, 9, key=92, n=5)
    for i, (c, h, k) in enumerate((("q", "long", "k1"), ("p", "short", "k1"))): p.person(50 + i * 13, 58, 0, c, h, k)
    for i in range(3): p.person(80 + i * 12, 66, 0, "r", "pawn", key=150 + i * 12)
    for i in range(6):
        p.box(44 + i * 9, 67, 0, .9, .9, 7, "y", key=112 + i * 9)
        if i < 5: p.line([(44.4 + i * 9, 67.6, 6.4), (48.9 + i * 9, 67.6, 5), (53.4 + i * 9, 67.6, 6.4)], "cr", key=113 + i * 9)
    p.quad("R", 96.1, 16, 0, 11, 18, "v1 e", key=99); txt(p, "R", 96.2, 21.5, 19.6, "443", 5, 100)
    p.envelope(104, 20, 5, 8, 5.4, "y", key=130)
    p.tag(1, 64, 41, 31).tag(2, 24, 50, 44).tag(3, 46, 50, 21).tag(4, 97, 21, 27)
    return p


# ------------------------------------------------------------------ week 12: opening day
def w12():
    p = Plate("Opening day. A ribbon in front of the shop, and guests are waiting")
    slab(p, 0, 0, 104, 78)
    shop(p, 14, 6, 58, 30, 26, "y"); p.router(22, 10, 26, key=70); p.ap(56, 22, 26, key=90)
    p.box(18, 48, 0, 1.4, 1.4, 11, "y", key=70); p.box(70, 48, 0, 1.4, 1.4, 11, "y", key=122)
    p.quad("L", 19, 49, 7, 51, 2.4, "y2 s", key=110)
    p.person(42, 42, 0, "v", "hijab", s=1.1, key=90)
    for x, y, c, h, k in ((26, 60, "q", "long", "k1"), (40, 64, "p", "short", "k2"), (56, 62, "w", "cap", "k1"), (72, 64, "b", "short", "k1")): p.person(x, y, 0, c, h, k)
    p.plant(8, 40, 0, 1.6); p.plant(82, 40, 0, 1.6)
    return p


# ------------------------------------------------------------------ week 13: Wi-Fi
def w13():
    p = Plate("A cafe from above. One access point, a thick wall, a neighbour on the same channel, a guest")
    p.room(100, 84, 0, grid=8)
    p.box(0, 0, 0, 72, 1.6, 20, "n", key=-900); p.box(0, 1.6, 0, 1.6, 82, 20, "n", key=-899)
    p.box(70, 0, 0, 5, 58, 22, "g", key=104)
    p.box(33, 27, 0, 1.6, 1.6, 26, "g", key=60); p.ap(34, 28, 26, key=61)
    for r in (16, 28, 40):
        a, b = P(34, 28, 0); p.add(-800, f'<ellipse class="wv" cx="{a:.1f}" cy="{b:.1f}" rx="{r*1.22:.1f}" ry="{r*.71:.1f}"/>', [])
    p.box(6, 58, 0, 20, 8, 10, "w", key=80); p.monitor(10, 59, 10, "y1", key=81); p.person(16, 54, 0, "v", "cap", key=66)
    p.table(46, 46, 14, 12, 9); p.laptop(50, 48, 9, key=112); p.person(64, 47, 0, "q", "long", key=113); p.person(50, 65, 0, "p", "short", "k2", key=118)
    p.table(82, 24, 12, 12, 9); p.person(90, 19, 0, "w", "short", key=108); p.phone(86, 28, 9, "r1", key=126)
    slab(p, 116, 8, 30, 34, "f"); p.box(120, 12, 0, 20, 20, 18, "n", key=150); p.quad("L", 124, 32.1, 0, 6, 11, "ink", key=151); p.ap(130, 22, 18, key=152, c="r", wc="wvr")
    p.tag(1, 34, 28, 41).tag(2, 73, 20, 28).tag(3, 130, 22, 32).tag(4, 64, 47, 33)
    return p


# ------------------------------------------------------------------ week 14: the highway
def w14():
    p = Plate("A road with a free VIP lane, a slow truck, and a green tunnel to the other branch")
    slab(p, 0, 0, 172, 58)
    p.quad("T", 0, 8, 0, 172, 40, "f3 s", key=-900); p.quad("T", 0, 36, .1, 172, 12, "y1 s", key=-899)
    for y in (21,):
        for i in range(14): p.quad("T", 3 + i * 12.4, y, .1, 7, 1, "paper", key=-898)
    scooter(p, 40, 41, 0, "y"); scooter(p, 86, 41, 0, "y")
    truck(p, 14, 11, 0, "n"); truck(p, 46, 11, 0, "g"); truck(p, 80, 11, 0, "n"); truck(p, 28, 25, 0, "g"); truck(p, 60, 25, 0, "n"); truck(p, 92, 25, 0, "g")
    p.box(122, 5, 0, 42, 3, 20, "v", key=130); p.box(122, 45, 0, 42, 4, 20, "v", key=190); p.box(121, 4, 20, 44, 46, 4, "v", key=200)
    p.lock(136, 49, 7, 1.3, "v", key=210)
    p.tag(1, 6, 24, 2).tag(2, 64, 42, 2).tag(3, 66, 28, 16).tag(4, 143, 27, 30)
    return p


# ------------------------------------------------------------------ week 15: Saturday night
def w15():
    p = Plate("Saturday night. A phone rings, a graph drops, a calm technician works through a list")
    p.room(94, 72, 36, wall="g")
    p.window("L", 56, 10, 28, 17, "ink", mull=2)
    p.quad("L", 6, .2, 9, 38, 21, "paper e", key=-985)
    a = [P(8 + x, .3, 12 + z) for x, z in ((0, 11), (5, 12), (10, 10.6), (15, 12), (20, 11.4), (23, 2), (28, 1.4), (34, 1.6))]
    p.add(-984, '<path d="M' + "L".join(f"{x:.1f},{y:.1f}" for x, y in a) + '" style="fill:none;stroke:var(--r2);stroke-width:1.6"/>', [])
    p.table(18, 26, 40, 16, 11, "w"); p.monitor(24, 29, 11, "s1", key=90); p.rows("L", 26, 30.6, 17.6, 6, 3, 1.4, "t", key=91)
    p.sheet(37, 31, 11.2, 7, 9, key=92, n=6)
    p.phone(49, 32, 11.2, "r1", key=95)
    cx, cy = P(51, 34, 14)
    for r in (4.6, 7.4): p.add(96, f'<path class="wvr blink" d="M{cx-r:.1f},{cy-r*.4:.1f}A{r*1.1:.1f},{r*1.1:.1f} 0 0 1 {cx+r:.1f},{cy-r*.4:.1f}"/>', [])
    p.person(38, 50, 0, "v", "hijab", s=1.15, key=112)
    p.rack(76, 14, 0, 26, key=100, light="r2"); p.plant(8, 60, 0, 1.4)
    p.table(66, 46, 16, 12, 9); p.box(69, 48, 9, 9, 7, 1.4, "y", key=130); p.rows("T", 70.4, 49.8, 10.5, 6, 3, 1.6, "t", key=131)
    p.tag(1, 55, 36, 21).tag(2, 41, 40, 15).tag(3, 26, 1, 35).tag(4, 73, 50, 16)
    return p


def ladder():
    p = Plate("Six steps from the cable up to the app", pad=10)
    col = ["n", "q", "b", "b", "y", "y"]
    for i, c in enumerate(col):
        x, z = i * 23, (i + 1) * 7
        p.box(x, 0, 0, 22, 26, z, c, key=x)
        p.tag(i + 1, x + 4, 26, z - 3)
    p.person(8, 10, 7, "v", "hijab", key=14)
    p.quad("L", 30, 16, 16, 9, 6, "paper e", key=46); txt(p, "L", 34.4, 16.1, 18, "IP")
    p.router(53, 9, 21, key=66); p.cloud(80, 13, 29, 9, "n", key=94, h=3)
    p.sheet(98, 8, 35.4, 9, 10, key=112, n=4); p.bigphone(122, 13, 42, "y1", key=140, w=7, h=13)
    return p


# ------------------------------------------------------------------ week 16: two locations, one team
def w16():
    p = Plate("Two locations joined by a green tunnel. The team shows the network to the owner")
    slab(p, 0, 58, 48, 44); shop(p, 6, 62, 32, 24, 18, "y"); p.ap(20, 74, 18, key=96)
    slab(p, 104, -46, 48, 44); shop(p, 110, -42, 32, 24, 18, "q"); p.ap(124, -30, 18, key=96)
    p.line([(48, 88, 2.4), (76, 88, 2.4), (76, -10, 2.4), (104, -10, 2.4)], "tun", key=-500)
    p.cable([(48, 88, 2.4), (76, 88, 2.4), (76, -10, 2.4), (104, -10, 2.4)], "cb", key=-499)
    slab(p, 86, 34, 66, 48); p.table(98, 44, 28, 14, 11); p.monitor(104, 47, 11, "s1", key=160); p.router(115, 48, 11, key=166)
    a = [P(105 + x, 48.3, 14.4 + z) for x, z in ((0, 0), (2, 1), (4, .6), (6, 2.6), (7, 3))]
    p.add(161, '<path d="M' + "L".join(f"{x:.1f},{y:.1f}" for x, y in a) + '" style="fill:none;stroke:var(--v2);stroke-width:1.2"/>', [])
    for x, y, c, h, k in ((98, 66, "v", "hijab", "k1"), (110, 68, "b", "short", "k2"), (122, 68, "q", "long", "k1"), (142, 58, "w", "brim-w", "k1")): p.person(x, y, 0, c, h, k)
    return p


# ------------------------------------------------------------------ home: a business that grows with every lesson
def grow():
    p = Plate("Your business grows from a booth to a franchise", pad=10)
    slab(p, -4, 60, 60, 34); slab(p, 60, 18, 48, 44); slab(p, 112, -30, 54, 46); slab(p, 172, -96, 60, 66)
    def booth(q):
        q.box(8, 66, 0, 22, 12, 11, "w", key=80); q.box(9, 66, 0, 1, 1, 25, "g", key=70); q.box(28, 66, 0, 1, 1, 25, "g", key=90)
        for i in range(5): q.poly([(7 + i * 4.8, 64, 28), (11.8 + i * 4.8, 64, 28), (11.8 + i * 4.8, 82, 22), (7 + i * 4.8, 82, 22)], ("y1" if i % 2 else "paper") + " s", key=100 + i * .1)
        q.cyl(14, 73, 11, 1.6, 3, "n", key=86); tablet(q, 20, 72, 11, key=87); q.person(18, 63, 0, "v", "cap", key=60); q.person(36, 82, 0, "q", "long", key=130); q.phone(41, 82, 9, "y1", key=133)
    def one(q): shop(q, 66, 24, 32, 22, 18, "y"); q.ap(82, 34, 18, key=112); q.person(92, 54, 0, "p", "short", "k2", key=150); q.person(76, 55, 0, "q", "hijab", key=140)
    def two(q):
        shop(q, 118, -26, 20, 26, 26, "q"); q.router(122, -18, 26, key=120); shop(q, 142, -22, 20, 24, 18, "b"); q.ap(152, -12, 18, key=150)
        q.line([(98, 40, .4), (110, 40, .4), (110, 6, .4), (126, 6, .4)], "cb", key=-500)
    def big(q):
        tower(q, 180, -88, 24, 24, 54, "n"); q.box(184, -84, 54, 16, 16, 5, "y", key=126); q.ap(192, -76, 59, key=127)
        shop(q, 208, -74, 20, 24, 18, "y"); q.person(196, -46, 0, "v", "hijab", key=160); q.person(210, -40, 0, "w", "brim-w", key=175)
        q.line([(160, -20, .4), (168, -20, .4), (168, -56, .4), (184, -56, .4)], "cb", key=-500)
    for i, f in enumerate((booth, one, two, big)): p.group(f"g{i}", f)
    return p


HERO = {1: w1, 2: w2, 3: w3, 4: w4, 5: w5, 6: w6, 7: w7, 8: w8, 9: w9, 10: w10, 11: w11, 12: w12, 13: w13, 14: w14, 15: w15, 16: w16}
FIG = dict(osi=osi, arp=arp, dns=dns, street=street, ladder=ladder, grow=grow)
