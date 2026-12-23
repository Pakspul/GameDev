"""The objects of Nook & Cranny's canal corner, one function each (docs/HIDDEN-OBJECTS.md, "The kit").
Built from the parts in kit.py; art.py renders them."""
import math
import random

import kit
from kit import E, S, T, ball, box, cyl, group, leaves, lump, mat, prism, quad, ring, rod, sculpt, text, tube

WOOD, WOOD2, DARKWOOD = '#c98a4b', '#e0a964', '#8a5530'
IRON, STEEL, WHITE, CREAM = '#3f4c66', '#a9b8cc', '#fbf6ea', '#f6e3bd'
GREEN, LEAF, LEAF2 = '#2f8f57', '#4fa83a', '#6dbb3c'
RED, ORANGE, YELLOW, BLUE, TEAL, PINK, PURPLE = '#e2473f', '#f08a34', '#f9c738', '#3f7fd6', '#2fa6a0', '#f287a6', '#8c67c9'
GLASS = '#8fd3ea'


kit.WOODS.update((WOOD, WOOD2, DARKWOOD))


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
    leaves((0, 0.1, 2.75), (1.15, 1.05, 1.05), c, seed)
    for i in range(7):
        a = math.tau * i / 7 + r.random() * 0.5
        leaves((0.85 * math.cos(a), 0.7 * math.sin(a), 2.3 + r.random() * 0.8), 0.6 + r.random() * 0.2, c, seed + i + 2)
    leaves((-0.1, -0.2, 3.5), 0.72, c, seed + 9)


def eye(at, r=0.03):
    """A dark eye with a glint: that's what makes a thing alive."""
    x, y, z = at
    ball(at, (r, r * 0.7, r * 1.25), '#241a33', 16)['noink'] = True
    ball((x - r * 0.25, y - r * 0.62, z + r * 0.62), r * 0.27, WHITE, 12)['noink'] = True


def duck():
    y, d = '#ffcf33', '#f0a818'
    sculpt([
        E((0.02, 0, 0.19), (0.30, 0.22, 0.19), y), E((-0.13, 0, 0.23), (0.17, 0.18, 0.17), y),
        T([(0.18, 0, 0.26), (0.33, 0, 0.36), (0.38, 0, 0.45)], [0.13, 0.07, 0.015], y, 0.1),
        E((-0.17, 0, 0.49), (0.175, 0.165, 0.165), y, 0.12),
        T([(-0.12, -0.05, 0.63), (-0.08, -0.05, 0.70), (-0.02, -0.05, 0.71)], [0.04, 0.025, 0.008], y, 0.04),
        E((-0.36, -0.03, 0.45), (0.12, 0.10, 0.034), '#f58a1f', 0.025), E((-0.34, -0.03, 0.42), (0.09, 0.08, 0.025), '#d96a12', 0.01),
        E((0.05, -0.17, 0.25), (0.17, 0.09, 0.115), y, 0.03), T([(0.10, -0.2, 0.27), (0.26, -0.19, 0.33)], [0.08, 0.012], y, 0.03)],
        paint=[E((0.02, 0, 0.0), (0.4, 0.4, 0.075), d), S([(-0.05, 0.21), (0.06, 0.16), (0.19, 0.22)], 0.011, '#b97712'), S([(0.02, 0.27), (0.11, 0.23), (0.21, 0.29)], 0.009, '#cf8c18'),
               E((-0.24, -0.15, 0.43), (0.05, 0.06, 0.03), '#ff9c4a')], kind='gloss')
    eye((-0.225, -0.15, 0.535), 0.034)


def house(wall='#c9573f', trim=WHITE, door='#2f6f57', gable='step', roof='#6f5a7a', w=3.4, h=4.2, seed=0):
    d = 2.6
    top = {
        'step': [(w / 2, h)] + [p for i in range(4) for p in ((w / 2 - 0.42 * i, h + 0.5 * (i + 0.6)), (w / 2 - 0.42 * (i + 1), h + 0.5 * (i + 0.6)))],
        'bell': [(w / 2, h), (w / 2 - 0.12, h + 0.35), (w / 2 - 0.55, h + 0.7), (w / 2 - 0.85, h + 1.3), (0.55, h + 1.75), (0.5, h + 2.0)],
        'spout': [(w / 2, h), (0.45, h + 1.6), (0.45, h + 2.0)],
    }[gable]
    out = [(-w / 2, 0), (w / 2, 0)] + top + [(-x, z) for x, z in top[::-1]]
    prism(out, 0.32, mat(wall, 'wall'), (0, -d / 2, 0), bevel=0.02)
    # the pale stone along the top of the gable
    ridge = top + [(-x, z) for x, z in top[::-1]]
    for (x0, z0), (x1, z1) in zip(ridge, ridge[1:]):
        if abs(x1 - x0) > 0.1:
            L, a = math.hypot(x1 - x0, z1 - z0), math.atan2(z1 - z0, x1 - x0)
            box(((x0 + x1) / 2, -d / 2 + 0.15, (z0 + z1) / 2 - 0.02), (L + 0.1, 0.46, 0.13), trim, 0.02, (0, -math.degrees(a) + (180 if x1 < x0 else 0), 0))
    box((0, 0.1, 0), (w - 0.1, d - 0.2, h), wall, 0.02)
    # the roof behind it, tiled in rows
    rz, half = 1.75, w / 2 + 0.05
    for s in (-1, 1):
        for i in range(5):
            f0, f1 = i / 5, (i + 1.12) / 5
            quad([(s * half * (1 - f0), -d / 2 + 0.3, h + rz * f0 + 0.03 * 1), (s * half * (1 - f0), d / 2, h + rz * f0 + 0.03),
                  (s * half * (1 - f1), d / 2, h + rz * f1 + 0.0), (s * half * (1 - f1), -d / 2 + 0.3, h + rz * f1)][::s], mat(roof, 'rooftile'), 0.07)['same'] = 5 + s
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
                leaves((bx, f - 0.2, z + 0.26), 0.12, LEAF, i)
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
    leaves((0, 0, 0.72), 0.42, LEAF, seed)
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
        leaves((x, 0, 0.55), 0.27, LEAF2, i + seed)
    for i in range(n * 3):
        x, y = r.uniform(-w / 2 + 0.05, w / 2 - 0.05), r.uniform(-0.25, 0.1)
        ball((x, y, 0.78 - abs(y) * 0.5), 0.085, c if i % 3 else WHITE)


