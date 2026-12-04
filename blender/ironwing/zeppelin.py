"""Ironwing's zeppelin (enemy type "zeppelin"), a rigid airship of Europe (docs/IRONWING.md, "The zeppelin").

Builds the model with the style sheet in kit.py, saves blender/ironwing/zeppelin.blend and renders the sprite
games/ironwing/sprites/zeppelin.png (54 x 146 field units, nose down like every air enemy), at 10 pixels a unit
instead of kit.PX's 20: a unit this big fills Intel's close up at less than that, and the PNG stays small. Its two pusher
propellers aren't in the model: the game draws them in code behind the engine cars (sprite "prop", config.js
`props`), as it does the AC-130's.
Headless, from the repository root:   .blender-venv/bin/python blender/ironwing/zeppelin.py [preview.png]
With a path, it also renders a three-quarter view of the model there.

What makes it a zeppelin from above: a long hull, round in front, straight for most of its length and drawn to a
point at the tail, built over rings and girders (a many-sided hull, the rings showing faintly through the fabric);
a cross of four fins at the tail, of which you see the two flat ones and the top one edge on; engine cars on
struts beside the hull. After the big rigid airships of the 1930s (245 m long, 41 m across: 6 to 1), here 138
units long and 24 across, so it fills its box and its hit capsule (config.js: r 13, `long` 56).
The army's version: a warm grey hull, a gun deck along both flanks with four casemates a side whose cannons
point straight out (its broadsides), a machine-gun platform on top of the nose, the army's red chevron on the
back and red fin tips. The casemates sit where the game fires from (PATTERNS.broadside `ports`, `side`).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402

W, H = 54, 146         # the sprite's box in field units (sprites.js: ["zeppelin", 54, 146, ...])
LEN = 138.0            # nose to tail, in field units
R = 12.0               # the hull's radius amidships
PORTS = (24, 42, 60, 78)   # the casemates, units back from the nose (game y = LEN/2 - d: 45, 27, 9, -9)
MUZZLE = 19.0          # how far out the cannons reach (PATTERNS.broadside `side`)
ENGINE = 95.0          # the engine cars, units back from the nose
ENGINE_X = 15.5


def Y(d):
    """d units back from the nose, as Blender's Y (nose to -Y)."""
    return d - LEN / 2


# The hull's profile: (units back from the nose, radius). Round in front, straight, then a long cone to the tail.
PROFILE = [(0.0, 0.0), (0.8, 3.2), (2.5, 6.0), (5.5, 8.4), (10, 10.3), (16, 11.4), (24, 11.9), (32, 12.0),
           (84, 12.0), (94, 11.6), (104, 10.6), (114, 8.9), (122, 7.0), (129, 4.9), (134, 3.0), (137, 1.3), (LEN, 0.0)]


def radius(d):
    for (d0, r0), (d1, r1) in zip(PROFILE, PROFILE[1:]):
        if d0 <= d <= d1:
            return r0 + (r1 - r0) * (d - d0) / (d1 - d0)
    return 0.0


def fabric(name):
    """The hull's doped fabric: warm grey, each gore a slightly different shade, and the rings (every 10 units)
    showing through as faint darker bands."""
    m = K.mat(name, '#a8a596', 0.62)
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Object'], sep.inputs['Vector'])
    # The rings: a band where frac(y / 10) is near 0.
    ring = K.math_node(nt, 'FRACT', K.math_node(nt, 'DIVIDE', sep.outputs['Y'], 10.0))
    band = K.ramp_node(nt, ring, [(0.0, '#827e72'), (0.06, '#a8a596'), (0.94, '#a8a596'), (1.0, '#827e72')])
    # Weathering: a few large, faint patches (small ones turn to noise at the game's size).
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 0.09
    nz.inputs['Detail'].default_value = 0.5
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    patch = K.ramp_node(nt, nz.outputs['Fac'], [(0.4, '#ffffff'), (0.6, '#e6e2d6')])
    col = K.mix_node(nt, 1.0, band, patch, blend='MULTIPLY')
    nt.links.new(col, b.inputs['Base Color'])
    return m


