# -*- coding: utf-8 -*-
"""Small isometric drawing kit. Every illustration in the chapters is built from these parts,
so the line weight, the angle and the four colours stay the same everywhere.

Colour has one meaning in every plate:
  red    = trouble or a stranger     green = protection and staff
  yellow = data and money            blue  = network equipment
  the rest is neutral: walls, tables, floors, ordinary people

Axes: x runs down-right, y runs down-left, z runs up. One unit is 10 cm in a room scene."""
import math

C30, S30 = math.cos(math.radians(30)), math.sin(math.radians(30))


def P(x, y, z=0):
    return ((x - y) * C30, (x + y) * S30 - z)


def fmt(p): return f"{p[0]:.1f},{p[1]:.1f}"
def path(pts, close=True): return "M" + "L".join(fmt(p) for p in pts) + ("Z" if close else "")


class Plate:
    """Collects parts with a depth key and writes one SVG with a tight view box."""

    def __init__(self, title, pad=14):
        self.title, self.pad, self.items, self.pts, self.n, self.marks = title, pad, [], [], 0, []

    # ---- low level
    def add(self, key, svg, pts):
        self.n += 1
        self.items.append((key, self.n, svg))
        self.pts += pts
        return self

    def poly(self, pts3, cls, key=None, extra=""):
        q = [P(*p) for p in pts3]
        k = key if key is not None else max(p[0] + p[1] + p[2] * .01 for p in pts3)
        return self.add(k, f'<path class="{cls}" d="{path(q)}"{extra}/>', q)

    def line(self, pts3, cls="ln", key=None):
        q = [P(*p) for p in pts3]
        k = key if key is not None else max(p[0] + p[1] for p in pts3)
        return self.add(k, f'<path class="{cls}" d="{path(q, False)}"/>', q)

    # ---- solids
    def box(self, x, y, z, w, d, h, c="n", key=None, edge=True):
        """Three visible faces: top, left (faces down-left, y max) and right (faces down-right, x max)."""
        k = key if key is not None else x + w / 2 + y + d / 2 + z * .02
        T = [P(x, y, z + h), P(x + w, y, z + h), P(x + w, y + d, z + h), P(x, y + d, z + h)]
        L = [P(x, y + d, z + h), P(x + w, y + d, z + h), P(x + w, y + d, z), P(x, y + d, z)]
        R = [P(x + w, y, z + h), P(x + w, y + d, z + h), P(x + w, y + d, z), P(x + w, y, z)]
        s = f'<path class="{c}1 e" d="{path(T)}"/>'
        if h > 0:
            s += f'<path class="{c}2 e" d="{path(L)}"/><path class="{c}3 e" d="{path(R)}"/>'
        return self.add(k, s, T + L + R)

    def quad(self, face, x, y, z, w, h, cls, key=None, extra=""):
        """Flat rectangle on a face. face 'L': plane y=const, runs along x. 'R': plane x=const, runs along y. 'T': floor."""
        if face == "L":
            p = [(x, y, z), (x + w, y, z), (x + w, y, z + h), (x, y, z + h)]
        elif face == "R":
            p = [(x, y, z), (x, y + w, z), (x, y + w, z + h), (x, y, z + h)]
        else:
            p = [(x, y, z), (x + w, y, z), (x + w, y + h, z), (x, y + h, z)]
        return self.poly(p, cls, key, extra)

    def disc(self, x, y, z, r, cls, key=None):
        cx, cy = P(x, y, z)
        a, b = r * 1.2247, r * .7071
        k = key if key is not None else x + y + z * .02
        return self.add(k, f'<ellipse class="{cls}" cx="{cx:.1f}" cy="{cy:.1f}" rx="{a:.1f}" ry="{b:.1f}"/>', [(cx - a, cy - b), (cx + a, cy + b)])

    def cyl(self, x, y, z, r, h, c="n", key=None):
        (cx, cy), a, b = P(x, y, z), r * 1.2247, r * .7071
        k = key if key is not None else x + y + z * .02
        t = cy - h
        s = (f'<path class="{c}2 e" d="M{cx-a:.1f},{t:.1f}V{cy:.1f}A{a:.1f},{b:.1f} 0 0 0 {cx+a:.1f},{cy:.1f}V{t:.1f}Z"/>'
             f'<path class="{c}3" d="M{cx+a*.35:.1f},{t+b*.9:.1f}V{cy+b*.93:.1f}A{a:.1f},{b:.1f} 0 0 0 {cx+a:.1f},{cy:.1f}V{t:.1f}Z"/>'
             f'<path class="ol" d="M{cx-a:.1f},{t:.1f}V{cy:.1f}A{a:.1f},{b:.1f} 0 0 0 {cx+a:.1f},{cy:.1f}V{t:.1f}"/>'
             f'<ellipse class="{c}1 e" cx="{cx:.1f}" cy="{t:.1f}" rx="{a:.1f}" ry="{b:.1f}"/>')
        return self.add(k, s, [(cx - a, t - b), (cx + a, cy + b)])

    def prism(self, pts, z, h, c="n", key=None):
        """Extruded outline. pts are (x, y) in order. Only walls that face the viewer are drawn."""
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
        if area < 0:
            pts = pts[::-1]
        walls = []
        for a, b in zip(pts, pts[1:] + pts[:1]):
            nx, ny = b[1] - a[1], a[0] - b[0]
            if nx + ny > 1e-6:
                walls.append((a[0] + b[0] + a[1] + b[1], a, b, nx > ny))
        s, q = "", []
        for _, a, b, right in sorted(walls, key=lambda w: w[0]):
            f = [P(*a, z + h), P(*b, z + h), P(*b, z), P(*a, z)]
            q += f
            s += f'<path class="{c}{3 if right else 2} s" d="{path(f)}"/>'
        T = [P(x, y, z + h) for x, y in pts]
        k = key if key is not None else sum(p[0] + p[1] for p in pts) / len(pts) + z * .02
        return self.add(k, s + f'<path class="{c}1 e" d="{path(T)}"/>', q + T)

    # ---- things
    def cloud(self, x, y, z, r=20, c="n", key=None, h=5):
        circ = [(-.75, .1, .5), (-.25, -.35, .58), (.38, -.2, .62), (.8, .25, .42), (.1, .35, .55)]
        n, out = 72, []
        for i in range(n):
            t = 2 * math.pi * i / n
            dx, dy = math.cos(t), math.sin(t)
            best = 0
            for cx, cy, cr in circ:
                b = dx * cx + dy * cy
                disc = b * b - (cx * cx + cy * cy - cr * cr)
                if disc > 0:
                    best = max(best, b + math.sqrt(disc))
            u, v = dx * best * r, dy * best * r       # u to the right of the page, v down the page
            out.append((x + u * .5 / C30 * 1.22 + v * .9, y - u * .5 / C30 * 1.22 + v * .9))
        return self.prism(out, z, h, c, key)

    def person(self, x, y, z=0, c="p", hair="short", skin="k1", s=1.0, key=None, bag=False):
        """A turned wooden game piece: round base, tapered coat, head. Hair makes the difference."""
        cx, cy = P(x, y, z)
        k = key if key is not None else x + y + z * .02
        g = lambda v: f"{v * s:.1f}"
        body = (f'<ellipse class="sh" cx="{g(1.6)}" cy="{g(.8)}" rx="{g(7.6)}" ry="{g(3.6)}"/>'
                f'<path class="{c}2 e" d="M{g(-5.6)},{g(-.6)}C{g(-5.8)},{g(-9)} {g(-5.4)},{g(-15)} {g(-3.6)},{g(-18.4)}Q0,{g(-20.6)} {g(3.6)},{g(-18.4)}C{g(5.4)},{g(-15)} {g(5.8)},{g(-9)} {g(5.6)},{g(-.6)}Q0,{g(3.4)} {g(-5.6)},{g(-.6)}Z"/>'
                f'<path class="{c}3" d="M{g(1.7)},{g(1.2)}C{g(2.6)},{g(-7)} {g(2.3)},{g(-14)} {g(1)},{g(-19)}Q{g(2.6)},{g(-19)} {g(3.4)},{g(-18.2)}C{g(5)},{g(-15)} {g(5.4)},{g(-9)} {g(5.2)},{g(-.7)}Q{g(3.8)},{g(.8)} {g(1.7)},{g(1.2)}Z"/>'
                f'<path class="hl" d="M{g(-3.3)},{g(-13.6)}Q{g(-4.4)},{g(-9)} {g(-2.2)},{g(-7.2)}L{g(1.6)},{g(-8.6)}"/>')
        head = f'<circle class="{skin} e" cx="0" cy="{g(-23.2)}" r="{g(4.1)}"/>'
        if hair == "short":
            head += f'<path class="hr e" d="M{g(-4.3)},{g(-23)}C{g(-5)},{g(-29)} {g(4.6)},{g(-30)} {g(4.3)},{g(-23.2)}C{g(2.8)},{g(-25.4)} {g(-1.4)},{g(-26)} {g(-2.5)},{g(-25)}C{g(-3.4)},{g(-24.6)} {g(-3.6)},{g(-23.8)} {g(-4.3)},{g(-23)}Z"/>'
        elif hair == "hijab":
            head = (f'<path class="{c}1 e" d="M{g(-5)},{g(-16.8)}C{g(-6.6)},{g(-24)} {g(-4)},{g(-29)} 0,{g(-29)}C{g(4)},{g(-29)} {g(6.4)},{g(-24)} {g(4.8)},{g(-16.6)}Q0,{g(-13.4)} {g(-5)},{g(-16.8)}Z"/>'
                    f'<ellipse class="{skin} e" cx="{g(-.7)}" cy="{g(-22.8)}" rx="{g(2.9)}" ry="{g(3.4)}"/>')
        elif hair == "long":
            head = (f'<path class="hr e" d="M{g(-4.9)},{g(-17)}C{g(-6)},{g(-25)} {g(-4)},{g(-29)} 0,{g(-29)}C{g(4.4)},{g(-29)} {g(6)},{g(-25)} {g(4.8)},{g(-16.6)}Z"/>'
                    f'<ellipse class="{skin} e" cx="{g(-.8)}" cy="{g(-22.6)}" rx="{g(3.3)}" ry="{g(3.7)}"/>'
                    f'<path class="hr" d="M{g(-4.1)},{g(-24)}Q{g(-1)},{g(-28)} {g(2.5)},{g(-24.6)}L{g(3)},{g(-28)}L{g(-3)},{g(-28)}Z"/>')
        elif hair in ("cap", "hat"):
            head += f'<path class="{c}3 e" d="M{g(-4.5)},{g(-24)}C{g(-4.8)},{g(-29.6)} {g(4.8)},{g(-29.6)} {g(4.5)},{g(-24)}Q0,{g(-22.4)} {g(-4.5)},{g(-24)}Z"/><path class="{c}2 e" d="M{g(-4.4)},{g(-24.2)}Q{g(-7.4)},{g(-23.2)} {g(-7.4)},{g(-22.2)}Q{g(-4)},{g(-22)} {g(-.8)},{g(-23.2)}Z"/>'
        elif hair == "pawn":                                   # the attacker: a plain piece without a face
            head = (f'<ellipse class="{c}2 e" cx="0" cy="{g(-19)}" rx="{g(4.6)}" ry="{g(2)}"/><circle class="{c}1 e" cx="0" cy="{g(-24)}" r="{g(4.9)}"/>'
                    f'<path class="{c}2" d="M{g(1.2)},{g(-19.6)}A{g(4.6)},{g(4.6)} 0 0 0 {g(3.6)},{g(-27)}Q{g(3)},{g(-22)} {g(1.2)},{g(-19.6)}Z"/>')
        elif hair.startswith("brim-"):                         # felt hat, colour after the dash
            f = hair[5:]
            head += (f'<path class="hr" d="M{g(-4.2)},{g(-23.4)}h{g(8.3)}v{g(-2)}h{g(-8.3)}z"/><ellipse class="{f}2 e" cx="0" cy="{g(-25.4)}" rx="{g(7.6)}" ry="{g(2.5)}"/>'
                     f'<path class="{f}1 e" d="M{g(-4.3)},{g(-25.7)}C{g(-4.4)},{g(-32.4)} {g(-1.6)},{g(-31.6)} 0,{g(-31)}C{g(1.8)},{g(-31.8)} {g(4.4)},{g(-32)} {g(4.3)},{g(-25.7)}Q0,{g(-24)} {g(-4.3)},{g(-25.7)}Z"/>')
        return self.add(k, f'<g transform="translate({cx:.1f} {cy:.1f})">{body}{head}</g>', [(cx - 8 * s, cy - 32 * s), (cx + 9 * s, cy + 5 * s)])

    def table(self, x, y, w, d, h=7.5, c="w", z=0):
        for a, b in ((x + .4, y + .4), (x + w - 1.2, y + .4), (x + .4, y + d - 1.2), (x + w - 1.2, y + d - 1.2)):
            self.box(a, b, z, .8, .8, h - 1, c, key=a + b + (1 if a + b > x + y + 2 else -2))
        return self.box(x, y, z + h - 1, w, d, 1, c, key=x + y + w / 2 + d / 2)

    def laptop(self, x, y, z, screen="s1", key=None, c="g", face="L"):
        """Open laptop. face 'L': screen faces down-left. 'R': screen faces down-right."""
        k = key if key is not None else x + y + 6
        if face == "L":
            self.box(x, y + 1, z, 7, 4.6, .5, c, key=k)
            self.quad("T", x + .8, y + 2.2, z + .5, 5.4, 1.9, "k2f", key=k + .01)
            self.box(x, y + .5, z + .5, 7, .5, 5, c, key=k - .02)
            self.quad("L", x + .6, y + 1, z + 1.2, 5.8, 3.8, screen + " s", key=k - .01)
        else:
            self.box(x + 1, y, z, 4.6, 7, .5, c, key=k)
            self.quad("T", x + 2.2, y + .8, z + .5, 1.9, 5.4, "k2f", key=k + .01)
            self.box(x + .5, y, z + .5, .5, 7, 5, c, key=k - .02)
            self.quad("R", x + 1, y + .6, z + 1.2, 5.8, 3.8, screen + " s", key=k - .01)
        return self

    def monitor(self, x, y, z, screen="s1", key=None, face="L", w=9, h=6):
        k = key if key is not None else x + y + 5
        if face == "L":
            self.box(x + w / 2 - 1.8, y - .4, z, 3.6, 2.6, .4, "g", key=k - .3)
            self.box(x + w / 2 - .5, y, z + .4, 1, .7, 2, "g", key=k - .2)
            self.box(x, y + .4, z + 1.8, w, .8, h, "g", key=k)
            self.quad("L", x + .5, y + 1.2, z + 2.4, w - 1, h - 1.2, screen + " s", key=k + .01)
        else:
            self.box(x - .4, y + w / 2 - 1.8, z, 2.6, 3.6, .4, "g", key=k - .3)
            self.box(x, y + w / 2 - .5, z + .4, .7, 1, 2, "g", key=k - .2)
            self.box(x + .4, y, z + 1.8, .8, w, h, "g", key=k)
            self.quad("R", x + 1.2, y + .5, z + 2.4, w - 1, h - 1.2, screen + " s", key=k + .01)
        return self

    def rows(self, face, x, y, z, w, n, gap, cls="t", key=None, widths=(1, .7, .85, .55, .9)):
        """Lines of 'text' on a screen or a sheet, from the top down."""
        for i in range(n):
            ww = w * widths[i % len(widths)]
            zz = z - i * gap
            p = [(x, y, zz), (x + ww, y, zz)] if face == "L" else [(x, y + w, zz), (x, y + w - ww, zz)] if face == "R" else [(x, y + i * gap, z), (x + ww, y + i * gap, z)]
            self.line(p, cls, key=(key or x + y) + .001 * i)
        return self

    def router(self, x, y, z, key=None, c="b", ant=3):
        k = key if key is not None else x + y + 4
        for i in range(ant):
            self.line([(x + 1 + i * (6 / max(ant - 1, 1)), y + .3, z + 1.6), (x + 1 + i * (6 / max(ant - 1, 1)), y + .3, z + 6.4)], "an", key=k - .1)
        self.box(x, y, z, 8, 4.6, 1.8, c, key=k)
        for i in range(4):
            self.quad("L", x + 1 + i * 1.6, y + 4.6, z + .6, 1, .7, "ink", key=k + .01)
        return self

    def switch(self, x, y, z, key=None, c="b", w=14, ports=8):
        k = key if key is not None else x + y + 6
        self.box(x, y, z, w, 6, 2, c, key=k)
        for i in range(ports):
            self.quad("L", x + 1 + i * (w - 2) / ports, y + 6, z + .6, (w - 2) / ports * .62, .8, "ink", key=k + .01)
        return self

    def ap(self, x, y, z, key=None, c="b", waves=True, wc="wv"):
        k = key if key is not None else x + y + z * .02
        self.cyl(x, y, z, 2.6, 1.1, c, key=k)
        self.disc(x, y, z + 1.1, .7, "g1l", key=k + .01)
        if waves:
            cx, cy = P(x, y, z + 2)
            s = "".join(f'<path class="{wc}" d="M{cx-r:.1f},{cy-r*.55:.1f}A{r*1.15:.1f},{r*1.15:.1f} 0 0 1 {cx+r:.1f},{cy-r*.55:.1f}"/>' for r in (4, 7.4, 10.8))
            self.add(k + .02, s, [(cx - 11, cy - 12), (cx + 11, cy)])
        return self

    def rack(self, x, y, z=0, h=22, c="g", units=5, key=None, light="ok"):
        k = key if key is not None else x + y + 8
        self.box(x, y, z, 8, 8, h, c, key=k)
        g = (h - 2) / units
        for i in range(units):
            zz = z + 1 + i * g
            self.quad("L", x + .8, y + 8, zz + .3, 6.4, g - .7, "b2 s", key=k + .01)
            self.quad("L", x + 1.4, y + 8, zz + g / 2 - .3, .8, .6, light, key=k + .02)
            self.line([(x + 3, y + 8, zz + g / 2), (x + 6.4, y + 8, zz + g / 2)], "t", key=k + .02)
        return self

    def db(self, x, y, z=0, r=5, c="y", key=None, n=3, h=3.6):
        k = key if key is not None else x + y
        for i in range(n):
            self.cyl(x, y, z + i * (h + .5), r, h, c, key=k + i * .01)
        return self

    def camera(self, x, y, z, key=None, c="g"):
        k = key if key is not None else x + y + z * .02
        self.box(x, y, z, 1, 1.6, 1.6, c, key=k)
        self.box(x + 1, y + .2, z - .8, 4, 1.8, 1.8, c, key=k + .01)
        return self.quad("R", x + 5, y + .5, z - .5, 1.2, 1.2, "ink", key=k + .02)

    def phone(self, x, y, z, screen="s1", key=None, h=.3):
        k = key if key is not None else x + y + 2 + z * .02
        self.box(x, y, z, 2.4, 4.4, h, "g", key=k)
        return self.quad("T", x + .3, y + .5, z + h, 1.8, 3.4, screen + " s", key=k + .01)

    def bigphone(self, x, y, z, screen="s1", key=None, w=11, h=21):
        k = key if key is not None else x + y + 6
        self.box(x, y, z, w, 1.4, h, "g", key=k)
        return self.quad("L", x + .8, y + 1.4, z + 1.6, w - 1.6, h - 3.2, screen + " s", key=k + .01)

    def sheet(self, x, y, z, w=5, d=7, key=None, n=4, c="paper", t="t"):
        k = key if key is not None else x + y + 3 + z * .02
        self.quad("T", x, y, z, w, d, c + " e", key=k)
        return self.rows("T", x + .8, y + 1.4, z, w - 1.6, n, (d - 2) / n, t, key=k + .01)

    def envelope(self, x, y, z, w=8, h=5.4, c="y", key=None, face="L"):
        k = key if key is not None else x + y + 4
        self.quad(face, x, y, z, w, h, c + "1 e", key=k)
        if face == "L":
            return self.line([(x, y, z + h), (x + w / 2, y, z + h * .42), (x + w, y, z + h)], "ln", key=k + .01)
        return self.line([(x, y, z + h), (x, y + w / 2, z + h * .42), (x, y + w, z + h)], "ln", key=k + .01)

    def lock(self, x, y, z, s=1.0, c="v", key=None, open_=False):
        k = key if key is not None else x + y + 3
        cx, cy = P(x + 3 * s, y + 1.6 * s, z + 5 * s)
        dx = 3.2 * s if open_ else 0
        self.add(k - .01, f'<path class="shk" d="M{cx-2.3*s+dx:.1f},{cy+1:.1f}v{-4*s:.1f}a{2.3*s:.1f},{2.6*s:.1f} 0 0 1 {4.6*s:.1f},0v{(1.4 if open_ else 4)*s:.1f}"/>', [(cx - 3 * s, cy - 8 * s), (cx + 6 * s, cy)])
        self.box(x, y, z, 6 * s, 3.2 * s, 5 * s, c, key=k)
        a, b = P(x + 3 * s, y + 3.2 * s, z + 2.9 * s)
        return self.add(k + .01, f'<circle class="ink" cx="{a:.1f}" cy="{b:.1f}" r="{.75*s:.1f}"/><path class="ln2" d="M{a:.1f},{b:.1f}v{1.7*s:.1f}"/>', [])

    def key_(self, x, y, z, s=1.0, c="y", key=None):
        """Key hanging on a wall that faces down-left (plane y)."""
        k = key if key is not None else x + y + 1
        a, b = P(x, y, z)
        return self.add(k, f'<g transform="translate({a:.1f} {b:.1f}) scale({s}) skewY(30)"><circle class="{c}1 e" r="2.2" cy="2.2"/><circle class="paper e" r=".8" cy="1.6"/><path class="{c}1 e" d="M-.7,4.2h1.4v6h-1.4v-1h-1.5v-1.3h1.5v-1h-1.5v-1.3h1.5z"/></g>', [(a - 3 * s, b), (a + 3 * s, b + 11 * s)])

    def shield(self, x, y, z, s=1.0, c="v", key=None):
        """Shield plate standing in a plane that faces down-left."""
        k = key if key is not None else x + y + 2
        out = [(-5, 10), (0, 11.6), (5, 10), (5, 5), (3.2, 1.8), (0, 0), (-3.2, 1.8), (-5, 5)]
        front = [(x + a * s, y + 1.2 * s, z + b * s) for a, b in out]
        back = [(x + a * s, y, z + b * s) for a, b in out]
        self.poly(back, c + "3 e", key=k - .02)
        for i in (1, 2, 3, 4):
            self.poly([back[i], back[i + 1], front[i + 1], front[i]], c + "3 s", key=k - .01)
        self.poly(front, c + "1 e", key=k)
        return self.line([(x - 2.4 * s, y + 1.2 * s, z + 5.8 * s), (x - .6 * s, y + 1.2 * s, z + 4 * s), (x + 2.6 * s, y + 1.2 * s, z + 7.8 * s)], "tick", key=k + .01)

    def room(self, w, d, h=0, c="f", grid=5, wall="n", door=None, z=0):
        """Floor slab with tile lines, and two low back walls when h > 0."""
        self.box(0, 0, z - 1.6, w, d, 1.6, c, key=-1000)
        for i in range(grid, int(w), grid):
            self.line([(i, .8, z), (i, d - .8, z)], "tile", key=-999)
        for i in range(grid, int(d), grid):
            self.line([(.8, i, z), (w - .8, i, z)], "tile", key=-999)
        if h:
            self.box(-1.2, -1.2, z - 1.6, w + 1.2, 1.2, h + 1.6, wall, key=-998)
            self.box(-1.2, 0, z - 1.6, 1.2, d, h + 1.6, wall, key=-997)
        return self

    def window(self, face, along, z, w, h, cls="sky", key=-990, mull=1):
        """Window on a back wall: face 'L' = wall at y=0, face 'R' = wall at x=0."""
        x, y = (along, 0) if face == "L" else (0, along)
        self.quad(face, x, y, z, w, h, cls + " e", key=key)
        for i in range(1, mull + 1):
            a = w * i / (mull + 1)
            p = [(x + a, y, z), (x + a, y, z + h)] if face == "L" else [(x, y + a, z), (x, y + a, z + h)]
            self.line(p, "ln", key=key + .1)
        return self

    def plant(self, x, y, z=0, s=1.0, key=None):
        k = key if key is not None else x + y + z * .02
        self.cyl(x, y, z, 1.7 * s, 3 * s, "w", key=k)
        cx, cy = P(x, y, z + 3 * s)
        leaf = lambda dx, dy, b: f'<path class="lf e" d="M{cx:.1f},{cy:.1f}Q{cx+dx*b:.1f},{cy+dy*.35:.1f} {cx+dx:.1f},{cy+dy:.1f}Q{cx+dx*.35:.1f},{cy+dy*.75:.1f} {cx:.1f},{cy:.1f}Z"/>'
        return self.add(k + .01, "".join(leaf(a * s, b * s, q) for a, b, q in ((-6, -7, 1.1), (6, -8, 1.1), (-3, -11, 1.5), (3.4, -12, 1.4), (.5, -13, 5))), [(cx - 6 * s, cy - 13 * s), (cx + 6 * s, cy)])

    def cable(self, pts, c="cb", key=None):
        return self.line(pts, c, key=key if key is not None else -900)

    def tag(self, n, x, y, z, text=""):
        """Numbered mark on the plate. The text sits beside the plate, not on it."""
        cx, cy = P(x, y, z)
        self.marks.append((n, cx, cy, text))
        self.pts += [(cx - 6, cy - 6), (cx + 6, cy + 6)]
        return self

    def label(self, x, y, z, text, cls="lab", anchor="middle", dy=0):
        cx, cy = P(x, y, z)
        w = len(text) * 2.9
        x0 = cx - (w / 2 if anchor == "middle" else 0 if anchor == "start" else w)
        return self.add(9000, f'<text class="{cls}" x="{cx:.1f}" y="{cy+dy:.1f}" text-anchor="{anchor}">{text}</text>', [(x0, cy - 5 + dy), (x0 + w, cy + 2 + dy)])

    # ---- output
    def group(self, gid, fn):
        """Draw parts inside a named group so an interactive can switch them on and off."""
        n0 = len(self.items)
        fn(self)
        new = sorted(self.items[n0:])
        self.items = self.items[:n0]
        k = sum(i[0] for i in new) / max(len(new), 1)
        self.n += 1
        self.items.append((k, self.n, f'<g data-g="{gid}">' + "".join(i[2] for i in new) + "</g>"))
        return self

    def svg(self, cls=""):
        xs, ys = [p[0] for p in self.pts], [p[1] for p in self.pts]
        x0, y0 = min(xs) - self.pad, min(ys) - self.pad
        w, h = max(xs) - min(xs) + 2 * self.pad, max(ys) - min(ys) + 2 * self.pad
        body = "".join(i[2] for i in sorted(self.items, key=lambda i: (i[0], i[1])))
        mk = "".join(f'<g class="mk" data-n="{n}" transform="translate({x:.1f} {y:.1f})"><circle r="4.6"/><text y="1.75">{n}</text></g>' for n, x, y, _ in self.marks)
        return f'<svg class="plate {cls}" viewBox="{x0:.0f} {y0:.0f} {w:.0f} {h:.0f}" role="img" aria-label="{self.title}">{body}{mk}</svg>'