def bush(seed=4, c=LEAF2, r=0.75):
    leaves((0, 0, r * 0.7), (r, r * 0.8, r * 0.85), c, seed)
    leaves((r * 0.75, 0.05, r * 0.45), r * 0.6, c, seed + 1)
    leaves((-r * 0.75, 0, r * 0.5), r * 0.62, c, seed + 2)


def hedge(w=2.4):
    box((0, 0, 0), (w, 0.6, 0.12), '#7c5a3c', 0.02)
    n = int(w / 0.42)
    for row, z in enumerate((0.32, 0.72)):
        for i in range(n):
            leaves((-w / 2 + w * (i + 0.5) / n, 0, z), (0.31, 0.36, 0.3), '#3f9a3c', i + row * 9)


def cypress(seed=1):
    cyl((0, 0, 0), 0.12, 0.4, '#8a5f3e')
    for i, (z, r) in enumerate(((0.7, 0.62), (1.3, 0.62), (1.9, 0.54), (2.5, 0.42), (3.0, 0.28), (3.4, 0.15))):
        leaves((0, 0, z), (r, r, 0.55), '#3c9447', seed + i)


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
        leaves((0, 0, 0), 0.3, LEAF, 3)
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
    c, d = '#e6cfa0', '#c4a56c'
    folds = [S([(x * 0.25, 0.60), (x * 0.7, 0.47), (x, 0.33)], [0.012, 0.009, 0.003], d) for x in (-0.24, -0.12, 0.03, 0.17, 0.27)]
    sculpt([E((0, 0, 0.27), (0.40, 0.32, 0.27), c), E((-0.12, -0.05, 0.16), (0.28, 0.26, 0.16), c, 0.1), E((0.16, -0.05, 0.17), (0.26, 0.25, 0.17), c, 0.1), T([(0, 0, 0.45), (0, 0, 0.64)], [0.24, 0.125], c, 0.14)],
           paint=folds + [S([(-0.09, 0.31), (0.09, 0.31), (0.09, 0.18), (-0.09, 0.18), (-0.09, 0.31)], 0.008, '#8a6332'), S([(-0.04, 0.245), (0.04, 0.245)], 0.03, '#c98a4b')])
    ring((0, 0, 0.65), 0.125, 0.032, RED)
    sculpt([T([(0, 0, 0.66), (0, 0, 0.74)], [0.11, 0.15], c)] + [E((0.16 * math.cos(a), 0.16 * math.sin(a), 0.80), (0.075, 0.075, 0.08), c, 0.05) for a in [math.tau * i / 7 for i in range(7)]], paint=[E((0, 0, 0.88), (0.13, 0.12, 0.09), '#a98850')])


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
    w, wing, sh, line = '#e9e8ee', '#d6daea', '#bcc4e0', '#5c668f'
    # feathers: long ones towards the tail, short ones like scales in front
    edge = [S([(-0.27, 0.36), (-0.26, 0.24), (-0.16, 0.15), (0.02, 0.115), (0.20, 0.13)], [0.005, 0.011, 0.012, 0.011, 0.005], line)]
    long = [S([(x, z), (x + 0.20, z + 0.035), (x + 0.36, z + 0.12)], [0.005, 0.011, 0.007], line) for x, z in ((0.08, 0.175), (0.11, 0.245), (0.15, 0.315))]
    scale = [S([(x - 0.045, z + 0.02), (x, z - 0.012), (x + 0.045, z + 0.02)], [0.004, 0.010, 0.004], line) for x, z in ((-0.17, 0.225), (-0.07, 0.20), (-0.12, 0.29), (-0.02, 0.265), (0.03, 0.205))]
    sculpt([
        E((0.04, 0, 0.18), (0.44, 0.26, 0.21), w), E((-0.24, 0, 0.22), (0.20, 0.19, 0.19), w, 0.12),
        T([(0.30, 0, 0.28), (0.50, 0, 0.38), (0.63, 0, 0.50)], [0.17, 0.09, 0.012], w, 0.1),
        T([(-0.30, 0, 0.22), (-0.47, 0, 0.40), (-0.50, 0, 0.62), (-0.40, 0, 0.82), (-0.36, 0, 0.98), (-0.44, 0, 1.08)], [0.16, 0.10, 0.068, 0.060, 0.062, 0.075], w, 0.10),
        E((-0.48, 0, 1.07), (0.115, 0.088, 0.085), w, 0.05),
        T([(-0.56, -0.01, 1.05), (-0.66, -0.02, 1.0), (-0.77, -0.02, 0.97)], [0.052, 0.036, 0.020], '#f58a1f', 0.02),
        # the folded wing, in three rows of feathers
        E((-0.02, -0.18, 0.28), (0.25, 0.11, 0.17), wing, 0.03, (0, 12, 0)),
        T([(0.0, -0.20, 0.38), (0.30, -0.18, 0.44), (0.58, -0.12, 0.57)], [0.11, 0.085, 0.012], wing, 0.03),
        T([(0.0, -0.23, 0.30), (0.30, -0.22, 0.33), (0.56, -0.16, 0.44)], [0.11, 0.075, 0.012], wing, 0.012),
        T([(-0.02, -0.24, 0.22), (0.24, -0.24, 0.23), (0.48, -0.19, 0.31)], [0.10, 0.065, 0.012], wing, 0.012)],
        paint=[E((-0.565, -0.02, 1.06), (0.05, 0.12, 0.05), '#241a33'), T([(-0.55, -0.08, 1.075), (-0.50, -0.09, 1.085)], [0.018, 0.012], '#241a33'), S([(-0.60, 1.005), (-0.74, 0.965)], 0.007, '#b85a10'),
               E((0.05, 0, 0.0), (0.7, 0.5, 0.085), sh)] + edge + long + scale, step=0.008)
    eye((-0.495, -0.083, 1.10), 0.020)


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
        leaves((x, -0.75, 0.24), 0.27, '#8fcf4a', int(x * 9) + 9)


