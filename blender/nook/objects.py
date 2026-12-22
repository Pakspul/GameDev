"""The objects of Nook & Cranny's canal corner, one function each (docs/HIDDEN-OBJECTS.md, "The kit").
Built from the parts in kit.py; `python objects.py` isn't a thing, art.py renders them."""
import math
import random

from kit import ball, box, cyl, group, lump, mat, prism, quad, ring, rod, text, tube

WOOD, WOOD2, DARKWOOD = '#c98a4b', '#e0a964', '#8a5530'
IRON, STEEL, WHITE, CREAM = '#3f4c66', '#a9b8cc', '#fbf6ea', '#f6e3bd'
GREEN, LEAF, LEAF2 = '#2f8f57', '#4fa83a', '#6dbb3c'
RED, ORANGE, YELLOW, BLUE, TEAL, PINK, PURPLE = '#e2473f', '#f08a34', '#f9c738', '#3f7fd6', '#2fa6a0', '#f287a6', '#8c67c9'
GLASS = '#8fd3ea'


def shade(c, k):
    return '#' + ''.join(f'{max(0, min(255, round(int(c[i:i + 2], 16) * k))):02x}' for i in (1, 3, 5))


# ---- Street furniture and clutter ---------------------------------------------------------------------------
def crate(m=WOOD):
    box((0, 0, 0), (0.8, 0.8, 0.7), WOOD2, 0.02)
    for y in (-0.41, 0.41):
        for z in (0, 0.58):
            box((0, y, z), (0.86, 0.06, 0.13), m, 0.015)
        for x in (-0.37, 0.37):
            box((x, y, 0), (0.12, 0.08, 0.71), m, 0.015)
    rod((-0.3, -0.42, 0.12), (0.3, -0.42, 0.6), 0.05, m, seg=4)
    for x in (-0.27, 0, 0.27):
        box((x, 0, 0.69), (0.25, 0.8, 0.04), WOOD2, 0.01)
    for y in (-0.37, 0.37):
        box((0, y, 0.7), (0.86, 0.12, 0.05), m, 0.015)


def parasol():
    cyl((0, 0, 0), 0.34, 0.08, STEEL, bevel=0.02)
    rod((0, 0, 0), (0, 0, 2.3), 0.045, WHITE)
    n, R, H, D = 10, 1.5, 0.75, 1.75
    for i in range(n):
        a, b = math.tau * i / n, math.tau * (i + 1) / n
        c = TEAL if i % 2 else WHITE
        A, B = (R * math.cos(a), R * math.sin(a), D), (R * math.cos(b), R * math.sin(b), D)
        quad([(0, 0, D + H), A, B], c, 0.03)
        quad([A, (A[0] * 1.01, A[1] * 1.01, D - 0.2), (B[0] * 1.01, B[1] * 1.01, D - 0.2), B], c, 0.03)
    ball((0, 0, D + H), 0.08, WHITE)
    cyl((0, 0, 0.78), 0.62, 0.07, WOOD2, bevel=0.02)
    for s in (-1, 1):
        chair((s * 1.05, -0.1, 0), 90 * s)


def chair(at=(0, 0, 0), turn=0, c=GREEN):
    with group(at, (0, 0, turn)):
        box((0, 0, 0.45), (0.5, 0.5, 0.07), c)
        for x in (-0.2, 0.2):
            rod((x, -0.2, 0), (x, -0.2, 0.46), 0.03, DARKWOOD)
            rod((x, 0.22, 0), (x, 0.26, 1.0), 0.03, DARKWOOD)
        box((0, 0.25, 0.68), (0.5, 0.06, 0.34), c)


def tree(seed=1, c=LEAF):
    rod((0, 0, 0), (0.03, 0, 1.6), 0.17, '#9a6a45', 0.12)
    rod((0, 0, 1.1), (0.5, 0, 1.8), 0.09, '#9a6a45', 0.06)
    r = random.Random(seed)
    lump((0, 0.1, 2.75), (1.15, 1.05, 1.05), mat(c, 'leaf'), seed)
    for i in range(6):
        a = math.tau * i / 6 + r.random()
        lump((0.85 * math.cos(a), 0.7 * math.sin(a), 2.3 + r.random() * 0.8), 0.6 + r.random() * 0.2, mat(c, 'leaf'), seed + i + 2)
    lump((-0.1, -0.2, 3.5), 0.72, mat(c, 'leaf'), seed + 9)


def duck():
    c = mat(YELLOW, 'gloss')
    ball((0, 0, 0.2), (0.3, 0.22, 0.2), c)
    rod((0.18, 0, 0.24), (0.33, 0, 0.36), 0.12, c, 0.03)
    ball((-0.16, -0.03, 0.47), 0.17, c)
    ball((-0.33, -0.06, 0.45), (0.1, 0.09, 0.045), ORANGE)
    ball((-0.21, -0.19, 0.52), 0.032, '#1c1826')
    ball((0.06, -0.19, 0.22), (0.15, 0.06, 0.09), mat('#f2b01e', 'gloss'))


