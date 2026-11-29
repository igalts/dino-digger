"""Art for מפלצת הראשים (game/dragon): ten monster worlds.

  hbg-N     the ground seen from above, 360x640, repeats top to bottom as it scrolls
  hworld-N  the world's banner (side view), 360x200, for the world list and the world screen
  htitle-bg the title background (360x780), and icons/icon.svg

Worlds: 1 lava caves, 2 haunted swamp, 3 dragon graveyard, 4 crystal abyss, 5 storm citadel,
        6 rock canyon, 7 blade forest, 8 volcano, 9 laser towers, 10 dark energy abyss.
Run:  py -I tools/make_monster_art.py
"""
import math
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "game", "dragon", "assets")
ICONS = os.path.join(HERE, "..", "game", "dragon", "icons")
INK = "#0A0614"
BW, BH = 360, 640


# ---------------------------------------------------------------- helpers
def svg(w, h, body, defs="", aspect=""):
    pa = f' preserveAspectRatio="{aspect}"' if aspect else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"{pa}>'
            f'<defs>{defs}</defs>{body}</svg>')


def grad(gid, stops, vertical=True):
    x2, y2 = ("0", "1") if vertical else ("1", "0")
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{gid}" x1="0" y1="0" x2="{x2}" y2="{y2}">{s}</linearGradient>'


