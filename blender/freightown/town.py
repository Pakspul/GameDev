"""Freightown's town: homes, shops and offices from cottage to skyscraper, the school and the clinic."""
import math

from shapes import Model, box2, grow, rect, ring, squircle, turn


def garden(m, *spots):
    """Trees and bushes: (x, y, height) or, with height 0, a bush."""
    for k, (x, y, h) in enumerate(spots):
        if h:
            m.tree(x, y, h, 'leaf2' if k % 2 else 'leaf', 0.24 + h * 0.1)
        else:
            m.bush(x, y, 0.2 + 0.05 * (k % 2))


def fence(m, x0, x1, y, h=0.28, mat='white', gap=None):
    with m.fine():
        for a, b in ([(x0, gap[0]), (gap[1], x1)] if gap else [(x0, x1)]):
            m[mat].box((a, y - 0.02, h * 0.55), (b, y + 0.02, h * 0.75), bev=0)
            n = max(2, int((b - a) / 0.22))
            for k in range(n + 1):
                x = a + (b - a) * k / n
                m[mat].box((x - 0.03, y - 0.03, 0.04), (x + 0.03, y + 0.01, h), bev=0)


# ---- Homes, level 1: six houses ------------------------------------------------------------------------------
def houses():
    m = Model('house_a')                          # a cottage with a dormer and a porch
    m.base(3.8, 'lawn')
    m.path(-0.65, -1.88, -0.25, -0.95)
    w = box2(-1.25, -0.9, 1.05, 1.0)
    m.wall('cream', w, 0, 1.15, cap=False)
    m.gable('paint', -1.25, 1.05, -0.9, 1.0, 1.15, 1.05, over=0.2, wall='cream')
    m.wall('cream', box2(0.12, -1.35, 1.05, -0.8), 0, 1.1, cap=False)
    m.gable('paint', 0.12, 1.05, -1.35, 0.1, 1.1, 0.72, over=0.14, along='y', wall='cream')
    m.wall('white', box2(-0.95, -0.72, -0.35, 0.2), 1.3, 1.72, cap=False)
    m.gable('paint', -0.95, -0.35, -0.72, 0.2, 1.72, 0.3, over=0.07, thick=0.07, along='y', wall='white')
    m.window((-0.82, -0.72), (-0.48, -0.72), 1.4, 0.34)
    m.stack(-0.85, 0.4, 1.6, 0.85)
    m.door(-0.45, -0.9, arch=True, mat='teal')
    m.window((0.33, -1.35), (0.84, -1.35), 0.4, 0.5)
    m.window((0.46, -1.35), (0.72, -1.35), 1.2, 0.32, arch=True, sill=None)
    m.rows(w, [0.42], 0.42, 0.46, 0.35, sides=(1, 2, 3))
    m.window((-1.12, -0.9), (-0.82, -0.9), 0.42, 0.46)
    m.pots(0.3, 0.86, -1.36, 0.26)
    m['white'].box((-0.86, -1.32, 0.98), (-0.06, -0.9, 1.05), bev=0)
    with m.fine():
        m['white'].cyl((-0.8, -1.26, 0.5), 0.035, 0.96, seg=5).cyl((-0.12, -1.26, 0.5), 0.035, 0.96, seg=5)
    fence(m, -1.82, 1.82, -1.82, gap=(-0.75, -0.15))
    garden(m, (1.45, 1.3, 1.7), (-1.5, 1.45, 1.3), (-1.5, -1.45, 0), (1.45, -1.5, 0), (1.55, 0.2, 0))
    m.flowers([(-1.1, -1.5), (-0.9, -1.62), (0.2, -1.6), (0.45, -1.58), (0.7, -1.6), (1.0, -1.6)])
    m.done()

    m = Model('house_b')                          # a villa with a round turret
    m.base(3.8, 'lawn')
    m.path(0.0, -1.88, 0.4, -0.7)
    w = box2(-0.95, -0.7, 1.35, 1.1)
    m.wall('paint', w, 0, 1.95, cap=False)
    m.band('white', w, 1.0, 0.07, 0.03)
    m.hip('slate', -0.95, -0.7, 1.35, 1.1, 1.95, 0.95, 0.2)
    t = ring(0.62, 12, -0.85, -0.65)
    m.wall('paint', t, 0, 2.35, cap=False)
    m.band('white', t, 1.0, 0.07, 0.03), m.band('white', t, 2.26, 0.12, 0.09)
    m['slate'].cyl((-0.85, -0.65, 2.95), 0.76, 1.15, r2=0.02, seg=12)
    m['gold'].blob((-0.85, -0.65, 3.56), (0.07, 0.07, 0.1), seg=6, rings=4)
    for k in (6, 7, 8, 9, 10):
        a, b = t[k], t[(k + 1) % 12]
        if k % 2 == 0:
            m.glaze([a, b], 0.4, 0.88, u=0.12, skip=(1,)), m.glaze([a, b], 1.35, 1.95, u=0.12, skip=(1,))
    m.door(0.2, -0.7, 0.36, mat='red')
    m.balcony((-0.1, -0.7), (0.5, -0.7), 1.0, 0.42, 'white')
    m.window((0.7, -0.7), (1.12, -0.7), 0.4, 0.48), m.window((0.0, -0.7), (0.4, -0.7), 1.12, 0.62), m.window((0.72, -0.7), (1.1, -0.7), 1.3, 0.45)
    m.rows(w, [0.4, 1.3], 0.4, 0.46, 0.4, sides=(1, 2, 3))
    m.stack(0.9, 0.5, 2.3, 0.75)
    garden(m, (-1.5, 1.4, 1.6), (1.55, -1.45, 1.2), (0.95, -1.05, 0), (1.3, -1.0, 0), (-1.55, 0.4, 0), (0.1, 1.55, 0))
    m['hedge'].box((-1.84, -1.84, 0), (-0.1, -1.62, 0.34), bev=0.06).box((0.5, -1.84, 0), (1.2, -1.62, 0.34), bev=0.06)
    m.done()

    m = Model('house_c')                          # modern: round corners, a terrace on top, a pool
    m.base(3.8, 'lawn')
    lo, hi = box2(-1.45, -0.55, 1.35, 0.95, 0.35), box2(-0.25, -0.85, 1.6, 1.05, 0.42)
    m.wall('white', lo, 0, 1.0), m.flat(lo, 1.0, 'white', 'wood', 0.1)
    m.wall('paint', hi, 1.0, 1.95, cap=False), m.flat(hi, 1.95, 'white', 'concreteDark', 0.12)
    m.raw('paint').face([(*p, 1.0) for p in reversed(hi)])
    m.glaze(box2(-1.45, -0.55, 0.9, 0.95, 0.35), 0.16, 0.84, skip=(0, 1, 2, 3, 4, 5, 6, 7, 8))
    m.window((-1.1, -0.55), (-0.45, -0.55), 0.12, 0.76), m.window((0.45, -0.55), (1.0, -0.55), 0.12, 0.76)
    m.glaze(hi, 1.22, 1.72, u=0.0, skip=(4, 5, 6, 7, 8, 9))
    m.quad('wood', (-0.35, -0.55), (0.25, -0.55), 0.04, 1.0, 0.03), m.door(0.0, -0.58, 0.3, 0.76, 'dark', None)
    m.path(-0.2, -1.88, 0.2, -0.6)
    m.raw('pathway').face([(*p, 0.09) for p in box2(-1.65, 1.1, 0.7, 1.82, 0.2)]), m.raw('water').face([(*p, 0.11) for p in rect(1.9, 0.46, 0.2, 3, -0.5, 1.46)])
    with m.fine():
        m.quad('glass', (-1.38, -0.5), (-0.3, -0.5), 1.1, 1.36, 0.0)
        for x in (1.0, 1.35):
            m['orange'].box((x - 0.1, 1.2, 0.1), (x + 0.1, 1.7, 0.18), bev=0.02)
    m['teal'].cyl((-0.95, 0.35, 1.75), 0.5, 0.2, r2=0.03, seg=10), m['white'].cyl((-0.95, 0.35, 1.35), 0.025, 0.75, seg=5)
    garden(m, (-1.35, -1.35, 1.5), (1.5, 1.5, 1.2), (1.4, -1.4, 0), (1.05, -1.5, 0), (-1.65, 0.3, 0))
    m.done()

    m = Model('house_d')                          # a barn house under one round roof
    m.base(3.8, 'lawn')
    m.path(-0.25, -1.88, 0.25, -1.1, mat='stone')
    m.vault('paint', -1.15, -1.1, 1.15, 1.2, 0.75, 1.5, 'y', 10)
    m.wall('wood', box2(-1.05, -0.95, 1.05, 1.05), 0, 0.8, cap=False)
    m.vault('wood', -1.05, -0.95, 1.05, 1.05, 0.75, 1.38, 'y', 10, end='wood')
    m.vault('paint', -1.13, -1.1, 1.13, 1.2, 0.72, 1.46, 'y', 10)
    m.window((-0.62, -0.95), (0.62, -0.95), 1.05, 0.86, arch=True, frame='dark', sill=None)
    m.door(0, -0.95, 0.42, 0.8, 'dark'), m.window((-0.85, -0.95), (-0.42, -0.95), 0.25, 0.6, 'dark'), m.window((0.42, -0.95), (0.85, -0.95), 0.25, 0.6, 'dark')
    m.window((0.5, 1.05), (-0.5, 1.05), 0.95, 0.7, arch=True, frame='dark', sill=None), m.windows('l', -1.05, [-0.45, 0.45], [0.2], 0.5, 0.42, frame='dark'), m.windows('r', 1.05, [-0.45, 0.45], [0.2], 0.5, 0.42, frame='dark')
    m['steelDark'].cyl((0.55, 0.4, 2.35), 0.07, 0.6, seg=7)
    m['wood'].box((-1.2, -1.45, 0.0), (1.2, -0.95, 0.09), bev=0)
    garden(m, (-1.5, 1.4, 1.8), (1.5, 1.45, 1.4), (1.55, -1.3, 1.1), (-1.5, -1.5, 0), (-1.1, -1.6, 0), (0.9, -1.62, 0))
    m.flowers([(-0.8, -1.6), (-0.6, -1.66), (0.5, -1.62)])
    m.done()

    m = Model('house_e')                          # a bungalow round a terrace, under low hips
    m.base(3.8, 'lawn')
    a, b = box2(-1.5, -0.2, 1.5, 1.2), box2(-1.5, -1.3, -0.3, 0.1)
    m.wall('white', a, 0, 0.98, cap=False), m.wall('white', b, 0, 0.98, cap=False)
    m.hip('paint', -1.5, -0.2, 1.5, 1.2, 0.98, 0.75, 0.24), m.hip('paint', -1.5, -1.3, -0.3, 0.7, 0.98, 0.62, 0.24)
    m.window((-1.2, -1.3), (-0.6, -1.3), 0.34, 0.46), m.window((0.35, -0.2), (1.2, -0.2), 0.12, 0.72), m.door(0.02, -0.2, 0.34, 0.78, 'green', None)
    m.rows(a, [0.34], 0.42, 0.44, 0.35, sides=(1, 2, 3))
    m.wall('pathway', box2(-0.3, -1.3, 1.5, -0.2, 0.2), 0.0, 0.1)
    m['wood'].cyl((0.8, -0.8, 0.3), 0.26, 0.05, seg=10), m['white'].cyl((0.8, -0.8, 0.55), 0.025, 1.0, seg=5), m['yellow'].cyl((0.8, -0.8, 1.05), 0.52, 0.22, r2=0.03, seg=8)
    with m.fine():
        for x, y in ((0.4, -0.8), (1.2, -0.8), (0.8, -1.15)):
            m['wood'].box((x - 0.09, y - 0.09, 0.1), (x + 0.09, y + 0.09, 0.26), bev=0)
    m.stack(0.9, 0.6, 1.3, 0.75, mat='stone')
    m.path(0.0, -1.88, 0.35, -1.3)
    m['hedge'].box((0.6, -1.84, 0), (1.84, -1.62, 0.36), bev=0.06).box((-1.84, -1.84, 0), (-0.25, -1.62, 0.36), bev=0.06)
    garden(m, (1.55, 1.55, 1.2), (-1.55, 1.6, 1.3), (1.6, -0.7, 0))
    m.done()

    m = Model('house_f')                          # a farmhouse under a gambrel roof, with shutters
    m.base(3.8, 'lawn')
    m.path(-0.2, -1.88, 0.2, -0.8)
    w = box2(-1.3, -0.75, 1.3, 1.0)
    m.wall('brick', w, 0, 1.05, cap=False)
    prof = [(-0.98, 0.98), (-0.72, 1.85), (0.125, 2.4), (0.97, 1.85), (1.23, 0.98)]
    for (ya, za), (yb, zb) in zip(prof, prof[1:]):
        m.raw('paint').face([(-1.45, ya, za), (1.45, ya, za), (1.45, yb, zb), (-1.45, yb, zb)])
    for x, mat in ((1.3, 'white'), (1.45, 'cream')):
        pts = [(y, z) for y, z in prof] if x > 1.4 else [(-0.75, 1.05), (-0.68, 1.8), (0.125, 2.32), (0.93, 1.8), (1.0, 1.05)]
        if x < 1.4:
            m.raw(mat).face([(x, y, z) for y, z in pts][::1]), m.raw(mat).face([(-x, y, z) for y, z in pts][::-1])
        else:
            for (ya, za), (yb, zb) in zip(pts, pts[1:]):
                for s in (1, -1):
                    q = [(s * x, ya, za - 0.12), (s * x, yb, zb - 0.12), (s * x, yb, zb), (s * x, ya, za)]
                    m.raw(mat).face(q if s > 0 else q[::-1])
    for x in (-0.65, 0.65):
        m.wall('white', box2(x - 0.3, -0.98, x + 0.3, -0.2), 1.15, 1.72, cap=False), m.vault('paint', x - 0.36, -1.04, x + 0.36, 0.0, 1.7, 0.22, 'y', 6, end='white')
        m.window((x - 0.2, -0.98), (x + 0.2, -0.98), 1.24, 0.44)
        m.window((x - 0.22, -0.75), (x + 0.22, -0.75), 0.36, 0.5)
        for s in (-1, 1):
            m.quad('green', (x + s * 0.36 - 0.09, -0.75), (x + s * 0.36 + 0.09, -0.75), 0.33, 0.89, 0.04)
    m.door(0, -0.75, 0.36, 0.82, 'green', arch=True), m.windows('b', 1.0, [-0.8, 0, 0.8], [0.36], 0.42, 0.48), m.windows('l', -1.3, [0.1], [0.36, 1.25], 0.44, 0.46), m.windows('r', 1.3, [0.1], [0.36, 1.25], 0.44, 0.46)
    m.stack(1.05, 0.12, 2.1, 0.62), m.stack(-1.05, 0.12, 2.1, 0.62)
    fence(m, -1.82, 1.82, -1.82, 0.26, 'wood', gap=(-0.3, 0.3))
    garden(m, (1.5, -1.35, 1.3), (-1.5, 1.45, 1.7), (1.45, 1.5, 0), (-1.5, -1.4, 0), (-1.0, -1.15, 0), (1.0, -1.15, 0))
    m.done()