def house(wall='#c9573f', trim=WHITE, door='#2f6f57', gable='step', roof='#6f5a7a', w=3.4, h=4.2, seed=0):
    d = 2.6
    top = {
        'step': [(w / 2, h)] + [p for i in range(4) for p in ((w / 2 - 0.42 * i, h + 0.5 * (i + 0.6)), (w / 2 - 0.42 * (i + 1), h + 0.5 * (i + 0.6)))],
        'bell': [(w / 2, h), (w / 2 - 0.12, h + 0.35), (w / 2 - 0.55, h + 0.7), (w / 2 - 0.85, h + 1.3), (0.55, h + 1.75), (0.5, h + 2.0)],
        'spout': [(w / 2, h), (0.45, h + 1.6), (0.45, h + 2.0)],
    }[gable]
    out = [(-w / 2, 0), (w / 2, 0)] + top + [(-x, z) for x, z in top[::-1]]
    prism(out, 0.32, wall, (0, -d / 2, 0), bevel=0.02)
    # the pale stone along the top of the gable
    ridge = top + [(-x, z) for x, z in top[::-1]]
    for (x0, z0), (x1, z1) in zip(ridge, ridge[1:]):
        if abs(x1 - x0) > 0.1:
            L, a = math.hypot(x1 - x0, z1 - z0), math.atan2(z1 - z0, x1 - x0)
            box(((x0 + x1) / 2, -d / 2 + 0.15, (z0 + z1) / 2 - 0.02), (L + 0.1, 0.46, 0.13), trim, 0.02, (0, -math.degrees(a) + (180 if x1 < x0 else 0), 0))
    # a few bricks that catch the eye
    r = random.Random(seed + 5)
    dark = mat(shade(wall, 0.86))
    for i in range(9):
        bx, bz = r.choice([-1.5, -1.3, 1.45, 0.46, -0.48, 0.3]), r.uniform(0.3, h)
        box((bx, -d / 2 - 0.005, bz), (0.24, 0.03, 0.1), dark, 0.0)
    box((0, 0.1, 0), (w - 0.1, d - 0.2, h), wall, 0.02)
    # the roof behind it, tiled in rows
    rz, half = 1.75, w / 2 + 0.05
    for s in (-1, 1):
        for i in range(5):
            f0, f1 = i / 5, (i + 1.12) / 5
            quad([(s * half * (1 - f0), -d / 2 + 0.3, h + rz * f0 + 0.03 * 1), (s * half * (1 - f0), d / 2, h + rz * f0 + 0.03),
                  (s * half * (1 - f1), d / 2, h + rz * f1 + 0.0), (s * half * (1 - f1), -d / 2 + 0.3, h + rz * f1)][::s], roof, 0.07)
    box((0.7, 0.55, h + 0.5), (0.45, 0.45, 1.4), '#b0563f')
    box((0.7, 0.55, h + 1.85), (0.56, 0.56, 0.12), trim)
    f = -d / 2
    # windows
    def window(x, z, ww=0.72, hh=1.0, flowers=False):
        box((x, f - 0.02, z), (ww + 0.18, 0.1, hh + 0.18), trim, 0.02)
        box((x, f - 0.06, z + 0.09), (ww, 0.06, hh), mat(GLASS, 'glass'), 0.0)
        box((x, f - 0.09, z + 0.09), (0.05, 0.06, hh), trim, 0)
        box((x, f - 0.09, z + 0.09 + hh * 0.6), (ww, 0.06, 0.05), trim, 0)
        box((x, f - 0.12, z - 0.06), (ww + 0.26, 0.26, 0.09), trim, 0.02)
        if flowers:
            box((x, f - 0.2, z + 0.02), (ww + 0.12, 0.24, 0.2), WOOD)
            r = random.Random(x + z + seed)
            for i in range(6):
                bx = x - ww / 2 + ww * (i + 0.5) / 6
                lump((bx, f - 0.2, z + 0.26), 0.12, mat(LEAF, 'leaf'), i)
                ball((bx + 0.02, f - 0.29, z + 0.31 + r.random() * 0.06), 0.065, [RED, PINK, YELLOW][(i + seed) % 3])
    for x in (-1.02, 0, 1.02):
        window(x, 2.75, 0.66, flowers=x != 0)
    window(0, h + 0.25, 0.6, 0.75)
    window(-0.45, 1.05, 1.5, 1.1)
    # door with a stoop
    box((1.05, f - 0.02, 0.2), (0.86, 0.1, 2.05), trim, 0.02)
    box((1.05, f - 0.07, 0.2), (0.66, 0.08, 1.5), door, 0.02)
    box((1.05, f - 0.07, 1.8), (0.66, 0.06, 0.32), mat(GLASS, 'glass'), 0)
    for z in (0.35, 1.05):
        box((1.05, f - 0.12, z), (0.42, 0.03, 0.5), door, 0.01)
    ball((0.82, f - 0.15, 0.95), 0.045, YELLOW)
    box((1.05, f - 0.28, 0), (1.0, 0.5, 0.2), '#b9bfcc')
    # hoisting beam
    box((0, f - 0.2, h + 1.42), (0.13, 0.5, 0.13), DARKWOOD)
    rod((0, f - 0.38, h + 1.4), (0, f - 0.38, h + 1.22), 0.03, IRON)


def bakery():
    w, d, h, wall = 5.4, 3.0, 2.9, '#f7dca6'
    f = -d / 2
    box((0, 0, 0), (w, d, h), wall, 0.03)
    for x in (-w / 2 + 0.06, w / 2 - 0.06):
        box((x, 0, h), (0.22, d + 0.1, 0.3), '#e8925a', 0.03)
    for y in (f + 0.06, -f - 0.06):
        box((0, y, h), (w - 0.16, 0.22, 0.29), '#e8925a', 0.02)
    box((0, 0, h - 0.01), (w - 0.2, d - 0.2, 0.03), '#d9b98a', 0)
    # on the roof: a vent, a pot plant and the big pretzel
    box((-1.9, 0.7, h), (0.8, 0.7, 0.45), STEEL)
    for i in range(3):
        box((-1.9, 0.34, h + 0.09 + i * 0.11), (0.6, 0.03, 0.05), '#6d7c94', 0)
    with group((1.95, 0.4, h)):
        pot(PINK)
    c = mat('#d98a35', 'gloss')
    pts = []
    for i in range(61):
        t = math.tau * (i / 60) * 0.93 + 0.22
        pts.append((1.0 * math.sin(t) * (1 - 0.18 * math.cos(2 * t)) * 1.02, 0, -0.78 * math.cos(t) ))
    with group((0, -0.15, h + 1.25), (-12, 0, 0)):
        tube([(-0.62, -0.06, -0.62), (-0.2, -0.13, -0.18), (0.24, -0.1, 0.12), (0.62, 0, 0.42), (0.95, 0, 0.44), (1.12, 0, 0.1), (1.0, 0, -0.35), (0.66, 0, -0.66), (0, 0, -0.78),
              (-0.66, 0, -0.66), (-1.0, 0, -0.35), (-1.12, 0, 0.1), (-0.95, 0, 0.44), (-0.62, 0, 0.42), (-0.24, 0.1, 0.12), (0.2, 0.05, -0.18), (0.62, -0.06, -0.62)], 0.19, c)
        r = random.Random(3)
        for i in range(16):
            a = r.uniform(0, math.tau)
            ball((1.06 * math.cos(a), -0.17, -0.1 + 0.62 * math.sin(a)), 0.035, WHITE)
        for x in (-0.6, 0.6):
            rod((x, 0.1, -1.2), (x, 0.1, -0.6), 0.05, IRON)
    # awning
    n = 9
    for i in range(n):
        x0, x1 = -w / 2 + w * i / n, -w / 2 + w * (i + 1) / n
        c = RED if i % 2 == 0 else WHITE
        quad([(x0, f, 2.45), (x0, f - 0.95, 1.95), (x1, f - 0.95, 1.95), (x1, f, 2.45)], c, 0.05)
        cyl(((x0 + x1) / 2, f - 0.93, 1.93), (x1 - x0) / 2, 0.05, c, rot=(90, 0, 0), seg=20)
    # shop window with bread on shelves, and the door
    box((-0.95, f - 0.02, 0.35), (3.1, 0.12, 1.55), '#e8925a', 0.02)
    box((-0.95, f - 0.06, 0.5), (2.86, 0.08, 1.3), '#7a4a3a', 0)
    for z in (0.5, 1.0):
        box((-0.95, f - 0.13, z), (2.86, 0.22, 0.06), WOOD2, 0.01)
        for i in range(6):
            lx = -2.15 + i * 0.48
            if (i + int(z)) % 3:
                ball((lx, f - 0.16, z + 0.17), (0.2, 0.12, 0.12), mat(['#e0a04a', '#c97f34', '#f0bd6a'][i % 3]))
            else:
                box((lx, f - 0.16, z + 0.06), (0.34, 0.16, 0.2), '#d3934a', 0.06)
    box((1.6, f - 0.02, 0), (1.15, 0.12, 2.0), '#e8925a', 0.02)
    box((1.6, f - 0.07, 0.05), (0.92, 0.08, 1.8), WHITE, 0.02)
    box((1.6, f - 0.11, 0.7), (0.66, 0.06, 0.95), mat(GLASS, 'glass'), 0)
    ball((1.24, f - 0.16, 0.62), 0.05, YELLOW)
    for x, c in ((-2.3, YELLOW), (2.42, PINK)):
        with group((x, f - 0.35, 0), scale=0.8):
            pot(c)


