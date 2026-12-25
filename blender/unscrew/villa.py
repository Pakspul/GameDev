"""The villa for Unscrew's realism mode. It takes the place of the 3D view's villa (genVilla): a white modern house above the sea,
with an infinity pool, a roof terrace and a secret. The owner is a retired secret agent: under the living room lies a sea cave with a
small yellow submarine in it.

Nothing is static: terraces, rock and pool come apart too, so there are screws all the way round, underneath as well.

Builds the scene from scratch, saves blender/unscrew/villa.blend and exports games/unscrew/real/villa.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/villa.py   (docs/UNSCREW-BLENDER.md)

What's inside: a living room with a piano and an open kitchen behind glass, a bedroom, a bathroom and a gym in the wooden box on top,
a red sports car in the garage, and the cave.

No deadlocks, because every screw points up, away from the middle of the house, or down where nothing is below it:
  * glass, walls and the rock face point outwards; nothing on the terraces has a screw that points at the house;
  * inside, everything points up, so the house empties from the top down: roof > upstairs > floor slab > downstairs > floor > cave;
  * what stands on something hides its anchors: terraces > rock > bedrock, water > pool floor > bedrock.
"""
import math
import os
import random
import sys

import bpy
import bmesh  # after bpy, which brings it
from mathutils import Matrix, Vector, noise

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unscrew_kit as K  # noqa: E402
from unscrew_kit import Shape, Fine, bar, frame, sb, bx, solid, decal, soft, flat  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RND = random.Random(1962)       # the year of the first film
D2R = math.pi / 180


def V(x, y, z):
    return Vector((x, y, z))


X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow, alpha
B = K.Build({
    'white': ('#f8f5ee', 0.75), 'plaster': ('#efe9dd', 0.85), 'stone': ('#d9c7a8', 0.9), 'stone_b': ('#c7b28f', 0.9), 'joint': ('#a08d70', 0.95), 'wood': ('#b57c49', 0.7), 'wood_b': ('#9a6638', 0.72), 'oak': ('#cfa06a', 0.75), 'floor': ('#d9b98d', 0.6),
    'marble': ('#e2ded5', 0.3), 'marble_b': ('#c9c5bd', 0.4), 'frame': ('#3b3f45', 0.5, 0.3), 'glass': ('#bfe3ea', 0.06, 0.1, 0, 0.24), 'window': ('#7ea9bb', 0.08, 0.35), 'mirror': ('#dfeaf0', 0.08, 0.7), 'steel': ('#b9c0c6', 0.3, 0.7), 'iron': ('#46494f', 0.5, 0.5), 'brass': ('#dcae4c', 0.3, 0.7),
    'rock': ('#c9a877', 0.95), 'rock_b': ('#b08e60', 0.95), 'rock_c': ('#dcc196', 0.95), 'cave': ('#7d6b58', 1.0), 'paving': ('#e7dcc6', 0.88), 'paving_b': ('#d5c6a9', 0.9), 'gravel': ('#c2bdb0', 0.98), 'asphalt': ('#8b8983', 0.95), 'concrete': ('#c5c1b8', 0.9), 'grass': ('#8fb85a', 0.95), 'grass_b': ('#6c9a48', 0.95), 'deck': ('#c08d5c', 0.8), 'deck_b': ('#8a6039', 0.85),
    'tile': ('#58c3d2', 0.35), 'tile_b': ('#eafafb', 0.35), 'water': ('#35b6cf', 0.05, 0.0, 0, 0.5), 'sea': ('#1f8aa6', 0.06, 0.0, 0, 0.62), 'foam': ('#ffffff', 0.7),
    'skin': ('#e6ad86', 0.7), 'skin_b': ('#a86f4c', 0.7), 'black': ('#26272c', 0.5), 'hair': ('#6b4429', 0.9), 'hair_b': ('#e3b45c', 0.9), 'grey': ('#e3e1dc', 0.95), 'coat_a': ('#e85d4a', 0.8), 'coat_b': ('#2f7fb0', 0.8), 'coat_c': ('#f4c23f', 0.8), 'suit': ('#2d3340', 0.8), 'denim': ('#4d6285', 0.9), 'linen': ('#f7f2e6', 0.9), 'towel': ('#f0a53a', 0.9), 'towel_b': ('#3f9fc0', 0.9),
    'sofa': ('#dfd6c6', 0.92), 'cushion': ('#e8893f', 0.9), 'cushion_b': ('#2f8f9a', 0.9), 'rug': ('#efe5d2', 0.95), 'rug_b': ('#c96f4a', 0.95), 'bed': ('#f3efe6', 0.9), 'throw': ('#2f8f9a', 0.9), 'screen': ('#16202c', 0.2), 'picture': ('#49b3e0', 0.4, 0, 0.5), 'leather': ('#a0623a', 0.6), 'piano': ('#1d1e22', 0.15, 0.2),
    'car': ('#d3252b', 0.22, 0.25), 'tyre': ('#2b2c30', 0.9), 'vespa': ('#8fd0c2', 0.3, 0.1), 'sub': ('#f6c02c', 0.35, 0.1), 'sub_b': ('#d8432f', 0.4), 'pink': ('#f486a8', 0.45), 'orange': ('#f08a2c', 0.6),
    'bark': ('#9a7a56', 0.95), 'palm': ('#5f9a45', 0.85), 'palm_b': ('#83b652', 0.85), 'agave': ('#7fb29a', 0.8), 'cypress': ('#4c7a48', 0.95), 'cypress_b': ('#628f52', 0.95), 'leaf': ('#6d9c48', 0.9), 'lemon': ('#f8d83c', 0.6), 'bloom': ('#e0408c', 0.75), 'bloom_b': ('#f27fb4', 0.75), 'pot': ('#c97a52', 0.85), 'soil': ('#6e5238', 0.95),
    'fire': ('#ff8a2a', 0.5, 0, 1.5), 'lamp': ('#ffdf9c', 0.5, 0, 1.1), 'led': ('#58f0d8', 0.4, 0, 1.2), 'solar': ('#1f3763', 0.18, 0.4), 'solar_b': ('#8fa9d0', 0.3, 0.4), 'jet': ('#9fd8ff', 0.4, 0, 0.8),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor


def obj(name):
    return bpy.data.objects[name]


# ===================================================================== the plan =====================================================================
# -y is the front: the sea side, with the pool on the left and the drive to the garage on the right.
TX, TY0, TY1 = 4.2, -3.6, 3.0                # the slice of coast
G0, G1, GR, GT = 0.25, 0.55, 1.46, 1.6        # underside and top of the bedrock, the top of the rock, the top of the terraces
D0 = 0.7                                     # the drive and the garage floor
POOL = (-3.95, -1.3, -3.6, -1.55)            # the pool, open to the front
CAVE = (-0.6, 1.0)                           # the sea cave under the house, open to the left
GAR = (1.55, 3.95, -1.5, 0.85)               # the garage
HX, HY0, HY1 = 2.6, -0.5, 2.4                # the outside of the glass and walls downstairs
FZ = 1.64                                    # the floor downstairs
U0, U1 = 2.86, 3.0                           # the slab between the floors
UX0, UX1, UY0, UY1 = -0.6, 3.3, -1.5, 2.2    # the wooden box on top
UM = 1.35                                    # where its floor and roof split
R0, R1 = 4.26, 4.42                          # the roof
WT = 0.16
e_ = 0.004


def stand(host, x, y, z, mc=0.0):
    """The hidden screw of host under something that stands on it at height z."""
    return anchor(host, V(x, y, z), Z, mc)


def place(sh, fr):
    """Moves everything in a Shape by a matrix."""
    bmesh.ops.transform(sh.bm, matrix=fr, verts=list(sh.bm.verts))
    return sh


def at_(c, turn=0.0):
    return Matrix.Translation(c) @ Matrix.Rotation(turn * D2R, 4, 'Z')


def grid_lines(host, m, x0, x1, y0, y1, z, dx, dy, w=0.005, off=False):
    """Joints on a floor, as paint: every dx and dy; off staggers the short ones."""
    j = Shape()

    def quad(a, b, c, d):
        j.bm.faces.new([j.bm.verts.new(V(p, q, z + 0.0025)) for p, q in ((a, c), (b, c), (b, d), (a, d))])
    nx, ny = max(1, round((x1 - x0) / dx)), max(1, round((y1 - y0) / dy))
    for k in range(1, ny):
        y = y0 + (y1 - y0) * k / ny
        quad(x0 + 0.01, x1 - 0.01, y - w, y + w)
    for k in range(1, nx) if not off else ():
        x = x0 + (x1 - x0) * k / nx
        quad(x - w, x + w, y0 + 0.01, y1 - 0.01)
    if off:
        for r in range(ny):
            for k in range(nx):
                x = x0 + (x1 - x0) * (k + 0.25 + 0.5 * (r % 2)) / nx
                quad(x - w, x + w, y0 + (y1 - y0) * r / ny, y0 + (y1 - y0) * (r + 1) / ny)
    return decal(deco(host, m, j))


# ===================================================================== people =====================================================================
def human(host, fr, coat, legs='down', lean=0.0, trousers='denim', hair='hair', skin='skin', arms=((-0.16, -0.16, 0.12), (0.16, -0.16, 0.12)), style='short', shades=False, feet='white'):
    """Someone who doesn't stand up straight, as decoration on a part: fr puts the hips, looking to -y. legs: 'down' for sitting,
    'out' for lying, None for in the water. lean tips the upper body back, in degrees. arms: where the hands are."""
    up = fr @ Matrix.Rotation(-lean * D2R, 4, 'X')
    c = Shape()
    K.blend(c, [(V(0, 0, 0.12), (0.115, 0.09, 0.15)), (V(0, 0, 0.24), (0.12, 0.08, 0.07))], 0.045)
    for s, h in zip((-1, 1), arms):
        c.tube([V(s * 0.11, 0, 0.255), V(s * 0.155, h[1] * 0.4, (0.25 + h[2]) / 2 - 0.02)], [0.042, 0.036], seg=7)
    sk = Shape().blob(V(0, -0.005, 0.395), (0.078, 0.08, 0.088), seg=14, rings=9).blob(V(0, -0.085, 0.385), (0.018, 0.02, 0.02), seg=7, rings=5).cyl(V(0, 0, 0.3), 0.034, 0.08, seg=8)
    for s, h in zip((-1, 1), arms):
        sk.tube([V(s * 0.155, h[1] * 0.4, (0.25 + h[2]) / 2 - 0.02), V(*h)], [0.03, 0.026], seg=7).blob(V(*h), (0.032,) * 3, seg=7, rings=5)
    bk = Shape()
    for s in (-1, 1):
        if shades:
            bk.box(V(s * 0.032 - 0.028, -0.092, 0.395), V(s * 0.032 + 0.028, -0.07, 0.43), 0.004)
        else:
            bk.blob(V(s * 0.03, -0.074, 0.41), (0.009, 0.008, 0.012), seg=6, rings=4)
    hr = Shape().blob(V(0, 0.016, 0.425), (0.085, 0.078, 0.07), seg=12, rings=7)
    if style == 'long':
        hr.blob(V(0, 0.05, 0.35), (0.075, 0.045, 0.11), seg=10, rings=7)
    if style == 'bun':
        hr.blob(V(0, 0.04, 0.51), (0.04, 0.04, 0.036), seg=9, rings=6)
    deco(host, coat, place(c, up))
    deco(host, skin, place(sk, up))
    deco(host, 'black', place(bk, up))
    deco(host, hair, place(hr, up))
    if legs:
        lg, ft = Shape(), Shape()
        for s in (-1, 1):
            if legs == 'down':
                lg.tube([V(s * 0.055, 0.02, 0.05), V(s * 0.06, -0.2, 0.06), V(s * 0.06, -0.23, 0.03), V(s * 0.06, -0.235, -0.19)], [0.062, 0.055, 0.052, 0.045], seg=8)
                ft.blob(V(s * 0.06, -0.265, -0.2), (0.04, 0.07, 0.03), seg=8, rings=5)
            else:
                lg.tube([V(s * 0.055, 0.02, 0.05), V(s * 0.062, -0.22, 0.075), V(s * 0.058, -0.46, 0.035)], [0.06, 0.05, 0.036], seg=8)
                ft.blob(V(s * 0.058, -0.49, 0.06), (0.032, 0.03, 0.055), seg=8, rings=5)
        deco(host, trousers, place(lg, fr))
        deco(host, feet, place(ft, fr))
    return up


def sunhat(host, up, m='oak', band='coat_a'):
    deco(host, m, place(Shape().cyl(V(0, 0.01, 0.462), 0.165, 0.012, seg=18).cyl(V(0, 0.012, 0.5), 0.082, 0.07, r2=0.066, seg=14), up))
    deco(host, band, place(Shape().cyl(V(0, 0.012, 0.478), 0.086, 0.022, seg=14), up))


# ===================================================================== the coast =====================================================================
BLOCK = {}


def rockface(host, o, ex, ln, n, z0, z1, seed):
    """Layers and ledges in a cut face."""
    a, b, c = Shape(), Shape(), Shape()
    h = z1 - z0
    for q, u, v, w in ((a, 0.08, 0.2, 0.03), (b, 0.36, 0.52, 0.035), (a, 0.7, 0.78, 0.025)) if h > 0.5 else ((a, 0.35, 0.6, 0.02),):
        K.strata(q, o, ex, ln, n, z0 + h * u, z0 + h * v, w)
    decal(deco(host, 'rock_b', a))
    if b.bm.faces:
        decal(deco(host, 'rock_c', b))
    else:
        b.bm.free()
    if h > 0.5:
        for k in range(max(2, round(ln * 2.2))):
            u, z = RND.uniform(0.12, ln - 0.12), RND.uniform(z0 + 0.08, z1 - 0.1)
            r = RND.uniform(0.07, 0.15)
            p = o + ex * u + Z * z - n * 0.012
            t = abs(ex.x) > 0.5
            c.blob(p, (r if t else 0.05, 0.05 if t else r, r * 0.45), seg=8, rings=5, shape=lambda v: v * (1 + 0.35 * noise.noise(v * 2.2 + p * 3)))  # noqa: B023
        deco(host, 'rock', c)
    else:
        c.bm.free()


def coast():
    # bedrock
    XB, YB = 0.1, -0.3
    for i in (0, 1):
        for j in (0, 1):
            sx, sy = (-1, 1)[i], (-1, 1)[j]
            x0, x1 = sorted((XB + sx * e_, sx * TX))
            y0, y1 = (TY0, YB - e_) if j == 0 else (YB + e_, TY1)
            r = part('bedrock', 'rock_b', bx(x0, x1, y0, y1, G0, G1, 0.9), bev=0.03)
            BLOCK['bed', i, j] = r
            xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
            for a, b, mc in ((xm + sx * 0.9, ym + sy * 0.7, 0), (xm - sx * 0.8, ym - sy * 0.7, 0), (xm + sx * 0.9, ym - sy * 0.8, 0.5)):
                scr(r, V(a, b, G0), -Z, not mc, mc)
            scr(r, V(xm + sx * 1.2, y0 if j == 0 else y1, 0.4), Y * sy, min_cx=0.2)
    for k, x, y in ((('bed', 0, 0), -2.6, -1.05), (('bed', 0, 0), -2.6, -2.4), (('bed', 0, 0), -0.4, -2.6), (('bed', 1, 0), 3.3, -2.5), (('bed', 0, 1), -2.7, 2.0), (('bed', 0, 1), -2.0, 0.2), (('bed', 1, 1), 2.9, 1.9), (('bed', 1, 1), 2.6, 0.2), (('bed', 1, 0), 0.75, -2.9), (('bed', 0, 1), -0.5, 2.0)):
        anchor(BLOCK[k], V(x, y, G1), Z)
    # the rock on it, in blocks round the pool, the cave and the garage
    lo, hi = G1 + 0.006, GR
    px0, px1, _, py1 = POOL
    gx0, gx1, gy0, gy1 = GAR
    c0, c1 = CAVE
    g = e_
    plans = {
        'pool': [(-TX, TY0), (px0 - g, TY0), (px0 - g, py1 + g), (px1 + g, py1 + g), (px1 + g, TY0), (-1.0 - g, TY0), (-1.0 - g, c0), (-TX, c0)],
        'middle': [(-1.0 + g, TY0), (0.3 - g, TY0), (0.3 - g, -1.9), (1.2 - g, -1.9), (1.2 - g, c0), (-1.0 + g, c0)],
        'left': [(-TX, c1), (-1.2 - g, c1), (-1.2 - g, TY1), (-TX, TY1)],
        'back': [(-1.2 + g, c1), (1.2 - g, c1), (1.2 - g, TY1), (-1.2 + g, TY1)],
        'right': [(1.2 + g, gy0), (gx0, gy0), (gx0, gy1), (gx1, gy1), (gx1, gy0), (TX, gy0), (TX, TY1), (1.2 + g, TY1)],
    }
    for nm, pl in plans.items():
        f = Fine()
        K.slab(f, pl, lo, hi)
        BLOCK[nm] = part('rock_' + nm, 'rock', f)
    b = BLOCK
    rockface(b['pool'], V(-TX, TY0, 0), Y, c0 - TY0, -X, lo, hi, 1)
    rockface(b['middle'], V(-1.0, TY0, 0), X, 1.3, -Y, lo, hi, 2)
    rockface(b['left'], V(-TX, c1, 0), Y, TY1 - c1, -X, lo, hi, 3)
    rockface(b['left'], V(-TX, TY1, 0), X, TX - 1.2, Y, lo, hi, 4)
    rockface(b['back'], V(-1.2, TY1, 0), X, 2.4, Y, lo, hi, 5)
    rockface(b['right'], V(1.2, TY1, 0), X, TX - 1.2, Y, lo, hi, 6)
    rockface(b['right'], V(TX, gy0, 0), Y, TY1 - gy0, X, lo, hi, 7)
    for nm, p, n, f in (('pool', V(-TX, -2.4, 0.95), -X, 1), ('pool', V(-TX, -1.2, 1.1), -X, 0), ('middle', V(-0.35, TY0, 1.0), -Y, 1), ('left', V(-TX, 2.0, 1.0), -X, 1), ('left', V(-2.7, TY1, 0.95), Y, 0), ('back', V(0.0, TY1, 1.0), Y, 1),
                        ('right', V(TX, 1.6, 1.0), X, 1), ('right', V(TX, -0.4, 1.0), X, 0), ('right', V(2.7, TY1, 0.95), Y, 0)):
        scr(b[nm], p, n, bool(f), 0 if f else 0.25)
    # white concrete coping on the retaining wall round the garage door
    ct = Shape()
    sb(ct, 1.21, gx0 + 0.02, gy0 - 0.03, gy0 + 0.01, D0, GR, 0.008)
    sb(ct, gx1 - 0.02, TX, gy0 - 0.03, gy0 + 0.01, D0, GR, 0.008)
    deco(b['right'], 'white', ct)
    # bougainvillea over the rock
    K.climber(B, b['middle'], flat(V(-0.35, TY0, 0), X), [(-0.4, 1.49, 0.75, 0.35), (0.05, 1.49, 1.05, 0.4), (0.42, 1.49, 0.85, 0.35)], ('leaf',), ('bloom', 'bloom_b'), count=48, size=0.055, rng=RND, bloom=0.036, share=0.55)


def terraces():
    lo = GR + 0.008
    px0, px1, _, py1 = POOL
    g = e_

    def slab(name, m, pl, bev=0.012):
        f = Fine()
        K.slab(f, pl, lo, GT)
        return part(name, m, f, bev=bev)
    t1 = slab('pool_terrace', 'paving', [(-TX, TY0), (px0 + 0.02, TY0), (px0 + 0.02, py1 - 0.02), (px1 - 0.02, py1 - 0.02), (px1 - 0.02, TY0), (-1.0 - g, TY0), (-1.0 - g, CAVE[0] - g), (-TX, CAVE[0] - g)])
    grid_lines(t1, 'joint', -TX, -1.0, py1, CAVE[0], GT, 0.46, 0.32, 0.004)
    t2 = slab('front_lawn', 'grass', [(-1.0 + g, TY0), (0.3 - g, TY0), (0.3 - g, -1.9 - g), (-1.0 + g, -1.9 - g)])
    t3 = slab('fire_terrace', 'paving', [(-1.0 + g, -1.9 + g), (1.2 - g, -1.9 + g), (1.2 - g, CAVE[0] - g), (-1.0 + g, CAVE[0] - g)])
    grid_lines(t3, 'joint', -1.0, 1.2, -1.9, CAVE[0], GT, 0.44, 0.32, 0.004)
    t4 = slab('garage_terrace', 'paving', [(1.2 + g, GAR[2] - 0.04), (TX, GAR[2] - 0.04), (TX, CAVE[0] - g), (1.2 + g, CAVE[0] - g)])
    grid_lines(t4, 'joint', 1.2, TX, GAR[2], CAVE[0], GT, 0.43, 0.3, 0.004)
    t5 = slab('left_lawn', 'grass', [(-TX, CAVE[0] + g), (-2.7 - g, CAVE[0] + g), (-2.7 - g, TY1), (-TX, TY1)])
    t6 = slab('back_path', 'gravel', [(-2.7 + g, 2.5 + g), (2.7 - g, 2.5 + g), (2.7 - g, TY1), (-2.7 + g, TY1)])
    t7 = slab('right_lawn', 'grass', [(2.7 + g, CAVE[0] + g), (TX, CAVE[0] + g), (TX, TY1), (2.7 + g, TY1)])
    f = Fine()
    K.slab(f, [(-2.7 + g, CAVE[0] + g), (-g, CAVE[0] + g), (-g, 2.5 - g), (-2.7 + g, 2.5 - g)], lo, FZ)
    h1 = part('living_floor', 'floor', f, bev=0.01)
    grid_lines(h1, 'wood', -2.5, 0, -0.45, 2.3, FZ, 0.9, 0.17, 0.004, off=True)
    f = Fine()
    K.slab(f, [(g, CAVE[0] + g), (2.7 - g, CAVE[0] + g), (2.7 - g, 2.5 - g), (g, 2.5 - g)], lo, FZ)
    h2 = part('kitchen_floor', 'marble', f, bev=0.01)
    grid_lines(h2, 'marble_b', 0, 2.5, -0.45, 2.3, FZ, 0.42, 0.42, 0.004)
    BLOCK.update(t1=t1, t2=t2, t3=t3, t4=t4, t5=t5, t6=t6, t7=t7, h1=h1, h2=h2)
    # grass and little flowers
    for t, x0, x1, y0, y1 in ((t2, -0.95, 0.25, -3.5, -2.0), (t5, -4.1, -2.8, -0.5, 2.9), (t7, 2.8, 4.1, -0.5, 2.9)):
        n = round((x1 - x0) * (y1 - y0) * 7)
        decal(deco(t, 'grass_b', K.tufts(Shape(), [V(RND.uniform(x0, x1), RND.uniform(y0, y1), GT) for _ in range(n)], RND, (0.04, 0.09), 4, 0.01)))
    # screws: outwards at the edges, and up
    scr(t1, V(-3.5, -1.36, GT), Z, min_cx=0.3)
    scr(t1, V(-TX, -2.9, 1.555), -X, True)
    scr(t2, V(-0.7, -2.15, GT), Z, True)
    scr(t3, V(0.95, -1.7, GT), Z, True)
    scr(t4, V(TX, -1.05, 1.555), X, True)
    scr(t4, V(1.4, -0.8, GT), Z, min_cx=0.2)
    scr(t5, V(-TX, 1.75, 1.555), -X, True)
    scr(t5, V(-2.9, 2.75, GT), Z, min_cx=0.2)
    scr(t6, V(-0.3, TY1, 1.555), Y, True)
    scr(t6, V(2.45, 2.75, GT), Z, min_cx=0.3)
    scr(t7, V(TX, 1.0, 1.555), X, True)
    scr(t7, V(3.0, 2.8, GT), Z, min_cx=0.3)
    for nm, x, y in (('pool', -2.7, -1.0), ('middle', -0.35, -2.75), ('middle', 0.1, -1.0), ('right', 1.375, -1.15), ('left', -3.45, 1.75), ('left', -1.95, 2.75), ('right', 3.5, 1.75), ('left', -2.0, 1.75), ('back', 0.6, 1.75), ('right', 2.1, 1.9)):
        anchor(BLOCK[nm], V(x, y, GR), Z)
    # the steps up from the drive
    f = Fine()
    n = 7
    y0, y1 = -3.45, -1.9 - 0.006
    for k in range(n):
        a = y0 + (y1 - y0) * k / n
        f.box(V(0.3 + 0.006, a, G1 + 0.006), V(1.2 - 0.006, a + (y1 - y0) / n, D0 + (GT - D0) * (k + 1) / n), 0.006)
    s = part('steps', 'paving', f)
    li = Shape()
    for k in range(n):
        a = y0 + (y1 - y0) * k / n
        z = D0 + (GT - D0) * (k + 1) / n
        sb(li, 0.42, 1.08, a - 0.004, a + 0.002, z - 0.035, z - 0.02)
    decal(deco(s, 'lamp', li))
    scr(s, V(0.75, y0, 0.73), -Y, True)
    # a glass handrail down the steps
    gl, ra = Shape(), Shape()
    fr = V(1.15, y0 + 0.05, D0 + 0.13)
    to = V(1.15, y1 - 0.05, GT)
    gl.prism([fr + X * -0.006, to + X * -0.006, to + V(-0.006, 0, 0.42), fr + V(-0.006, 0, 0.42)], X * 0.012)
    ra.tube([fr + Z * 0.43, to + Z * 0.43], [0.016] * 2, seg=6)
    for k in range(4):
        p = fr.lerp(to, k / 3)
        ra.tube([p - Z * 0.02, p + Z * 0.43], [0.012] * 2, seg=5)
    decal(deco(s, 'glass', gl))
    deco(s, 'steel', ra)


# ===================================================================== the pool =====================================================================
def pool():
    x0, x1, y0, y1 = POOL
    zf, zw = 0.95, 1.5
    f = bx(x0 + 0.004, x1 - 0.004, y0, y1 - 0.004, G1 + 0.006, zf, 0.4)
    p = part('pool_floor', 'tile', f)
    wl = Shape()
    # tiled walls and a pattern of tiles on the bottom
    for a in range(12):
        for b in range(9):
            if (a + b) % 2:
                w, h = (x1 - x0 - 0.1) / 12, (y1 - y0 - 0.15) / 9
                u, v = x0 + 0.05 + a * w, y0 + 0.13 + b * h
                wl.bm.faces.new([wl.bm.verts.new(V(q, r, zf + 0.003)) for q, r in ((u + 0.01, v + 0.01), (u + w - 0.01, v + 0.01), (u + w - 0.01, v + h - 0.01), (u + 0.01, v + h - 0.01))])
    decal(deco(p, 'tile_b', wl))
    # the lining of the pool, on the rock behind it
    ln = Shape()
    sb(ln, x0 + 0.001, x1 - 0.001, y1 - 0.012, y1 - 0.001, zf + 0.004, GT - 0.1)
    sb(ln, x0 + 0.001, x0 + 0.012, y0 + 0.13, y1, zf + 0.004, GT - 0.1)
    sb(ln, x1 - 0.012, x1 - 0.001, y0 + 0.13, y1, zf + 0.004, GT - 0.1)
    deco(BLOCK['pool'], 'tile', ln)
    lt = Shape()
    for x in (x0 + 0.5, (x0 + x1) / 2, x1 - 0.5):
        lt.cyl(V(x, y1 - 0.016, 1.2), 0.055, 0.012, axis=Y, seg=14)
    decal(deco(BLOCK['pool'], 'lamp', lt))
    scr(p, V(-1.7, y0, 0.76), -Y, True)
    scr(p, V(-2.5, y0, 0.76), -Y, min_cx=0.3)
    anchor(p, V(-2.2, -2.4, zf), Z)
    # the water
    f = Fine()
    f.px.box(V(x0 + 0.014, y0 + 0.137, zf + 0.006), V(x1 - 0.014, y1 - 0.014, zw), 0)
    N, M = 16, 12

    def top_(a, b):
        x, y = x0 + 0.014 + (x1 - x0 - 0.028) * a / N, y0 + 0.137 + (y1 - y0 - 0.151) * b / M
        q = 0 if a in (0, N) or b in (0, M) else 0.008 * (math.sin(x * 7 + y * 4) + math.sin(y * 9 - x * 3))
        return V(x, y, zw + q)
    f.look(lambda q: K.slab_into(q.bm, [[top_(a, b) for b in range(M + 1)] for a in range(N + 1)], [[V(top_(a, b).x, top_(a, b).y, zf + 0.006) for b in range(M + 1)] for a in range(N + 1)]))
    w = part('pool_water', 'water', f)
    scr(w, V(-3.6, -1.95, zw), Z, True)
    scr(w, V(-1.6, -3.0, zw), Z, min_cx=0.2)
    rp = Shape()
    for _ in range(26):
        o = V(RND.uniform(x0 + 0.2, x1 - 0.2), RND.uniform(y0 + 0.25, y1 - 0.12), zw + 0.014)
        a, r = RND.uniform(-0.5, 0.5), RND.uniform(0.05, 0.13)
        d = V(math.cos(a), math.sin(a), 0) * r
        rp.bm.faces.new([rp.bm.verts.new(v) for v in (o - d, o - V(d.y, -d.x, 0) * 0.12, o + d, o + V(d.y, -d.x, 0) * 0.12)])
    decal(deco(w, 'foam', rp))
    # the glass wall in front
    f = solid(V(x0 + 0.006, y0, zf + 0.006), V(x1 - 0.006, y0 + 0.13, GT), lambda q: [q.box(V(a, y0, zf + 0.006), V(b, y0 + 0.13, GT), 0.006) for a, b in ((x0 + 0.006, x0 + 0.05), (x1 - 0.05, x1 - 0.006))] + [q.box(V(x0 + 0.03, y0, c), V(x1 - 0.03, y0 + 0.13, d), 0.006) for c, d in ((zf + 0.006, zf + 0.04), (zw + 0.05, GT))])
    g = part('pool_window', 'steel', f)
    decal(deco(g, 'glass', sb(Shape(), x0 + 0.04, x1 - 0.04, y0 + 0.05, y0 + 0.08, zf + 0.03, zw + 0.06)))
    scr(g, V(x0 + 0.45, y0, GT - 0.045), -Y, True)
    scr(g, V(x1 - 0.45, y0, GT - 0.045), -Y, min_cx=0.2)
    # somebody swimming a length
    c = V(-2.8, -2.75, zw + 0.008)
    f = solid(c + V(-0.42, -0.18, 0), c + V(0.5, 0.18, 0.18), lambda q: K.blend(q, [(c + V(0, 0, 0.015), (0.2, 0.11, 0.06)), (c + V(-0.18, 0, 0.02), (0.1, 0.12, 0.06))], 0.04))
    p = part('swimmer', 'skin', f)
    a = Shape().tube([c + V(-0.2, -0.11, 0.03), c + V(-0.34, -0.17, 0.13), c + V(-0.5, -0.13, 0.02)], [0.036, 0.03, 0.026], seg=7).tube([c + V(-0.15, 0.11, 0.02), c + V(-0.02, 0.19, -0.01), c + V(0.12, 0.2, -0.03)], [0.036, 0.03, 0.026], seg=7)
    a.blob(c + V(-0.33, 0.0, 0.055), (0.085, 0.075, 0.08), seg=12, rings=8)
    for s in (-1, 1):
        a.tube([c + V(0.15, s * 0.05, 0.0), c + V(0.35, s * 0.06, -0.02), c + V(0.52, s * 0.05, 0.02)], [0.05, 0.036, 0.024], seg=7)
    deco(p, 'skin', a)
    deco(p, 'coat_a', Shape().blob(c + V(0.12, 0, 0.012), (0.1, 0.105, 0.062), seg=12, rings=7).blob(c + V(-0.31, 0, 0.09), (0.08, 0.079, 0.066), seg=12, rings=7))
    deco(p, 'black', Shape().cyl(c + V(-0.4, 0, 0.075), 0.03, 0.09, axis=Y, seg=8))
    fo = Shape()
    for k in range(9):
        fo.blob(c + V(0.5 + 0.02 * (k % 3), 0.12 * math.sin(k * 2.3), 0.01), (0.03, 0.03, 0.018), seg=6, rings=4)
    deco(p, 'foam', fo)
    scr(p, c + V(-0.22, 0, 0.082), Z, True)
    anchor(w, c + V(0.33, 0, -0.008), Z)
    # and the flamingo
    c = V(-1.95, -2.15, zw + 0.008)
    f = Fine()
    f.px.box(c + V(-0.26, -0.24, 0), c + V(0.26, 0.24, 0.16), 0).box(c + V(-0.36, -0.06, 0), c + V(-0.16, 0.06, 0.5), 0)
    f.look(lambda q: K.torus(q, c + Z * 0.065, 0.2, 0.075, seg=24, ring=10))
    f.look(lambda q: q.tube([c + V(-0.21, 0, 0.08), c + V(-0.31, 0, 0.2), c + V(-0.27, 0, 0.36), c + V(-0.26, 0, 0.46), c + V(-0.33, 0, 0.52), c + V(-0.39, 0, 0.48)], [0.065, 0.05, 0.042, 0.042, 0.052, 0.036], seg=10))
    p = part('flamingo', 'pink', f)
    wg = Shape()
    for s in (-1, 1):
        for k in range(3):
            wg.blob(c + V(0.02 + 0.06 * k, s * (0.2 + 0.012 * k), 0.13 + 0.02 * k), (0.1, 0.03, 0.05), seg=9, rings=6)
    wg.blob(c + V(0.27, 0, 0.14), (0.07, 0.06, 0.07), seg=9, rings=6)
    deco(p, 'bloom_b', wg)
    deco(p, 'black', Shape().cyl(c + V(-0.44, 0, 0.45), 0.032, 0.1, axis=V(-0.6, 0, -0.8), r2=0.008, seg=8).blob(c + V(-0.35, 0.05, 0.535), (0.01,) * 3, seg=6, rings=4).blob(c + V(-0.35, -0.05, 0.535), (0.01,) * 3, seg=6, rings=4))
    deco(p, 'tile_b', Shape().cyl(c + V(0.02, 0, 0.09), 0.15, 0.14, seg=18))
    scr(p, c + V(0.05, 0, 0.165), Z, True)
    anchor(w, c + V(0.05, 0, -0.008), Z)
    # and a beach ball
    c = V(-3.55, -3.02, zw + 0.008)
    f = solid(c + V(-0.16, -0.16, 0), c + V(0.16, 0.16, 0.27), lambda q: q.blob(c + Z * 0.12, (0.15, 0.15, 0.15), seg=18, rings=12))
    p = part('beach_ball', 'foam', f)
    for k, m in enumerate(('coat_a', 'coat_c', 'towel_b')):
        q = Shape()
        ax = Matrix.Rotation(0.5, 3, 'X')
        K.skin(q, lambda a, b: (c + Z * 0.12 + (ax @ V(math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))) * 0.15, ax @ V(math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))), (k * 2.094, k * 2.094 + 1.047), (-1.45, 1.45), (4, 8), 0.004)
        decal(deco(p, m, q))
    scr(p, c + Z * 0.272, Z, True)
    anchor(w, c - Z * 0.008, Z)
    # a diving board
    c = V(-1.16, -2.75, GT + 0.006)
    f = Fine()
    f.px.box(c + V(-0.17, -0.17, 0), c + V(0.15, 0.17, 0.168), 0).box(c + V(-0.72, -0.12, 0.171), c + V(0.14, 0.12, 0.22), 0)
    f.look(lambda q: q.box(c + V(-0.72, -0.12, 0.17), c + V(0.14, 0.12, 0.205), 0.012))
    p = part('diving_board', 'white', f)
    st = Shape()
    for y in (-0.1, 0.1):
        st.tube([c + V(0.08, y, 0), c + V(0.08, y, 0.17)], [0.018] * 2, seg=7).tube([c + V(-0.1, y, 0), c + V(-0.1, y, 0.17)], [0.018] * 2, seg=7)
        st.tube([c + V(-0.13, y * 1.35, 0.02), c + V(-0.13, y * 1.35, 0.42), c + V(0.1, y * 1.35, 0.42), c + V(0.1, y * 1.35, 0.02)], [0.012] * 4, seg=6)
    deco(p, 'steel', st)
    decal(deco(p, 'cushion_b', Shape().box(c + V(-0.7, -0.085, 0.2), c + V(-0.2, 0.085, 0.2085))))
    scr(p, c + V(-0.01, 0, 0.21), Z, True)
    stand(BLOCK['t1'], c.x - 0.01, c.y, GT)


