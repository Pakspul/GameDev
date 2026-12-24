"""The container terminal on the river: its gate and office, the cranes, the ship and the tug; and the storage you zone.

The land side is Blender's -Y, as everywhere, so the water is at +Y. What moves is a model of its own: a quay crane is
`port_crane` (the frame, on its rails), `port_boom` (its origin is the hinge, so that it can go up), `port_stay` (the
rods that hold the boom, only drawn when it's down), `port_trolley` and `port_spread`. The game puts the containers in:
one is 1.76 x 0.66 x 0.62, the same as in a station's yard.
"""
from shapes import Model, box2, grow, ring

BOX = (1.9, 0.72, 0.62)                           # room for one container on board: along, across, high
HINGE = (2.05, 5.55)                              # where the boom turns: y and z in the crane
REACH = 6.6                                       # how far the boom goes over the water


def cranes():
    m = Model('port_crane', 6)
    for x in (-1.75, 1.75):
        for y in (-1.8, 1.8):
            m['paint'].box((x - 0.15, y - 0.16, 0.42), (x + 0.15, y + 0.16, 5.4), bev=0.02)
            m['steelDark'].box((x - 0.52, y - 0.13, 0.14), (x + 0.52, y + 0.13, 0.44), bev=0.02)
            for k in (-0.36, -0.12, 0.12, 0.36):
                m['dark'].cyl((x + k, y, 0.12), 0.11, 0.2, axis=(0, 1, 0), seg=8)
        m['paint'].box((x - 0.12, -1.8, 2.5), (x + 0.12, 1.8, 2.78), bev=0.01)
        m['paint'].prism([(x - 0.07, -1.72, 2.76), (x - 0.07, -1.54, 2.76), (x - 0.07, 1.72, 5.2), (x - 0.07, 1.54, 5.2)], (0.14, 0, 0))
        m['white'].box((x - 0.17, -1.99, 0.5), (x + 0.17, -1.94, 1.1), bev=0)
    for y in (-1.8, 1.8):
        m['paint'].box((-1.9, y - 0.14, 5.2), (1.9, y + 0.14, 5.5), bev=0.01)
        m['paint'].box((-1.7, y - 0.1, 2.5), (1.7, y + 0.1, 2.74), bev=0)
    for x in (-0.42, 0.42):                       # the girders the trolley runs on, back over the yard
        m['paint'].box((x - 0.1, -4.6, 5.5), (x + 0.1, HINGE[0], 5.8), bev=0.01)
    m['paint'].box((-0.52, -4.68, 5.48), (0.52, -4.5, 5.82), bev=0)
    for x in (-0.8, 0.8):                         # the mast, and what holds the back
        m['paint'].tube([(x, 1.75, 5.5), (x * 0.55, 1.95, 8.3)], [0.1, 0.08], seg=6)
        m['paint'].tube([(x, -1.75, 5.5), (x * 0.55, 1.9, 8.2)], [0.08, 0.06], seg=6)
        m['steelDark'].tube([(x * 0.55, 1.9, 8.25), (x * 0.52, -4.4, 5.8)], [0.035, 0.035], seg=5)
    m['paint'].box((-0.6, 1.8, 8.2), (0.6, 2.05, 8.42), bev=0.02)
    m['white'].box((-1.05, -3.7, 5.82), (1.05, -1.5, 6.85), bev=0.05), m['paint'].box((-1.1, -3.75, 6.42), (1.1, -1.45, 6.62), bev=0)
    m['steelDark'].box((-1.12, -3.78, 6.85), (1.12, -1.42, 6.93), bev=0)
    m['fire'].blob((0, 1.92, 8.52), (0.09, 0.09, 0.09), seg=6, rings=4)
    with m.fine():
        m.windows('l', -1.05, [-3.0, -2.2], [6.0], 0.42, 0.34), m.windows('r', 1.05, [-3.0, -2.2], [6.0], 0.42, 0.34)
        for k in range(9):                        # stairs up one leg
            z = 0.6 + k * 0.54
            m['yellow'].box((1.9, -1.95 + (k % 2) * 0.1, z), (2.2, -1.5, z + 0.05), bev=0)
        m['yellow'].box((2.17, -1.98, 0.3), (2.21, -1.94, 5.5), bev=0).box((2.17, -1.5, 0.3), (2.21, -1.46, 5.5), bev=0)
        for y in (-1.99, 1.95):
            m['yellow'].box((-1.7, y, 2.95), (1.7, y + 0.03, 2.99), bev=0)
        for x in (-1.3, 1.3):
            m['lamp'].box((x - 0.14, 1.9, 5.08), (x + 0.14, 2.02, 5.2), bev=0).box((x - 0.14, -2.02, 5.08), (x + 0.14, -1.9, 5.2), bev=0)
    m.done()

    m = Model('port_boom', 3)                     # from the hinge, over the water
    for x in (-0.42, 0.42):
        m['paint'].box((x - 0.09, 0.02, -0.05), (x + 0.09, REACH, 0.23), bev=0.01)
    for y in (0.9, 2.3, 3.7, 5.1):
        m['paint'].box((-0.4, y, 0.13), (0.4, y + 0.09, 0.21), bev=0)
    m['paint'].box((-0.52, REACH - 0.05, -0.08), (0.52, REACH + 0.1, 0.26), bev=0.01), m['fire'].blob((0, REACH + 0.05, 0.33), (0.07, 0.07, 0.07), seg=6, rings=4)
    with m.fine():
        for s in (-1, 1):
            m['yellow'].box((s * 0.6 - 0.015, 0.1, 0.5), (s * 0.6 + 0.015, REACH, 0.53), bev=0), m['steelDark'].box((s * 0.6 - 0.09, 0.1, 0.12), (s * 0.6 + 0.09, REACH, 0.15), bev=0)
            for k in range(6):
                m['yellow'].box((s * 0.6 - 0.012, 0.3 + k * 1.2, 0.14), (s * 0.6 + 0.012, 0.33 + k * 1.2, 0.52), bev=0)
    m.done()

    m = Model('port_stay', 3)                     # the rods from the mast to the boom, when it's down
    for s in (-1, 1):
        for y, r in ((3.0, 0.03), (6.1, 0.035)):
            m['steelDark'].tube([(s * 0.44, -0.12, 2.72), (s * 0.42, y, 0.2)], [r, r], seg=5)
    m.done()

    m = Model('port_trolley', 3)                  # hangs under the girders; the driver sits in a glass cab beside the load
    m['steelDark'].box((-0.56, -0.5, -0.24), (0.56, 0.5, -0.06), bev=0.02), m['yellow'].box((-0.3, -0.36, -0.06), (0.3, 0.36, 0.1), bev=0.02)
    m['white'].box((0.62, -0.42, -0.86), (1.12, 0.3, -0.2), bev=0.04), m['window'].box((0.6, -0.36, -0.7), (1.14, 0.33, -0.36), bev=0), m['steelDark'].box((0.5, -0.3, -0.24), (0.9, 0.2, -0.16), bev=0)
    m.done()

    m = Model('port_spread', 3)                   # origin: the top of the box it holds
    m['yellow'].box((-1.84, -0.12, 0.02), (1.84, 0.12, 0.12), bev=0.01)
    for x in (-1.8, 0.0, 1.8):
        m['yellow'].box((x - 0.06, -0.36, 0.0), (x + 0.06, 0.36, 0.1), bev=0)
    m['red'].box((-0.45, -0.2, 0.12), (0.45, 0.2, 0.3), bev=0.02), m.done()

    m = Model('rtg', 4)                           # a yard crane on tyres, over one row of stacks
    for y in (-2.25, 2.25):
        for x in (-0.95, 0.95):
            m['yellow'].box((x - 0.09, y - 0.1, 0.34), (x + 0.09, y + 0.1, 4.0), bev=0.01)
            m['dark'].cyl((x - 0.16, y, 0.17), 0.17, 0.2, axis=(0, 1, 0), seg=10).cyl((x + 0.16, y, 0.17), 0.17, 0.2, axis=(0, 1, 0), seg=10)
        m['yellow'].box((-1.3, y - 0.13, 0.3), (1.3, y + 0.13, 0.52), bev=0.02)
        m['yellow'].box((-0.95, y - 0.08, 3.4), (0.95, y + 0.08, 3.6), bev=0)
    for x in (-0.95, 0.95):
        m['yellow'].box((x - 0.12, -2.75, 3.95), (x + 0.12, 2.75, 4.25), bev=0.02)
    m['white'].box((-0.7, -2.62, 0.55), (0.7, -2.36, 1.25), bev=0.03)
    with m.fine():
        for y in (-2.62, 2.6):
            m['lamp'].box((-0.5, y, 3.82), (0.5, y + 0.06, 3.94), bev=0)
        for x in (-1.08, 1.05):
            m['red'].box((x, -2.75, 4.27), (x + 0.03, 2.75, 4.31), bev=0)
    m.done()