def pot(c=PINK, seed=1):
    cyl((0, 0, 0), 0.24, 0.42, '#d9703f', 0.33, bevel=0.02)
    cyl((0, 0, 0.38), 0.37, 0.12, '#e5834f', bevel=0.02)
    lump((0, 0, 0.72), 0.42, mat(LEAF, 'leaf'), seed)
    r = random.Random(seed)
    for i in range(9):
        a, k = r.uniform(math.pi * 0.95, math.tau * 1.03), r.uniform(0.1, 0.42)
        x, y = k * math.cos(a), k * math.sin(a)
        ball((x, y * 1.02 - 0.03, 0.72 + math.sqrt(max(0, 0.19 - k * k)) * 1.02), 0.085, c)


def planter(c=RED, w=1.7, seed=2):
    box((0, 0, 0), (w, 0.55, 0.45), WOOD)
    for i in range(3):
        box((0, -0.28, 0.05 + 0.14 * i), (w - 0.05, 0.03, 0.09), WOOD2, 0.01)
    r = random.Random(seed)
    n = int(w * 3.2)
    for i in range(n):
        x = -w / 2 + w * (i + 0.5) / n
        lump((x, 0, 0.55), 0.27, mat(LEAF2, 'leaf'), i + seed)
    for i in range(n * 3):
        x, y = r.uniform(-w / 2 + 0.05, w / 2 - 0.05), r.uniform(-0.25, 0.1)
        ball((x, y, 0.78 - abs(y) * 0.5), 0.085, c if i % 3 else WHITE)


def bush(seed=4, c=LEAF2, r=0.75):
    lump((0, 0, r * 0.7), (r, r * 0.8, r * 0.85), mat(c, 'leaf'), seed)
    lump((r * 0.75, 0.05, r * 0.45), r * 0.6, mat(c, 'leaf'), seed + 1)
    lump((-r * 0.75, 0, r * 0.5), r * 0.62, mat(c, 'leaf'), seed + 2)


def hedge(w=2.4):
    box((0, 0, 0), (w, 0.6, 0.12), '#7c5a3c', 0.02)
    n = int(w / 0.42)
    for row, z in enumerate((0.32, 0.72)):
        for i in range(n):
            lump((-w / 2 + w * (i + 0.5) / n, 0, z), (0.31, 0.36, 0.3), mat('#3f9a3c', 'leaf'), i + row * 9, 0.12)


def cypress(seed=1):
    cyl((0, 0, 0), 0.12, 0.4, '#8a5f3e')
    for i, (z, r) in enumerate(((0.7, 0.62), (1.3, 0.62), (1.9, 0.54), (2.5, 0.42), (3.0, 0.28), (3.4, 0.15))):
        lump((0, 0, z), (r, r, 0.55), mat('#3c9447', 'leaf'), seed + i, 0.18, 4)


def barrel():
    n = 9
    for i in range(n):
        z0, z1 = i / n, (i + 1) / n
        r = lambda z: 0.33 + 0.11 * math.sin(math.pi * z)
        cyl((0, 0, z0), r(z0), z1 - z0 + 0.001, WOOD, r(z1), seg=30)['noink'] = True
    for z in (0.12, 0.78):
        rr = 0.35 + 0.11 * math.sin(math.pi * (z + 0.05))
        cyl((0, 0, z), rr, 0.1, IRON)
    cyl((0, 0, 0.98), 0.3, 0.04, WOOD2)
    ring((0, 0, 1.0), 0.32, 0.035, WOOD)
    for i in range(5):
        a = math.pi * (1.1 + 0.2 * i)
        tube([((0.345 + 0.11 * math.sin(math.pi * k / 8)) * math.cos(a), (0.345 + 0.11 * math.sin(math.pi * k / 8)) * math.sin(a), k / 8) for k in range(1, 8)], 0.012, DARKWOOD)


def bench(c=GREEN):
    for x in (-0.75, 0.75):
        box((x, 0, 0), (0.09, 0.55, 0.45), IRON)
        rod((x, 0.25, 0.4), (x, 0.36, 1.0), 0.045, IRON)
    for i in range(3):
        box((0, -0.2 + 0.2 * i, 0.45), (1.9, 0.17, 0.07), c, 0.02)
    for i in range(2):
        box((0, 0.27 + i * 0.05, 0.62 + 0.22 * i), (1.9, 0.07, 0.17), c, 0.02)


def lamp():
    cyl((0, 0, 0), 0.2, 0.22, IRON, 0.15, bevel=0.02)
    rod((0, 0, 0), (0, 0, 2.9), 0.06, IRON)
    ring((0, 0, 0.7), 0.07, 0.03, IRON)
    cyl((0, 0, 2.85), 0.1, 0.12, IRON, 0.24)
    cyl((0, 0, 2.97), 0.17, 0.5, mat('#ffe58a', 'gloss'), 0.25, seg=6)
    cyl((0, 0, 3.47), 0.34, 0.26, IRON, 0.06, seg=6)
    ball((0, 0, 3.77), 0.07, IRON)
    with group((0.32, 0, 2.15)):
        lump((0, 0, 0), 0.3, mat(LEAF, 'leaf'), 3)
        for i in range(7):
            ball((0.24 * math.cos(i * 0.9 + 3), -0.24, 0.2 * math.sin(i * 0.9 + 3)), 0.07, PINK)
    rod((0, 0, 2.6), (0.34, 0, 2.5), 0.03, IRON)
    rod((0.34, 0, 2.5), (0.34, 0, 2.3), 0.02, IRON)


def bicycle(c=TEAL):
    R = 0.42
    for x in (-0.62, 0.62):
        ring((x, 0, R), R, 0.045, '#3a3350', (90, 0, 0))
        ring((x, 0, R), R - 0.06, 0.018, STEEL, (90, 0, 0))
        for i in range(4):
            a = math.pi * i / 4 + 0.3
            rod((x - R * math.cos(a), 0, R - R * math.sin(a)), (x + R * math.cos(a), 0, R + R * math.sin(a)), 0.01, STEEL, seg=6)
    P = dict(rear=(0.62, 0, R), crank=(0.08, 0, 0.36), seat=(0.24, 0, 1.0), head=(-0.42, 0, 0.98), front=(-0.62, 0, R))
    for a, b in (('rear', 'crank'), ('crank', 'seat'), ('seat', 'rear'), ('crank', 'head'), ('front', 'head')):
        rod(P[a], P[b], 0.04, c)
    ball((0.27, 0, 1.06), (0.2, 0.11, 0.06), '#5a3a2a')
    rod(P['head'], (-0.38, 0, 1.16), 0.035, STEEL)
    tube([(-0.2, -0.28, 1.17), (-0.36, -0.24, 1.18), (-0.4, 0, 1.18), (-0.36, 0.24, 1.18), (-0.2, 0.28, 1.17)], 0.03, '#5a3a2a')
    ring((0.08, -0.05, 0.36), 0.11, 0.025, STEEL, (90, 0, 0))
    # basket in front
    cyl((-0.68, 0, 0.88), 0.17, 0.3, WOOD2, 0.23)
    for i in range(5):
        a = i * 1.3
        rod((-0.68 + 0.1 * math.cos(a), 0.1 * math.sin(a), 1.1), (-0.68 + 0.16 * math.cos(a), 0.16 * math.sin(a), 1.36), 0.018, LEAF)
        ball((-0.68 + 0.16 * math.cos(a), 0.16 * math.sin(a), 1.4), (0.07, 0.07, 0.09), [RED, YELLOW, PINK][i % 3])