# ===================================================================== the drive and the garage =====================================================================
def wheel(ty, rm, c, r, w, axis=X, n=5):
    K.hoop(ty, [(r * 0.62, -w / 2), (r * 0.94, -w / 2), (r, -w * 0.3), (r, w * 0.3), (r * 0.94, w / 2), (r * 0.62, w / 2)], c, axis=axis, seg=18)
    rm.cyl(c, r * 0.66, w * 0.5, axis=axis, seg=16)
    q = Vector(axis).normalized().to_track_quat('Z', 'Y')
    for k in range(n):
        a = 2 * math.pi * k / n
        d = q @ V(math.cos(a), math.sin(a), 0)
        for s in (-1, 1):
            bar(rm, c + Vector(axis) * s * w * 0.3 + d * r * 0.1, c + Vector(axis) * s * w * 0.3 + d * r * 0.64, r * 0.16, w * 0.16, side=q @ V(-math.sin(a), math.cos(a), 0))


def garage():
    x0, x1, y0, y1 = GAR
    f = bx(1.2 + e_, TX, TY0, y0 - 0.006, G1 + 0.006, D0, 0.5)
    d = part('drive', 'asphalt', f, bev=0.012)
    jn = Shape()
    for x in (1.45, 4.02):
        sb(jn, x - 0.04, x + 0.04, TY0 + 0.02, y0 - 0.02, D0 - 0.002, D0 + 0.004)
    decal(deco(d, 'paving_b', jn))
    scr(d, V(2.72, TY0, 0.625), -Y, True)
    scr(d, V(TX, -2.8, 0.625), X, min_cx=0.2)
    f = bx(x0 + 0.006, x1 - 0.006, y0, y1 - 0.006, G1 + 0.006, D0, 0.6)
    fl = part('garage_floor', 'concrete', f)
    grid_lines(fl, 'joint', x0, x1, y0 + 0.2, y1, D0, 0.6, 0.6, 0.004)
    scr(fl, V(1.8, 0.05, D0), Z, True)
    # the door, half panels with a row of windows
    f = Fine().box(V(x0 + 0.03, y0 - 0.002, D0 + 0.008), V(x1 - 0.03, y0 + 0.13, GR - 0.008), 0.0, step=0.5)
    p = part('garage_door', 'wood', f, bev=0.008)
    li = Shape()
    for k in range(1, 9):
        z = D0 + (GR - D0) * k / 9
        sb(li, x0 + 0.04, x1 - 0.04, y0 - 0.005, y0, z - 0.006, z + 0.002)
    decal(deco(p, 'wood_b', li))
    wn = Shape()
    for k in range(4):
        x = x0 + 0.42 + (x1 - x0 - 0.84) * k / 3
        sb(wn, x - 0.17, x + 0.17, y0 - 0.012, y0 + 0.002, 1.2, 1.33, 0.004)
    deco(p, 'frame', wn)
    scr(p, V(x0 + 0.45, y0 - 0.005, 0.95), -Y, True)
    scr(p, V(x1 - 0.45, y0 - 0.005, 0.95), -Y, min_cx=0.15)
    # the roadster
    c = V(2.72, -0.38, D0 + 0.007)
    f = Fine()
    f.px.box(c + V(-0.4, -0.86, 0), c + V(0.4, 0.86, 0.36), 0)
    top_ = K.Curve([(-0.9, 0.2, 0.3), (-0.82, 0.265, 0.36), (-0.55, 0.315, 0.395), (-0.2, 0.345, 0.38), (0.25, 0.35, 0.375), (0.6, 0.345, 0.395), (0.82, 0.31, 0.35), (0.9, 0.25, 0.29)])

    def body(q):
        rows = []
        N = 22
        for k in range(N + 1):
            y = -0.9 + 1.8 * k / N
            zt, hw = top_(y)
            bulge = 0.035 * (math.exp(-((y + 0.52) / 0.17) ** 2) + math.exp(-((y - 0.52) / 0.18) ** 2))
            r = []
            for a, b in ((-1, 0.1), (-1.02, 0.17), (-1.0, zt - 0.075 + bulge), (-0.88, zt - 0.02 + bulge), (-0.6, zt), (0, zt + 0.012), (0.6, zt), (0.88, zt - 0.02 + bulge), (1.0, zt - 0.075 + bulge), (1.02, 0.17), (1, 0.1)):
                r.append(c + V(a * hw, y, b))
            rows.append(r)
        K.slab_into(q.bm, rows, [[V(p.x * 0.999 + c.x * 0.001, p.y, c.z + 0.08) for p in r] for r in rows])
    f.look(body)
    p = part('roadster', 'car', f)
    ty, rm = Shape(), Shape()
    for s in (-1, 1):
        for y in (-0.52, 0.52):
            wheel(ty, rm, c + V(s * 0.35, y, 0.135), 0.135, 0.11)
    deco(p, 'tyre', ty)
    deco(p, 'steel', rm)
    ck = Shape().box(c + V(-0.29, -0.13, 0.33), c + V(0.29, 0.4, 0.362), 0.012)
    deco(p, 'black', ck)
    se = Shape()
    for s in (-1, 1):
        se.box(c + V(s * 0.145 - 0.115, 0.07, 0.34), c + V(s * 0.145 + 0.115, 0.3, 0.385), 0.02)
        se.box(c + V(s * 0.145 - 0.115, 0.27, 0.36), c + V(s * 0.145 + 0.115, 0.35, 0.54), 0.03)
    deco(p, 'leather', se)
    cr = Shape()
    cr.tube([c + V(-0.31, -0.17, 0.35), c + V(-0.27, -0.09, 0.51), c + V(0.27, -0.09, 0.51), c + V(0.31, -0.17, 0.35)], [0.011] * 4, seg=6)
    K.torus(cr, c + V(-0.145, 0.0, 0.43), 0.062, 0.009, axis=V(0, 0.8, 0.6), seg=14, ring=5)
    for s in (-1, 1):
        cr.box(c + V(s * 0.2 - 0.17, -0.925, 0.13), c + V(s * 0.2 + 0.13, -0.885, 0.165), 0.01).box(c + V(s * 0.2 - 0.17, 0.885, 0.15), c + V(s * 0.2 + 0.13, 0.925, 0.185), 0.01)
        cr.cyl(c + V(s * 0.24, 0.92, 0.1), 0.02, 0.07, axis=Y, seg=8)
        K.torus(cr, c + V(s * 0.25, -0.855, 0.245), 0.052, 0.01, axis=V(0, -1, 0.35), seg=14, ring=5)
        cr.blob(c + V(s * 0.38, -0.1, 0.4), (0.028, 0.018, 0.024), seg=8, rings=5)
    deco(p, 'steel', cr)
    decal(deco(p, 'glass', Shape().prism([c + V(-0.3, -0.165, 0.355), c + V(0.3, -0.165, 0.355), c + V(0.265, -0.092, 0.505), c + V(-0.265, -0.092, 0.505)], V(0, 0.008, 0.004))))
    ll = Shape()
    for s in (-1, 1):
        ll.blob(c + V(s * 0.25, -0.858, 0.245), (0.048, 0.03, 0.048), seg=10, rings=6)
    deco(p, 'lamp', ll)
    gr = Shape().box(c + V(-0.13, -0.905, 0.18), c + V(0.13, -0.87, 0.235), 0.01)
    deco(p, 'black', gr)
    for x in (-0.035, 0.035):
        decal(deco(p, 'white', K.skin(Shape(), lambda u, v: (c + V(x + v, u, top_(u)[0] + 0.012), Z), (-0.8, -0.22), (-0.02, 0.02), (6, 1), 0.006)))  # noqa: B023
    scr(p, c + V(0, -0.45, 0.345), Z, True)
    scr(p, c + V(0, 0.62, 0.36), Z, min_cx=0.35)
    stand(fl, c.x, c.y, D0)
    # a workbench with tools at the back
    c = V(2.1, 0.66, D0 + 0.007)
    f = solid(c + V(-0.45, -0.16, 0), c + V(0.45, 0.16, 0.4), lambda q: q.box(c + V(-0.45, -0.16, 0.35), c + V(0.45, 0.16, 0.4), 0.006).box(c + V(-0.42, -0.13, 0), c + V(-0.12, 0.15, 0.36), 0.006), lambda q: [q.box(c + V(0.38, a, 0), c + V(0.42, a + 0.04, 0.36), 0) for a in (-0.14, 0.1)])
    p = part('workbench', 'oak', f)
    tl, tb = Shape(), Shape()
    for k in range(3):
        sb(tb, c.x - 0.4, c.x - 0.14, c.y - 0.142, c.y - 0.128, c.z + 0.03 + 0.11 * k, c.z + 0.125 + 0.11 * k, 0.004)
    tb.box(c + V(0.12, -0.1, 0.4), c + V(0.4, 0.06, 0.53), 0.01)
    tl.tube([c + V(0.16, -0.02, 0.53), c + V(0.2, -0.02, 0.58), c + V(0.32, -0.02, 0.58), c + V(0.36, -0.02, 0.53)], [0.012] * 4, seg=6)
    tl.cyl(c + V(-0.3, 0.0, 0.42), 0.014, 0.22, axis=V(1, 0.3, 0), seg=6).box(c + V(-0.22, 0.0, 0.4), c + V(-0.16, 0.08, 0.44), 0.004)
    deco(p, 'car', tb)
    deco(p, 'steel', tl)
    scr(p, c + V(-0.05, -0.02, 0.4), Z, True)
    stand(fl, c.x, c.y, D0)
    # surfboards against the side
    c = V(3.72, 0.55, D0 + 0.007)
    f = Fine()
    f.px.box(c + V(-0.17, -0.2, 0), c + V(0.17, 0.24, 0.56), 0)
    for k, (m, h) in enumerate((('towel_b', 0.64), ('coat_c', 0.58))):
        q = Shape().blob(c + V(-0.07 + 0.13 * k, 0.03 - 0.02 * k, h / 2), (0.022, 0.13, h / 2), seg=14, rings=10)
        if k == 0:
            f.look(lambda t: t.box(c + V(-0.16, -0.16, 0), c + V(0.16, 0.2, 0.04), 0.004).box(c + V(-0.16, 0.12, 0.04), c + V(0.16, 0.16, 0.42), 0.004))
            p = part('surfboards', 'oak', f)
        deco(p, m, q)
    scr(p, c + V(0.0, 0.0, 0.57), Z, True)
    stand(fl, c.x, c.y + 0.02, D0)
    # outside: a scooter and a gate
    c = V(3.62, -2.25, D0 + 0.006)
    g = at_(c, 25)
    f = Fine()
    f.px.box(V(-0.17, -0.42, 0), V(0.17, 0.38, 0.4), 0, g)
    f.look(lambda q: place(K.blend(q, [(V(0, 0.2, 0.2), (0.12, 0.19, 0.12)), (V(0, 0.3, 0.22), (0.09, 0.1, 0.1))], 0.05).box(V(-0.09, -0.24, 0.1), V(0.09, 0.12, 0.135), 0.012).prism([V(-0.15, -0.26, 0.13), V(0.15, -0.26, 0.13), V(0.13, -0.33, 0.44), V(-0.13, -0.33, 0.44)], V(0, 0.03, 0.006), 0.008).blob(V(0, -0.36, 0.17), (0.055, 0.13, 0.06), seg=10, rings=7), g))
    p = part('scooter', 'vespa', f)
    ty, rm = Shape(), Shape()
    for y in (-0.36, 0.3):
        wheel(ty, rm, V(0, y, 0.095), 0.095, 0.055, X, 4)
    deco(p, 'tyre', place(ty, g))
    st = Shape().tube([V(-0.17, -0.27, 0.5), V(-0.06, -0.31, 0.52), V(0.06, -0.31, 0.52), V(0.17, -0.27, 0.5)], [0.014] * 4, seg=6).tube([V(0, -0.36, 0.12), V(0, -0.31, 0.5)], [0.02] * 2, seg=7)
    for s in (-1, 1):
        st.tube([V(s * 0.14, -0.28, 0.5), V(s * 0.19, -0.27, 0.6)], [0.006] * 2, seg=4).cyl(V(s * 0.2, -0.265, 0.615), 0.03, 0.012, axis=Y, seg=10)
    rm = place(rm, g)
    deco(p, 'steel', rm)
    deco(p, 'steel', place(st, g))
    deco(p, 'leather', place(Shape().box(V(-0.075, 0.06, 0.31), V(0.075, 0.34, 0.36), 0.02), g))
    deco(p, 'lamp', place(Shape().blob(V(0, -0.345, 0.47), (0.035, 0.03, 0.035), seg=9, rings=6), g))
    scr(p, g @ V(0, 0.2, 0.362), Z, True)
    stand(d, c.x, c.y, D0)
    y = TY0 + 0.16
    f = Fine()
    f.px.box(V(1.75, y - 0.065, D0 + 0.03), V(3.65, y + 0.065, D0 + 0.52), 0)
    f.look(lambda q: [q.box(V(1.75, y - 0.02, D0 + 0.05 + 0.095 * k), V(3.65, y + 0.02, D0 + 0.12 + 0.095 * k), 0.004) for k in range(5)] + [q.box(V(a, y - 0.03, D0 + 0.03), V(a + 0.05, y + 0.03, D0 + 0.53), 0.005) for a in (1.75, 2.675, 3.6)])
    p = part('gate', 'wood', f)
    scr(p, V(2.25, y - 0.065, D0 + 0.28), -Y, True)
    scr(p, V(3.2, y - 0.065, D0 + 0.28), -Y, min_cx=0.4)
    for k, x in ((0, 1.52), (1, 3.88)):
        p = part('gatepost', 'white', bx(x - 0.17, x + 0.17, y - 0.1, y + 0.22, D0 + 0.006, D0 + 0.72, 0.3), bev=0.012)
        cp = Shape().box(V(x - 0.19, y - 0.12, D0 + 0.72), V(x + 0.19, y + 0.24, D0 + 0.755), 0.008)
        deco(p, 'stone', cp)
        if k:
            deco(p, 'steel', Shape().box(V(x - 0.1, y - 0.112, D0 + 0.12), V(x + 0.1, y - 0.095, D0 + 0.26), 0.004))
            decal(deco(p, 'black', Shape().box(V(x - 0.075, y - 0.115, D0 + 0.215), V(x + 0.075, y - 0.11, D0 + 0.23))))
        else:
            K.letters(sg := Shape(), '7', frame(V(x, y - 0.1, D0 + 0.15), X, Z, -Y), 0.2, depth=0.02)
            deco(p, 'frame', sg)
        deco(p, 'lamp', Shape().blob(V(x, y + 0.06, D0 + 0.82), (0.075, 0.075, 0.075), seg=12, rings=8))
        scr(p, V(x, y - 0.1, D0 + 0.49), -Y, True)
        stand(d, x, y + 0.06, D0)


