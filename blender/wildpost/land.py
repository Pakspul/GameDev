"""Wildpost's land: a tile per kind and strength in a few versions, what stands on it, and the couriers."""
import math
import random

import bmesh
from kit import FLAP, GLOW, SWAY, Model, fade, lin, mix, rough  # noqa: F401

HEX = [(math.sin(math.pi / 3 * i), math.cos(math.pi / 3 * i)) for i in range(6)]
DEEP = .95                                      # how far a tile's sides go down


def hexagon(r):
    return [(x * r, y * r) for x, y in HEX][::-1]


def edge(k, n=4):
    """Point k of a hexagon with n points a side, radius 1."""
    (x, y), (u, v), t = HEX[k // n % 6], HEX[(k // n + 1) % 6], (k % n) / n
    return x + (u - x) * t, y + (v - y) * t


def ground(m, top, side, bump=.02, seed=0, lip=.1, edge_color=None):
    """The tile itself: a softly dented top with a rounded edge, and earth below it."""
    bm, n = bmesh.new(), 24
    rows = []
    for r, z in ((.3, 0), (.6, 0), (.88, 0), (.955, -.012), (.985, -.05), (.985, -lip)):
        row = []
        for k in range(n):
            x, y = edge(k)
            p = (x * r, y * r)
            row.append(bm.verts.new((*p, z + (bump * rough((*p, 0), 2.4, seed) if r < .9 else 0))))
        rows.append(row)
    mid = bm.verts.new((0, 0, 0))
    for k in range(n):
        bm.faces.new((mid, rows[0][k], rows[0][(k + 1) % n]))
    for a, b in zip(rows, rows[1:]):
        for k in range(n):
            bm.faces.new((a[k], b[k], b[(k + 1) % n], a[(k + 1) % n]))
    base = lin(top)

    def paint(p, nn):
        t = .5 + .9 * rough(p, 1.7, seed + 3) + .35 * rough(p, 5, seed)
        return mix(base * .8, base * 1.16 + .012, t)
    m.add(bm, paint, smooth=True)
    bm = bmesh.new()
    rows = [[bm.verts.new((x * r, y * r, z)) for x, y in HEX] for r, z in ((.965, -lip + .02), (.962, -lip - .09), (.93, -DEEP))]
    for a, b in zip(rows, rows[1:]):
        for k in range(6):
            bm.faces.new((a[k], b[k], b[(k + 1) % 6], a[(k + 1) % 6]))
    m.add(bm, fade(mix(side, '#000000', .2), mix(side, '#ffffff', .12), -.8, -.15))


def pine(m, x, y, s, R, light='#4aa865', dark='#1f6348'):
    m.place(x, y, 0, R.uniform(0, 360), s, tip=R.uniform(-3, 3))
    hue = R.uniform(0, .5)
    a, b = mix(dark, '#2c7a45', hue), mix(light, '#7cbb55', hue * .8)
    m.cone(.05, .04, .2, '#7a4f30', seg=5)
    for r, z, h in ((.27, .13, .34), (.215, .33, .31), (.15, .53, .3)):
        m.cone(r, .008, h, lambda p, n, z=z, s=s: mix(a, b, (p.z / s - z) / .26 * .8 + .1), (0, 0, z), seg=9, fx=SWAY)
    m.place()


def leafy(m, x, y, s, R):
    m.place(x, y, 0, R.uniform(0, 360), s)
    m.cone(.05, .035, .3, '#7a4f30', seg=5)
    c = R.choice((('#4e8f3a', '#a5cf55'), ('#3f8a4a', '#86c763')))
    for u, v, z, r in ((0, 0, .5, .24), (.13, .05, .38, .17), (-.13, -.04, .4, .16)):
        m.lump(r, fade(c[0], c[1], .3 * s, .72 * s), (u, v, z), seed=R.random() * 9, fine=2, amount=.3, fx=SWAY, smooth=False)
    m.place()


def tuft(m, x, y, R, c=('#6d9c3a', '#a9cf5c')):
    for k in range(3):
        m.cone(.022, .002, R.uniform(.11, .17), fade(c[0], c[1], 0, .14), (x + (k - 1) * .04, y + R.uniform(-.02, .02), 0), seg=3, rot=(R.uniform(-14, 14), (k - 1) * 20, 0), fx=SWAY)


def flower(m, x, y, R):
    c = R.choice(('#ffffff', '#ffd257', '#f4808f', '#ffffff', '#a98be0'))
    h = R.uniform(.09, .14)
    m.cone(.01, .008, h, '#5f9438', (x, y, 0), seg=3, fx=SWAY)
    m.cone(.05, .036, .022, c, (x, y, h), seg=6, fx=SWAY)
    m.cone(.018, .012, .016, '#f0a52a' if c != '#ffd257' else '#c97b1c', (x, y, h + .02), seg=5, fx=SWAY)


def stone(m, x, y, r, R, c='#a7a59d'):
    m.lump(r, c, (x, y, r * .3), (1.15, 1, .75), seed=R.random() * 9, fine=1)


def spots(R, n, gap, r=.72, keep=lambda x, y: True, tries=400):
    out = []
    for _ in range(tries):
        if len(out) == n:
            break
        a, d = R.uniform(0, 2 * math.pi), r * math.sqrt(R.random())
        x, y = math.cos(a) * d, math.sin(a) * d
        if keep(x, y) and all(math.hypot(x - u, y - v) > gap for u, v in out):
            out.append((x, y))
    return sorted(out, key=lambda p: -p[1])


def meadow(m, R, seed, top='#a9d05a', n=7, keep=lambda x, y: True):
    ground(m, top, '#a8764a', .035, seed)
    for i, (x, y) in enumerate(spots(R, n, .24, .74, keep)):
        if i % 5 in (0, 3):
            flower(m, x, y, R)
        elif i == 4 and seed % 2:
            stone(m, x, y, .07, R)
        else:
            tuft(m, x, y, R)


def crag(m, x, y, r, h, R, low, high, snow=None, line=.6, fine=3, at=0, lumps=1):
    """A rock with ridges, faceted; snow on what lies flat enough above `line`."""
    bm, s = bmesh.new(), R.random() * 40
    bmesh.ops.create_icosphere(bm, subdivisions=fine, radius=1)
    for v in list(bm.verts):
        q = v.co.copy()
        a, z = math.atan2(q.y, q.x), max(0, q.z)
        ridge = 1 + lumps * (.3 * rough((math.cos(a), math.sin(a), z), 1.3, s) + .2 * rough((math.cos(a) * 2, math.sin(a) * 2, z * 1.5), 1.8, s + 5))
        d = min(1, math.hypot(q.x, q.y) * 2.6) * r * ((1 - z) ** .85 * .96 + .04) * ridge
        v.co = (math.cos(a) * d, math.sin(a) * d, z * h * (1 + .12 * rough((q.x, q.y, 0), 2, s)) - .03)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.co.z < -.029 for v in f.verts)], context='FACES')

    def paint(p, n):
        z = (p.z - at) / h
        if snow and z > line + .16 * rough(p, 5, s) and n.z > .1:
            return lin(snow)
        return mix(low, high, z * 1.1 + .25 * rough(p, 3, s))
    m.add(bm, paint, (x, y, at), facet=True)