def postbox():
    for x in (-0.3, 0.3):
        rod((x, 0, 0), (x, 0, 0.6), 0.045, IRON)
    box((0, 0, 0.5), (0.95, 0.5, 0.9), mat(ORANGE, 'gloss'), 0.08)
    for x in (-0.23, 0.23):
        box((x, -0.26, 1.13), (0.34, 0.03, 0.07), '#4a2a2a', 0.01)
        box((x, -0.26, 0.72), (0.34, 0.03, 0.3), WHITE, 0.01)
    box((0, -0.26, 1.27), (0.8, 0.03, 0.05), WHITE, 0)


def sack():
    c = '#e6cfa0'
    ball((0, 0, 0.32), (0.4, 0.32, 0.36), c)
    cyl((0, 0, 0.6), 0.16, 0.14, c, 0.13)
    ring((0, 0, 0.67), 0.14, 0.035, RED)
    cyl((0, 0, 0.7), 0.12, 0.16, c, 0.24)
    box((0, -0.32, 0.2), (0.26, 0.04, 0.22), '#c99a5a', 0.01, (-8, 0, 0))


def bucket(c=TEAL):
    cyl((0, 0, 0), 0.2, 0.42, c, 0.28)
    ring((0, 0, 0.42), 0.28, 0.03, STEEL)
    cyl((0, 0, 0.36), 0.26, 0.04, '#5a86d8')
    tube([(0.28 * math.cos(a), -0.3 * math.sin(a) * 0.9, 0.42 - 0.2 * math.sin(a)) for a in [math.pi * i / 12 for i in range(13)]], 0.018, STEEL)


def tulips(c=RED, seed=0):
    cyl((0, 0, 0), 0.24, 0.5, STEEL, 0.3)
    ring((0, 0, 0.5), 0.3, 0.025, '#d3deea')
    r = random.Random(seed)
    for i in range(15):
        a, k = i * 2.4, 0.31 * math.sqrt(i / 15)
        x, y, z = k * math.cos(a), k * math.sin(a), 0.86 + r.uniform(-0.06, 0.08)
        rod((x * 0.6, y * 0.6, 0.45), (x, y, z), 0.02, LEAF)
        ball((x, y, z + 0.05), (0.09, 0.09, 0.12), c)
    for i in range(7):
        a = i * 0.9
        rod((0.2 * math.cos(a), 0.2 * math.sin(a), 0.45), (0.38 * math.cos(a), 0.38 * math.sin(a), 0.78), 0.05, LEAF2, 0.005)


def carton(flap=True):
    c, d = '#dba566', '#c48c4e'
    box((0, 0, 0), (0.8, 0.62, 0.5), c, 0.015)
    box((0, 0, 0.47), (0.7, 0.52, 0.04), '#7d5230', 0)
    for s in (-1, 1):
        quad([(s * 0.4, -0.31, 0.5), (s * 0.4, 0.31, 0.5), (s * 0.66, 0.31, 0.6), (s * 0.66, -0.31, 0.6)][::s], d, 0.02)
    quad([(-0.4, 0.31, 0.5), (0.4, 0.31, 0.5), (0.4, 0.42, 0.74), (-0.4, 0.42, 0.74)], d, 0.02)
    box((0.18, -0.315, 0.12), (0.26, 0.02, 0.16), WHITE, 0)


def signboard():
    with group((0, 0, 0), (-14, 0, 0)):
        box((0, 0, 0), (0.75, 0.07, 1.1), WOOD)
        box((0, -0.05, 0.12), (0.58, 0.03, 0.86), '#2f4a47', 0)
        text('BROOD', (0, -0.08, 0.82), 0.17, WHITE)
        for i, (c, z) in enumerate(((YELLOW, 0.6), (PINK, 0.44), (WHITE, 0.28))):
            box((-0.02 + 0.03 * i, -0.075, z), (0.36 - 0.06 * i, 0.02, 0.045), c, 0)
    with group((0, 0.42, 0), (14, 0, 0)):
        box((0, 0, 0), (0.7, 0.05, 1.0), DARKWOOD)


def bollard():
    cyl((0, 0, 0), 0.15, 0.85, '#a8323a', 0.11, bevel=0.02)
    cyl((0, 0, 0), 0.19, 0.12, '#8a2830', bevel=0.02)
    ring((0, 0, 0.66), 0.125, 0.025, '#8a2830')
    ball((0, 0, 0.87), (0.13, 0.13, 0.1), '#a8323a')
    for i in range(3):
        box((-0.0, -0.137 + i * 0.006, 0.26 + i * 0.12), (0.06, 0.02, 0.06), WHITE, 0, (0, 45, 0))


def churn():
    c = mat('#c3d0e0', 'gloss')
    cyl((0, 0, 0), 0.24, 0.55, c, bevel=0.03)
    cyl((0, 0, 0.55), 0.24, 0.17, c, 0.14)
    cyl((0, 0, 0.7), 0.14, 0.1, c)
    cyl((0, 0, 0.8), 0.19, 0.08, '#8fa2ba', bevel=0.02)
    for s in (-1, 1):
        tube([(s * 0.17, 0, 0.7), (s * 0.31, 0, 0.72), (s * 0.31, 0, 0.55), (s * 0.23, 0, 0.5)], 0.025, '#8fa2ba')
    ring((0, 0, 0.1), 0.24, 0.02, '#8fa2ba')


def railing(w=2.0):
    for i in range(3):
        x = -w / 2 + w * i / 2
        rod((x, 0, 0), (x, 0, 0.95), 0.05, IRON)
        ball((x, 0, 1.0), 0.09, IRON)
    for z in (0.35, 0.82):
        rod((-w / 2, 0, z), (w / 2, 0, z), 0.032, IRON)


def fountain():
    st, wt = '#d5cfe0', mat('#58b8ea', 'gloss')
    cyl((0, 0, 0), 1.75, 0.2, '#bdb5cc', seg=8, bevel=0.02)
    cyl((0, 0, 0.1), 1.5, 0.55, st, seg=40, bevel=0.04)
    ring((0, 0, 0.66), 1.42, 0.12, '#e8e3f0')
    cyl((0, 0, 0.6), 1.33, 0.08, wt)
    for r in (0.6, 0.95):
        ring((0, 0, 0.68), r, 0.018, '#c9efff')
    cyl((0, 0, 0.5), 0.26, 0.95, st, 0.18)
    cyl((0, 0, 1.4), 0.2, 0.22, st, 0.75)
    ring((0, 0, 1.62), 0.73, 0.07, '#e8e3f0')
    cyl((0, 0, 1.58), 0.69, 0.07, wt)
    cyl((0, 0, 1.6), 0.13, 0.42, st, 0.09)
    ball((0, 0, 2.1), 0.17, YELLOW)
    for i in range(7):
        a = math.tau * i / 7 - 0.3
        tube([((0.68 + 0.26 * t) * math.cos(a), (0.68 + 0.26 * t) * math.sin(a), 1.66 + 0.12 * t - 1.1 * t * t) for t in [k / 8 for k in range(9)]], 0.05, '#c9efff')