# ===================================================================== the cave =====================================================================
def cave():
    c0, c1 = CAVE
    # the mouth: an arch of rock in the cliff on the left
    f = Fine()
    x0, x1 = -TX, -TX + 0.26
    lo, hi = G1 + 0.006, GR
    ym, hw, h = (c0 + c1) / 2, 0.62, 0.72
    K0 = 9
    arc_ = [V(x0, ym + hw * math.cos(math.pi * k / K0), lo + 0.0 + h * math.sin(math.pi * k / K0) ** 0.8) for k in range(K0 + 1)]
    for a, b in zip(arc_, arc_[1:]):
        f.prism([V(x0, a.y, a.z), V(x0, b.y, b.z), V(x0, b.y, hi), V(x0, a.y, hi)], X * (x1 - x0))
    for a, b in ((c0 + 0.006, ym - hw), (ym + hw, c1 - 0.006)):
        f.box(V(x0, a, lo), V(x1, b, hi))
    m = part('cave_mouth', 'rock', f)
    rk = Shape()
    for k in range(13):
        a = math.pi * k / 12
        r = RND.uniform(0.08, 0.13)
        p = V(x0 + 0.03, ym + (hw + 0.06) * math.cos(a), lo + 0.05 + (h + 0.03) * math.sin(a) ** 0.8)
        rk.blob(p, (0.1, r, r), seg=9, rings=6, shape=lambda v: v * (1 + 0.4 * noise.noise(v * 1.8 + p * 3)))  # noqa: B023
    deco(m, 'rock_b', rk)
    scr(m, V(x0, c0 + 0.09, 1.38), -X, True)
    scr(m, V(x0, c1 - 0.09, 1.38), -X, min_cx=0.2)
    # the sea in it
    f = Fine()
    zw = 0.69
    X0, X1 = -TX + 0.05, 1.19
    f.px.box(V(x1 + 0.006, c0 + 0.006, lo), V(X1, c1 - 0.006, zw), 0)
    N, M = 26, 8

    def top_(a, b):
        x, y = X0 + (X1 - X0) * a / N, c0 + 0.006 + (c1 - c0 - 0.012) * b / M
        if x < x1:
            y = ym + (y - ym) * 0.78
        return V(x, y, zw + 0.012 * math.sin(x * 6 + y * 3) + 0.008 * math.sin(y * 11 - x * 2))
    f.look(lambda q: K.slab_into(q.bm, [[top_(a, b) for b in range(M + 1)] for a in range(N + 1)], [[V(top_(a, b).x, top_(a, b).y, lo) for b in range(M + 1)] for a in range(N + 1)]))
    w = part('cave_water', 'sea', f)
    scr(w, V(-3.5, -0.3, zw + 0.012), Z, True)
    scr(w, V(-0.35, -0.3, zw + 0.012), Z, min_cx=0.2)
    # rough walls: on the blocks round it
    for nm, o, ex, ln, n in (('pool', V(-TX + 0.3, c0, 0), X, 2.85, Y), ('middle', V(-0.98, c0, 0), X, 2.1, Y), ('left', V(-TX + 0.3, c1, 0), X, 2.65, -Y), ('back', V(-1.18, c1, 0), X, 2.3, -Y)):
        q = Shape()
        for _ in range(round(ln * 11)):
            u, z, r = RND.uniform(0.1, ln - 0.1), RND.uniform(0.7, 1.4), RND.uniform(0.11, 0.2)
            p = o + ex * u + Z * z - n * 0.03
            q.blob(p, (r, 0.075, r * 0.7), seg=7, rings=5, shape=lambda v: v * (1 + 0.4 * noise.noise(v * 2 + p * 3)))  # noqa: B023
        deco(BLOCK[nm], 'cave', q)
    # the submarine
    c = V(-2.05, 0.2, zw + 0.022)
    f = Fine()
    f.px.box(c + V(-0.72, -0.24, 0), c + V(0.72, 0.24, 0.42), 0).box(c + V(-0.2, -0.17, 0.4), c + V(0.2, 0.17, 0.62), 0)
    hz = 0.16
    f.look(lambda q: K.turned(q, [(0.03, -0.76), (0.12, -0.72), (0.2, -0.6), (0.245, -0.4), (0.255, 0), (0.245, 0.3), (0.19, 0.58), (0.1, 0.74), (0.05, 0.8)], c + Z * hz, axis=X, seg=20))
    f.look(lambda q: K.turned(q, [(0.17, 0), (0.17, 0.2), (0.15, 0.225), (0.08, 0.235)], c + V(-0.02, 0, 0.37), seg=16))
    p = part('submarine', 'sub', f)
    rd = Shape()
    for x in (-0.4, 0.3):
        K.hoop(rd, [(0.235, -0.015), (0.262, -0.015), (0.262, 0.015), (0.235, 0.015)], c + V(x, 0, hz), axis=X, seg=20)
    K.hoop(rd, [(0.12, 0), (0.185, 0), (0.185, 0.03), (0.12, 0.03)], c + V(-0.02, 0, 0.58), seg=16)
    rd.box(c + V(0.5, -0.012, 0.25), c + V(0.76, 0.012, 0.46), 0.008).box(c + V(0.52, -0.27, hz - 0.012), c + V(0.72, 0.27, hz + 0.012), 0.008)
    rd.tube([c + V(-0.05, 0.07, 0.58), c + V(-0.05, 0.07, 0.68), c + V(-0.13, 0.07, 0.68)], [0.018, 0.018, 0.02], seg=7)
    deco(p, 'sub_b', rd)
    rg, gl = Shape(), Shape()
    for x in (-0.24, -0.03, 0.16):
        for s in (-1, 1):
            K.torus(rg, c + V(x, s * 0.243, hz + 0.05), 0.055, 0.012, axis=V(0, s, 0.2), seg=14, ring=5)
            gl.cyl(c + V(x, s * 0.24, hz + 0.05), 0.052, 0.012, axis=V(0, s, 0.2), seg=14)
    K.torus(rg, c + V(-0.66, 0, hz), 0.13, 0.016, axis=X, seg=18, ring=6)
    gl.blob(c + V(-0.67, 0, hz), (0.09, 0.125, 0.125), seg=14, rings=8)
    deco(p, 'brass', rg)
    deco(p, 'lamp', gl)
    pr = Shape().cyl(c + V(0.83, 0, hz), 0.035, 0.08, axis=X, seg=10)
    for k in range(4):
        a = k * math.pi / 2 + 0.4
        d = V(0, math.cos(a), math.sin(a))
        pr.box(V(0, -0.045, 0.03), V(0.012, 0.045, 0.14), 0.004, frame(c + V(0.83, 0, hz), (X + d.cross(X) * 0.5).normalized(), d.cross((X + d.cross(X) * 0.5).normalized()), d))
    deco(p, 'brass', pr)
    scr(p, c + V(0.02, 0, 0.607), Z, True)
    scr(p, c + V(0.42, 0, 0.402), Z, min_cx=0.3)
    anchor(w, c + V(0.0, 0, -0.01), Z)
    # a diver coming up beside it
    c = V(-3.35, 0.42, zw + 0.018)
    f = solid(c + V(-0.17, -0.17, 0), c + V(0.17, 0.17, 0.36), lambda q: K.blend(q, [(c + V(0, 0, 0.03), (0.13, 0.1, 0.1)), (c + V(0, 0, 0.17), (0.085, 0.085, 0.1))], 0.03))
    p = part('diver', 'black', f)
    deco(p, 'coat_c', Shape().cyl(c + V(0, 0.115, 0.04), 0.05, 0.22, seg=10).blob(c + V(0, 0.115, 0.15), (0.05, 0.05, 0.04), seg=10, rings=6))
    deco(p, 'skin', Shape().blob(c + V(0.0, -0.035, 0.17), (0.064, 0.062, 0.07), seg=10, rings=7))
    deco(p, 'glass', Shape().blob(c + V(0, -0.07, 0.185), (0.056, 0.036, 0.036), seg=10, rings=6))
    deco(p, 'led', Shape().cyl(c + V(0, -0.02, 0.275), 0.02, 0.04, axis=Y, seg=8))
    K.torus(ri := Shape(), c + Z * 0.0, 0.18, 0.01, seg=18, ring=4)
    deco(p, 'foam', ri)
    scr(p, c + Z * 0.278, Z, True)
    anchor(w, V(c.x, c.y, zw + 0.012), Z)
    # the landing stage, with the controls and the gold
    f = solid(V(0.05, c0 + 0.03, zw + 0.022), V(1.18, c1 - 0.03, zw + 0.16), lambda q: [q.box(V(0.05, c0 + 0.03 + 0.154 * k, zw + 0.11), V(1.18, c0 + 0.03 + 0.154 * k + 0.146, zw + 0.16), 0.004) for k in range(10)] + [q.box(V(a, c0 + 0.05, zw + 0.022), V(a + 0.06, c1 - 0.05, zw + 0.11), 0) for a in (0.1, 0.6, 1.08)])
    s = part('landing_stage', 'deck', f)
    anchor(w, V(0.55, 0.2, zw + 0.012), Z)
    z = zw + 0.167
    scr(s, V(0.25, 0.2, z - 0.007), Z, True)
    c = V(1.0, 0.45, z)
    f = solid(c + V(-0.17, -0.42, 0), c + V(0.16, 0.42, 0.3), lambda q: q.box(c + V(-0.12, -0.42, 0), c + V(0.16, 0.42, 0.26), 0.01).prism([c + V(-0.18, -0.42, 0.24), c + V(0.1, -0.42, 0.3), c + V(0.1, -0.42, 0.27), c + V(-0.18, -0.42, 0.21)], Y * 0.84))
    p = part('control_desk', 'suit', f)
    sc, bt = Shape(), Shape()
    for y in (-0.27, 0.0, 0.27):
        sc.box(c + V(0.1, y - 0.12, 0.27), c + V(0.13, y + 0.12, 0.45), 0.006)
    n = V(-0.06, 0, 0.28).normalized()
    for k in range(14):
        o = c + V(-0.13 + 0.07 * (k % 3), -0.38 + 0.056 * k, 0.252 + 0.015 * (k % 3))
        bt.cyl(o, 0.014, 0.014, axis=n, seg=8)
    deco(p, 'picture', sc)
    deco(p, 'coat_a', bt)
    ld = Shape()
    for y in (-0.27, 0.0, 0.27):
        ld.box(c + V(0.095, y - 0.09, 0.33), c + V(0.1, y + 0.09, 0.34)).box(c + V(0.095, y - 0.05, 0.38), c + V(0.1, y + 0.07, 0.39))
    decal(deco(p, 'led', ld))
    scr(p, c + V(0.0, 0.13, 0.302), Z, True)
    stand(s, c.x, c.y, z - 0.007)
    c = V(0.85, -0.3, z)
    f = solid(c + V(-0.24, -0.17, 0), c + V(0.24, 0.17, 0.26), lambda q: q.box(c + V(-0.24, -0.17, 0), c + V(0.24, 0.17, 0.14), 0.01))
    p = part('gold', 'oak', f)
    au = Shape()
    for k in range(3):
        for r in range(2 if k else 3):
            for h in range(1):
                x, y, h2 = -0.15 + 0.15 * k, -0.08 + 0.09 * r, 0.14
                au.prism([c + V(x - 0.065, y - 0.035, h2), c + V(x + 0.065, y - 0.035, h2), c + V(x + 0.05, y - 0.025, h2 + 0.045), c + V(x - 0.05, y - 0.025, h2 + 0.045)], V(0, 0.055, 0))
    for x in (-0.075, 0.075):
        au.prism([c + V(x - 0.065, -0.05, 0.187), c + V(x + 0.065, -0.05, 0.187), c + V(x + 0.05, -0.04, 0.232), c + V(x - 0.05, -0.04, 0.232)], V(0, 0.055, 0))
    deco(p, 'brass', au)
    scr(p, c + V(0, 0.02, 0.24), Z, True)
    stand(s, c.x, c.y, z - 0.007)