def gull():
    w, g = '#fdfaf2', '#8fa2c0'
    for x in (-0.04, 0.07):
        rod((x, 0, 0), (x, 0, 0.18), 0.017, ORANGE)
        ball((x - 0.03, -0.01, 0.015), (0.06, 0.045, 0.015), ORANGE)
    sculpt([
        E((0.02, 0, 0.27), (0.24, 0.14, 0.125), w), E((-0.12, 0, 0.33), (0.12, 0.12, 0.13), w, 0.1), E((-0.19, 0, 0.46), (0.112, 0.105, 0.10), w, 0.1),
        T([(0.16, 0, 0.28), (0.36, 0, 0.30)], [0.08, 0.02], w, 0.06),
        T([(-0.02, -0.09, 0.32), (0.18, -0.10, 0.32), (0.44, -0.04, 0.32)], [0.10, 0.075, 0.012], g, 0.012),
        T([(-0.27, 0, 0.45), (-0.36, 0, 0.44), (-0.41, 0, 0.41)], [0.034, 0.024, 0.012], '#f9b52e', 0.012)],
        paint=[E((0.40, -0.05, 0.32), (0.12, 0.2, 0.1), '#2b2f45'), E((0.30, -0.12, 0.305), (0.022, 0.1, 0.02), w), S([(0.02, 0.30), (0.12, 0.26), (0.26, 0.29)], 0.007, '#6b7c9d'), E((-0.385, 0, 0.415), (0.022, 0.05, 0.02), RED)], step=0.009)
    eye((-0.22, -0.092, 0.485), 0.02)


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