# ---- Homes, level 2: four small blocks --------------------------------------------------------------------------
def gable_front(m, mat, x, w, y, z, kind):
    """The top of a canal house: a stepped, a bell or a neck gable, as a slab with a white rim."""
    h = w / 2
    if kind == 0:
        q = [(-h, 0), (h, 0), (h, 0.22), (h * 0.7, 0.22), (h * 0.7, 0.5), (h * 0.42, 0.5), (h * 0.42, 0.78), (h * 0.18, 0.78), (h * 0.18, 1.0), (-h * 0.18, 1.0), (-h * 0.18, 0.78), (-h * 0.42, 0.78), (-h * 0.42, 0.5), (-h * 0.7, 0.5), (-h * 0.7, 0.22), (-h, 0.22)]
    elif kind == 1:
        s = [(h, 0), (h, 0.14), (h * 0.86, 0.24), (h * 0.62, 0.34), (h * 0.46, 0.54), (h * 0.4, 0.8), (h * 0.26, 0.96)]
        q = s + [(0, 1.04)] + [(-a, b) for a, b in reversed(s)]
    else:
        s = [(h, 0), (h, 0.12), (h * 0.66, 0.2), (h * 0.46, 0.42), (h * 0.46, 0.86)]
        q = s + [(0, 1.14)] + [(-a, b) for a, b in reversed(s)]
    m[mat].prism([(x + a, y, z + b) for a, b in q], (0, 0.16, 0))
    m['white'].prism([(x + a * 1.09, y + 0.03, z - 0.02 + b * 1.06) for a, b in q], (0, 0.1, 0))