# ===================================================================== the shell =====================================================================
def pane(name, o, ex, w, h, nx=2, m='frame', door=False, min_cx=0.0, zs=(0.5,), xs=(0.0,), nz=1):
    """A glazed panel w wide and h high, standing at o (middle of its foot, on the outside), with thin bars."""
    n = ex.cross(Z)
    fr = frame(o, ex, Z, n)
    f = Fine()
    f.px.box(V(-w / 2, 0, -0.13), V(w / 2, h, 0), 0, fr)
    t = 0.035

    def look(q):
        for a in (-w / 2, w / 2 - t):
            q.box(V(a, 0, -0.1), V(a + t, h, 0), 0.004, fr)
        for b in (0, h - t):
            q.box(V(-w / 2, b, -0.1), V(w / 2, b + t, 0), 0.004, fr)
        for k in range(1, nx):
            a = -w / 2 + w * k / nx
            q.box(V(a - 0.014, 0, -0.08), V(a + 0.014, h, -0.01), 0, fr)
        for k in range(1, nz):
            q.box(V(-w / 2, h * k / nz - 0.012, -0.08), V(w / 2, h * k / nz + 0.012, -0.01), 0, fr)
    f.look(look)
    p = part(name, m, f)
    decal(deco(p, 'glass', Shape().box(V(-w / 2 + 0.02, 0.02, -0.055), V(w / 2 - 0.02, h - 0.02, -0.045), 0, fr)))
    if door:
        hd = Shape()
        for s in (-1, 1):
            hd.tube([fr @ V(s * 0.05, h * 0.35, 0.02), fr @ V(s * 0.05, h * 0.6, 0.02)], [0.011] * 2, seg=6)
        deco(p, 'steel', hd)
    # every screw sits on a steel plate on the glass
    pl = Shape()
    k = 0
    for a in xs:
        for b in zs:
            pl.cyl(fr @ V(a, h * b, -0.006), 0.075, 0.022, axis=n, seg=14)
            scr(p, fr @ V(a, h * b, 0.005), n, k == 0, 0.25 * k)
            k += 1
    deco(p, 'steel', pl)
    return p


def cladding(host, o, ex, w, z0, z1, n, step=0.115):
    """Upright boards in two shades, with a groove between them."""
    a, b = Shape(), Shape()
    k = round(w / step)
    for i in range(k):
        x0, x1 = -w / 2 + w * i / k + 0.006, -w / 2 + w * (i + 1) / k - 0.006
        q = (a, b)[RND.random() < 0.4]
        fr = frame(o, ex, Z, n)
        q.box(V(x0, z0, -0.004), V(x1, z1, 0.014), 0, fr)
    deco(host, 'wood', a)
    deco(host, 'wood_b', b)


def shell_down():
    z0, z1 = FZ + 0.007, U0 - 0.007
    h = z1 - z0
    # glass along the whole front
    cuts = (-HX, -1.3, 0.0, 1.3, HX)
    for k in range(4):
        a, b = cuts[k] + 0.004, cuts[k + 1] - 0.004
        pane('front_glass', V((a + b) / 2, HY0, z0), X, b - a, h, 2, door=k in (1, 2), zs=(0.75,) if k in (1, 2) else (0.5,), xs=(-0.32, 0.32) if k in (1, 2) else (0.0,))
    # the left end is a wall of stone with the fireplace on it, the right one is plaster
    y0, y1 = HY0 + 0.14, HY1 - WT - 0.006
    st = [Shape() for _ in range(2)]
    w = part('stone_wall', 'joint', bx(-HX, -HX + WT, y0, y1, z0, z1), 0.0)
    ym = (y0 + y1) / 2
    K.slates(st, flat(V(-HX, ym, 0), -Y), lambda v: (y1 - y0) / 2 - 0.004, z0 + 0.004, z1 - 0.004, w=0.34, h=0.12, gap=0.012, lift=0.016, weights=(0.6, 0.4), rng=RND)
    deco(w, 'stone', st[0])
    deco(w, 'stone_b', st[1])
    for y, z, mc in ((y0 + 0.4, 2.45, 0), (y1 - 0.4, 2.45, 0.1), (ym, 2.0, 0.3)):
        scr(w, V(-HX - 0.014, y, z), -X, not mc, mc)
    w = part('side_wall', 'white', bx(HX - WT, HX, y0, y1, z0, z1), 0.0, bev=0.006)
    wn = Shape()
    fr = frame(V(HX, ym + 0.3, 2.35), Y, Z, X)
    wn.box(V(-0.6, -0.12, -0.002), V(0.6, 0.12, 0.012), 0.004, fr)
    deco(w, 'frame', wn)
    decal(deco(w, 'window', Shape().box(V(-0.57, -0.09, 0.01), V(0.57, 0.09, 0.0135), 0, fr)))
    for y, z, mc in ((y0 + 0.35, 2.35, 0), (y1 - 0.35, 1.95, 0), (ym, 1.95, 0.35)):
        scr(w, V(HX, y, z), X, not mc, mc)
    # the back, in three pieces, the middle one with the back door
    cuts = (-HX, -0.75, 0.55, HX)
    for k in range(3):
        a, b = cuts[k] + (e_ if k else 0), cuts[k + 1] - (e_ if k < 2 else 0)
        w = part('back_wall', 'white', bx(a, b, HY1 - WT, HY1, z0, z1), 0.0, bev=0.006)
        xm = (a + b) / 2
        fr = frame(V(xm, HY1, 0), -X, Z, Y)
        if k == 1:
            deco(w, 'frame', Shape().box(V(-0.3, z0, -0.002), V(0.3, 2.55, 0.014), 0.004, fr))
            deco(w, 'wood', Shape().box(V(-0.265, z0 + 0.01, 0.01), V(0.265, 2.52, 0.03), 0.006, fr))
            deco(w, 'steel', Shape().tube([fr @ V(-0.2, 2.0, 0.05), fr @ V(-0.2, 2.25, 0.05)], [0.012] * 2, seg=6))
            scr(w, V(xm - 0.47, HY1, 2.3), Y, True)
            scr(w, V(xm + 0.47, HY1, 2.3), Y, min_cx=0.25)
        else:
            q, g = Shape(), Shape()
            for i in range(3):
                u = -0.5 + 0.5 * i
                q.box(V(u - 0.13, 2.15, -0.002), V(u + 0.13, 2.7, 0.014), 0.004, fr)
                g.box(V(u - 0.1, 2.18, 0.012), V(u + 0.1, 2.67, 0.016), 0, fr)
            deco(w, 'frame', q)
            decal(deco(w, 'window', g))
            # and a painting inside
            fi = frame(V(xm - (0.45 if k == 0 else 0.55), HY1 - WT, 2.35), X, Z, -Y)
            if k == 0:
                deco(w, 'frame', Shape().box(V(-0.42, -0.27, 0), V(0.42, 0.27, 0.025), 0.004, fi))
                pt = Shape()
                pt.box(V(-0.39, -0.24, 0.02), V(0.39, 0.24, 0.027), 0, fi)
                decal(deco(w, 'linen', pt))
                for m, x, z, r in (('coat_c', 0.16, 0.08, 0.11), ('coat_b', -0.15, -0.05, 0.15), ('coat_a', 0.02, -0.12, 0.08)):
                    decal(deco(w, m, Shape().cyl(fi @ V(x, z, 0.03 + 0.001 * r), r, 0.006, axis=-Y, seg=22)))
            scr(w, V(xm - 0.62, HY1, 1.88), Y, True)
            scr(w, V(xm + 0.62, HY1, 1.88), Y, min_cx=0.15)
    # slim steel columns under the box that sticks out
    for x in (1.0, 3.1):
        t = BLOCK['t4' if x > 1.2 else 't3']
        f = Fine()
        f.px.box(V(x - 0.16, -1.36, GT + 0.006), V(x + 0.16, -1.04, U0 - 0.007), 0)
        f.look(lambda q: q.cyl(V(x, -1.2, (GT + U0) / 2), 0.045, U0 - GT - 0.013, seg=14).cyl(V(x, -1.2, GT + 0.02), 0.11, 0.028, seg=16).cyl(V(x, -1.2, U0 - 0.02), 0.11, 0.026, seg=16))  # noqa: B023
        p = part('column', 'steel', f)
        stand(t, x, -1.2, GT)
        anchor(p, V(x, -1.2, U0 - 0.007), Z)


def slabs():
    """The white floor between the storeys; on the left it is a roof terrace."""
    S = {}
    for nm, x0, x1, y0, m in (('terrace_slab', -2.95, UX0 - e_, -0.95, 'white'), ('slab_left', UX0 + e_, UM - e_, UY0 - 0.06, 'white'), ('slab_right', UM + e_, UX1 + 0.06, UY0 - 0.06, 'white')):
        S[nm] = part(nm, m, bx(x0, x1, y0, 2.6, U0, U1, 0.6), 0.0, bev=0.014)
    t = S['terrace_slab']
    dk = Shape()
    for k in range(15):
        x = -2.86 + 0.148 * k
        sb(dk, x, x + 0.138, -0.86, 2.5, U1 - 0.002, U1 + 0.012)
    deco(t, 'deck', dk)
    for x0, x1, nm in ((-2.8, -0.75, 'terrace_slab'), (-0.45, 1.2, 'slab_left'), (1.5, 3.2, 'slab_right')):
        li = Shape()
        for k in range(4):
            li.cyl(V(x0 + (x1 - x0) * (k + 0.5) / 4, -0.78 if nm == 'terrace_slab' else -1.4, U0 - 0.004), 0.045, 0.012, seg=12)
        decal(deco(S[nm], 'lamp', li))
    scr(t, V(-2.95, 0.85, 2.93), -X, True)
    scr(t, V(-1.8, 2.6, 2.93), Y, min_cx=0.2)
    scr(t, V(-0.85, 2.1, U1 + 0.012), Z, min_cx=0.35)
    scr(S['slab_left'], V(0.3, UY0 - 0.06, 2.93), -Y, True)
    scr(S['slab_left'], V(0.2, 2.6, 2.93), Y, min_cx=0.2)
    scr(S['slab_right'], V(UX1 + 0.06, 0.0, 2.93), X, True)
    scr(S['slab_right'], V(2.3, UY0 - 0.06, 2.93), -Y, min_cx=0.2)
    scr(S['slab_right'], V(2.2, 2.6, 2.93), Y, min_cx=0.4)
    BLOCK.update(S)
    return S


