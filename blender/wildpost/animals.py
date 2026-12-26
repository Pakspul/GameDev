"""Wildpost's animals as figurines, in the colours of their stamps (games/wildpost/src/animals.js). They look towards -Y and
stand on z = 0. Big heads and eyes, because on the map they're about as big as a fingernail."""
import math

from kit import FLAP, Model, fade, lin, mix

INK, WHITE = '#20263a', '#fffdf6'


def eyes(m, x, y, z, r=.026, glint=True):
    for s in (-1, 1):
        m.ball(r, INK, (s * x, y, z), seg=8, rings=6)
        if glint:
            m.ball(r * .38, WHITE, (s * x + r * .3, y - r * .75, z + r * .5), seg=5, rings=4)


def two(f):
    for s in (-1, 1):
        f(s)


def beast(name, coat, belly, L=.3, W=.15, H=.16, B=.15, head=(.13, .13), at=(0, -.3, .42), snout=(.07, .08, .055), muzzle=None,
          leg=.038, socks=None, nose=INK, back=None, eye=.026, neck=.1):
    """A four-legged body. L, W, B: half length, width and height of the body; H: length of the legs; head: (width, height),
    at: where; snout: (width, length, height)."""
    m = Model(name)
    back = back or coat
    z = H + B * .85

    def fur(p, n):
        low = mix(belly, coat, (p.z - (z - B * .75)) / (B * .7))
        return mix(low, back, (p.z - (z + B * .35)) / (B * .5))
    m.ball(1, fur, (0, .02, z), (W, L, B), seg=16, rings=10)
    for x in (-1, 1):
        for y in (-1, 1):
            m.cone(leg * .95, leg * 1.25, H + B * .4, fade(socks or coat, coat, H * .35, H * .6), (x * W * .6, .02 + y * L * .6, 0), seg=8, smooth=True)
    hx, hy, hz = at
    m.tube([(0, -L * .55, z + B * .1), (0, (hy - L * .55) / 2 - .02, (z + hz) / 2 + .02), (0, hy + .03, hz)], [neck * 1.15, neck, neck * .9], coat, seg=10)
    hw, hh = head
    m.ball(1, coat, at, (hw, hw * .95, hh), seg=16, rings=10)
    sw, sl, sh = snout
    m.ball(1, muzzle or belly, (0, hy - hw * .75, hz - hh * .28), (sw, sl, sh), seg=12, rings=8)
    m.ball(1, nose, (0, hy - hw * .75 - sl * .92, hz - hh * .28 + sh * .45), (.028, .02, .02), seg=8, rings=6)
    eyes(m, hw * .52, hy - hw * .78, hz + hh * .2, eye)
    return m


def ears(m, x, y, z, w, h, c, inner=None, out=18, tip=None, back=-8):
    """Pointed ears."""
    for s in (-1, 1):
        col = fade(c, tip, z + h * .55, z + h * .75) if tip else c
        m.cone(w, .012, h, col, (s * x, y, z), seg=8, size=(1, .55, 1), rot=(back, s * out, 0), smooth=True)
        if inner:
            m.cone(w * .6, .008, h * .72, inner, (s * x, y - w * .38, z + .006), seg=6, size=(1, .4, 1), rot=(back, s * out, 0), smooth=True)


def round_ears(m, x, y, z, r, c, inner):
    for s in (-1, 1):
        m.ball(r, c, (s * x, y, z), (1, .6, 1), seg=10, rings=7)
        m.ball(r * .6, inner, (s * x, y - r * .42, z), (1, .5, 1), seg=8, rings=5)


def flop(m, x, y, z, w, h, c, out=35, inner=None):
    """Ears that hang to the side."""
    for s in (-1, 1):
        m.ball(1, c, (s * (x + h * .45), y, z), (h * .62, w * .45, w), rot=(0, s * out, 0), seg=10, rings=6)
        if inner:
            m.ball(1, inner, (s * (x + h * .45), y - w * .22, z), (h * .42, w * .35, w * .62), rot=(0, s * out, 0), seg=8, rings=5)