def land():
    for v in range(4):
        R = random.Random(100 + v)
        m = Model(f'm{v}')
        meadow(m, R, v)
        if v == 1:
            m.lump(.17, fade('#4c8a3c', '#83bb55', 0, .22), (-.42, .36, .08), (1.2, 1, .9), 3, fx=SWAY)
            m.lump(.12, fade('#4c8a3c', '#83bb55', 0, .2), (-.22, .5, .06), (1.1, 1, .9), 5, fx=SWAY)
        if v == 3:
            leafy(m, .42, .38, .8, R)
    # Woods and rock: strength 1 to 3
    for n, trees in ((1, 3), (2, 6), (3, 10)):
        for v in range(3):
            R = random.Random(n * 10 + v)
            m = Model(f'w{n}{"abc"[v]}')
            ground(m, '#6cb357', '#94683f', .03, n * 3 + v)
            put = spots(R, trees, .29 if n < 3 else .25, .74, lambda x, y: y > -.36 and abs(x) * .5 + abs(y) * .87 < .7)
            for i, (x, y) in enumerate(put):
                s = R.uniform(.82, 1.12) + n * .06
                if v == 1 and i % 4 == 1:
                    leafy(m, x, y, s * 1.05, R)
                else:
                    pine(m, x, y, s, R)
            for x, y in spots(R, 5, .2, .75, lambda x, y: all(math.hypot(x - a, y - b) > .2 for a, b in put)):
                tuft(m, x, y, R, ('#4c8a3c', '#86bd55'))
    for n, rocks in ((1, [(0, .16, .36, .55)]), (2, [(-.34, .1, .33, .55), (.33, .24, .37, .72)]), (3, [(.02, .42, .4, .98), (-.44, -.02, .32, .62), (.43, .02, .33, .68)])):
        for v in range(3):
            R = random.Random(n * 20 + v)
            m = Model(f'r{n}{"abc"[v]}')
            ground(m, '#d9a578', '#a86f4c', .05, n * 5 + v)
            for x, y, r, h in rocks:
                k = -1 if v == 1 else 1
                crag(m, x * k + R.uniform(-.05, .05), y + R.uniform(-.05, .05), r * R.uniform(.94, 1.1), h * R.uniform(.92, 1.12), R, '#a8653f', '#dca377', '#f6e6d2', .72, 2)
            for x, y in spots(R, 4, .25, .78, lambda x, y: all(math.hypot(x - a, y - b) > .4 for a, b, *_ in rocks)):
                stone(m, x, y, R.uniform(.04, .075), R, '#c58d64')
            if v != 1:
                tuft(m, R.uniform(-.5, .5), -.62, R, ('#8a8a3c', '#c0b25c'))
    for v in range(3):
        R = random.Random(60 + v)
        m = Model(f'x{v}')
        ground(m, '#8d93ae', '#666b85', .05, v)
        crag(m, 0, .04, .78, 1.42 + v * .1, R, '#5b6287', '#a3aac8', '#ffffff', .46, 3)
        crag(m, (-.48, .5, .1)[v], (-.3, -.26, -.55)[v], .3, .5, R, '#565c7c', '#9aa1bf', '#ffffff', .8, 2)

    # Water: the game colours the top itself and lets it ripple. Waves: one more for every strength.
    m = Model('water')
    ground(m, '#ffffff', '#3f8fb5', 0, 0, .12)
    for n, at in ((1, [(0, .1)]), (2, [(-.24, .3), (.22, -.06)]), (3, [(-.05, .46), (.28, .14), (-.28, -.12)])):
        m = Model(f'wave{n}')
        for x, y in at:
            for s in (-1, 1):                    # a crest is two arcs
                pts = [(x + s * .3 * t, y - .1 * math.sin(t * math.pi) + .03, .012 + .02 * math.sin(t * math.pi)) for t in (0, .2, .4, .6, .8, 1)]
                m.tube(pts, [.018, .034, .038, .034, .024, .008], '#ffffff', seg=5, size=(1, 1, .7))
    for v in range(2):
        R = random.Random(80 + v)
        m = Model(f'ice{v}')
        ground(m, '#a5dcf2', '#79b4cf', .012, v, .12)
        for k in range(3):
            a, x, y = R.uniform(0, 6.28), R.uniform(-.3, .3), R.uniform(-.3, .3)
            pts = [(x, y, .004)]
            for q in range(3):
                a += R.uniform(-.6, .6)
                x, y = x + math.cos(a) * .2, y + math.sin(a) * .2
                pts.append((x, y, .004))
            m.tube(pts, [.012, .01, .008, .002], '#5fa9cb', seg=4, size=(1, 1, .5))
        for x, y in spots(R, 2, .5, .6):
            m.lump(.17, '#ffffff', (x, y, 0), (1.3, 1, .28), R.random() * 9, smooth=True)

    # A hut to rest at, with the light on
    R = random.Random(5)
    m = Model('hut')
    meadow(m, R, 7, n=6, keep=lambda x, y: (y < -.42 or abs(x) > .6) and abs(x) > .2)
    m.place(0, .12, 0, 0, 1.06)
    m.box(.78, .6, .08, '#a19b92', (0, 0, -.02), bevel=.02)
    m.box(.7, .52, .4, '#f2dfba', (0, 0, .05), bevel=.015)
    for x in (-.35, .35):
        for y in (-.26, .26):
            m.box(.07, .07, .42, '#8a4b2f', (x, y, .05), bevel=.012)
    m.box(.72, .05, .06, '#8a4b2f', (0, -.262, .38), bevel=.01)
    roof = [(-.52, .36), (0, .84), (.52, .36), (.47, .3), (0, .73), (-.47, .3)]
    m.slab(roof, .82, lambda p, n: mix('#b8321f', '#ee5a43', (p.z - .3) / .55 + .3 * rough(p, 6)), (0, .41, 0), rot=(90, 0, 0), bevel=.018)
    m.slab([(-.35, .44), (.35, .44), (0, .76)], .5, '#f2dfba', (0, .25, 0), rot=(90, 0, 0))
    m.box(.17, .03, .27, '#6d3a22', (-.13, -.265, .06), bevel=.012)
    m.box(.19, .03, .17, '#ffcf6b', (.15, -.262, .18), fx=GLOW, bevel=0)
    for a in ((.23, .02, .02, (.15, -.28, .255)), (.02, .02, .19, (.15, -.28, .17)), (.23, .04, .025, (.15, -.285, .15))):
        m.box(*a[:3], '#8a4b2f', a[3], bevel=0)
    m.box(.13, .13, .36, '#9a8f88', (.22, .1, .5), bevel=.015)
    m.box(.17, .17, .04, '#7d736d', (.22, .1, .85), bevel=.01)
    m.place()
    for x, y, h in ((-.7, -.12, .2), (-.6, -.32, .2), (-.42, -.46, .2)):
        m.box(.045, .045, h, '#a9744a', (x, y, 0), bevel=.01)
    m.tube([(-.7, -.12, .14), (-.6, -.32, .14), (-.42, -.46, .14)], .017, '#a9744a', seg=4)

    # Start: a post office sign on a paved square. Finish: the same paving, and the lighthouse
    for name in ('start', 'finish'):
        R = random.Random(9)
        m = Model(name)
        ground(m, '#f0dfba', '#b08a5c', .01, 2)
        for i in range(12):
            a = i * math.pi / 6 + .26
            m.box(.17, .1, .035, ('#d8412f', '#fdfaf2', '#3a6ea5')[i % 3], (math.cos(a) * .72, math.sin(a) * .72, -.012), rot=(0, 0, math.degrees(a) + 90), bevel=.012)
        if name == 'start':
            m.cone(.05, .05, .5, '#7a4f30', (.42, .42, 0), seg=8)
            m.box(.34, .2, .26, '#d8412f', (.42, .4, .42), bevel=.05, seg=2)
            m.box(.2, .01, .03, '#5c150c', (.42, .3, .58), bevel=0)
            m.box(.16, .012, .1, '#fdfaf2', (.42, .298, .45), bevel=0)
    m = Model('lighthouse')
    ground(m, '#f0dfba', '#b08a5c', .01, 2)
    R = random.Random(4)
    for i in range(9):
        a = i * .7 + .3
        m.lump(R.uniform(.09, .16), fade('#7d7f8d', '#b9bac4', 0, .15), (math.cos(a) * .5, .2 + math.sin(a) * .46, .03), seed=i, fine=1)
    m.place(0, .2, 0)
    m.lathe([(.44, 0), (.44, .12), (.4, .14)], '#cfcabd', seg=20, smooth=False)
    H, r0, r1 = 1.75, .33, .2
    for i in range(6):
        a, b = i / 6, (i + 1) / 6
        m.lathe([(r0 + (r1 - r0) * a, .14 + H * a), (r0 + (r1 - r0) * b, .14 + H * b)], '#d8412f' if i % 2 else '#fdfaf2', seg=20)
    m.box(.16, .05, .26, '#6d3a22', (0, -.33, .13), bevel=.02)
    for z in (.75, 1.3):
        m.box(.07, .04, .11, '#33405f', (0, -.33 + z * .07, z), bevel=.01)
    m.lathe([(.2, 1.86), (.31, 1.9), (.31, 1.96), (.2, 1.96)], '#33405f', seg=20, smooth=False)
    for i in range(10):
        a = i * math.pi / 5
        m.box(.018, .018, .13, '#33405f', (math.cos(a) * .285, math.sin(a) * .285, 1.95), bevel=0)
    m.tube([(math.cos(a) * .285, math.sin(a) * .285, 2.08) for a in [i * math.pi / 8 for i in range(17)]], .013, '#33405f', seg=4)
    m.lathe([(.14, 1.96), (.15, 2.05), (.15, 2.2), (.14, 2.24)], '#ffe08a', seg=12, fx=GLOW)
    for i in range(6):
        a = i * math.pi / 3
        m.box(.02, .02, .28, '#33405f', (math.cos(a) * .165, math.sin(a) * .165, 1.96), bevel=0)
    m.lathe([(.24, 2.23), (.2, 2.3), (.1, 2.42), (.02, 2.48)], fade('#a32a1c', '#ec5b45', 2.2, 2.5), seg=16)
    m.ball(.045, '#ffd257', (0, 0, 2.51))
    m.place()

    # Under the outer spots: the beach
    m = Model('beach')
    m.slab(hexagon(1.17), .2, '#f0dfae', (0, 0, -.2), bevel=.05, seg=2)

    # Where somebody walked before: a worn path, and in the water stepping stones
    m = Model('trail')
    R = random.Random(3)
    for i in range(7):
        t = i / 6
        x, y = -.62 + 1.24 * t, -.4 + .1 * math.sin(t * 6.3) + (.05 if i % 2 else -.05)
        m.lump(R.uniform(.075, .095), '#fbeecb', (x, y, .008), (1.35, .95, .3), i, .3, 1)
    m = Model('steps')
    for i in range(5):
        t = i / 4
        m.lump(.13, fade('#8f9099', '#d9d8d6', -.02, .07), (-.58 + 1.16 * t, -.4 + (.07 if i % 2 else -.06), .01), (1.15, .95, .45), i, .25, 1)

    # A parcel. The game draws on the label what's in it.
    m = Model('parcel')
    m.box(.56, .44, .36, lambda p, n: mix('#c98f52', '#e8b97c', p.z / .36 + .2 * rough(p, 5)), bevel=.03, seg=2)
    m.box(.575, .06, .372, '#d8412f', (0, .1, -.004), bevel=.008)
    m.box(.06, .455, .372, '#d8412f', (-.2, 0, -.004), bevel=.008)
    for s in (-1, 1):
        m.ball(.07, '#d8412f', (-.2 + s * .075, .1, .4), (1.2, .6, .55), rot=(0, s * -25, 0), seg=8, rings=5)

    couriers()