K.PX = 10              # half the usual pixels a unit: it's big, so Intel's close up never needs more
sc = K.setup(W, H)
M = {
    'skin': fabric('zep_skin'),
    'fin': K.mat('zep_fin', '#9c998b', 0.6),
    'dark': K.mat('zep_dark', '#4c4d4f', 0.5),
    'deck': K.mat('zep_deck', '#6d6a5e', 0.55),
    'metal': K.mat('zep_metal', 'gunmetal', 0.35, metal=0.8),
    'soot': K.mat('zep_soot', 'soot', 0.6),
    'red': K.mat('zep_red', 'red', 0.45),
    'glass': K.mat('zep_glass', 'amber', 0.04, metal=0.3, coat=1.0),
}

# ---- The hull: many-sided (the girders), flat-shaded so each panel catches the light on its own ----
st = [(Y(d), max(r, 0.05), max(r, 0.05), 0.0) for d, r in PROFILE[1:-1]]
st = [(Y(0.0), 0.05, 0.05, 0.0)] + st + [(Y(LEN), 0.05, 0.05, 0.0)]
K.loft('hull', st, M['skin'], seg=28, smooth=False, subsurf=0)
# The nose cap, where the mooring cone is: a small dark disc at the very front.
K.cyl('nosecap', (0, Y(0.2), 0), (0, Y(1.6), 0), 2.6, M['dark'], seg=20, r2=3.4)

# ---- The tail: a cross of fins. The two flat ones with their elevators and red tips, the top one edge on ----
fin = [(radius(110) - 1.0, Y(110)), (23.0, Y(125)), (23.0, Y(131.5)), (radius(132) - 0.6, Y(132.5))]
K.mirror_x(K.slab('fin', fin, M['fin'], thick=0.9, z=0.0, taper=0.05, bevel=0.08))
K.mirror_x(K.slab('elevator', [(radius(132.5) - 0.4, Y(132.3)), (23.0, Y(131.3)), (23.0, Y(135.8)), (radius(135.5), Y(136.6))],
                  M['deck'], thick=0.6, z=0.0, bevel=0.04))
K.mirror_x(K.slab('fin_tip', [(19.6, Y(123.6)), (23.3, Y(124.9)), (23.3, Y(135.9)), (19.6, Y(135.0))], M['red'], thick=1.0, z=0.0, bevel=0.04))
K.slab('top_fin', [(-0.45, Y(108)), (0.45, Y(108)), (0.45, Y(132.6)), (-0.45, Y(132.6))], M['fin'], thick=16.0, z=radius(120) + 5.0, bevel=0.06)
K.slab('rudder', [(-0.35, Y(132.6)), (0.35, Y(132.6)), (0.35, Y(137.0)), (-0.35, Y(137.0))], M['deck'], thick=13.0, z=radius(120) + 4.0, bevel=0.04)
K.slab('top_fin_tip', [(-0.55, Y(121)), (0.55, Y(121)), (0.55, Y(137.2)), (-0.55, Y(137.2))], M['red'], thick=1.2, z=radius(120) + 12.4, bevel=0.04)

# ---- The gun deck along both flanks: a walkway, and four casemates a side with a cannon pointing straight out ----
deck_a, deck_b = PORTS[0] - 6, PORTS[-1] + 6
K.mirror_x(K.slab('gun_deck', [(R - 0.6, Y(deck_a)), (R + 2.0, Y(deck_a + 3)), (R + 2.0, Y(deck_b - 3)), (R - 0.6, Y(deck_b))],
                  M['deck'], thick=0.7, z=-0.6, bevel=0.06))
for d in PORTS:
    for s in (1, -1):
        K.ellipsoid('casemate', (s * (R + 0.4), Y(d), 0.2), (3.0, 3.9, 3.0), M['fin'], seg=20, rings=10)
        K.cyl('mantlet', (s * (R + 2.4), Y(d), 0.2), (s * (R + 3.6), Y(d), 0.2), 1.25, M['dark'], seg=16)
        K.cyl('cannon', (s * (R + 3.0), Y(d), 0.2), (s * (MUZZLE - 0.6), Y(d), 0.2), 0.62, M['metal'], seg=14)
        K.cyl('muzzle', (s * (MUZZLE - 1.4), Y(d), 0.2), (s * MUZZLE, Y(d), 0.2), 0.85, M['soot'], seg=14)

