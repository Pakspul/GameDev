"""The steam train for Unscrew's realism mode. It takes the place of the 3D view's steam train (genSteamTrain): the Edelweiss, a small
mountain engine with its tender and a first-class carriage, crossing a stone viaduct over a gorge in the Alps.

Nothing is static: track, viaduct, rocks and stream come apart too, so there are screws all the way round, underneath as well.

Builds the scene from scratch, saves blender/unscrew/steamtrain.blend and exports games/unscrew/real/steamtrain.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/steamtrain.py   (docs/UNSCREW-BLENDER.md)

What's inside: the boiler's fire tubes, a burning firebox, the driver and the fireman; water under the coal in the tender; four
travellers in the carriage; and a bear asleep in a cave under the line.

No deadlocks, because every screw points up, out to the front or the back, off the two ends, or down where nothing is below it:
  * nothing points from one vehicle to the next, and nothing points down from the train or into the arches;
  * the train stands on its wheels, so everything under it (track, deck, arches, piers, banks) waits for it, from the top down;
  * wheels and rods point outwards; the rods run below the middle of the wheels, so both can be reached.
"""
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Vector, noise

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unscrew_kit as K  # noqa: E402
from unscrew_kit import Shape, Fine, bar, frame  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RND = random.Random(1882)
D2R = math.pi / 180


def V(x, y, z):
    return Vector((x, y, z))