def van(c=YELLOW):
    """Seen from the front: it drives towards you."""
    body = mat(c, 'gloss')
    for x in (-0.82, 0.82):
        for y in (-0.95, 1.15):
            cyl((x - 0.13, y, 0.32), 0.32, 0.26, '#3a3350', rot=(0, 90, 0))
    box((0, 0.35, 0.3), (1.8, 2.9, 1.65), body, 0.16)
    box((0, -1.25, 0.3), (1.74, 0.8, 0.75), body, 0.16)
    box((0, 0.5, 1.93), (1.5, 2.3, 0.05), WHITE, 0.02)
    for i in range(4):
        box((0, -0.3 + i * 0.5, 1.97), (1.36, 0.08, 0.05), STEEL, 0.01)
    with group((0, -1.1, 1.12), (-14, 0, 0)):
        box((0, 0, 0), (1.52, 0.07, 0.68), mat(GLASS, 'glass'), 0.03)
    for x in (-0.62, 0.62):
        cyl((x, -1.63, 0.72), 0.16, 0.06, '#fff3b8', rot=(90, 0, 0))
        ring((x, -1.68, 0.72), 0.16, 0.03, STEEL, (90, 0, 0))
        box((x * 1.62, -0.75, 1.15), (0.16, 0.08, 0.28), IRON)
    for i in range(3):
        box((0, -1.66, 0.6 + 0.1 * i), (0.7, 0.04, 0.05), IRON, 0)
    box((0, -1.68, 0.3), (1.8, 0.16, 0.2), STEEL)
    box((0, -1.78, 0.33), (0.5, 0.02, 0.13), WHITE, 0)


def boat(c='#3d6fc4'):
    """A canal boat with a little cabin, side on; its waterline is z = 0."""
    n, L = 24, 2.5
    import bmesh
    from kit import obj
    def hull(z0, z1, k0, k1, m):
        bm = bmesh.new()
        rows = []
        for z, k in ((z0, k0), (z1, k1)):
            row = []
            for i in range(n):
                a = math.tau * i / n
                x, y = math.cos(a), math.sin(a)
                row.append(bm.verts.new((L * k * math.copysign(abs(x) ** 0.75, x), 0.78 * k * math.copysign(abs(y) ** 0.62, y), z + (0.16 * abs(x) ** 3 if z == z1 else 0))))
            rows.append(row)
        for i in range(n):
            bm.faces.new((rows[0][i], rows[0][(i + 1) % n], rows[1][(i + 1) % n], rows[1][i]))
        bm.faces.new(rows[1])
        bm.faces.new(rows[0][::-1])
        return obj(bm, m, 0.0, False)
    for o in (hull(-0.1, 0.5, 0.86, 0.98, c), hull(0.42, 0.6, 0.99, 1.0, WHITE), hull(0.5, 0.63, 0.92, 0.93, WOOD2)):
        for p in o.data.polygons:
            p.use_smooth = len(p.vertices) == 4
    box((0.5, 0, 0.55), (2.1, 1.0, 0.75), RED, 0.05)
    box((0.5, 0, 1.28), (2.35, 1.2, 0.1), CREAM, 0.03)
    for i in range(3):
        cyl((-0.15 + i * 0.65, -0.49, 0.95), 0.19, 0.05, WHITE, rot=(90, 0, 0))
        cyl((-0.15 + i * 0.65, -0.52, 0.95), 0.14, 0.04, mat(GLASS, 'glass'), rot=(90, 0, 0))
    ring((-1.05, -0.77, 0.36), 0.2, 0.07, ORANGE, (78, 0, 0))
    rod((1.2, 0.15, 1.3), (1.2, 0.15, 1.75), 0.09, IRON)
    with group((-0.15, 0.1, 1.36), scale=0.6):
        planter(PINK, 1.5, 5)
    box((-1.4, 0.1, 0.6), (0.7, 0.8, 0.14), WOOD)
    rod((-2.2, 0, 0.7), (-2.2, 0, 1.7), 0.03, WHITE)
    for i, cc in enumerate((RED, WHITE, '#2f62b8')):
        box((-1.93, 0, 1.52 - i * 0.12), (0.5, 0.02, 0.12), cc, 0)


def rowboat():
    with group((0, 0, -0.05), scale=(0.5, 0.75, 0.75)):
        boat_hull = [(2.3, 0.0), (1.8, 0.5), (0.8, 0.72), (-0.8, 0.72), (-1.8, 0.5), (-2.3, 0.0), (-1.8, -0.5), (-0.8, -0.72), (0.8, -0.72), (1.8, -0.5)]
        import bmesh
        from kit import obj
        for z0, z1, k, m in ((0, 0.5, 1.0, GREEN), (0.5, 0.58, 1.04, WHITE), (0.57, 0.6, 0.88, DARKWOOD)):
            bm = bmesh.new()
            a = [bm.verts.new((x * k * 0.94, y * k * 0.9, z0)) for x, y in boat_hull]
            b = [bm.verts.new((x * k, y * k, z1 + 0.12 * (abs(x) / 2.3) ** 3)) for x, y in boat_hull]
            bm.faces.new(b)
            for i in range(len(a)):
                j = (i + 1) % len(a)
                bm.faces.new((a[i], a[j], b[j], b[i]))
            obj(bm, m)
        for x in (-0.8, 0.7):
            box((x, 0, 0.58), (0.35, 1.2, 0.08), WOOD2)
    rod((-0.6, -0.75, 0.3), (0.55, 0.2, 0.62), 0.03, WOOD)
    ball((-0.66, -0.8, 0.27), (0.17, 0.07, 0.05), WOOD)


def swan():
    ball((0, 0, 0.2), (0.42, 0.24, 0.22), WHITE)
    ball((0.1, -0.13, 0.28), (0.3, 0.14, 0.17), '#eef0fa')
    tube([(-0.3, 0, 0.25), (-0.46, 0, 0.45), (-0.42, 0, 0.72), (-0.34, 0, 0.88), (-0.42, 0, 0.98)], 0.07, WHITE)
    ball((-0.44, 0, 0.98), (0.12, 0.1, 0.1), WHITE)
    rod((-0.52, 0, 0.97), (-0.7, -0.02, 0.92), 0.05, ORANGE, 0.02)
    ball((-0.48, -0.09, 1.01), 0.022, '#1c1826')
    rod((0.35, 0, 0.27), (0.58, 0, 0.42), 0.12, WHITE, 0.02)


def flowerstall():
    for x in (-1.35, 1.35):
        for y in (-0.5, 0.6):
            rod((x, y, 0), (x, y, 2.1 if y < 0 else 2.4), 0.05, WHITE)
    n = 8
    for i in range(n):
        x0, x1 = -1.6 + 3.2 * i / n, -1.6 + 3.2 * (i + 1) / n
        c = PURPLE if i % 2 == 0 else WHITE
        quad([(x0, 0.8, 2.5), (x0, -0.75, 2.05), (x1, -0.75, 2.05), (x1, 0.8, 2.5)], c, 0.05)
        quad([(x0, -0.75, 2.05), (x0, -0.77, 1.83), (x1, -0.77, 1.83), (x1, -0.75, 2.05)], c, 0.04)
    box((0, 0.35, 0), (2.9, 0.75, 0.85), WOOD)
    box((0, -0.35, 0), (2.9, 0.65, 0.4), WOOD2)
    cs = [RED, YELLOW, PINK, ORANGE, PURPLE, WHITE]
    for i in range(5):
        with group((-1.12 + 0.56 * i, 0.32, 0.8), scale=0.82):
            tulips(cs[i], i)
    for i in range(5):
        with group((-1.12 + 0.56 * i, -0.38, 0.36), scale=0.8):
            tulips(cs[(i + 3) % 6], i + 7)