def flats():
    m = Model('town_a')                           # canal houses
    m.base(3.9, 'stone')
    for k, (x, w, wall, h, door) in enumerate(((-1.23, 1.2, 'brick', 2.75, 'green'), (0.0, 1.22, 'paint', 3.1, 'navy'), (1.23, 1.2, 'brickDark', 2.6, 'red'))):
        q = box2(x - w / 2, -1.0, x + w / 2, 1.2)
        m.wall(wall, q, 0, h, cap=False)
        m.gable('terracotta' if k == 1 else 'slate', x - w / 2 + 0.03, x + w / 2 - 0.03, -0.95, 1.2, h, 0.78, over=0.0, thick=0.08, along='y', wall=wall)
        gable_front(m, wall, x, w, -1.04, h - 0.02, k)
        m.band('white', q, h - 0.1, 0.09, 0.04)
        zs = [1.12, 1.92] if h < 3 else [1.15, 2.05]
        m.rows([(x - w / 2, -1.0), (x + w / 2, -1.0)], zs, 0.26, 0.58, 0.11, sides=(0,), sill=None), m.window((x - 0.16, -1.04), (x + 0.16, -1.04), h + 0.18, 0.42, arch=(k != 0), sill=None)
        m.door(x - 0.3, -1.0, 0.3, 0.8, door), m.window((x + 0.02, -1.0), (x + 0.46, -1.0), 0.32, 0.56), m.pots(x + 0.02, x + 0.46, -1.02, 0.18, 2)
        m.rows([(x + w / 2, 1.2), (x - w / 2, 1.2)], [0.35] + zs, 0.34, 0.5, 0.2, sides=(0,))
        with m.fine():
            m['woodDark'].box((x - 0.03, -1.42, h + 0.72), (x + 0.03, -0.95, h + 0.78), bev=0)
        m.stack(x + 0.36, 0.5, h + 0.2, 0.7)
    m.windows('l', -1.83, [-0.4, 0.6], [0.4, 1.15, 1.95], 0.36, 0.5), m.windows('r', 1.83, [-0.4, 0.6], [0.4, 1.15, 1.9], 0.36, 0.5)
    garden(m, (1.5, -1.6, 1.3), (-0.6, -1.65, 1.2), (-0.6, 1.62, 1.3), (0.95, 1.62, 1.4))
    m.done()

    m = Model('town_b')                           # flats with a round corner and balconies
    m.base(3.9, 'concrete')
    w = box2(-1.6, -1.05, 1.6, 1.15, 0.7, 4)
    m.wall('stone', w, 0, 0.95, cap=False), m.wall('paint', w, 0.95, 3.75, cap=False)
    for k in range(4):
        m.band('white', w, 0.9 + k * 0.93, 0.08, 0.05)
    m.flat(w, 3.75, 'white', 'concreteDark', 0.22)
    top = box2(-0.9, -0.4, 0.9, 0.8, 0.35, 3)
    m.wall('white', top, 3.75, 4.5, cap=False), m.flat(top, 4.5, 'white', 'slate', 0.08, out=0.12), m.glaze(top, 3.95, 4.35, least=0.4)
    n = len(w)
    zs = [1.12, 2.05, 2.98]
    m.rows(w, zs, 0.42, 0.56, 0.32, curve=False)
    for i in range(n):
        a, b = w[i], w[(i + 1) % n]
        if math.hypot(b[0] - a[0], b[1] - a[1]) < 0.5:
            for z in zs:
                m.glaze([a, b], z - 0.02, z + 0.6, u=0.06, skip=(1,))
    arcs = [w[i] for i in range(n)]
    for z in (0.98, 1.91, 2.84):
        m.balcony((-0.62, -1.05), (0.62, -1.05), z, 0.36, 'glass', 'white', 'hedge' if z > 2 else None)
    m.window((-1.0, -1.05), (-0.35, -1.05), 0.16, 0.62), m.window((0.35, -1.05), (0.95, -1.05), 0.16, 0.62), m.door(0, -1.05, 0.42, 0.78, 'dark')
    m.rows(w, [0.24], 0.5, 0.5, 0.4, sides=[i for i in range(n) if arcs[i][1] > -0.5], curve=False)
    m.plant(1.2, 0.5, 3.78), m.plant(-1.25, 0.1, 3.78, 1)
    garden(m, (-1.6, -1.6, 1.2), (1.6, -1.6, 1.2), (0.5, 1.62, 1.4), (-1.0, 1.62, 0), (-0.4, 1.66, 0))
    m.done()

    m = Model('town_c')                           # a brownstone with bay windows and a mansard
    m.base(3.9, 'stone')
    w = box2(-1.7, -0.95, 1.7, 1.2)
    m.wall('brickDark', w, 0, 2.9, cap=False)
    m.wall('stone', grow(w, 0.02), 0, 0.34, cap=False)
    m.hip('slate', -1.7, -0.95, 1.7, 1.2, 2.95, 0.95, 0.1, top=0.62), m.band('white', w, 2.82, 0.15, 0.12)
    m.flat(box2(-1.35, -0.6, 1.35, 0.85), 3.88, 'slate', 'concreteDark', 0.08, 0.06)
    for x in (-1.0, 1.0):
        b = [(x - 0.52, -0.95), (x - 0.3, -1.3), (x + 0.3, -1.3), (x + 0.52, -0.95)]
        m.wall('paint', b, 0, 2.75, capmat='slate'), m.band('white', b, 2.68, 0.1, 0.05), m.band('white', b, 1.02, 0.07, 0.04), m.band('white', b, 1.88, 0.07, 0.04)
        for z in (0.42, 1.18, 2.02):
            m.glaze(b, z, z + 0.52, u=0.14, skip=(3,))
        m.wall('white', box2(x - 0.3, -1.0, x + 0.3, -0.4), 3.0, 3.55, cap=False), m.vault('slate', x - 0.36, -1.06, x + 0.36, -0.2, 3.52, 0.22, 'y', 6, end='white'), m.window((x - 0.19, -1.0), (x + 0.19, -1.0), 3.08, 0.42)
    m.window((-0.24, -0.95), (0.24, -0.95), 1.2, 0.56), m.window((-0.24, -0.95), (0.24, -0.95), 2.05, 0.56)
    m.door(0, -0.95, 0.4, 0.9, 'navy', None, True, 0.26)
    for k in range(3):
        m['stone'].box((-0.36, -1.28 - 0.14 * k, 0), (0.36, -0.9, 0.26 - k * 0.08), bev=0)
    with m.fine():
        m['white'].box((-0.4, -1.12, 1.02), (0.4, -0.95, 1.1), bev=0)
    m.rows(w, [0.45, 1.25, 2.05], 0.42, 0.54, 0.34, sides=(1, 2, 3))
    m.stack(-1.5, 0.7, 2.9, 1.3, 0.3), m.stack(1.5, 0.7, 2.9, 1.3, 0.3)
    garden(m, (-0.3, 1.65, 1.4), (1.2, 1.65, 1.2), (-1.65, -1.55, 0), (1.65, -1.55, 0), (0.62, -1.6, 0))
    m.done()

    m = Model('town_d')                           # art deco: a stepped front, ribs, a garden on the roof
    m.base(3.9, 'concrete')
    w = box2(-1.6, -1.0, 1.6, 1.15, 0.18, 2)
    m.wall('paint', w, 0, 3.4, cap=False), m.flat(w, 3.4, 'white', 'lawn', 0.2)
    c = box2(-0.55, -1.2, 0.55, 0.3, 0.12, 2)
    m.wall('white', c, 0, 4.35, cap=False), m.flat(c, 4.35, 'gold', 'concreteDark', 0.12)
    m.wall('white', box2(-0.3, -1.12, 0.3, -0.2), 4.35, 4.8), m['gold'].cyl((0, -0.65, 5.1), 0.04, 0.6, r2=0.01, seg=6)
    for x in (-0.42, 0.42):
        m['gold'].box((x - 0.035, -1.27, 0.95), (x + 0.035, -1.18, 4.3), bev=0)
    for z in (1.15, 2.0, 2.85, 3.62):
        m.window((-0.26, -1.2), (0.26, -1.2), z, 0.55)
    m.wall('gold', box2(-0.5, -1.5, 0.5, -1.15, 0.15, 2), 0.92, 1.02), m.door(0, -1.2, 0.5, 0.8, 'navy')
    for x in (-1.08, 1.08):
        for z in (0.32, 1.15, 2.0, 2.8):
            m.window((x - 0.36, -1.0), (x + 0.36, -1.0), z, 0.48)
        m.band('gold', box2(x - 0.42, -1.01, x + 0.42, -0.5), 1.78, 0.05, 0.02), m.band('gold', box2(x - 0.42, -1.01, x + 0.42, -0.5), 2.6, 0.05, 0.02)
    m.rows(w, [0.32, 1.15, 2.0, 2.8], 0.42, 0.5, 0.36, sides=[i for i in range(len(w)) if w[i][1] > -0.95], curve=False)
    m.tree(-1.1, 0.5, 0.95, 'leaf', 0.32, 3.42), m.tree(1.1, 0.3, 0.85, 'leaf2', 0.3, 3.42), m.bush(-1.2, -0.5, 0.2, z=3.42), m.bush(1.15, -0.5, 0.22, z=3.42), m.bush(0.4, 0.8, 0.2, z=3.42)
    garden(m, (-1.6, -1.6, 1.2), (1.6, -1.6, 1.2), (0.0, 1.64, 1.3))
    m.done()


# ---- Homes, level 3 and 4: towers (two by two tiles) ---------------------------------------------------------------
def plaza(m, *trees, mat='pathway'):
    m.base(7.8, mat)
    for k, (x, y, h) in enumerate(trees):
        m.wall('lawn', ring(0.55, 10, x, y), 0.05, 0.13), m.tree(x, y, h, 'leaf2' if k % 2 else 'leaf', 0.52)


def lobby(m, pts, h=1.2, wall='stone', pane=0.95):
    m.wall(wall, pts, 0, h, cap=False), m.glaze(m.split(pts, pane), 0.12, h - 0.2, u=0.07, off=0.04)