def ships():
    def hull(bow, w, stern):
        """The outline of a ship at one height: its bow at -Y, w half as wide as it is."""
        R = [(0.62 * w, bow + 0.95), (0.88 * w, bow + 2.0), (w, bow + 3.6), (w, stern - 1.5), (0.9 * w, stern)]
        return [(0.0, bow)] + R + [(-x, y) for x, y in reversed(R)]

    m = Model('ship', 22)                         # 18.6 long, z = 0 is the water
    lo, mid, top, rail = hull(-8.3, 1.8, 8.2), hull(-8.7, 1.98, 8.7), hull(-9.2, 2.02, 9.1), hull(-9.35, 2.05, 9.15)
    m.loft('brickDark', [(lo, -0.5), (mid, 0.08)], cap=False), m.loft('white', [(mid, 0.08), (grow(mid, 0.012), 0.16)], cap=False), m.loft('paint', [(grow(mid, 0.012), 0.16), (top, 0.72)], cap=False)
    m.wall('white', top, 0.72, 0.84, rail, capmat='terracotta')
    # The bow: higher, with a bulwark round it, a mast and the anchor gear.
    F = [(0.0, -9.35), (1.28, -8.4), (1.82, -7.35), (1.95, -6.55), (-1.95, -6.55), (-1.82, -7.35), (-1.28, -8.4)]
    m.wall('paint', F, 0.8, 1.26, grow(F, 0.05), cap=False), m.wall('terracotta', grow(F, -0.09), 0.8, 1.06), m.wall('white', grow(F, -0.09), 1.05, 1.27, grow(F, -0.05), cap=False)
    m['white'].cyl((0, -7.9, 1.6), 0.05, 1.1, seg=6), m['steelDark'].cyl((-0.45, -7.4, 1.2), 0.16, 0.5, axis=(1, 0, 0), seg=10).cyl((0.45, -7.4, 1.2), 0.16, 0.5, axis=(1, 0, 0), seg=10)
    for s in (-1, 1):
        m['dark'].box((s * 1.42 - 0.12, -8.42, 0.74), (s * 1.42 + 0.12, -8.2, 1.02), bev=0.02)
    # The hold: a low wall round it with hatches on top, where the containers stand.
    w = box2(-1.56, -6.05, 1.56, 5.5)
    m.wall('steel', w, 0.8, 0.95, capmat='steelDark')
    with m.fine():
        for k in range(7):
            m['steel'].box((-1.6, -6.05 + k * 1.9, 0.94), (1.6, -5.97 + k * 1.9, 1.02), bev=0)
        for s in (-1, 1):
            m['white'].box((s * 1.9 - 0.012, -6.4, 1.12), (s * 1.9 + 0.012, 5.6, 1.15), bev=0)
            for k in range(9):
                m['white'].box((s * 1.9 - 0.012, -6.3 + k * 1.45, 0.84), (s * 1.9 + 0.012, -6.27 + k * 1.45, 1.14), bev=0)
    # Aft: where the crew lives, the bridge with its wings, the funnel.
    m['white'].box((-1.5, 5.85, 0.82), (1.5, 8.3, 1.7), bev=0.05), m['white'].box((-1.3, 5.95, 1.7), (1.3, 7.7, 2.2), bev=0.04)
    m['white'].box((-1.98, 5.98, 2.16), (1.98, 6.95, 2.3), bev=0.02)
    b = box2(-1.12, 6.0, 1.12, 7.1, 0.16, 2)
    m.wall('white', b, 2.3, 2.4, cap=False), m.glaze(m.split(grow(b, 0.01), 0.5), 2.4, 2.72, u=0.025, off=0.0), m.wall('white', grow(b, 0.09), 2.74, 2.86), m.wall('dark', grow(b, -0.02), 2.38, 2.74, cap=False)
    m['paint'].box((-0.48, 7.35, 2.2), (0.48, 8.05, 2.8), bev=0.08), m['dark'].box((-0.36, 7.45, 2.78), (0.36, 7.95, 2.86), bev=0), m['white'].box((-0.49, 7.34, 2.42), (0.49, 8.06, 2.56), bev=0)
    m['steelDark'].box((-0.5, 6.5, 2.87), (0.5, 6.58, 2.94), bev=0), m['white'].cyl((0.75, 6.85, 2.92), 0.1, 0.12, seg=8)
    for s in (-1, 1):
        m['orange'].blob((s * 1.68, 7.75, 1.42), (0.2, 0.55, 0.2), seg=8, rings=6), m['steelDark'].box((s * 1.62 - 0.05, 7.3, 0.84), (s * 1.62 + 0.05, 7.38, 1.7), bev=0).box((s * 1.62 - 0.05, 8.1, 0.84), (s * 1.62 + 0.05, 8.18, 1.7), bev=0)
        m.windows('r' if s > 0 else 'l', s * 1.5, [6.25, 6.8], [1.12], 0.26, 0.26, frame=None), m.windows('r' if s > 0 else 'l', s * 1.3, [6.3, 6.8, 7.3], [1.84], 0.24, 0.22, frame=None)
    m.windows('f', 5.85, [-1.0, -0.4, 0.4, 1.0], [1.2], 0.28, 0.24, frame=None), m.windows('b', 8.3, [-0.9, 0, 0.9], [1.15], 0.3, 0.26, frame=None)
    m['lamp'].box((-1.94, 6.4, 2.31), (-1.84, 6.5, 2.4), bev=0).box((1.84, 6.4, 2.31), (1.94, 6.5, 2.4), bev=0)
    m['red'].box((-0.02, 8.85, 1.5), (0.02, 9.35, 1.8), bev=0), m['white'].cyl((0, 8.85, 1.2), 0.025, 1.2, seg=5)
    m.done()

    m = Model('tug', 7)                           # pushes the ship round; 4.4 long
    f = lambda bow, w, stern: [(0.0, bow), (0.6 * w, bow + 0.35), (w, bow + 1.1), (w, stern - 0.6), (0.7 * w, stern), (-0.7 * w, stern), (-w, stern - 0.6), (-w, bow + 1.1), (-0.6 * w, bow + 0.35)]
    a, b, c = f(-1.9, 0.72, 1.9), f(-2.05, 0.86, 2.05), f(-2.2, 0.92, 2.15)
    m.loft('dark', [(a, -0.4), (b, 0.06)], cap=False), m.loft('paint', [(b, 0.06), (c, 0.5)], capmat='wood'), m.band('dark', c, 0.36, 0.14, 0.07)
    m.wall('paint', f(-2.2, 0.92, 0.2), 0.48, 0.66, f(-2.25, 0.95, 0.2), cap=False)
    m['white'].box((-0.5, -0.95, 0.5), (0.5, 0.75, 1.0), bev=0.05)
    q = box2(-0.42, -0.9, 0.42, 0.05, 0.12, 2)
    m.wall('white', q, 1.0, 1.1, cap=False), m.wall('window', q, 1.1, 1.4, cap=False), m.wall('red', grow(q, 0.07), 1.4, 1.5)
    m['steelDark'].cyl((0, 0.45, 1.35), 0.17, 0.75, seg=10), m['yellow'].cyl((0, 0.45, 1.5), 0.18, 0.16, seg=10), m['white'].cyl((0, -0.3, 1.8), 0.03, 0.6, seg=5), m['steelDark'].cyl((0, 1.35, 0.62), 0.15, 0.5, axis=(1, 0, 0), seg=10)
    for x, y in ((-0.98, -0.6), (0.98, -0.6), (-0.98, 0.4), (0.98, 0.4)):
        m['dark'].cyl((x, y, 0.3), 0.17, 0.1, axis=(1, 0, 0), seg=9)
    m.done()

    for name, c in (('buoy_red', 'red'), ('buoy_green', 'green')):
        m = Model(name, 3)
        m[c].cyl((0, 0, 0.1), 0.42, 0.34, r2=0.36, seg=10), m[c].cyl((0, 0, 0.7), 0.24, 0.9, r2=0.09, seg=4 if c == 'red' else 8, smooth=False), m['lamp'].blob((0, 0, 1.25), (0.09, 0.09, 0.1), seg=6, rings=4), m['white'].cyl((0, 0, 0.62), 0.215, 0.14, r2=0.19, seg=8)
        m.done()