def person(skin='#f3bf98', hair='#5a3522', top=BLUE, legs='#3f4c7a', style='short', hat=None, apron=False, carry=None, look=None, hc=RED):
    """look: stripes | dots | scarf, something of one's own on the clothes. hat: chef | cap | straw | wool | captain |
    souwester, in colour hc."""
    dk, hd, sk = shade(top, 0.78), shade(hair, 0.68), shade(skin, 0.86)
    shoe = '#6a4230'
    for s in (-1, 1):
        sculpt([T([(s * 0.115, 0, 0.44), (s * 0.12, 0, 0.12)], [0.105, 0.085], legs)], paint=[S([(s * 0.05, 0.15), (s * 0.2, 0.15)], 0.007, shade(legs, 0.7))])
        sculpt([E((s * 0.125, -0.06, 0.075), (0.105, 0.17, 0.085), shoe), E((s * 0.12, 0.03, 0.10), (0.09, 0.10, 0.10), shoe, 0.05)], paint=[E((s * 0.12, -0.05, 0.0), (0.3, 0.4, 0.035), '#e9ddc8'), S([(s * 0.12 - 0.04, 0.12), (s * 0.12 + 0.04, 0.12)], 0.008, WHITE)])
    body = [T([(0, 0, 0.45), (0, 0, 0.62), (0, 0, 0.78)], [0.21, 0.205, 0.155], top), E((0, 0.0, 0.42), (0.225, 0.19, 0.09), top, 0.06)]
    pt = [S([(-0.09, 0.80), (0, 0.745), (0.09, 0.80)], 0.016, dk), S([(-0.2, 0.40), (0, 0.375), (0.2, 0.40)], 0.012, dk)]
    if style == 'long':          # a dress
        body = [T([(0, 0, 0.36), (0, 0, 0.58), (0, 0, 0.78)], [0.30, 0.21, 0.15], top), E((0, 0, 0.33), (0.32, 0.29, 0.07), top, 0.05)]
        pt = [S([(-0.09, 0.80), (0, 0.745), (0.09, 0.80)], 0.022, WHITE), S([(-0.32, 0.33), (0, 0.27), (0.32, 0.33)], 0.02, WHITE)] + [S([(x, 0.52), (x * 1.5, 0.35)], [0.004, 0.011], dk) for x in (-0.13, 0, 0.13)] + [S([(-0.2, 0.60), (0, 0.565), (0.2, 0.60)], 0.018, dk)]
    if look == 'stripes':
        pt += [S([(-0.25, z + 0.02), (0, z), (0.25, z + 0.02)], 0.022, WHITE) for z in (0.46, 0.57, 0.68)]
    if look == 'dots':
        pt += [S([(x, z), (x + 0.001, z)], 0.021, WHITE) for x, z in ((-0.12, 0.65), (0.0, 0.66), (0.12, 0.65), (-0.17, 0.53), (-0.06, 0.55), (0.06, 0.55), (0.17, 0.53), (-0.12, 0.45), (0, 0.45), (0.12, 0.45))]
    if not look and style != 'long':
        pt += [S([(0, z), (0.001, z)], 0.015, WHITE) for z in (0.68, 0.57, 0.46)]
    sculpt(body, paint=pt)
    if look == 'scarf':
        sculpt([E((0, -0.05, 0.79), (0.235, 0.225, 0.075), RED), T([(0.08, -0.17, 0.78), (0.11, -0.21, 0.58)], [0.05, 0.055], RED, 0.03)], paint=[S([(0.05, 0.63), (0.17, 0.63)], 0.012, WHITE), S([(0.05, 0.59), (0.17, 0.59)], 0.008, WHITE)])
    if apron:
        sculpt([E((0, -0.12, 0.47), (0.19, 0.12, 0.20), WHITE)], paint=[S([(-0.09, 0.50), (-0.09, 0.42), (0.09, 0.42), (0.09, 0.50), (-0.09, 0.50)], 0.007, '#a9aecb')])
    for s in (-1, 1):
        lift = carry and s < 0
        e, m = ((s * 0.34, -0.18, 0.60), (s * 0.30, -0.05, 0.62)) if lift else ((s * 0.30, -0.08, 0.44), (s * 0.28, -0.01, 0.60))
        sculpt([T([(s * 0.13, 0, 0.75), m, e], [0.075, 0.078, 0.066], top), E((e[0] + s * 0.01, e[1] - 0.015, e[2] - 0.035), (0.066, 0.066, 0.07), skin, 0.01), E((e[0] - s * 0.05, e[1] - 0.05, e[2] - 0.02), 0.028, skin, 0.03)],
               paint=[E((e[0], e[1], e[2] + 0.03), (0.12, 0.12, 0.014), dk)])
    # the head: ears, cheeks, a small nose
    face = [S([(s * 0.205, 1.035), (s * 0.206, 1.035)], 0.05, '#f39a86') for s in (-1, 1)] + [S([(-0.065, 1.015), (-0.03, 0.985), (0.03, 0.985), (0.065, 1.015)], 0.014, '#a03a38')]
    face += [S([(s * 0.08, 1.245), (s * 0.135, 1.265), (s * 0.185, 1.24)], 0.012, hd) for s in (-1, 1)]
    sculpt([E((0, 0, 1.12), (0.35, 0.315, 0.31), skin), E((0, -0.05, 1.0), (0.28, 0.25, 0.19), skin, 0.12), E((0, -0.32, 1.075), (0.028, 0.022, 0.02), skin, 0.03)] + [E((s * 0.355, 0.0, 1.09), (0.06, 0.05, 0.075), skin, 0.03) for s in (-1, 1)],
           paint=face + [S([(s * 0.365, 1.10), (s * 0.366, 1.08)], 0.022, sk) for s in (-1, 1)])
    for s in (-1, 1):
        eye((s * 0.125, -0.312, 1.135), 0.047)
    # hair: one mop with locks, combed with a few strokes
    z0, zm, r0 = (1.32, 1.27, 0.07) if hat in ('cap', 'straw', 'wool', 'captain', 'souwester') else (1.47, 1.38, 0.10)      # a hat needs room
    lock = lambda x0, x1, z1, y=-0.27, r=r0: T([(x0, -0.10, z0), (x1 * 0.9, y, zm), (x1, y - 0.03, min(z1, zm - 0.07))], [r, r * 0.9, 0.02], hair, 0.05)
    h = [E((0, 0.07, 1.22), (0.385, 0.34, 0.32), hair), lock(0.04, -0.27, 1.23), lock(0.05, -0.13, 1.32), lock(0.05, 0.05, 1.33), lock(0.08, 0.20, 1.30), lock(0.1, 0.32, 1.20, -0.2)]
    st = [S([(0.05, 1.55), (x * 0.6, 1.47), (x, 1.32)], [0.004, 0.009, 0.004], hd) for x in (-0.31, -0.19, -0.04, 0.12, 0.25)]
    if style == 'long':
        h += [T([(s * 0.33, 0.02, 1.25), (s * 0.385, -0.02, 1.0), (s * 0.34, -0.06, 0.80)], [0.11, 0.115, 0.05], hair, 0.08) for s in (-1, 1)] + [E((0, 0.15, 1.0), (0.33, 0.2, 0.28), hair, 0.08)]
        st += [S([(s * 0.38, 1.22), (s * 0.43, 1.02), (s * 0.36, 0.84)], 0.008, hd) for s in (-1, 1)]
    if style == 'short':
        h += [T([(s * 0.35, 0.02, 1.25), (s * 0.37, -0.06, 1.10)], [0.07, 0.015], hair, 0.05) for s in (-1, 1)] + ([] if hat else [T([(0.05, 0.0, 1.5), (0.14, -0.02, 1.62)], [0.07, 0.01], hair, 0.05)])
    sculpt(h, paint=st)
    if style == 'buns':
        for s in (-1, 1):
            sculpt([E((s * 0.31, 0.05, 1.50), 0.145, hair)], paint=[S([(s * 0.31 + 0.09 * math.cos(a), 1.50 + 0.09 * math.sin(a)) for a in [q * 0.5 for q in range(9)]], 0.008, hd)])
            ring((s * 0.24, 0.03, 1.42), 0.075, 0.028, TEAL, (0, s * 45, 0))
    if hat == 'chef':
        cyl((0, 0.02, 1.42), 0.29, 0.15, WHITE, 0.30, bevel=0.02)
        sculpt([E((0, 0.03, 1.66), (0.30, 0.28, 0.14), WHITE)] + [E((0.25 * math.cos(a), 0.03 + 0.22 * math.sin(a), 1.67), (0.15, 0.14, 0.13), WHITE, 0.05) for a in [math.tau * i / 7 + 0.2 for i in range(7)]], paint=[S([(x, 1.57), (x * 1.2, 1.66)], [0.008, 0.003], '#b9bcd6') for x in (-0.18, -0.06, 0.06, 0.18)])
    if hat == 'cap':
        hd2 = shade(hc, 0.8)
        sculpt([E((0, 0.08, 1.40), (0.41, 0.39, 0.22), hc), E((0, -0.30, 1.38), (0.24, 0.20, 0.035), hd2, 0.02), E((0, 0.05, 1.62), 0.035, hd2, 0.02)],
               paint=[S([(0, 1.6), (x, 1.42)], 0.007, hd2) for x in (-0.2, 0, 0.2)] + [S([(0, 1.452), (0.001, 1.45)], 0.055, YELLOW)])
    if hat == 'wool':
        sculpt([E((0, 0.06, 1.42), (0.40, 0.37, 0.25), hc)], cut=[E((0, 0, 1.0), (1, 1, 0.33))], paint=[S([(x, 1.42), (x * 0.6, 1.66)], 0.009, shade(hc, 0.75)) for x in (-0.3, -0.18, -0.06, 0.06, 0.18, 0.3)])
        sculpt([E((0, 0.03, 1.36), (0.42, 0.40, 0.065), WHITE)], paint=[S([(x, 1.31), (x, 1.41)], 0.007, '#c9bcd6') for x in [-0.36 + 0.08 * i for i in range(10)]])
        lump((0, 0.05, 1.72), 0.12, WHITE, 3)
    if hat == 'captain':
        sculpt([E((0, 0.05, 1.50), (0.44, 0.41, 0.10), WHITE), T([(0, 0.05, 1.38), (0, 0.05, 1.46)], [0.36, 0.38], '#2b3f6b', 0.02), E((0, -0.28, 1.36), (0.24, 0.17, 0.03), '#2b1f3d', 0.01)], paint=[S([(0, 1.44), (0.001, 1.42)], 0.045, YELLOW)])
    if hat == 'souwester':
        sculpt([E((0, 0.06, 1.44), (0.37, 0.35, 0.22), hc), E((0, 0.10, 1.36), (0.50, 0.50, 0.04), hc, 0.05)], paint=[S([(-0.5, 1.385), (0.5, 1.385)], 0.012, shade(hc, 0.75))], kind='gloss')
    if hat == 'straw':
        sculpt([E((0, 0.03, 1.40), (0.56, 0.52, 0.035), '#f3d27a'), E((0, 0.05, 1.47), (0.29, 0.27, 0.17), '#f3d27a', 0.05)], paint=[E((0, 0.05, 1.47), (0.4, 0.4, 0.032), RED)] + [S([(-0.5 + i * 0.1, 1.36), (-0.44 + i * 0.1, 1.43)], 0.005, '#c9a048') for i in range(10)])
    if carry == 'bread':
        cyl((-0.36, -0.2, 0.42), 0.15, 0.27, '#d9b574', 0.19)
        for z in (0.48, 0.56, 0.64):
            ring((-0.36, -0.2, z), 0.155 + (z - 0.42) * 0.15, 0.016, '#a97b3c')
        for i in range(3):
            a, b = (-0.42 + i * 0.07, -0.2, 0.62), (-0.52 + i * 0.13, -0.2, 1.06)
            sculpt([T([a, b], [0.062, 0.05], '#dc9a44')], paint=[S([(a[0] + (b[0] - a[0]) * t - 0.045, a[2] + (b[2] - a[2]) * t + 0.03), (a[0] + (b[0] - a[0]) * t + 0.045, a[2] + (b[2] - a[2]) * t - 0.01)], 0.012, '#f7d9a0') for t in (0.45, 0.65, 0.85)])
    if carry == 'balloon':
        tube([(-0.35, -0.19, 0.58), (-0.42, -0.1, 1.2), (-0.38, -0.1, 1.75)], 0.011, WHITE)
        sculpt([E((-0.38, -0.1, 2.10), (0.27, 0.26, 0.30), RED), T([(-0.38, -0.1, 1.86), (-0.38, -0.1, 1.77)], [0.08, 0.03], RED, 0.08)], paint=[S([(-0.50, 2.22), (-0.53, 2.13)], 0.028, '#ffd9d2')], kind='gloss')