def shell_up():
    z0, z1 = U1 + 0.007, R0 - 0.007
    h = z1 - z0
    # glass in front, with a deep wooden frame and shutters that slide
    for k, (a, b) in enumerate(((UX0 + e_, UM - e_), (UM + e_, UX1))):
        pane('bedroom_glass', V((a + b) / 2, UY0 + 0.12, z0), X, b - a, h, 3, xs=(-0.65, 0.65) if k == 0 else (0.65,), zs=(0.5,))
    y0, y1 = UY0 + 0.26, UY1 - WT - 0.006
    ym = (y0 + y1) / 2
    for s, x in ((-1, UX0 + e_), (1, UX1)):
        xi = x - s * WT
        w = part('wood_wall', 'wood_b', bx(min(x, xi), max(x, xi), y0, y1, z0, z1), 0.0)
        ex = -Y if s < 0 else Y
        if s < 0:
            # a glass door to the roof terrace
            cladding(w, V(x, y0 + 0.62, 0), ex, 1.24, z0 + 0.004, z1 - 0.004, X * s)
            cladding(w, V(x, y1 - 0.72, 0), ex, 1.42, z0 + 0.004, z1 - 0.004, X * s)
            fr = frame(V(x, (y0 + 1.24 + y1 - 1.43) / 2, 0), ex, Z, X * s)
            hw = (y1 - 1.43 - y0 - 1.24) / 2
            deco(w, 'frame', Shape().box(V(-hw, z0, -0.002), V(hw, z1 - 0.004, 0.02), 0.004, fr))
            decal(deco(w, 'window', Shape().box(V(-hw + 0.04, z0 + 0.05, 0.018), V(hw - 0.04, z1 - 0.06, 0.022), 0, fr)))
        else:
            cladding(w, V(x, ym, 0), ex, y1 - y0 - 0.01, z0 + 0.004, z1 - 0.004, X * s)
        for y, z, mc in ((y0 + 0.5, 3.75, 0), (y1 - 0.6, 3.75, 0.1), (y1 - 0.55, 3.22, 0.4)):
            scr(w, V(x + s * 0.014, y, z), X * s, not mc, mc)
    for k, (a, b) in enumerate(((UX0 + e_, UM - e_), (UM + e_, UX1))):
        w = part('wood_back', 'wood_b', bx(a, b, UY1 - WT, UY1, z0, z1), 0.0)
        cladding(w, V((a + b) / 2, UY1, 0), -X, b - a - 0.01, z0 + 0.004, z1 - 0.004, Y)
        q, g = Shape(), Shape()
        fr = frame(V((a + b) / 2, UY1 + 0.01, 3.72), -X, Z, Y)
        q.box(V(-0.5, -0.16, 0), V(0.5, 0.16, 0.022), 0.004, fr)
        g.box(V(-0.47, -0.13, 0.02), V(0.47, 0.13, 0.024), 0, fr)
        deco(w, 'frame', q)
        decal(deco(w, 'window', g))
        for x, z, mc in ((a + 0.35, 3.4, 0), (b - 0.35, 3.4, 0.15)):
            scr(w, V(x, UY1 + 0.014, z), Y, not mc, mc)
    # the roof: two thin white wings with solar panels
    for k, (a, b) in enumerate(((UX0 - 0.14, UM - e_), (UM + e_, UX1 + 0.14))):
        r = part('roof', 'white', bx(a, b, UY0 - 0.16, UY1 + 0.14, R0, R1, 0.7), 0.0, bev=0.016)
        BLOCK['roof', k] = r
        gv = Shape()
        sb(gv, a + (0.1 if not k else 0.01), b - (0.1 if k else 0.01), UY0 - 0.06, UY1 + 0.04, R1 - 0.002, R1 + 0.012)
        deco(r, 'gravel', gv)
        s = 1 if k else -1
        xo = b if k else a
        scr(r, V(xo, -0.6, 4.34), X * s, True)
        scr(r, V(xo, 1.3, 4.34), X * s, min_cx=0.15)
        scr(r, V((a + b) / 2, UY0 - 0.16, 4.34), -Y, min_cx=0.2)
        # who walks on the roof wants to see the edge
        ld = Shape()
        sb(ld, a + 0.05, b - 0.05, UY0 - 0.164, UY0 - 0.155, R0 + 0.02, R0 + 0.035)
        decal(deco(r, 'lamp', ld))
    for i, (x, y) in enumerate(((0.35, 0.95), (2.4, 0.95))):
        r = BLOCK['roof', i]
        c = V(x, y, R1 + 0.02)
        f = Fine()
        al = 18 * D2R
        g = Matrix.Translation(c + V(0, 0, 0.13)) @ Matrix.Rotation(al, 4, 'X')
        f.px.prism([c + V(-0.74, y, h) for y, h in ((-0.48, 0), (0.48, 0), (0.48, 0.338), (-0.48, 0.026))], X * 1.48)
        f.look(lambda q: q.box(V(-0.74, -0.5, 0.0), V(0.74, 0.5, 0.045), 0.006, g))  # noqa: B023
        f.look(lambda q: [q.box(c + V(a - 0.02, 0.4, 0), c + V(a + 0.02, 0.44, 0.27), 0) for a in (-0.6, 0.6)] + [q.box(c + V(a - 0.02, -0.46, 0), c + V(a + 0.02, 0.46, 0.03), 0) for a in (-0.6, 0.6)])  # noqa: B023
        p = part('solar_panels', 'steel', f)
        cl, li = Shape(), Shape()
        for a in range(6):
            for b in range(4):
                u, v = -0.71 + 1.42 * a / 6, -0.47 + 0.94 * b / 4
                cl.bm.faces.new([cl.bm.verts.new(g @ V(u + p1, v + p2, 0.049)) for p1, p2 in ((0.008, 0.008), (0.229, 0.008), (0.229, 0.227), (0.008, 0.227))])
                li.bm.faces.new([li.bm.verts.new(g @ V(u + p1, v + p2, 0.0515)) for p1, p2 in ((0.115, 0.012), (0.12, 0.012), (0.12, 0.223), (0.115, 0.223))])
        decal(deco(p, 'solar', cl))
        decal(deco(p, 'solar_b', li))
        n = (g.to_3x3() @ Z)
        scr(p, g @ V(0, -0.2, 0.05), n, True)
        scr(p, g @ V(0.45, 0.2, 0.05), n, min_cx=0.4)
        stand(r, x, y, R1 + 0.012)
    # a skylight, and an air conditioner with a gull on it
    r = BLOCK['roof', 0]
    c = V(0.35, -0.75, R1 + 0.019)
    f = Fine()
    f.px.box(c + V(-0.42, -0.36, 0), c + V(0.42, 0.36, 0.17), 0)
    f.look(lambda q: [q.box(c + V(a, -0.36, 0), c + V(a + 0.05, 0.36, 0.15), 0.006) for a in (-0.42, 0.37, -0.025)] + [q.box(c + V(-0.42, b, 0), c + V(0.42, b + 0.05, 0.15), 0.006) for b in (-0.36, 0.31)])
    p = part('skylight', 'frame', f)
    decal(deco(p, 'window', Shape().box(c + V(-0.4, -0.34, 0.1), c + V(0.4, 0.34, 0.12))))
    scr(p, c + V(0.0, 0, 0.152), Z, True)
    stand(r, c.x, c.y, R1 + 0.012)
    r = BLOCK['roof', 1]
    c = V(2.6, -0.75, R1 + 0.019)
    p = part('air_conditioner', 'plaster', bx(c.x - 0.32, c.x + 0.32, c.y - 0.2, c.y + 0.2, c.z, c.z + 0.34, 0.3), 0.0, bev=0.012)
    fn = Shape()
    for x in (-0.15, 0.15):
        K.torus(fn, c + V(x, -0.203, 0.17), 0.115, 0.01, axis=Y, seg=16, ring=4)
        K.spokes(fn, c + V(x, -0.203, 0.17), Y, 0.11, 6, 0.014, 0.008)
    deco(p, 'iron', fn)
    scr(p, c + V(-0.16, 0, 0.34), Z, True)
    gull(p, c + V(0.17, 0.02, 0.34), 0.3)
    stand(r, c.x, c.y, R1 + 0.012)


def gull(host, c, turn):
    g = at_(c, turn * 60)
    b = Shape()
    K.blend(b, [(V(0, 0, 0.14), (0.065, 0.12, 0.06)), (V(0, -0.1, 0.215), (0.042, 0.045, 0.042))], 0.03)
    deco(host, 'white', place(b, g))
    w = Shape()
    for s in (-1, 1):
        w.blob(V(s * 0.058, 0.05, 0.155), (0.016, 0.13, 0.042), seg=9, rings=6)
    deco(host, 'steel', place(w, g))
    k = Shape().cyl(V(0, -0.16, 0.205), 0.014, 0.06, axis=V(0, -1, -0.15), r2=0.003, seg=6)
    for s in (-1, 1):
        k.cyl(V(s * 0.025, 0.0, 0.045), 0.007, 0.09, seg=5)
    deco(host, 'orange', place(k, g))
    e = Shape()
    for s in (-1, 1):
        e.blob(V(s * 0.03, -0.125, 0.225), (0.007,) * 3, seg=5, rings=4)
    deco(host, 'black', place(e, g))


# ===================================================================== downstairs =====================================================================
def seat(name, lo, hi, backs, m='sofa', mc=0.0, n=2):
    """A low sofa: a base, seat cushions along its longest side, and backs: boxes (lo, hi)."""
    lo, hi = Vector(lo), Vector(hi)
    f = Fine()
    f.px.box(lo, hi, 0)
    for a, b in backs:
        f.px.box(V(a[0], a[1], hi.z + 0.001), Vector(b), 0)

    def look(q):
        q.box(lo + Z * 0.04, V(hi.x, hi.y, hi.z - 0.09), 0.02)
        lx = hi.x - lo.x > hi.y - lo.y
        for k in range(n):
            a, b = lo.copy(), hi.copy()
            if lx:
                a.x, b.x = lo.x + (hi.x - lo.x) * k / n, lo.x + (hi.x - lo.x) * (k + 1) / n
            else:
                a.y, b.y = lo.y + (hi.y - lo.y) * k / n, lo.y + (hi.y - lo.y) * (k + 1) / n
            K.pillow(q, V((a.x + b.x) / 2, (a.y + b.y) / 2, hi.z - 0.06), (b.x - a.x, b.y - a.y, 0.13), n=7)
        for a, b in backs:
            q.box(Vector(a), Vector(b), 0.035)
    f.look(look)
    return part(name, m, f, mc)


def living():
    fl, z = BLOCK['h1'], FZ + 0.007
    # the fireplace, on the stone wall
    c = V(-HX + WT + 0.17, 0.95, z)
    f = Fine()
    f.px.box(c + V(-0.16, -0.6, 0), c + V(0.17, 0.6, 0.3), 0).box(c + V(-0.16, -0.5, 0.29), c + V(0.03, 0.5, 1.02), 0)
    f.look(lambda q: q.box(c + V(-0.16, -0.6, 0.0), c + V(0.17, 0.6, 0.07), 0.01).box(c + V(-0.16, -0.6, 0.23), c + V(0.17, 0.6, 0.3), 0.01).box(c + V(-0.16, -0.6, 0.0), c + V(-0.05, 0.6, 0.3), 0).box(c + V(-0.16, -0.6, 0), c + V(0.17, -0.5, 0.3), 0.01).box(c + V(-0.16, 0.5, 0), c + V(0.17, 0.6, 0.3), 0.01).box(c + V(-0.16, -0.5, 0.29), c + V(0.0, 0.5, 1.02), 0.012))
    p = part('fireplace', 'concrete', f)
    fi = Shape()
    for k in range(9):
        y, h = -0.38 + 0.095 * k, RND.uniform(0.07, 0.13)
        fi.lathe([(0.01, 0), (0.034, 0.025), (0.02, h * 0.6), (0.003, h)], c + V(0.06, y, 0.07), seg=7)
    deco(p, 'fire', fi)
    tv = Shape().box(c + V(0.0, -0.42, 0.42), c + V(0.032, 0.42, 0.92), 0.006)
    deco(p, 'screen', tv)
    pi = Shape().box(c + V(0.03, -0.39, 0.45), c + V(0.034, 0.39, 0.89))
    decal(deco(p, 'picture', pi))
    sl = Shape()
    q = lambda y, h: c + V(0.036, y, h)  # noqa: E731
    for pts in (((0.1, 0.5), (0.1, 0.78), (0.28, 0.53)), ((0.07, 0.52), (0.07, 0.72), (-0.05, 0.53)), ((0.3, 0.49), (0.2, 0.46), (-0.02, 0.46), (-0.1, 0.49))):
        sl.bm.faces.new([sl.bm.verts.new(q(*v)) for v in pts])
    decal(deco(p, 'white', sl))
    scr(p, c + V(0.08, 0.4, 0.3), Z, True)
    scr(p, c + V(0.08, -0.4, 0.3), Z, min_cx=0.3)
    stand(fl, c.x + 0.0, c.y, FZ)
    # sofas round a low table
    s1 = seat('sofa', (-1.95, 1.5, z), (-0.95 - 0.3, 1.98, z + 0.24), [((-1.95, 1.84, z + 0.1), (-1.25, 2.04, z + 0.46))])
    for x, m, t in ((-1.8, 'cushion', 12), (-1.42, 'cushion_b', -10)):
        k = Shape()
        K.pillow(k, V(x, 1.77, z + 0.33), (0.2, 0.2, 0.08), Matrix.Rotation(t * D2R, 4, 'Y') @ Matrix.Rotation(68 * D2R, 4, 'X'), n=7)
        deco(s1, m, k)
    scr(s1, V(-1.6, 1.62, z + 0.235), Z, True)
    stand(fl, -1.6, 1.75, FZ)
    s2 = seat('lounge', (-2.0, -0.18, z), (-1.05, 0.28, z + 0.24), [((-2.0, -0.24, z + 0.1), (-1.05, -0.06, z + 0.42))])
    human(s2, at_(V(-1.78, 0.12, z + 0.2), 180), 'coat_b', 'down', 6, 'linen', 'hair_b', style='long', arms=((-0.1, -0.2, 0.2), (0.1, -0.2, 0.2)))
    bo = Shape().box(V(-0.09, -0.245, 0.2), V(-0.002, -0.23, 0.31), 0.002, at_(V(-1.78, 0.12, z + 0.2), 180)).box(V(0.002, -0.245, 0.2), V(0.09, -0.23, 0.31), 0.002, at_(V(-1.78, 0.12, z + 0.2), 180))
    deco(s2, 'coat_a', bo)
    scr(s2, V(-1.27, 0.12, z + 0.235), Z, True)
    stand(fl, -1.5, 0.08, FZ)
    c = V(-1.5, 0.9, z)
    f = solid(c + V(-0.3, -0.2, 0), c + V(0.3, 0.2, 0.17), lambda q: q.box(c + V(-0.3, -0.2, 0.13), c + V(0.3, 0.2, 0.165), 0.008).box(c + V(-0.24, -0.14, 0), c + V(-0.2, 0.14, 0.14), 0).box(c + V(0.2, -0.14, 0), c + V(0.24, 0.14, 0.14), 0))
    p = part('coffee_table', 'oak', f)
    deco(p, 'coat_a', Shape().box(c + V(-0.24, -0.12, 0.165), c + V(-0.08, 0.06, 0.18), 0.003))
    bw = Shape().lathe([(0.03, 0), (0.075, 0.03), (0.09, 0.055), (0.08, 0.055), (0.05, 0.02)], c + V(0.2, 0.02, 0.165), seg=14)
    deco(p, 'white', bw)
    lm = Shape()
    for a in range(4):
        lm.blob(c + V(0.2 + 0.035 * math.cos(a * 1.57), 0.02 + 0.035 * math.sin(a * 1.57), 0.215), (0.03, 0.026, 0.026), seg=7, rings=5)
    deco(p, 'lemon', lm)
    scr(p, c + V(0.03, 0.0, 0.166), Z, True)
    stand(fl, c.x, c.y, FZ)
    rg = Shape()
    sb(rg, -2.05, -1.0, 0.36, 1.46, FZ - 0.002, FZ + 0.005)
    decal(deco(fl, 'rug', rg))
    rb = Shape()
    for y in (0.42, 0.5, 1.32, 1.4):
        sb(rb, -2.03, -1.02, y - 0.015, y + 0.015, FZ, FZ + 0.0065)
    decal(deco(fl, 'rug_b', rb))
    # a spiral staircase; the slab above hides its screw
    H = U0 - 0.007 - z
    f = Fine()
    c = V(-0.8, 1.86, z)
    f.px.cyl(c + Z * H / 2, 0.36, H, seg=12)

    def stairs(q):
        q.cyl(c + Z * H / 2, 0.035, H, seg=12)
        n = 13
        for k in range(n):
            a0, a1 = -2.2 + k * 0.42, -2.2 + (k + 1) * 0.42 + 0.06
            h = H * (k + 1) / (n + 0.6)
            q.prism([c + Z * h + V(0.02 * math.cos(a), 0.02 * math.sin(a), 0) + V(r * math.cos(a), r * math.sin(a), 0) for a, r in ((a0, 0.02), (a0, 0.36), ((a0 + a1) / 2, 0.37), (a1, 0.36), (a1, 0.02))], Z * 0.03)
        q.cyl(c + Z * (H - 0.012), 0.2, 0.024, seg=20)
    f.look(stairs)
    p = part('spiral_stairs', 'white', f)
    ra = Shape()
    pts = [c + V(0.35 * math.cos(-2.2 + 0.42 * k + 0.2), 0.35 * math.sin(-2.2 + 0.42 * k + 0.2), H * (k + 1) / 13.6 + 0.36) for k in range(11)]
    ra.tube([v for v in pts if v.z < U0 - 0.03], [0.013] * len([v for v in pts if v.z < U0 - 0.03]), seg=6)
    for v in pts[::1]:
        if v.z < U0 - 0.03:
            ra.tube([v - Z * 0.36, v], [0.007] * 2, seg=4)
    deco(p, 'steel', ra)
    anchor(p, c + Z * H, Z)
    stand(fl, c.x, c.y, FZ)
    # a tall plant
    c = V(-2.15, 2.0, z)
    f = solid(c + V(-0.16, -0.16, 0), c + V(0.16, 0.16, 0.25), lambda q: q.lathe([(0.1, 0), (0.14, 0.12), (0.15, 0.24), (0.12, 0.24)], c, seg=16))
    p = part('house_plant', 'pot', f, 0.1)
    lf = Shape()
    for k in range(11):
        a = k * 2.4
        d = V(math.cos(a), math.sin(a), 0)
        r, h = 0.1 + 0.012 * k, 0.75 - 0.035 * k
        pts = [c + Z * 0.22, c + d * r * 0.5 + Z * (0.22 + h * 0.6), c + d * r * 1.6 + Z * (0.22 + h * 0.8)]
        n = V(-d.y, d.x, 0)
        for (p0, p1), w in zip(zip(pts, pts[1:]), (0.015, 0.055)):
            K.leaf(lf, (p0 + p1) / 2, (p1 - p0) * 0.52, n * w, 0.01, Z)
    decal(deco(p, 'palm', lf))
    scr(p, c + Z * 0.245, Z, True, 0.1)
    stand(fl, c.x, c.y, FZ, 0.1)