def animals():
    # ---- Your first team ----------------------------------------------------------------------------------------
    m = beast('hare', '#c99a6b', '#f3dfc4', L=.2, W=.12, H=.09, B=.13, head=(.125, .125), at=(0, -.2, .36), snout=(.07, .05, .05), nose='#8b4a47', leg=.034)
    for s in (-1, 1):
        m.ball(1, '#c99a6b', (s * .055, -.15, .57), (.036, .024, .16), rot=(-12, s * 10, 0), seg=10, rings=7)
        m.ball(1, '#e9b8a4', (s * .055, -.172, .57), (.021, .014, .12), rot=(-12, s * 10, 0), seg=8, rings=6)
        m.ball(1, '#c99a6b', (s * .1, .12, .13), (.055, .11, .1), seg=10, rings=7)
    m.ball(.06, WHITE, (0, .23, .22), seg=8, rings=6)

    m = Model('duckling')
    m.ball(1, fade('#e6b32f', '#ffd95c', .05, .3), (0, .04, .16), (.15, .2, .14), seg=16, rings=10)
    m.cone(.06, .005, .14, '#e6b32f', (0, .2, .2), rot=(-50, 0, 0), seg=8, smooth=True)
    m.ball(.125, '#ffd95c', (0, -.09, .38), seg=14, rings=10)
    m.ball(1, '#ee7a26', (0, -.215, .35), (.06, .06, .022), seg=10, rings=6)
    m.tube([(0, -.08, .49), (.02, -.09, .54), (.05, -.08, .56)], [.014, .01, .004], '#d79f1f', seg=5)
    two(lambda s: m.ball(1, '#e6b32f', (s * .14, .05, .18), (.03, .11, .075), rot=(12, 0, 0), seg=8, rings=6))
    two(lambda s: m.ball(1, '#ee7a26', (s * .07, 0, .018), (.045, .07, .018), seg=8, rings=5))
    eyes(m, .068, -.195, .41, .026)

    m = beast('kid', '#f4ede0', '#ffffff', L=.18, W=.105, H=.17, B=.11, head=(.11, .115), at=(0, -.21, .44), snout=(.058, .06, .05), nose='#7a5a50', socks='#8d7b67', leg=.028, neck=.075)
    two(lambda s: m.cone(.02, .005, .07, '#8d7b67', (s * .04, -.18, .535), rot=(-15, s * 12, 0), seg=6))
    flop(m, .09, -.19, .46, .035, .1, '#d9cfc0', 25, '#e9b8a4')
    m.ball(1, '#b9a78f', (0, -.285, .49), (.045, .03, .055), seg=8, rings=6)
    m.cone(.03, .008, .09, '#f4ede0', (0, .18, .27), rot=(35, 0, 0), seg=6)

    m = beast('squirrel', '#c96c37', '#f6e2c8', L=.14, W=.095, H=.06, B=.13, head=(.105, .105), at=(0, -.13, .34), snout=(.055, .045, .045), leg=.028, neck=.08)
    ears(m, .06, -.11, .42, .032, .1, '#b75a2d', None, 12)
    m.tube([(0, .1, .1), (0, .24, .14), (0, .29, .3), (0, .22, .46), (0, .13, .52)], [.05, .085, .11, .1, .04], fade('#a84d25', '#df8347', .1, .5), seg=10)
    m.ball(.045, '#8a5a30', (0, -.2, .17), seg=8, rings=6)

    # ---- Woods --------------------------------------------------------------------------------------------------
    m = beast('fox', '#dd6b33', '#fbf0e0', L=.24, W=.115, H=.15, B=.115, head=(.135, .115), at=(0, -.27, .4), snout=(.055, .1, .048), socks='#3b2a2c', leg=.03, neck=.08)
    ears(m, .085, -.24, .47, .05, .14, '#c9552a', '#3b2a2c', 14)
    m.tube([(0, .22, .24), (0, .36, .2), (0, .5, .24), (0, .62, .34)], [.035, .075, .08, .012], lambda p, n: mix('#dd6b33', '#fbf0e0', (p.y - .49) / .03), seg=10)
    two(lambda s: m.ball(1, '#fbf0e0', (s * .07, -.36, .37), (.05, .05, .045), seg=8, rings=6))

    m = beast('badger', '#6d7080', '#31343f', L=.25, W=.16, H=.09, B=.14, head=(.125, .11), at=(0, -.28, .31), snout=(.06, .09, .05), muzzle='#f2efe7', socks='#31343f', leg=.042, back='#9a9dab')
    m.ball(1, '#f2efe7', (0, -.3, .32), (.112, .118, .108), seg=14, rings=9)
    two(lambda s: m.ball(1, '#31343f', (s * .062, -.33, .345), (.036, .105, .075), seg=10, rings=7))
    two(lambda s: m.ball(.02, WHITE, (s * .068, -.425, .355), seg=7, rings=5))
    two(lambda s: m.ball(.014, INK, (s * .069, -.439, .357), seg=6, rings=5))
    round_ears(m, .09, -.24, .41, .036, '#31343f', '#f2efe7')
    m.ball(.05, '#9a9dab', (0, .26, .24), (.8, 1.3, .8), seg=8, rings=6)

    m = beast('elk', '#7f5a43', '#5d4030', L=.32, W=.155, H=.3, B=.165, head=(.105, .105), at=(0, -.42, .7), snout=(.078, .125, .068), muzzle='#a58062', leg=.036, neck=.095, socks='#cdb79c', back='#8f684e')
    flop(m, .08, -.37, .75, .036, .1, '#6d4b38', -15)

    def antler(s):
        m.tube([(s * .05, -.38, .79), (s * .16, -.34, .87), (s * .3, -.33, .93), (s * .42, -.36, 1.06)], [.024, .026, .03, .01], '#d9b380', seg=6)
        for x, z, h in ((.17, .88, .13), (.26, .92, .16), (.34, .96, .17)):
            m.cone(.02, .005, h, '#e6c698', (s * x, -.34, z), rot=(10, s * 10, 0), seg=6)
        m.ball(1, '#d9b380', (s * .28, -.335, .945), (.12, .02, .05), rot=(0, s * -28, 0), seg=8, rings=5)
    two(antler)
    m.ball(.045, '#cdb79c', (0, .33, .5), seg=8, rings=6)
    m.cone(.045, .012, .13, '#5d4030', (0, -.42, .52), seg=7)

    # ---- Water --------------------------------------------------------------------------------------------------
    m = beast('otter', '#85604a', '#e8d3b6', L=.29, W=.115, H=.055, B=.105, head=(.12, .1), at=(0, -.3, .3), snout=(.075, .06, .05), leg=.036, neck=.09)
    round_ears(m, .095, -.27, .37, .025, '#6b4a37', '#b98863')
    m.tube([(0, .26, .13), (0, .42, .08), (0, .6, .05)], [.06, .042, .01], '#6b4a37', seg=8)
    two(lambda s: m.tube([(s * .05, -.43, .27), (s * .13, -.44, .285)], .006, '#4b362b', seg=4))

    m = beast('beaver', '#8f5a35', '#c99767', L=.24, W=.17, H=.05, B=.155, head=(.13, .115), at=(0, -.25, .33), snout=(.08, .06, .055), leg=.042)
    round_ears(m, .1, -.21, .43, .034, '#6a3f25', '#b98863')
    m.box(.05, .02, .055, '#fff7e6', (0, -.4, .215), bevel=.006)
    m.ball(1, '#5a4438', (0, .38, .06), (.12, .2, .025), rot=(6, 0, 0), seg=14, rings=6)

    m = Model('swan')
    m.ball(1, fade('#d9e2ec', '#ffffff', .04, .2), (0, .06, .18), (.17, .28, .15), seg=16, rings=10)
    for s in (-1, 1):
        m.ball(1, '#ffffff', (s * .135, .12, .25), (.05, .25, .12), rot=(12, 0, s * 6), seg=12, rings=8)
        m.ball(1, '#dfe7f0', (s * .12, .3, .31), (.035, .13, .055), rot=(24, 0, s * 4), seg=8, rings=6)
    m.cone(.08, .01, .16, '#ffffff', (0, .3, .22), rot=(-55, 0, 0), seg=8, smooth=True)
    m.tube([(0, -.13, .2), (0, -.27, .28), (0, -.3, .42), (0, -.22, .56), (0, -.2, .67), (0, -.26, .74)], [.085, .065, .048, .043, .045, .05], '#ffffff', seg=10)
    m.ball(1, '#ffffff', (0, -.29, .745), (.062, .08, .06), seg=12, rings=8)
    m.cone(.034, .012, .12, '#ee7e2d', (0, -.35, .74), rot=(100, 0, 0), seg=8, smooth=True)
    m.ball(.026, INK, (0, -.365, .762), seg=8, rings=6)
    eyes(m, .045, -.335, .765, .014, False)

    # ---- Rock ---------------------------------------------------------------------------------------------------
    m = beast('goat', '#f0eadd', '#cfc6b6', L=.25, W=.135, H=.19, B=.14, head=(.105, .115), at=(0, -.31, .54), snout=(.06, .085, .055), nose='#7a5a50', socks='#8a7a68', leg=.034, neck=.085)
    two(lambda s: m.tube([(s * .045, -.29, .63), (s * .065, -.24, .73), (s * .09, -.14, .79), (s * .11, -.04, .78)], [.026, .024, .018, .005], '#8a7a68', seg=7))
    flop(m, .085, -.28, .565, .034, .095, '#cfc6b6', 25)
    m.cone(.035, .006, .12, '#cfc6b6', (0, -.4, .47), rot=(180, 0, 0), seg=7)
    m.cone(.035, .008, .1, '#f0eadd', (0, .25, .4), rot=(35, 0, 0), seg=6)

    m = beast('lynx', '#cfa46d', '#f7ecd8', L=.26, W=.13, H=.17, B=.125, head=(.14, .12), at=(0, -.28, .43), snout=(.07, .055, .05), nose='#9b4b47', leg=.036, back='#b98d5a')
    ears(m, .09, -.25, .51, .046, .15, '#b98d5a', '#efe0c6', 14, tip=INK)
    two(lambda s: m.cone(.06, .008, .13, '#efe0c6', (s * .11, -.27, .4), rot=(0, s * 150, 0), seg=7, size=(1, .5, 1)))
    m.tube([(0, .25, .33), (0, .33, .38), (0, .36, .44)], [.038, .038, .03], fade('#cfa46d', INK, .395, .41), seg=8)
    for x, y, z in ((.09, .1, .36), (-.08, .02, .375), (.05, .19, .36), (-.1, .16, .345), (.085, -.06, .365), (0, .08, .395)):
        m.ball(1, '#7c5733', (x, y, z), (.026, .034, .016), seg=7, rings=5)

    m = beast('ibex', '#a98e71', '#d8c5a8', L=.28, W=.145, H=.22, B=.15, head=(.105, .115), at=(0, -.33, .6), snout=(.062, .09, .056), socks='#6f6152', leg=.036, neck=.095, back='#8f7760')

    def horn(s):
        pts = [(s * (.045 + .15 * t), -.31 + .36 * math.sin(t * 2.2), .69 + .34 * math.sin(t * 2.5) * (1 - .12 * t)) for t in [i / 8 for i in range(9)]]
        m.tube(pts, [.038 - .031 * i / 8 for i in range(9)], '#6f6152', seg=7)
        for i in range(1, 7):
            m.ball(.041 - .029 * i / 8, '#94836f', pts[i], seg=7, rings=5)
    two(horn)
    flop(m, .085, -.3, .625, .032, .085, '#8f7760', 20)
    m.cone(.03, .006, .1, '#6f6152', (0, -.42, .53), rot=(180, 0, 0), seg=7)

    # ---- Everywhere ---------------------------------------------------------------------------------------------
    m = beast('pony', '#b9794a', '#d9a878', L=.31, W=.155, H=.24, B=.16, head=(.105, .125), at=(0, -.4, .66), snout=(.075, .12, .07), muzzle='#e8cda8', socks='#fdf6e6', leg=.042, neck=.1)
    ears(m, .06, -.36, .76, .034, .09, '#b9794a', '#e8cda8', 8)
    for y, z, r in ((-.39, .79, .055), (-.3, .775, .06), (-.24, .71, .065), (-.19, .63, .065), (-.16, .55, .06)):
        m.ball(r, '#f4dfae', (0, y, z), (.75, 1.1, 1), seg=8, rings=6)
    m.ball(.045, '#f4dfae', (0, -.46, .77), (.8, .8, 1.1), seg=8, rings=6)
    m.tube([(0, .3, .5), (0, .4, .44), (0, .43, .28), (0, .4, .14)], [.045, .065, .06, .012], '#f4dfae', seg=8)
    m.box(.33, .2, .03, '#3a6ea5', (0, .02, .515), bevel=.012)

    m = beast('sheepdog', '#31343f', '#fbf7ee', L=.25, W=.14, H=.15, B=.135, head=(.13, .12), at=(0, -.28, .45), snout=(.065, .085, .052), muzzle='#fbf7ee', socks='#fbf7ee', leg=.036)
    m.ball(1, '#fbf7ee', (0, -.24, .32), (.12, .1, .12), seg=12, rings=8)
    m.ball(1, '#fbf7ee', (0, -.375, .48), (.035, .05, .085), seg=8, rings=6)
    two(lambda s: m.ball(1, '#23252f', (s * .125, -.26, .475), (.035, .055, .09), rot=(0, s * -28, 0), seg=9, rings=6))
    m.tube([(0, .23, .33), (0, .35, .4), (0, .42, .52)], [.045, .06, .014], lambda p, n: mix('#31343f', '#fbf7ee', (p.z - .43) / .03), seg=8)
    m.ball(1, '#e8707a', (0, -.445, .375), (.024, .016, .035), seg=7, rings=5)

    # ---- Berries ------------------------------------------------------------------------------------------------
    m = Model('hedgehog')
    m.lump(1, fade('#5b4030', '#a37b58', .05, .36), (0, .05, .17), (.175, .21, .185), 3, .06, 2)
    for i in range(70):                          # spines, in a spiral over the back
        t, a = (i + .5) / 70, i * 2.399963
        z = 1 - t * 1.05
        r = math.sqrt(max(0, 1 - z * z))
        x, y = math.cos(a) * r, math.sin(a) * r
        if y > -.62 or z > .5:
            m.cone(.022, .002, .085, '#ead0a5' if i % 3 else '#7a573e', (x * .165, .05 + y * .195, .17 + z * .175), seg=4, rot=(-math.degrees(math.atan2(y + .35, max(.12, z))), math.degrees(math.atan2(x, max(.12, abs(z) + .2))), 0))
    m.ball(1, '#e8cda8', (0, -.13, .13), (.105, .11, .095), seg=12, rings=8)
    m.cone(.05, .016, .1, '#e8cda8', (0, -.2, .125), rot=(96, 0, 0), seg=8, smooth=True)
    m.ball(.026, INK, (0, -.305, .118), seg=8, rings=6)
    eyes(m, .05, -.215, .165, .022)
    round_ears(m, .082, -.14, .215, .028, '#c9a57d', '#e9b8a4')
    two(lambda s: m.ball(1, '#c9a57d', (s * .08, -.08, .02), (.03, .05, .02), seg=7, rings=5))

    m = beast('bear', '#7a4f36', '#94674a', L=.3, W=.2, H=.12, B=.2, head=(.165, .15), at=(0, -.33, .47), snout=(.08, .08, .062), muzzle='#d3a77f', leg=.062, neck=.14)
    round_ears(m, .12, -.28, .6, .05, '#7a4f36', '#d3a77f')
    m.ball(.045, '#7a4f36', (0, .32, .34), seg=8, rings=6)

    # ---- With wings -------------------------------------------------------------------------------------------------
    def bird(name, coat, chest, r, beak, wing, tail, tall=.0, span=.32, low=None):
        m = Model(name)
        m.ball(1, lambda p, n: lin(chest) if n.y < -.25 and p.z < .3 + tall else lin(coat), (0, .02, .22), (r, r * 1.15, r * 1.15 + tall * .5), seg=16, rings=10, facet=True)
        for s in (-1, 1):
            out = [(0, -.09), (span * .55, -.11), (span, -.03), (span * .97, .05), (span * .8, .06), (span * .74, .12), (span * .55, .11), (span * .48, .17), (span * .25, .15), (0, .13)]
            pts = [(s * x, y) for x, y in out]
            m.slab(pts if s > 0 else pts[::-1], .025, wing if low is None else (lambda p, n, a=wing, b=low: mix(a, b, (abs(p.x) - span * .72) / .02)), (s * r * .7, .04, .27), rot=(0, s * -9, 0), fx=FLAP)
        m.slab([(-.05, 0), (-.085, tail), (0, tail * 1.08), (.085, tail), (.05, 0)], .022, wing, (0, r * .8, .22), rot=(8, 0, 0))
        two(lambda s: m.tube([(s * .05, 0, .13), (s * .05, -.01, .03), (s * .05, -.06, .012)], [.013, .012, .01], beak, seg=5))
        return m
    m = bird('magpie', INK, '#ffffff', .125, '#3a3d4a', '#2b4a7c', .34, low='#ffffff')
    m.ball(.1, INK, (0, -.1, .4), seg=12, rings=8)
    m.cone(.03, .006, .11, '#4a4d5a', (0, -.19, .39), rot=(95, 0, 0), seg=7, smooth=True)
    two(lambda s: m.ball(.026, WHITE, (s * .058, -.17, .425), seg=8, rings=6))
    two(lambda s: m.ball(.016, INK, (s * .062, -.19, .428), seg=6, rings=5))

    m = bird('owl', '#8d6a4a', '#ead7b4', .15, '#d9a03a', '#7a583b', .13, .06)
    m.ball(1, '#8d6a4a', (0, -.04, .46), (.16, .135, .135), seg=14, rings=10)
    for s in (-1, 1):
        m.ball(1, '#f3e4c6', (s * .066, -.13, .47), (.074, .045, .076), seg=12, rings=8)
        m.ball(.044, '#f0b429', (s * .064, -.155, .48), seg=10, rings=7)
        m.ball(.026, INK, (s * .062, -.185, .484), seg=8, rings=6)
        m.cone(.035, .004, .1, '#7a583b', (s * .1, -.05, .56), rot=(0, s * 22, 0), seg=6)
    m.cone(.024, .004, .07, '#d9a03a', (0, -.18, .45), rot=(160, 0, 0), seg=6)

    m = bird('eagle', '#6b472f', '#7f583b', .15, '#f0b429', '#5a3a27', .22, span=.62, low='#3e281c')
    m.ball(1, '#fdfaf2', (0, -.14, .36), (.098, .11, .098), seg=12, rings=9)
    m.ball(1, '#fdfaf2', (0, -.08, .3), (.105, .1, .1), seg=12, rings=8)
    m.cone(.04, .006, .12, '#f0b429', (0, -.23, .355), rot=(112, 0, 0), seg=8, smooth=True)
    eyes(m, .052, -.225, .385, .019, False)