def bookcase():
    """A little street library."""
    rod((0, 0.05, 0), (0, 0.05, 0.8), 0.09, DARKWOOD)
    box((0, 0, 0.7), (1.1, 0.5, 1.05), BLUE)
    box((0, -0.24, 0.8), (0.94, 0.06, 0.84), '#2b3f6b', 0)
    for z in (0.8, 1.2):
        box((0, -0.27, z - 0.03), (0.94, 0.12, 0.05), BLUE, 0)
        x, r = -0.44, random.Random(int(z * 10))
        while x < 0.36:
            bw = r.uniform(0.07, 0.12)
            box((x + bw / 2, -0.28, z + 0.02), (bw - 0.01, 0.1, r.uniform(0.24, 0.33)), r.choice([RED, YELLOW, WHITE, GREEN, PINK, ORANGE, TEAL]), 0.005)
            x += bw
    prism([(-0.7, 1.72), (0.7, 1.72), (0, 2.15)], 0.75, RED, (0, -0.42, 0))


def fruitcrate(c=RED):
    for y in (-0.3, 0.3):
        for z in (0.03, 0.19):
            box((0, y, z), (0.9, 0.04, 0.13), WOOD2, 0.01)
    for x in (-0.44, 0.44):
        box((x, 0, 0), (0.05, 0.62, 0.36), WOOD, 0.01)
    box((0, 0, 0.05), (0.86, 0.6, 0.18), DARKWOOD, 0)
    for j in range(3):
        for i in range(5):
            ball((-0.33 + 0.165 * i, -0.2 + 0.19 * j, 0.32 + (0.04 if (i + j) % 2 else 0)), 0.1, c)


def greengrocer():
    for x in (-1.45, 1.45):
        for y in (-0.55, 0.7):
            rod((x, y, 0), (x, y, 2.1 if y < 0 else 2.4), 0.05, WHITE)
    n = 9
    for i in range(n):
        x0, x1 = -1.7 + 3.4 * i / n, -1.7 + 3.4 * (i + 1) / n
        c = GREEN if i % 2 == 0 else CREAM
        quad([(x0, 0.9, 2.5), (x0, -0.75, 2.05), (x1, -0.75, 2.05), (x1, 0.9, 2.5)], c, 0.05)
        cyl(((x0 + x1) / 2, -0.73, 2.03), (x1 - x0) / 2, 0.05, c, rot=(90, 0, 0), seg=20)
    box((0, 0.2, 0), (3.1, 1.2, 0.5), WOOD)
    for j, (y, z) in enumerate(((-0.2, 0.5), (0.45, 0.74))):
        for i, c in enumerate(((RED, ORANGE, '#7cc242'), (YELLOW, PURPLE, '#d8433f'))[j]):
            with group((-1.0 + i * 1.0, y, z), (12, 0, 0)):
                fruitcrate(c)
    for x in (-0.75, 0.0, 0.8):
        lump((x, -0.75, 0.24), 0.27, mat('#8fcf4a', 'leaf'), int(x * 9) + 9, 0.2)


def gull():
    for x in (-0.05, 0.07):
        rod((x, 0, 0), (x, 0, 0.16), 0.018, ORANGE)
    ball((0.03, 0, 0.26), (0.25, 0.14, 0.13), WHITE)
    ball((0.1, -0.05, 0.29), (0.21, 0.12, 0.1), '#9fb0c8')
    rod((0.22, -0.02, 0.29), (0.4, 0, 0.3), 0.05, '#3a4258', 0.01)
    ball((-0.18, 0, 0.43), (0.11, 0.1, 0.1), WHITE)
    rod((-0.27, 0, 0.42), (-0.4, 0, 0.39), 0.03, ORANGE, 0.008)
    ball((-0.21, -0.085, 0.455), 0.02, '#1c1826')


def wheelbarrow():
    ring((-0.7, 0, 0.2), 0.17, 0.05, '#3a3350', (90, 0, 0))
    for s in (-1, 1):
        rod((-0.7, s * 0.1, 0.2), (0.85, s * 0.27, 0.5), 0.03, WOOD)
        rod((0.35, s * 0.22, 0.4), (0.4, s * 0.24, 0), 0.03, IRON)
    prism([(-0.62, 0.62), (-0.35, 0.3), (0.3, 0.3), (0.42, 0.62)], 0.64, RED, (0, -0.32, 0))
    lump((-0.1, 0, 0.64), (0.44, 0.27, 0.2), '#7a5238', 3)
    for i, c in enumerate((YELLOW, PINK, WHITE)):
        rod((-0.3 + 0.2 * i, -0.05, 0.7), (-0.3 + 0.2 * i, -0.05, 0.95), 0.02, LEAF)
        ball((-0.3 + 0.2 * i, -0.05, 1.0), 0.09, c)


def ladder():
    with group((0, 0, 0), (-17, 0, 0)):
        for s in (-1, 1):
            rod((s * 0.24, 0, 0), (s * 0.2, 0, 2.6), 0.04, WOOD2)
        for i in range(8):
            rod((-0.23, 0, 0.25 + i * 0.3), (0.23, 0, 0.25 + i * 0.3), 0.028, WOOD)


def cafetable():
    cyl((0, 0, 0), 0.24, 0.05, IRON)
    rod((0, 0, 0), (0, 0, 0.72), 0.045, IRON)
    cyl((0, 0, 0.72), 0.46, 0.06, WHITE, bevel=0.02)
    for x, y in ((-0.18, -0.12), (0.2, 0.08)):
        cyl((x, y, 0.78), 0.11, 0.02, '#cfd8ee')
        cyl((x, y, 0.79), 0.05, 0.1, WHITE, 0.075)
        cyl((x, y, 0.87), 0.06, 0.025, '#6a3f2a')
    chair((-0.72, 0.05, 0), 90, RED)
    chair((0.72, 0.05, 0), -90, RED)


def easel():
    for s in (-1, 1):
        rod((s * 0.38, -0.1, 0), (s * 0.08, 0.12, 1.65), 0.035, WOOD)
    rod((0, 0.55, 0), (0, 0.12, 1.6), 0.035, WOOD)
    box((0, -0.06, 0.5), (0.85, 0.12, 0.06), WOOD2)
    with group((0, 0, 0.56), (-9, 0, 0)):
        box((0, 0, 0), (0.95, 0.05, 0.75), WHITE, 0.01)
        box((0, -0.03, 0.05), (0.85, 0.02, 0.28), '#58b8ea', 0)
        box((0, -0.03, 0.33), (0.85, 0.02, 0.37), '#ffe3a3', 0)
        for x, h, c in ((-0.26, 0.26, RED), (-0.02, 0.32, BLUE), (0.22, 0.24, ORANGE)):
            prism([(x - 0.1, 0.3), (x + 0.1, 0.3), (x + 0.1, 0.3 + h * 0.7), (x, 0.3 + h), (x - 0.1, 0.3 + h * 0.7)], 0.02, c, (0, -0.06, 0), bevel=0)


def suitcase(c='#b9653a'):
    box((0, 0, 0.02), (0.85, 0.3, 0.6), c, 0.06)
    for x in (-0.25, 0.25):
        box((x, 0, 0.01), (0.09, 0.33, 0.63), '#7c3f25', 0.03)
    tube([(-0.14, 0, 0.6), (-0.12, 0, 0.72), (0.12, 0, 0.72), (0.14, 0, 0.6)], 0.03, '#7c3f25')
    for x, z, k in ((-0.02, 0.32, YELLOW), (0.12, 0.2, TEAL)):
        cyl((x, -0.14, z), 0.09, 0.03, k, rot=(90, 0, 0))