# ---- Company for the hidden things: stuff in their colours and shapes ------------------------------------------
def pumpkins(c='#ea8430'):
    for x, y, q in ((-0.26, 0.05, 0.27), (0.24, 0.08, 0.24), (0.0, -0.18, 0.22)):
        n, d = 8, shade(c, 0.72)
        sculpt([E((x + q * 0.42 * math.cos(a), y + q * 0.42 * math.sin(a), q * 0.72), (q * 0.62, q * 0.62, q * 0.72), c, 0.02) for a in [math.tau * i / n for i in range(n)]]
               + [T([(x, y, q * 1.2), (x + 0.02, y, q * 1.55), (x + 0.07, y, q * 1.7)], [0.04, 0.03, 0.025], '#6f8a3a', 0.02)], step=0.013)
    for x, y in ((0.42, -0.12), (-0.42, -0.14)):
        leaves((x, y, 0.06), (0.14, 0.12, 0.07), LEAF, 3)


def vase(at, h, c='#f7f8ff', b='#2f5fc0', lid=False):
    x, y, z = at
    ring_ = [S([(-0.3, h * q), (0.3, h * q)], 0.011, b) for q in (0.12, 0.78)]
    petals = [S([(0.05 * math.cos(a), h * 0.45 + 0.05 * math.sin(a)), (0.03 * math.cos(a), h * 0.45 + 0.03 * math.sin(a))], 0.02, b) for a in [math.tau * i / 6 for i in range(6)]]
    vines = [S([(s * 0.08, h * 0.45), (s * 0.13, h * 0.58), (s * 0.18, h * 0.42)], 0.008, b) for s in (-1, 1)]
    sculpt([T([(0, 0, 0.03), (0, 0, h * 0.45), (0, 0, h * 0.8), (0, 0, h)], [h * 0.22, h * 0.33, h * 0.17, h * 0.21], c, 0.03)], cut=[] if lid else [E((0, 0, h + 0.17), (h * 0.15, h * 0.15, 0.17))],
           paint=ring_ + petals + vines + ([] if lid else [E((0, 0, h + 0.17), (h * 0.155, h * 0.155, 0.2), '#51609a')]), kind='gloss', at=at)
    if lid:
        sculpt([E((0, 0, h + 0.1), (h * 0.24, h * 0.24, 0.07), c), E((0, 0, h + 0.18), 0.04, b, 0.03)], kind='gloss', at=at)