def kitchen():
    fl, z = BLOCK['h2'], FZ + 0.007
    # the grand piano by the window, and who plays it
    c = V(0.72, 0.42, z)
    f = Fine()
    f.px.box(c + V(-0.42, -0.36, 0), c + V(0.42, 0.42, 0.42), 0)
    out = [(-0.4, -0.3), (0.4, -0.3), (0.4, 0.05), (0.33, 0.17), (0.16, 0.25), (0.08, 0.38), (-0.05, 0.46), (-0.22, 0.48), (-0.36, 0.42), (-0.4, 0.28)]
    f.look(lambda q: q.prism([c + V(a, b, 0.28) for a, b in out], Z * 0.13, 0.008).box(c + V(-0.4, -0.42, 0.28), c + V(0.4, -0.29, 0.33), 0.006))
    f.look(lambda q: [q.lathe([(0.02, 0), (0.025, 0.05), (0.04, 0.28)], c + V(a, b, 0), seg=8) for a, b in ((-0.32, -0.28), (0.32, -0.28), (-0.2, 0.36))])
    # the lid, up
    lid = Matrix.Translation(c + V(-0.4, 0, 0.415)) @ Matrix.Rotation(-48 * D2R, 4, 'Y')
    f.look(lambda q: q.prism([lid @ V(a + 0.4, b, 0) for a, b in out], lid.to_3x3() @ Z * 0.014))
    p = part('piano', 'piano', f)
    ky, bk = Shape().box(c + V(-0.36, -0.41, 0.328), c + V(0.36, -0.31, 0.34), 0), Shape()
    for k in range(20):
        if k % 7 not in (2, 6):
            sb(bk, c.x - 0.335 + 0.035 * k, c.x - 0.317 + 0.035 * k, c.y - 0.37, c.y - 0.31, c.z + 0.338, c.z + 0.35)
    deco(p, 'white', ky)
    decal(deco(p, 'black', bk))
    decal(deco(p, 'brass', Shape().prism([c + V(a * 0.86, b * 0.86 + 0.02, 0.409) for a, b in out], Z * 0.004)))
    deco(p, 'linen', Shape().box(V(-0.12, 0, 0), V(0.12, 0.16, 0.006), 0, frame(c + V(0, -0.24, 0.41), X, V(0, 0.35, 1).normalized(), V(0, -1, 0.35).normalized())))
    scr(p, c + V(0.18, -0.02, 0.412), Z, True)
    stand(fl, c.x, c.y, FZ)
    c = V(0.72, -0.17, z)
    f = solid(c + V(-0.18, -0.155, 0), c + V(0.18, 0.155, 0.7), lambda q: q.box(c + V(-0.18, -0.11, 0.17), c + V(0.18, 0.11, 0.22), 0.012), lambda q: [q.box(c + V(a - 0.015, b - 0.015, 0), c + V(a + 0.015, b + 0.015, 0.18), 0) for a in (-0.15, 0.15) for b in (-0.08, 0.08)])
    p = part('pianist', 'piano', f)
    g = at_(c + V(0, 0.0, 0.2), 180)
    human(p, g, 'suit', 'down', -4, 'suit', 'grey', arms=((-0.13, -0.27, 0.17), (0.13, -0.27, 0.17)), feet='black')
    scr(p, c + Z * 0.698, Z, True)
    stand(fl, c.x, c.y, FZ)
    # the kitchen along the back wall
    c = V(1.6, HY1 - WT - 0.21, z)
    p = part('kitchen_units', 'white', bx(c.x - 0.6, c.x + 0.55, c.y - 0.19, c.y + 0.19, z, z + 0.4, 0.4), 0.0, bev=0.008)
    tp = Shape()
    sb(tp, c.x - 0.61, c.x + 0.56, c.y - 0.205, c.y + 0.19, z + 0.4, z + 0.425, 0.005)
    deco(p, 'marble', tp)
    fr_ = Shape()
    for k in range(5):
        x = c.x - 0.6 + 0.23 * k
        sb(fr_, x + 0.222, x + 0.23, c.y - 0.194, c.y - 0.186, z + 0.03, z + 0.38)
    sb(fr_, c.x - 0.6, c.x + 0.55, c.y - 0.194, c.y - 0.186, z + 0.3, z + 0.308)
    decal(deco(p, 'frame', fr_))
    hb = Shape().box(c + V(-0.16, -0.14, 0.425), c + V(0.2, 0.12, 0.432))
    deco(p, 'black', hb)
    pn = Shape().cyl(c + V(-0.06, 0.02, 0.47), 0.075, 0.08, seg=16).cyl(c + V(0.12, -0.05, 0.445), 0.065, 0.03, seg=16)
    pn.cyl(c + V(0.12, -0.17, 0.45), 0.011, 0.16, axis=Y, seg=6)
    deco(p, 'steel', pn)
    deco(p, 'coat_a', Shape().cyl(c + V(-0.06, 0.02, 0.51), 0.066, 0.006, seg=14))
    scr(p, c + V(-0.42, 0, 0.425), Z, True)
    scr(p, c + V(0.4, 0.0, 0.425), Z, min_cx=0.3)
    stand(fl, c.x, c.y, FZ)
    c = V(2.29, HY1 - WT - 0.19, z)
    p = part('fridge', 'steel', bx(c.x - 0.13, c.x + 0.14, c.y - 0.17, c.y + 0.17, z, z + 0.86, 0.4), 0.0, bev=0.012)
    li = Shape()
    sb(li, c.x - 0.125, c.x + 0.135, c.y - 0.175, c.y - 0.168, z + 0.5, z + 0.508)
    for h in (0.3, 0.6):
        li.tube([c + V(-0.09, -0.19, h), c + V(-0.09, -0.19, h + 0.14)], [0.009] * 2, seg=5)
    deco(p, 'frame', li)
    scr(p, c + V(0, 0, 0.86), Z, True)
    # a bookcase
    c = V(0.32, HY1 - WT - 0.18, z)
    f = Fine()
    f.px.box(c + V(-0.24, -0.165, 0), c + V(0.24, 0.165, 0.98), 0)
    f.look(lambda q: [q.box(c + V(a, -0.15, 0), c + V(a + 0.03, 0.16, 0.98), 0.004) for a in (-0.24, 0.21)] + [q.box(c + V(-0.22, -0.145, h), c + V(0.22, 0.16, h + 0.025), 0) for h in (0.03, 0.27, 0.5, 0.73, 0.95)] + [q.box(c + V(-0.22, 0.14, 0), c + V(0.22, 0.16, 0.98), 0)])
    p = part('bookcase', 'oak', f)
    bk = {m: Shape() for m in ('coat_a', 'coat_b', 'linen', 'coat_c', 'suit')}
    for h in (0.055, 0.295, 0.525, 0.755):
        x = -0.2
        while x < 0.17:
            w = RND.uniform(0.022, 0.04)
            bk[RND.choice(list(bk))].box(c + V(x, -0.11, h), c + V(x + w - 0.003, 0.05, h + RND.uniform(0.13, 0.18)))
            x += w if RND.random() < 0.88 else w + 0.09
    for m, q in bk.items():
        deco(p, m, q)
    scr(p, c + V(0, 0, 0.982), Z, True)
    stand(fl, c.x, c.y, FZ)
    # lamps over the island
    lp, st = Shape(), Shape()
    for x in (1.35, 1.72, 2.0):
        st.tube([V(x if x > UM + 0.03 else UM + 0.04, 1.12, U0 + 0.002), V(x if x > UM + 0.03 else UM + 0.04, 1.12, U0 - 0.3)], [0.006] * 2, seg=4)
        lp.lathe([(0.075, 0), (0.07, 0.03), (0.03, 0.08), (0.01, 0.1)], V(x if x > UM + 0.03 else UM + 0.04, 1.12, U0 - 0.38), seg=14)
    deco(BLOCK['slab_right'], 'brass', lp)
    deco(BLOCK['slab_right'], 'iron', st)
    # an island, with the cook behind it
    c = V(1.72, 1.12, z)
    f = Fine().box(c + V(-0.55, -0.2, 0), c + V(0.45, 0.2, 0.42), 0, step=0.4)
    p = part('kitchen_island', 'marble', f, bev=0.01)
    wd = Shape()
    for k in range(17):
        x = c.x - 0.54 + 0.058 * k
        sb(wd, x, x + 0.05, c.y - 0.21, c.y - 0.198, z + 0.02, z + 0.38)
    deco(p, 'wood', wd)
    bd = Shape().box(c + V(-0.36, -0.13, 0.42), c + V(-0.08, 0.06, 0.435), 0.004)
    deco(p, 'oak', bd)
    fr_ = Shape()
    for k in range(3):
        fr_.blob(c + V(-0.29 + 0.07 * k, -0.04 + 0.03 * (k % 2), 0.46), (0.032, 0.032, 0.03), seg=8, rings=5)
    deco(p, 'coat_a', fr_)
    bt = Shape()
    for x in (0.2, 0.28, 0.35):
        bt.lathe([(0.026, 0), (0.026, 0.1), (0.01, 0.13), (0.01, 0.17)], c + V(x, -0.02, 0.42), seg=9)
    deco(p, 'cypress', bt)
    scr(p, c + V(0.05, 0.02, 0.42), Z, True)
    stand(fl, c.x, c.y, FZ)

    def chef(p, k):
        S = lambda x, y, z: V(x, y, z) * k  # noqa: E731
        h = Shape().cyl(S(0, 0.005, 0.7), 0.075 * k, 0.05 * k, seg=14).blob(S(0, 0.005, 0.765), (0.1 * k, 0.095 * k, 0.05 * k), seg=12, rings=7)
        deco(p, 'linen', h)
        deco(p, 'coat_a', Shape().cyl(S(0, -0.01, 0.535), 0.062 * k, 0.03 * k, seg=12))
        ms = Shape()
        for s in (-1, 1):
            ms.blob(S(s * 0.022, -0.1, 0.592), (0.024 * k, 0.01 * k, 0.01 * k), seg=7, rings=4)
        deco(p, 'hair', ms)
        ap = Shape().box(S(-0.09, -0.115, 0.16), S(0.09, -0.1, 0.4), 0.006)
        deco(p, 'coat_b', ap)
    K.person(B, 'cook', 'linen', V(1.55, 1.6, z), 0.7, chef, 0, 'denim', ((-0.15, -0.14, 0.44), (0.15, -0.14, 0.44)), top=0.78)
    stand(fl, 1.55, 1.6, FZ)
    # the dining table
    c = V(1.82, 0.3, z)
    f = solid(c + V(-0.28, -0.42, 0), c + V(0.28, 0.42, 0.36), lambda q: q.box(c + V(-0.28, -0.42, 0.32), c + V(0.28, 0.42, 0.355), 0.008).box(c + V(-0.05, -0.28, 0.04), c + V(0.05, 0.28, 0.33), 0.006).box(c + V(-0.18, -0.3, 0), c + V(0.18, 0.3, 0.04), 0.006))
    p = part('dining_table', 'oak', f)
    pl, gs = Shape(), Shape()
    for x in (-0.17, 0.17):
        for y in (-0.25, 0.25):
            pl.cyl(c + V(x, y, 0.361), 0.066, 0.01, seg=14)
            gs.cyl(c + V(x * 0.4, y + 0.08, 0.39), 0.018, 0.07, r2=0.024, seg=8)
    deco(p, 'white', pl)
    decal(deco(p, 'glass', gs))
    vs = Shape().lathe([(0.03, 0), (0.045, 0.05), (0.02, 0.12), (0.028, 0.13)], c + V(0, 0.12, 0.355), seg=10)
    deco(p, 'cushion_b', vs)
    fl_ = Shape()
    for k in range(8):
        a = k * 2.4
        fl_.blob(c + V(0.04 * math.cos(a), 0.12 + 0.04 * math.sin(a), 0.52 + 0.012 * (k % 4)), (0.026, 0.026, 0.024), seg=6, rings=4)
    deco(p, 'bloom', fl_)
    scr(p, c + V(0, -0.07, 0.357), Z, True)
    stand(fl, c.x, c.y, FZ)
    for x, y, t in ((1.34, 0.32, 90), (2.28, 0.26, -90)):
        g = at_(V(x, y, z), t)
        f = Fine()
        f.px.box(V(-0.153, -0.153, 0), V(0.153, 0.153, 0.23), 0, g)
        f.look(lambda q: place(q.blob(V(0, 0, 0.22), (0.14, 0.14, 0.03), seg=14, rings=6), g))  # noqa: B023
        f.look(lambda q: place(K.sheet(q, [[V(0.15 * math.sin(a), 0.03 + 0.11 * math.cos(a), h) for h in (0.22, 0.32, 0.43 - 0.05 * abs(a))] for a in (-1.3 + 2.6 * k / 8 for k in range(9))], 0.016), g))  # noqa: B023
        p = part('dining_chair', 'cushion_b' if x < 2 else 'cushion', f, 0.1)
        lg = Shape()
        for a in (-1, 1):
            for b in (-1, 1):
                lg.tube([V(a * 0.07, b * 0.07, 0.21), V(a * 0.13, b * 0.13, 0)], [0.012, 0.009], seg=5)
        deco(p, 'oak', place(lg, g))
        scr(p, g @ V(0, -0.02, 0.25), Z, True, 0.1)
        stand(fl, x, y, FZ, 0.1)


# ===================================================================== upstairs =====================================================================
def bedroom():
    z = U1 + 0.007
    L, R = BLOCK['slab_left'], BLOCK['slab_right']
    # floors
    for s, x0, x1, m, j in ((L, UX0 + 0.17, UM, 'floor', 'wood'), (R, UM, UX1 - 0.17, 'marble', 'marble_b')):
        q = Shape()
        q.bm.faces.new([q.bm.verts.new(v) for v in (V(x0, UY0 + 0.26, U1 + 0.002), V(x1, UY0 + 0.26, U1 + 0.002), V(x1, UY1 - 0.17, U1 + 0.002), V(x0, UY1 - 0.17, U1 + 0.002))])
        decal(deco(s, m, q))
        grid_lines(s, j, x0, x1, UY0 + 0.26, UY1 - 0.17, U1 + 0.002, 0.8 if s is L else 0.3, 0.16 if s is L else 0.3, 0.004, off=s is L)
    # the wall between bedroom and bathroom
    p = part('partition', 'plaster', bx(UM + 0.02, UM + 0.17, UY0 + 0.3, 0.86, z, R0 - 0.007, 0.4), 0.0, bev=0.006)
    pc = Shape().box(V(UM + 0.002, -0.85, 3.45), V(UM + 0.022, -0.15, 3.95), 0.004)
    deco(p, 'frame', pc)
    ar = Shape()
    for k, (y, h, r) in enumerate(((-0.62, 3.7, 0.13), (-0.38, 3.62, 0.09), (-0.33, 3.82, 0.07))):
        ar.cyl(V(UM - 0.001 - 0.001 * k, y, h), r, 0.004, axis=X, seg=20)
    decal(deco(p, 'coat_a', ar))
    scr(p, V(UM + 0.17, 0.45, 3.62), X, True)
    # the bed
    c = V(0.4, 1.28, z)
    f = solid(c + V(-0.5, -0.64, 0), c + V(0.5, 0.62, 0.3), lambda q: q.box(c + V(-0.5, -0.64, 0.05), c + V(0.5, 0.62, 0.15), 0.01).box(c + V(-0.78, 0.6, 0), c + V(0.78, 0.68, 0.56), 0.012))
    p = part('double_bed', 'oak', f)
    deco(p, 'bed', Shape().box(c + V(-0.47, -0.61, 0.14), c + V(0.47, 0.58, 0.29), 0.04))
    pw = Shape()
    for x in (-0.24, 0.24):
        K.pillow(pw, c + V(x, 0.43, 0.35), (0.38, 0.25, 0.13), Matrix.Rotation(16 * D2R, 4, 'X'), n=7)
    deco(p, 'white', pw)
    th = Shape()
    K.sheet(th, [[c + V(max(-0.49, min(0.49, x)), -0.6 + 0.36 * b / 4, 0.302 + 0.006 * math.sin(x * 20 + b) - (0.12 if abs(x) > 0.5 else 0)) for b in range(5)] for x in (-0.52, -0.485, -0.3, -0.1, 0.1, 0.3, 0.485, 0.52)], 0.014)
    deco(p, 'throw', th)
    # his swimming trunks are on the bed, his tuxedo on the wall
    lp = Shape()
    for x in (-0.66, 0.66):
        lp.lathe([(0.055, 0), (0.05, 0.005), (0.04, 0.1)], c + V(x, 0.5, 0.36), seg=12)
    deco(p, 'lamp', lp)
    nt = Shape()
    for x in (-0.66, 0.66):
        nt.box(c + V(x - 0.1, 0.36, 0.1), c + V(x + 0.1, 0.6, 0.24), 0.008).cyl(c + V(x, 0.5, 0.3), 0.012, 0.13, seg=6)
    deco(p, 'oak', nt)
    scr(p, c + V(0, 0.0, 0.29), Z, True)
    scr(p, c + V(0.0, -0.5, 0.318), Z, min_cx=0.35)
    stand(L, c.x, c.y, U1)
    # the desk by the window
    c = V(0.12, -0.72, z)
    f = solid(c + V(-0.42, -0.2, 0), c + V(0.42, 0.2, 0.36), lambda q: q.box(c + V(-0.42, -0.2, 0.325), c + V(0.42, 0.2, 0.355), 0.006).box(c + V(0.14, -0.17, 0.02), c + V(0.4, 0.17, 0.33), 0.006), lambda q: [q.box(c + V(-0.4, b, 0), c + V(-0.37, b + 0.03, 0.33), 0) for b in (-0.17, 0.14)])
    p = part('desk', 'oak', f)
    sc = Shape().box(c + V(-0.24, -0.09, 0.42), c + V(0.14, -0.07, 0.65), 0.005).box(c + V(-0.07, -0.08, 0.355), c + V(-0.03, -0.06, 0.44), 0)
    deco(p, 'black', sc)
    decal(deco(p, 'picture', Shape().box(c + V(-0.225, -0.071, 0.435), c + V(0.125, -0.067, 0.635))))
    deco(p, 'white', Shape().box(c + V(-0.17, 0.02, 0.355), c + V(0.07, 0.1, 0.366), 0.003).cyl(c + V(0.17, 0.06, 0.385), 0.026, 0.06, seg=10))
    scr(p, c + V(0.29, -0.02, 0.356), Z, True)
    stand(L, c.x, c.y, U1)
    c = V(0.05, -0.28, z)
    f = solid(c + V(-0.17, -0.17, 0), c + V(0.17, 0.17, 0.5), lambda q: q.cyl(c + Z * 0.13, 0.02, 0.2, seg=8).blob(c + Z * 0.23, (0.15, 0.15, 0.035), seg=14, rings=6))
    f.look(lambda q: K.sheet(q, [[c + V(0.14 * math.sin(a), 0.14 * math.cos(a), h) for h in (0.24, 0.36, 0.5)] for a in (-1.0 + 2.0 * k / 6 for k in range(7))], 0.02))
    p = part('desk_chair', 'leather', f, 0.2)
    wh = Shape()
    for k in range(5):
        a = k * 1.257
        wh.tube([c + Z * 0.05, c + V(0.14 * math.cos(a), 0.14 * math.sin(a), 0.03)], [0.012, 0.01], seg=5).blob(c + V(0.14 * math.cos(a), 0.14 * math.sin(a), 0.018), (0.018,) * 3, seg=6, rings=4)
    deco(p, 'steel', wh)
    scr(p, c + V(0, -0.02, 0.265), Z, True, 0.2)
    stand(L, c.x, c.y, U1, 0.2)
    # the exercise bike, and the dinner jacket on a stand
    c = V(0.98, -0.3, z)
    f = solid(c + V(-0.16, -0.36, 0), c + V(0.16, 0.36, 0.42), lambda q: q.box(c + V(-0.15, -0.34, 0), c + V(0.15, -0.29, 0.03), 0.004).box(c + V(-0.15, 0.29, 0), c + V(0.15, 0.34, 0.03), 0.004), lambda q: q.tube([c + V(0, -0.3, 0.02), c + V(0, -0.05, 0.12), c + V(0, 0.3, 0.02)], [0.025] * 3, seg=8).tube([c + V(0, -0.05, 0.12), c + V(0, 0.16, 0.4)], [0.024] * 2, seg=8).tube([c + V(0, -0.2, 0.1), c + V(0, -0.24, 0.55)], [0.024] * 2, seg=8))
    p = part('exercise_bike', 'iron', f, 0.1)
    fw, rm = Shape(), Shape()
    wheel(fw, rm, c + V(0, -0.18, 0.17), 0.14, 0.05)
    deco(p, 'tyre', fw)
    deco(p, 'car', rm)
    deco(p, 'black', Shape().blob(c + V(0, 0.17, 0.42), (0.07, 0.11, 0.025), seg=10, rings=6).tube([c + V(-0.14, -0.2, 0.58), c + V(0, -0.25, 0.56), c + V(0.14, -0.2, 0.58)], [0.014] * 3, seg=6))
    scr(p, c + V(0, 0.17, 0.446), Z, True, 0.1)
    stand(L, c.x, c.y, U1, 0.1)
    # the bath, with somebody in it, under a hill of foam
    c = V(2.42, -0.72, z)
    f = Fine()
    f.px.box(c + V(-0.52, -0.27, 0), c + V(0.52, 0.27, 0.32), 0).box(c + V(-0.5, -0.16, 0.3), c + V(-0.18, 0.16, 0.66), 0)

    def tub(q):
        rows = []
        for r, h in ((0.72, 0.0), (0.9, 0.04), (1.0, 0.2), (1.06, 0.33), (1.0, 0.34), (0.92, 0.3), (0.86, 0.22)):
            rows.append([c + V(0.5 * r * math.copysign(abs(math.cos(a)) ** 0.75, math.cos(a)), 0.26 * r * math.copysign(abs(math.sin(a)) ** 0.75, math.sin(a)), h) for a in (2 * math.pi * k / 28 for k in range(28))])
        vs = [[q.bm.verts.new(p) for p in r] for r in rows]
        for a, b in zip(vs, vs[1:]):
            for k in range(28):
                q.bm.faces.new((a[k], a[(k + 1) % 28], b[(k + 1) % 28], b[k])).smooth = True
        q.bm.faces.new(list(reversed(vs[0])))
        q.bm.faces.new(vs[-1])
    f.look(tub)
    p = part('bathtub', 'white', f)
    fo = Shape()
    for _ in range(46):
        a, r = RND.uniform(0, 6.28), RND.random() ** 0.6
        x, y = 0.12 + 0.3 * r * math.cos(a), 0.17 * r * math.sin(a)
        k = RND.uniform(0.04, 0.07)
        fo.blob(c + V(x, y, 0.29 + 0.07 * (1 - r)), (k, k, k), seg=7, rings=5)
    deco(p, 'foam', fo)
    decal(deco(p, 'water', Shape().cyl(c + Z * 0.285, 0.2, 0.01, seg=16)))
    human(p, at_(c + V(-0.24, 0, 0.17), 90), 'skin', None, 14, hair='hair', style='bun', arms=((-0.21, -0.2, 0.19), (0.21, -0.2, 0.19)))
    tp = Shape().tube([c + V(0.56, 0, 0.0), c + V(0.56, 0, 0.5), c + V(0.46, 0, 0.54), c + V(0.42, 0, 0.48)], [0.014] * 4, seg=7)
    deco(p, 'brass', tp)
    deco(p, 'coat_c', K.blend(Shape(), [(c + V(0.18, -0.05, 0.42), (0.05, 0.036, 0.034)), (c + V(0.14, -0.05, 0.465), (0.027, 0.027, 0.027))], 0.02))
    deco(p, 'orange', Shape().blob(c + V(0.11, -0.05, 0.462), (0.018, 0.012, 0.007), seg=7, rings=4))
    scr(p, c + V(0.33, 0.1, 0.36), Z, True)
    stand(R, c.x, c.y, U1)
    # basin and mirror against the right wall
    c = V(UX1 - WT - 0.18, 0.45, z)
    f = solid(c + V(-0.17, -0.38, 0), c + V(0.17, 0.38, 0.36), lambda q: q.box(c + V(-0.16, -0.38, 0.12), c + V(0.17, 0.38, 0.34), 0.008))
    p = part('washstand', 'wood', f)
    tp = Shape().box(c + V(-0.175, -0.39, 0.34), c + V(0.17, 0.39, 0.362), 0.005).lathe([(0.05, 0), (0.1, 0.05), (0.11, 0.075), (0.095, 0.075), (0.05, 0.02)], c + V(-0.01, -0.18, 0.36), seg=16)
    deco(p, 'white', tp)
    deco(p, 'mirror', Shape().cyl(c + V(0.155, -0.12, 0.72), 0.2, 0.014, axis=X, seg=24))
    deco(p, 'brass', Shape().tube([c + V(0.12, -0.18, 0.36), c + V(0.12, -0.18, 0.5), c + V(0.03, -0.18, 0.5)], [0.012] * 3, seg=6))
    deco(p, 'towel_b', Shape().box(c + V(-0.12, 0.14, 0.362), c + V(0.1, 0.32, 0.4), 0.012).box(c + V(-0.11, 0.15, 0.4), c + V(0.09, 0.31, 0.43), 0.012))
    scr(p, c + V(0.0, 0.03, 0.362), Z, True)
    stand(R, c.x, c.y, U1)
    # the shower at the back: a glass box
    c = V(2.72, 1.55, z)
    f = Fine()
    f.px.box(c + V(-0.4, -0.42, 0), c + V(0.4, 0.42, 0.14), 0)
    f.look(lambda q: q.box(c + V(-0.4, -0.42, 0), c + V(0.4, 0.42, 0.07), 0.01))
    p = part('shower', 'white', f)
    gl, st = Shape(), Shape()
    gl.box(c + V(-0.4, -0.42, 0.07), c + V(-0.39, 0.42, 0.95)).box(c + V(-0.4, -0.42, 0.07), c + V(0.1, -0.41, 0.95))
    decal(deco(p, 'glass', gl))
    for a, b in ((-0.395, -0.415), (-0.395, 0.41), (0.1, -0.415)):
        st.box(c + V(a - 0.01, b - 0.01, 0.07), c + V(a + 0.01, b + 0.01, 0.96))
    st.tube([c + V(0.3, 0.36, 0.1), c + V(0.3, 0.36, 0.98), c + V(0.12, 0.2, 1.0)], [0.012] * 3, seg=6).cyl(c + V(0.12, 0.2, 0.985), 0.09, 0.014, seg=16)
    deco(p, 'steel', st)
    dr = Shape()
    for k in range(18):
        a = k * 2.4
        dr.cyl(c + V(0.12 + 0.07 * math.cos(a) * (k % 3) / 2, 0.2 + 0.07 * math.sin(a) * (k % 3) / 2, 0.3 + 0.035 * k), 0.004, 0.06, seg=4)
    decal(deco(p, 'jet', dr))
    scr(p, c + V(0.2, 0.2, 0.07), Z, True)
    stand(R, c.x - 0.2, c.y - 0.22, U1)
    # the wardrobe wall with his dinner jackets
    c = V(1.92, 1.72, z)
    f = Fine()
    for lo, hi in (((-0.36, -0.2, 0.86), (0.36, 0.22, 0.95)), ((-0.36, -0.2, 0.142), (-0.31, 0.22, 0.858)), ((0.31, -0.2, 0.142), (0.36, 0.22, 0.858)), ((-0.308, 0.17, 0.142), (0.308, 0.22, 0.858))):
        f.box(c + V(*lo), c + V(*hi), 0.005)
    f.px.box(c + V(-0.36, -0.2, 0), c + V(0.36, 0.22, 0.14), 0)
    f.look(lambda q: q.box(c + V(-0.36, -0.2, 0), c + V(0.36, 0.22, 0.06), 0.005).box(c + V(-0.355, -0.195, 0.05), c + V(-0.312, 0.218, 0.15)).box(c + V(0.312, -0.195, 0.05), c + V(0.355, 0.218, 0.15)).box(c + V(-0.31, 0.172, 0.05), c + V(0.31, 0.218, 0.15)))
    p = part('wardrobe', 'wood', f)
    st = Shape().tube([c + V(-0.31, 0, 0.8), c + V(0.31, 0, 0.8)], [0.012] * 2, seg=6)
    deco(p, 'steel', st)
    jk = {m: Shape() for m in ('suit', 'white', 'coat_b')}
    for k, m in enumerate(('suit', 'suit', 'white', 'suit', 'coat_b', 'suit')):
        x = c.x - 0.25 + 0.1 * k
        jk[m].prism([V(x - 0.02, c.y - 0.13, z + 0.28), V(x - 0.02, c.y + 0.1, z + 0.28), V(x - 0.02, c.y + 0.12, z + 0.68), V(x - 0.02, c.y, z + 0.77), V(x - 0.02, c.y - 0.15, z + 0.68)], X * 0.05, 0.008)
    for m, q in jk.items():
        deco(p, m, q)
    sh = Shape()
    for k in range(3):
        sh.blob(c + V(-0.2 + 0.2 * k, -0.08, 0.1), (0.045, 0.1, 0.04), seg=8, rings=5)
    deco(p, 'black', sh)
    scr(p, c + V(0, 0, 0.95), Z, True)
    stand(R, c.x, c.y, U1)