# ---- Engine cars on struts beside the hull, aft (their pusher propellers are the game's) ----
for s in (1, -1):
    pod = K.loft('engine_car', [(Y(ENGINE - 5.5), 0.4, 0.4, -3.0), (Y(ENGINE - 4.6), 1.6, 1.5, -3.0), (Y(ENGINE - 2.0), 2.2, 2.0, -3.0),
                                (Y(ENGINE + 2.5), 2.1, 1.9, -3.0), (Y(ENGINE + 4.5), 1.0, 1.0, -3.0), (Y(ENGINE + 5.0), 0.3, 0.3, -3.0)],
                 M['fin'], seg=18)
    pod.location.x = s * ENGINE_X
    K.cyl('strut', (s * (R - 1.5), Y(ENGINE - 2.0), 1.0), (s * (ENGINE_X - 1.0), Y(ENGINE - 2.0), -2.4), 0.45, M['dark'], seg=8)
    K.cyl('strut', (s * (R - 1.5), Y(ENGINE + 2.0), 1.0), (s * (ENGINE_X - 1.0), Y(ENGINE + 2.0), -2.4), 0.45, M['dark'], seg=8)
    K.cyl('radiator', (s * ENGINE_X, Y(ENGINE - 4.0), -1.4), (s * ENGINE_X, Y(ENGINE - 2.2), -1.4), 1.0, M['dark'], seg=12)
    K.cyl('hub', (s * ENGINE_X, Y(ENGINE + 4.6), -3.0), (s * ENGINE_X, Y(ENGINE + 5.6), -3.0), 0.5, M['metal'], seg=12)

# ---- On top of the nose: a machine-gun platform behind a low ring, its hatch, and a walkway along the back ----
top = radius(12)
K.cyl('mg_ring', (0, Y(12), top - 1.0), (0, Y(12), top + 0.7), 3.0, M['deck'], seg=24)
K.cyl('mg_floor', (0, Y(12), top + 0.4), (0, Y(12), top + 0.8), 2.4, M['dark'], seg=24)
K.cyl('mg', (0, Y(12.4), top + 1.4), (0, Y(7.6), top + 1.4), 0.32, M['metal'], seg=10)
K.box('mg_body', (-0.6, 0.6), (Y(13.6), Y(11.6)), (top + 0.8, top + 1.9), M['metal'], bevel=0.1)
K.slab('walkway', [(-0.7, Y(17)), (0.7, Y(17)), (0.7, Y(106)), (-0.7, Y(106))], M['deck'], thick=0.5, z=R + 0.15, bevel=0.03)
K.cyl('hatch', (0, Y(48), R - 0.2), (0, Y(48), R + 0.45), 1.3, M['dark'], seg=16)
K.cyl('hatch', (0, Y(86), R - 0.2), (0, Y(86), R + 0.45), 1.3, M['dark'], seg=16)
# Gas valves along the back: small dark caps either side of the walkway.
for d in (30, 50, 70, 90):
    for s in (1, -1):
        K.cyl('valve', (s * 2.4, Y(d), R - 0.3), (s * 2.4, Y(d), R + 0.35), 0.55, M['dark'], seg=10)

# ---- Markings: the army's red chevron on the back, pointing at the nose, and a red band near the tail ----
cy = Y(30)
K.slab('mark', [(0, cy - 5.0), (5.6, cy + 3.2), (3.0, cy + 3.2), (0, cy - 1.2), (-3.0, cy + 3.2), (-5.6, cy + 3.2)],
       M['red'], thick=0.06, z=R + 0.1, bevel=0.0)
K.loft('band', [(Y(100.6), radius(100.6) + 0.06, radius(100.6) + 0.06, 0.0), (Y(103.4), radius(103.4) + 0.06, radius(103.4) + 0.06, 0.0)],
       M['red'], seg=28, smooth=False, subsurf=0)

K.save_blend('zeppelin')
K.render_sprite('zeppelin', W, H)
if len(sys.argv) > 1 and sys.argv[-1].endswith('.png'):
    K.render_preview(os.path.abspath(sys.argv[-1]), dist=260, el=32)