def vases():
    """A little rack of Delft blue."""
    box((0, 0.12, 0), (1.35, 0.4, 0.42), WOOD)
    box((0, -0.22, 0), (1.35, 0.34, 0.12), WOOD2)
    vase((-0.45, 0.12, 0.42), 0.46)
    vase((0.02, 0.12, 0.42), 0.38, lid=True)
    vase((0.45, 0.12, 0.42), 0.50)
    vase((-0.28, -0.22, 0.12), 0.30, lid=True)
    vase((0.24, -0.22, 0.12), 0.33)


def parcels():
    """The post: brown and white parcels with string."""
    for at, size, c, turn in (((-0.2, 0.05, 0), (0.66, 0.5, 0.34), '#dba566', 4), ((0.36, 0.0, 0), (0.42, 0.46, 0.26), WHITE, -6), ((-0.16, 0.04, 0.34), (0.44, 0.36, 0.22), WHITE, -5), ((0.36, -0.02, 0.26), (0.32, 0.3, 0.16), '#cf9552', 7)):
        with group(at, (0, 0, turn)):
            box((0, 0, 0), size, mat(c), 0.02)
            for q in ((size[0] + 0.012, 0.025, size[2] + 0.008), (0.025, size[1] + 0.012, size[2] + 0.008)):
                box((0, 0, 0), q, RED if c == WHITE else '#8a5a34', 0)['noink'] = True
            box((size[0] * 0.24, -size[1] / 2 - 0.004, size[2] * 0.2), (size[0] * 0.3, 0.01, size[2] * 0.32), '#fff6df' if c != WHITE else '#cfd8ee', 0)