X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow
B = K.Build({
    'livery': ('#2f6b4c', 0.35, 0.1), 'livery_b': ('#1f4a35', 0.4, 0.1), 'coach': ('#2f6b4c', 0.4), 'coach_b': ('#f3e6c8', 0.5), 'lining': ('#e8b84a', 0.35, 0.5), 'brass': ('#e0ab3f', 0.25, 0.75), 'copper': ('#c9713f', 0.3, 0.7),
    'black': ('#26282d', 0.5, 0.15), 'smoke': ('#33363c', 0.55, 0.2), 'steel': ('#aab2ba', 0.28, 0.75), 'wheel': ('#c23b32', 0.45), 'frame': ('#a8322b', 0.5), 'rail': ('#8f8680', 0.32, 0.65), 'sleeper': ('#5f4837', 0.95), 'ballast': ('#8f8a82', 0.95), 'ballast_b': ('#aba59b', 0.95),
    'roof': ('#d9d3c4', 0.7), 'roof_b': ('#b9b2a2', 0.7), 'wood': ('#a9794a', 0.8), 'wood_b': ('#7a5333', 0.85), 'floor': ('#b58d5c', 0.85), 'glass': ('#2b3f52', 0.12, 0.3), 'lit': ('#ffc766', 0.5, 0, 0.9), 'lamp': ('#fff0b8', 0.4, 0, 1.0), 'red_lamp': ('#ff4433', 0.4, 0, 0.8), 'fire': ('#ff8a2a', 0.5, 0, 1.4),
    'coal': ('#25262b', 0.4), 'water': ('#4f9fb5', 0.12, 0.05), 'foam': ('#e3f3f5', 0.4), 'steam': ('#ffffff', 0.9, 0, 0.12), 'sign': ('#fff3cf', 0.5), 'plate': ('#a8322b', 0.5),
    'mortar': ('#9c9384', 0.95), 'stone': ('#c4b9a4', 0.92), 'stone_b': ('#ab9f89', 0.92), 'trim': ('#d9d0bd', 0.88), 'rock': ('#8f8f93', 0.95), 'bedrock': ('#6d6e74', 0.95), 'bedrock_b': ('#82838a', 0.95),
    'grass': ('#7fae52', 0.95), 'grass_b': ('#5f8f40', 0.95), 'snow': ('#fbfdff', 0.8), 'soil': ('#7d6249', 0.95), 'fir': ('#3f7a4f', 0.9), 'fir_b': ('#55935f', 0.9), 'bark': ('#6f553e', 0.95), 'flower': ('#ef7fa8', 0.7), 'flower_b': ('#f6d24a', 0.7), 'pebble': ('#a9a8a4', 0.8),
    'skin': ('#e3ab84', 0.7), 'overall': ('#3f5f8f', 0.85), 'shirt': ('#c9493f', 0.85), 'tweed': ('#8a6a45', 0.9), 'dress': ('#8a4f9a', 0.85), 'conductor': ('#2b3a5a', 0.8), 'child': ('#e79a3a', 0.85), 'hair': ('#7a4a2c', 0.9), 'beard': ('#eeeae0', 0.95), 'straw': ('#e6c877', 0.9), 'velvet': ('#a8323f', 0.9), 'linen': ('#f8f3e6', 0.9),
    'bear': ('#7a5236', 0.95), 'bear_b': ('#c39a6f', 0.95), 'goat': ('#a87d54', 0.9), 'goat_b': ('#f0e4cf', 0.9), 'horn': ('#4a4038', 0.7), 'signal': ('#e23b30', 0.5), 'post': ('#f4f1e8', 0.6), 'leather': ('#9a5f36', 0.7),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor

# ===================================================================== the plan =====================================================================
# -y is the front; the engine runs along x, to the right. Heights from the bottom up.
XE, YE = 4.6, 1.5                       # half the length and width of the slice of land
G0, G1 = 0.25, 0.62                     # the bedrock
GW, GB = 0.86, 1.0                      # the stream and its banks
AX = 2.86                               # where the hills begin, at the ends of the viaduct
PX, PH = 1.02, 1.55                     # the piers: their place and the foot of the arches
DZ = 2.5                                # the top of the arches and the hills
RT = 2.86                               # the top of the rails
AZ = RT + 0.5                           # the axles of the driving wheels
FZ = RT + 0.86                          # the top of the floors and running boards: what the bodies stand on
FT = FZ - 0.146                         # the top of the frames, under a floor thick enough to hide a screw
BC, BR = RT + 1.48, 0.56                # the boiler: its middle and radius


def sb(sh, x0, x1, y0, y1, z0, z1, bev=0.0, fr=None):
    """A plain box for the look or for decoration, in the axes of fr."""
    return Shape.box(sh, V(x0, y0, z0), V(x1, y1, z1), bev, fr)


def bx(x0, x1, y0, y1, z0, z1, step=0.4, sh=None, bev=0.0, fr=None):
    return (sh or Fine()).box(V(x0, y0, z0), V(x1, y1, z1), bev, fr, step=step)


def solid(lo, hi, look):
    """A Fine shape with a plain box as its collision shape."""
    f = Fine()
    f.px.box(V(*lo), V(*hi), 0)
    return f.look(look) or f


def decal(o):
    o['decal'] = 1
    return o


def obj(name):
    return bpy.data.objects[name]


def soft(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def face(s):
    """The axes of a face that looks to the front (s = -1) or the back (1): x to the right as you look at it, y up, z out."""
    return frame(V(0, 0, 0), X * -s, Z, Y * s)


def text(host, m, t, at, s, h, depth=0.012, fat=0.004, spacing=1.05):
    fr = face(s)
    return decal(deco(host, m, K.letters(Shape(), t, Matrix.Translation(V(*at)) @ fr, h, depth, fat, spacing)))


def person(name, coat, c, h, hat=None, min_cx=0.0, legs='wood_b', arms=((-0.17, -0.06, 0.4), (0.17, -0.06, 0.4)), turn=0.0, top=0.74, half=(0.17, 0.165)):
    """A little person with one screw on the head, turned to look to turn degrees (0 is the front)."""
    p = K.figure(B, name, coat, V(0, 0, 0), h, legs, arms, min_cx, half=half)
    if hat:
        hat(p, h / 0.72)
    scr(p, V(0, 0, top * h / 0.72), Z, True, min_cx)
    bpy.context.view_layer.update()
    p.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(turn * D2R, 4, 'Z') @ p.matrix_world
    bpy.context.view_layer.update()
    return p


# ===================================================================== rock and water =====================================================================
PADS = []    # where the rock is smooth, for a screw


def rock_warp(p):
    """Rough at the front, the back and the ends; flat on top, underneath and where the viaduct begins."""
    e = max(soft((abs(p.y) - 1.12) / 0.38), soft((abs(p.x) - 4.2) / 0.4), 0.7 * soft((3.25 - abs(p.x)) / 0.3))
    a = e * min([1.0] + [soft((p - c).length / 0.45) for c in PADS])
    j = noise.noise(V(p.x * 1.7, p.y * 1.7, p.z * 1.2)) * 0.15 + noise.noise(p * 4.3 + V(3, 7, 1)) * 0.07 - 0.075
    q = p.copy()
    if abs(p.y) > 1.1:
        q.y += math.copysign(1, p.y) * j * a
    if abs(p.x) > 4.2:
        q.x += math.copysign(1, p.x) * j * a
    if p.z > DZ - 0.02:
        q.z -= 0.05 * a * (1 + noise.noise(p * 3))
    elif p.z > G1 + 0.05:
        q.z += noise.noise(p * 3 + V(9, 1, 4)) * 0.05 * a
    return q


def tufts(host, m, spots, h0=0.05, h1=0.12):
    g = Shape()
    for p in spots:
        for _ in range(3):
            h, an = RND.uniform(h0, h1), RND.uniform(0, 6.28)
            q = p + V(RND.uniform(-0.035, 0.035), RND.uniform(-0.035, 0.035), -0.015)
            w = V(-math.sin(an), math.cos(an), 0) * 0.013
            g.bm.faces.new([g.bm.verts.new(v) for v in (q - w, q + w, q + V(math.cos(an) * h * 0.45, math.sin(an) * h * 0.45, h))])
    decal(deco(host, m, g))


def land():
    # bedrock in three slabs, with veins
    xs = (-XE, -1.5, 1.5, XE)
    for i in range(3):
        x0, x1 = xs[i] + (0.003 if i else 0), xs[i + 1] - (0.003 if i < 2 else 0)
        b = part('bedrock', 'bedrock', bx(x0, x1, -YE, YE, G0, G1, 0.3), bev=0.035)
        st = Shape()
        for z0, z1, sd in ((0.47, 0.53, 0.0), (0.32, 0.36, 2.0)):
            runs = [(V(x0, -YE, 0), X, x1 - x0, -Y), (V(x0, YE, 0), X, x1 - x0, Y)]
            if i != 1:
                runs.append((V(xs[0] if i == 0 else xs[3], -YE, 0), Y, 2 * YE, X * (-1 if i == 0 else 1)))
            for o, e, ln, n in runs:
                vs = []
                N = round(ln / 0.15)
                for k in range(N + 1):
                    p = o + e * (0.03 + (ln - 0.06) * k / N) + n * 0.004
                    q = p.x * 1.3 + p.y + sd
                    w = 0.026 * math.sin(q * 1.9) + 0.01 * math.sin(q * 6)
                    vs.append((st.bm.verts.new(p + Z * (z0 + w)), st.bm.verts.new(p + Z * (z1 + w * 0.6 + 0.008 * math.sin(q * 8)))))
                for u, v in zip(vs, vs[1:]):
                    st.bm.faces.new((u[0], v[0], v[1], u[1]))
        decal(deco(b, 'bedrock_b', st))
        xm = (x0 + x1) / 2
        sc = ((-0.9, -0.7, 0), (0.9, 0.7, 0), (0.9, -0.7, 0.4))
        lump = Shape()
        for _ in range(8):
            r = RND.uniform(0.07, 0.18)
            p = V(RND.uniform(x0 + 0.3, x1 - 0.3), RND.uniform(-1.2, 1.2), G0 + 0.01)
            if all((p.xy - V(xm + dx, dy, 0).xy).length > 0.5 for dx, dy, _m in sc):
                lump.blob(p, (r, r * 0.8, r * 0.35), seg=8, rings=5)
        if lump.bm.faces:
            deco(b, 'bedrock_b', lump)
        for dx, dy, mc in sc:
            scr(b, V(xm + dx, dy, G0), -Z, not mc, mc)
        scr(b, V(xm - 0.5, -YE, 0.435), -Y)
        scr(b, V(xm + 0.5, YE, 0.435), Y, min_cx=0.2)
    # the stream
    f = Fine()

    def flow(bm, nx, ny, wave):
        P = [[V(-0.82 + 1.64 * i / nx, -YE + 2 * YE * j / ny, GW + ((0.012 * math.sin(i * 2.1 + j * 0.9) + 0.01 * math.sin(j * 1.7)) - 0.012 if wave else 0)) for j in range(ny + 1)] for i in range(nx + 1)]
        K.slab_into(bm, P, [[V(p.x, p.y, G1 + 0.008) for p in r] for r in P])
    flow(f.bm, 10, 22, True)
    flow(f.px.bm, 1, 1, False)
    w = part('stream', 'water', f)
    fo, pb = Shape(), Shape()
    for _ in range(30):
        x, y, l = RND.uniform(-0.65, 0.65), RND.uniform(-1.4, 1.3), RND.uniform(0.08, 0.26)
        sx = RND.uniform(0.01, 0.02)
        fo.bm.faces.new([fo.bm.verts.new(V(x + a * sx + 0.03 * math.sin((y + b * l) * 6), y + b * l, GW + 0.012)) for a, b in ((-0.3, 0), (0.3, 0), (1, 0.4), (0.3, 1), (-0.3, 1), (-1, 0.5))])
    for x, y, r in ((-0.55, 0.35, 0.13), (0.42, -0.5, 0.15), (0.6, 0.75, 0.12), (-0.3, -0.95, 0.09), (0.05, 0.95, 0.1), (0.15, -1.2, 0.07)):
        pb.blob(V(x, y, GW), (r, r * 0.8, r * 0.75), seg=9, rings=6)
        ring = [V(x + math.cos(t) * r * 1.35, y + math.sin(t) * r * 1.15, GW + 0.014) for t in (k * math.pi / 6 for k in range(12))]
        fo.bm.faces.new([fo.bm.verts.new(v) for v in ring])
    for _ in range(26):   # it leaves the slice as a little waterfall
        x, d, l = RND.uniform(-0.76, 0.76), RND.uniform(0.008, 0.02), RND.uniform(0.05, 0.16)
        z = GW - 0.01 - RND.uniform(0, 0.9) ** 2 * 0.1
        for y in (-YE - 0.004, YE + 0.004):
            fo.bm.faces.new([fo.bm.verts.new(V(x + a * d, y, z - b * l)) for a, b in ((-1, 0), (1, 0), (0.8, 0.8), (0, 1), (-0.8, 0.8))])
    lip = Shape()
    for y in (-YE, YE):
        lip.tube([V(-0.8 + 0.16 * k, y, GW - 0.012 + 0.008 * math.sin(k * 2.2)) for k in range(11)], [0.018 + 0.006 * math.sin(k * 1.7) for k in range(11)], seg=6)
    decal(deco(w, 'foam', fo))
    deco(w, 'foam', lip)
    deco(w, 'pebble', pb)
    scr(w, V(0.0, 0.5, GW), Z, True)
    scr(w, V(-0.1, -0.35, GW), Z, min_cx=0.2)
    # the banks
    for s in (-1, 1):
        x0, x1 = (-AX, -0.826) if s < 0 else (0.826, AX)
        f = Fine()
        f.px.box(V(x0, -YE, G1 + 0.008), V(x1, YE, GB), 0)
        f.look(lambda q: q.box(V(x0, -YE, G1 + 0.008), V(x1, YE, GB - 0.07), 0.02))
        b = part('bank', 'soil', f)
        g = Shape()
        nx, ny = 14, 18
        P = []
        for i in range(nx + 1):
            r = []
            for j in range(ny + 1):
                x, y = x0 + (x1 - x0) * i / nx, -YE + 2 * YE * j / ny
                e = min(abs(x) - 0.826, YE - abs(y))
                z = GB - 0.006 + 0.006 * math.sin(x * 5) * math.sin(y * 4) - 0.05 * max(0, 1 - e / 0.14) ** 2
                r.append(V(x, y, z))
            P.append(r)
        K.slab_into(g.bm, P, [[V(p.x, p.y, GB - 0.09 - 0.03 * abs(math.sin(p.x * 3.7 + p.y * 9))) for p in r] for r in P])
        deco(b, 'grass', g)
        spots = [V(RND.uniform(x0 + 0.1, x1 - 0.1), RND.choice((-1, 1)) * RND.uniform(0.68, 1.42), GB) for _ in range(26)]
        tufts(b, 'grass_b', spots)
        fl = [Shape(), Shape()]
        for p in spots[::2]:
            q = p + V(RND.uniform(-0.1, 0.1), RND.uniform(-0.05, 0.05), 0.04)
            if x0 + 0.06 < q.x < x1 - 0.06 and abs(q.y) < 1.45:
                RND.choice(fl).cyl(q, 0.026, 0.02, seg=6)
        deco(b, 'flower', fl[0])
        deco(b, 'flower_b', fl[1])
        rk = Shape()
        for _ in range(5):
            rk.blob(V(s * RND.uniform(0.84, 1.0), RND.uniform(-1.35, 1.35), GB - 0.03), (RND.uniform(0.07, 0.13), RND.uniform(0.07, 0.13), 0.07), seg=8, rings=5)
            rk.blob(V(RND.uniform(x0 + 0.2, x1 - 0.2), -YE - 0.002, RND.uniform(0.7, 0.86)), (RND.uniform(0.05, 0.09), 0.03, 0.035), seg=8, rings=5)
        deco(b, 'pebble', rk)
        ab = Shape()   # the footing of the outer arch, against the rock
        xa, xb = sorted((s * (AX - 0.05), s * (AX - 0.004)))
        sb(ab, xa, xb, -0.655, 0.655, GB - 0.02, PH - 0.09)
        deco(b, 'mortar', ab)
        masonry(b, lambda u, z: (V(s * (AX - 0.05), s * u, z), X * -s), lambda z: 0.655, GB, PH - 0.09, 0.3, 0.13)
        cp = Shape()
        sb(cp, min(s * (AX - 0.1), s * (AX - 0.004)), max(s * (AX - 0.1), s * (AX - 0.004)), -0.69, 0.69, PH - 0.09, PH - 0.004, 0.012)
        deco(b, 'trim', cp)
        scr(b, V(s * 1.45, -YE, 0.8), -Y, True)
        scr(b, V(s * 1.9, YE, 0.8), Y, min_cx=0.1)
        anchor(obj('bedrock' if s < 0 else 'bedrock3'), V(s * 2.2, -0.6, G1), Z)
    anchor(obj('bedrock2'), V(0, -0.6, G1), Z)
    # the hills at both ends
    g = 0.003
    lo, hi = G1 + 0.008, DZ
    zs = 1.62
    PADS.extend([V(x, s * YE, z) for x, s, z in ((-3.75, 1, zs), (3.4, -1, 1.2), (4.1, -1, 1.95), (3.75, 1, zs), (-3.75, -1, 2.13), (-4.33, -1, 1.15), (-3.03, -1, 1.15))] + [V(s * XE, y, z) for s, y, z in ((-1, 0.7, zs), (1, -0.7, zs), (1, 0.75, zs), (-1, -0.75, 1.15), (-1, -0.75, 2.13))])
    hills = [('hill', (-XE, -AX - g), (g, YE), (lo, hi), ((V(-3.75, 0, zs), Y, 0), (V(0, 0.7, zs), -X, 0.1))),
             ('cave_rock', (-XE, -4.09), (-YE, -g), (lo, 1.77), ((V(-4.33, 0, 1.15), -Y, 0), (V(0, -0.75, 1.15), -X, 0.2))),
             ('cave_rock', (-3.2, -AX - g), (-YE, -g), (lo, 1.77), ((V(-3.03, 0, 1.15), -Y, 0),)),
             ('cave_roof', (-XE, -AX - g), (-YE, -g), (1.778, hi), ((V(-3.75, 0, 2.13), -Y, 0), (V(0, -0.75, 2.13), -X, 0.2))),
             ('hill', (AX + g, XE), (-YE, -g), (lo, hi), ((V(3.4, 0, 1.2), -Y, 0), (V(4.1, 0, 1.95), -Y, 0.15), (V(0, -0.7, zs), X, 0.3))),
             ('hill', (AX + g, XE), (g, YE), (lo, hi), ((V(3.75, 0, zs), Y, 0), (V(0, 0.75, zs), X, 0.2)))]
    for nm, (a, b), (c, d), (e, h), ss in hills:
        r = part(nm, 'rock', K.crag(Fine(), V(a, c, e), V(b, d, h), rock_warp, 0.21, 0.45))
        for at, n, mc in ss:
            e_ = K.screw_on(r, at + n * 3, n, not mc)
            if mc:
                e_['minCx'] = mc
        if h < hi:
            continue
        # snow on the ledge outside the track, grass at its edge
        sn, spots = Shape(), []
        sg = 1 if d > 0.1 else -1
        N, M = 13, 4
        P = [[V(a + 0.07 + (b - a - 0.14) * i / N, sg * (0.86 + (0.44 + 0.09 * math.sin(i * 1.9 + a)) * j / M), 0) for j in range(M + 1)] for i in range(N + 1)]
        for q in P:
            for p in q:
                hh = K.hit(r, p + Z * 4, -Z)
                p.z = max(hh[0].z if hh else 0, hi - 0.06) + 0.035 + 0.02 * noise.noise(p * 3)
        for i, q in enumerate(P):
            for j, p in enumerate(q):
                if i in (0, N) or j in (0, M):
                    p.z -= 0.05
        if sg < 0:
            P.reverse()
        K.slab_into(sn.bm, P, [[p - Z * 0.07 for p in q] for q in P])
        deco(r, 'snow', sn)
        for _ in range(16):
            p = V(RND.uniform(a + 0.1, b - 0.1), sg * RND.uniform(1.36, 1.47), 4)
            hh = K.hit(r, p, -Z)
            if hh and hh[0].z > 2.3:
                spots.append(hh[0])
        tufts(r, 'grass_b', spots)
    bear()


def bear():
    """Asleep for the winter, on a bed of leaves."""
    c = V(-3.66, -0.98, G1 + 0.008)
    f = Fine()
    f.px.box(c + V(-0.34, -0.42, 0), c + V(0.34, 0.42, 0.5), 0)
    f.look(lambda q: K.blend(q, [(c + V(0.0, 0.06, 0.24), (0.31, 0.35, 0.24)), (c + V(-0.03, 0.2, 0.3), (0.24, 0.2, 0.2)), (c + V(0.05, -0.27, 0.17), (0.165, 0.155, 0.145)), (c + V(0.06, -0.4, 0.13), (0.085, 0.09, 0.07)),
                                 (c + V(-0.06, -0.21, 0.31), (0.055, 0.04, 0.055)), (c + V(0.17, -0.21, 0.31), (0.055, 0.04, 0.055)), (c + V(-0.19, -0.32, 0.07), (0.12, 0.14, 0.065)), (c + V(0.27, -0.28, 0.07), (0.1, 0.13, 0.065))], 0.05))
    b = part('bear', 'bear', f)
    deco(b, 'bear_b', Shape().blob(c + V(0.06, -0.43, 0.125), (0.066, 0.062, 0.05), seg=10, rings=7).blob(c + V(-0.06, -0.235, 0.32), (0.03, 0.02, 0.032), seg=8, rings=5).blob(c + V(0.17, -0.235, 0.32), (0.03, 0.02, 0.032), seg=8, rings=5))
    e = Shape().blob(c + V(0.06, -0.49, 0.15), (0.028, 0.018, 0.02), seg=8, rings=5)
    for s in (-1, 1):
        e.tube([c + V(0.055 + s * 0.07 + d, -0.415 + abs(d) * 0.2 - 0.004, 0.2 - 0.012 * math.cos(d * 50)) for d in (-0.026, 0, 0.026)], [0.006, 0.008, 0.006], seg=5)
    deco(b, 'black', e)
    lv = [Shape(), Shape()]
    for _ in range(60):
        a, r = RND.uniform(0, 6.28), RND.uniform(0.32, 0.46)
        p = c + V(math.cos(a) * r * 0.85, math.sin(a) * r * 1.2, RND.uniform(0.004, 0.04))
        if abs(p.x + 3.65) < 0.38 and p.y > -1.46:
            t = RND.uniform(0, 6.28)
            u, w = V(math.cos(t), math.sin(t), RND.uniform(-0.3, 0.3)) * 0.05, V(-math.sin(t), math.cos(t), 0.2) * 0.022
            q = RND.choice(lv)
            q.bm.faces.new([q.bm.verts.new(v) for v in (p - u, p + w, p + u, p - w)])
    decal(deco(b, 'tweed', lv[0]))
    decal(deco(b, 'straw', lv[1]))
    zz = Shape()
    for k, (x, z, h) in enumerate(((0.2, 0.44, 0.07), (0.27, 0.56, 0.1), (0.33, 0.71, 0.13))):
        K.letters(zz, 'z', Matrix.Translation(c + V(x, -0.42, z)) @ face(-1), h, 0.012, 0.004)
    decal(deco(b, 'snow', zz))
    scr(b, c + V(-0.03, 0.12, 0.5), Z, True)
    anchor(obj('bedrock'), V(c.x, c.y + 0.1, G1), Z)


# ===================================================================== the viaduct =====================================================================
def masonry(host, surf, half, z0, z1, w=0.3, h=0.15, skip=None):
    sh = [Shape(), Shape(), Shape()]
    K.slates(sh, surf, half, z0, z1, w, h, 0.016, 0.016, (0.6, 0.25, 0.15), RND, skip=skip)
    for m, q in zip(('stone', 'stone_b', 'trim'), sh):
        if q.bm.faces:
            deco(host, m, q)


def viaduct():
    yw = 0.64
    for s in (-1, 1):   # piers with a pointed cutwater at both ends
        x = s * PX
        f = Fine()
        out = [(-0.21, -0.62), (0, -0.8), (0.21, -0.62), (0.21, 0.62), (0, 0.8), (-0.21, 0.62)]
        f.px.box(V(x - 0.21, -0.72, GB + 0.006), V(x + 0.21, 0.72, PH - 0.004), 0)
        f.look(lambda q: q.prism([V(x + a, b, GB + 0.006) for a, b in out], Z * (PH - GB - 0.01)))
        f.look(lambda q: q.prism([V(x + a * 1.2, b * 1.06, GB + 0.006) for a, b in out], Z * 0.13, 0.015))
        p = part('pier', 'mortar', f)
        sh = [Shape(), Shape(), Shape()]
        for (ax, ay), (bx_, by) in zip(out, out[1:] + out[:1]):
            o, e = V(x + (ax + bx_) / 2, (ay + by) / 2, 0), V(bx_ - ax, by - ay, 0)
            n = e.normalized().cross(Z)
            K.slates(sh, lambda u, z: (o + e.normalized() * u + Z * z, n), lambda z: e.length / 2, GB + 0.14, PH - 0.1, 0.24, 0.13, 0.014, 0.016, (0.6, 0.25, 0.15), RND)
        for m, q in zip(('stone', 'stone_b', 'trim'), sh):
            deco(p, m, q)
        cp = Shape().prism([V(x + a * 1.22, b * 1.04, PH - 0.09) for a, b in out], Z * 0.086, 0.014)
        deco(p, 'trim', cp)
        for t, mc in ((-1, 0), (1, 0.1)):
            n = V(0.0, t, 0)
            scr(p, V(x, t * 0.79, 1.3), n, not mc, mc)
        anchor(obj('bank' if s < 0 else 'bank2'), V(x, 0, GB), Z)
    # three arches
    r = 0.775
    for i, (x0, x1, c) in enumerate(((-AX + 0.004, -PX - 0.004, -2.045), (-PX + 0.004, PX - 0.004, 0.0), (PX + 0.004, AX - 0.004, 2.045))):
        rx = r if i != 1 else 0.8
        arc = [(c + rx * math.cos(a * D2R), PH + r * math.sin(a * D2R)) for a in range(0, 181, 12)]

        def body(q, y, k=1):
            pts = [(x0, PH), *reversed(arc[::k]), (x1, PH), (x1, DZ), (x0, DZ)]
            q.prism([V(x, -y, z) for x, z in pts], Y * 2 * y)
        f = Fine()
        body(f.px, yw - 0.004, 3)
        f.look(lambda q: body(q, yw))
        a = part('arch', 'mortar', f)
        hw, xm = (x1 - x0) / 2, (x0 + x1) / 2

        def in_arch(u0, u1, z0, z1, s):
            R = r + 0.13
            for u in (u0, (u0 + u1) / 2, u1):
                for z in (z0, z1):
                    if ((xm - s * u - c) / (rx + 0.13)) ** 2 + ((z - PH) / R) ** 2 < 0.94:
                        return True
            return False
        for s in (-1, 1):
            n = Y * s
            masonry(a, lambda u, z: (V(xm - s * u, s * yw, z), n), lambda z: hw, PH, DZ, 0.26, 0.119, lambda a0, a1, z0, z1: in_arch(a0, a1, z0, z1, s))
            vs = Shape()
            m = 13
            for k in range(m):
                t0, t1 = (180 * k / m + 0.8) * D2R, (180 * (k + 1) / m - 0.8) * D2R
                o = 0.15 if k == m // 2 else 0.12
                P = [(c + (rx + d) * math.cos(t), PH + (r + d) * math.sin(t)) for t, d in ((t0, -0.004), (t1, -0.004), (t1, o), (t0, o))]
                vs.prism([V(x, s * (yw - 0.01), min(z, DZ - 0.004)) for x, z in P], n * (0.06 if k == m // 2 else 0.045))
            deco(a, 'trim', vs)
            for sx, mc in (((-1, 0),), ((-1, 0), (1, 0.15 if s < 0 else 0.35)), ((1, 0),))[i]:
                scr(a, V(xm + sx * (hw - 0.17), s * (yw + 0.012), 2.24), n, not mc, mc)
        anchor(a, V(c + (0.4 if i == 1 else 0), 0.3, DZ), Z)
        lin = Shape()   # the stones of the vault
        for k in range(8):
            t0, t1 = (180 * k / 8 + 1) * D2R, (180 * (k + 1) / 8 - 1) * D2R
            for j in range(4):
                y0, y1 = -yw + 0.01 + j * 0.315 + 0.008, -yw + 0.01 + (j + 1) * 0.315 - 0.008
                lin.bm.faces.new([lin.bm.verts.new(V(c + (rx - 0.012) * math.cos(t), y, PH + (r - 0.012) * math.sin(t))) for t, y in ((t0, y0), (t1, y0), (t1, y1), (t0, y1))])
        decal(deco(a, 'stone_b', lin))
    # the deck, with a parapet
    z0, z1 = DZ + 0.006, DZ + 0.14
    xs = [-XE + 0.02, -2.32, 0.0, 2.32, XE - 0.02]
    for i in range(4):
        a, b = xs[i] + 0.003, xs[i + 1] - 0.003
        f = Fine()
        f.px.box(V(a, -0.8, z0), V(b, 0.8, z1), 0).box(V(a + 0.002, -0.798, z1 - 0.01), V(b - 0.002, -0.66, z0 + 0.3), 0).box(V(a + 0.002, 0.66, z1 - 0.01), V(b - 0.002, 0.798, z0 + 0.3), 0)

        def slab(q):
            q.box(V(a, -0.76, z0), V(b, 0.76, z1), 0)
            for s in (-1, 1):
                q.box(V(a, min(s * 0.67, s * 0.79), z0), V(b, max(s * 0.67, s * 0.79), z0 + 0.24), 0)
        f.look(slab)
        d = part('deck', 'mortar', f)
        cp, cb = Shape(), Shape()
        for s in (-1, 1):
            n_ = 4
            for k in range(n_):
                sb(cp, a + (b - a) * k / n_ + 0.006, a + (b - a) * (k + 1) / n_ - 0.006, min(s * 0.64, s * 0.825), max(s * 0.64, s * 0.825), z0 + 0.235, z0 + 0.3, 0.012)
            for k in range(9):
                x = a + (b - a) * (k + 0.5) / 9
                if abs(x) < AX - 0.06:
                    sb(cb, x - 0.045, x + 0.045, min(s * 0.62, s * 0.8), max(s * 0.62, s * 0.8), z0 - 0.09, z0 + 0.02, 0.012)
            masonry(d, lambda u, z: (V((a + b) / 2 - s * u, s * 0.79, z), Y * s), lambda z: (b - a) / 2, z0 + 0.02, z0 + 0.235, 0.32, 0.108)
        deco(d, 'trim', cp)
        if cb.bm.faces:
            deco(d, 'trim', cb)
        xm = (a + b) / 2
        for x, s, mc in ((xm - 0.55, -1, 0), (xm + 0.6, -1, 0.3), (xm + 0.55, 1, 0.1), (xm - 0.6, 1, 0.4)):
            scr(d, V(x, s * 0.8, z0 + 0.15), Y * s, not mc, mc)
        anchor(d, V(xm + 0.2, 0, z1), Z)
        for h_ in ((('hill', -3.5, 0.3), ('cave_roof', -3.5, -0.3)) if i == 0 else (('hill2', 3.5, -0.3), ('hill3', 3.5, 0.3)) if i == 3 else ()):
            anchor(obj(h_[0]), V(h_[1], h_[2], DZ), Z)
    # the track
    ts = [-XE + 0.05, -1.95, 0.1, 2.5, XE - 0.05]
    zb = z1 + 0.006
    for i in range(4):
        a, b = ts[i] + 0.003, ts[i + 1] - 0.003
        f = Fine()
        f.px.box(V(a, -0.6, zb), V(b, 0.6, zb + 0.13), 0)

        def bed(q):
            n = round((b - a) / 0.16)
            pr = ((-0.63, 0), (-0.52, 0.105), (-0.25, 0.115), (0.25, 0.115), (0.52, 0.105), (0.63, 0))
            P = [[V(a + (b - a) * k / n, y + 0.012 * math.sin(k * 2.3 + y * 9), zb + z + (0.012 * noise.noise(V(k * 0.7, y * 6, 1)) if z else 0)) for y, z in pr] for k in range(n + 1)]
            K.slab_into(q.bm, P, [[V(p.x, p.y, zb) for p in r_] for r_ in P])
        f.look(bed)
        t = part('track', 'ballast', f)
        pbs = [Shape(), Shape()]
        for _ in range(int(150 * (b - a) / 2.3)):
            x, y = RND.uniform(a + 0.04, b - 0.04), RND.choice((-1, 1)) * RND.uniform(0.0, 0.62)
            r_ = RND.uniform(0.018, 0.032)
            RND.choice(pbs).blob(V(x, y, zb + (0.115 if abs(y) < 0.52 else 0.115 * (0.63 - abs(y)) / 0.11)), (r_, r_, r_ * 0.7), seg=5, rings=3)
        deco(t, 'ballast_b', pbs[0])
        deco(t, 'mortar', pbs[1])
        sl, rl, ch = Shape(), Shape(), Shape()
        n = round((b - a) / 0.3)
        for k in range(n):
            x = a + (b - a) * (k + 0.5) / n
            sb(sl, x - 0.055, x + 0.055, -0.58 + RND.uniform(-0.01, 0.01), 0.58, zb + 0.09, zb + 0.15, 0.01)
            for s in (-1, 1):
                sb(ch, x - 0.05, x + 0.05, s * 0.48 - 0.055, s * 0.48 + 0.055, zb + 0.148, zb + 0.163)
        for s in (-1, 1):
            y = s * 0.48
            rl.prism([V(a, y + u, w) for u, w in ((-0.04, zb + 0.155), (0.04, zb + 0.155), (0.012, zb + 0.172), (0.012, RT - 0.03), (0.026, RT - 0.024), (0.026, RT), (-0.026, RT), (-0.026, RT - 0.024), (-0.012, RT - 0.03), (-0.012, zb + 0.172))], X * (b - a))
        deco(t, 'sleeper', sl)
        deco(t, 'rail', rl)
        deco(t, 'black', ch)
        for x, mc in (((a + b) / 2 + (0.0 if i else -0.9), 0), ((a + b) / 2 + 0.75, 0.25)):
            scr(t, V(x, 0, zb + 0.13), Z, not mc, mc)


# ===================================================================== wheels =====================================================================
def wheel(name, x, z, s, r, y0, w, n=8, crank=None, rim=0.13):
    """A spoked wheel with a steel tyre, its outer face at y = s * (y0 + w). crank: how far below the axle its crank pin sits."""
    c = V(x, s * (y0 + w / 2), z)
    ax = Y * s
    f = Fine()
    f.px.cyl(c, r, w, axis=Y, seg=16)

    def look(q):
        K.hoop(q, [(r * (1 - rim) - 0.03, -w * 0.4), (r - 0.022, -w * 0.4), (r - 0.022, w * 0.4), (r * (1 - rim) - 0.03, w * 0.4)], c, ax, seg=28)
        K.spokes(q, c, Y, r * 0.88, n, 0.045 if r > 0.35 else 0.035, w * 0.5)
        K.turned(q, [(0.02, -w / 2), (r * 0.24, -w / 2), (r * 0.24, w * 0.42), (r * 0.18, w / 2), (0.02, w / 2)], c, ax, seg=16)
        if crank:
            q.box(c + V(-0.075, 0, -crank - 0.06) - Y * w * 0.3, c + V(0.075, 0, 0) + Y * w * 0.3, 0.012)
    f.look(look)
    p = part(name, 'wheel', f)
    t = Shape()
    K.hoop(t, [(r - 0.03, -w / 2), (r, -w / 2), (r, w / 2 - 0.012), (r - 0.012, w / 2), (r - 0.03, w / 2)], c, ax, seg=28)
    K.hoop(t, [(r - 0.02, -w / 2 - 0.03), (r + 0.035, -w / 2 - 0.03), (r + 0.03, -w / 2 + 0.005), (r - 0.02, -w / 2 + 0.005)], c, ax, seg=28)
    deco(p, 'steel', t)
    if crank:   # a counterweight between the spokes, opposite the crank
        cw = Shape()
        a0, a1 = 52 * D2R, 128 * D2R
        P = [c + V(math.cos(a0 + (a1 - a0) * k / 6), 0, math.sin(a0 + (a1 - a0) * k / 6)) * (r * 0.86) for k in range(7)]
        cw.prism([q - Y * w * 0.36 for q in P], Y * w * 0.72)
        deco(p, 'wheel', cw)
    scr(p, c + ax * w / 2, ax, True)
    return p


def plate_bolts(host, pts, n, m='steel', r=0.016):
    q = Shape()
    K.bolts(q, pts, n, r, 0.012)
    deco(host, m, q)


# ===================================================================== the engine =====================================================================
LX = 1.15, 2.25                          # the driving axles
BX = 3.02, 3.98                          # the leading axles
SX0, SX1 = 3.0, 3.86                     # the smokebox
CX0 = 1.21                               # the front of the cab, where the boiler begins


def ring(a, r, x=0.0, d=0.0):
    """A point on the boiler at a degrees (0 is the back side, 90 the top, 180 the front side), and its normal."""
    n = V(0, math.cos(a * D2R), math.sin(a * D2R))
    return V(x, 0, BC) + n * (r + d), n


def engine():
    zf0 = RT + 0.16
    # frames and what's in between
    f = solid((0.12, -0.31, zf0), (4.18, 0.31, FT), lambda q: [q.box(V(0.12, min(s * 0.31, s * 0.2), zf0 + 0.05), V(4.18, max(s * 0.31, s * 0.2), FT), 0.01) for s in (-1, 1)])
    f.look(lambda q: q.box(V(0.2, -0.22, zf0 + 0.14), V(4.1, 0.22, FT - 0.01), 0))
    fr_ = part('engine_frame', 'frame', f)
    ax = Shape()
    for x in LX + BX:
        ax.cyl(V(x, 0, AZ if x in LX else RT + 0.28), 0.05, 0.84, axis=Y, seg=10)
    deco(fr_, 'steel', ax)
    sp = Shape()
    for x in LX:   # leaf springs
        for s in (-1, 1):
            for k in range(4):
                sb(sp, x - 0.3 + 0.06 * k, x + 0.3 - 0.06 * k, s * 0.35 - 0.035, s * 0.35 + 0.035, FT - 0.02 - 0.03 * k, FT + 0.005 - 0.03 * k)
    deco(fr_, 'black', sp)
    anchor(fr_, V(0.85, 0, FT), Z)
    anchor(fr_, V(3.75, 0, FT), Z)
    # wheels, rods and cylinders
    for s in (-1, 1):
        for x in LX:
            wheel('driving_wheel', x, AZ, s, 0.5, 0.4, 0.14, 12, 0.24)
        for x in BX:
            wheel('leading_wheel', x, RT + 0.28, s, 0.28, 0.4, 0.13, 8)
        zc = RT + 0.44
        y0 = 0.56
        c = V(3.5, s * (y0 + 0.17), zc)
        f = Fine()
        f.px.box(V(3.28, min(s * y0, s * (y0 + 0.36)), zc - 0.19), V(3.72, max(s * y0, s * (y0 + 0.36)), zc + 0.2), 0)
        f.look(lambda q: q.cyl(c, 0.18, 0.42, axis=X, seg=20, bev=0.012).box(V(3.31, min(s * (y0 - 0.02), s * (y0 + 0.3)), zc + 0.1), V(3.69, max(s * (y0 - 0.02), s * (y0 + 0.3)), zc + 0.22), 0.015))
        cy = part('cylinder', 'livery', f)
        st = Shape()
        for x in (3.29, 3.71):
            st.cyl(V(x, c.y, zc), 0.155, 0.03, axis=X, seg=16, bev=0.006).cyl(V(x, c.y, zc), 0.05, 0.07, axis=X, seg=10)
        st.cyl(V(3.05, c.y, zc), 0.022, 0.46, axis=X, seg=8)
        for d in (-0.075, 0.075):
            sb(st, 2.8, 3.28, c.y - 0.022, c.y + 0.022, zc + d - 0.014, zc + d + 0.014)
        deco(cy, 'steel', st)
        ln = Shape()
        for x in (3.36, 3.64):
            K.hoop(ln, [(0.176, -0.01), (0.187, -0.01), (0.187, 0.01), (0.176, 0.01)], V(x, c.y, zc), X, seg=20)
        deco(cy, 'lining', ln)
        dr = Shape()
        for x in (3.34, 3.66):
            dr.tube([V(x, c.y, zc - 0.16), V(x, c.y, zc - 0.24), V(x + 0.05, c.y + s * 0.03, zc - 0.27)], [0.012] * 3, seg=6)
        deco(cy, 'copper', dr)
        scr(cy, V(3.5, s * (y0 + 0.36 - 0.012), zc), Y * s, True)
        # coupling rod and connecting rod, on the crank pins
        zp = AZ - 0.24
        ya, yb = 0.555, 0.635
        f = Fine()
        f.px.box(V(LX[0] - 0.12, min(s * ya, s * yb), zp - 0.05), V(LX[1] + 0.12, max(s * ya, s * yb), zp + 0.05), 0)

        def rod(q):
            q.box(V(LX[0], min(s * (ya + 0.01), s * (yb - 0.015)), zp - 0.036), V(LX[1], max(s * (ya + 0.01), s * (yb - 0.015)), zp + 0.036), 0.008)
            for x in LX:
                q.cyl(V(x, s * (ya + yb) / 2, zp), 0.085, yb - ya, axis=Y, seg=16, bev=0.008)
        f.look(rod)
        rd = part('coupling_rod', 'steel', f)
        rl = Shape()
        for d in (-1, 1):
            sb(rl, LX[0] + 0.12, LX[1] - 0.12, s * (yb - 0.012) - 0.003, s * (yb - 0.012) + 0.003, zp - 0.012, zp + 0.012)
        decal(deco(rd, 'frame', rl))
        scr(rd, V((LX[0] + LX[1]) / 2, s * yb, zp), Y * s, True)
        p0, p1 = V(LX[1], s * 0.69, zp), V(2.86, s * 0.69, zc)
        e = (p1 - p0).normalized()
        fr = frame(p0, e, Y * s, e.cross(Y * s))
        L = (p1 - p0).length
        f = Fine()
        f.px.box(V(-0.1, -0.045, -0.05), V(L + 0.06, 0.045, 0.05), 0, fr)
        f.look(lambda q: q.box(V(0, -0.03, -0.034), V(L, 0.03, 0.034), 0.008, fr).cyl(p0, 0.09, 0.09, axis=Y, seg=16, bev=0.008).cyl(p1, 0.065, 0.09, axis=Y, seg=14, bev=0.008))
        cr = part('connecting_rod', 'steel', f)
        xh = Shape()
        sb(xh, 2.8, 2.98, min(s * 0.68, s * 0.78), max(s * 0.68, s * 0.78), zc - 0.06, zc + 0.06, 0.012)
        deco(cr, 'brass', xh)
        scr(cr, p0.lerp(p1, 0.42) + Y * s * 0.045, Y * s, True)
    # the buffer beam
    f = solid((4.19, -0.8, zf0 + 0.02), (4.33, 0.8, FT), lambda q: q.box(V(4.19, -0.8, zf0 + 0.02), V(4.33, 0.8, FT), 0.014))
    b = part('buffer_beam', 'frame', f)
    bk, st = Shape(), Shape()
    for s in (-1, 1):
        o = V(4.33, s * 0.55, zf0 + 0.24)
        bk.cyl(o + X * 0.05, 0.085, 0.1, axis=X, seg=14, bev=0.01)
        st.cyl(o + X * 0.14, 0.045, 0.12, axis=X, seg=10)
        K.turned(st, [(0.01, 0.2), (0.15, 0.2), (0.15, 0.225), (0.1, 0.24), (0.01, 0.245)], o, X, seg=20)
    bk.tube([V(4.33, 0, zf0 + 0.12), V(4.41, 0, zf0 + 0.12), V(4.45, 0, zf0 + 0.06), V(4.4, 0, zf0 + 0.0)], [0.03, 0.03, 0.028, 0.02], seg=8)
    for k in range(3):
        K.torus(bk, V(4.4, 0, zf0 - 0.02 - 0.055 * k), 0.035, 0.012, axis=X if k % 2 else Y, seg=10, ring=5)
    deco(b, 'black', bk)
    deco(b, 'steel', st)
    ln = Shape()
    for z in (zf0 + 0.05, FT - 0.03):
        sb(ln, 4.328, 4.335, -0.77, 0.77, z - 0.008, z + 0.008)
    decal(deco(b, 'lining', ln))
    for y, mc in ((-0.24, 0), (0.24, 0.1)):
        scr(b, V(4.33, y, zf0 + 0.28), X, not mc, mc)
    # running boards with splashers over the wheels, and the platform in front
    for s in (-1, 1):
        x0, x1 = CX0 + 0.006, 3.3
        z0, z1 = FZ - 0.08, FZ
        lo, hi = min(s * 0.32, s * 0.86), max(s * 0.32, s * 0.86)
        f = solid((x0, lo, z0), (x1, hi, z1), lambda q: q.box(V(x0, lo, z0), V(x1, hi, z1), 0.01))
        p = part('running_board', 'black', f)
        sp, ln = Shape(), Shape()
        for x in LX:
            pts = [V(x + 0.56 * math.cos(a * D2R), 0, AZ + 0.56 * math.sin(a * D2R)) for a in range(18, 163, 12)]
            pts = [q for q in pts if q.z > z1 - 0.02 and q.x > x0]
            if x == LX[0]:
                pts = pts + [V(x0, 0, pts[-1].z), V(x0, 0, z1 - 0.01)]
            else:
                pts = pts + [V(pts[-1].x, 0, z1 - 0.01)]
            pts = [V(pts[0].x, 0, z1 - 0.01)] + pts
            sp.prism([q + Y * s * 0.34 for q in pts], Y * s * 0.28)
            for q, q1 in zip(pts[1:], pts[2:-1]):
                bar(ln, q + Y * s * 0.622, q1 + Y * s * 0.622, 0.022, 0.02, side=Y)
        deco(p, 'livery', sp)
        decal(deco(p, 'lining', ln))
        ed = Shape()
        sb(ed, x0, x1, min(s * 0.85, s * 0.87), max(s * 0.85, s * 0.87), z0 - 0.02, z0 + 0.05, 0.004)
        deco(p, 'frame', ed)
        scr(p, V(3.02, s * 0.66, z1), Z, True)
        nb, nf = Shape(), Shape()   # the nameplate, straight across the splasher
        lo, hi = min(s * 0.62, s * 0.64), max(s * 0.62, s * 0.64)
        sb(nf, LX[1] - 0.45, LX[1] + 0.45, lo, hi, FZ + 0.03, FZ + 0.21, 0.004)
        sb(nb, LX[1] - 0.435, LX[1] + 0.435, lo - 0.003, hi + 0.003, FZ + 0.045, FZ + 0.195)
        deco(p, 'brass', nf)
        deco(p, 'plate', nb)
        text(p, 'sign', 'EDELWEISS', (LX[1], s * 0.643, FZ + 0.12), s, 0.095, 0.01, 0.006, 1.08)
    z0, z1 = FZ - 0.14, FZ
    f = solid((3.306, -0.86, z0), (4.36, 0.86, z1), lambda q: q.box(V(3.306, -0.86, z0), V(4.36, 0.86, z1), 0.01))
    p = part('front_platform', 'black', f)
    ed = Shape()
    for s in (-1, 1):
        sb(ed, 3.306, 4.36, min(s * 0.85, s * 0.87), max(s * 0.85, s * 0.87), z0 - 0.02, z0 + 0.05, 0.004)
    sb(ed, 4.35, 4.37, -0.87, 0.87, z0 - 0.02, z0 + 0.05, 0.004)
    deco(p, 'frame', ed)
    lp, ll, lb = Shape(), Shape(), Shape()
    for s in (-1, 1):   # lamps
        o = V(4.2, s * 0.66, z1)
        lp.box(o + V(-0.09, -0.09, 0.0), o + V(0.07, 0.09, 0.2), 0.012).cyl(o + V(-0.01, 0, 0.235), 0.05, 0.08, seg=12)
        K.hoop(lb, [(0.06, 0), (0.085, 0), (0.085, 0.03), (0.06, 0.03)], o + V(0.066, 0, 0.1), X, seg=18)
        ll.cyl(o + V(0.075, 0, 0.1), 0.066, 0.02, axis=X, seg=16)
    deco(p, 'black', lp)
    deco(p, 'brass', lb)
    deco(p, 'lamp', ll)
    scr(p, V(4.17, 0.18, z1), Z, True)
    scr(p, V(3.95, -0.5, z1), Z, min_cx=0.25)
    # the smokebox and its door
    f = Fine()
    f.px.cyl(V((SX0 + SX1) / 2, 0, BC), BR, SX1 - SX0, axis=X, seg=18)
    f.look(lambda q: K.turned(q, [(0.02, 0), (BR, 0), (BR, 0.78), (BR + 0.02, 0.79), (BR + 0.02, 0.85), (BR - 0.01, 0.86), (0.02, 0.86)], V(SX0, 0, BC), X, seg=36))
    f.look(lambda q: q.prism([V(3.1, y, z) for y, z in ((-0.44, FZ + 0.004), (0.44, FZ + 0.004), (0.36, FZ + 0.12), (0.4, FZ + 0.3), (-0.4, FZ + 0.3), (-0.36, FZ + 0.12))], X * 0.6, 0.012))
    sm = part('smokebox', 'smoke', f)
    pts = [ring(a, BR, x)[0] for x in (3.06, 3.72) for a in range(-40, 230, 15)]
    q = Shape()
    for p_ in pts:
        q.cyl(p_ + (p_ - V(p_.x, 0, BC)).normalized() * 0.004, 0.014, 0.014, axis=(p_ - V(p_.x, 0, BC)), seg=6)
    deco(sm, 'smoke', q)
    for a, mc in ((155, 0), (25, 0.15)):
        o, n = ring(a, BR, 3.35)
        scr(sm, o, n, not mc, mc)
    anchor(sm, V(SX1, 0, BC), X)
    f = Fine()
    f.px.cyl(V(SX1 + 0.076, 0, BC), 0.42, 0.14, axis=X, seg=16)
    f.look(lambda q: K.turned(q, [(0.02, 0.0), (0.44, 0.0), (0.44, 0.03), (0.41, 0.06), (0.3, 0.1), (0.15, 0.13), (0.02, 0.14)], V(SX1 + 0.006, 0, BC), X, seg=32))
    d = part('smokebox_door', 'smoke', f)
    h = Shape()
    for z in (-0.16, 0.16):
        bar(h, V(SX1 + 0.09, -0.4, BC + z), V(SX1 + 0.115, 0.05, BC + z), 0.03, 0.05, side=Z)
    h.cyl(V(SX1 + 0.07, -0.43, BC), 0.018, 0.44, seg=8)
    deco(d, 'steel', h)
    nb = Shape()
    nb.cyl(V(SX1 + 0.105, 0, BC + 0.31), 0.075, 0.02, axis=X, seg=20)
    deco(d, 'frame', nb)
    decal(deco(d, 'brass', K.letters(Shape(), '27', Matrix.Translation(V(SX1 + 0.115, 0, BC + 0.31)) @ frame(V(0, 0, 0), Y, Z, X), 0.08, 0.012, 0.004)))
    scr(d, V(SX1 + 0.146, 0, BC), X, True)
    # chimney and its plume
    c = V(3.45, 0, BC + BR - 0.03)
    f = Fine()
    f.px.cyl(c + Z * 0.36, 0.2, 0.62, seg=14)
    f.look(lambda q: q.lathe([(0.27, 0.0), (0.2, 0.07), (0.155, 0.16), (0.16, 0.4), (0.18, 0.5), (0.235, 0.53), (0.24, 0.6), (0.21, 0.64), (0.15, 0.645), (0.14, 0.58)], c, seg=28))
    ch = part('chimney', 'black', f)
    cp = Shape()
    K.hoop(cp, [(0.19, 0.51), (0.242, 0.53), (0.25, 0.57), (0.242, 0.61), (0.2, 0.62)], c, seg=28)
    deco(ch, 'copper', cp)
    scr(ch, c + V(0.2 - 0.03, 0, 0.3), X, True)
    anchor(ch, c + Z * 0.67, Z)
    o = c + Z * 0.68
    f = Fine()
    f.px.lathe([(0.2, 0.0), (0.3, 0.15), (0.3, 0.42), (0.18, 0.62)], o, seg=12)
    balls = [(o + V(0, 0, 0.13), 0.17), (o + V(-0.07, 0.03, 0.31), 0.22), (o + V(-0.05, -0.12, 0.4), 0.18), (o + V(-0.27, 0.05, 0.44), 0.24), (o + V(-0.33, -0.1, 0.56), 0.2), (o + V(0.05, 0.08, 0.48), 0.17), (o + V(-0.12, 0.0, 0.56), 0.2)]
    f.look(lambda q: K.blend(q, balls, 0.075))
    pf = part('steam_cloud', 'steam', f)
    tr = Fine()
    tr.look(lambda q: K.blend(q, [(o + V(-0.66, 0.02, 0.66), 0.17), (o + V(-0.8, -0.04, 0.72), 0.14), (o + V(-0.72, 0.1, 0.74), 0.12), (o + V(-1.14, 0.0, 0.8), 0.1), (o + V(-1.24, 0.03, 0.83), 0.075)], 0.075))
    deco(pf, 'steam', tr)
    scr(pf, o + V(-0.03, 0, 0.7), Z, True)
    boiler()
    cab()


def boiler():
    x0, x1 = CX0 + 0.006, SX0 - 0.006
    xm = (x0 + x1) / 2
    ri = 0.41
    f = Fine()
    f.px.cyl(V(xm, 0, BC), ri - 0.005, x1 - x0, axis=X, seg=16)

    def tubes(q):
        for x in (x0 + 0.03, xm, x1 - 0.03):
            q.cyl(V(x, 0, BC), ri - 0.006, 0.05, axis=X, seg=24)
        for r_, n in ((0.0, 1), (0.13, 6), (0.25, 11), (0.35, 16)):
            for k in range(n):
                a = 360 * k / n + r_ * 100
                q.cyl(ring(a, r_, xm)[0], 0.034, x1 - x0 - 0.02, axis=X, seg=8)
    f.look(tubes)
    t = part('fire_tubes', 'copper', f)
    for x, s, mc in ((1.65, -1, 0), (2.55, 1, 0), (2.55, -1, 0.35)):
        anchor(t, V(x, s * (ri - 0.005), BC), Y * s, mc)
    for i in range(2):
        a, b = (x0, xm - 0.003) if i == 0 else (xm + 0.003, x1)
        for s in (-1, 1):
            c = 0 if s > 0 else 180
            f = Fine()
            K.shell(f, lambda q, x: ring(q, BR, x)[0], lambda q, x: ring(q, ri, x)[0], (c - 89.6, c + 89.6), (a, b), (16, 4), (8, 1))
            p = part('boiler_cladding', 'livery', f)
            bd = Shape()
            for x in ((a + 0.05, b - 0.03) if i == 0 else (a + 0.03, b - 0.05)):
                K.slab_into(bd.bm, [[ring(c - 89.6 + 179.2 * k / 16, BR + 0.014, x + d)[0] for d in (-0.028, 0.028)] for k in range(17)], [[ring(c - 89.6 + 179.2 * k / 16, BR - 0.01, x + d)[0] for d in (-0.028, 0.028)] for k in range(17)])
            deco(p, 'brass', bd)
            hr = Shape()
            q0, n0 = ring(c + s * 42, BR + 0.06, 0)
            hr.cyl(V((a + b) / 2, q0.y, q0.z), 0.014, b - a, axis=X, seg=8)
            for x in (a + 0.22, b - 0.22):
                q1 = V(x, q0.y, q0.z)
                bar(hr, q1 - n0 * 0.07, q1, 0.02)
                hr.blob(q1, (0.022, 0.022, 0.022), seg=8, rings=5)
            deco(p, 'steel', hr)
            for x, q, mc in (((a + b) / 2 - 0.21, 20, 0), ((a + b) / 2 + 0.21, -7, 0.2 if s < 0 else 0.35)):
                o, n = ring(q if s > 0 else 180 - q, BR, x)
                scr(p, o, n, not mc, mc)
    # domes over the seam
    for x, r, h, m, nm in ((1.75, 0.23, 0.42, 'brass', 'steam_dome'), (2.55, 0.2, 0.32, 'livery', 'sand_dome')):
        c = V(x, 0, BC + BR - 0.03)
        f = Fine()
        f.px.cyl(c + Z * ((h + 0.03) / 2 + 0.03), r, h - 0.03, seg=14)
        f.look(lambda q: q.lathe([(r * 1.45, 0.0), (r * 1.18, 0.045), (r, 0.11), (r * 0.98, h * 0.62), (r * 0.82, h * 0.85), (r * 0.45, h * 0.98), (0.02, h)], c, seg=28))
        d = part(nm, m, f)
        if m == 'livery':
            K.hoop(q := Shape(), [(r * 0.97, 0.12), (r * 1.06, 0.12), (r * 1.06, 0.15), (r * 0.97, 0.15)], c, seg=28)
            deco(d, 'brass', q)
            pp = Shape()
            for s in (-1, 1):
                pp.tube([c + V(0, s * 0.17, 0.09)] + [ring(90 - s * a, BR + 0.022, x)[0] for a in (30, 45, 60, 75, 90, 108)] + [V(x + 0.02, s * 0.5, FZ - 0.02)], [0.015] * 8, seg=6)
            deco(d, 'copper', pp)
        scr(d, c + Z * h, Z, True)


def cab():
    x0, x1 = 0.1, CX0
    zf = FZ
    f = solid((x0, -0.82, zf - 0.14), (x1, 0.82, zf), lambda q: q.box(V(x0, -0.82, zf - 0.14), V(x1, 0.82, zf - 0.004), 0.01))
    p = part('cab_floor', 'floor', f)
    j = Shape()
    for k in range(1, 9):
        sb(j, x0 + 0.02, x1 - 0.02, -0.82 + 0.182 * k - 0.005, -0.82 + 0.182 * k + 0.005, zf - 0.005, zf + 0.001)
    decal(deco(p, 'wood_b', j))
    ed = Shape()
    for s in (-1, 1):
        sb(ed, x0, x1, min(s * 0.815, s * 0.845), max(s * 0.815, s * 0.845), zf - 0.15, zf - 0.005, 0.004)
    sb(ed, x0 - 0.012, x0 + 0.01, -0.84, 0.84, zf - 0.15, zf - 0.005, 0.004)
    deco(p, 'frame', ed)
    st = Shape()
    for s in (-1, 1):   # steps up from the track
        for z in (0.16, 0.36):
            sb(st, 0.2, 0.52, min(s * 0.72, s * 0.9), max(s * 0.72, s * 0.9), RT + z, RT + z + 0.03, 0.006)
        for x in (0.2, 0.5):
            sb(st, x, x + 0.02, s * 0.74 - 0.03, s * 0.74 + 0.03, RT + 0.16, zf - 0.12)
    deco(p, 'black', st)
    # the firebox: its door stands open
    bx0, bx1 = 0.66, 1.09
    zt = zf + 0.95
    f = Fine()
    f.px.box(V(bx0, -0.38, zf + 0.006), V(bx1, 0.38, zt), 0)

    def box(q):
        n = 12
        out = [(-0.36, zf + 0.006), (0.36, zf + 0.006), (0.38, zt - 0.36)] + [(0.38 * math.cos(math.pi * k / n), zt - 0.36 + 0.36 * math.sin(math.pi * k / n)) for k in range(1, n)] + [(-0.38, zt - 0.36)]
        q.prism([V(bx0 + 0.03, y, z) for y, z in out], X * (bx1 - bx0 - 0.03), 0.012)
    f.look(box)
    b = part('firebox', 'smoke', f)
    r = Shape()
    K.hoop(r, [(0.13, 0), (0.165, 0), (0.165, 0.035), (0.13, 0.035)], V(bx0 + 0.035, 0, zf + 0.34), -X, seg=20)
    deco(b, 'steel', r)
    fi = Shape().cyl(V(bx0 + 0.026, 0, zf + 0.34), 0.13, 0.012, axis=X, seg=20)
    for y, h in ((-0.07, 0.1), (0.0, 0.16), (0.06, 0.11)):
        fi.cyl(V(bx0 + 0.0, y, zf + 0.24 + h / 2), 0.035, h, r2=0.003, seg=6)
    deco(b, 'fire', fi)
    dr = Shape()
    fr = frame(V(bx0 + 0.02, 0.16, zf + 0.34), V(-0.8, 0.6, 0).normalized(), V(0.6, 0.8, 0).normalized(), Z)
    sb(dr, 0, 0.26, -0.015, 0.015, -0.14, 0.14, 0.01, fr)
    deco(b, 'black', dr)
    ga, gf, pi = Shape(), Shape(), Shape()
    for y, z, r_ in ((-0.12, 0.74, 0.065), (0.12, 0.74, 0.065), (0.0, 0.62, 0.05), (-0.25, 0.56, 0.045), (0.25, 0.56, 0.045)):
        c = V(bx0 + 0.02, y, zf + z)
        ga.cyl(c, r_, 0.04, axis=X, seg=16)
        gf.cyl(c - X * 0.021, r_ * 0.78, 0.006, axis=X, seg=16)
        pi.tube([c, c + V(0.005, 0, 0.1)], [0.009, 0.009], seg=5)
    for s in (-1, 1):
        pi.tube([V(bx0 + 0.01, s * 0.3, zf + 0.06), V(bx0, s * 0.31, zf + 0.35), V(bx0, s * 0.26, zf + 0.62)], [0.014] * 3, seg=6)
    pi.tube([V(bx0 + 0.02, -0.02, zf + 0.5), V(bx0 - 0.07, -0.02, zf + 0.52), V(bx0 - 0.1, -0.2, zf + 0.55)], [0.014] * 3, seg=6)
    deco(b, 'brass', ga)
    decal(deco(b, 'linen', gf))
    deco(b, 'copper', pi)
    scr(b, V(bx0 + 0.215, 0, zt), Z, True)
    anchor(p, V(bx0 + 0.21, 0, zf), Z)
    # walls: front with two round windows, sides with a big opening
    zw = zf + 1.12
    f = Fine()
    f.px.box(V(x1 - 0.104, -0.7, zf + 0.006), V(x1 - 0.002, 0.7, zw), 0)
    f.look(lambda q: q.box(V(x1 - 0.1, -0.7, zf + 0.006), V(x1 - 0.004, 0.7, zw), 0.008))
    w = part('cab_front', 'livery', f)
    rg, gl = Shape(), Shape()
    for s in (-1, 1):
        for x, n in ((x1 - 0.004, X), (x1 - 0.1, -X)):
            c = V(x, s * 0.52, zf + 0.9)
            K.hoop(rg, [(0.095, 0), (0.125, 0), (0.12, 0.02), (0.095, 0.02)], c, n, seg=20)
            gl.cyl(c + n * 0.003, 0.097, 0.008, axis=X, seg=18)
    deco(w, 'brass', rg)
    deco(w, 'glass', gl)
    scr(w, V(x1 - 0.053, -0.4, zw), Z, True)
    for s in (-1, 1):
        lo, hi = (0.71, 0.82)
        ya, yb = min(s * lo, s * hi), max(s * lo, s * hi)
        f = Fine()
        f.px.box(V(x0 + 0.02, ya, zf + 0.006), V(x1 - 0.004, yb, zw + 0.03), 0)

        def side(q):
            q.box(V(x0 + 0.02, ya, zf + 0.006), V(x1 - 0.004, yb, zf + 0.62), 0.01)
            q.box(V(x1 - 0.3, ya, zf + 0.6), V(x1 - 0.004, yb, zw + 0.03), 0.01)
            q.box(V(x0 + 0.02, ya, zf + 0.6), V(x0 + 0.09, yb, zw + 0.03), 0.01)
            q.box(V(x0 + 0.02, ya, zw - 0.07), V(x1 - 0.004, yb, zw + 0.03), 0.01)
        f.look(side)
        c = part('cab_side', 'livery', f)
        ln, br = Shape(), Shape()
        yo = s * (hi + 0.002)
        a, b_ = x0 + 0.1, x1 - 0.08
        for p0, p1 in (((a, 0.07), (b_, 0.07)), ((b_, 0.07), (b_, 0.55)), ((b_, 0.55), (a, 0.55)), ((a, 0.55), (a, 0.07))):
            bar(ln, V(p0[0], yo, zf + p0[1]), V(p1[0], yo, zf + p1[1]), 0.016, 0.008, side=Y)
        decal(deco(c, 'lining', ln))
        sb(br, x0 + 0.06, x1 - 0.28, min(s * 0.69, s * 0.85), max(s * 0.69, s * 0.85), zf + 0.61, zf + 0.65, 0.012)
        br.cyl(V(x0 + 0.0, s * 0.8, zf + 0.45), 0.013, 0.8, seg=8)
        for z in (0.08, 0.82):
            bar(br, V(x0, s * 0.8, zf + z), V(x0 + 0.05, s * 0.79, zf + z), 0.02)
        deco(c, 'brass', br)
        # a round number plate on each side of the screw
        text(c, 'brass', '2', (x0 + 0.33 + (0 if s < 0 else 0.44), yo, zf + 0.31), s, 0.2, 0.014, 0.008)
        text(c, 'brass', '7', (x0 + 0.77 - (0 if s < 0 else 0.44), yo, zf + 0.31), s, 0.2, 0.014, 0.008)
        scr(c, V(x0 + 0.55, s * hi, zf + 0.31), Y * s, True)
        scr(c, V(x1 - 0.16, s * hi, zf + 0.82), Y * s, min_cx=0.2)
    # the roof, a shallow arch
    rx0, rx1 = -0.02, x1 + 0.16
    R, hw = 1.75, 0.96
    am = math.asin(hw / R)
    zc = zw + 0.036 - R * math.cos(math.asin(0.82 / R))

    def arc(a, d):
        return V(0, math.sin(a) * (R + d), zc + math.cos(a) * (R + d))
    f = Fine()
    K.shell(f, lambda x, a: arc(a, 0.075) + X * x, lambda x, a: arc(a, 0) + X * x, (rx0, rx1), (-am, am), (4, 12), (1, 6))
    r = part('cab_roof', 'smoke', f)
    rb = Shape()
    for x in (rx0 + 0.02, rx1 - 0.02):
        K.slab_into(rb.bm, [[arc(-am + 2 * am * k / 12, 0.09) + X * (x + d) for d in (-0.018, 0.018)] for k in range(13)], [[arc(-am + 2 * am * k / 12, 0.05) + X * (x + d) for d in (-0.018, 0.018)] for k in range(13)])
    sb(rb, 0.42, 0.84, -0.2, 0.2, zc + R + 0.05, zc + R + 0.14, 0.02)
    deco(r, 'black', rb)
    wh = Shape()   # the whistle
    o = arc(0.0, 0.07) + X * 1.18
    wh.cyl(o + Z * 0.05, 0.014, 0.12, seg=8).lathe([(0.02, 0.09), (0.036, 0.1), (0.036, 0.13), (0.03, 0.14), (0.03, 0.22), (0.015, 0.25)], o, seg=12)
    wh.cyl(o + V(0, 0.09, 0.05), 0.012, 0.1, seg=8).lathe([(0.018, 0.08), (0.03, 0.09), (0.03, 0.17), (0.012, 0.2)], o + Y * 0.09, seg=12)
    deco(r, 'brass', wh)
    for a, x, mc in ((-0.27, 0.62, 0), (0.27, 0.62, 0.1)):
        n = V(0, math.sin(a), math.cos(a))
        scr(r, arc(a, 0.075) + X * x, n, not mc, mc)

    def cap(m):
        def h(p_, k):
            deco(p_, m, Shape().cyl(V(0, 0, 0.7) * k, 0.09 * k, 0.07 * k, seg=16, bev=0.012).blob(V(0, -0.07, 0.675) * k, (0.07 * k, 0.05 * k, 0.012), seg=10, rings=5))
            deco(p_, 'beard', Shape().blob(V(0, -0.07, 0.575) * k, (0.06 * k, 0.04 * k, 0.045 * k), seg=10, rings=6)) if m == 'black' else deco(p_, 'hair', Shape().blob(V(0, 0.035, 0.62) * k, (0.08 * k, 0.06 * k, 0.08 * k), seg=10, rings=7))
        return h
    person('driver', 'overall', V(0.38, 0.37, zf + 0.006), 0.8, cap('black'), turn=70, arms=((-0.17, -0.08, 0.42), (0.16, -0.12, 0.5)))
    person('fireman', 'shirt', V(0.38, -0.37, zf + 0.006), 0.78, cap('overall'), turn=130, legs='overall')
    for y in (-0.37, 0.37):
        anchor(p, V(0.38, y, zf), Z)


# ===================================================================== the tender =====================================================================
def tender():
    x0, x1 = -1.42, 0.0
    zf = FZ
    f = solid((x0 + 0.05, -0.3, RT + 0.18), (x1 - 0.05, 0.3, FT), lambda q: q.box(V(x0 + 0.05, -0.3, RT + 0.24), V(x1 - 0.05, 0.3, FT), 0.012))
    fr_ = part('tender_frame', 'frame', f)
    ax, sp = Shape(), Shape()
    for x in (-1.1, -0.34):
        ax.cyl(V(x, 0, RT + 0.31), 0.045, 0.86, axis=Y, seg=10)
        for s in (-1, 1):
            for k in range(4):
                sb(sp, x - 0.24 + 0.05 * k, x + 0.24 - 0.05 * k, s * 0.35 - 0.035, s * 0.35 + 0.035, FT - 0.02 - 0.028 * k, FT + 0.004 - 0.028 * k)
    ax.cyl(V(x1 + 0.02, 0, RT + 0.36), 0.04, 0.2, axis=X, seg=8)
    deco(fr_, 'steel', ax)
    deco(fr_, 'black', sp)
    anchor(fr_, V((x0 + x1) / 2, 0, FT), Z)
    for s in (-1, 1):
        for x in (-1.1, -0.34):
            wheel('tender_wheel', x, RT + 0.31, s, 0.31, 0.4, 0.13, 8)
    f = solid((x0, -0.84, zf - 0.14), (x1, 0.84, zf), lambda q: q.box(V(x0, -0.84, zf - 0.14), V(x1, 0.84, zf), 0.01))
    p = part('tender_floor', 'black', f)
    ed = Shape()
    for s in (-1, 1):
        sb(ed, x0, x1, min(s * 0.83, s * 0.85), max(s * 0.83, s * 0.85), zf - 0.15, zf - 0.04, 0.004)
    deco(p, 'frame', ed)
    # sides, front and back of the bunker
    zt = zf + 0.78
    for s in (-1, 1):
        ya, yb = min(s * 0.7, s * 0.81), max(s * 0.7, s * 0.81)
        f = solid((x0 + 0.02, ya, zf + 0.006), (x1 - 0.02, yb, zt), lambda q: q.box(V(x0 + 0.02, ya, zf + 0.006), V(x1 - 0.02, yb, zt), 0.014))
        w = part('tender_side', 'livery', f)
        ln, br = Shape(), Shape()
        yo = s * 0.812
        a, b = x0 + 0.1, x1 - 0.1
        q = [(a, 0.09), (b, 0.09), (b, 0.68), (a, 0.68)]
        for p0, p1 in zip(q, q[1:] + q[:1]):
            bar(ln, V(p0[0], yo, zf + p0[1]), V(p1[0], yo, zf + p1[1]), 0.018, 0.008, side=Y)
        decal(deco(w, 'lining', ln))
        br.cyl(V((x0 + x1) / 2, s * 0.77, zt + 0.004), 0.03, x1 - x0 - 0.04, axis=X, seg=10)
        deco(w, 'brass', br)
        text(w, 'lining', 'ALPENBAHN', ((x0 + x1) / 2, yo, zf + 0.56), s, 0.105, 0.012, 0.005, 1.08)
        scr(w, V((x0 + x1) / 2 - 0.3, s * 0.81, zf + 0.29), Y * s, True)
        scr(w, V((x0 + x1) / 2 + 0.3, s * 0.81, zf + 0.29), Y * s, min_cx=0.15)
    f = solid((x0 + 0.022, -0.69, zf + 0.006), (x0 + 0.13, 0.69, zt - 0.004), lambda q: q.box(V(x0 + 0.022, -0.69, zf + 0.006), V(x0 + 0.13, 0.69, zt - 0.004), 0.012))
    w = part('tender_back', 'livery', f)
    ld = Shape()
    for y in (-0.42, -0.2):
        sb(ld, x0 - 0.02, x0 + 0.0, y - 0.012, y + 0.012, zf + 0.02, zt + 0.02)
    for k in range(5):
        sb(ld, x0 - 0.02, x0 + 0.0, -0.42, -0.2, zf + 0.1 + 0.15 * k, zf + 0.12 + 0.15 * k)
    deco(w, 'steel', ld)
    scr(w, V(x0 + 0.022, 0.2, zf + 0.4), -X, True)
    f = solid((x1 - 0.13, -0.69, zf + 0.006), (x1 - 0.022, 0.69, zf + 0.6), lambda q: [q.box(V(x1 - 0.12, -0.69, zf + 0.006 + 0.15 * k), V(x1 - 0.03, 0.69, zf + 0.15 * k + 0.146), 0.01) for k in range(4)])
    w = part('coal_boards', 'wood', f)
    scr(w, V(x1 - 0.022, -0.62, zf + 0.42), X, True)
    # water below, coal on top
    xa, xb = x0 + 0.14, x1 - 0.14
    f = solid((xa, -0.68, zf + 0.008), (xb, 0.68, zf + 0.34), lambda q: q.box(V(xa, -0.68, zf + 0.008), V(xb, 0.68, zf + 0.34), 0.02))
    t = part('water_tank', 'steel', f)
    wt = Shape()
    sb(wt, xa + 0.12, xb - 0.12, -0.56, 0.56, zf + 0.335, zf + 0.343)
    decal(deco(t, 'water', wt))
    plate_bolts(t, [V(x, y, zf + 0.34) for x in (xa + 0.05, xb - 0.05) for y in (-0.6, -0.3, 0, 0.3, 0.6)], Z)
    anchor(p, V((xa + xb) / 2, 0, zf), Z)
    anchor(t, V((xa + xb) / 2, 0.05, zf + 0.34), Z)
    zc = zf + 0.35
    f = Fine()
    f.px.box(V(xa, -0.68, zc), V(xb, 0.68, zc + 0.44), 0)

    def heap(bm, nx, ny, d):
        P = []
        for i in range(nx + 1):
            r = []
            for j in range(ny + 1):
                x, y = xa + (xb - xa) * i / nx, -0.68 + 1.36 * j / ny
                u, v = 2 * i / nx - 1, 2 * j / ny - 1
                r.append(V(x, y, zc + 0.2 + 0.26 * (1 - u * u * 0.8) * (1 - v * v * 0.8) + 0.05 * noise.noise(V(x * 5, y * 5, 2)) - d))
            P.append(r)
        K.slab_into(bm, P, [[V(p_.x, p_.y, zc) for p_ in r] for r in P], False)
    f.look(lambda q: heap(q.bm, 9, 10, 0.03))
    c = part('coal', 'coal', f)
    lp = Shape()
    for _ in range(170):
        x, y = RND.uniform(xa + 0.05, xb - 0.05), RND.uniform(-0.63, 0.63)
        u, v = 2 * (x - xa) / (xb - xa) - 1, y / 0.68
        z = zc + 0.2 + 0.26 * (1 - u * u * 0.8) * (1 - v * v * 0.8)
        s = RND.uniform(0.045, 0.085)
        a = V(RND.gauss(0, 1), RND.gauss(0, 1), RND.gauss(0, 1)).normalized()
        q = Matrix.Rotation(RND.uniform(0, 6), 3, a)
        lp.prism([V(x, y, z - 0.02) + q @ V(math.cos(t) * s * k, math.sin(t) * s * k, -s * 0.5) for t, k in ((0.2, 1), (1.4, 0.8), (2.7, 1.05), (3.9, 0.85), (5.2, 1))], q @ V(0.01, 0, s * 1.1), 0.012)
    deco(c, 'coal', lp)
    sv = Shape().tube([V(-0.55, -0.25, zc + 0.44), V(-0.25, -0.42, zc + 0.86)], [0.016, 0.016], seg=7)
    deco(c, 'wood', sv)
    sv = Shape()
    e = (V(-0.55, -0.25, zc + 0.44) - V(-0.25, -0.42, zc + 0.86)).normalized()
    bar(sv, V(-0.55, -0.25, zc + 0.44) - e * 0.03, V(-0.55, -0.25, zc + 0.44) + e * 0.18, 0.15, 0.02)
    deco(c, 'steel', sv)
    scr(c, V((xa + xb) / 2 - 0.12, 0.12, zc + 0.455), Z, True)
    scr(c, V((xa + xb) / 2 + 0.34, 0.2, zc + 0.44), Z, min_cx=0.4)


# ===================================================================== the carriage =====================================================================
def carriage():
    x0, x1 = -4.5, -1.6
    zf = FZ
    xm = (x0 + x1) / 2
    f = solid((x0 + 0.04, -0.29, RT + 0.2), (x1 - 0.04, 0.29, FT), lambda q: q.box(V(x0 + 0.04, -0.29, RT + 0.3), V(x1 - 0.04, 0.29, FT), 0.012))
    u = part('coach_frame', 'black', f)
    ax, sp, tr = Shape(), Shape(), Shape()
    wx = (x0 + 0.55, x1 - 0.55)
    for x in wx:
        ax.cyl(V(x, 0, RT + 0.3), 0.045, 0.86, axis=Y, seg=10)
        for s in (-1, 1):
            for k in range(4):
                sb(sp, x - 0.26 + 0.05 * k, x + 0.26 - 0.05 * k, s * 0.35 - 0.035, s * 0.35 + 0.035, FT - 0.02 - 0.028 * k, FT + 0.004 - 0.028 * k)
    for s in (-1, 1):   # truss rods and battery boxes between the wheels
        tr.tube([V(wx[0] + 0.32, s * 0.6, FT), V(xm - 0.35, s * 0.6, RT + 0.24), V(xm + 0.35, s * 0.6, RT + 0.24), V(wx[1] - 0.32, s * 0.6, FT)], [0.016] * 4, seg=6)
        for x in (xm - 0.35, xm + 0.35):
            bar(tr, V(x, s * 0.6, RT + 0.24), V(x, s * 0.6, FT), 0.03)
        for x in (xm - 0.16, xm + 0.16):
            sb(sp, x - 0.14, x + 0.14, min(s * 0.3, s * 0.52), max(s * 0.3, s * 0.52), RT + 0.34, FT, 0.012)
    bf = Shape()
    for s in (-1, 1):
        o = V(x0 + 0.04, s * 0.5, RT + 0.42)
        ax.cyl(o - X * 0.05, 0.04, 0.12, axis=X, seg=10)
        K.turned(bf, [(0.01, 0.1), (0.12, 0.1), (0.12, 0.125), (0.01, 0.14)], o, -X, seg=18)
    ax.cyl(V(x1 + 0.1, 0, RT + 0.36), 0.04, 0.4, axis=X, seg=8)
    deco(u, 'steel', ax)
    deco(u, 'steel', bf)
    deco(u, 'black', sp)
    deco(u, 'steel', tr)
    anchor(u, V(xm - 0.5, 0, FT), Z)
    anchor(u, V(xm + 0.6, 0, FT), Z, 0.3)
    for s in (-1, 1):
        for x in wx:
            wheel('coach_wheel', x, RT + 0.3, s, 0.3, 0.4, 0.13, 8)
    f = solid((x0, -0.82, zf - 0.14), (x1, 0.82, zf), lambda q: q.box(V(x0, -0.82, zf - 0.14), V(x1, 0.82, zf - 0.004), 0.01))
    p = part('coach_floor', 'floor', f)
    j = Shape()
    for k in range(1, 9):
        sb(j, x0 + 0.02, x1 - 0.02, -0.82 + 0.182 * k - 0.005, -0.82 + 0.182 * k + 0.005, zf - 0.005, zf + 0.001)
    decal(deco(p, 'wood_b', j))
    rg = Shape()
    sb(rg, x0 + 0.16, x1 - 0.16, -0.13, 0.13, zf - 0.004, zf + 0.004)
    decal(deco(p, 'velvet', rg))
    sg = Shape()
    for s in (-1, 1):
        sb(sg, x0, x1, min(s * 0.82, s * 0.89), max(s * 0.82, s * 0.89), zf - 0.15, zf - 0.04, 0.006)
        sb(sg, xm - 0.26, xm + 0.26, min(s * 0.8, s * 0.95), max(s * 0.8, s * 0.95), RT + 0.32, RT + 0.35, 0.006)
        for x in (xm - 0.24, xm + 0.22):
            sb(sg, x, x + 0.02, s * 0.83 - 0.03, s * 0.83 + 0.03, RT + 0.33, zf - 0.12)
    deco(p, 'black', sg)
    # the sides: two walls of three windows with a door in between
    zw = zf + 1.04
    dw = 0.25
    zs, zt = zf + 0.5, zf + 0.9    # window sill and top
    for s in (-1, 1):
        ya, yb = min(s * 0.71, s * 0.82), max(s * 0.71, s * 0.82)
        for a, b in ((x0 + 0.02, xm - dw - 0.004), (xm + dw + 0.004, x1 - 0.02)):
            f = Fine()
            f.px.box(V(a, ya, zf + 0.006), V(b, yb, zw), 0)
            n = 3
            ww = (b - a - 0.08) / n

            def wall(q):
                q.box(V(a, ya, zs - 0.03), V(b, yb, zs), 0)
                q.box(V(a, ya, zt), V(b, yb, zw), 0)
                for k in range(n + 1):
                    x = a + 0.04 + ww * k
                    q.box(V(max(a, x - 0.055), ya, zs - 0.001), V(min(b, x + 0.055), yb, zt + 0.001), 0)
            f.look(wall)
            w = part('coach_side', 'coach_b', f)
            lw = Shape().box(V(a, ya, zf + 0.006), V(b, yb, zs - 0.028), 0)
            deco(w, 'coach', lw)
            ln, wf = Shape(), Shape()
            yo = s * 0.822
            for z in (zf + 0.07, zs - 0.05, zw - 0.03):
                sb(ln, a, b, yo - 0.004, yo + 0.004, z - 0.008, z + 0.008)
            deco(w, 'lining', ln)
            for k in range(n):
                xa, xb = a + 0.04 + ww * k + 0.055, a + 0.04 + ww * (k + 1) - 0.055
                for q0, q1 in ((V(xa, 0, zs), V(xb, 0, zs)), (V(xa, 0, zt), V(xb, 0, zt)), (V(xa, 0, zs), V(xa, 0, zt)), (V(xb, 0, zs), V(xb, 0, zt)), (V(xa, 0, zt - 0.1), V(xb, 0, zt - 0.1))):
                    bar(wf, q0 + Y * s * 0.79, q1 + Y * s * 0.79, 0.024, 0.075, side=Y)
            deco(w, 'wood_b', wf)
            cu = Shape()
            for k in range(n):
                xa, xb = a + 0.04 + ww * k + 0.05, a + 0.04 + ww * (k + 1) - 0.05
                for t in (0, 1):
                    q0 = xa if t == 0 else xb
                    d = 0.075 if t == 0 else -0.075
                    K.sheet(cu, [[V(q0 + d * i / 5, s * (0.735 + 0.012 * math.sin(i * 2.4)), z) for z in ((zt, zs) if (s > 0) == (t == 0) else (zs, zt))] for i in range(6)], 0.006)
            deco(w, 'velvet', cu)
            first = a < xm
            c = (a + b) / 2
            if first:
                text(w, 'lining', 'GLETSCHER', (c, yo, zf + 0.35), s, 0.1, 0.012, 0.005, 1.05)
            else:
                text(w, 'lining', 'EXPRESS', (c, yo, zf + 0.35), s, 0.1, 0.012, 0.005, 1.05)
            for d, mc in ((-0.3, 0), (0.3, 0.25)):
                scr(w, V(c + d, s * 0.82, zf + 0.19), Y * s, not mc, mc)
        f = Fine()
        f.px.box(V(xm - dw, ya, zf + 0.006), V(xm + dw, yb, zw), 0)

        def door(q):
            q.box(V(xm - dw, ya, zf + 0.006), V(xm + dw, yb, zs), 0.012)
            q.box(V(xm - dw, ya, zt + 0.02), V(xm + dw, yb, zw), 0.012)
            for t in (-1, 1):
                q.box(V(xm + (t * dw if t < 0 else dw - 0.085), ya, zs - 0.01), V(xm + (t * dw + 0.085 if t < 0 else dw), yb, zt + 0.03), 0.01)
        f.look(door)
        d = part('coach_door', 'coach', f)
        br = Shape()
        q = [(xm - dw + 0.08, zs), (xm + dw - 0.08, zs), (xm + dw - 0.08, zt + 0.02), (xm - dw + 0.08, zt + 0.02)]
        for p0, p1 in zip(q, q[1:] + q[:1]):
            bar(br, V(p0[0], s * 0.822, p0[1]), V(p1[0], s * 0.822, p1[1]), 0.02, 0.016, side=Y)
        br.cyl(V(xm + 0.17, s * 0.85, zf + 0.4), 0.012, 0.08, axis=X, seg=8).cyl(V(xm + 0.2, s * 0.835, zf + 0.4), 0.012, 0.04, axis=Y, seg=8)
        for t in (-1, 1):
            br.cyl(V(xm + t * (dw + 0.045), s * 0.86, zf + 0.42), 0.012, 0.5, seg=8)
        deco(d, 'brass', br)
        text(d, 'lining', '1', (xm, s * 0.822, zf + 0.42), s, 0.11, 0.012, 0.006)
        scr(d, V(xm, s * 0.82, zf + 0.21), Y * s, True)
    # the ends
    for s in (-1, 1):
        a = x0 + 0.02 if s < 0 else x1 - 0.12
        f = Fine()
        f.px.box(V(a, -0.7, zf + 0.006), V(a + 0.1, 0.7, zw), 0)
        f.look(lambda q: q.box(V(a, -0.7, zf + 0.006), V(a + 0.1, 0.7, zs - 0.03), 0.008))
        w = part('coach_end', 'coach', f)
        deco(w, 'coach_b', Shape().box(V(a, -0.7, zs - 0.032), V(a + 0.1, 0.7, zw), 0.008))
        xo = a if s < 0 else a + 0.1
        wd, bz = Shape(), Shape()
        for y in (-0.4, 0.4):
            sb(wd, min(xo, xo + s * 0.008), max(xo, xo + s * 0.008), y - 0.16, y + 0.16, zs + 0.02, zt)
            for q0, q1 in ((V(xo, y - 0.16, zs + 0.02), V(xo, y + 0.16, zs + 0.02)), (V(xo, y - 0.16, zt), V(xo, y + 0.16, zt)), (V(xo, y - 0.16, zs), V(xo, y - 0.16, zt)), (V(xo, y + 0.16, zs), V(xo, y + 0.16, zt))):
                bar(bz, q0, q1, 0.026, 0.03, side=X)
        deco(w, 'lit', wd)
        deco(w, 'wood_b', bz)
        if s < 0:
            tl, tr_ = Shape(), Shape()
            for y in (-0.6, 0.6):
                tl.cyl(V(xo - 0.05, y, zf + 0.3), 0.055, 0.1, axis=X, seg=14)
                tr_.cyl(V(xo - 0.105, y, zf + 0.3), 0.042, 0.02, axis=X, seg=14)
            deco(w, 'black', tl)
            deco(w, 'red_lamp', tr_)
            scr(w, V(xo, 0, zf + 0.42), -X, True)
        else:
            scr(w, V(a + 0.05, 0.0, zw), Z, True)
    # the roof: two curved halves and a row of skylights on top
    R, hw = 1.75, 0.92
    am = math.asin(hw / R)
    zc = zw + 0.006 - R * math.cos(math.asin(0.82 / R))

    def arc(a, d):
        return V(0, math.sin(a) * (R + d), zc + math.cos(a) * (R + d))
    for i in range(2):
        a, b = (x0 - 0.07, xm - 0.003) if i == 0 else (xm + 0.003, x1 + 0.07)
        f = Fine()
        K.shell(f, lambda x, q: arc(q, 0.075) + X * x, lambda x, q: arc(q, 0) + X * x, (a, b), (-am, am), (6, 12), (1, 6))
        r = part('coach_roof', 'roof', f)
        rb = Shape()
        for k in range(4):
            x = a + 0.03 + (b - a - 0.06) * k / 3
            K.slab_into(rb.bm, [[arc(-am + 2 * am * j_ / 12, 0.088) + X * (x + d) for d in (-0.02, 0.02)] for j_ in range(13)], [[arc(-am + 2 * am * j_ / 12, 0.05) + X * (x + d) for d in (-0.02, 0.02)] for j_ in range(13)])
        for s in (-1, 1):
            sb(rb, a, b, s * 0.915 - 0.02, s * 0.915 + 0.02, arc(am, 0.03).z - 0.03, arc(am, 0.03).z + 0.035, 0.008)
        deco(r, 'roof_b', rb)
        m = (a + b) / 2
        for q, x, mc in ((-0.36, m, 0), (0.36, m, 0.15)):
            scr(r, arc(q, 0.075) + X * x, V(0, math.sin(q), math.cos(q)), not mc, mc)
        anchor(r, arc(0, 0.075) + X * m, Z)
    zt_ = zc + R + 0.083
    f = Fine()
    a, b = x0 + 0.25, x1 - 0.25
    f.px.box(V(a, -0.3, zt_), V(b, 0.3, zt_ + 0.3), 0)

    def lantern(q):
        q.box(V(a, -0.27, zt_ - 0.06), V(b, 0.27, zt_ + 0.19), 0.008)
        n = 8
        out = [(0.34 * math.cos(math.pi * k / n), zt_ + 0.19 + 0.105 * math.sin(math.pi * k / n)) for k in range(n + 1)]
        q.prism([V(a - 0.05, y, z) for y, z in [(0.34, zt_ + 0.165)] + out + [(-0.34, zt_ + 0.165)]], X * (b - a + 0.1), 0.0)
    f.look(lantern)
    cl = part('clerestory', 'roof', f)
    gl, fr_, vt = Shape(), Shape(), Shape()
    n = 7
    for s in (-1, 1):
        for k in range(n):
            xa, xb = a + (b - a) * k / n + 0.035, a + (b - a) * (k + 1) / n - 0.035
            sb(gl, xa, xb, min(s * 0.268, s * 0.276), max(s * 0.268, s * 0.276), zt_ + 0.03, zt_ + 0.15)
            sb(fr_, xb + 0.01, xb + 0.06, min(s * 0.265, s * 0.29), max(s * 0.265, s * 0.29), zt_, zt_ + 0.18)
    for x in (a + 0.45, b - 0.45):
        vt.lathe([(0.05, 0.0), (0.05, 0.08), (0.1, 0.085), (0.1, 0.13), (0.03, 0.17)], V(x, 0, zt_ + 0.27), seg=14)
    deco(cl, 'lit', gl)
    deco(cl, 'coach', fr_)
    deco(cl, 'black', vt)
    scr(cl, V((a + b) / 2, 0, zt_ + 0.3), Z, True)
    scr(cl, V((a + b) / 2 - 0.62, 0, zt_ + 0.3), Z, min_cx=0.3)
    travellers(p, zf + 0.006, x0, x1)


def travellers(fl, z, x0, x1):
    # velvet benches back to back, a small table, and who sits (well, stands) there
    xm = (x0 + x1) / 2
    for i, (x, mc) in enumerate(((xm - 0.68, 0), (xm + 0.72, 0))):
        f = Fine()
        c = V(x, 0.33, z)
        f.px.box(c + V(-0.17, -0.34, 0), c + V(0.17, 0.34, 0.66), 0)
        f.look(lambda q: q.box(c + V(-0.17, -0.34, 0), c + V(0.17, 0.34, 0.1), 0.01).box(c + V(-0.03, -0.34, 0.08), c + V(0.03, 0.34, 0.66), 0.014))
        b = part('bench', 'wood_b', f, mc)
        q = Shape()
        for s in (-1, 1):
            for t in (-1, 1):
                K.pillow(q, c + V(s * 0.1, t * 0.17, 0.2), (0.17, 0.33, 0.13), n=6)
                q.box(c + V(min(s * 0.03, s * 0.06), t * 0.17 - 0.15, 0.27), c + V(max(s * 0.03, s * 0.06), t * 0.17 + 0.15, 0.6), 0.016)
        deco(b, 'velvet', q)
        scr(b, c + V(0, 0, 0.66), Z, True, mc)
        anchor(fl, c - Z * 0.006, Z, mc)
    # a table with a lamp and a pot of coffee
    c = V(xm + 0.02, 0.42, z)
    f = Fine()
    f.px.box(c + V(-0.2, -0.24, 0), c + V(0.2, 0.24, 0.42), 0)
    f.look(lambda q: q.cyl(c + Z * 0.2, 0.03, 0.38, seg=10).cyl(c + Z * 0.02, 0.12, 0.03, seg=16).box(c + V(-0.2, -0.24, 0.38), c + V(0.2, 0.24, 0.41), 0.01))
    t = part('coach_table', 'wood', f, 0.1)
    K.sheet(cl := Shape(), [[c + V(x, y, zz) for y, zz in ((0.2, 0.414), (-0.2, 0.414), (-0.252, 0.41), (-0.256, 0.3 + 0.01 * math.sin(k * 1.7)))] for k, x in ((k, -0.15 + 0.3 * k / 10) for k in range(11))], 0.006)
    deco(t, 'linen', cl)
    deco(t, 'brass', Shape().lathe([(0.05, 0.415), (0.012, 0.43), (0.012, 0.54)], c + V(0.12, 0.17, 0), seg=12).lathe([(0.045, 0.415), (0.055, 0.45), (0.04, 0.5), (0.012, 0.52)], c + V(-0.13, 0.15, 0), seg=12))
    deco(t, 'lamp', Shape().lathe([(0.075, 0.53), (0.035, 0.61)], c + V(0.12, 0.17, 0), seg=14))
    scr(t, c + V(-0.0, -0.06, 0.42), Z, True, 0.1)
    anchor(fl, c - Z * 0.006, Z, 0.1)

    def lady(p, k):
        h = Shape().cyl(V(0, 0, 0.69) * k, 0.17 * k, 0.014, seg=22).lathe([(0.09 * k, 0.69 * k), (0.085 * k, 0.75 * k), (0.03 * k, 0.765 * k)], V(0, 0, 0), seg=16)
        deco(p, 'straw', h)
        deco(p, 'velvet', Shape().cyl(V(0, 0, 0.707) * k, 0.094 * k, 0.025 * k, seg=16).blob(V(0.1, -0.05, 0.72) * k, (0.035, 0.035, 0.03), seg=8, rings=6))
        deco(p, 'hair', Shape().blob(V(0, 0.035, 0.61) * k, (0.09 * k, 0.07 * k, 0.1 * k), seg=12, rings=8))
        deco(p, 'dress', Shape().lathe([(0.17 * k, 0.0), (0.15 * k, 0.12 * k), (0.1 * k, 0.32 * k)], V(0, 0, 0), seg=16))

    def hiker(p, k):
        h = Shape().cyl(V(0, 0, 0.68) * k, 0.135 * k, 0.014, seg=18).lathe([(0.088 * k, 0.68 * k), (0.07 * k, 0.755 * k), (0.02 * k, 0.765 * k)], V(0, 0, 0), seg=14)
        deco(p, 'grass_b', h)
        deco(p, 'beard', Shape().tube([V(0.08, 0.02, 0.71) * k, V(0.1, 0.05, 0.86) * k], [0.014, 0.004], seg=6).blob(V(0, -0.07, 0.56) * k, (0.06 * k, 0.04 * k, 0.06 * k), seg=10, rings=6))
        deco(p, 'leather', Shape().box(V(-0.11, 0.09, 0.26) * k, V(0.11, 0.2, 0.5) * k, 0.025))

    def cap(p, k):
        deco(p, 'conductor', Shape().cyl(V(0, 0, 0.71) * k, 0.1 * k, 0.06 * k, seg=16, bev=0.012))
        deco(p, 'black', Shape().blob(V(0, -0.08, 0.675) * k, (0.07 * k, 0.05 * k, 0.012), seg=10, rings=5).blob(V(0, -0.082, 0.585) * k, (0.05 * k, 0.018 * k, 0.014 * k), seg=8, rings=5))
        deco(p, 'brass', Shape().cyl(V(0, -0.1, 0.71) * k, 0.018, 0.012, axis=Y, seg=8).cyl(V(0, -0.105, 0.4) * k, 0.014, 0.012, axis=Y, seg=8).cyl(V(0, -0.112, 0.32) * k, 0.014, 0.012, axis=Y, seg=8))

    def child(p, k):
        deco(p, 'hair', Shape().blob(V(0, 0.02, 0.66) * k, (0.09 * k, 0.09 * k, 0.07 * k), seg=12, rings=8).blob(V(-0.1, 0.02, 0.62) * k, (0.035, 0.03, 0.05), seg=8, rings=6).blob(V(0.1, 0.02, 0.62) * k, (0.035, 0.03, 0.05), seg=8, rings=6))
    for nm, coat, x, y, h, hat, mc, tn, top, legs in (('lady', 'dress', xm - 1.13, -0.36, 0.72, lady, 0.0, 10, 0.765, 'black'), ('conductor', 'conductor', xm - 0.14, -0.3, 0.76, cap, 0.0, -15, 0.745, 'conductor'),
                                                      ('hiker', 'tweed', xm + 1.13, -0.36, 0.74, hiker, 0.15, 0, 0.765, 'leather'), ('child', 'child', xm + 0.42, -0.44, 0.56, child, 0.3, 0, 0.74, 'overall')):
        person(nm, coat, V(x, y, z), h, hat, mc, turn=tn, top=top, legs=legs)
        anchor(fl, V(x, y, z - 0.006), Z, mc)


# ===================================================================== around the line =====================================================================
def fir(c, h, host, mc=0.0, snow=True, seed=0):
    """A fir with snow on its branches: tiers of ragged cones."""
    r = h * 0.21
    f = Fine()
    f.px.cyl(c + Z * (h * 0.09), max(0.17, h * 0.06), h * 0.18, seg=8)
    f.px.cyl(c + Z * (h * 0.58), r * 0.95, h * 0.84, r2=0.03, seg=10)
    n = 5

    def tier(q, k, lift, trim):
        z0 = h * (0.16 + 0.165 * k)
        rr = r * (1 - 0.17 * k)
        zz = z0 + h * 0.3
        m = 18
        rot = seed + k * 1.3
        lo = []
        for i in range(m):
            a = 2 * math.pi * i / m + rot
            w = (1.0 if i % 2 else 0.8) * (1 + 0.08 * math.sin(i * 2.7 + k))
            lo.append(c + V(math.cos(a) * rr * w * trim, math.sin(a) * rr * w * trim, z0 - (0.05 if i % 2 else 0) * h * 0.4 + lift + (1 - trim) * h * 0.24))
        t = q.bm.verts.new(c + Z * (zz + lift))
        b = q.bm.verts.new(c + Z * (z0 + h * 0.05 + lift))
        L = [q.bm.verts.new(p) for p in lo]
        for i in range(m):
            q.bm.faces.new((L[i], L[(i + 1) % m], t))
            q.bm.faces.new((L[(i + 1) % m], L[i], b))
    f.look(lambda q: [tier(q, k, 0, 1) for k in range(n)])
    p = part('fir', 'fir', f, mc)
    deco(p, 'bark', Shape().cyl(c + Z * h * 0.1, h * 0.035, h * 0.22, seg=8))
    if snow:
        s = Shape()
        for k in range(n):
            tier(s, k, 0.012, 0.62)
        deco(p, 'snow', s)
    scr(p, c + Z * (h + 0.005), Z, True, mc)
    anchor(host, c, Z, mc)
    return p


def around():
    # firs on the hills and one below
    fir(V(-3.95, 1.25, DZ + 0.012), 1.9, obj('hill'), 0.0, seed=0.3)
    fir(V(3.12, 1.25, DZ + 0.012), 1.4, obj('hill3'), 0.15, seed=1.7)
    fir(V(4.2, 1.25, DZ + 0.012), 2.2, obj('hill3'), 0.0, seed=2.9)
    fir(V(2.35, -1.16, GB + 0.006), 1.2, obj('bank2'), 0.0, seed=4.0)
    fir(V(-2.4, 1.18, GB + 0.006), 1.3, obj('bank'), 0.25, seed=5.0)
    # a chamois on the rocks
    c = V(-3.7, -1.13, DZ + 0.01)
    f = Fine()
    f.px.box(c + V(-0.3, -0.16, 0), c + V(0.3, 0.16, 0.44), 0)
    f.look(lambda q: K.blend(q, [(c + V(-0.03, 0, 0.32), (0.2, 0.095, 0.1)), (c + V(0.13, 0, 0.36), (0.09, 0.075, 0.09)), (c + V(0.2, 0, 0.47), (0.06, 0.05, 0.1)), (c + V(0.255, 0, 0.56), (0.075, 0.05, 0.05)), (c + V(0.32, 0, 0.535), (0.04, 0.032, 0.03))], 0.035))
    f.look(lambda q: [q.tube([c + V(x, y, 0.28), c + V(x + 0.015, y, 0.14), c + V(x, y, 0.0)], [0.045, 0.025, 0.022], seg=8) for x in (-0.16, 0.12) for y in (-0.055, 0.055)])
    g = part('chamois', 'goat', f)
    h = Shape()
    for s in (-1, 1):
        h.tube([c + V(0.235, s * 0.025, 0.59), c + V(0.225, s * 0.035, 0.69), c + V(0.19, s * 0.04, 0.74), c + V(0.155, s * 0.04, 0.72)], [0.014, 0.012, 0.009, 0.004], seg=6)
        h.blob(c + V(0.275, s * 0.046, 0.575), (0.012, 0.008, 0.012), seg=6, rings=4)
    h.blob(c + V(-0.23, 0, 0.36), (0.03, 0.02, 0.05), seg=8, rings=5)
    deco(g, 'horn', h)
    deco(g, 'goat_b', Shape().blob(c + V(0.33, 0, 0.53), (0.034, 0.028, 0.024), seg=8, rings=5).blob(c + V(0.26, -0.03, 0.525), (0.04, 0.025, 0.02), seg=8, rings=5))
    scr(g, c + V(-0.05, 0, 0.44), Z, True)
    anchor(obj('cave_roof'), V(c.x, c.y, DZ), Z)
    # a signal: clear, for the express
    c = V(3.72, -1.14, DZ + 0.01)
    f = Fine()
    f.px.box(c + V(-0.17, -0.17, 0), c + V(0.17, 0.17, 0.2), 0).box(c + V(-0.05, -0.05, 0.19), c + V(0.05, 0.05, 1.3), 0)
    f.look(lambda q: q.box(c + V(-0.16, -0.16, 0), c + V(0.16, 0.16, 0.1), 0.012).box(c + V(-0.05, -0.05, 0.08), c + V(0.05, 0.05, 1.6), 0.01))
    p = part('signal_post', 'post', f)
    bk = Shape().cyl(c + Z * 1.64, 0.02, 0.1, r2=0.004, seg=8).blob(c + Z * 1.62, (0.045, 0.045, 0.04), seg=10, rings=6)
    for k in range(5):
        sb(bk, 0.05, 0.13, -0.012, 0.012, 0.3 + 0.18 * k, 0.32 + 0.18 * k, 0, Matrix.Translation(c))
    deco(p, 'black', bk)
    anchor(p, c + V(0.0, -0.05, 1.38), -Y)
    scr(p, c + V(0, -0.055, 0.62), -Y, True)
    anchor(obj('hill2'), V(c.x, c.y, DZ), Z)
    o = c + V(0, -0.056, 1.38)
    e = V(-math.cos(0.6), 0, math.sin(0.6))
    fr = frame(o, e, Y, e.cross(Y))
    f = Fine()
    f.px.box(V(-0.17, -0.135, -0.16), V(0.17, 0.0, 0.16), 0, fr).box(V(0.16, -0.05, -0.08), V(0.66, -0.004, 0.08), 0, fr)
    f.look(lambda q: q.cyl(o - Y * 0.067, 0.12, 0.13, axis=Y, seg=18, bev=0.01).box(V(0.05, -0.05, -0.075), V(0.66, -0.012, 0.075), 0.008, fr))
    a = part('signal_arm', 'signal', f)
    st = Shape()
    sb(st, 0.46, 0.54, -0.054, -0.048, -0.076, 0.076, 0, fr)
    decal(deco(a, 'snow', st))
    gl = Shape()
    gl.cyl(o - e * 0.2 - Y * 0.03, 0.06, 0.03, axis=Y, seg=14)
    deco(a, 'red_lamp', gl)
    scr(a, o - Y * 0.134, -Y, True)
    # a fisherman on the bank, with a bite
    c = V(-1.72, -1.13, GB + 0.006)

    def hat(p, k):
        deco(p, 'straw', Shape().cyl(V(0, 0, 0.68) * k, 0.15 * k, 0.014, seg=18).lathe([(0.09 * k, 0.68 * k), (0.08 * k, 0.75 * k), (0.02 * k, 0.765 * k)], V(0, 0, 0), seg=14))
        rd = Shape().tube([V(0.17, -0.02, 0.36) * k, V(0.19, -0.25, 0.62) * k, V(0.2, -0.62, 0.92) * k], [0.013, 0.01, 0.005], seg=6)
        deco(p, 'wood', rd)
        deco(p, 'linen', Shape().tube([V(0.2, -0.62, 0.92) * k, V(0.2, -0.7, 0.5) * k, V(0.2, -0.74, 0.02) * k], [0.004] * 3, seg=4))
        deco(p, 'signal', Shape().blob(V(0.2, -0.74, 0.0) * k, (0.03, 0.03, 0.03), seg=8, rings=6))
    person('fisherman', 'overall', c, 0.66, hat, 0.0, turn=62, top=0.765, arms=((-0.15, -0.09, 0.4), (0.17, -0.06, 0.38)))
    anchor(obj('bank'), V(c.x, c.y, GB), Z)
    f = Fine()
    c = V(-2.35, -1.1, GB + 0.006)
    f.px.box(c + V(-0.16, -0.16, 0), c + V(0.16, 0.16, 0.24), 0)
    f.look(lambda q: q.lathe([(0.11, 0), (0.15, 0.2), (0.135, 0.2), (0.1, 0.03)], c, seg=16))
    b = part('bucket', 'wood', f, 0.35)
    hp = Shape()
    for z, r in ((0.05, 0.126), (0.16, 0.146)):
        K.hoop(hp, [(r - 0.008, -0.012), (r, -0.012), (r + 0.004, 0.012), (r - 0.006, 0.012)], c + Z * z, seg=16)
    deco(b, 'steel', hp)
    deco(b, 'water', Shape().cyl(c + Z * 0.15, 0.135, 0.02, seg=16))
    fs = Shape()
    for a in (0.4, 2.6):
        d = V(math.cos(a), math.sin(a), 0)
        fs.tube([c + d * 0.05 + Z * 0.14, c + d * 0.07 + Z * 0.24, c + d * 0.09 + Z * 0.3], [0.03, 0.022, 0.006], seg=7)
        fs.prism([c + d * 0.09 + Z * 0.29, c + d * 0.14 + Z * 0.36, c + d * 0.04 + Z * 0.36], V(-d.y, d.x, 0) * 0.008)
    deco(b, 'rail', fs)
    scr(b, c + Z * 0.24, Z, True, 0.35)
    anchor(obj('bank'), V(c.x, c.y, GB), Z, 0.35)


land()
viaduct()
engine()
tender()
carriage()
around()

B.join()
if os.environ.get('NOBAKE') is None:
    K.bake_shading(ao_dist=0.34, ao=0.62, edge=0.15, grime=0.16, base=0.95, grain={'wood': ((7, 7, 2), 0.16), 'floor': ((2, 14, 6), 0.2), 'rock': ((1.4, 1.4, 5), 0.24), 'bedrock': ((1.2, 1.2, 5), 0.2), 'soil': ((2, 2, 6), 0.2), 'grass': ((2.4, 2.4, 1), 0.2)})
B.save(ROOT, 'steamtrain')