def towers():
    m = Model('tower_a', 9)                       # soft plan, balconies that wave round it
    plaza(m, (-3.1, -3.0, 2.0), (3.1, -3.1, 1.8), (-3.2, 2.9, 2.2), (3.1, 3.1, 1.9))
    p = squircle(4.3, 4.1, 24, 3.0)
    lobby(m, p, 1.3)
    m.wall('spandrel', p, 1.3, 11.0, cap=False)
    for k in range(11):
        z = 1.32 + k * 0.88
        q = [(x * (1.1 + 0.055 * math.sin(3 * math.atan2(y, x) + k * 0.62)), y * (1.1 + 0.055 * math.sin(3 * math.atan2(y, x) + k * 0.62))) for x, y in p]
        m.wall('paint', q, z, z + 0.1), m.raw('paint').face([(*c, z) for c in reversed(q)])
        with m.fine():
            m.wall('glass', q, z + 0.1, z + 0.26, cap=False)
        m.glaze(p, z + 0.16, z + 0.74, u=0.05)
    m.wall('paint', grow(p, 0.16), 11.0, 11.16), m.wall('white', squircle(2.4, 2.2, 16), 11.16, 12.0), m.wall('lawn', squircle(3.7, 3.5, 20), 11.16, 11.2)
    for a in range(5):
        m.bush(1.55 * math.cos(a * 1.256 + 0.4), 1.5 * math.sin(a * 1.256 + 0.4), 0.3, z=11.2)
    m.wall('paint', box2(-0.9, -2.9, 0.9, -1.9, 0.3), 1.05, 1.15)
    m.done()

    m = Model('tower_b', 9)                       # two round towers and a bridge between them
    plaza(m, (-3.2, -2.9, 1.9), (3.2, 2.3, 2.2), (0.9, 3.2, 2.0), (3.3, -3.2, 1.6), (-3.3, 3.3, 1.7), mat='concrete')
    for x, y, h, mat in ((-1.65, 0.95, 11.7, 'paint'), (1.75, -0.8, 8.9, 'white')):
        p = ring(1.5, 18, x, y)
        lobby(m, p, 1.15, 'dark', 0.6)
        m.wall(mat, p, 1.15, h, cap=False)
        n = int((h - 1.3) / 0.8)
        for k in range(n):
            z = 1.32 + k * 0.8
            m.glaze(p, z, z + 0.42, u=0.0)
            if k % 2:
                for a in ((13, 14, 15) if k % 4 == 1 else (3, 4, 5)):
                    m.balcony(p[a], p[a + 1], z - 0.1, 0.3, 'glass', 'white')
        m.flat(p, h, 'white', 'lawn', 0.3, 0.14), m.wall('wood', ring(0.65, 12, x, y), h, h + 0.6), m.wall('white', ring(0.95, 12, x, y), h + 0.6, h + 0.7)
        for a in range(4):
            m.bush(x + 1.05 * math.cos(a * 1.57 + 0.5), y + 1.05 * math.sin(a * 1.57 + 0.5), 0.24, z=h + 0.03)
    d = [(-0.75, -0.35), (0.65, -1.05), (1.0, -0.35), (-0.4, 0.4)]
    m.wall('white', d, 5.4, 6.3), m.raw('white').face([(*q, 5.4) for q in reversed(d)]), m.glaze(d, 5.6, 6.1, u=0.03, skip=(1, 3))
    m.wall('stone', ring(1.0, 14, -1.9, -2.6), 0.05, 0.2), m.wall('water', ring(0.86, 14, -1.9, -2.6), 0.1, 0.22), m['water'].blob((-1.9, -2.6, 0.35), (0.22, 0.22, 0.3), seg=8, rings=5)
    m.done()

    m = Model('tower_c', 9)                       # terraces full of green, stepping back
    plaza(m, (3.2, -3.1, 1.8), (-3.3, -3.2, 1.6), (3.3, 3.2, 1.9))
    lv = [(6.2, 5.6, 0.0, 0.2, 3), (5.2, 4.6, -0.3, 0.45, 3), (4.0, 3.7, -0.5, 0.6, 3), (2.8, 2.7, -0.7, 0.8, 3)]
    z = 0.0
    for j, (w, d, cx, cy, n) in enumerate(lv):
        p = rect(w, d, 0.6, 4, cx, cy)
        h = n * 0.88
        if j == 0:
            lobby(m, p, 1.0), m.wall('paint', p, 1.0, h, cap=False)
        else:
            m.wall('paint', p, z, z + h, cap=False)
        for k in range(1 if j == 0 else 0, n):
            zz = z + k * 0.88 + 0.18
            m.glaze(m.split(p, 0.85), zz, zz + 0.5, u=0.09), m.band('white', p, zz + 0.62, 0.07, 0.06)
        z += h
        m.flat(p, z, 'white', 'lawn', 0.24, 0.16, 0.08)
        for a in range(9):                        # along the edge of the terrace
            q = grow(p, -0.32)[(a * len(p)) // 9]
            if j == 3 or abs(q[0] - lv[j + 1][2]) > lv[j + 1][0] / 2 + 0.05 or abs(q[1] - lv[j + 1][3]) > lv[j + 1][1] / 2 + 0.05:
                m.tree(*q, 0.8, 'leaf2' if a % 2 else 'leaf', 0.27, z) if a % 3 == 0 else m.bush(*q, 0.24, z=z)
    m.wall('white', rect(1.3, 1.2, 0.3, 3, -0.7, 0.8), z, z + 0.7), m['wood'].box((1.2, -2.3, 2.68), (2.4, -1.7, 2.75), bev=0)
    m.done()

    m = Model('tower_d', 9)                       # a slim tower with bright fins up its corners
    plaza(m, (-3.0, -3.0, 2.0), (-3.1, 0.4, 1.7), (3.1, 3.0, 2.0), (3.2, -0.6, 1.7), mat='stone')
    base = rect(5.4, 5.0, 0.5, 3)
    lobby(m, base, 1.4), m.flat(base, 1.4, 'white', 'lawn', 0.18)
    p = rect(3.6, 3.6, 1.0, 4)
    m.wall('white', p, 1.4, 12.2, cap=False)
    s = m.split(p, 0.75)
    for k in range(12):
        z = 1.75 + k * 0.86
        m.glaze(s, z, z + 0.52, u=0.1)
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        q = [(sx * 1.62, sy * 1.62)]
        m.wall('paint', turn(rect(0.16, 0.95), math.atan2(sy, sx), 1, q[0][0] * 1.0, q[0][1] * 1.0), 1.4, 12.9)
        for k in range(1, 6):
            m.balcony((sx * 1.0 - 0.45 + 0, -1.8), (sx * 1.0 + 0.45, -1.8), 1.7 + k * 1.72, 0.34, 'glass', 'white') if sy < 0 else None
    m.flat(p, 12.2, 'white', 'concreteDark', 0.3), m.wall('paint', ring(0.95, 14), 12.2, 13.0), m.wall('white', ring(1.2, 14), 13.0, 13.12), m['steel'].cyl((0, 0, 13.8), 0.05, 1.4, r2=0.02, seg=6), m['fire'].blob((0, 0, 14.5), (0.08, 0.08, 0.08), seg=6, rings=4)
    for x, y in ((-2.2, -1.9), (2.2, -1.8), (2.2, 1.8), (-2.2, 1.9)):
        m.bush(x, y, 0.3, z=1.42)
    m.done()

    # Skyscrapers
    m = Model('sky_a', 9)                         # a tower that turns as it goes up
    plaza(m, (-3.2, -3.1, 2.1), (3.2, -3.2, 1.9), (-3.2, 3.2, 1.8), (3.2, 3.1, 2.2))
    pod = squircle(6.2, 6.0, 28, 3.4)
    lobby(m, pod, 1.7, 'white', 0.9), m.flat(pod, 1.7, 'white', 'lawn', 0.2)
    p0, n, fh = rect(4.2, 4.2, 1.1, 3), 28, 0.92
    at = lambda k: turn(p0, k * 0.058, 1 - 0.0065 * k)
    m.loft('paint', [(at(k), 1.7 + k * fh) for k in range(n + 1)], soft=2)
    for k in range(n):
        a = [(p[0] * (1 - t) + q[0] * t, p[1] * (1 - t) + q[1] * t) for p, q in zip(at(k), at(k + 1)) for t in (0.24,)]
        b = [(p[0] * (1 - t) + q[0] * t, p[1] * (1 - t) + q[1] * t) for p, q in zip(at(k), at(k + 1)) for t in (0.86,)]
        A, B = [], []                             # both cut in as many pieces, whatever the turn does to their lengths
        for i in range(len(a)):
            c = 4 if math.dist(a[i], a[(i + 1) % len(a)]) > 1 else 1
            for q, P in ((a, A), (b, B)):
                P += [(q[i][0] + (q[(i + 1) % len(q)][0] - q[i][0]) * j / c, q[i][1] + (q[(i + 1) % len(q)][1] - q[i][1]) * j / c) for j in range(c)]
        if A:
            m.glaze(A, 1.7 + (k + 0.24) * fh, 1.7 + (k + 0.86) * fh, B, u=0.06, off=0.05)
        with m.fine():
            m.band('white', at(k), 1.7 + k * fh - 0.02, 0.1, 0.1)
    top = 1.7 + n * fh
    m.flat(at(n), top, 'white', 'concreteDark', 0.7, 0.14), m.wall('white', ring(0.8, 12), top, top + 1.0), m['steel'].cyl((0, 0, top + 2.2), 0.07, 2.6, r2=0.02, seg=6), m['fire'].blob((0, 0, top + 3.5), (0.11, 0.11, 0.11), seg=6, rings=4)
    m.done()

    m = Model('sky_b', 9)                         # a forest standing up: trees on every other balcony
    plaza(m, (-3.2, 3.2, 1.8), (3.3, 3.2, 1.9), (3.3, -3.3, 1.6), mat='stone')
    for x, y, w, d, n in ((-1.2, 0.5, 3.6, 4.0, 23), (2.1, -0.9, 2.5, 3.2, 15)):
        p = rect(w, d, 0.28, 2, x, y)
        lobby(m, p, 1.3, 'dark'), m.wall('paint', p, 1.3, 1.3 + n * 0.92, cap=False)
        s = m.split(p, 0.8)
        for k in range(n):
            z = 1.3 + k * 0.92
            m.glaze(s, z + 0.2, z + 0.74, u=0.1)
            for f in range(4):                    # a balcony on each side, moving along as you go up
                if (k + f) % 2 and n > 16 or (k + f) % 3 == 0:
                    L = w if f % 2 == 0 else d
                    t = (((k * 5 + f * 3) % 7) / 6 - 0.5) * (L - 1.7)
                    u0, u1 = t - 0.75, t + 0.75
                    a, b = [((x + u0, y - d / 2), (x + u1, y - d / 2)), ((x + w / 2, y + u0), (x + w / 2, y + u1)), ((x - u0, y + d / 2), (x - u1, y + d / 2)), ((x - w / 2, y - u0), (x - w / 2, y - u1))][f]
                    m.balcony(a, b, z, 0.46, 'white', 'white')
                    cx, cy = (a[0] + b[0]) / 2 + (0, 0.26, 0, -0.26)[f], (a[1] + b[1]) / 2 + (-0.26, 0, 0.26, 0)[f]
                    m[('leaf', 'leaf2', 'hedge')[(k + f) % 3]].blob((cx, cy, z + 0.32), (0.55 if f % 2 == 0 else 0.26, 0.26 if f % 2 == 0 else 0.55, 0.34), seg=6, rings=4)
        z = 1.3 + n * 0.92
        m.flat(p, z, 'white', 'lawn', 0.3, 0.16)
        for a in range(5):
            m.tree(x + (w / 2 - 0.6) * math.cos(a * 1.256), y + (d / 2 - 0.6) * math.sin(a * 1.256), 1.1, 'leaf2' if a % 2 else 'leaf', 0.38, z)
    m.wall('water', rect(1.7, 1.3, 0.3, 3, 2.3, 2.2), 0.05, 0.12)
    m.done()

    m = Model('sky_c', 9)                         # the classic: setbacks, ribs, arches of light and a spire
    plaza(m, (-3.4, -3.4, 1.6), (3.4, -3.4, 1.6), (-3.4, 3.4, 1.6), (3.4, 3.4, 1.6), mat='stone')
    z = 0.0
    for j, (w, h) in enumerate(((6.4, 3.8), (5.2, 6.2), (4.0, 9.8), (2.9, 4.4))):
        p = rect(w, w, 0.5, 1)
        if j == 0:
            lobby(m, p, 1.5, 'dark', 0.8), m.wall('cream', p, 1.5, h, cap=False)
        else:
            m.wall('cream', p, z, z + h, cap=False)
        zs = [z + 0.3 + k * 0.86 for k in range(int((h - 0.3) / 0.86)) if j or k > 1]
        for i in range(8):                        # tall strips of windows between ribs
            a, b = p[i], p[(i + 1) % 8]
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            if L < 1:
                continue
            k = max(2, int(L / 0.78))
            for q in range(k):
                f = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
                for zz in zs:
                    m.quad('window', f((q + 0.2) / k), f((q + 0.8) / k), zz, zz + 0.56, 0.03)
                with m.fine():
                    m.quad('paint', f((q + 0.13) / k), f((q + 0.87) / k), z + (1.7 if j == 0 else 0.1), z + h - 0.2, 0.015)
        z += h
        m.band('gold', p, z - 0.12, 0.12, 0.08), m.raw('concreteDark').face([(*q, z) for q in p])
        if j < 3:
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                m.wall('paint', rect(0.7, 0.7, 0.15, 1, sx * (w / 2 - 0.5), sy * (w / 2 - 0.5)), z, z + 0.7), m['gold'].cyl((sx * (w / 2 - 0.5), sy * (w / 2 - 0.5), z + 0.95), 0.3, 0.5, r2=0.02, seg=8)
    for k, (r, h) in enumerate(((1.42, 1.5), (1.14, 1.4), (0.86, 1.3), (0.56, 1.2))):   # arches, smaller and smaller
        m.wall('steel', ring(r, 16), z, z + h * 0.55, cap=False), m.dome('steel', 0, 0, z + h * 0.55, r, h * 0.7, 16, 4)
        for a in range(8):
            t = a * math.pi / 4 + math.pi / 8
            c, s = math.cos(t), math.sin(t)
            m.window((c * r * 0.98 + s * r * 0.26, s * r * 0.98 - c * r * 0.26), (c * r * 0.98 - s * r * 0.26, s * r * 0.98 + c * r * 0.26), z + 0.1, h * 0.72, None, None, True, 'lamp')
        z += h * 0.78
    m['steel'].cyl((0, 0, z + 2.4), 0.16, 5.0, r2=0.015, seg=8), m['fire'].blob((0, 0, z + 4.9), (0.1, 0.1, 0.1), seg=6, rings=4)
    m.done()


# ---- Offices ---------------------------------------------------------------------------------------------------------
def offices():
    m = Model('office_a')                         # an old warehouse, now full of desks
    m.base(3.9)
    w = box2(-1.6, -1.05, 1.6, 1.25)
    m.wall('brick', w, 0, 2.2, cap=False), m.flat(w, 2.2, 'white', 'concreteDark', 0.2), m.band('white', w, 1.1, 0.07, 0.04)
    for i in range(4):
        a, b = w[i], w[(i + 1) % 4]
        k = 4 if i % 2 == 0 else 3
        for q in range(k):
            f = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            m.window(f((q + 0.17) / k), f((q + 0.83) / k), 1.28, 0.74, 'white', 'white', True)
            if i or q not in (1, 2):
                m.window(f((q + 0.17) / k), f((q + 0.83) / k), 0.22, 0.76, 'white', 'white', True)
    m.wall('paint', box2(-0.62, -1.4, 0.62, -1.0, 0.12, 2), 0.95, 1.08), m.door(0, -1.05, 0.8, 0.84, 'dark')
    m.wall('window', box2(-0.9, -0.3, 0.9, 0.7), 2.2, 2.5, box2(-0.7, -0.15, 0.7, 0.55)), m.plant(1.2, 0.8, 2.22), m.plant(-1.2, 0.8, 2.22, 1)
    garden(m, (-1.6, -1.6, 1.2), (1.6, -1.6, 1.2))
    m.done()

    m = Model('office_b')                         # a pavilion of glass and wood
    m.base(3.9, 'pathway')
    w = box2(-1.6, -0.95, 1.6, 1.2, 0.55, 4)
    m.wall('spandrel', w, 0, 2.05, cap=False)
    s = m.split(w, 0.55)
    m.glaze(s, 0.1, 0.92, u=0.05), m.glaze(s, 1.14, 1.92, u=0.05), m.band('wood', w, 0.95, 0.16, 0.1)
    m.wall('paint', grow(w, 0.24), 2.05, 2.2), m.raw('wood').face([(*q, 2.05) for q in reversed(grow(w, 0.24))]), m.wall('lawn', grow(w, -0.2), 2.2, 2.24)
    with m.fine():
        for k in range(9):
            x = -1.55 + k * 0.39
            m['wood'].box((x - 0.03, -1.14, 1.1), (x + 0.03, -1.06, 2.05), bev=0)
    m.door(0, -0.97, 0.7, 0.84, 'dark', 'stone')
    for x, y in ((-0.9, 0.5), (0.2, 0.7), (1.0, 0.1)):
        m.bush(x, y, 0.24, z=2.24)
    m.wall('water', rect(1.0, 0.34, 0.15, 3, -1.1, -1.55), 0.05, 0.1), garden(m, (1.5, -1.6, 1.3), (0.8, -1.65, 0))
    m.done()

    m = Model('office2_a')                        # five floors of glass round a corner
    m.base(3.9)
    w = [(-1.65, 1.3), (-1.65, -1.15)] + [(0.55 + 1.1 * math.cos(math.radians(a)), -0.05 + 1.1 * math.sin(math.radians(a))) for a in range(-90, 1, 15)] + [(1.65, 1.3)]
    m.wall('spandrel', w, 0, 4.6, cap=False)
    s = m.split(w, 0.5)
    for k in range(5):
        m.glaze(s, 0.12 + k * 0.92, 0.8 + k * 0.92, u=0.06), m.band('white', w, 0.84 + k * 0.92, 0.1, 0.09)
    m.flat(w, 4.6, 'white', 'concreteDark', 0.16)
    m.wall('paint', box2(-1.8, 0.35, -0.75, 1.42), 0, 5.2), m.quad('lamp', (-1.8, 1.2), (-1.8, 0.6), 4.5, 4.95, 0.03)
    m.wall('paint', box2(-0.7, -1.55, 0.5, -1.1, 0.1, 2), 0.86, 0.96), m.door(-0.1, -1.17, 0.7, 0.76, 'dark'), m.plant(0.3, 0.4, 4.62), m.plant(1.0, 0.8, 4.62, 2)
    garden(m, (1.55, -1.6, 1.3), (-1.6, -1.62, 1.1))
    m.done()

    m = Model('office2_b')                        # wood ribs and gardens cut out of it
    m.base(3.9, 'pathway')
    w = box2(-1.6, -1.1, 1.6, 1.25, 0.3, 3)
    m.wall('navy', w, 0, 4.5, cap=False), m.flat(w, 4.5, 'wood', 'solar', 0.12)
    s = m.split(w, 0.42)
    for k in range(5):
        m.glaze(s, 0.1 + k * 0.9, 0.78 + k * 0.9, u=0.05)
    with m.fine():
        for i, (x, y) in enumerate(grow(s, 0.07)):
            m['wood'].box((x - 0.045, y - 0.045, 0.9), (x + 0.045, y + 0.045, 4.55), bev=0)
    for z in (0.86, 2.66, 4.44):
        m.band('wood', w, z, 0.09, 0.14)
    m.wall('paint', box2(0.3, -1.4, 1.75, 0.3, 0.2, 3), 1.8, 2.66), m.glaze(box2(0.3, -1.4, 1.75, 0.3, 0.2, 3), 1.98, 2.5, least=0.4), m.raw('paint').face([(*q, 1.8) for q in reversed(box2(0.3, -1.4, 1.75, 0.3, 0.2, 3))])
    m.wall('lawn', box2(0.4, -1.3, 1.65, -1.05), 2.66, 2.72), m.bush(0.7, -1.2, 0.18, z=2.7), m.bush(1.3, -1.2, 0.2, z=2.7)
    m.door(-0.6, -1.1, 0.7, 0.8, 'dark')
    garden(m, (-1.6, -1.62, 1.2), (1.6, -1.65, 1.2), (0.6, -1.68, 0))
    m.done()

    m = Model('office3_a', 9)                     # a curved slab of glass
    plaza(m, (-3.2, -3.1, 1.9), (3.2, -3.2, 1.8), (-3.2, 3.2, 1.7), (3.2, 3.2, 2.0), mat='concrete')
    arc = lambda r, a0, a1, n, cx, cy: [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
    p = arc(6.2, -118, -62, 12, 0, 4.6) + arc(9.0, -73, -107, 8, 0, 10.6)
    lobby(m, p, 1.5, 'white', 0.8), m.wall('spandrel', p, 1.5, 11.8, cap=False)
    s = m.split(p, 0.7)
    for k in range(12):
        z = 1.62 + k * 0.85
        m.glaze(s, z, z + 0.64, u=0.05)
        with m.fine():
            m.band('white', p, z + 0.69, 0.07, 0.1)
    m.flat(p, 11.8, 'white', 'concreteDark', 0.5, 0.14)
    for x in (-2.93, 2.93):
        m.wall('paint', box2(x - 0.2, -1.05, x + 0.2, 1.9, 0.12, 2), 0, 12.8)
    m.plant(-0.9, 0.2, 11.83), m.plant(0.6, 0.3, 11.83), m.plant(1.6, 0.1, 11.83, 2)
    m.wall('paint', box2(-1.3, -2.9, 1.3, -1.5, 0.3, 3), 1.25, 1.38)
    for x in (-1.1, 1.1):
        m['steel'].cyl((x, -2.7, 0.65), 0.05, 1.25, seg=6)
    m.wall('water', rect(2.6, 1.0, 0.4, 4, -2.0, 2.9), 0.05, 0.12)
    m.done()

    m = Model('office3_b', 9)                     # boxes of glass, each pushed another way
    plaza(m, (-3.3, -3.2, 1.8), (3.3, 3.2, 2.0), (-3.3, 3.2, 1.7), mat='stone')
    z = 0.0
    for j, (dx, dy, n, w) in enumerate(((0.3, 0.2, 3, 4.9), (-0.5, -0.4, 4, 4.4), (0.5, 0.4, 4, 4.2), (-0.2, 0.0, 3, 3.6))):
        p = rect(w, w - 0.3, 0.35, 3, dx, dy)
        h = n * 0.9 + 0.12
        if j == 0:
            lobby(m, p, 1.2, 'white', 0.9), m.wall('spandrel', p, 1.2, h, cap=False)
        else:
            m.wall('spandrel', p, z, z + h, cap=False), m.raw('white').face([(*q, z) for q in reversed(p)])
        s = m.split(p, 0.68)
        for k in range(1 if j == 0 else 0, n):
            m.glaze(s, z + 0.2 + k * 0.9, z + 0.86 + k * 0.9, u=0.05)
        m.band('paint' if j % 2 else 'white', p, z + h - 0.14, 0.14, 0.09), m.band('paint' if j % 2 else 'white', p, z if j else 1.18, 0.12, 0.09)
        z += h
        m.raw('lawn' if j < 3 else 'concreteDark').face([(*q, z) for q in p])
        for sx in (-1, 1):
            m.bush(dx + sx * (w / 2 - 0.4), dy - w / 2 + 0.5, 0.26, z=z) if j < 3 else None
    m.plant(-0.6, 0.2, z), m.plant(0.5, 0.3, z), m['steel'].cyl((0.9, 0.9, z + 0.8), 0.05, 1.6, seg=6), m['fire'].blob((0.9, 0.9, z + 1.65), (0.08, 0.08, 0.08), seg=6, rings=4)
    m.done()

    # Skyscrapers
    m = Model('office4_a', 9)                     # round, swelling and closing: the gherkin
    plaza(m, (-3.3, -3.3, 1.9), (3.3, -3.3, 1.8), (3.3, 3.3, 2.0), (-3.3, 3.3, 1.8))
    n, H = 20, 30.0
    prof = lambda t: 2.35 + 0.75 * math.sin(math.pi * min(1, t * 1.25)) if t < 0.62 else (2.35 + 0.75 * math.sin(math.pi * 0.775)) * math.sqrt(max(0.0, 1 - ((t - 0.62) / 0.385) ** 2.3))
    F = 30
    at = lambda k: ring(max(0.12, prof(k / F)), n, a0=k * math.pi / n)
    m.loft('spandrel', [(at(k), 0.9 + k * (H - 0.9) / F) for k in range(F + 1)], soft=2)
    fh = (H - 0.9) / F
    for k in range(F):                            # diamonds: every pane leans, and dark ones wind up round it
        a, b = at(k), at(k + 1)
        for i in range(n):
            p, q, r = a[i], a[(i + 1) % n], b[i]
            s_ = b[(i - 1) % n]
            dark = (i * 2 + k) % 10 in (0, 1) or (i * 2 - k) % 10 == 5
            mid = lambda u, v, t: (u[0] + (v[0] - u[0]) * t, u[1] + (v[1] - u[1]) * t)
            lo0, lo1 = mid(p, q, 0.05), mid(p, q, 0.95)
            up = mid(p, r, 0.92), mid(q, r, 0.92)
            m.quad('navy' if dark else 'window', lo0, lo1, 0.9 + (k + 0.05) * fh, 0.9 + (k + 0.93) * fh, 0.05, up[0], up[1])
            if k < F - 1:
                u0, u1 = mid(s_, r, 0.05), mid(s_, r, 0.95)
                d0, d1 = mid(s_, p, 0.92), mid(r, p, 0.92)
                m.quad('navy' if dark else 'window', d0, d1, 0.9 + (k + 0.07) * fh, 0.9 + (k + 0.95) * fh, 0.05, u0, u1)
    m.wall('white', ring(2.5, n), 0, 0.95), m.glaze(ring(2.5, n), 0.1, 0.8, u=0.08), m.wall('paint', ring(3.0, n), 0.95, 1.06), m['steel'].cyl((0, 0, H + 0.4), 0.05, 1.2, r2=0.01, seg=6), m['fire'].blob((0, 0, H + 1.0), (0.1, 0.1, 0.1), seg=6, rings=4)
    m.done()

    m = Model('office4_b', 9)                     # glass steps up to a spire
    plaza(m, (-3.4, -3.4, 1.7), (3.4, -3.4, 1.7), (-3.4, 3.4, 1.7), (3.4, 3.4, 1.7), mat='concrete')
    pod = rect(6.6, 6.6, 0.9, 4)
    lobby(m, pod, 2.0, 'white', 1.1), m.flat(pod, 2.0, 'white', 'lawn', 0.24)
    wings = [((0.0, 0.0), 3.2, 33.0), ((-1.15, -1.15), 2.5, 21.0), ((1.15, 1.15), 2.5, 26.0), ((1.15, -1.15), 2.5, 14.5), ((-1.15, 1.15), 2.5, 17.5)]
    for j, ((x, y), w, h) in enumerate(wings):
        p = rect(w, w, 0.7, 3, x, y)
        m.wall('spandrel', p, 2.0, h, cap=False)
        s = m.split(p, 0.62)
        for k in range(int((h - 2.1) / 0.94)):
            z = 2.15 + k * 0.94
            m.glaze(s, z, z + 0.76, u=0.05)
        m.flat(p, h, 'paint' if j else 'white', 'lawn' if j else 'concreteDark', 0.35, 0.12)
        if j:
            m.tree(x * 1.5, y * 1.5, 0.9, 'leaf2', 0.36, h), m.bush(x * 1.5 - 0.6 * (1 if x > 0 else -1), y * 1.6, 0.26, z=h)
    m.wall('white', ring(1.0, 14), 33.0, 34.4), m.loft('steel', [(ring(0.75, 12), 34.4), (ring(0.4, 12), 36.4), (ring(0.13, 12), 39.0), (ring(0.03, 12), 42.0)]), m['fire'].blob((0, 0, 42.0), (0.12, 0.12, 0.12), seg=6, rings=4)
    m.done()

    m = Model('office4_c', 9)                     # a sail: one sloping top, bright ribs
    plaza(m, (-3.4, 3.3, 1.8), (3.4, 3.3, 1.9), (3.4, -3.4, 1.6), (-3.4, -3.4, 1.6), mat='stone')
    p = [(-2.3, 1.9), (-2.6, -0.6)] + [(2.9 * math.cos(math.radians(a)) * 0.95, -0.2 + 2.3 * math.sin(math.radians(a))) for a in range(-160, -19, 14)] + [(2.6, -0.6), (2.3, 1.9)]
    H = lambda x, y: 28.0 + (y + 2.5) * 1.9
    lobby(m, p, 2.0, 'white', 0.9)
    np = len(p)
    r = m.raw('spandrel')
    for i in range(np):
        a, b = p[i], p[(i + 1) % np]
        r.face([(*a, 2.0), (*b, 2.0), (*b, H(*b)), (*a, H(*a))], math.hypot(b[0] - a[0], b[1] - a[1]) < 0.9)
    r.face([(*q, H(*q)) for q in p])
    s = m.split(p, 0.7)
    for i in range(len(s)):
        a, b = s[i], s[(i + 1) % len(s)]
        top = min(H(*a), H(*b)) - 0.5
        k, z = 0, 2.15
        while z + 0.7 < top:
            m.glaze([a, b], z, z + 0.74, u=0.06, skip=(1,))
            z += 0.94
    for t in range(6):                            # the sloping top is glass too
        y0, y1 = -2.2 + t * 0.66, -2.2 + (t + 0.86) * 0.66
        w = 2.2 if y0 > -0.8 else 2.55 * math.sqrt(max(0.05, 1 - ((y0 + 0.2) / 2.35) ** 2))
        for u in range(4):
            x0, x1 = -w + u * w / 2 + 0.05, -w + (u + 1) * w / 2 - 0.05
            m.raw('window').face([(x0, y0, H(0, y0) + 0.05), (x1, y0, H(0, y0) + 0.05), (x1, y1, H(0, y1) + 0.05), (x0, y1, H(0, y1) + 0.05)])
    for i in (1, 4, 6, 8, 11):
        x, y = p[i]
        nrm = math.hypot(x, y + 0.2)
        m.wall('paint', rect(0.16, 0.16, 0, 1, x + x / nrm * 0.1, y + (y + 0.2) / nrm * 0.1), 0, H(x, y) + 1.2 - abs(i - 6) * 0.25)
    m.wall('paint', box2(-1.4, -3.4, 1.4, -2.2, 0.4, 3), 1.6, 1.74)
    for x in (-1.2, 1.2):
        m['steel'].cyl((x, -3.2, 0.8), 0.05, 1.6, seg=6)
    m.done()


# ---- Shops --------------------------------------------------------------------------------------------------------------
def shops():
    m = Model('shop_a')                           # the grocer
    m.base(3.9)
    w = box2(-1.6, -0.9, 1.6, 1.3, 0.12, 2)
    m.wall('cream', w, 0, 1.75, cap=False), m.flat(w, 1.75, 'white', 'concreteDark', 0.16)
    m['paint'].prism([(-1.35, -1.0, 1.42), (1.35, -1.0, 1.42), (1.35, -1.0, 1.86), (0.8, -1.0, 2.02), (0, -1.0, 2.22), (-0.8, -1.0, 2.02), (-1.35, -1.0, 1.86)], (0, 0.14, 0))
    m.quad('white', (-0.8, -1.0), (0.8, -1.0), 1.56, 1.8, 0.02), m['red'].blob((0, -1.04, 1.98), (0.13, 0.06, 0.12), seg=8, rings=5)
    m.window((-1.42, -0.9), (-0.3, -0.9), 0.2, 0.86), m.window((0.5, -0.9), (1.42, -0.9), 0.2, 0.86), m.door(0.1, -0.9, 0.42, 0.92, 'paint', None)
    m.awning(-1.5, 1.5, -0.93, 1.42, 10), m.rows(w, [0.45], 0.7, 0.62, 0.4, sides=[i for i in range(len(w)) if w[i][1] > -0.85], curve=False)
    for x, c in ((-1.45, 'green'), (0.85, 'orange')):
        m['wood'].box((x, -1.5, 0.12), (x + 0.6, -1.15, 0.34), bev=0.02)
        with m.fine():
            for k in range(6):
                m[c if k % 2 else 'red'].blob((x + 0.1 + (k % 3) * 0.2, -1.42 + (k // 3) * 0.17, 0.38), (0.09, 0.08, 0.08), seg=6, rings=4)
    m.plant(0.7, 0.6, 1.78), m.plant(-0.8, 0.5, 1.78, 2), garden(m, (-1.5, 1.68, 1.1), (1.5, 1.68, 0))
    m.done()

    m = Model('shop_b')                           # a diner: round ends, chrome, a sign on the roof
    m.base(3.9)
    w = box2(-1.6, -0.6, 1.6, 1.2, 0.62, 5)
    m.wall('paint', w, 0, 1.45, cap=False), m.band('steel', w, 0.26, 0.08, 0.03), m.band('steel', w, 1.12, 0.08, 0.03)
    m.glaze(m.split(w, 0.6), 0.42, 1.04, u=0.05), m.wall('white', grow(w, 0.16), 1.45, 1.6), m.wall('paint', grow(w, -0.18), 1.6, 1.78), m.raw('white').face([(*q, 1.45) for q in reversed(grow(w, 0.16))])
    m.door(0, -0.62, 0.44, 0.9, 'red', None)
    m['steel'].cyl((-0.6, 0.2, 2.1), 0.05, 0.9, seg=6).cyl((0.6, 0.2, 2.1), 0.05, 0.9, seg=6)
    m.wall('yellow', turn(rect(2.0, 0.22, 0.1, 2), 0, 1, 0, 0.2), 2.05, 2.75), m.quad('red', (-0.86, 0.09), (0.86, 0.09), 2.16, 2.64, 0.02), m.quad('lamp', (-0.66, 0.09), (0.66, 0.09), 2.3, 2.5, 0.04)
    for x in (-1.15, 0.0, 1.15):
        m['white'].cyl((x, -1.3, 0.36), 0.25, 0.05, seg=10), m['steel'].cyl((x, -1.3, 0.62), 0.025, 1.15, seg=5), m['orange' if x else 'teal'].cyl((x, -1.3, 1.18), 0.46, 0.2, r2=0.03, seg=8)
        with m.fine():
            for s in (-1, 1):
                m['red'].cyl((x + s * 0.36, -1.3, 0.16), 0.09, 0.24, seg=7)
    m.done()

    m = Model('shop_c')                           # a bakery on the corner, with a pointed hat
    m.base(3.9, 'stone')
    w = box2(-1.1, -0.75, 1.6, 1.3)
    m.wall('blush', w, 0, 2.05, cap=False), m.hip('paint', -1.1, -0.75, 1.6, 1.3, 2.05, 0.95, 0.14)
    t = ring(0.85, 14, -0.85, -0.6)
    m.wall('blush', t, 0, 2.45, cap=False), m.band('white', t, 2.36, 0.12, 0.1), m.band('white', t, 1.1, 0.08, 0.05)
    m['paint'].lathe([(1.0, 0), (0.72, 0.35), (0.42, 0.95), (0.16, 1.45), (0.02, 1.7)], (-0.85, -0.6, 2.46), 14), m['gold'].blob((-0.85, -0.6, 4.2), (0.08, 0.08, 0.13), seg=6, rings=4)
    m.glaze(t, 0.2, 0.98, u=0.06, skip=(0, 1, 2, 3)), m.rows([t[k] for k in range(14)], [1.4], 0.3, 0.62, 0.1, sides=(7, 9, 11, 13))
    m.window((0.55, -0.75), (1.4, -0.75), 0.24, 0.74), m.door(0.25, -0.75, 0.36, 0.88, 'woodDark'), m.window((0.2, -0.75), (0.56, -0.75), 1.32, 0.5), m.window((0.9, -0.75), (1.26, -0.75), 1.32, 0.5)
    m.awning(0.45, 1.5, -0.77, 1.2, 5, 'paint', 'white', 0.4), m.rows(w, [0.35, 1.3], 0.4, 0.5, 0.35, sides=(1, 2))
    m['woodDark'].box((1.52, -1.05, 1.62), (1.56, -0.72, 1.66), bev=0), m['gold'].blob((1.54, -1.02, 1.42), (0.07, 0.2, 0.14), seg=8, rings=5)
    for x in (0.6, 1.25):
        m['wood'].cyl((x, -1.45, 0.34), 0.2, 0.04, seg=8), m['steelDark'].cyl((x, -1.45, 0.17), 0.03, 0.34, seg=5)
    garden(m, (1.6, 1.68, 0), (-1.55, 1.5, 1.3), (-1.6, 0.7, 0))
    m.done()

    m = Model('shop_d')                           # books and flowers under a steep front
    m.base(3.9)
    w = box2(-1.35, -0.8, 1.35, 1.25)
    m.wall('paint', w, 0, 1.55, cap=False), m.gable('slate', -1.35, 1.35, -0.8, 1.25, 1.55, 1.25, over=0.14, along='y', wall='paint')
    m.wall('white', box2(-1.42, -0.95, 1.42, -0.78), 1.06, 1.36), m.quad('lamp', (-0.9, -0.95), (0.9, -0.95), 1.14, 1.28, 0.02)
    m.window((-1.2, -0.8), (-0.35, -0.8), 0.18, 0.82), m.window((0.35, -0.8), (1.2, -0.8), 0.18, 0.82), m.door(0, -0.8, 0.44, 0.94, 'teal', None), m.window((-0.42, -0.8), (0.42, -0.8), 1.62, 0.76, arch=True, sill=None)
    m.rows(w, [0.4], 0.5, 0.6, 0.4, sides=(1, 2, 3)), m.stack(0.9, 0.7, 1.9, 0.8)
    for k in range(4):
        x = -1.3 + k * 0.28 + (1.5 if k > 1 else 0)
        m['terracotta'].cyl((x, -1.25, 0.16), 0.1, 0.2, r2=0.13, seg=7), m[('pink', 'yellow', 'red', 'purple')[k]].blob((x, -1.25, 0.36), (0.16, 0.16, 0.14), seg=6, rings=4)
    garden(m, (-1.62, -1.55, 1.2), (1.6, 1.55, 1.2), (-1.6, 1.4, 0))
    m.done()

    m = Model('shop2_a')                          # a store round the corner, with a lit fin
    m.base(3.9)
    w = [(-1.65, 1.35), (-1.65, -1.15)] + [(0.75 + 0.95 * math.cos(math.radians(a)), -0.2 + 0.95 * math.sin(math.radians(a))) for a in range(-90, 1, 15)] + [(1.7, 1.35)]
    m.wall('white', w, 0, 3.3, cap=False)
    s = m.split(w, 0.62)
    m.glaze(s, 0.14, 0.98, u=0.05), m.glaze(s, 1.55, 2.12, u=0.1), m.glaze(s, 2.42, 2.99, u=0.1), m.band('paint', w, 1.08, 0.3, 0.07), m.flat(w, 3.3, 'paint', 'concreteDark', 0.2)
    m.wall('paint', box2(-0.35, -1.42, -0.12, -1.0, 0.08, 2), 1.2, 4.3), m.quad('lamp', (-0.35, -1.05), (-0.35, -1.38), 1.6, 4.1, 0.02), m.quad('lamp', (-0.12, -1.38), (-0.12, -1.05), 1.6, 4.1, 0.02)
    m.awning(-1.6, -0.45, -1.18, 1.08, 6, 'teal', 'white', 0.35), m.door(0.3, -1.17, 0.5, 0.9, 'dark', None), m.plant(-0.9, 0.4, 3.32), m.plant(0.6, 0.6, 3.32, 1)
    garden(m, (1.6, -1.6, 1.2), (-1.55, -1.68, 0))
    m.done()

    m = Model('shop2_b')                          # the cinema
    m.base(3.9)
    w = box2(-1.65, -1.0, 1.65, 1.35)
    m.wall('brick', w, 0, 2.7, cap=False), m.flat(w, 2.7, 'white', 'concreteDark', 0.14)
    m.wall('cream', box2(-1.15, -1.14, 1.15, -0.8), 0, 3.3), m['cream'].prism([(-0.8, -1.14, 3.3), (0.8, -1.14, 3.3), (0.6, -1.14, 3.55), (-0.6, -1.14, 3.55)], (0, 0.3, 0))
    for x in (-0.9, -0.6, 0.6, 0.9):
        m['paint'].box((x - 0.05, -1.2, 1.7), (x + 0.05, -1.1, 3.38), bev=0)
    m.wall('paint', box2(-0.24, -1.5, 0.24, -1.1, 0.12, 2), 1.7, 4.3), m.quad('lamp', (-0.15, -1.5), (0.15, -1.5), 1.95, 4.1, 0.03)
    q = [(-1.35, -1.12), (-1.15, -1.7), (1.15, -1.7), (1.35, -1.12)]
    m.wall('white', q, 1.12, 1.62), m.raw('lamp').face([(*c, 1.12) for c in reversed(q)]), m.glaze(q, 1.2, 1.54, mat='lamp', u=0.06, skip=(3,)), m.band('paint', q, 1.58, 0.08, 0.04), m.band('paint', q, 1.1, 0.06, 0.04)
    m.window((-0.95, -1.14), (-0.3, -1.14), 0.1, 0.88), m.window((0.3, -1.14), (0.95, -1.14), 0.1, 0.88), m.door(0, -1.14, 0.5, 0.88, 'red', None)
    m.rows(w, [0.5, 1.5], 0.36, 0.62, 0.45, arch=True, sides=(1, 2, 3)), m.plant(0.6, 0.6, 2.72), garden(m, (-1.65, -1.62, 1.1), (1.65, -1.62, 1.1))
    m.done()

    m = Model('shop2_c')                          # the market hall
    m.base(3.9, 'stone')
    m.wall('brick', box2(-1.7, -1.05, 1.7, 1.4), 0, 1.3, cap=False), m.vault('paint', -1.8, -1.12, 1.8, 1.47, 1.3, 1.75, 'y', 12), m.vault('cream', -1.7, -1.05, 1.7, 1.4, 1.3, 1.66, 'y', 12, end='cream')
    m.vault('glass', -0.7, -1.0, 0.7, 1.35, 2.72, 0.5, 'y', 6, end='glass')
    for k in range(5):                            # a fan of glass over the doors
        a0, a1 = math.pi * (k + 0.07) / 5, math.pi * (k + 0.93) / 5
        m.raw('window').face([(math.cos(a0) * 0.35, -1.09, 1.42 + math.sin(a0) * 0.35), (math.cos(a0) * 1.4, -1.09, 1.42 + math.sin(a0) * 1.32), (math.cos((a0 + a1) / 2) * 1.44, -1.09, 1.42 + math.sin((a0 + a1) / 2) * 1.36), (math.cos(a1) * 1.4, -1.09, 1.42 + math.sin(a1) * 1.32), (math.cos(a1) * 0.35, -1.09, 1.42 + math.sin(a1) * 0.35)][::-1 if False else 1])
        m.raw('window').face([(math.cos(a1) * -0.35, 1.44, 1.42 + math.sin(a1) * 0.35), (math.cos(a1) * -1.4, 1.44, 1.42 + math.sin(a1) * 1.32), (math.cos(a0) * -1.4, 1.44, 1.42 + math.sin(a0) * 1.32), (math.cos(a0) * -0.35, 1.44, 1.42 + math.sin(a0) * 0.35)][::-1])
    for x in (-1.1, 0, 1.1):
        m.window((x - 0.4, -1.05), (x + 0.4, -1.05), 0.06, 1.02, 'white', None, True, 'dark' if x else 'window')
    m.awning(-1.66, -0.55, -1.08, 1.22, 5, 'green', 'white', 0.5), m.awning(0.55, 1.66, -1.08, 1.22, 5, 'red', 'white', 0.5)
    for x, c in ((-1.45, 'orange'), (0.85, 'green')):
        m['wood'].box((x, -1.6, 0.1), (x + 0.6, -1.25, 0.36), bev=0.02), m[c].blob((x + 0.3, -1.42, 0.38), (0.26, 0.15, 0.09), seg=8, rings=4)
    m.windows('l', -1.7, [-0.4, 0.7], [0.4], 0.6, 0.6), m.windows('r', 1.7, [-0.4, 0.7], [0.4], 0.6, 0.6)
    m.done()

    m = Model('shop3_a', 9)                       # the department store, with a dome on its corner
    m.base(7.8, 'stone')
    w = box2(-3.4, -2.6, 3.4, 3.2, 0.9, 4)
    m.wall('stone', w, 0, 1.7, cap=False), m.wall('cream', w, 1.7, 5.9, cap=False)
    s = m.split(w, 1.05)
    m.glaze(s, 0.2, 1.35, u=0.08), m.band('white', w, 1.6, 0.16, 0.1), m.band('white', w, 5.7, 0.24, 0.16)
    for z in (2.0, 3.3, 4.55):
        m.glaze(s, z, z + 0.95, u=0.16), m.band('white', w, z + 1.05, 0.07, 0.05)
    m.wall('paint', grow(w, 0.05), 5.94, 6.9, grow(w, -0.75)), m.flat(grow(w, -0.75), 6.9, 'white', 'concreteDark', 0.16)
    for x in (-1.0, 0.4, 1.8):
        m.wall('white', box2(x - 0.34, -2.66, x + 0.34, -2.0), 5.95, 6.55, cap=False), m.vault('paint', x - 0.4, -2.72, x + 0.4, -1.9, 6.5, 0.26, 'y', 6, end='white'), m.window((x - 0.22, -2.66), (x + 0.22, -2.66), 6.02, 0.46)
    t = ring(1.35, 16, -2.35, -1.6)
    m.wall('cream', t, 0, 7.1, cap=False), m.glaze(t, 0.2, 1.4, u=0.06)
    for z in (2.0, 3.3, 4.55, 6.0):
        m.glaze(t, z, z + 0.9, u=0.16)
    m.band('white', t, 1.6, 0.16, 0.1), m.band('white', t, 7.0, 0.2, 0.16), m.dome('copper', -2.35, -1.6, 7.2, 1.42, 1.35, 16, 5), m.wall('white', ring(0.34, 8, -2.35, -1.6), 8.45, 8.95), m.dome('gold', -2.35, -1.6, 8.95, 0.4, 0.4, 8, 3, 'gold')
    m.vault('window', -0.6, -0.8, 2.2, 1.9, 6.95, 0.8, 'x', 8, end='white')
    for x in (-0.4, 0.8, 2.0):
        m.awning(x - 0.5, x + 0.5, -2.62, 1.5, 4, 'paint', 'white', 0.45)
    m.wall('paint', box2(-3.0, -3.35, -1.7, -2.6, 0.3, 3), 1.42, 1.56), m.plant(1.6, 2.4, 6.93), m.plant(-1.9, 2.0, 6.93)
    for x in (0.0, 1.4, 2.8):
        m.wall('lawn', ring(0.36, 8, x, -3.35), 0.05, 0.14), m.tree(x, -3.35, 1.4, 'leaf2', 0.36)
    m.done()

    m = Model('shop3_b', 9)                       # the mall: a street of glass between two rounded halls
    m.base(7.8)
    for x0, x1, mat, h in ((-3.5, -0.9, 'paint', 3.7), (0.9, 3.5, 'white', 4.6)):
        w = box2(x0, -2.8, x1, 3.2, 0.8, 4)
        m.wall(mat, w, 0, h, cap=False), m.glaze(m.split(w, 0.95), 0.15, 1.35, u=0.06), m.flat(w, h, 'white', 'lawn', 0.2), m.band('white', w, 1.5, 0.12, 0.08)
        m.quad('lamp', (x0 + 0.8, -2.8), (x1 - 0.8, -2.8), h - 1.0, h - 0.5, 0.04)
        for k in range(4):
            m.bush((x0 + x1) / 2 + (0.6 if k % 2 else -0.6), -1.8 + k * 1.3, 0.34, z=h + 0.03)
        for k in range(5):
            y = -1.7 + k * 0.95
            m.windows('l' if x0 < 0 else 'r', x0 if x0 < 0 else x1, [y], [2.1] if h < 4 else [2.1, 3.2], 0.5, 0.6)
    m.wall('window', box2(-0.95, -2.5, 0.95, 3.0), 0, 3.4, cap=False), m.vault('window', -0.95, -2.5, 0.95, 3.0, 3.4, 1.5, 'y', 8, end='window')
    with m.fine():
        for k in range(7):
            y = -2.52 + k * 0.92
            m.vault('white', -0.98, y, 0.98, y + 0.07, 3.4, 1.55, 'y', 8)
        for z in (1.1, 2.2, 3.3):
            m.quad('white', (-0.95, -2.5), (0.95, -2.5), z, z + 0.06, 0.02)
    m.door(-0.3, -2.52, 0.5, 1.0, 'dark', None), m.door(0.3, -2.52, 0.5, 1.0, 'dark', None), m.wall('paint', box2(-1.0, -3.2, 1.0, -2.5, 0.25, 3), 1.2, 1.32)
    for x in (-3.0, -1.7, 1.7, 3.0):
        m.wall('lawn', ring(0.36, 8, x, -3.4), 0.05, 0.14), m.tree(x, -3.4, 1.4, 'leaf2' if x > 0 else 'leaf', 0.38)
    m.done()


# ---- School and clinic ---------------------------------------------------------------------------------------------------
def civic():
    m = Model('school', 9)
    m.base(7.8, 'lawn')
    w = box2(-3.4, 0.2, 3.4, 3.0)
    m.wall('brick', w, 0, 2.3, cap=False), m.hip('paint', -3.4, 0.2, 3.4, 3.0, 2.3, 1.2, 0.26), m.band('white', w, 1.14, 0.08, 0.04)
    c = box2(-1.0, -0.5, 1.0, 1.2)
    m.wall('brick', c, 0, 2.7, cap=False), m.gable('paint', -1.0, 1.0, -0.5, 1.2, 2.7, 0.95, over=0.16, along='y', wall='cream')
    m.wall('white', box2(-0.36, 0.0, 0.36, 0.72), 3.3, 4.5), m.wall('paint', box2(-0.5, -0.14, 0.5, 0.86), 4.5, 5.3, box2(-0.02, 0.34, 0.02, 0.38)), m.window((-0.22, 0.0), (0.22, 0.0), 3.72, 0.62, None, None, True, 'dark')
    with m.fine():
        m['gold'].blob((0, 0.02, 4.0), (0.12, 0.05, 0.14), seg=7, rings=4)
    m['white'].cyl((0, -0.52, 2.98), 0.27, 0.06, axis=(0, 1, 0), seg=14), m['dark'].box((-0.015, -0.57, 2.96), (0.015, -0.55, 3.18), bev=0).box((-0.015, -0.57, 2.96), (0.15, -0.55, 2.99), bev=0)
    m.door(0, -0.5, 0.8, 1.05, 'green', None, True), m.window((-0.75, -0.5), (0.75, -0.5), 1.4, 0.72)
    for k in range(3):
        m['stone'].box((-0.7, -0.75 - k * 0.14, 0), (0.7, -0.45, 0.24 - k * 0.07), bev=0)
    m.rows(w, [0.36, 1.4], 0.52, 0.62, 0.26)
    m.raw('asphalt').face([(*q, 0.075) for q in box2(-3.6, -3.5, -0.8, -0.6, 0.3)]), m.path(-0.4, -3.85, 0.4, -0.9)
    with m.fine():                                # the playground: hopscotch, a slide, a swing, a goal
        for k in range(6):
            m.path(-3.3 + k * 0.32, -1.1, -3.05 + k * 0.32, -0.85, 0.09, ('yellow', 'white', 'pink')[k % 3])
        m.path(-3.4, -2.3, -1.0, -2.24, 0.09, 'white')
    m['yellow'].prism([(1.3, -2.6, 0.1), (1.3, -1.6, 1.05), (1.3, -1.6, 1.15), (1.3, -2.6, 0.2)], (0.36, 0, 0)), m['blue'].box((1.26, -1.6, 0.05), (1.7, -1.2, 1.1), bev=0.02)
    m['red'].tube([(2.3, -1.3, 0), (2.5, -1.3, 1.2), (3.5, -1.3, 1.2), (3.7, -1.3, 0)], [0.045] * 4, seg=5)
    with m.fine():
        for x in (2.8, 3.2):
            m['dark'].box((x - 0.12, -1.35, 0.35), (x + 0.12, -1.22, 0.4), bev=0).box((x - 0.12, -1.3, 0.4), (x - 0.1, -1.28, 1.2), bev=0).box((x + 0.1, -1.3, 0.4), (x + 0.12, -1.28, 1.2), bev=0)
    m.wall('sand', ring(0.6, 10, 2.9, -2.6), 0.05, 0.12), m['white'].cyl((-0.65, -3.3, 1.3), 0.03, 2.5, seg=5), m['paint'].box((-0.62, -3.31, 2.1), (0.0, -3.29, 2.5), bev=0)
    fence(m, -3.8, 3.8, -3.78, 0.3, 'white', gap=(-0.5, 0.5))
    garden(m, (-3.4, -3.2, 1.7), (3.4, -3.3, 1.8), (3.5, -0.4, 1.5), (-3.5, -0.2, 1.4), (1.0, -3.4, 0), (1.5, -3.45, 0))
    m.done()

    m = Model('clinic', 9)
    m.base(7.8)
    a, b = box2(-3.4, -0.6, 3.0, 2.9, 1.1, 5), box2(-1.0, -2.3, 1.7, 0.4, 0.9, 5)
    m.wall('white', a, 0, 4.4, cap=False), m.wall('white', b, 0, 2.6, cap=False), m.flat(b, 2.6, 'white', 'lawn', 0.2)
    s = m.split(a, 0.85)
    for z in (0.4, 1.4, 2.4, 3.4):
        m.glaze(s, z, z + 0.52, u=0.06)
    m.band('paint', a, 2.12, 0.12, 0.05), m.band('paint', a, 4.12, 0.14, 0.06), m.flat(a, 4.4, 'white', 'concreteDark', 0.24), m.glaze(m.split(b, 0.7), 0.16, 1.2, u=0.05), m.glaze(m.split(b, 0.7), 1.6, 2.2, u=0.06)
    m.wall('paint', box2(-0.7, -3.1, 1.4, -2.1, 0.4, 4), 1.3, 1.44)
    for x in (-0.5, 1.2):
        m['steel'].cyl((x, -2.9, 0.65), 0.05, 1.3, seg=6)
    m.wall('white', box2(-2.6, -0.8, -1.6, -0.5, 0.1, 2), 3.0, 5.2), m.raw('red').face([(-2.24, -0.83, 3.75), (-1.96, -0.83, 3.75), (-1.96, -0.83, 4.65), (-2.24, -0.83, 4.65)]).face([(-2.5, -0.84, 4.07), (-1.7, -0.84, 4.07), (-1.7, -0.84, 4.33), (-2.5, -0.84, 4.33)])
    m.wall('asphalt', ring(1.15, 18, 1.3, 1.5), 4.42, 4.72), m.raw('yellow').face([(*q, 4.73) for q in ring(1.0, 18, 1.3, 1.5)]), m.raw('asphalt').face([(*q, 4.74) for q in ring(0.88, 18, 1.3, 1.5)])
    m.path(0.95, 1.05, 1.1, 1.95, 4.75, 'white'), m.path(1.5, 1.05, 1.65, 1.95, 4.75, 'white'), m.path(1.1, 1.42, 1.5, 1.58, 4.75, 'white')
    m.raw('asphalt').face([(*q, 0.075) for q in box2(1.9, -3.7, 3.7, -0.9, 0.3)])
    m['white'].box((2.45, -2.9, 0.2), (3.15, -1.5, 0.95), bev=0.08), m['paint'].box((2.43, -2.92, 0.45), (3.17, -1.48, 0.56), bev=0), m['window'].box((2.52, -2.93, 0.6), (3.08, -2.4, 0.86), bev=0), m['fire'].box((2.6, -2.5, 0.95), (3.0, -2.38, 1.04), bev=0)
    with m.fine():
        for y in (-2.6, -1.8):
            m['dark'].cyl((2.8, y, 0.2), 0.15, 0.74, axis=(1, 0, 0), seg=9)
    m.wall('lawn', box2(-3.7, -3.7, -1.3, -1.0, 0.5, 3), 0.05, 0.1), garden(m, (-3.0, -3.0, 1.8), (-2.0, -2.2, 1.5), (-3.2, -1.6, 0), (-2.4, -3.3, 0), (3.5, 3.4, 1.5), (-3.5, 3.4, 1.4))
    m.done()


def town():
    houses(), flats(), towers(), offices(), shops(), civic()