def breadcrate():
    box((0, 0, 0), (1.0, 0.7, 0.32), WOOD)
    box((0, 0, 0.3), (0.9, 0.6, 0.03), DARKWOOD, 0)
    g = random.Random(4)
    for i in range(9):
        x, y = -0.33 + 0.33 * (i % 3), -0.2 + 0.2 * (i // 3)
        c, a = ['#e3ac58', '#c98a3f', '#efc47c'][(i * 2 + i // 3) % 3], g.uniform(-0.5, 0.5)
        q = (0.15 * math.cos(a), 0.15 * math.sin(a))
        sculpt([T([(x - q[0], y - q[1], 0.40), (x, y, 0.44), (x + q[0], y + q[1], 0.40)], [0.05, 0.095, 0.05], c)], paint=[T([(x + u - 0.03, y - 0.09, 0.50), (x + u + 0.03, y + 0.09, 0.50)], 0.014, '#fbe3b4') for u in (-0.09, 0, 0.09)], step=0.012)


def can(c=YELLOW):
    """A watering can."""
    sculpt([T([(0, 0, 0.05), (0, 0, 0.36)], [0.2, 0.17], c), T([(-0.12, 0, 0.12), (-0.34, 0, 0.30), (-0.44, 0, 0.48)], [0.06, 0.04, 0.035], c, 0.05), E((-0.46, 0, 0.50), (0.085, 0.085, 0.04), c, 0.02, (0, -40, 0)),
            T([(0.1, 0, 0.42), (0.3, 0, 0.46), (0.36, 0, 0.28), (0.17, 0, 0.14)], 0.03, c, 0.03)], cut=[E((0, 0, 0.55), (0.13, 0.13, 0.14))], paint=[S([(-0.25, 0.12), (0.25, 0.12)], 0.012, shade(c, 0.72))], kind='gloss')


# ---- What there is to find ------------------------------------------------------------------------------------
def clog(c='#eec272', d='#c98f3f', f=RED):
    flower = [S([(-0.17 + 0.05 * math.cos(a), 0.21 + 0.05 * math.sin(a)), (-0.17 + 0.03 * math.cos(a), 0.21 + 0.03 * math.sin(a))], 0.022, WHITE) for a in [math.tau * i / 5 + 0.3 for i in range(5)]]
    sculpt([E((-0.12, 0, 0.14), (0.27, 0.165, 0.14), c), E((0.18, 0, 0.16), (0.25, 0.16, 0.155), c, 0.12), E((0.30, 0, 0.27), (0.12, 0.13, 0.11), c, 0.06),
            T([(-0.28, 0, 0.17), (-0.42, 0, 0.25), (-0.49, 0, 0.36)], [0.11, 0.06, 0.018], c, 0.08), E((0.24, 0, 0.03), (0.13, 0.12, 0.04), d, 0.02), E((-0.12, 0, 0.02), (0.18, 0.13, 0.035), d, 0.02)],
           cut=[E((0.19, 0, 0.36), (0.19, 0.115, 0.23))],
           paint=[E((0.19, 0, 0.35), (0.196, 0.121, 0.235), '#8a5a2c'), S([(-0.17, 0.211), (-0.169, 0.21)], 0.022, f), S([(-0.12, 0.17), (-0.05, 0.15), (0.0, 0.17)], 0.008, GREEN), S([(-0.05, 0.15), (-0.03, 0.185)], [0.018, 0.004], GREEN),
                  S([(-0.38, 0.10), (-0.1, 0.055), (0.2, 0.075), (0.4, 0.10)], 0.006, d), S([(0.05, 0.12), (0.25, 0.13), (0.4, 0.18)], 0.005, d)] + flower, kind='gloss', step=0.009)


def letter(c='#fbf6ea', seal=RED, stamp=BLUE):
    with group((0, 0, 0), (-22, 0, 0)):
        box((0, 0, 0), (0.78, 0.045, 0.54), c, 0.012)
        prism([(-0.385, 0.535), (0.385, 0.535), (0.05, 0.22), (-0.05, 0.22)], 0.012, c, (0, -0.036, 0), bevel=0.004)
        for s in (-1, 1):
            rod((s * 0.375, -0.026, 0.02), (s * 0.10, -0.028, 0.25), 0.006, shade(c, 0.72), seg=6)['noink'] = True
        sculpt([E((0, -0.045, 0.23), (0.075, 0.025, 0.072), seal), E((0.045, -0.045, 0.19), (0.035, 0.022, 0.03), seal, 0.03), E((-0.05, -0.045, 0.205), (0.03, 0.022, 0.03), seal, 0.03)],
               paint=[S([(-0.025, 0.245), (0, 0.215), (0.025, 0.245)], 0.008, shade(seal, 0.65))], step=0.006)


def key(c='#eeb52c', d='#b57a14'):
    m = mat(c, 'gloss')
    with group((0, 0, 0.07), (0, 0, 20)):
        for a in (90, 210, 330):
            ring((-0.30 + 0.105 * math.cos(math.radians(a + 90)), 0.105 * math.sin(math.radians(a + 90)), 0), 0.09, 0.035, m)['same'] = 1
        for x, r in ((-0.14, 0.07), (-0.08, 0.055), (0.46, 0.055)):
            ring((x, 0, 0), r * 0.75, 0.028, m, (0, 90, 0))
        rod((-0.16, 0, 0), (0.48, 0, 0), 0.042, m)['same'] = 1
        box((0.40, -0.13, -0.035), (0.10, 0.22, 0.07), m, 0.012)['same'] = 1
        box((0.27, -0.10, -0.035), (0.08, 0.16, 0.07), m, 0.012)['same'] = 1
        box((0.40, -0.17, -0.036), (0.035, 0.06, 0.075), d, 0)


def teapot(c='#f7f8ff', b='#2f5fc0'):
    leaf = lambda x, z, a, L=0.075: S([(x, z), (x + L * math.cos(a), z + L * math.sin(a))], [0.022, 0.004], b)
    deco = [S([(0.075 * math.cos(a), 0.27 + 0.075 * math.sin(a)), (0.045 * math.cos(a), 0.27 + 0.045 * math.sin(a))], 0.027, b) for a in [math.tau * i / 6 for i in range(6)]]
    deco += [S([(0, 0.271), (0.001, 0.27)], 0.026, YELLOW)]
    for s in (-1, 1):
        deco += [S([(s * 0.12, 0.27), (s * 0.20, 0.33), (s * 0.26, 0.29)], 0.007, b), leaf(s * 0.17, 0.31, math.pi / 2 - s * 0.6), leaf(s * 0.17, 0.30, -math.pi / 2 + s * 0.5), leaf(s * 0.23, 0.31, math.pi / 2)]
    sculpt([E((0, 0, 0.25), (0.33, 0.30, 0.235), c), E((0, 0, 0.03), (0.21, 0.19, 0.04), c, 0.05),
            T([(-0.24, 0, 0.18), (-0.40, 0, 0.23), (-0.47, 0, 0.37), (-0.56, 0, 0.47)], [0.10, 0.065, 0.045, 0.034], c, 0.06),
            T([(0.24, 0, 0.38), (0.42, 0, 0.43), (0.51, 0, 0.31), (0.42, 0, 0.17), (0.26, 0, 0.15)], 0.036, c, 0.04)],
           paint=deco + [E((-0.56, 0, 0.475), (0.05, 0.1, 0.035), b), E((0, 0, 0.0), (0.5, 0.5, 0.045), b), E((0.50, 0, 0.32), (0.06, 0.1, 0.10), b)], kind='gloss', step=0.009)
    sculpt([E((0, 0, 0.465), (0.19, 0.18, 0.055), c), E((0, 0, 0.56), (0.05, 0.05, 0.045), b, 0.03)], paint=[E((0, 0, 0.445), (0.3, 0.3, 0.016), b)], kind='gloss', step=0.009)


def cat(c='#f0913a', d='#c9601f', w='#fff1d8', nose=PINK):
    legs = []
    for s in (-1, 1):
        legs += [T([(s * 0.10, -0.12, 0.30), (s * 0.095, -0.19, 0.06)], [0.075, 0.06], c, 0.03), E((s * 0.095, -0.23, 0.05), (0.07, 0.09, 0.052), w, 0.02),
                 E((s * 0.20, -0.02, 0.13), (0.11, 0.17, 0.13), c, 0.04), E((s * 0.21, -0.15, 0.04), (0.07, 0.09, 0.042), w, 0.02)]
    head = []
    for s in (-1, 1):
        head += [T([(s * 0.13, -0.02, 0.80), (s * 0.19, -0.03, 0.97)], [0.085, 0.012], c, 0.035), E((s * 0.045, -0.21, 0.645), (0.062, 0.055, 0.045), w, 0.02)]
    stripes = [S([(x, 0.92), (x * 0.8, 0.80)], [0.022, 0.006], d) for x in (-0.075, 0, 0.075)]
    for s in (-1, 1):
        stripes += [S([(s * 0.29, z), (s * 0.17, z - 0.015)], [0.02, 0.004], d) for z in (0.72, 0.655)] + [S([(s * 0.30, z), (s * 0.15, z + 0.02)], [0.024, 0.005], d) for z in (0.42, 0.33, 0.22)]
        stripes += [E((s * 0.165, -0.10, 0.87), (0.035, 0.09, 0.055), '#f7a9a0')]
        stripes += [S([(s * 0.10 + q, 0.075), (s * 0.10 + q, 0.035)], 0.006, '#b98a6a') for q in (-0.022, 0.022)]
    tail = [(0.16, 0.10, 0.09), (0.34, 0.06, 0.09), (0.44, 0.0, 0.20), (0.42, 0.0, 0.36), (0.46, 0.0, 0.50)]
    sculpt([T(tail, [0.07, 0.068, 0.062, 0.058, 0.045], c)], paint=[E(p, (0.10, 0.2, 0.026), d, rot=(0, r, 0)) for p, r in (((0.44, 0, 0.24), 0), ((0.42, 0, 0.35), 0), ((0.30, 0, 0.09), 90))] + [E((0.47, 0, 0.52), (0.09, 0.2, 0.06), w)], step=0.009)
    sculpt([E((0, 0.03, 0.26), (0.21, 0.19, 0.27), c), E((0, -0.09, 0.33), (0.13, 0.12, 0.17), c, 0.08)] + legs, paint=[E((0, -0.17, 0.33), (0.095, 0.2, 0.15), w)] + stripes, step=0.009)
    sculpt([E((0, -0.03, 0.68), (0.255, 0.205, 0.195), c), E((0, -0.10, 0.63), (0.20, 0.13, 0.12), c, 0.06)] + head,
           paint=stripes + [E((0, -0.27, 0.69), (0.024, 0.06, 0.017), nose), S([(-0.045, 0.632), (-0.02, 0.622), (0, 0.645), (0.02, 0.622), (0.045, 0.632)], 0.0065, '#5a3a3a')], step=0.009)
    for s in (-1, 1):
        eye((s * 0.105, -0.215, 0.715), 0.034)


# ---- The ground of the canal corner ---------------------------------------------------------------------------
def ground(winter=False):
    """Everything flat, in one picture: 22 x 26 screen units, the same numbers as games/nook/src/scenes/canal.js.
    X runs with the screen; Y() turns a distance down the screen into Blender's depth."""
    from kit import SIN
    Y = lambda y: -y / SIN
    swap = {} if not winter else {'grass': '#d3def2', 'brick': '#b9b7cf', 'tiles': '#cfd6ea', 'ice': '#bfe3f2'}
    def slab(x0, y0, x1, y1, z, m, bevel=0.0, h=0.3):
        cx, cy = (x0 + x1) / 2, (Y(y0) + Y(y1)) / 2
        o = box((0, 0, 0), (1, 1, 1), m, 0)
        for v in o.data.vertices:          # built where it lies, so a pattern runs on from slab to slab
            v.co.x, v.co.y, v.co.z = cx + v.co.x * (x1 - x0), cy + v.co.y * (Y(y0) - Y(y1)), z - h + v.co.z * h
        if bevel:
            b = o.modifiers.new('b', 'BEVEL')
            b.width, b.segments = bevel, 2
        return o
    grass, brick, tiles, kerb = mat(swap.get('grass', '#86bd58'), 'grass'), mat(swap.get('brick', '#cda692'), 'brick'), mat(swap.get('tiles', '#ecd8b6'), 'tiles'), '#e6e6f3' if winter else '#cbc3d2'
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
    slab(18.0, 15.7, 24, 16.9, -0.03, mat(swap.get('tiles', '#ecd8b6'), 'tiles'))
    for i, (x, y) in enumerate(((3.4, 11.3), (9.0, 10.0), (19.2, 10.7), (16.4, 19.4))):       # drain covers
        cyl((x, Y(y), -0.05), 0.42, 0.03, '#8a93a8')
        cyl((x, Y(y), -0.03), 0.32, 0.02, '#76809a')
    for i, (x, y) in enumerate(() if winter else ((0, 0), (1, 0), (2, 0.5), (2, -0.5), (3, 0), (4, 0.5), (4, -0.5), (5, 0))):       # chalk: hopscotch
        c = [PINK, YELLOW, TEAL][i % 3]
        for a, b in (((-0.27, -0.27), (0.27, -0.27)), ((0.27, -0.27), (0.27, 0.27)), ((0.27, 0.27), (-0.27, 0.27)), ((-0.27, 0.27), (-0.27, -0.27))):
            rod((6.6 + x * 0.56 + a[0], Y(10.55) + y * 0.56 + a[1], -0.05), (6.6 + x * 0.56 + b[0], Y(10.55) + y * 0.56 + b[1], -0.05), 0.022, c)['noink'] = True
    # the canal: water a metre down, brick walls
    slab(-2, 20, 24, 27, -1.0, mat('#bfe3f2', 'ice') if winter else mat('#4fb3dd', 'water'))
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
        slab(x - 0.27, 20.65, x + 0.27, 25.0, 0.6, '#f4f8ff' if winter else '#f1e4c8', 0.03, 0.12)
    if winter:          # snow blown against things, and tracks through it
        from places import oval, patch
        g = random.Random(9)
        for i in range(26):
            x, y = g.uniform(0, 22), g.choice([g.uniform(6.6, 8.8), g.uniform(12.8, 20.4), g.uniform(9.6, 11.9)])
            if not 14.2 < x < 18.2 or y < 11.5:
                patch(oval(x, y, g.uniform(0.5, 1.3), g.uniform(0.18, 0.4), 8, 0.2, i), 0.012 + i * 0.001, '#eef3ff', 0.02)['noink'] = True
        for y in (10.2, 10.75):
            slab(-2, y, 24, y + 0.16, -0.04, '#c3bfd6', 0, 0.03)['noink'] = True
        for i in range(9):
            x = g.uniform(-1, 21)
            patch(oval(x, g.choice([21.9, 23.9, 24.2]), g.uniform(0.6, 1.5), 0.16, 8, 0.2, i + 40), -0.985 + i * 0.001, '#eef3ff', 0.012)['noink'] = True