def gate():
    """What stands along the road: the harbour office with its lookout, a workshop, and the gate where trucks check in."""
    m = Model('port_gate', 31)
    w = box2(-13.6, -1.7, -7.6, 1.7, 0.5, 4)
    m.wall('white', w, 0, 3.3, cap=False), m.flat(w, 3.3, 'white', 'concrete', 0.2)
    for z in (0.5, 1.45, 2.4):
        m.glaze(m.split(w, 0.8), z, z + 0.58, u=0.03), m.band('pale', w, z - 0.14, 0.09, 0.05)
    m.wall('paint', box2(-13.75, -1.86, -12.4, 1.2, 0.12, 2), 0, 3.95, capmat='paint')
    for x0, z0, x1, z1 in ((-13.12, 2.5, -13.02, 3.6), (-13.31, 3.28, -12.83, 3.38), (-13.45, 2.5, -12.69, 2.62), (-13.45, 2.5, -13.35, 2.85), (-12.79, 2.5, -12.69, 2.85)):
        m['white'].box((x0, -1.92, z0), (x1, -1.86, z1), bev=0)      # an anchor of a few bars
    m['concrete'].cyl((-9.1, 0.2, 4.0), 0.75, 1.3, seg=14), m['white'].cyl((-9.1, 0.2, 4.72), 1.0, 0.18, r2=1.42, seg=16), m.wall('window', ring(1.4, 12, -9.1, 0.2), 4.8, 5.4, ring(1.62, 12, -9.1, 0.2), cap=False)
    m['paint'].cyl((-9.1, 0.2, 5.5), 1.74, 0.2, seg=16), m['white'].cyl((-9.1, 0.2, 5.66), 1.3, 0.14, r2=0.7, seg=14), m['steel'].cyl((-9.1, 0.2, 6.3), 0.05, 1.3, seg=5), m['white'].box((-9.7, 0.14, 6.2), (-8.5, 0.26, 6.36), bev=0.02), m['fire'].blob((-9.1, 0.2, 7.0), (0.08, 0.08, 0.08), seg=6, rings=4)
    m['paint'].box((-10.9, -2.35, 1.12), (-9.5, -1.68, 1.24), bev=0.02), m['dark'].box((-10.7, -1.75, 0.05), (-9.7, -1.68, 1.05), bev=0)
    for x in (-10.8, -9.6):
        m['steel'].cyl((x, -2.28, 0.56), 0.035, 1.12, seg=5)
    # The workshop.
    m['cream'].box((-5.6, -1.3, 0), (0.2, 1.9, 1.75), bev=0.03), m.gable('slate', -5.6, 0.2, -1.3, 1.9, 1.75, 0.75, over=0.18, wall='cream'), m['paint'].box((-5.64, -1.34, 1.42), (0.24, 1.94, 1.6), bev=0)
    for x in (-4.6, -2.7, -0.8):
        m['steelDark'].box((x - 0.68, -1.36, 0.03), (x + 0.68, -1.29, 1.3), bev=0)
        with m.fine():
            for k in range(4):
                m['steel'].box((x - 0.66, -1.375, 0.28 + k * 0.28), (x + 0.66, -1.355, 0.31 + k * 0.28), bev=0)
    m.windows('b', 1.9, [-4.6, -2.7, -0.8], [0.7], 1.0, 0.5)
    # The gate: a roof over four lanes, a booth between each two, and a light above every lane.
    m['white'].box((3.1, -1.5, 2.0), (13.7, 1.3, 2.2), bev=0.04), m['paint'].box((3.0, -1.6, 2.06), (13.8, 1.4, 2.34), bev=0.03), m['pale'].box((3.2, -1.4, 2.34), (13.6, 1.2, 2.38), bev=0)
    for k in range(5):
        x = 3.6 + k * 2.4
        m['steel'].box((x - 0.09, -0.95, 0), (x + 0.09, -0.75, 2.02), bev=0).box((x - 0.09, 0.6, 0), (x + 0.09, 0.8, 2.02), bev=0), m['concrete'].box((x - 0.36, -1.7, 0), (x + 0.36, 1.5, 0.14), bev=0.03)
        if 0 < k < 4:
            m['white'].box((x - 0.3, -0.5, 0.14), (x + 0.3, 0.4, 1.12), bev=0.03), m['window'].box((x - 0.32, -0.42, 0.55), (x + 0.32, 0.32, 0.98), bev=0), m['paint'].box((x - 0.34, -0.54, 1.12), (x + 0.34, 0.44, 1.2), bev=0)
        with m.fine():
            m['yellow'].box((x - 0.3, -1.78, 0.0), (x + 0.3, -1.7, 0.5), bev=0), m['dark'].box((x - 0.3, -1.785, 0.16), (x + 0.3, -1.775, 0.28), bev=0)
        if k < 4:
            m['lamp'].box((x + 1.0, -1.64, 2.1), (x + 1.4, -1.6, 2.28), bev=0), m['red'].box((x + 0.2, -1.05, 0.62), (x + 2.2, -1.0, 0.7), bev=0) if k == 3 else None
            with m.fine():
                for j in range(4):
                    m['solar'].box((x + 0.25 + j * 0.5, -1.0, 2.38), (x + 0.68 + j * 0.5, 0.8, 2.42), bev=0)
    # Flags, a hedge and a few trees at the road.
    for k, c in enumerate(('red', 'white', 'blue')):
        x = -6.6 + k * 0.45
        m['white'].cyl((x, -2.2, 1.6), 0.025, 3.2, seg=5), m[c].box((x, -2.215, 2.75), (x + 0.38, -2.185, 3.05), bev=0)
    m['hedge'].box((-14.4, -2.62, 0), (-11.2, -2.36, 0.36), bev=0.04).box((-5.4, -2.62, 0), (2.4, -2.36, 0.36), bev=0.04)
    for x, h in ((-14.3, 1.7), (-7.0, 1.5), (0.9, 1.6), (2.3, 1.8)):
        m.tree(x, -1.7 if x != -7.0 else 1.2, h, 'leaf', 0.44)
    m.done()

    m = Model('port_light', 3)                    # a tall mast with lights to work by at night
    m['concrete'].cyl((0, 0, 0.15), 0.26, 0.3, seg=8), m['steel'].cyl((0, 0, 3.6), 0.09, 7.2, r2=0.05, seg=8), m['steelDark'].cyl((0, 0, 7.15), 0.42, 0.08, seg=10)
    for x, y in ((-0.4, 0), (0.4, 0), (0, -0.4), (0, 0.4)):
        m['lamp'].box((x - 0.13, y - 0.13, 6.98), (x + 0.13, y + 0.13, 7.12), bev=0)
    m.done()