def glow(gid, color):
    return (f'<radialGradient id="{gid}"><stop offset="0" stop-color="{color}" stop-opacity=".75"/>'
            f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>')


def poly(pts, fill, stroke=INK, sw=2, extra=""):
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + " Z"
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"{extra}/>'


def blob(cx, cy, r, n, rnd, jag=0.25):
    return [(cx + math.cos(i / n * math.tau) * r * (1 + rnd.uniform(-jag, jag)),
             cy + math.sin(i / n * math.tau) * r * (1 + rnd.uniform(-jag, jag))) for i in range(n)]


def scatter(seed, n, r_range, margin=0, avoid=None):
    rnd = random.Random(seed)
    pts, tries = [], 0
    while len(pts) < n and tries < 5000:
        tries += 1
        x, y, r = rnd.uniform(-10 + margin, 370 - margin), rnd.uniform(0, BH), rnd.uniform(*r_range)
        if avoid and avoid(x, y, r):
            continue
        if any(math.hypot(x - a, (y - b + BH / 2) % BH - BH / 2) < r + c + 6 for a, b, c in pts):
            continue
        pts.append((x, y, r))
    return pts


def wrapped(items):
    """Things on the ground; one that crosses the top or bottom edge also shows on the other side."""
    out = ""
    for y, r, draw in items:
        out += draw(0)
        if y + r > BH:
            out += draw(-BH)
        if y - r < 0:
            out += draw(BH)
    return out


def river(xs, layers):
    """A band that leaves the bottom where it came in at the top, so the picture repeats."""
    d = "M" + " L".join(f"{xs(y):.1f} {y}" for y in range(-20, BH + 21, 8))
    return "".join(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round"{e}/>' for c, w, e in layers)


def rv(amp1, amp2, mid=180, ph=1.0):
    return lambda y: mid + amp1 * math.sin(2 * math.pi * y / BH) + amp2 * math.sin(4 * math.pi * y / BH + ph)


# ---------------------------------------------------------------- 1. lava caves
def bg_lava():
    xs = rv(95, 30)
    items = []
    rnd = random.Random(11)
    for x, y, r in scatter(101, 18, (12, 30), avoid=lambda x, y, r: abs(x - xs(y)) < r + 34):
        pts = blob(x, y, r, 7, random.Random(int(x * 7 + y)), 0.3)
        def d(o, pts=pts, x=x, y=y, r=r):
            sh = [(px, py + o) for px, py in pts]
            hi = [(x + (px - x) * .55 - r * .15, y + o + (py - y) * .55 - r * .2) for px, py in pts]
            return poly(sh, "#2E2228") + poly(hi, "#43323A", stroke="none")
        items.append((y, r, d))
    for x, y, r in scatter(102, 7, (8, 13), avoid=lambda x, y, r: abs(x - xs(y)) < r + 40):
        def d(o, x=x, y=y, r=r):
            return (f'<circle cx="{x:.0f}" cy="{y + o:.0f}" r="{r * 2.2:.0f}" fill="url(#lg)"/>'
                    + poly([(x, y + o - r * 1.4), (x + r * .6, y + o), (x, y + o + r * .5), (x - r * .6, y + o)], "#FF4A3D", sw=1.5)
                    + poly([(x + r * .9, y + o - r * .6), (x + r * 1.3, y + o + r * .2), (x + r * .7, y + o + r * .3)], "#FF8A3D", sw=1.5))
        items.append((y, r * 2.2, d))
    cracks = "".join(f'<path d="M{x:.0f} {y:.0f} l{rnd.uniform(-14, 14):.0f} 9 l{rnd.uniform(-10, 10):.0f} 11 l{rnd.uniform(-12, 12):.0f} 8" '
                     f'fill="none" stroke="#FF6A2A" stroke-width="1.6" opacity=".7"/>'
                     for x, y, _ in scatter(103, 16, (4, 4)) if 20 < y < BH - 40)
    lava = river(xs, [("url(#lg)", 90, ' opacity=".55"'), ("#140A0C", 38, ""), ("#E8401C", 30, ""), ("#FF8A2A", 16, ""), ("#FFE07A", 5, "")])
    return svg(BW, BH, f'<rect width="{BW}" height="{BH}" fill="#1E1418"/>' + cracks + lava + wrapped(items), glow("lg", "#FF5A1A"))


# ---------------------------------------------------------------- 2. haunted swamp
def bg_swamp():
    items = []
    for x, y, r in scatter(201, 7, (30, 52), margin=10):
        pts = blob(x, y, r, 10, random.Random(int(x + y * 3)), 0.22)
        def d(o, pts=pts):
            sh = [(px, py + o) for px, py in pts]
            return poly(sh, "#0E2422", stroke="#3AF0A0", sw=1.4, extra=' stroke-opacity=".45"') + poly(sh, "none", stroke="#0A1614", sw=0)
        items.append((y, r * 1.25, d))
    for x, y, r in scatter(202, 9, (14, 22)):
        rnd = random.Random(int(x * y))
        def d(o, x=x, y=y, r=r, rnd=rnd):
            out = ""
            for k in range(5):
                a = k / 5 * math.tau + rnd.uniform(-.3, .3)
                ex, ey = x + math.cos(a) * r * 1.6, y + o + math.sin(a) * r * 1.6
                out += f'<path d="M{x:.0f} {y + o:.0f} Q{x + math.cos(a + .4) * r:.0f} {y + o + math.sin(a + .4) * r:.0f} {ex:.0f} {ey:.0f}" fill="none" stroke="#0A0806" stroke-width="5" stroke-linecap="round"/>'
                out += f'<path d="M{x:.0f} {y + o:.0f} Q{x + math.cos(a + .4) * r:.0f} {y + o + math.sin(a + .4) * r:.0f} {ex:.0f} {ey:.0f}" fill="none" stroke="#3A2E26" stroke-width="2.5" stroke-linecap="round"/>'
            return out + f'<circle cx="{x:.0f}" cy="{y + o:.0f}" r="{r * .35:.0f}" fill="#2A2018" stroke="#0A0806" stroke-width="2"/>'
        items.append((y, r * 1.7, d))
    for (x, y, r), c in zip(scatter(203, 14, (4, 7)), ["#4AF0FF", "#C77DFF", "#7CFF8A"] * 5):
        def d(o, x=x, y=y, r=r, c=c):
            return (f'<circle cx="{x:.0f}" cy="{y + o:.0f}" r="{r * 3:.0f}" fill="{c}" opacity=".14"/>'
                    f'<circle cx="{x:.0f}" cy="{y + o:.0f}" r="{r:.0f}" fill="{c}" stroke="#0A0614" stroke-width="1.5"/>'
                    f'<circle cx="{x - r * .3:.1f}" cy="{y + o - r * .3:.1f}" r="{r * .3:.1f}" fill="#FFFFFF" opacity=".7"/>')
        items.append((y, r * 3, d))
    rnd = random.Random(204)
    moss = "".join(f'<ellipse cx="{rnd.uniform(0, 360):.0f}" cy="{rnd.uniform(0, BH):.0f}" rx="{rnd.uniform(20, 50):.0f}" ry="{rnd.uniform(10, 22):.0f}" '
                   f'fill="#2C3E26" opacity=".6"/>' for _ in range(22))
    return svg(BW, BH, f'<rect width="{BW}" height="{BH}" fill="#1A2620"/>' + moss + wrapped(items))


# ---------------------------------------------------------------- 3. dragon graveyard
def ribcage(x, y, s, o, rot):
    out = f'<g transform="translate({x:.0f} {y + o:.0f}) rotate({rot:.0f}) scale({s:.2f})">'
    out += '<path d="M0 -70 L0 70" stroke="#0A0806" stroke-width="12" stroke-linecap="round"/><path d="M0 -70 L0 70" stroke="#D9CFB8" stroke-width="7" stroke-linecap="round"/>'
    for k in range(-3, 4):
        yy = k * 18
        for sd in (-1, 1):
            p = f"M0 {yy} Q{sd * 40} {yy - 6} {sd * 46} {yy + 22}"
            out += f'<path d="{p}" fill="none" stroke="#0A0806" stroke-width="8" stroke-linecap="round"/><path d="{p}" fill="none" stroke="#CFC3A6" stroke-width="4" stroke-linecap="round"/>'
    return out + "</g>"


def skull(x, y, s, o, rot):
    return (f'<g transform="translate({x:.0f} {y + o:.0f}) rotate({rot:.0f}) scale({s:.2f})" stroke="#0A0806" stroke-width="2.5" stroke-linejoin="round">'
            '<path d="M-16 -18 Q0 -30 16 -18 L20 6 L10 30 L-10 30 L-20 6 Z" fill="#D9CFB8"/>'
            '<path d="M-12 -14 L-26 -34 L-6 -20 Z M12 -14 L26 -34 L6 -20 Z" fill="#BFB294"/>'
            '<ellipse cx="-7" cy="-2" rx="5" ry="6" fill="#1A1210"/><ellipse cx="7" cy="-2" rx="5" ry="6" fill="#1A1210"/>'
            '<path d="M-6 22 L-4 28 M0 22 L0 29 M6 22 L4 28" fill="none" stroke-width="2"/></g>')


def bg_bones():
    items = []
    rnd = random.Random(301)
    for x, y, r in scatter(302, 3, (70, 80), margin=40):
        rot, s = rnd.uniform(-35, 35), rnd.uniform(.7, .9)
        items.append((y, r, lambda o, x=x, y=y, s=s, rot=rot: ribcage(x, y, s, o, rot)))
    for x, y, r in scatter(303, 5, (22, 28), avoid=lambda x, y, r: False):
        rot, s = rnd.uniform(-40, 40), rnd.uniform(.8, 1.1)
        items.append((y, 32, lambda o, x=x, y=y, s=s, rot=rot: skull(x, y, s, o, rot)))
    bones = ""
    for _ in range(26):
        x, y, a = rnd.uniform(0, 360), rnd.uniform(10, BH - 10), rnd.uniform(0, 180)
        bones += (f'<g transform="translate({x:.0f} {y:.0f}) rotate({a:.0f})"><path d="M-9 0 L9 0" stroke="#0A0806" stroke-width="6" stroke-linecap="round"/>'
                  f'<path d="M-9 0 L9 0" stroke="#BFB294" stroke-width="3" stroke-linecap="round"/></g>')
    dunes = "".join(f'<ellipse cx="{rnd.uniform(0, 360):.0f}" cy="{rnd.uniform(0, BH):.0f}" rx="{rnd.uniform(40, 90):.0f}" ry="{rnd.uniform(14, 30):.0f}" '
                    f'fill="#3A2E28" opacity=".7"/>' for _ in range(16))
    cracks = "".join(f'<path d="M{rnd.uniform(0, 360):.0f} {rnd.uniform(20, BH - 40):.0f} l12 10 l-6 12 l14 9" fill="none" stroke="#C0381E" stroke-width="1.6" opacity=".6"/>' for _ in range(10))
    return svg(BW, BH, f'<rect width="{BW}" height="{BH}" fill="#2E2420"/>' + dunes + cracks + bones + wrapped(items))


# ---------------------------------------------------------------- 4. crystal abyss
def bg_crystal():
    rnd = random.Random(401)
    specks = "".join(f'<circle cx="{rnd.uniform(0, 360):.0f}" cy="{rnd.uniform(2, BH - 2):.0f}" r="{rnd.uniform(.6, 1.8):.1f}" fill="#B8A8FF" opacity="{rnd.uniform(.3, .9):.2f}"/>' for _ in range(90))
    items = []
    for x, y, r in scatter(402, 7, (28, 46), margin=20):
        rr = random.Random(int(x * 13 + y))
        pts = blob(x, y, r, 9, rr, 0.25)
        cols = rr.choice([("#4AF0FF", "#C8FBFF"), ("#FF4FD8", "#FFC8F4"), ("#9B7BFF", "#E0D4FF")])
        def d(o, pts=pts, x=x, y=y, r=r, cols=cols, rr=random.Random(int(x + y))):
            out = f'<circle cx="{x:.0f}" cy="{y + o:.0f}" r="{r * 1.5:.0f}" fill="url(#cg)" opacity=".5"/>'
            out += poly([(px, py + o) for px, py in pts], "#241A44", sw=2.5)
            out += poly([(x + (px - x) * .7, y + o + (py - y) * .7 - 3) for px, py in pts], "#33275C", stroke="none")
            for k in range(4):
                cx, cy = x + rr.uniform(-r * .45, r * .45), y + o + rr.uniform(-r * .45, r * .45)
                h = rr.uniform(8, 16)
                out += poly([(cx - 4, cy + 3), (cx, cy - h), (cx + 4, cy + 3)], cols[0], sw=1.5)
                out += poly([(cx, cy - h), (cx + 1.5, cy + 2), (cx + 4, cy + 3)], cols[1], stroke="none")
            return out
        items.append((y, r * 1.5, d))
    return svg(BW, BH, f'<rect width="{BW}" height="{BH}" fill="#0C0A1C"/>' + specks + wrapped(items), glow("cg", "#7B5CFF"))


# ---------------------------------------------------------------- 5. storm citadel
def bg_storm():
    rnd = random.Random(501)
    clouds = "".join(f'<ellipse cx="{rnd.uniform(-20, 380):.0f}" cy="{rnd.uniform(0, BH):.0f}" rx="{rnd.uniform(50, 110):.0f}" ry="{rnd.uniform(24, 46):.0f}" '
                     f'fill="{rnd.choice(["#2A3248", "#232A3E", "#323B54"])}" opacity=".85"/>' for _ in range(30))
    items = []
    for x, y, r in scatter(502, 5, (30, 42), margin=30):
        def d(o, x=x, y=y, r=r):
            pts = [(x + math.cos(i / 6 * math.tau + .5) * r, y + o + math.sin(i / 6 * math.tau + .5) * r * .8) for i in range(6)]
            inner = [(x + (px - x) * .62, y + o + (py - y - o) * .62) for px, py in pts]
            out = poly(pts, "#3A3A4A", sw=2.5) + poly(inner, "#4A4A5E", stroke="#1A1A24", sw=1.5)
            out += f'<circle cx="{x:.0f}" cy="{y + o:.0f}" r="{r * .22:.0f}" fill="none" stroke="#5AC8FF" stroke-width="2" opacity=".8"/>'
            for i in range(6):
                a = i / 6 * math.tau
                out += f'<path d="M{x + math.cos(a) * r * .3:.0f} {y + o + math.sin(a) * r * .25:.0f} L{x + math.cos(a) * r * .5:.0f} {y + o + math.sin(a) * r * .42:.0f}" stroke="#5AC8FF" stroke-width="1.5" opacity=".6"/>'
            return out
        items.append((y, r, d))
    bolts = ""
    for _ in range(5):
        x, y = rnd.uniform(20, 340), rnd.uniform(30, BH - 120)
        pts = [(x, y)]
        for k in range(5):
            pts.append((pts[-1][0] + rnd.uniform(-16, 16), pts[-1][1] + rnd.uniform(14, 22)))
        d = "M" + " L".join(f"{a:.0f} {b:.0f}" for a, b in pts)
        bolts += f'<path d="{d}" fill="none" stroke="#FFE45C" stroke-width="5" opacity=".18"/><path d="{d}" fill="none" stroke="#FFF6B0" stroke-width="1.5" opacity=".7"/>'
    return svg(BW, BH, f'<rect width="{BW}" height="{BH}" fill="#161B2A"/>' + clouds + bolts + wrapped(items))


# ---------------------------------------------------------------- world banners (side view, 360x200)
VW_, VH_ = 360, 200


def banner(defs, body):
    return svg(VW_, VH_, body + '<rect width="360" height="200" fill="url(#bvig)"/>',
               defs + '<radialGradient id="bvig" cx=".5" cy=".45" r=".8"><stop offset=".55" stop-color="#000" stop-opacity="0"/>'
               '<stop offset="1" stop-color="#000" stop-opacity=".55"/></radialGradient>', "xMidYMid slice")


def ban_lava():
    rnd = random.Random(1)
    stal = "".join(poly([(x - w, 0), (x, h), (x + w, 0)], "#1E1418", sw=2) for x, w, h in
                   ((20, 18, 50), (70, 12, 34), (120, 22, 62), (190, 14, 40), (250, 20, 56), (310, 16, 44), (350, 12, 30)))
    falls = "".join(f'<rect x="{x}" y="20" width="{w}" height="150" fill="url(#lf)"/>' for x, w in ((90, 10), (276, 14)))
    ground = poly([(0, 200), (0, 150), (60, 140), (110, 158), (170, 136), (230, 150), (300, 132), (360, 146), (360, 200)], "#140C10", sw=2)
    lava = '<path d="M0 176 Q90 166 180 178 T360 172 L360 200 L0 200 Z" fill="#FF5A1A"/><path d="M0 182 Q90 174 180 184 T360 180" fill="none" stroke="#FFD27A" stroke-width="3"/>'
    rocks = "".join(poly(blob(x, 160, r, 6, rnd, .3), "#2E2228", sw=2) for x, r in ((40, 16), (210, 20), (330, 14)))
    embers = "".join(f'<circle cx="{rnd.uniform(0, 360):.0f}" cy="{rnd.uniform(40, 170):.0f}" r="{rnd.uniform(1, 2.4):.1f}" fill="#FFB020"/>' for _ in range(30))
    defs = grad("sky1", [(0, "#2A0A10"), (.7, "#7A1E14"), (1, "#C2481E")]) + grad("lf", [(0, "#FFD27A"), (1, "#FF5A1A")])
    return banner(defs, '<rect width="360" height="200" fill="url(#sky1)"/>' + falls + stal + ground + rocks + lava + embers)


def ban_swamp():
    rnd = random.Random(2)
    trees = ""
    for x, h, s in ((40, 120, 1), (300, 140, -1), (180, 90, 1), (110, 70, -1)):
        trees += (f'<g transform="translate({x} 170) scale({s} 1)" stroke="#05080A" stroke-width="2" fill="#0C1412">'
                  f'<path d="M-6 0 L-4 -{h} L-2 -{h * .7:.0f} L14 -{h * .9:.0f} L0 -{h * .55:.0f} L4 -{h * .2:.0f} L6 0 Z"/>'
                  f'<path d="M-4 -{h * .8:.0f} L-22 -{h * .95:.0f} L-6 -{h * .7:.0f} Z"/></g>')
    fog = "".join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="12" fill="#7CFFB0" opacity=".1"/>' for x, y, rx in ((80, 150, 120), (260, 160, 140), (180, 130, 100)))
    shrooms = "".join(f'<circle cx="{x}" cy="{y}" r="14" fill="{c}" opacity=".2"/><path d="M{x - 6} {y} Q{x} {y - 10} {x + 6} {y} Z" fill="{c}" stroke="#05080A" stroke-width="1.5"/>'
                      f'<rect x="{x - 1.5}" y="{y}" width="3" height="7" fill="#C8D8C0"/>' for x, y, c in ((60, 172, "#4AF0FF"), (150, 178, "#C77DFF"), (240, 175, "#7CFF8A"), (330, 180, "#4AF0FF")))
    ground = '<path d="M0 200 L0 170 Q90 160 180 172 T360 168 L360 200 Z" fill="#0E1A16"/>'
    water = '<path d="M60 186 Q140 180 220 188 T340 186" fill="none" stroke="#3AF0A0" stroke-width="1.5" opacity=".4"/>'
    moon = '<circle cx="270" cy="50" r="40" fill="#C8FFE0" opacity=".12"/><circle cx="270" cy="50" r="24" fill="#E0FFF0" opacity=".85"/>'
    eyes = "".join(f'<ellipse cx="{x}" cy="{y}" rx="2.2" ry="1.4" fill="#FFE45C"/><ellipse cx="{x + 7}" cy="{y}" rx="2.2" ry="1.4" fill="#FFE45C"/>' for x, y in ((30, 140), (205, 120)))
    return banner(grad("sky2", [(0, "#060E12"), (1, "#1E3A30")]), '<rect width="360" height="200" fill="url(#sky2)"/>' + moon + fog + trees + ground + water + shrooms + eyes)


def ban_bones():
    ribs = ""
    for k in range(6):
        x = 120 + k * 26
        p = f"M{x} 172 Q{x - 10} {90 - k * 4} {x + 30} {64 + k * 3}"
        ribs += f'<path d="{p}" fill="none" stroke="#0A0806" stroke-width="11" stroke-linecap="round"/><path d="{p}" fill="none" stroke="#D9CFB8" stroke-width="6" stroke-linecap="round"/>'
    spine = '<path d="M100 170 Q200 60 300 110" fill="none" stroke="#0A0806" stroke-width="13" stroke-linecap="round"/><path d="M100 170 Q200 60 300 110" fill="none" stroke="#E6DCC4" stroke-width="7" stroke-linecap="round" stroke-dasharray="10 4"/>'
    sk = ('<g transform="translate(60 150) rotate(-12)" stroke="#0A0806" stroke-width="2.5" stroke-linejoin="round">'
          '<path d="M-40 0 Q-36 -30 0 -32 Q40 -30 50 -6 L70 4 L46 14 L-30 16 Z" fill="#D9CFB8"/>'
          '<path d="M-20 -26 L-40 -58 L-6 -30 Z" fill="#BFB294"/><ellipse cx="6" cy="-12" rx="9" ry="7" fill="#1A1210"/>'
          '<circle cx="6" cy="-12" r="2.5" fill="#FF4A2A"/><path d="M30 12 L34 20 M40 10 L44 18 M50 8 L53 15" fill="none"/></g>')
    ground = '<path d="M0 200 L0 168 Q120 156 200 170 T360 162 L360 200 Z" fill="#2A1E18"/>'
    sun = '<circle cx="290" cy="56" r="52" fill="#FF5A2A" opacity=".18"/><circle cx="290" cy="56" r="30" fill="#FF8A4A" opacity=".85"/>'
    return banner(grad("sky3", [(0, "#1A0C0C"), (.6, "#5A1E14"), (1, "#8A3A1E")]), '<rect width="360" height="200" fill="url(#sky3)"/>' + sun + spine + ribs + ground + sk)


def ban_crystal():
    rnd = random.Random(4)
    specks = "".join(f'<circle cx="{rnd.uniform(0, 360):.0f}" cy="{rnd.uniform(0, 200):.0f}" r="{rnd.uniform(.5, 1.6):.1f}" fill="#C8B8FF"/>' for _ in range(60))
    isl = ""
    for x, y, w, cols in ((90, 120, 70, ("#4AF0FF", "#C8FBFF")), (260, 90, 90, ("#FF4FD8", "#FFC8F4")), (190, 160, 50, ("#9B7BFF", "#E0D4FF"))):
        isl += f'<ellipse cx="{x}" cy="{y - 10}" rx="{w * 1.1:.0f}" ry="{w * .6:.0f}" fill="{cols[0]}" opacity=".1"/>'
        isl += poly([(x - w / 2, y), (x + w / 2, y), (x + w * .2, y + w * .7), (x - w * .1, y + w * .9), (x - w * .3, y + w * .5)], "#241A44", sw=2.5)
        for k in range(4):
            cx, h = x - w * .35 + k * w * .23, rnd.uniform(14, 34)
            isl += poly([(cx - 6, y), (cx, y - h), (cx + 6, y)], cols[0], sw=1.8) + poly([(cx, y - h), (cx + 2, y), (cx + 6, y)], cols[1], stroke="none")
    return banner(grad("sky4", [(0, "#06040E"), (1, "#1E1440")]), '<rect width="360" height="200" fill="url(#sky4)"/>' + specks + isl)


def ban_storm():
    rnd = random.Random(5)
    clouds = "".join(f'<ellipse cx="{rnd.uniform(-20, 380):.0f}" cy="{rnd.uniform(0, 70):.0f}" rx="{rnd.uniform(50, 90):.0f}" ry="{rnd.uniform(16, 28):.0f}" fill="#2A3248"/>' for _ in range(12))
    rock = poly([(110, 150), (250, 150), (220, 182), (180, 196), (140, 180)], "#22222E", sw=2.5)
    tower = (poly([(150, 150), (150, 80), (160, 60), (170, 80), (170, 150)], "#2E2E3C", sw=2) + poly([(190, 150), (190, 70), (202, 40), (214, 70), (214, 150)], "#2E2E3C", sw=2) +
             poly([(140, 150), (140, 110), (230, 110), (230, 150)], "#383848", sw=2) +
             '<rect x="198" y="80" width="8" height="12" fill="#5AC8FF"/><rect x="156" y="96" width="7" height="10" fill="#5AC8FF"/><rect x="180" y="124" width="10" height="26" fill="#0A0A10"/>')
    bolt = '<path d="M300 0 L286 50 L300 54 L278 120" fill="none" stroke="#FFE45C" stroke-width="7" opacity=".25"/><path d="M300 0 L286 50 L300 54 L278 120" fill="none" stroke="#FFF6B0" stroke-width="2.2"/>'
    rain = "".join(f'<path d="M{x:.0f} {y:.0f} l-4 10" stroke="#8AA0C8" stroke-width="1" opacity=".5"/>' for x, y in ((rnd.uniform(0, 360), rnd.uniform(0, 200)) for _ in range(50)))
    small = poly([(30, 170), (80, 170), (60, 190)], "#22222E", sw=2) + poly([(290, 160), (340, 160), (318, 184)], "#22222E", sw=2)
    return banner(grad("sky5", [(0, "#080A14"), (1, "#2A3450")]), '<rect width="360" height="200" fill="url(#sky5)"/>' + clouds + bolt + rain + rock + tower + small)


# ---------------------------------------------------------------- 6. rock canyon
def bg_earth():
    rnd = random.Random(601)
    xs = rv(70, 26, ph=2.0)
    layers = "".join(f'<ellipse cx="{rnd.uniform(0, 360):.0f}" cy="{rnd.uniform(0, BH):.0f}" rx="{rnd.uniform(50, 110):.0f}" ry="{rnd.uniform(16, 34):.0f}" '
                     f'fill="{rnd.choice(["#4A3424", "#3E2C1E", "#54402C"])}" opacity=".8"/>' for _ in range(20))
    canyon = river(xs, [("#1A120C", 70, ""), ("#2A1E14", 52, ""), ("#3A2A1C", 24, ' stroke-dasharray="14 10"')])
    items = []
    for x, y, r in scatter(602, 14, (14, 30), avoid=lambda x, y, r: abs(x - xs(y)) < r + 40):
        pts = blob(x, y, r, 7, random.Random(int(x * 5 + y)), 0.28)
        def d(o, pts=pts, x=x, y=y, r=r):
            sh = [(px, py + o) for px, py in pts]
            hi = [(x + (px - x) * .6 - r * .12, y + o + (py - y) * .6 - r * .18) for px, py in pts]
            return (f'<ellipse cx="{x + r * .3:.0f}" cy="{y + o + r * .4:.0f}" rx="{r:.0f}" ry="{r * .7:.0f}" fill="#120C08" opacity=".5"/>'
                    + poly(sh, "#6A4A2E", sw=2) + poly(hi, "#8A6440", stroke="none"))
        items.append((y, r * 1.3, d))
    for x, y, r in scatter(603, 8, (5, 8), avoid=lambda x, y, r: abs(x - xs(y)) < r + 40):
        def d(o, x=x, y=y, r=r):
            return (f'<circle cx="{x:.0f}" cy="{y + o:.0f}" r="{r * 2.4:.0f}" fill="#FFB84A" opacity=".12"/>'
                    + poly([(x - r * .6, y + o + r * .4), (x, y + o - r * 1.3), (x + r * .6, y + o + r * .4)], "#FFB84A", sw=1.5))
        items.append((y, r * 2.4, d))
    cracks = "".join(f'<path d="M{rnd.uniform(0, 360):.0f} {rnd.uniform(20, BH - 40):.0f} l14 8 l-4 14 l12 10" fill="none" stroke="#1A120C" stroke-width="2" opacity=".7"/>' for _ in range(14))
    return svg(BW, BH, f'<rect width="{BW}" height="{BH}" fill="#463020"/>' + layers + cracks + canyon + wrapped(items))


# ---------------------------------------------------------------- 7. blade forest
def bg_leaf():
    # a forest seen from above: round bushy tree crowns, broad fallen leaves, mushrooms and flowers
    rnd = random.Random(701)
    floor = "".join(f'<ellipse cx="{rnd.uniform(0, 360):.0f}" cy="{rnd.uniform(0, BH):.0f}" rx="{rnd.uniform(20, 50):.0f}" ry="{rnd.uniform(10, 22):.0f}" '
                    f'fill="#1E3412" opacity=".7"/>' for _ in range(24))
    items = []
    for x, y, r in scatter(702, 9, (34, 54), margin=10):
        cols = random.Random(int(x * 3 + y)).choice([("#24501A", "#3A7A26", "#5A9E34"), ("#1E4A14", "#2E6A1E", "#4A8A2E"), ("#2A5A1C", "#467E2A", "#6AA63A")])
        def d(o, x=x, y=y, r=r, cols=cols, rr=random.Random(int(x + y * 7))):
            out = f'<circle cx="{x + r * .25:.0f}" cy="{y + o + r * .3:.0f}" r="{r:.0f}" fill="#060C04" opacity=".55"/>'
            # the crown: a ring of round puffs around a big middle one
            puffs = [(x + math.cos(k / 6 * math.tau + .4) * r * .55, y + o + math.sin(k / 6 * math.tau + .4) * r * .55, r * rr.uniform(.48, .58)) for k in range(6)]
            for px, py, pr in puffs:
                out += f'<circle cx="{px:.0f}" cy="{py:.0f}" r="{pr:.0f}" fill="{cols[0]}" stroke="#060C04" stroke-width="2.5"/>'
            for px, py, pr in puffs:
                out += f'<circle cx="{px:.0f}" cy="{py:.0f}" r="{pr - 2:.0f}" fill="{cols[0]}"/>'
            out += f'<circle cx="{x:.0f}" cy="{y + o:.0f}" r="{r * .6:.0f}" fill="{cols[1]}"/>'
            for px, py, pr in puffs[:3]:
                out += f'<circle cx="{px - pr * .25:.0f}" cy="{py - pr * .3:.0f}" r="{pr * .45:.0f}" fill="{cols[2]}" opacity=".7"/>'
            return out + f'<circle cx="{x - r * .18:.0f}" cy="{y + o - r * .2:.0f}" r="{r * .28:.0f}" fill="{cols[2]}" opacity=".8"/>'
        items.append((y, r * 1.3, d))
    # broad fallen leaves: one oval each, with a middle vein and side veins
    for x, y, r in scatter(704, 10, (9, 14), margin=6):
        rr = random.Random(int(x * 5 + y))
        rot, col = rr.uniform(0, 360), rr.choice(["#6AA63A", "#8AB83A", "#C8A23A", "#D07A2A"])
        def d(o, x=x, y=y, r=r, rot=rot, col=col):
            yy = y + o
            veins = "".join(f'M{x:.0f} {yy - r * k:.0f} l{r * .45:.0f} {-r * .3:.0f} M{x:.0f} {yy - r * k:.0f} l{-r * .45:.0f} {-r * .3:.0f} ' for k in (-.4, 0, .4))
            return (f'<g transform="rotate({rot:.0f} {x:.0f} {yy:.0f})">'
                    f'<path d="M{x:.0f} {yy + r * 1.2:.0f} C{x + r * .95:.0f} {yy + r * .5:.0f} {x + r * .8:.0f} {yy - r * .9:.0f} {x:.0f} {yy - r * 1.2:.0f} '
                    f'C{x - r * .8:.0f} {yy - r * .9:.0f} {x - r * .95:.0f} {yy + r * .5:.0f} {x:.0f} {yy + r * 1.2:.0f} Z" fill="{col}" stroke="#0A1606" stroke-width="1.5"/>'
                    f'<path d="M{x:.0f} {yy + r * 1.5:.0f} L{x:.0f} {yy - r * .9:.0f} {veins}" fill="none" stroke="#2A3A10" stroke-width="1.2" opacity=".8"/></g>')
        items.append((y, r * 1.6, d))
    # mushrooms
    for x, y, r in scatter(705, 7, (6, 9), margin=6):
        def d(o, x=x, y=y, r=r):
            yy = y + o
            return (f'<ellipse cx="{x + 3:.0f}" cy="{yy + 3:.0f}" rx="{r * 1.1:.0f}" ry="{r:.0f}" fill="#060C04" opacity=".5"/>'
                    f'<circle cx="{x:.0f}" cy="{yy:.0f}" r="{r:.0f}" fill="#D8503A" stroke="#1A0A06" stroke-width="1.8"/>'
                    f'<circle cx="{x - r * .4:.0f}" cy="{yy - r * .3:.0f}" r="{r * .22:.0f}" fill="#FFF1E0"/>'
                    f'<circle cx="{x + r * .35:.0f}" cy="{yy + r * .2:.0f}" r="{r * .18:.0f}" fill="#FFF1E0"/>'
                    f'<circle cx="{x + r * .1:.0f}" cy="{yy - r * .55:.0f}" r="{r * .14:.0f}" fill="#FFF1E0"/>')
        items.append((y, r * 1.4, d))
    # little flowers and fireflies
    for x, y, r in scatter(703, 16, (3, 5)):
        col = random.Random(int(x + y)).choice(["#FFE95C", "#FF9AC8", "#FFFFFF"])
        def d(o, x=x, y=y, r=r, col=col):
            yy = y + o
            petals = "".join(f'<circle cx="{x + math.cos(k / 5 * math.tau) * r:.1f}" cy="{yy + math.sin(k / 5 * math.tau) * r:.1f}" r="{r * .7:.1f}" fill="{col}"/>' for k in range(5))
            return (f'<circle cx="{x:.0f}" cy="{yy:.0f}" r="{r * 3:.0f}" fill="#E8FF9A" opacity=".08"/>' + petals
                    + f'<circle cx="{x:.0f}" cy="{yy:.0f}" r="{r * .55:.1f}" fill="#E8A020"/>')
        items.append((y, r * 3, d))
    return svg(BW, BH, f'<rect width="{BW}" height="{BH}" fill="#14240E"/>' + floor + wrapped(items))


# ---------------------------------------------------------------- 8. volcano
def bg_magma():
    rnd = random.Random(801)
    hexes = ""
    for row in range(0, 22):
        for col in range(0, 9):
            x = col * 44 + (22 if row % 2 else 0) - 10
            y = row * 32
            if y > BH + 10:
                continue
            pts = [(x + math.cos(i / 6 * math.tau + .52) * 25, y + math.sin(i / 6 * math.tau + .52) * 25) for i in range(6)]
            shade = random.Random((row % 20) * 31 + col).choice(["#221C20", "#2A2228", "#1C171A", "#262024"])
            hexes += poly(pts, shade, stroke="#0C080A", sw=2)
    # rows are 32px apart, so row 20 sits exactly one picture lower than row 0 and the tile repeats seamlessly
    pools = []
    for x, y, r in scatter(802, 6, (16, 26), margin=20):
        pts = blob(x, y, r, 9, random.Random(int(x + y)), 0.2)
        def d(o, pts=pts, x=x, y=y, r=r):
            sh = [(px, py + o) for px, py in pts]
            inner = [(x + (px - x) * .6, y + o + (py - y) * .6) for px, py in pts]
            return (f'<circle cx="{x:.0f}" cy="{y + o:.0f}" r="{r * 2:.0f}" fill="url(#mg)"/>'
                    + poly(sh, "#FF5A1A", sw=2.5) + poly(inner, "#FFB03A", stroke="none")
                    + f'<circle cx="{x - r * .2:.0f}" cy="{y + o - r * .15:.0f}" r="{r * .18:.0f}" fill="#FFF0A0"/>')
        pools.append((y, r * 2, d))
    veins = "".join(f'<path d="M{rnd.uniform(0, 360):.0f} {rnd.uniform(20, BH - 40):.0f} l{rnd.uniform(-20, 20):.0f} 12 l{rnd.uniform(-14, 14):.0f} 14 l{rnd.uniform(-18, 18):.0f} 10" '
                    f'fill="none" stroke="#FF6A1A" stroke-width="2" opacity=".75"/>' for _ in range(18))
    return svg(BW, BH, f'<rect width="{BW}" height="{BH}" fill="#1C171A"/>' + hexes + veins + wrapped(pools), glow("mg", "#FF5A1A"))


# ---------------------------------------------------------------- 9. laser towers
def bg_laser():
    rnd = random.Random(901)
    plates = ""
    for row in range(0, 8):
        for col in range(0, 4):
            x, y = col * 92 - 4, row * 80
            plates += f'<rect x="{x + 3}" y="{y + 3}" width="86" height="74" rx="6" fill="{rnd.choice(["#1A1C26", "#1E2030", "#181A24"])}" stroke="#0A0B12" stroke-width="2"/>'
            for cx, cy in ((x + 10, y + 10), (x + 82, y + 10), (x + 10, y + 70), (x + 82, y + 70)):
                plates += f'<circle cx="{cx}" cy="{cy}" r="2" fill="#3A3E52"/>'
    lines = ""
    for _ in range(9):
        x = rnd.choice([42, 134, 226, 318]) + rnd.choice([-24, 0, 24])
        y0 = rnd.uniform(0, BH - 200)
        x2 = x + rnd.choice([-46, 46])
        d = f"M{x} {y0:.0f} L{x} {y0 + 70:.0f} L{x2} {y0 + 116:.0f} L{x2} {y0 + 190:.0f}"
        lines += f'<path d="{d}" fill="none" stroke="#FF2E6A" stroke-width="6" opacity=".18"/><path d="{d}" fill="none" stroke="#FF5A8A" stroke-width="1.8" opacity=".85"/>'
        lines += f'<circle cx="{x2}" cy="{y0 + 190:.0f}" r="3.5" fill="#FFC0D0"/>'
    items = []
    for x, y, r in scatter(902, 5, (24, 30), margin=40):
        def d(o, x=x, y=y, r=r):
            pts = [(x + math.cos(i / 8 * math.tau + .39) * r, y + o + math.sin(i / 8 * math.tau + .39) * r) for i in range(8)]
            return (f'<circle cx="{x + 6:.0f}" cy="{y + o + 8:.0f}" r="{r:.0f}" fill="#05060A" opacity=".6"/>' + poly(pts, "#3A3E52", sw=2.5)
                    + f'<circle cx="{x:.0f}" cy="{y + o:.0f}" r="{r * .55:.0f}" fill="#22252F" stroke="#0A0B12" stroke-width="2"/>'
                    + f'<circle cx="{x:.0f}" cy="{y + o:.0f}" r="{r * .9:.0f}" fill="#FF2E6A" opacity=".12"/>'
                    + f'<circle cx="{x:.0f}" cy="{y + o:.0f}" r="{r * .22:.0f}" fill="#FF5A8A"/>')
        items.append((y, r * 1.2, d))
    return svg(BW, BH, f'<rect width="{BW}" height="{BH}" fill="#101118"/>' + plates + lines + wrapped(items))


# ---------------------------------------------------------------- 10. dark energy abyss
def bg_void():
    rnd = random.Random(1001)
    specks = "".join(f'<circle cx="{rnd.uniform(0, 360):.0f}" cy="{rnd.uniform(2, BH - 2):.0f}" r="{rnd.uniform(.5, 1.6):.1f}" fill="#E8A8FF" opacity="{rnd.uniform(.2, .8):.2f}"/>' for _ in range(80))
    xs = rv(80, 30, ph=.4)
    rift = river(xs, [("url(#vg)", 80, ' opacity=".5"'), ("#05010A", 26, ""), ("#8A2AE0", 6, ' opacity=".8"'), ("#F0C8FF", 1.5, "")])
    items = []
    for x, y, r in scatter(1002, 9, (16, 34), avoid=lambda x, y, r: abs(x - xs(y)) < r + 30):
        rr = random.Random(int(x * 11 + y))
        pts = blob(x, y, r, 6, rr, 0.3)
        def d(o, pts=pts, x=x, y=y, r=r):
            sh = [(px, py + o) for px, py in pts]
            return (f'<circle cx="{x:.0f}" cy="{y + o:.0f}" r="{r * 1.6:.0f}" fill="url(#vg)" opacity=".35"/>'
                    + poly(sh, "#1A0A2A", stroke="#C040FF", sw=1.6) + poly([(x + (px - x) * .5, y + o + (py - y) * .5) for px, py in pts], "#2A0E44", stroke="none"))
        items.append((y, r * 1.6, d))
    return svg(BW, BH, f'<rect width="{BW}" height="{BH}" fill="#07040E"/>' + specks + rift + wrapped(items), glow("vg", "#A040FF"))


# ---------------------------------------------------------------- banners 6-10
def ban_earth():
    rnd = random.Random(6)
    cliffs = (poly([(0, 200), (0, 40), (40, 30), (70, 60), (96, 54), (110, 200)], "#6A4A2E", sw=2.5)
              + poly([(250, 200), (262, 70), (290, 50), (320, 64), (360, 40), (360, 200)], "#5A3E26", sw=2.5))
    strata = "".join(f'<path d="M{a} {y} L{b} {y + 4}" stroke="#3A2614" stroke-width="2"/>' for a, b, y in ((0, 100, 80), (0, 104, 120), (0, 108, 160), (262, 360, 100), (258, 360, 140), (256, 360, 176)))
    arch = '<path d="M110 200 L110 120 Q180 50 250 120 L250 200 L226 200 L226 128 Q180 84 134 128 L134 200 Z" fill="#4A3220" stroke="#0A0614" stroke-width="2.5"/>'
    boulders = "".join(poly(blob(x, y, r, 7, rnd, .25), "#8A6440", sw=2) for x, y, r in ((160, 182, 18), (200, 188, 12), (40, 190, 14), (320, 186, 16)))
    floaters = "".join(poly(blob(x, y, r, 6, rnd, .3), "#7A5634", sw=2) for x, y, r in ((150, 40, 10), (210, 60, 8), (290, 26, 7)))
    sun = '<circle cx="180" cy="40" r="40" fill="#FFB84A" opacity=".15"/><circle cx="180" cy="40" r="22" fill="#FFD08A" opacity=".8"/>'
    return banner(grad("sky6", [(0, "#2A1A10"), (.6, "#6A3A1E"), (1, "#A8642E")]), '<rect width="360" height="200" fill="url(#sky6)"/>' + sun + floaters + cliffs + strata + arch + boulders)


def ban_leaf():
    rnd = random.Random(7)
    trunks = ""
    for x, w in ((30, 22), (120, 16), (230, 24), (320, 18)):
        trunks += f'<rect x="{x - w / 2}" y="20" width="{w}" height="180" fill="#2A1E12" stroke="#0A0614" stroke-width="2"/>'
    crowns = ""
    # round, bushy crowns made of overlapping puffs
    for x, y, r in ((30, 30, 60), (120, 10, 50), (230, 30, 64), (320, 14, 54), (180, -10, 60)):
        for k in range(8):
            a = k / 8 * math.tau
            px, py = x + math.cos(a) * r * .6, y + math.sin(a) * r * .4
            crowns += f'<circle cx="{px:.0f}" cy="{py:.0f}" r="{r * .45:.0f}" fill="{rnd.choice(["#3A7A26", "#2E6A1E", "#4A8A2E"])}" stroke="#0A1606" stroke-width="1.5"/>'
        crowns += f'<ellipse cx="{x}" cy="{y}" rx="{r * .75:.0f}" ry="{r * .5:.0f}" fill="#3A7A26"/>'
        crowns += f'<ellipse cx="{x - r * .2:.0f}" cy="{y - r * .15:.0f}" rx="{r * .35:.0f}" ry="{r * .22:.0f}" fill="#5A9E34" opacity=".8"/>'
        for k in range(3):
            fx, fy = x + rnd.uniform(-r * .6, r * .6), y + rnd.uniform(-r * .2, r * .35)
            crowns += f'<circle cx="{fx:.0f}" cy="{fy:.0f}" r="3.5" fill="{rnd.choice(["#FFE95C", "#FF9AC8"])}" stroke="#0A1606" stroke-width="1"/>'
    falling = "".join(f'<path d="M{x:.0f} {y:.0f} q4 6 0 12 q-4 -6 0 -12 Z" fill="#C8F06A" transform="rotate({rnd.uniform(0, 180):.0f} {x:.0f} {y + 6:.0f})"/>'
                      for x, y in ((rnd.uniform(0, 360), rnd.uniform(60, 180)) for _ in range(18)))
    ground = '<path d="M0 200 L0 180 Q90 170 180 182 T360 176 L360 200 Z" fill="#14240E"/>'
    rays = '<path d="M150 0 L110 200 L170 200 Z M260 0 L240 200 L280 200 Z" fill="#E8FF9A" opacity=".08"/>'
    return banner(grad("sky7", [(0, "#0A1A08"), (1, "#20401A")]), '<rect width="360" height="200" fill="url(#sky7)"/>' + rays + trunks + crowns + falling + ground)


def ban_magma():
    rnd = random.Random(8)
    volcano = poly([(40, 200), (140, 70), (220, 70), (330, 200)], "#2A2226", sw=2.5)
    lava = ('<path d="M150 72 Q160 120 140 200 L170 200 Q176 130 170 72 Z" fill="#FF6A1A"/>'
            '<path d="M196 72 Q210 130 240 200 L262 200 Q226 120 212 72 Z" fill="#FF8A2A"/>'
            '<ellipse cx="180" cy="70" rx="42" ry="9" fill="#FFD23F" stroke="#0A0614" stroke-width="2"/>')
    plume = "".join(f'<circle cx="{180 + rnd.uniform(-30, 30):.0f}" cy="{rnd.uniform(-10, 50):.0f}" r="{rnd.uniform(14, 28):.0f}" fill="#3A3036" opacity=".85"/>' for _ in range(10))
    bombs = "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="#FFB03A"/><circle cx="{x:.0f}" cy="{y:.0f}" r="{r * 2.5:.1f}" fill="#FF6A1A" opacity=".25"/>'
                    for x, y, r in ((rnd.uniform(90, 270), rnd.uniform(10, 60), rnd.uniform(2, 4)) for _ in range(12)))
    ground = '<path d="M0 200 L0 184 Q90 176 180 188 T360 180 L360 200 Z" fill="#FF5A1A"/>'
    return banner(grad("sky8", [(0, "#1A0808"), (.6, "#4A1410"), (1, "#8A2A10")]), '<rect width="360" height="200" fill="url(#sky8)"/>' + plume + bombs + volcano + lava + ground)


def ban_laser():
    towers = ""
    for x, w, h in ((40, 34, 130), (120, 28, 160), (230, 40, 150), (310, 30, 120)):
        towers += poly([(x - w / 2, 200), (x - w / 2, 200 - h), (x, 200 - h - 20), (x + w / 2, 200 - h), (x + w / 2, 200)], "#2A2E3E", sw=2.5)
        towers += f'<rect x="{x - 4}" y="{200 - h + 10}" width="8" height="{h - 30}" fill="#1A1C26"/>'
        towers += f'<circle cx="{x}" cy="{200 - h - 8}" r="5" fill="#FF5A8A" stroke="#0A0614" stroke-width="2"/>'
    beams = ""
    for (x1, y1), (x2, y2) in (((40, 62), (230, 42)), ((120, 22), (310, 72)), ((230, 42), (360, 10))):
        beams += f'<path d="M{x1} {y1} L{x2} {y2}" stroke="#FF2E6A" stroke-width="7" opacity=".25"/><path d="M{x1} {y1} L{x2} {y2}" stroke="#FFC0D0" stroke-width="2"/>'
    grid = "".join(f'<path d="M0 {y} L360 {y}" stroke="#FF2E6A" stroke-width="1" opacity=".12"/>' for y in range(150, 200, 10))
    return banner(grad("sky9", [(0, "#08080E"), (1, "#22101C")]), '<rect width="360" height="200" fill="url(#sky9)"/>' + grid + towers + beams)


def ban_void():
    rnd = random.Random(10)
    specks = "".join(f'<circle cx="{rnd.uniform(0, 360):.0f}" cy="{rnd.uniform(0, 200):.0f}" r="{rnd.uniform(.5, 1.6):.1f}" fill="#E8A8FF"/>' for _ in range(60))
    portal = ('<ellipse cx="180" cy="96" rx="96" ry="70" fill="url(#vgl)"/>'
              '<ellipse cx="180" cy="96" rx="56" ry="44" fill="#05010A" stroke="#C040FF" stroke-width="4"/>'
              '<ellipse cx="180" cy="96" rx="40" ry="30" fill="none" stroke="#E8A8FF" stroke-width="1.5" stroke-dasharray="6 6"/>')
    shards = "".join(poly([(x - w, y + h * .3), (x, y - h), (x + w, y + h * .3), (x, y + h * .6)], "#2A0A44", stroke="#C040FF", sw=1.5)
                     for x, y, w, h in ((60, 60, 8, 22), (300, 50, 10, 26), (90, 150, 6, 16), (280, 150, 7, 18), (180, 20, 5, 12)))
    ground = '<path d="M0 200 L0 182 Q90 172 180 184 T360 178 L360 200 Z" fill="#0E061A"/>'
    return banner(grad("sky10", [(0, "#05020A"), (1, "#1E0A30")]) + glow("vgl", "#A040FF"), '<rect width="360" height="200" fill="url(#sky10)"/>' + specks + portal + shards + ground)


# ---------------------------------------------------------------- title background and icon
def title_bg():
    rnd = random.Random(9)
    specks = "".join(f'<circle cx="{rnd.uniform(0, 360):.0f}" cy="{rnd.uniform(0, 420):.0f}" r="{rnd.uniform(.5, 1.6):.1f}" fill="#E8DCFF" opacity="{rnd.uniform(.3, .9):.2f}"/>' for _ in range(70))
    peaks = (poly([(-10, 780), (-10, 560), (40, 520), (70, 470), (110, 540), (150, 500), (190, 560), (230, 480), (262, 430), (300, 520), (370, 470), (370, 780)], "#140E22", sw=2) +
             poly([(-10, 780), (-10, 640), (60, 600), (120, 650), (200, 610), (280, 660), (370, 620), (370, 780)], "#0C0816", sw=2))
    citadel = (poly([(240, 480), (240, 400), (252, 370), (264, 400), (264, 480)], "#1A1428", sw=2) + poly([(272, 480), (272, 420), (282, 396), (292, 420), (292, 480)], "#1A1428", sw=2) +
               '<rect x="248" y="410" width="7" height="9" fill="#FF8A3D"/><rect x="279" y="432" width="6" height="8" fill="#FF8A3D"/>')
    bolt = '<path d="M90 0 L70 90 L92 96 L60 220" fill="none" stroke="#B8A8FF" stroke-width="10" opacity=".18"/><path d="M90 0 L70 90 L92 96 L60 220" fill="none" stroke="#E8E0FF" stroke-width="2.5" opacity=".85"/>'
    glow_ = '<ellipse cx="180" cy="760" rx="260" ry="140" fill="#FF5A1A" opacity=".18"/>'
    defs = grad("tsky", [(0, "#05040C"), (.55, "#1E1240"), (.85, "#4A1A2A"), (1, "#7A2A1A")])
    return svg(360, 780, '<rect width="360" height="780" fill="url(#tsky)"/>' + specks + bolt + glow_ + peaks + citadel, defs, "xMidYMax slice")


def icon():
    heads = ""
    for (x, y, nc) in ((150, 190, "#E8452C"), (256, 140, "#7FD4FF"), (362, 190, "#5BC23A")):
        heads += (f'<path d="M256 360 Q{(256 + x) / 2:.0f} 280 {x} {y}" fill="none" stroke="{INK}" stroke-width="40"/>'
                  f'<path d="M256 360 Q{(256 + x) / 2:.0f} 280 {x} {y}" fill="none" stroke="#3B2F5C" stroke-width="24"/>')
    faces = ""
    for (x, y, c, g) in ((150, 190, "#E8452C", "#FFB020"), (256, 140, "#7FD4FF", "#E6FBFF"), (362, 190, "#5BC23A", "#B6FF6A")):
        faces += (f'<path d="M{x} {y - 62} Q{x + 34} {y - 30} {x + 34} {y + 6} Q{x + 30} {y + 36} {x} {y + 40} Q{x - 30} {y + 36} {x - 34} {y + 6} Q{x - 34} {y - 30} {x} {y - 62} Z" fill="{c}"/>'
                  f'<ellipse cx="{x - 15}" cy="{y - 4}" rx="9" ry="5" fill="{g}" transform="rotate(-25 {x - 15} {y - 4})" stroke="none"/>'
                  f'<ellipse cx="{x + 15}" cy="{y - 4}" rx="9" ry="5" fill="{g}" transform="rotate(25 {x + 15} {y - 4})" stroke="none"/>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512">'
            '<defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1E1240"/><stop offset="1" stop-color="#4A1A2A"/></linearGradient></defs>'
            '<rect width="512" height="512" rx="110" fill="url(#bg)"/><circle cx="256" cy="420" r="150" fill="#FF5A1A" opacity=".25"/>'
            f'<g stroke="{INK}" stroke-width="10" stroke-linejoin="round" stroke-linecap="round">{heads}'
            '<path d="M170 470 Q160 360 256 340 Q352 360 342 470 Z" fill="#3B2F5C"/>'
            '<circle cx="256" cy="410" r="22" fill="#B79BFF" stroke="none" opacity=".9"/>'
            f'{faces}</g>'
            '<rect x="10" y="10" width="492" height="492" rx="104" fill="none" stroke="#F2B84B" stroke-width="8" opacity=".7"/></svg>')


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(ICONS, exist_ok=True)
    for name in os.listdir(OUT):
        if name.startswith("hmap-"):
            os.remove(os.path.join(OUT, name))
    for i, fn in enumerate((bg_lava, bg_swamp, bg_bones, bg_crystal, bg_storm, bg_earth, bg_leaf, bg_magma, bg_laser, bg_void), 1):
        with open(os.path.join(OUT, f"hbg-{i}.svg"), "w", encoding="utf8") as f:
            f.write(fn())
    for i, fn in enumerate((ban_lava, ban_swamp, ban_bones, ban_crystal, ban_storm, ban_earth, ban_leaf, ban_magma, ban_laser, ban_void), 1):
        with open(os.path.join(OUT, f"hworld-{i}.svg"), "w", encoding="utf8") as f:
            f.write(fn())
    with open(os.path.join(OUT, "htitle-bg.svg"), "w", encoding="utf8") as f:
        f.write(title_bg())
    with open(os.path.join(ICONS, "icon.svg"), "w", encoding="utf8") as f:
        f.write(icon())
    print("wrote hbg-1..10, hworld-1..10, htitle-bg, icon.svg")


if __name__ == "__main__":
    main()