def football():
    ball((0, 0, 0.2), 0.2, WHITE)
    for x, z in ((0, 0.24), (-0.14, 0.12), (0.14, 0.12), (-0.11, 0.36), (0.12, 0.35)):
        y = -math.sqrt(max(0, 0.04 - x * x - (z - 0.2) ** 2))
        ball((x, y * 0.93, z), (0.055, 0.03, 0.05), '#2b1f3d')


def buoypost():
    box((0, 0, 0), (0.14, 0.14, 1.5), WHITE)
    box((0, 0, 1.45), (0.7, 0.4, 0.07), RED)
    ring((0, -0.13, 0.95), 0.26, 0.085, ORANGE, (90, 0, 0))
    for a in (45, 135, 225, 315):
        x, z = 0.26 * math.cos(math.radians(a)), 0.26 * math.sin(math.radians(a))
        ball((x, -0.15, 0.95 + z), 0.1, WHITE)


def tuft(c=None, seed=0):
    """A little life in the grass: blades, or a few flowers."""
    r = random.Random(seed)
    for i in range(7):
        x, y = r.uniform(-0.2, 0.2), r.uniform(-0.1, 0.1)
        rod((x, y, 0), (x * 1.7, y, r.uniform(0.2, 0.34)), 0.05, '#79c04a', 0.012, seg=6)
    if c:
        for i in range(4):
            x, y, z = -0.24 + 0.16 * i, r.uniform(-0.1, 0.1), r.uniform(0.2, 0.32)
            ball((x, y, z), (0.075, 0.075, 0.05), c)
            ball((x, y - 0.03, z + 0.035), 0.03, YELLOW if c != YELLOW else ORANGE)


def person(skin='#f3bf98', hair='#5a3522', top=BLUE, legs='#3f4c7a', style='short', hat=None, apron=False, carry=None):
    for s in (-1, 1):
        rod((s * 0.12, 0, 0.08), (s * 0.11, 0, 0.42), 0.095, legs)
        ball((s * 0.13, -0.05, 0.07), (0.11, 0.16, 0.08), '#5a3a2a')
    if style == 'long':
        cyl((0, 0, 0.3), 0.33, 0.35, top, 0.2)
    cyl((0, 0, 0.38), 0.21, 0.42, top, 0.17, bevel=0.04)
    if apron:
        box((0, -0.19, 0.32), (0.3, 0.05, 0.4), WHITE, 0.02)
    for s in (-1, 1):
        lift = carry and s < 0
        e = (s * 0.33, -0.16, 0.62) if lift else (s * 0.32, -0.04, 0.47)
        rod((s * 0.17, 0, 0.74), e, 0.075, top, 0.065)
        ball(e, 0.075, skin)
    ball((0, 0, 1.13), (0.36, 0.33, 0.34), skin)
    for s in (-1, 1):
        ball((s * 0.13, -0.315, 1.11), (0.035, 0.03, 0.055), '#2b1f3d')['noink'] = True
        ball((s * 0.215, -0.27, 1.0), (0.055, 0.03, 0.035), '#f08f80')['noink'] = True
        ball((s * 0.36, 0, 1.1), 0.075, skin)
    tube([(0.07 * math.cos(a), -0.315, 1.02 + 0.045 * math.sin(a)) for a in [math.pi * (1.1 + 0.8 * i / 6) for i in range(7)]], 0.012, '#a8443c')['noink'] = True
    ball((0, 0.07, 1.22), (0.385, 0.35, 0.34), hair)
    if hat != 'cap':
        ball((-0.12, -0.2, 1.38), (0.2, 0.15, 0.12), hair)
        ball((0.15, -0.18, 1.38), (0.19, 0.14, 0.11), hair)
    if style == 'long':
        for s in (-1, 1):
            ball((s * 0.33, 0.04, 1.0), (0.12, 0.16, 0.3), hair)
    if style == 'buns':
        for s in (-1, 1):
            ball((s * 0.3, 0.05, 1.5), 0.15, hair)
    if hat == 'chef':
        cyl((0, 0.02, 1.4), 0.27, 0.16, WHITE)
        lump((0, 0.02, 1.68), (0.34, 0.32, 0.2), WHITE, 2, 0.12)
    if hat == 'cap':
        ball((0, 0.08, 1.4), (0.42, 0.42, 0.25), RED)
        ball((0, -0.36, 1.35), (0.25, 0.2, 0.045), '#b8332f')
    if hat == 'straw':
        cyl((0, 0.03, 1.38), 0.55, 0.05, '#f3d27a', bevel=0.02)
        cyl((0, 0.03, 1.4), 0.3, 0.2, '#f3d27a', 0.25, bevel=0.03)
        ring((0, 0.03, 1.45), 0.3, 0.03, RED)
    if carry == 'bread':
        cyl((-0.36, -0.2, 0.5), 0.16, 0.3, '#e9d2a6', 0.19)
        for i in range(3):
            rod((-0.42 + i * 0.07, -0.2, 0.7), (-0.5 + i * 0.12, -0.2, 1.12), 0.06, '#d9953f', 0.045)
    if carry == 'balloon':
        tube([(-0.33, -0.16, 0.62), (-0.42, -0.1, 1.2), (-0.38, -0.1, 1.75)], 0.012, WHITE)
        ball((-0.38, -0.1, 2.08), (0.27, 0.27, 0.33), mat(RED, 'gloss'))


# ---- What there is to find ------------------------------------------------------------------------------------
def clog():
    c = mat('#f3c04a', 'gloss')
    ball((0, 0, 0.17), (0.42, 0.18, 0.17), c)
    ball((0.17, 0, 0.26), (0.24, 0.17, 0.19), c)
    rod((-0.3, 0, 0.2), (-0.48, 0, 0.36), 0.11, c, 0.03)
    ball((0.2, -0.02, 0.4), (0.17, 0.11, 0.07), '#6d3f22')
    ball((-0.14, -0.15, 0.24), 0.055, RED)
    for i in range(5):
        a = math.tau * i / 5
        ball((-0.14 + 0.075 * math.cos(a), -0.14, 0.24 + 0.075 * math.sin(a)), 0.035, WHITE)


def letter():
    with group((0, 0, 0.0), (-22, 0, 0)):
        box((0, 0, 0), (0.78, 0.05, 0.54), WHITE, 0.01)
        for s in (-1, 1):
            rod((s * 0.38, -0.03, 0.52), (0, -0.05, 0.22), 0.016, '#8a86a8')
        ball((0, -0.05, 0.22), (0.085, 0.04, 0.085), RED)


def key():
    c = mat('#f0b62e', 'gloss')
    with group((0, 0, 0.09), (0, 0, 20)):
        ring((-0.3, 0, 0), 0.17, 0.055, c)
        rod((-0.13, 0, 0), (0.46, 0, 0), 0.05, c)
        box((0.4, -0.12, -0.04), (0.09, 0.2, 0.09), c, 0.01)
        box((0.24, -0.1, -0.04), (0.09, 0.15, 0.09), c, 0.01)
        ring((-0.08, 0, 0), 0.055, 0.03, c, (0, 90, 0))