def stores():
    """Storage: two bays in front, where the game puts what's in it, and a building behind them."""
    def yard(name):
        m = Model(name, 9)
        m.base(8.2, 'concrete')
        m.path(-4.0, -4.0, 4.0, -2.75, 0.075, 'asphalt')
        with m.fine():
            for k in range(6):
                m['yellow'].box((-3.6 + k * 1.3, -2.72, 0.06), (-2.9 + k * 1.3, -2.66, 0.082), bev=0)
        m['concreteDark'].box((-0.05, -2.5, 0.05), (0.05, 0.85, 0.5), bev=0.01), m['concreteDark'].box((-4.05, -2.5, 0.05), (-3.95, 0.85, 0.5), bev=0.01).box((3.95, -2.5, 0.05), (4.05, 0.85, 0.5), bev=0.01)
        return m

    def lift(m, x, y):                            # a forklift
        m['yellow'].box((x - 0.17, y - 0.12, 0.16), (x + 0.17, y + 0.42, 0.42), bev=0.04), m['dark'].box((x - 0.15, y, 0.42), (x + 0.15, y + 0.3, 0.72), bev=0.03), m['steelDark'].box((x - 0.14, y - 0.18, 0.1), (x + 0.14, y - 0.13, 0.95), bev=0).box((x - 0.12, y - 0.5, 0.12), (x + 0.12, y - 0.16, 0.16), bev=0)
        for v in (0.0, 0.32):
            m['dark'].cyl((x, y + v, 0.15), 0.12, 0.38, axis=(1, 0, 0), seg=8)

    m = yard('store_a')                           # the old brick warehouse with its row of gables
    m['brick'].box((-3.9, 1.15, 0), (3.9, 3.95, 1.9), bev=0.02), m['stone'].box((-3.95, 1.1, 0), (3.95, 4.0, 0.22), bev=0)
    for k in range(3):
        m.gable('slate', -3.9 + k * 2.6, -1.3 + k * 2.6, 1.15, 3.95, 1.9, 0.95, over=0.06, along='y', wall='brick')
        x = -2.6 + k * 2.6
        m['paint'].box((x - 0.62, 1.08, 0.06), (x + 0.62, 1.16, 1.2), bev=0), m['white'].box((x - 0.7, 1.07, 1.2), (x + 0.7, 1.15, 1.32), bev=0), m.window((x - 0.26, 1.15), (x + 0.26, 1.15), 1.72, 0.56, 'white', None, True)
        with m.fine():
            m['woodDark'].box((x - 0.02, 1.07, 0.06), (x + 0.02, 1.085, 1.2), bev=0)
    m.windows('l', -3.9, [1.9, 3.1], [0.8], 0.6, 0.6), m.windows('r', 3.9, [1.9, 3.1], [0.8], 0.6, 0.6), m.windows('b', 3.95, [-2.6, 0, 2.6], [0.8], 0.9, 0.6), lift(m, 3.2, -3.3)
    m.done()

    m = yard('store_b')                           # a modern hall with loading doors and panels on its roof
    w = box2(-3.95, 1.15, 3.95, 3.98, 0.12, 2)
    m.wall('white', w, 0, 2.5, cap=False), m.band('paint', w, 1.75, 0.42, 0.03), m.flat(w, 2.5, 'white', 'concrete', 0.14)
    for k in range(4):
        x = -2.85 + k * 1.9
        m['dark'].box((x - 0.6, 1.0, 0.24), (x + 0.6, 1.17, 1.42), bev=0.02), m['steel'].box((x - 0.46, 0.98, 0.26), (x + 0.46, 1.02, 1.26), bev=0), m['yellow'].box((x - 0.6, 0.99, 0.12), (x + 0.6, 1.16, 0.24), bev=0)
    for x in (-2.9, -1.7, -0.5, 0.7):
        for y in (1.7, 2.8):
            m['solar'].prism([(x - 0.5, y - 0.38, 2.6), (x - 0.5, y + 0.38, 2.86), (x - 0.5, y + 0.38, 2.8), (x - 0.5, y - 0.38, 2.54)], (1.0, 0, 0))
    m.plant(2.4, 2.1, 2.53, 0), m.plant(2.4, 3.1, 2.53, 0), m.plant(3.3, 2.6, 2.53, 2), m.windows('l', -3.95, [2.55], [0.7], 1.4, 0.5), m.windows('r', 3.95, [2.55], [0.7], 1.4, 0.5), lift(m, -3.3, -3.35)
    m.done()

    m = yard('store_c')                           # round halls of corrugated steel, and a small office
    for x0, x1 in ((-3.95, -0.9), (-0.75, 2.3)):
        m.vault('paint', x0, 1.15, x1, 3.95, 0.05, 2.25, 'y', 12, end='pale')
        x = (x0 + x1) / 2
        m['steelDark'].box((x - 0.7, 1.08, 0.05), (x + 0.7, 1.16, 1.45), bev=0), m['white'].box((x - 0.78, 1.09, 1.45), (x + 0.78, 1.17, 1.55), bev=0)
        with m.fine():
            for k in range(6):
                m.vault('white', x0 - 0.02, 1.35 + k * 0.45, x1 + 0.02, 1.4 + k * 0.45, 0.05, 2.28, 'y', 10)
    m['cream'].box((2.55, 1.6, 0), (3.95, 3.9, 1.3), bev=0.03), m['slate'].box((2.47, 1.52, 1.3), (4.03, 3.98, 1.42), bev=0.02), m.windows('f', 1.6, [3.55], [0.55], 0.4, 0.45), m['woodDark'].box((2.8, 1.55, 0.05), (3.15, 1.61, 0.9), bev=0), m.windows('r', 3.95, [2.2, 3.2], [0.55], 0.5, 0.45)
    lift(m, 2.6, -3.3), m.done()


def harbour():
    cranes(), ships(), gate(), stores()