def roof_terrace():
    t = BLOCK['terrace_slab']
    z = U1 + 0.019
    H = U1 + 0.012
    # the hot tub
    c = V(-1.95, 0.35, z)
    f = Fine()
    f.px.box(c + V(-0.5, -0.5, 0), c + V(0.5, 0.5, 0.34), 0)
    f.look(lambda q: K.hoop(q, [(0.4, 0.0), (0.52, 0.0), (0.52, 0.34), (0.44, 0.34), (0.42, 0.1)], c, seg=28))
    p = part('hot_tub', 'wood', f)
    st = Shape()
    for k in range(28):
        a = 2 * math.pi * k / 28
        d = V(math.cos(a), math.sin(a), 0)
        bar(st, c + d * 0.523 + Z * 0.01, c + d * 0.523 + Z * 0.33, 0.008, 0.006, side=V(-d.y, d.x, 0))
    decal(deco(p, 'wood_b', st))
    K.hoop(rm := Shape(), [(0.42, 0.33), (0.55, 0.33), (0.55, 0.36), (0.42, 0.36)], c, seg=28)
    deco(p, 'oak', rm)
    deco(p, 'tile', Shape().cyl(c + Z * 0.12, 0.43, 0.02, seg=28))
    decal(deco(p, 'water', Shape().cyl(c + Z * 0.27, 0.43, 0.02, seg=28)))
    bb = Shape()
    for k in range(20):
        a, r = k * 2.4, 0.05 + 0.017 * k
        bb.blob(c + V(r * math.cos(a), r * math.sin(a), 0.285), (0.022, 0.022, 0.012), seg=6, rings=4)
    deco(p, 'foam', bb)
    human(p, at_(c + V(0.05, 0.27, 0.12), 0), 'skin_b', None, 10, hair='black', skin='skin_b', shades=True, arms=((-0.3, 0.08, 0.26), (0.3, 0.08, 0.26)))
    human(p, at_(c + V(-0.24, -0.08, 0.1), 80), 'coat_a', None, 10, hair='hair_b', style='bun', arms=((-0.24, 0.02, 0.26), (0.16, -0.2, 0.24)))
    scr(p, c + V(0.5 * 0.72, -0.5 * 0.72, 0.36) * 1.0, Z, True)
    stand(t, c.x, c.y, H)
    # glass balustrades along the edge, with screws outwards
    def rail(p0, p1, n, xs, name='balustrade', z=None):
        ex = (p1 - p0).normalized()
        ln = (p1 - p0).length
        fr = frame(p0, ex, Z, n)
        f = Fine()
        f.px.box(V(0, 0, -0.065), V(ln, 0.42, 0.065), 0, fr)
        f.look(lambda q: q.box(V(0, 0, -0.03), V(ln, 0.06, 0.03), 0.004, fr).box(V(0, 0.4, -0.022), V(ln, 0.43, 0.022), 0.006, fr))
        p = part(name, 'steel', f)
        decal(deco(p, 'glass', Shape().box(V(0.01, 0.05, -0.006), V(ln - 0.01, 0.41, 0.006), 0, fr)))
        pl = Shape()
        for k, x in enumerate(xs):
            pl.cyl(fr @ V(x, 0.22, 0.03), 0.075, 0.062, axis=n, seg=14)
            scr(p, fr @ V(x, 0.22, 0.066), n, k == 0, 0.3 * k)
        deco(p, 'steel', pl)
        return p
    BLOCK['rail'] = rail
    rail(V(-2.86, -0.86, z), V(UX0 - 0.1, -0.86, z), -Y, (0.55, 1.6))
    rail(V(-2.86, 2.5, z), V(-2.86, -0.78, z), -X, (0.8, 2.5))
    # loungers' corner: a sofa of planks and a parasol
    c = V(-1.55, 1.75, z)
    p = seat('terrace_sofa', c + V(-0.5, -0.24, 0), c + V(0.5, 0.24, 0.24), [(c + V(-0.5, 0.12, 0.1), c + V(0.5, 0.28, 0.44))], 'linen')
    for x, m in ((-0.33, 'cushion_b'), (0.33, 'cushion')):
        k = Shape()
        K.pillow(k, c + V(x, 0.06, 0.34), (0.2, 0.2, 0.08), Matrix.Rotation(68 * D2R, 4, 'X'), n=7)
        deco(p, m, k)
    scr(p, c + V(0, -0.08, 0.235), Z, True)
    stand(t, c.x, c.y, H)
    # a telescope for looking at yachts
    c = V(-2.55, 2.1, z)
    f = solid(c + V(-0.17, -0.17, 0), c + V(0.17, 0.17, 0.6), lambda q: [q.tube([c + Z * 0.5, c + V(0.16 * math.cos(a), 0.16 * math.sin(a), 0)], [0.016, 0.012], seg=6) for a in (0.4, 2.5, 4.6)])
    p = part('telescope', 'oak', f)
    d = V(-0.75, -0.55, 0.28).normalized()
    o = c + Z * 0.55
    deco(p, 'white', Shape().cyl(o + d * 0.06, 0.045, 0.34, axis=d, seg=14))
    deco(p, 'brass', Shape().cyl(o + d * 0.24, 0.052, 0.05, axis=d, seg=14).cyl(o - d * 0.15, 0.028, 0.09, axis=d, seg=10).blob(o - Z * 0.045, (0.03,) * 3, seg=8, rings=6))
    scr(p, c + Z * 0.605, Z, True)
    stand(t, c.x, c.y, H)
    planter('roof_planter', V(-1.05, -0.5, z), 0.34, 0.17, t, H)


def planter(name, c, hx, hy, host, zh, mc=0.0, m='white'):
    p = part(name, m, bx(c.x - hx, c.x + hx, c.y - hy, c.y + hy, c.z, c.z + 0.26, 0.4), mc, bev=0.01)
    deco(p, 'soil', Shape().box(c + V(-hx + 0.03, -hy + 0.03, 0.25), c + V(hx - 0.03, hy - 0.03, 0.268)))
    a, b = Shape(), Shape()
    for k, s in ((-1, 1), (1, 1.1)):
        agave(a, b, c + V(k * (hx - 0.13), 0, 0.26), 0.17 * s)
    decal(deco(p, 'agave', a))
    b.bm.free()
    scr(p, c + Z * 0.268, Z, True, mc)
    stand(host, c.x, c.y, zh, mc)
    return p


def agave(sh, tip, c, r):
    for k in range(13):
        a = k * 2.4
        t = k / 13
        d = V(math.cos(a), math.sin(a), 0)
        up = 0.35 + 1.3 * t
        e = (d + Z * up).normalized()
        n = V(-d.y, d.x, 0)
        o = c + d * r * 0.08
        w = r * 0.13
        m = o + e * r * 0.5 - Z * 0.004
        q = o + e * r * (1.15 - 0.2 * t)
        for tri in ((o - n * w * 0.6, m - n * w, m + Z * -0.012, o), (o, m + Z * -0.012, m + n * w, o + n * w * 0.6), (m - n * w, q, m + Z * -0.012), (m + Z * -0.012, q, m + n * w)):
            sh.bm.faces.new([sh.bm.verts.new(v) for v in tri])


# ===================================================================== outside =====================================================================
def palm(c, h, host, lean=0.2, fr=11, size=1.0, mc=0.0):
    f = Fine()
    top_ = c + V(lean, 0, h)
    f.px.box(c + V(-0.17, -0.17, 0), c + V(0.17, 0.17, 0.1 * h), 0)
    pts = [c + V(lean * t ** 2, 0, h * t) for t in (0, 0.1, 0.25, 0.4, 0.55, 0.7, 0.85, 1.0)]
    for a, b in zip(pts[1:-1], pts[2:-1]):
        f.px.box(V(min(a.x, b.x) - 0.1, c.y - 0.1, a.z + 0.003), V(max(a.x, b.x) + 0.1, c.y + 0.1, b.z), 0)
    f.px.box(V(top_.x - 0.17, c.y - 0.17, pts[-2].z + 0.003), top_ + V(0.17, 0.17, 0), 0)
    n = round(h / 0.11)

    def trunk(q):
        for k in range(n):
            t0, t1 = k / n, (k + 1) / n
            r = 0.13 - 0.055 * min(1, t0 * 3) + 0.012 * (t0 > 0.9)
            a, b = c + V(lean * t0 ** 2, 0, h * t0), c + V(lean * t1 ** 2, 0, h * t1)
            q.cyl((a + b) / 2, r * 0.86, (b - a).length * 1.02, axis=b - a, r2=r * 1.08, seg=9)
    f.look(trunk)
    t = part('palm_trunk', 'bark', f, mc)
    scr(t, V(c.x + lean * 0.3 + 0.1, c.y, c.z + h * 0.55), X, True, mc)
    stand(host, c.x, c.y, c.z - 0.006, mc)
    anchor(t, top_, Z, mc)
    o = top_ + Z * 0.007
    f = Fine()
    f.px.box(o + V(-0.22, -0.22, 0), o + V(0.22, 0.22, 0.24), 0)
    f.look(lambda q: q.blob(o + Z * 0.09, (0.11, 0.11, 0.13), seg=10, rings=7))
    p = part('palm_crown', 'palm_b', f, mc)
    A, B2 = Shape(), Shape()
    for k in range(fr * 2):
        a = 2 * math.pi * k / fr + (0.28 if k >= fr else 0)
        up = 0.75 if k >= fr else 0.25
        L = size * RND.uniform(0.85, 1.05) * (0.8 if k >= fr else 1)
        d = V(math.cos(a), math.sin(a), 0)
        nn = V(-d.y, d.x, 0)
        q = (A, B2)[k % 2]
        P = lambda t: o + Z * 0.1 + d * L * t * 0.95 + Z * (up * L * t - 1.05 * L * t * t)  # noqa: B023, E731
        N = 8
        for s in (-1, 1):
            for j in range(N):
                u0, u1 = (j + 0.05) / N, (j + 1.25) / N
                w = 0.27 * size * math.sin(math.pi * min(1, 0.12 + 0.88 * (j + 0.5) / N) ** 0.8) + 0.03
                a0, a1 = P(u0), P(min(1, u1))
                tip = (a0 + a1) / 2 + nn * s * w + d * w * 0.55 - Z * w * 0.55
                q.bm.faces.new([q.bm.verts.new(v) for v in (a0, a1, tip)])
        q.tube([P(x) for x in (0, 0.35, 0.7, 1)], [0.014, 0.012, 0.009, 0.004], seg=4)
    decal(deco(p, 'palm', A))
    decal(deco(p, 'palm_b', B2))
    nu = Shape()
    for k in range(5):
        a = k * 1.257
        nu.blob(o + V(0.12 * math.cos(a), 0.12 * math.sin(a), 0.0), (0.055, 0.055, 0.06), seg=8, rings=6)
    deco(p, 'bark', nu)
    scr(p, o + Z * 0.225, Z, True, mc)


def cypress(c, h, host, mc=0.0):
    f = Fine()
    r = 0.2
    f.px.box(c + V(-0.18, -0.18, 0), c + V(0.18, 0.18, h * 0.8), 0)
    prof = [(0.06, 0.06), (0.15, 0.1), (r, h * 0.3), (r * 0.85, h * 0.6), (r * 0.45, h * 0.85), (0.01, h)]
    f.look(lambda q: q.lathe(prof, c, seg=14))
    p = part('cypress', 'cypress', f, mc)
    a, b = Shape(), Shape()
    cv = K.Curve([(z, q) for q, z in prof])
    for _ in range(230):
        t = RND.random() ** 0.85
        z = 0.1 + (h - 0.12) * t
        q = cv(z)[0]
        an = RND.uniform(0, 6.28)
        d = V(math.cos(an), math.sin(an), 0)
        o = c + d * q + Z * z
        K.leaf(RND.choice((a, b)), o, (Z + d * 0.25) * 0.07, V(-d.y, d.x, 0) * 0.026, 0.01, d)
    decal(deco(p, 'cypress', a))
    decal(deco(p, 'cypress_b', b))
    deco(p, 'bark', Shape().cyl(c + Z * 0.05, 0.05, 0.12, seg=8))
    scr(p, c + V(r, 0, h * 0.33), X, True, mc)
    stand(host, c.x, c.y, c.z - 0.006, mc)


