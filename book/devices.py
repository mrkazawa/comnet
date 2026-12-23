# -*- coding: utf-8 -*-
"""Devices and parcels for the animations (docs/assets/stage.js), made with the same drawing kit as the plates.
gen_site.py writes them to docs/assets/devices.js. Every drawing stands with the middle of its base on 0,0."""
import json
from iso import Plate, P


def _printer(p):
    p.box(0, 0, 0, 10, 7.5, 4.6, "n"); p.box(1.6, .8, 4.6, 6.8, 2.6, 1.8, "n", key=12); p.quad("L", 1.8, 7.5, 1.1, 6.4, 1.1, "ink", key=20)
    p.quad("T", 2.2, 7.5, 1.1, 5.6, 3.4, "paper e", key=21); p.rows("T", 3, 8.3, 1.1, 4, 3, .9, key=22); p.quad("L", 7.9, 7.5, 3.3, 1.1, .6, "ok", key=20)


def _tablet(p):
    p.box(1, .4, 0, 8, 3, .7, "g", key=1); p.box(0, 1, .7, 10, 1.1, 7, "g", key=5); p.quad("L", .8, 2.1, 1.5, 8.4, 5.4, "s1 s", key=6); p.rows("L", 1.8, 2.1, 5.7, 5.4, 4, 1.1, key=7)


def _camera(p): p.cyl(2, 2, 0, 1.9, .8, "g", key=0); p.cyl(2, 2, .8, .5, 5.4, "g", key=1); p.camera(0, 1, 7, key=3)
def _phone(p): p.box(0, 0, 0, 5.4, 1.1, 10, "g"); p.quad("L", .6, 1.1, 1.1, 4.2, 7.8, "s1 s", key=9); p.rows("L", 1.2, 1.1, 7.4, 3, 4, 1.4, key=10)
def _server(p): p.rack(0, 0, 0, 15, "g", 4)
def _names(p): p.db(5, 5, 0, 5, "b", None, 3, 3.4)


def _ap(p): p.cyl(3, 3, 0, 2.6, .6, "b", key=0); p.ap(3, 3, 2, key=5)
def _lock(p): p.lock(0, 0, 0, 1)


def _parcel(size, c):
    def f(p): p.box(-size / 2, -size / 2, -size / 2, size, size, size, c)
    return f


# name: drawing, middle of the base (x, y), scale
DEV = {
    "router": (lambda p: p.router(0, 0, 0), (4, 2.3), 6.4), "switch": (lambda p: p.switch(0, 0, 0), (7, 3), 5.2),
    "laptop": (lambda p: (p.laptop(0, 0, 0), p.rows("L", 1.4, 1, 4.2, 4, 3, .9, key=12)), (3.5, 3), 7), "tablet": (_tablet, (5, 1.8), 5.6), "phone": (_phone, (2.7, .6), 6),
    "printer": (_printer, (5, 4.2), 4.8), "camera": (_camera, (2, 2), 6), "server": (_server, (4, 4), 4.6), "names": (_names, (5, 5), 4.4), "ap": (_ap, (3, 3), 6.4),
    "cloud": (lambda p: p.cloud(0, 0, 0, 13, "n", h=4), (0, 0), 3.6), "stranger": (lambda p: p.person(0, 0, 0, "r", "pawn"), (0, 0), 3), "guest": (lambda p: p.person(0, 0, 0, "q", "hijab"), (0, 0), 3.5),
    "lock": (_lock, (3, 1.6), 3.2),
}
PARCEL = {"frame": (15, "q"), "ip": (10.5, "b"), "data": (6, "y"), "seal": (13, "v"), "bad": (13, "r")}


def one(draw, base, k):
    p = Plate(""); draw(p); cx, cy = P(*base, 0)
    body = "".join(i[2] for i in sorted(p.items, key=lambda i: (i[0], i[1])))
    xs, ys = [a - cx for a, _ in p.pts], [b - cy for _, b in p.pts]
    return dict(g=f'<g transform="scale({k}) translate({-cx:.2f} {-cy:.2f})">{body}</g>', up=round(-min(ys) * k), down=round(max(ys) * k), w=round((max(xs) - min(xs)) * k))


def script():
    out = {n: one(*v) for n, v in DEV.items()}
    out |= {"p-" + n: one(_parcel(s, c), (0, 0), 2.1) for n, (s, c) in PARCEL.items()}
    return "/* Written by tools/gen_site.py from book/devices.py. Do not edit. */\nwindow.CN_DEV = " + json.dumps(out, separators=(",", ":")) + ";\n"