def teapot():
    c, b = mat('#f7f8ff', 'gloss'), '#3567c4'
    ball((0, 0, 0.27), (0.32, 0.29, 0.26), c)
    cyl((0, 0, 0), 0.2, 0.06, b)
    ball((0, 0, 0.5), (0.17, 0.16, 0.06), b)
    ball((0, 0, 0.58), 0.05, c)
    tube([(-0.27, 0, 0.22), (-0.42, 0, 0.27), (-0.48, 0, 0.42), (-0.55, 0, 0.47)], 0.055, c)
    ring((0.32, 0, 0.29), 0.16, 0.04, b, (90, 0, 0))
    for i in range(6):
        a = math.tau * i / 6
        ball((0.1 * math.cos(a), -0.285, 0.25 + 0.1 * math.sin(a)), (0.055, 0.02, 0.055), b)
    ball((0, -0.29, 0.25), 0.04, YELLOW)


def cat():
    c, d = '#f0913a', '#d9702a'
    ball((0, 0.04, 0.27), (0.24, 0.22, 0.29), c)
    ball((0, -0.12, 0.2), (0.13, 0.1, 0.18), CREAM)
    for s in (-1, 1):
        ball((s * 0.1, -0.2, 0.05), (0.07, 0.1, 0.05), CREAM)
        cyl((s * 0.15, -0.02, 0.8), 0.085, 0.17, c, 0.005, seg=4, rot=(0, s * 14, 0))
    ball((0, -0.03, 0.66), (0.25, 0.21, 0.2), c)
    ball((0, -0.2, 0.6), (0.1, 0.06, 0.07), CREAM)
    ball((0, -0.26, 0.63), 0.025, PINK)
    for s in (-1, 1):
        ball((s * 0.1, -0.215, 0.7), (0.03, 0.02, 0.045), '#2b1f3d')['noink'] = True
        for z in (0.35, 0.22):
            ball((s * 0.21, -0.05, z), (0.05, 0.12, 0.02), d)
    for x in (-0.06, 0, 0.06):
        ball((x, -0.1, 0.845 - abs(x) * 0.3), (0.018, 0.08, 0.03), d)
    tube([(0.18, 0.12, 0.08), (0.36, 0.08, 0.1), (0.46, 0.02, 0.24), (0.42, 0, 0.42), (0.48, 0, 0.52)], 0.06, c)


# ---- The ground of the canal corner ---------------------------------------------------------------------------
def ground():
    """Everything flat, in one picture: 22 x 26 screen units, the same numbers as games/nook/src/scenes/canal.js.
    X runs with the screen; Y() turns a distance down the screen into Blender's depth."""
    from kit import SIN
    Y = lambda y: -y / SIN
    def slab(x0, y0, x1, y1, z, m, bevel=0.0, h=0.3):
        cx, cy = (x0 + x1) / 2, (Y(y0) + Y(y1)) / 2
        o = box((0, 0, 0), (1, 1, 1), m, 0)
        for v in o.data.vertices:          # built where it lies, so a pattern runs on from slab to slab
            v.co.x, v.co.y, v.co.z = cx + v.co.x * (x1 - x0), cy + v.co.y * (Y(y0) - Y(y1)), z - h + v.co.z * h
        if bevel:
            b = o.modifiers.new('b', 'BEVEL')
            b.width, b.segments = bevel, 2
        return o
    grass, brick, tiles, kerb = mat('#86bd58', 'grass'), mat('#cda692', 'brick'), mat('#ecd8b6', 'tiles'), '#cbc3d2'
    slab(-2, -4, 24, 21, -0.12, grass)
    slab(-2, 24.6, 24, 30, -0.12, grass)
    slab(-2, 6.2, 24, 9.2, 0.0, tiles)
    slab(-2, 9.2, 24, 12.2, -0.05, brick)['same'] = 1
    slab(14.6, 12.2, 17.8, 30, -0.05, brick)['same'] = 1
    slab(-2, 12.2, 14.6, 21.0, 0.0, tiles)
    slab(-2, 24.6, 14.6, 25.5, 0.0, tiles)
    for n, (x0, y0, x1, y1) in enumerate(((-2, 9.05, 24, 9.25), (-2, 12.15, 14.6, 12.35), (17.8, 12.15, 24, 12.35), (14.45, 12.2, 14.65, 21), (17.75, 12.2, 17.95, 21), (-2, 20.8, 14.6, 21.05), (17.8, 20.8, 24, 21.05),
                           (-2, 24.55, 14.6, 24.8), (17.8, 24.55, 24, 24.8))):
        slab(x0, y0, x1, y1, 0.03 + n * 0.003, kerb, 0.02)
    # a zebra crossing and a drain
    for i in range(6):
        slab(14.85 + i * 0.5, 12.6, 15.1 + i * 0.5, 13.6, -0.035, '#fbf6ea')
    slab(12.6, 11.6, 13.4, 11.95, -0.03, IRON)
    for i in range(5):
        slab(12.7 + i * 0.14, 11.65, 12.76 + i * 0.14, 11.9, -0.02, '#6d7c94')
    # paths in the park
    slab(18.0, 15.7, 24, 16.9, -0.03, mat('#ecd8b6', 'tiles'))
    for i, (x, y) in enumerate(((3.4, 11.3), (9.0, 10.0), (19.2, 10.7), (16.4, 19.4))):       # drain covers
        cyl((x, Y(y), -0.05), 0.42, 0.03, '#8a93a8')
        cyl((x, Y(y), -0.03), 0.32, 0.02, '#76809a')
    for i, (x, y) in enumerate(((0, 0), (1, 0), (2, 0.5), (2, -0.5), (3, 0), (4, 0.5), (4, -0.5), (5, 0))):       # chalk: hopscotch
        c = [PINK, YELLOW, TEAL][i % 3]
        for a, b in (((-0.27, -0.27), (0.27, -0.27)), ((0.27, -0.27), (0.27, 0.27)), ((0.27, 0.27), (-0.27, 0.27)), ((-0.27, 0.27), (-0.27, -0.27))):
            rod((6.6 + x * 0.56 + a[0], Y(10.55) + y * 0.56 + a[1], -0.05), (6.6 + x * 0.56 + b[0], Y(10.55) + y * 0.56 + b[1], -0.05), 0.022, c)['noink'] = True
    # the canal: water a metre down, brick walls
    slab(-2, 20, 24, 27, -1.0, mat('#4fb3dd', 'water'))
    wall = '#b56a55'
    box((11, Y(21.0) + 0.23, -1.3), (26, 0.5, 1.1), wall, 0)
    for i in range(4):
        for k in range(30):
            box((-1.7 + k * 0.92 + (i % 2) * 0.46, Y(21.0) - 0.03, -0.98 + i * 0.24), (0.86, 0.03, 0.2), shade(wall, 1.06 if (k * 7 + i * 3) % 5 else 0.9), 0.02)['noink'] = True
    for x in (3.2, 9.4, 20.6):
        ring((x, Y(21.0) - 0.06, -0.5), 0.13, 0.03, IRON, (90, 0, 0))
    slab(-2, 24.6, 24, 25.2, -0.02, kerb, 0, 1.2)
    # the bridge: the street goes on over the water, between two low walls
    slab(14.6, 20.7, 17.8, 25.0, -0.048, brick, 0, 0.35)['same'] = 1
    for x in (14.45, 17.95):
        slab(x - 0.2, 20.7, x + 0.2, 24.95, 0.5, '#d9a06a', 0.03, 0.9)
        slab(x - 0.27, 20.65, x + 0.27, 25.0, 0.6, '#f1e4c8', 0.03, 0.12)