def lounger(name, c, turn, towel, host, mc=0.0, who=None):
    g = at_(c, turn)      # head at +y, feet at -y
    f = Fine()
    f.px.box(V(-0.17, -0.48, 0), V(0.17, 0.42, 0.2), 0, g)
    al = 40 * D2R
    bk = Matrix.Translation(V(0, 0.1, 0.165)) @ Matrix.Rotation(al, 4, 'X')

    def look(q):
        for k in range(8):
            q.box(V(-0.17, -0.47 + 0.072 * k, 0.15), V(0.17, -0.47 + 0.072 * k + 0.058, 0.17), 0)
        for k in range(6):
            q.box(V(-0.17, 0.01 + 0.072 * k, 0), V(0.17, 0.068 + 0.072 * k, 0.02), 0, bk)
        for s in (-1, 1):
            q.box(V(s * 0.16 - 0.015, -0.48, 0.115), V(s * 0.16 + 0.015, 0.4, 0.152), 0)
            for y in (-0.42, 0.34):
                q.box(V(s * 0.16 - 0.015, y - 0.02, 0), V(s * 0.16 + 0.015, y + 0.02, 0.12), 0)
        place(q, g)
    f.look(look)
    p = part(name, 'wood', f, mc)
    tw = Shape()
    K.sheet(tw, [[V(x, y, 0.175 + 0.003 * math.sin(y * 30)) for y in (-0.45, -0.3, -0.15, 0, 0.09)] + [bk @ V(x, y, 0.024) for y in (0.1, 0.25, 0.4)] for x in (-0.14, 0, 0.14)], 0.012)
    deco(p, towel, place(tw, g))
    if who:
        up = human(p, g @ Matrix.Translation(V(0, 0.08, 0.165)), who, 'out', 48, 'skin', 'hair_b', shades=True, style='long', arms=((-0.17, -0.1, 0.06), (0.17, -0.1, 0.06)), feet='skin')
        sunhat(p, up)
        scr(p, g @ V(0, -0.42, 0.185), Z, True, mc)
    else:
        scr(p, g @ V(0, -0.2, 0.185), Z, True, mc)
    stand(host, c.x, c.y, c.z - 0.006, mc)


def garden():
    t1, t2, t3, t4, t5, t6, t7 = (BLOCK['t%d' % k] for k in range(1, 8))
    G = GT + 0.006
    # beside the pool: two loungers and a parasol
    lounger('lounger', V(-3.54, -0.98, G), 90, 'towel', t1, who='coat_a')
    lounger('lounger', V(-1.95, -1.0, G), -90, 'towel_b', t1, 0.1)
    c = V(-2.72, -1.0, G)
    f = Fine()
    f.px.box(c + V(-0.17, -0.17, 0), c + V(0.17, 0.17, 0.24), 0).box(c + V(-0.05, -0.05, 0.2), c + V(0.05, 0.05, 1.2), 0).box(c + V(-0.36, -0.36, 1.14), c + V(0.36, 0.36, 1.36), 0)

    def shade(q):
        n = 8
        for k in range(n):
            a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
            P = lambda a, r, z: c + V(r * math.cos(a), r * math.sin(a), z)  # noqa: E731
            tp = c + Z * 1.42
            m = (a0 + a1) / 2
            for s in ((P(a0, 0.62, 1.16), P(m, 0.57, 1.18), tp), (P(m, 0.57, 1.18), P(a1, 0.62, 1.16), tp), (P(a0, 0.62, 1.09), P(m, 0.57, 1.11), P(m, 0.57, 1.18), P(a0, 0.62, 1.16)), (P(m, 0.57, 1.11), P(a1, 0.62, 1.09), P(a1, 0.62, 1.16), P(m, 0.57, 1.18))):
                q.bm.faces.new([q.bm.verts.new(v) for v in s])
                q.bm.faces.new([q.bm.verts.new(v - Z * 0.006) for v in reversed(s)])
    f.look(shade)
    p = part('parasol', 'linen', f)
    st = Shape()
    for k in range(0, 8, 2):
        a0, a1 = 2 * math.pi * k / 8, 2 * math.pi * (k + 1) / 8
        for u in ((a0, (a0 + a1) / 2), ((a0 + a1) / 2, a1)):
            r = [0.62 if abs(x - a0) < 1e-6 or abs(x - a1) < 1e-6 else 0.57 for x in u]
            z = [1.16 if q == 0.62 else 1.18 for q in r]
            a, b = (c + V(q * math.cos(x), q * math.sin(x), h) for x, q, h in zip(u, r, z))
            tp = c + Z * 1.42
            nn = (b - a).cross(tp - a).normalized()
            nn = nn if nn.z > 0 else -nn
            st.bm.faces.new([st.bm.verts.new(v + nn * 0.004) for v in (a, b, tp)])
    decal(deco(p, 'cushion_b', st))
    deco(p, 'oak', Shape().cyl(c + Z * 0.7, 0.02, 1.4, seg=8).cyl(c + Z * 0.21, 0.17, 0.025, seg=16).cyl(c + Z * 0.02, 0.15, 0.04, seg=16).blob(c + Z * 1.44, (0.03,) * 3, seg=8, rings=5))
    dk = Shape().cyl(c + V(0.09, -0.06, 0.265), 0.02, 0.085, r2=0.028, seg=9)
    deco(p, 'orange', dk)
    n = V(0, -0.28, 0.6).normalized()
    scr(p, c + V(0, -0.28, 1.29) + n * 0.0, n, True)
    stand(t1, c.x, c.y, GT)
    # the fire pit with seats
    c = V(0.1, -1.4, G)
    f = Fine()
    f.px.box(c + V(-0.3, -0.3, 0), c + V(0.3, 0.3, 0.2), 0)
    f.look(lambda q: K.hoop(q, [(0.2, 0.0), (0.33, 0), (0.33, 0.2), (0.24, 0.2), (0.2, 0.12)], c, seg=24))
    p = part('fire_pit', 'concrete', f)
    deco(p, 'soil', Shape().cyl(c + Z * 0.1, 0.22, 0.04, seg=18))
    lg, fi = Shape(), Shape()
    for a in (0.3, 1.35, 2.4):
        lg.cyl(c + Z * 0.15, 0.03, 0.34, axis=V(math.cos(a), math.sin(a), 0.12), seg=7)
    for k in range(7):
        a = k * 0.9
        r, h = (0, 0.32) if k == 0 else (0.08, RND.uniform(0.15, 0.24))
        fi.lathe([(0.012, 0), (0.05, 0.05), (0.03, h * 0.55), (0.003, h)], c + V(r * math.cos(a), r * math.sin(a), 0.13), seg=8)
    deco(p, 'bark', lg)
    deco(p, 'fire', fi)
    scr(p, c + V(0.0, -0.265, 0.2), Z, True)
    stand(t3, c.x, c.y, GT)
    for x, y, m in ((-0.62, -1.2, 'cushion_b'), (0.55, -0.92, 'cushion')):
        c = V(x, y, G)
        f = solid(c + V(-0.18, -0.18, 0), c + V(0.18, 0.18, 0.24), lambda q: K.pillow(q, c + Z * 0.12, (0.42, 0.42, 0.26), n=9))  # noqa: B023
        p = part('pouf', m, f, 0.1)
        sm = Shape()
        for a in range(8):
            t = a * math.pi / 4
            sm.tube([c + V(0.2 * math.cos(t) * r, 0.2 * math.sin(t) * r, h) for r, h in ((0.2, 0.25), (0.6, 0.235), (0.93, 0.17))], [0.005] * 3, seg=4)
        deco(p, 'linen', sm)
        scr(p, c + Z * 0.248, Z, True, 0.1)
        stand(t3, x, y, GT, 0.1)
    # agaves and a palm in front
    palm(V(-0.42, -2.75, G), 2.25, t2, lean=-0.2, size=0.95)
    a, b = Shape(), Shape()
    for x, y, r in ((-0.82, -3.25, 0.2), (0.05, -3.3, 0.24), (0.1, -2.35, 0.2), (-0.8, -2.55, 0.15)):
        agave(a, b, V(x, y, GT), r)
    b.bm.free()
    decal(deco(t2, 'agave', a))
    rk = Shape()
    for x, y, r in ((-0.15, -3.42, 0.1), (0.2, -3.05, 0.08), (-0.55, -3.38, 0.08), (0.14, -2.62, 0.07)):
        rk.blob(V(x, y, GT + r * 0.3), (r * 1.2, r, r * 0.8), seg=9, rings=6, shape=lambda v: v * (1 + 0.35 * noise.noise(v * 2 + V(x, y, 0) * 5)))  # noqa: B023
    deco(t2, 'rock_c', rk)
    # the terrace over the garage: barbecue, cook and balustrade
    BLOCK['rail'](V(1.28, GAR[2] + 0.06, G), V(TX - 0.08, GAR[2] + 0.06, G), -Y, (0.55, 2.35), 'garage_balustrade')
    c = V(3.72, -0.95, G)
    f = solid(c + V(-0.3, -0.18, 0), c + V(0.3, 0.18, 0.44), lambda q: q.box(c + V(-0.3, -0.17, 0.03), c + V(0.3, 0.17, 0.34), 0.012))
    p = part('barbecue', 'iron', f)
    deco(p, 'steel', Shape().box(c + V(-0.31, -0.18, 0.34), c + V(0.31, 0.18, 0.365), 0.004).tube([c + V(-0.2, -0.2, 0.28), c + V(0.2, -0.2, 0.28)], [0.012] * 2, seg=6))
    gr, sg = Shape(), Shape()
    for k in range(9):
        gr.box(c + V(-0.26 + 0.065 * k - 0.005, -0.14, 0.366), c + V(-0.26 + 0.065 * k + 0.005, 0.14, 0.374))
    for k in range(5):
        sg.tube([c + V(-0.2 + 0.09 * k, -0.07, 0.39), c + V(-0.2 + 0.09 * k, 0.07, 0.39)], [0.02] * 2, seg=7)
    deco(p, 'black', gr)
    deco(p, 'pot', sg)
    scr(p, c + V(0.0, -0.0, 0.41), Z, True)
    stand(t4, c.x, c.y, GT)
    planter('terrace_planter', V(2.1, -1.0, G), 0.42, 0.17, t4, GT, 0.0)
    # the lawn on the left: a lemon tree, a shower and a palm
    c = V(-3.55, 0.15, G)
    f = Fine()
    f.px.box(c + V(-0.2, -0.2, 0), c + V(0.2, 0.2, 0.3), 0).box(c + V(-0.05, -0.05, 0.3), c + V(0.05, 0.05, 0.6), 0).box(c + V(-0.28, -0.28, 0.6), c + V(0.28, 0.28, 1.12), 0)
    f.look(lambda q: q.lathe([(0.13, 0), (0.18, 0.2), (0.21, 0.24), (0.21, 0.29), (0.17, 0.29), (0.16, 0.24)], c, seg=18))
    p = part('lemon_tree', 'pot', f)
    deco(p, 'soil', Shape().cyl(c + Z * 0.25, 0.17, 0.02, seg=16))
    deco(p, 'bark', Shape().tube([c + Z * 0.2, c + V(0.02, 0, 0.45), c + V(0, 0, 0.75)], [0.032, 0.026, 0.02], seg=8))
    lf, l2, co = Shape(), Shape(), Shape()
    balls = [(c + V(0, 0, 0.86), (0.3, 0.3, 0.28))]
    K.foliage((lf, l2), balls, 230, 0.06, RND, (0.6, 0.4), core=co)
    deco(p, 'leaf', co)
    decal(deco(p, 'leaf', lf))
    decal(deco(p, 'palm_b', l2))
    lm = Shape()
    for k in range(13):
        a, h = k * 2.4, -0.75 + 1.4 * k / 13
        r = math.sqrt(1 - h * h)
        lm.blob(c + V(0.3 * r * math.cos(a), 0.3 * r * math.sin(a), 0.86 + 0.27 * h), (0.034, 0.034, 0.042), seg=8, rings=6)
    deco(p, 'lemon', lm)
    scr(p, c + Z * 1.145, Z, True)
    stand(t5, c.x, c.y, GT)
    palm(V(-3.5, 2.2, G), 2.7, t5, lean=-0.18, size=1.0)
    # croquet with the dog
    c = V(-3.5, 1.05, G)
    f = Fine()
    f.px.box(c + V(-0.17, -0.3, 0), c + V(0.17, 0.26, 0.42), 0)
    f.look(lambda q: K.blend(q, [(c + V(0, 0.08, 0.17), (0.1, 0.16, 0.1)), (c + V(0, -0.1, 0.24), (0.08, 0.09, 0.12)), (c + V(0, -0.17, 0.36), (0.075, 0.08, 0.07)), (c + V(0, -0.25, 0.34), (0.042, 0.065, 0.036))], 0.045))
    f.look(lambda q: [q.tube([c + V(s * 0.055, y, 0.14), c + V(s * 0.06, y, 0.015)], [0.034, 0.028], seg=7) for s in (-1, 1) for y in (-0.1, 0.16)] + [q.tube([c + V(0, 0.22, 0.2), c + V(0.03, 0.3, 0.3), c + V(0.05, 0.31, 0.38)], [0.022, 0.016, 0.01], seg=6)])
    p = part('dog', 'hair_b', f)
    er = Shape()
    for s in (-1, 1):
        er.blob(c + V(s * 0.075, -0.15, 0.36), (0.02, 0.042, 0.06), seg=8, rings=6)
    deco(p, 'leather', er)
    bk = Shape().blob(c + V(0, -0.315, 0.35), (0.02, 0.014, 0.014), seg=7, rings=5)
    for s in (-1, 1):
        bk.blob(c + V(s * 0.034, -0.235, 0.385), (0.01, 0.008, 0.012), seg=6, rings=4)
    deco(p, 'black', bk)
    K.hoop(cl := Shape(), [(0.07, 0), (0.088, 0), (0.088, 0.024), (0.07, 0.024)], c + V(0, -0.135, 0.285), axis=V(0, -0.5, 1), seg=14)
    deco(p, 'coat_a', cl)
    deco(p, 'coat_c', Shape().blob(c + V(0.2, -0.32, 0.05), (0.05,) * 3, seg=10, rings=7))
    scr(p, c + V(0, 0.08, 0.275), Z, True)
    stand(t5, c.x, c.y, GT)
    # the back: hedges, and the bins that nobody shows you
    for x0, x1 in ((-2.45, -0.95), (0.75, 2.05)):
        c = V((x0 + x1) / 2, 2.76, G)
        hx = (x1 - x0) / 2
        f = Fine()
        f.px.box(c + V(-hx, -0.16, 0), c + V(hx, 0.16, 0.5), 0)
        f.look(lambda q: q.box(c + V(-hx + 0.02, -0.14, 0), c + V(hx - 0.02, 0.14, 0.48), 0.05))  # noqa: B023
        p = part('hedge', 'cypress', f)
        a, b, bl = Shape(), Shape(), Shape()
        for _ in range(round(hx * 330)):
            w = RND.random()
            if w < 0.36:
                o, n = c + V(RND.uniform(-hx, hx), RND.uniform(-0.14, 0.14), 0.485), Z
            elif w < 0.92:
                s = RND.choice((-1, 1))
                o, n = c + V(RND.uniform(-hx, hx), s * 0.145, RND.uniform(0.03, 0.48)), Y * s
            else:
                s = RND.choice((-1, 1))
                o, n = c + V(s * (hx - 0.015), RND.uniform(-0.14, 0.14), RND.uniform(0.03, 0.48)), X * s
            e = n.orthogonal().normalized()
            t = RND.uniform(0, 6.28)
            d = (e * math.cos(t) + n.cross(e) * math.sin(t) + n * 0.4).normalized()
            K.leaf(RND.choice((a, b)), o + n * 0.01, d * 0.045, d.cross(n).normalized() * 0.024, 0.01, n)
            if RND.random() < 0.09:
                bl.blob(o + n * 0.025, (0.024,) * 3, seg=6, rings=4)
        decal(deco(p, 'leaf', a))
        decal(deco(p, 'cypress_b', b))
        deco(p, 'bloom', bl)
        scr(p, c + V(-hx * 0.45, 0.16, 0.27), Y, True)
        scr(p, c + V(hx * 0.45, 0.16, 0.27), Y, min_cx=0.4)
        stand(t6, c.x, c.y, GT)
    c = V(-0.35, 2.76, G)
    f = Fine()
    f.px.box(c + V(-0.3, -0.17, 0), c + V(0.3, 0.17, 0.42), 0)
    f.look(lambda q: [q.box(c + V(x - 0.13, -0.13, 0.03), c + V(x + 0.13, 0.13, 0.36), 0.014) for x in (-0.15, 0.15)])
    p = part('bins', 'iron', f)
    for x, m in ((-0.15, 'cypress_b'), (0.15, 'coat_b')):
        deco(p, m, Shape().box(c + V(x - 0.14, -0.14, 0.36), c + V(x + 0.14, 0.15, 0.4), 0.01))
    scr(p, c + V(0, 0, 0.405), Z, True)
    stand(t6, c.x, c.y, GT)
    # the lawn on the right: cypresses, and the robot that mows it
    cypress(V(3.72, 2.45, G), 1.9, t7)
    cypress(V(3.72, 1.1, G), 1.7, t7, 0.0)
    c = V(3.6, 0.05, G)
    f = solid(c + V(-0.18, -0.25, 0), c + V(0.18, 0.25, 0.17), lambda q: K.blend(q, [(c + V(0, -0.05, 0.09), (0.16, 0.18, 0.07)), (c + V(0, 0.1, 0.1), (0.14, 0.14, 0.07))], 0.05))
    p = part('robot_mower', 'orange', f)
    wh, rm = Shape(), Shape()
    for s in (-1, 1):
        wheel(wh, rm, c + V(s * 0.16, 0.13, 0.085), 0.085, 0.05)
    deco(p, 'tyre', wh)
    deco(p, 'steel', rm)
    deco(p, 'led', Shape().box(c + V(-0.05, -0.17, 0.145), c + V(0.05, -0.13, 0.165), 0.004))
    scr(p, c + V(0, 0.02, 0.172), Z, True)
    stand(t7, c.x, c.y, GT)


# ===================================================================== build =====================================================================
coast()
terraces()
pool()
garage()
cave()
shell_down()
slabs()
shell_up()
living()
kitchen()
bedroom()
roof_terrace()
garden()
B.join()

if os.environ.get('NOBAKE') is None:
    K.bake_shading(ao_dist=0.36, ao=0.6, edge=0.12, grime=0.12, base=0.96, grain={'wood': ((8, 8, 1.6), 0.24), 'wood_b': ((8, 8, 1.6), 0.24), 'deck': ((10, 1.6, 6), 0.24), 'oak': ((7, 7, 2), 0.14), 'floor': ((2, 14, 6), 0.18),
                                                                                    'grass': ((2.4, 2.4, 1), 0.2), 'rock': ((1.4, 1.4, 6), 0.24), 'rock_b': ((1.4, 1.4, 6), 0.2), 'bark': ((3, 3, 14), 0.25)})
B.save(ROOT, 'villa')