COAT = ['#e5432f', '#f4b52c', '#8152cf', '#1f97ab']
HAT = ['#a3281a', '#b57a0c', '#55309b', '#0d6474']


def couriers():
    """A cloak, a wide hat, a post bag, and on the front the mark that tells who it is without colour."""
    for i in range(4):
        m = Model(f'courier{i}')
        coat, hat = COAT[i], HAT[i]
        m.lathe([(.35, 0), (.36, .03), (.34, .06), (.2, .065)], '#fffaf0', seg=28)
        m.lathe([(.27, .06), (.295, .1), (.285, .2), (.235, .38), (.17, .54), (.11, .63), (.07, .66)], fade(mix(coat, '#000000', .3), coat, .05, .5), seg=22)
        m.lathe([(.15, .56), (.165, .6), (.13, .66), (.08, .67)], hat, seg=18)                    # collar
        m.ball(.165, '#f8d2a8', (0, 0, .78), seg=16, rings=10)
        m.ball(.03, '#f0b58b', (0, -.165, .765), seg=8, rings=6)
        for s in (-1, 1):
            m.ball(.02, '#20263a', (s * .062, -.15, .8), seg=8, rings=6)
            m.ball(.035, '#f2a78a', (s * .1, -.125, .75), (1, .5, .8), seg=8, rings=6)
        m.lathe([(.25, -.03), (.26, -.012), (.235, .004), (.15, .012)], hat, (0, .02, .9), seg=24, rot=(-16, 0, 0))   # tipped back: you look from above
        m.lathe([(.168, .005), (.155, .09), (.1, .21), (.05, .31), (.008, .37)], fade(hat, coat, .85, 1.35), (0, .02, .9), seg=18, rot=(-16, 5, 0))
        m.lathe([(.174, .005), (.168, .05)], '#fffaf0', (0, .02, .9), seg=18, rot=(-16, 5, 0))
        m.box(.2, .11, .17, '#9a5f36', (.25, -.08, .22), rot=(0, 0, 62), bevel=.025)               # the bag, a letter sticking out
        m.box(.14, .012, .12, '#fffaf0', (.245, -.075, .32), rot=(0, 12, 62), bevel=0)
        m.box(.07, .118, .05, '#ffd257', (.27, -.07, .25), rot=(0, 0, 62), bevel=.006)
        m.tube([(.2, -.12, .37), (.1, -.19, .47), (-.06, -.17, .57), (-.15, -.04, .6)], .02, '#7a4826', seg=5)
        n = (30, 3, 4, 10)[i]
        out = []
        for k in range(n):
            a = 2 * math.pi * k / n + math.pi / 2 + (math.pi / 4 if i == 2 else 0)
            r = (.085, .115, .105, .115)[i] * (.5 if i == 3 and k % 2 else 1)
            out.append((math.cos(a) * r, math.sin(a) * r))
        m.slab(out, .03, '#ffffff', (-.035, -.265, .27), rot=(76, 0, 0))
