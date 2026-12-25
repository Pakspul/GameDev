"""The castle for Unscrew's realism mode. It takes the place of the 3D view's castle (genCastle): Drakenstein, a small medieval
castle on a crag in its moat, with a drawbridge, a gatehouse, three round towers, a keep and a great hall.

Nothing is static: rock, moat and bank come apart too, so there are screws all the way round, underneath as well.

Builds the scene from scratch, saves blender/unscrew/castle.blend and exports games/unscrew/real/castle.glb.
Headless, from the repository root:   .blender-venv/bin/python blender/unscrew/castle.py   (docs/UNSCREW-BLENDER.md)

What's inside: a kitchen and a bedroom in the keep and a ghost in its attic; the king and the queen at table in the hall; an
armoury, a prisoner and a wizard in the towers; the winch of the portcullis over the gate; and in a cave under the courtyard the
reason for the castle's name, asleep on its gold.

No deadlocks, because every screw points up, away from the courtyard, or down where nothing is below it:
  * walls, towers and what hangs on them point outwards; nothing on the outside points in, so the keep and the hall, which face the
    gate across the yard, simply wait for it;
  * inside, everything points up, so towers, hall and keep empty from the top down once their roofs are off;
  * what stands on something hides its anchors: castle > courtyard > dragon > gold, and castle > crag > bedrock.
"""
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Vector, noise

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unscrew_kit as K  # noqa: E402
from unscrew_kit import Shape, Fine, bar, bolts, frame  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RND = random.Random(1296)
D2R = math.pi / 180


def V(x, y, z):
    return Vector((x, y, z))


X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
K.reset_scene()

# Material names are palette keys (games/unscrew/real/real.js recolours them per level): colour, roughness, metalness, glow
B = K.Build({
    'mortar': ('#a39a8a', 0.95), 'stone': ('#c9c0ae', 0.92), 'stone_b': ('#b3a994', 0.92), 'trim': ('#ddd6c6', 0.88),
    'roof': ('#4d6a8c', 0.75), 'roof_b': ('#5f7ea1', 0.75), 'roof_c': ('#3e5673', 0.75), 'gold': ('#e8b84a', 0.35, 0.5), 'banner': ('#b3323a', 0.85), 'banner_b': ('#f1c84c', 0.8),
    'rock': ('#8d8778', 0.95), 'rock_b': ('#a39d8c', 0.95), 'bedrock': ('#6f6a62', 0.95), 'bedrock_b': ('#827c71', 0.95), 'soil': ('#7d5f45', 0.95), 'grass': ('#7fa850', 0.95), 'grass_b': ('#5f8a3e', 0.95), 'path': ('#cbb48c', 0.95),
    'water': ('#3f8496', 0.14, 0.05), 'water_b': ('#7fb9c4', 0.16), 'lily': ('#5f9143', 0.8), 'flower': ('#f0a3bd', 0.6), 'reed': ('#8fa34f', 0.95),
    'plaster': ('#eadfc6', 0.9), 'timber': ('#5b3d29', 0.85), 'wood': ('#a5754a', 0.85), 'wood_b': ('#7a5333', 0.85), 'floor': ('#b58d5c', 0.85), 'iron': ('#3d424a', 0.5, 0.5), 'steel': ('#a9b1ba', 0.32, 0.6), 'rope': ('#c4a873', 0.95),
    'glass': ('#2b3f52', 0.12, 0.3), 'lit': ('#ffc766', 0.5, 0, 0.9), 'fire': ('#ff8a2a', 0.5, 0, 1.4), 'ivy': ('#4f8040', 0.9), 'leaf': ('#6f9c46', 0.9), 'leaf_b': ('#86b356', 0.9), 'bark': ('#6f553e', 0.95),
    'dragon': ('#4f9a6a', 0.55), 'dragon_b': ('#d9c27a', 0.6), 'wing': ('#37754f', 0.65), 'horn': ('#f0e6cf', 0.6), 'gem_a': ('#e2413f', 0.2, 0.1), 'gem_b': ('#3f8fe0', 0.2, 0.1),
    'skin': ('#e3ab84', 0.7), 'black': ('#23242a', 0.55), 'white': ('#fbf8ef', 0.6), 'royal': ('#7b2f5f', 0.8), 'gown': ('#2f7f86', 0.8), 'robe': ('#4a4a9c', 0.85), 'tunic': ('#8a6a3f', 0.9), 'apron': ('#efe6d2', 0.9), 'hair': ('#c98a3f', 0.9), 'beard': ('#eeeae0', 0.95),
    'linen': ('#f6efe0', 0.9), 'quilt': ('#8f3a4a', 0.9), 'straw': ('#dcb95f', 0.95), 'bread': ('#cf9448', 0.85), 'ghost': ('#eef6ff', 0.5, 0, 0.35), 'horse': ('#efe6d6', 0.85), 'cob': ('#8a5534', 0.85), 'mane': ('#5b4a40', 0.9), 'saddle': ('#b3323a', 0.7), 'swan': ('#fbfaf5', 0.8), 'beak': ('#ef8a2a', 0.5),
})
part, deco, scr, anchor = B.part, B.deco, B.scr, B.anchor
STONES = ('stone', 'stone_b', 'trim')
ROOFS = ('roof', 'roof_b', 'roof_c')

# ===================================================================== the plan =====================================================================
# -y is the front, where the drawbridge crosses the moat to the bank.
TX, TY0, TY1 = 3.75, -3.7, 3.45          # the slice of land
CY, IX, IY = 0.45, 2.95, 2.5             # the crag: its middle and its half sizes
BANK = -2.85                             # where the bank begins
G0, G1, WT, IT = 0.25, 0.7, 1.0, 1.6     # underside and top of the bedrock, the water, the top of the crag
CAVE = (-1.55, 1.55, -0.75, 0.8)         # the cave under the courtyard
W0 = IT + 0.008                          # foot of the walls
WH = 2.9                                 # top of the curtain walls
T1, T2, T3 = V(-2.05, -1.25, 0), V(2.05, -1.25, 0), V(2.05, 2.1, 0)   # the towers: front left, front right, back right
TR = 0.6
KC, KH = V(-1.575, 1.775, 0), 0.925      # the keep: its middle and half its width
KZ = (W0, 3.25, 4.9)                     # its storeys
HX0, HX1, HY0, HY1 = -0.638, 1.41, 1.5, 2.7   # the great hall
HE, HR = 3.02, 4.12                      # its eaves and ridge


def sb(sh, x0, x1, y0, y1, z0, z1, bev=0.0, fr=None):
    """A plain box for the look or for decoration, in the axes of fr."""
    return Shape.box(sh, V(x0, y0, z0), V(x1, y1, z1), bev, fr)


def bx(x0, x1, y0, y1, z0, z1, step=0.4, sh=None, bev=0.0, fr=None):
    return (sh or Fine()).box(V(x0, y0, z0), V(x1, y1, z1), bev, fr, step=step)


def decal(o):
    o['decal'] = 1
    return o


def pol(a, r=1.0):
    """The direction at a degrees (0 is right, -90 the front), r long."""
    return V(math.cos(a * D2R) * r, math.sin(a * D2R) * r, 0)


def soft(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def obj(name):
    return bpy.data.objects[name]


# ===================================================================== masonry =====================================================================
def wall_frame(o, ex):
    """The axes of a wall: x along it (to the right as you look at it), y into it, z up."""
    return frame(o, ex, Z.cross(ex), Z)


def flat(o, ex, d=0.0):
    n = ex.cross(Z)
    return lambda u, z: (o + ex * u + Z * z + n * d, n)


def stones(host, surf, hw, z0, z1, w=0.36, h=0.185, skip=None, min_cx=0.0):
    sh = [Shape() for _ in STONES]
    K.slates(sh, surf, (lambda z: hw), z0, z1, w, h, 0.016, 0.016, (0.6, 0.24, 0.16), RND, skip=skip)
    for m, q in zip(STONES, sh):
        if q.bm.faces:
            deco(host, m, q, min_cx)


def hole(*rects):
    """For stones(): leaves out the stones behind these rectangles (u0, u1, z0, z1)."""
    return lambda a, b, c, d: any(b > r[0] and a < r[1] and d > r[2] and c < r[3] for r in rects)


def quoins(host, o, ex, hw, z0, z1, ends=(-1, 1), t=0.16):
    """Long and short corner stones of a lighter kind, over the ends of a wall t thick."""
    q = Shape()
    n = round((z1 - z0) / 0.185)
    fr = wall_frame(o, ex)
    for k in range(n):
        a, b = z0 + (z1 - z0) * k / n + 0.006, z0 + (z1 - z0) * (k + 1) / n - 0.006
        w = 0.2 if k % 2 else 0.12
        for s in ends:
            x0, x1 = sorted((s * (hw + 0.016), s * (hw - w)))
            sb(q, x0, x1, -0.026, 0.02, a, b, 0, fr)
            x0, x1 = sorted((s * (hw + 0.016), s * (hw - 0.01)))
            sb(q, x0, x1, 0.01, t - 0.004, a, b, 0, fr)
    deco(host, 'trim', q)


def slit(host, fr, h=0.42, z=0.0):
    """An arrow slit: a dark cross in a stone surround. fr: x to the right, y into the wall, z up, at its middle."""
    s, d = Shape(), Shape()
    for x0, x1, z0, z1 in ((-0.1, -0.035, -h / 2, h / 2), (0.035, 0.1, -h / 2, h / 2), (-0.1, 0.1, h / 2 - 0.02, h / 2 + 0.06), (-0.1, 0.1, -h / 2 - 0.06, -h / 2 + 0.02)):
        sb(s, x0, x1, -0.034, 0.01, z0, z1, 0.006, fr)
    sb(d, -0.036, 0.036, -0.02, 0.01, -h / 2, h / 2, 0, fr)
    deco(host, 'trim', s)
    deco(host, 'black', d)


ARCH = [(-1, 0), (1, 0), (1, 0.58), (0.86, 0.75), (0.55, 0.9), (0, 1.0), (-0.55, 0.9), (-0.86, 0.75), (-1, 0.58)]


def arch(w, h):
    """The outline of a pointed arch, w wide and h high, as (x, z)."""
    return [(x * w / 2, z * h) for x, z in ARCH]


def lancet(name, host, fr, w, h, lit=True, min_cx=0.0, scr_z=None):
    """A pointed window in a stone frame, screwed over an anchor of its wall. fr stands at the middle of its sill, y into the wall."""
    P = lambda x, y, z: fr @ V(x, y, z)  # noqa: E731
    n = -(fr.to_3x3() @ Y)
    f = Fine()
    f.px.box(V(-w / 2, -0.15, 0), V(w / 2, -0.002, h), 0, fr)
    f.look(lambda q: q.prism([P(x, -0.002, z) for x, z in arch(w, h)], n * 0.148, 0.012))
    o = part(name, 'trim', f, min_cx)
    g, m = Shape(), Shape()
    g.prism([P(x, -0.15, z + 0.05) for x, z in arch(w - 0.13, h - 0.12)], n * 0.006)
    sb(m, -0.016, 0.016, -0.172, -0.14, 0.04, h - 0.05, 0, fr)
    for z in (0.3, 0.58):
        sb(m, -w / 2 + 0.05, w / 2 - 0.05, -0.168, -0.14, h * z - 0.012, h * z + 0.012, 0, fr)
    sb(m, -w / 2 - 0.05, w / 2 + 0.05, -0.2, -0.0, -0.06, 0.012, 0.01, fr)
    deco(o, 'lit' if lit else 'glass', g)
    deco(o, 'trim', m)
    z = h * 0.44 if scr_z is None else scr_z
    scr(o, P(0, -0.16, z), n, True, min_cx)
    anchor(host, P(0, 0, z), n)
    return o


def merlons(host, a, b, up, t, n, w=0.24, h=0.26, d=0.0):
    """n battlements along the line from a to b, t thick to the left of it, with sloping tops."""
    e = (b - a).normalized()
    s = Z.cross(e)
    L = (b - a).length
    q, c = Shape(), Shape()
    for k in range(n):
        m = a + e * (L * (k + 0.5) / n)
        fr = frame(m, e, s, Z)
        sb(q, -w / 2, w / 2, d, d + t, up, up + h, 0, fr)
        c.prism([fr @ V(-w / 2 - 0.02, d - 0.02, up + h - 0.004), fr @ V(-w / 2 - 0.02, d + t + 0.02, up + h - 0.004), fr @ V(-w / 2 - 0.02, d + t * 0.5, up + h + 0.07)], e * (w + 0.04))
    deco(host, 'stone', q)
    deco(host, 'trim', c)


def ivy(host, surf, spots, count=60, size=0.05):
    """Ivy climbing a wall: leaves gathered along a few stems. spots: (u, z0, z1, spread)."""
    lf, st = [Shape(), Shape()], Shape()
    for u0, z0, z1, sp in spots:
        pts = []
        for k in range(7):
            t = k / 6
            u = u0 + 0.3 * sp * math.sin(t * 5 + u0 * 3)
            p, n = surf(u, z0 + (z1 - z0) * t)
            pts.append(p + n * 0.02)
        st.tube(pts, [0.014 * (1 - 0.6 * k / 6) for k in range(7)], seg=4)
        for _ in range(count):
            t = RND.random() ** 1.25
            z = z0 + (z1 - z0) * t
            u = u0 + 0.3 * sp * math.sin(t * 5 + u0 * 3) + RND.gauss(0, sp * 0.4 * (1.15 - t))
            p, n = surf(u, z)
            a = RND.uniform(-0.9, 0.9) - math.pi / 2
            ex = Z.cross(n).normalized()
            d = ex * math.cos(a) + Z * math.sin(a)
            s = n.cross(d) * size * RND.uniform(0.5, 0.75)
            d = d * size * RND.uniform(1.1, 1.8)
            o = p + n * RND.uniform(0.022, 0.05)
            q = RND.choice(lf)
            q.bm.faces.new([q.bm.verts.new(v) for v in (o - d * 0.4, o + s + n * 0.012, o + d * 0.7, o - s + n * 0.012)])
    deco(host, 'wood_b', st)
    decal(deco(host, 'ivy', lf[0]))
    decal(deco(host, 'leaf', lf[1]))


# ===================================================================== rock, moat and bank =====================================================================
def isle(x, y):
    """How far (x, y) is from the middle of the crag to its edge (1 is the edge), and the factor that rounds its corners."""
    qx, qy = abs(x) / IX, abs(y - CY) / IY
    m = max(qx, qy)
    return m, m / max(1e-6, (qx ** 6 + qy ** 6) ** (1 / 6))


PADS = []    # where the rock is smooth, for a screw


def rock_warp(p):
    m, k = isle(p.x, p.y)
    w = soft((m - 0.72) / 0.26)
    t = (p.z - G1) / (IT - G1)
    s = 1 + (k - 1) * w + 0.035 * (1 - t) * w
    q = V(p.x * s, CY + (p.y - CY) * s, p.z)
    a = w * min([1.0] + [soft((q - c).length / 0.42) for c in PADS])
    d = V(p.x / IX, (p.y - CY) / IY, 0).normalized()
    j = noise.noise(V(p.x * 1.5, p.y * 1.5, p.z * 0.9)) * 0.13 + noise.noise(p * 4.2 + V(3, 7, 1)) * 0.075
    q += d * (j - 0.05) * a
    if t > 0.97 and m > 0.9:
        q.z -= (0.05 + 0.05 * abs(noise.noise(p * 3))) * min(1, (m - 0.9) / 0.1) * a
    elif 0.05 < t < 0.95:
        q.z += noise.noise(p * 3 + V(9, 1, 4)) * 0.05 * a
    return q


def edge_at(a):
    """The foot of the crag in direction a (degrees) from its middle, and the edge of the slice there."""
    d = pol(a)
    k = 1 / ((abs(d.x) / IX) ** 6 + (abs(d.y) / IY) ** 6) ** (1 / 6)
    y0, y1 = BANK - CY + 0.006, TY1 - CY
    r = min(TX / abs(d.x) if abs(d.x) > 1e-6 else 99, (y1 if d.y > 0 else -y0) / abs(d.y) if abs(d.y) > 1e-6 else 99)
    return V(0, CY, 0) + d * k * 0.985, V(0, CY, 0) + d * r


def bedrock():
    ym = -0.1
    for sx in (-1, 1):
        for s in (-1, 1):
            x0, x1 = (-TX, -0.003) if sx < 0 else (0.003, TX)
            y0, y1 = (TY0, ym - 0.003) if s < 0 else (ym + 0.003, TY1)
            b = part('bedrock', 'bedrock', bx(x0, x1, y0, y1, G0, G1, 0.42), bev=0.035)
            fy = TY0 if s < 0 else TY1
            for z0, z1, sd in ((0.5, 0.57, 0.0), (0.33, 0.38, 2.0)):
                st = Shape()
                for o, e, ln, n in ((V(x0, fy, 0), X, x1 - x0, Y * s), (V(sx * TX, y0, 0), Y, y1 - y0, X * sx)):
                    vs = []
                    N = round(ln / 0.15)
                    for k in range(N + 1):
                        p = o + e * (0.03 + (ln - 0.06) * k / N) + n * 0.004
                        q = p.x * 1.3 + p.y + sd
                        w = 0.03 * math.sin(q * 1.9) + 0.012 * math.sin(q * 6)
                        vs.append((st.bm.verts.new(p + Z * (z0 + w)), st.bm.verts.new(p + Z * (z1 + w * 0.6 + 0.01 * math.sin(q * 8)))))
                    for u, v in zip(vs, vs[1:]):
                        st.bm.faces.new((u[0], v[0], v[1], u[1]))
                decal(deco(b, 'bedrock_b', st))
            xm, yy = sx * TX / 2, (y0 + y1) / 2
            lump = Shape()   # stones in the underside
            for _ in range(9):
                r = RND.uniform(0.07, 0.2)
                p = V(RND.uniform(x0 + 0.3, x1 - 0.3), RND.uniform(y0 + 0.3, y1 - 0.3), G0 + 0.01)
                if all((p.xy - V(xm + dx, yy + dy, 0).xy).length > 0.55 for dx, dy in ((-0.95, -0.8), (0.95, 0.8), (0.95, -0.8))):
                    lump.blob(p, (r, r * 0.8, r * 0.35), seg=8, rings=5)
            deco(b, 'bedrock_b', lump)
            for dx, dy, mc in ((-0.95, -0.8, 0), (0.95, 0.8, 0), (0.95, -0.8, 0.5)):
                scr(b, V(xm + dx, yy + dy, G0), -Z, True, mc)
            scr(b, V(xm - 0.4 * sx, fy, 0.45), Y * s)
            scr(b, V(sx * TX, yy + 0.5 * s, 0.45), X * sx, min_cx=0.2)
            anchor(b, V(sx * 0.62, 0.4 if s > 0 else -0.4, G1), Z)


def bank():
    """The far side of the moat, with the road that leads to the drawbridge."""
    zt = 1.36
    for sx in (-1, 1):
        x0, x1 = (-TX, -0.003) if sx < 0 else (0.003, TX)
        f = Fine()
        f.px.box(V(x0, TY0, G1 + 0.008), V(x1, BANK, zt), 0)
        f.look(lambda q: q.box(V(x0, TY0, G1 + 0.008), V(x1, BANK, zt - 0.1), 0.02))
        b = part('bank', 'soil', f)
        nx, ny = 24, 8
        g = Shape()
        P = [[V(x0 + (x1 - x0) * i / nx, TY0 + (BANK - TY0) * j / ny, 0) for j in range(ny + 1)] for i in range(nx + 1)]
        for r in P:
            for p in r:
                e = min(p.y - TY0, BANK - p.y, TX - abs(p.x))
                p.z = zt - 0.008 + 0.008 * math.sin(p.x * 4) * math.sin(p.y * 5) - 0.055 * max(0, 1 - e / 0.12) ** 2
        K.slab_into(g.bm, P, [[V(p.x, p.y, zt - 0.115 - 0.03 * abs(math.sin(p.x * 3.7 + p.y * 9))) for p in r] for r in P])
        deco(b, 'grass', g)
        # stones and roots in the cut face
        rk = Shape()
        for _ in range(7):
            rk.blob(V(RND.uniform(x0 + 0.2, x1 - 0.2), TY0 + 0.005, RND.uniform(0.8, 1.15)), (RND.uniform(0.05, 0.11), 0.03, RND.uniform(0.03, 0.06)), seg=8, rings=5)
        for _ in range(2):
            rk.blob(V(sx * (TX - 0.005), RND.uniform(TY0 + 0.15, BANK - 0.15), RND.uniform(0.8, 1.15)), (0.03, RND.uniform(0.05, 0.1), RND.uniform(0.03, 0.06)), seg=8, rings=5)
        deco(b, 'rock_b', rk)
        pt = Shape()
        for i in range(5):
            y0, y1 = TY0 + 0.05 + 0.152 * i, TY0 + 0.05 + 0.152 * (i + 1)
            w0, w1 = 0.4 + 0.05 * math.sin(i * 2), 0.4 + 0.05 * math.sin(i * 2 + 2)
            pt.bm.faces.new([pt.bm.verts.new(V(x, y, zt + 0.004)) for x, y in (((0, y0), (w0, y0), (w1, y1), (0, y1)) if sx > 0 else ((-w0, y0), (0, y0), (0, y1), (-w1, y1)))])
        decal(deco(b, 'path', pt))
        tu, fl = Shape(), Shape()
        for _ in range(70):
            x, y = RND.uniform(x0 + 0.1, x1 - 0.1), RND.uniform(TY0 + 0.08, BANK - 0.06)
            if abs(x) < 0.55:
                continue
            for _ in range(3):
                h, an = RND.uniform(0.05, 0.13), RND.uniform(0, 6.28)
                p = V(x + RND.uniform(-0.03, 0.03), y + RND.uniform(-0.03, 0.03), zt - 0.02)
                w = V(-math.sin(an), math.cos(an), 0) * 0.012
                tu.bm.faces.new([tu.bm.verts.new(v) for v in (p - w, p + w, p + V(math.cos(an) * h * 0.4, math.sin(an) * h * 0.4, h))])
            if RND.random() < 0.2:
                fl.cyl(V(x, y, zt + 0.03), 0.024, 0.02, seg=6)
        decal(deco(b, 'grass_b', tu))
        deco(b, 'white', fl)
        for x, mc in ((sx * 1.0, 0), (sx * 2.75, 0.2)):
            scr(b, V(x, TY0, 1.02), -Y, not mc, mc)
        scr(b, V(sx * TX, (TY0 + BANK) / 2, 1.02), X * sx, min_cx=0.1)
        anchor(obj('bedrock' if sx < 0 else 'bedrock3'), V(sx * 1.9, -3.3, G1), Z)


def moat():
    cuts = (-90, 0, 90, 180, 270)
    for k in range(4):
        a0, a1 = cuts[k], cuts[k + 1]
        f = Fine()

        def ring(bm, n, m, wave):
            A = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
            c = min(range(1, n), key=lambda i: abs(A[i] - corner))
            A[c] = corner
            O, I = [], []
            for a in A:
                p, q = edge_at(a)
                if a in (a0, a1):   # a hair between two pieces of water
                    sh = pol(a0 + 90 if a == a0 else a1 - 90, 0.003)
                    p, q = p + sh, q + sh
                row = [p.lerp(q, j / m) for j in range(m + 1)]
                O.append([v + Z * (WT - 0.006 + (0.007 * math.sin(v.y * 5 + v.x * 2.4) + 0.005 * math.sin(v.x * 9 - v.y * 3) if wave else 0.006)) for v in row])
                I.append([v + Z * (G1 + 0.008) for v in row])
            K.slab_into(bm, O, I)
        corner = {0: math.degrees(math.atan2(BANK - CY, TX)), 1: math.degrees(math.atan2(TY1 - CY, TX)), 2: 180 - math.degrees(math.atan2(TY1 - CY, TX)), 3: 180 - math.degrees(math.atan2(BANK - CY, TX))}[k]
        ring(f.bm, 22, 3, True)
        ring(f.px.bm, 8, 1, False)
        w = part('moat', 'water', f)
        gl, ly, bl, rd = Shape(), Shape(), Shape(), Shape()
        for i in range(8):
            a = RND.uniform(a0 + 6, a1 - 6)
            p, q = edge_at(a)
            p = p.lerp(q, RND.uniform(0.35, 0.8))
            l, h, an = RND.uniform(0.09, 0.2), RND.uniform(0.012, 0.02), a * D2R + 1.57
            gl.bm.faces.new([gl.bm.verts.new(p + V(math.cos(an) * l * math.cos(t) - math.sin(an) * h * math.sin(t), math.sin(an) * l * math.cos(t) + math.cos(an) * h * math.sin(t), WT + 0.009)) for t in (j * math.pi / 5 for j in range(10))])
        base = {0: -30, 1: 60, 2: 128, 3: 212}[k]
        for i in range(4):
            p, q = edge_at(base + i * 4.5)
            p = p.lerp(q, 0.45 + 0.3 * (i % 2))
            r = RND.uniform(0.07, 0.11)
            t0 = RND.uniform(0, 6)
            ly.bm.faces.new([ly.bm.verts.new(p + Z * (WT + 0.012))] + [ly.bm.verts.new(p + V(r * math.cos(t0 + t), r * math.sin(t0 + t), WT + 0.013)) for t in (0.35 + j * (2 * math.pi - 0.7) / 11 for j in range(12))])
            if i == 1:
                bl.blob(p + Z * (WT + 0.04), (0.042, 0.042, 0.032), seg=8, rings=5)
        for _ in range(12):
            a = {0: -52, 1: 24, 2: 152, 3: 236}[k] + RND.gauss(0, 2.0)
            p, q = edge_at(a)
            p = p.lerp(q, RND.uniform(0.8, 0.95))
            h, an = RND.uniform(0.25, 0.5), RND.uniform(0, 6.28)
            tp = p + V(0.12 * h * math.cos(an), 0.12 * h * math.sin(an), WT + h)
            rd.tube([p + Z * (WT - 0.03), (p + Z * WT).lerp(tp, 0.55) , tp], [0.011, 0.009, 0.003], seg=4)
        decal(deco(w, 'water_b', gl))
        decal(deco(w, 'lily', ly))
        deco(w, 'flower', bl)
        deco(w, 'reed', rd)
        # screws in the cut face of the water
        z = 0.855
        if k == 0:
            scr(w, V(TX, -1.0, z), X, True)
        elif k == 1:
            scr(w, V(TX, 1.6, z), X, True)
            scr(w, V(2.35, TY1, z), Y, min_cx=0.2)
        elif k == 2:
            scr(w, V(-2.35, TY1, z), Y, True)
            scr(w, V(-TX, 1.6, z), -X, min_cx=0.2)
        else:
            scr(w, V(-TX, -1.0, z), -X, True)


def crag():
    x0, x1, y0, y1 = CAVE
    g = 0.003
    lo, hi = CY - IY, CY + IY
    zz = 1.3
    PADS.extend([V(-1.9, lo, zz), V(1.9, lo, zz), V(-IX, 0.1, zz), V(IX, 0.1, zz), V(-1.2, hi, zz), V(1.2, hi, zz), V(-IX, 1.75, zz), V(IX, 1.75, zz)])
    pieces = [('crag_front', (-IX, -g), (lo, y0 - g), -Y, -1.9), ('crag_front', (g, IX), (lo, y0 - g), -Y, 1.9),
              ('crag_side', (-IX, x0 - g), (y0 + g, y1 - g), -X, 0.1), ('crag_side', (x1 + g, IX), (y0 + g, y1 - g), X, 0.1),
              ('crag_back', (-IX, -g), (y1 + g, hi), Y, -1.2), ('crag_back', (g, IX), (y1 + g, hi), Y, 1.2)]
    for i, (nm, (a, b), (c, d), n, u) in enumerate(pieces):
        r = part(nm, 'rock', K.crag(Fine(), V(a, c, G1 + 0.008), V(b, d, IT), rock_warp, 0.23, 0.5))
        at = V(u, 0, zz) if abs(n.y) else V(0, u, zz)
        K.screw_on(r, at, n, True)
        if abs(n.y) and n.y > 0:
            K.screw_on(r, V(0, 1.75, zz), X * (-1 if u < 0 else 1))
        # moss and grass along the top, and pale veins
        gr = Shape()
        for _ in range(110):
            t = RND.uniform(0, 360)
            e, _q = edge_at(t)
            p = V(0, CY, 0).lerp(e, RND.uniform(0.9, 1.0))
            if not (a < p.x < b and c < p.y < d) or abs(p.x) < 0.6 and p.y < -1.5:
                continue
            h = K.hit(r, p + Z * 3, -Z)
            if h is None or h[0].z < 1.45:
                continue
            for _ in range(4):
                an, l = RND.uniform(0, 6.28), RND.uniform(0.05, 0.12)
                q = h[0] + V(RND.uniform(-0.05, 0.05), RND.uniform(-0.05, 0.05), -0.02)
                w = V(-math.sin(an), math.cos(an), 0) * 0.014
                gr.bm.faces.new([gr.bm.verts.new(v) for v in (q - w, q + w, q + V(math.cos(an) * l * 0.6, math.sin(an) * l * 0.6, l))])
        if gr.bm.faces:
            decal(deco(r, 'grass_b', gr))
        # flagstones on the part of the yard that lies on rock
        pv = [Shape(), Shape()]
        for ix in range(-7, 7):
            for iy in range(-6, 10):
                px, py = ix * 0.27 + (0.13 if iy % 2 else 0), iy * 0.25
                q0, q1 = V(max(a + 0.01, px + 0.008), max(c + 0.01, py + 0.008), 0), V(min(b - 0.01, px + 0.262), min(d - 0.01, py + 0.242), 0)
                m = (q0 + q1) / 2
                if q1.x - q0.x < 0.07 or q1.y - q0.y < 0.07 or abs(m.x) > 1.85 or not -1.8 < m.y < (1.44 if m.x > -0.6 else 0.8):
                    continue
                if m.y < -1.0 and abs(m.x) > 0.46:
                    continue
                Shape.box(pv[RND.random() < 0.3], V(q0.x, q0.y, IT - 0.02), V(q1.x, q1.y, IT + RND.uniform(0.004, 0.012)), 0)
        for m, q in zip(('stone_b', 'stone'), pv):
            if q.bm.faces:
                deco(r, m, q)


def cave():
    x0, x1, y0, y1 = CAVE
    # a heap of gold
    f = Fine()
    z0 = G1 + 0.006
    f.px.box(V(-1.25, -0.62, z0), V(1.25, 0.66, z0 + 0.17), 0)

    def heap(q):
        nx, ny = 26, 16
        P = []
        for i in range(nx + 1):
            r = []
            for j in range(ny + 1):
                u, v = -1 + 2 * i / nx, -1 + 2 * j / ny
                x, y = u * math.sqrt(1 - v * v / 2) * 1.36, 0.02 + v * math.sqrt(1 - u * u / 2) * 0.7
                e = 1 - max(abs(u), abs(v)) ** 3
                r.append(V(x, y, z0 + 0.01 + 0.17 * e + 0.03 * e * noise.noise(V(x * 4, y * 4, 1))))
            P.append(r)
        K.slab_into(q.bm, P, [[V(p.x, p.y, z0) for p in r] for r in P])
    f.look(heap)
    g = part('hoard', 'gold', f)
    cn, ga, gb = Shape(), Shape(), Shape()
    for _ in range(60):
        x, y = RND.uniform(-1.28, 1.28), RND.uniform(-0.6, 0.64)
        h = K.hit(g, V(x, y, 3), -Z)
        if h is None:
            continue
        n = (h[1] + V(RND.uniform(-0.5, 0.5), RND.uniform(-0.5, 0.5), 0.2)).normalized()
        cn.cyl(h[0] + n * 0.008, 0.04, 0.014, axis=n, seg=6, smooth=False)
    for q, k in ((ga, 6), (gb, 6)):
        for _ in range(k):
            x, y = RND.choice((-1, 1)) * RND.uniform(0.9, 1.2), RND.uniform(-0.45, 0.45)
            h = K.hit(g, V(x, y, 3), -Z)
            if h:
                q.cyl(h[0] + Z * 0.02, 0.035, 0.03, r2=0.018, seg=6, smooth=False).cyl(h[0] - Z * 0.012, 0.004, 0.035, r2=0.035, seg=6, smooth=False)
    deco(g, 'gold', cn)
    deco(g, 'gem_a', ga)
    deco(g, 'gem_b', gb)
    # a goblet and a crown that somebody lost
    gc = Shape().lathe([(0.05, 0), (0.02, 0.02), (0.015, 0.08), (0.05, 0.11), (0.055, 0.17)], V(1.06, -0.36, z0 + 0.1), seg=12)
    deco(g, 'gold', gc)
    anchor(g, V(-0.1, 0.05, z0 + 0.17), Z)
    scr(g, V(-1.02, -0.06, z0 + 0.17), Z)
    # the dragon, curled round itself like a cat
    zf = z0 + 0.178
    pts = []
    N = 30
    prof = K.Curve([(0, 0.022), (0.2, 0.06), (0.42, 0.15), (0.62, 0.2), (0.76, 0.165), (0.87, 0.1), (0.95, 0.085), (1.0, 0.08)])
    for i in range(N + 1):
        t = i / N
        a = (-62 + 345 * t) * D2R
        r = 0.86 - 0.32 * soft((t - 0.45) / 0.55)
        k = prof(t)[0]
        pts.append((V(math.cos(a) * r * 0.84 - 0.05, 0.05 + math.sin(a) * r * 0.55, zf + k * 0.92 + 0.10 * soft((t - 0.8) / 0.2)), k))
    f = Fine()
    f.px.box(V(-0.8, -0.44, zf), V(0.76, 0.54, zf + 0.36), 0)
    hd = pts[-1][0]
    dr = (pts[-1][0] - pts[-4][0]).normalized()
    dr = V(dr.x, dr.y, -0.12).normalized()
    sd = V(-dr.y, dr.x, 0).normalized()
    balls = [(p, k * 1.05) for p, k in pts] + [(hd + dr * 0.1, (0.105, 0.1, 0.085)), (hd + dr * 0.22 - Z * 0.02, (0.07, 0.066, 0.05)), (hd + dr * 0.3 - Z * 0.022, (0.058, 0.055, 0.042))]
    for s in (-1, 1):   # haunches and fore paws
        balls.append((pts[13][0] + V(-0.05, s * 0.13 - 0.02, -0.02), (0.14, 0.11, 0.11)))
        balls.append((pts[23][0] + V(0.09 * s, -0.13, -0.07), (0.08, 0.12, 0.05)))
    f.look(lambda q: K.blend(q, balls, 0.045))
    d = part('dragon', 'dragon', f)
    sp, hn, wg, ey = Shape(), Shape(), Shape(), Shape()
    for i in range(4, N):
        p, k = pts[i]
        e = (pts[min(N, i + 1)][0] - pts[i - 1][0]).normalized()
        o = p + Z * (k * 0.98)
        h = 0.05 + k * 0.42
        w = Z.cross(e).normalized() * 0.014
        sp.bm.verts.ensure_lookup_table()
        q = [o - e * h * 0.5 - w - Z * 0.02, o + e * h * 0.5 - w - Z * 0.02, o + e * h * 0.5 + w - Z * 0.02, o - e * h * 0.5 + w - Z * 0.02, o - e * h * 0.35 + Z * h]
        v = [sp.bm.verts.new(c) for c in q]
        for t in ((0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)):
            sp.bm.faces.new([v[c] for c in t])
    for s in (-1, 1):
        hn.tube([hd + dr * 0.04 + sd * s * 0.06 + Z * 0.06, hd - dr * 0.06 + sd * s * 0.1 + Z * 0.13, hd - dr * 0.17 + sd * s * 0.11 + Z * 0.15], [0.026, 0.018, 0.004], seg=7)
        ey.tube([hd + dr * (0.12 + 0.02 * j) + sd * s * (0.088 - 0.005 * j) + Z * (0.045 - 0.012 * math.sin(j * 1.57)) for j in range(3)], [0.007, 0.009, 0.006], seg=5)
        ey.blob(hd + dr * 0.345 + sd * s * 0.024 + Z * 0.004, (0.01, 0.01, 0.008), seg=6, rings=4)
        # a folded wing: four fingers with skin between them
        root = pts[21][0] + Z * 0.14 + (V(0.04, 0.02, 0) if s > 0 else V(0.0, -0.05, -0.02))
        tips = [root + V(x, y * (1 if s > 0 else 0.8), z) for x, y, z in ((0.16, 0.26, 0.05), (0.34, 0.24, -0.02), (0.5, 0.15, -0.08), (0.56, 0.02, -0.12))]
        if s < 0:
            tips = [root + V((t - root).x * 0.9, (t - root).y - 0.12, (t - root).z - 0.02) for t in tips]
        el = root + V(0.02, 0.1 * s, 0.09)
        for t in tips:
            hn_ = [root, el.lerp(t, 0.35) + Z * 0.035, t]
            wg.tube(hn_, [0.02, 0.014, 0.006], seg=5)
        for t0, t1 in zip(tips, tips[1:]):
            rows = [[root.lerp(t0, u) + Z * 0.05 * math.sin(math.pi * u) * 1.0, root.lerp((t0 + t1) / 2, u * 0.93) + Z * (0.05 * math.sin(math.pi * u) - 0.02 * u), root.lerp(t1, u) + Z * 0.05 * math.sin(math.pi * u)] for u in (0.02, 0.25, 0.5, 0.75, 1.0)]
            K.sheet(wg, rows, 0.008)
    deco(d, 'dragon_b', sp)
    deco(d, 'horn', hn)
    deco(d, 'wing', wg)
    deco(d, 'black', ey)
    scr(d, V(-0.02, 0.1, zf + 0.36), Z, True)
    # a treasure chest, too full to close
    c = V(1.36, 0.46, z0)
    f = Fine()
    f.px.box(c + V(-0.16, -0.24, 0), c + V(0.16, 0.24, 0.3), 0)
    f.look(lambda q: q.box(c + V(-0.15, -0.23, 0), c + V(0.15, 0.23, 0.2), 0.01))
    f.look(lambda q: q.prism([c + V(0.13, -0.23, 0.2), c + V(0.17, -0.23, 0.42), c + V(0.13, -0.23, 0.5), c + V(0.06, -0.23, 0.5), c + V(0.1, -0.23, 0.2)], Y * 0.46, 0.008))
    t = part('treasure', 'wood_b', f, 0.2)
    ir = Shape()
    for y in (-0.18, 0.18):
        sb(ir, -0.158, 0.158, y - 0.025, y + 0.025, -0.002, 0.206, 0, Matrix.Translation(c))
    sb(ir, -0.165, -0.14, -0.04, 0.04, 0.08, 0.17, 0, Matrix.Translation(c))
    deco(t, 'iron', ir)
    gd = Shape().blob(c + V(-0.01, 0, 0.19), (0.13, 0.21, 0.09), seg=14, rings=8)
    for _ in range(26):
        x, y = RND.uniform(-0.11, 0.09), RND.uniform(-0.18, 0.18)
        n = V(x * 4, y * 2, 1).normalized()
        gd.cyl(c + V(-0.01 + x, y, 0.19 + 0.09 * math.sqrt(max(0, 1 - (x / 0.13) ** 2 - (y / 0.21) ** 2))), 0.034, 0.012, axis=n, seg=8, smooth=False)
    deco(t, 'gold', gd)
    scr(t, c + V(-0.01, 0, 0.3), Z, True, 0.2)
    # the courtyard is the roof of the cave
    for sx in (-1, 1):
        a, b = (x0 + 0.003, -0.003) if sx < 0 else (0.003, x1 - 0.003)
        f = Fine()
        f.px.box(V(a, y0 + 0.003, IT - 0.15), V(b, y1 - 0.003, IT), 0)
        f.look(lambda q: q.box(V(a, y0 + 0.003, IT - 0.15), V(b, y1 - 0.003, IT - 0.012), 0))
        p = part('courtyard', 'stone_b', f)
        pv = [Shape(), Shape()]
        for iy in range(6):
            yy = y0 + (y1 - y0) * iy / 6
            x = a - (0.13 if iy % 2 else 0)
            while x < b - 0.02:
                w = RND.uniform(0.2, 0.34)
                q0, q1 = max(a, x) + 0.007, min(b, x + w) - 0.007
                x += w
                if q1 - q0 > 0.05:
                    Shape.box(pv[RND.random() < 0.35], V(q0, yy + 0.007, IT - 0.03), V(q1, yy + (y1 - y0) / 6 - 0.007, IT + RND.uniform(-0.002, 0.007)), 0)
        deco(p, 'stone', pv[0])
        deco(p, 'trim', pv[1])
        scr(p, V(sx * 0.62, -0.5, IT), Z)
        scr(p, V(sx * 1.05, 0.52, IT), Z, min_cx=0.15)


# ===================================================================== the towers =====================================================================
def drum(name, c, r, a, z0, z1, thick=0.15, batter=0.0, span=180, min_cx=0.0, skip=None, h=0.19):
    """Part of a round tower wall: a shell around c facing a degrees, with its stones. Returns the part and at(angle, z, d) -> (point, normal)."""
    def at(q, z, d=0.0):
        t = max(0.0, 1 - (z - z0) / 0.5) if batter else 0.0
        return c + pol(q, r + batter * t * t + d) + Z * z, pol(q)
    f = Fine()
    a0, a1 = a - span / 2 + 0.4, a + span / 2 - 0.4
    K.shell(f, lambda q, z: at(q, z)[0], lambda q, z: c + pol(q, r - thick) + Z * z, (a0, a1), (z0, z1), (14, 5 if batter else 1), (7, 3 if batter else 1))
    p = part(name, 'mortar', f, min_cx)
    sh = [Shape() for _ in STONES]
    K.round_slates(sh, lambda q, z: at(q / D2R, z), (a0 + 0.3) * D2R, (a1 - 0.3) * D2R, z0 + 0.004, z1 - 0.004, 0.34, h, 0.016, 0.016, (0.6, 0.24, 0.16), RND, skip=skip)
    for m, q in zip(STONES, sh):
        deco(p, m, q)
    return p, at


def round_slit(host, at, a, z, h=0.4):
    p, n = at(a, z)
    slit(host, frame(p, Z.cross(n), -n, Z), h)


def corbels(host, c, r0, r1, z0, z1, n, m='trim'):
    """Stepped brackets under something that sticks out."""
    q = Shape()
    for k in range(n):
        a = 360 * (k + 0.5) / n
        fr = frame(c, pol(a), pol(a + 90), Z)
        h = (z1 - z0) / 2
        sb(q, r0 - 0.02, r0 + (r1 - r0) * 0.55, -0.045, 0.045, z0, z0 + h + 0.004, 0, fr)
        sb(q, r0 - 0.02, r1 - 0.01, -0.045, 0.045, z0 + h, z1, 0, fr)
    deco(host, m, q)


def disc_floor(name, c, r, z, t=0.13, m='floor', min_cx=0.0):
    p = part(name, m, Fine().cyl(c + Z * (z + t / 2), r, t, seg=24), min_cx)
    j = Shape()
    for k in range(-3, 4):
        y = k * 0.13
        hw = math.sqrt(max(0, r * r - y * y)) - 0.01
        sb(j, c.x - hw, c.x + hw, c.y + y - 0.005, c.y + y + 0.005, z + t - 0.004, z + t + 0.003)
    decal(deco(p, 'wood_b', j))
    return p


def flag(host, p, h, s=1.0, turn=0.35, m='banner', m2='banner_b'):
    """A gilded pole with a pennant in the wind."""
    pl = Shape().tube([p, p + Z * h], [0.016, 0.012], seg=6).blob(p + Z * (h + 0.02), (0.035, 0.035, 0.035), seg=10, rings=6)
    deco(host, 'gold', pl)
    d = V(math.cos(turn), math.sin(turn), 0)
    w = V(-d.y, d.x, 0)
    L, H = 0.62 * s, 0.26 * s
    q, q2 = Shape(), Shape()

    def P(u, v):
        k = 1 - 0.75 * u
        return p + Z * (h - 0.05 - H / 2 + v * H / 2 * k - 0.04 * u) + d * (0.012 + L * u) + w * (0.05 * s * math.sin(u * 7.5) * u ** 0.5)
    K.sheet(q, [[P(i / 12, v) for v in (-1, -0.34)] for i in range(13)], 0.01)
    K.sheet(q, [[P(i / 12, v) for v in (0.34, 1)] for i in range(13)], 0.01)
    K.sheet(q2, [[P(i / 12, v) for v in (-0.34, 0.34)] for i in range(13)], 0.01)
    deco(host, m, q)
    deco(host, m2, q2)


def cone_roof(name, c, r, z0, z1, screws, w=0.22, h=0.175, flag_h=0.45, min_cx=0.0):
    """A pointed roof of slates. screws: (angle, how far up the slope, minCx)."""
    H, L = z1 - z0, math.hypot(r, z1 - z0)

    def at(a, v, d=0.0):
        k = v / L
        e = V(math.cos(a), math.sin(a), 0)
        n = (e * H + Z * r).normalized()
        return c + e * (r * (1 - k)) + Z * (z0 + H * k) + n * d, n
    f = Fine()
    f.px.cyl(c + Z * ((z0 + z1) / 2), r, H, r2=0.012, seg=16)
    f.look(lambda q: q.cyl(c + Z * ((z0 + z1) / 2), r - 0.006, H, r2=0.012, seg=28))
    p = part(name, 'roof_c', f, min_cx)
    sh = [Shape() for _ in ROOFS]
    K.round_slates(sh, at, 0, 2 * math.pi, 0.0, L - 0.2, w, h, 0.012, 0.012, (0.55, 0.27, 0.18), RND, lean=0.022)
    for m, q in zip(ROOFS, sh):
        deco(p, m, q)
    ld = Shape().cyl(at(0, L - 0.12)[0] * 0 + c + Z * (z1 - 0.11), 0.21 * r / H + 0.03, 0.26, r2=0.014, seg=12)
    ld.blob(c + Z * (z1 + 0.03), (0.05, 0.05, 0.05), seg=12, rings=8)
    deco(p, 'gold', ld)
    if flag_h:
        flag(p, c + Z * (z1 + 0.05), flag_h)
    for a, v, mc in screws:
        q, n = at(a * D2R, v * L, 0.02)
        scr(p, q, n, mc == min_cx, mc)
    return p


def crenels(c, r, z, n=8, w=26):
    """Battlements on a round tower: solid blocks between two radii, as a decoration."""
    q, cp = Shape(), Shape()
    for k in range(n):
        a = 360 * k / n + 22.5
        for sh, r0, r1, z0, z1, ww in ((q, r - 0.14, r, z, z + 0.24, w), (cp, r - 0.16, r + 0.02, z + 0.236, z + 0.285, w + 3)):
            O = [[c + pol(a + ww * (j / 3 - 0.5), r1) + Z * zz for zz in (z0, z1)] for j in range(4)]
            I = [[c + pol(a + ww * (j / 3 - 0.5), r0) + Z * zz for zz in (z0, z1)] for j in range(4)]
            K.slab_into(sh.bm, O, I, False)
    return q, cp


def hanging(name, p, n, w, h, host, z, min_cx=0.0):
    """A long banner on a pole, hanging from a wall at p (the middle of its top), over an anchor of host."""
    ex = Z.cross(n)
    fr = frame(p, ex, -n, Z)
    f = Fine()
    f.px.box(V(-w / 2, -0.155, -h * 0.86), V(w / 2, 0.012, 0), 0, fr)
    hem = lambda u: -h + (0.16 * abs(u) if h > 0.6 else 0.1 * abs(u))  # noqa: E731
    f.look(lambda q: K.sheet(q, [[fr @ V(u * w / 2, -0.1 - 0.022 * math.sin(u * 5 + 1) - 0.03 * (j / 8) * (1 - j / 8) * 4, hem(u) * j / 8) for j in range(8, -1, -1)] for u in (k / 5 - 1 for k in range(11))], 0.014))
    b = part(name, 'banner', f, min_cx)
    pl = Shape().cyl(fr @ V(0, -0.1, 0.01), 0.018, w + 0.12, axis=ex, seg=8)
    for s in (-1, 1):
        pl.blob(fr @ V(s * (w / 2 + 0.06), -0.1, 0.01), (0.03, 0.03, 0.03), seg=8, rings=6)
        bar(pl, fr @ V(s * w * 0.4, 0.02, 0.01), fr @ V(s * w * 0.4, -0.1, 0.01), 0.022)
    deco(b, 'gold', pl)
    em = Shape()
    K.sheet(em, [[fr @ V(u * w / 2 * 0.98, -0.113 - 0.022 * math.sin(u * 5 + 1) - 0.03 * (j / 8) * (1 - j / 8) * 4, hem(u) * j / 8) for j in (1.5, 0.7)] for u in (k / 5 - 1 for k in range(11))], 0.006)
    K.sheet(em, [[fr @ V(u * w / 2 * 0.98, -0.113 - 0.022 * math.sin(u * 5 + 1) - 0.03 * (j / 8) * (1 - j / 8) * 4, hem(u) * j / 8) for j in (6.9, 6.3)] for u in (k / 5 - 1 for k in range(11))], 0.006)
    # a little dragon's head as the sign of the house: a lozenge with a crown over it
    m = -h * 0.42 + 0.03
    em.prism([fr @ V(x, -0.152, m + y) for x, y in ((0, -0.1), (0.075, 0), (0, 0.1), (-0.075, 0))], n * 0.01)
    deco(b, 'banner_b', em)
    scr(b, fr @ V(0, -0.155, z), n, True, min_cx)
    anchor(host, fr @ V(0, 0, z), n, min_cx=0)
    return b


def person(name, coat, c, h, hat=None, min_cx=0.0, legs='wood_b', arms=((-0.17, -0.06, 0.4), (0.17, -0.06, 0.4)), turn=0.0, force=True, top=0.74):
    """A little person with one screw on the head, turned to look to turn degrees."""
    p = K.figure(B, name, coat, V(0, 0, 0), h, legs, arms, min_cx, half=(0.17, 0.165))
    if hat:
        hat(p, h / 0.72)
    scr(p, V(0, 0, top * h / 0.72), Z, force, min_cx)
    bpy.context.view_layer.update()
    p.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(turn * D2R, 4, 'Z') @ p.matrix_world
    bpy.context.view_layer.update()
    return p


def helmet(m='steel', plume=None):
    def f(p, k):
        s = Shape().blob(V(0, 0.005, 0.655) * k, (0.092 * k, 0.095 * k, 0.085 * k), seg=14, rings=8)
        s.cyl(V(0, 0, 0.665) * k, 0.108 * k, 0.018 * k, seg=16)
        deco(p, m, s)
        ch = Shape().blob(V(0, 0, 0.43) * k, (0.135 * k, 0.108 * k, 0.12 * k), seg=14, rings=8)
        deco(p, m, ch)
        if plume:
            deco(p, plume, Shape().tube([V(0, 0.05, 0.73) * k, V(0, 0.12, 0.78) * k, V(0, 0.2, 0.7) * k], [0.02 * k, 0.045 * k, 0.012 * k], seg=8))
    return f


def crown(m, robe=None, hair='hair', gown=False):
    def f(p, k):
        s = Shape()
        K.hoop(s, [(0.062 * k, 0.665 * k), (0.08 * k, 0.665 * k), (0.086 * k, 0.72 * k), (0.07 * k, 0.72 * k)], V(0, 0, 0), seg=16)
        for j in range(8):
            a = pol(j * 45, 0.08 * k)
            s.cyl(a + Z * 0.735 * k, 0.016 * k, 0.05 * k, r2=0.004 * k, seg=5)
        deco(p, m, s)
        h = Shape().blob(V(0, 0.03, 0.62) * k, (0.09 * k, 0.075 * k, 0.09 * k), seg=12, rings=8)
        if gown:
            h.blob(V(0, 0.065, 0.52) * k, (0.075 * k, 0.05 * k, 0.12 * k), seg=10, rings=8)
        else:
            h.blob(V(0, -0.062, 0.565) * k, (0.05 * k, 0.035 * k, 0.05 * k), seg=10, rings=6)
        deco(p, hair, h)
        if robe:
            r = Shape().lathe([(0.17 * k, 0.0), (0.155 * k, 0.12 * k), (0.12 * k, 0.32 * k), (0.115 * k, 0.4 * k)], V(0, 0, 0), seg=16)
            K.torus(r, V(0, 0, 0.5) * k, 0.085 * k, 0.03 * k, seg=16, ring=6)
            deco(p, robe, r)
    return f


def towers():
    # ----- front left: battlements, a guard on top, the armoury under his feet
    c = T1
    z1, z2 = 2.96, 4.0
    for a, ss in ((135, ((168, 2.3, 0), (200, 1.95, 0.2))), (-45, ((-112, 2.45, 0), (-60, 2.0, 0.3)))):
        p, at = drum('tower_wall', c, TR, a, W0, z1, batter=0.1)
        for q, z, mc in ss:
            o, n = at(q, z)
            scr(p, o + n * 0.012, n, not mc, mc)
        round_slit(p, at, 180 if a > 0 else -84, 2.62 if a > 0 else 1.98, 0.34)
        if a > 0:
            ivy(p, lambda u, z: at(150 + u * 90, z), ((0.0, 1.62, 2.8, 0.32), (0.42, 1.62, 2.3, 0.25)), 70)
        p, at = drum('tower_wall', c, TR, a, z1 + 0.006, z2)
        q, z = (190, 3.5) if a > 0 else (-90, 3.62)
        if a > 0:
            o, n = at(q, z)
            scr(p, o + n * 0.012, n, True)
            round_slit(p, at, 150, 3.5, 0.34)
        else:
            o, n = at(-100, 3.86)
            hanging('banner', o + n * 0.006, n, 0.38, 0.95, p, -0.36)
    f = disc_floor('tower_floor', c, 0.44, z1 + 0.01)
    zf = z1 + 0.148
    q = Fine()
    q.px.box(c + V(-0.24, -0.165, zf), c + V(0.24, 0.165, zf + 0.6), 0)

    def rack(s):
        for x in (-0.22, 0.22):
            s.box(c + V(x - 0.025, -0.02, zf), c + V(x + 0.025, 0.04, zf + 0.6), 0.006)
            s.box(c + V(x - 0.03, -0.1, zf), c + V(x + 0.03, 0.12, zf + 0.04), 0.006)
        for z in (0.24, 0.52):
            s.box(c + V(-0.24, -0.015, zf + z), c + V(0.24, 0.035, zf + z + 0.04), 0.006)
    q.look(rack)
    r = part('weapon_rack', 'wood', q)
    st, gr, sh = Shape(), Shape(), Shape()
    for x in (-0.13, 0.0, 0.13):
        o = c + V(x, -0.045, zf)
        if x:
            sb(st, -0.018, 0.018, -0.006, 0.006, 0.05, 0.42, 0.004, Matrix.Translation(o))
            sb(gr, -0.055, 0.055, -0.012, 0.012, 0.42, 0.445, 0.003, Matrix.Translation(o))
            sb(gr, -0.013, 0.013, -0.012, 0.012, 0.44, 0.53, 0.004, Matrix.Translation(o))
        else:
            gr.tube([o + Z * 0.04, o + Z * 0.62], [0.012, 0.012], seg=6)
            st.prism([o + V(-0.01, 0, 0.5), o + V(0.1, 0, 0.45), o + V(0.12, 0, 0.6), o + V(-0.01, 0, 0.58)], Y * 0.014)
    sh.cyl(c + V(0, 0.07, zf + 0.33), 0.15, 0.03, axis=Y, seg=18, bev=0.006)
    deco(r, 'steel', st)
    deco(r, 'gold', gr)
    deco(r, 'banner', sh)
    scr(r, c + V(0, 0.01, zf + 0.6), Z, True)
    anchor(f, c + V(0, 0, zf - 0.008), Z)
    # the platform on corbels, with the parapet
    zt = z2 + 0.006
    f = Fine()
    f.cyl(c + Z * (zt + 0.08), 0.75, 0.16, seg=28)
    K.hoop(f, [(0.6, 0.1), (0.75, 0.1), (0.75, 0.36), (0.6, 0.36)], c + Z * zt, seg=28, coarse=16)
    p = part('battlement', 'mortar', f)
    sh = [Shape() for _ in STONES]
    K.round_slates(sh, lambda a, z: (c + V(math.cos(a), math.sin(a), 0) * 0.75 + Z * z, V(math.cos(a), math.sin(a), 0)), 0, 2 * math.pi, zt + 0.01, zt + 0.35, 0.26, 0.17, 0.014, 0.014, (0.6, 0.24, 0.16), RND)
    for m, q in zip(STONES, sh):
        deco(p, m, q)
    corbels(p, c, 0.6, 0.75, z2 - 0.19, zt + 0.004, 16)
    q, cp = crenels(c, 0.75, zt + 0.355)
    deco(p, 'stone', q)
    deco(p, 'trim', cp)
    pv = Shape()
    for k in range(-3, 4):
        hw = math.sqrt(0.58 ** 2 - (k * 0.16) ** 2)
        sb(pv, c.x - hw, c.x + hw, c.y + k * 0.16 - 0.006, c.y + k * 0.16 + 0.006, zt + 0.156, zt + 0.162)
    decal(deco(p, 'stone_b', pv))
    scr(p, c + V(-0.38, 0.05, zt + 0.16), Z, True)
    scr(p, c + V(0.38, 0.12, zt + 0.16), Z, min_cx=0.2)
    anchor(p, c + V(0, 0, zt + 0.16), Z)
    g = person('guard', 'banner', c + Z * (zt + 0.166), 0.7, helmet(), turn=-20)
    hb = Shape().tube([c + V(0.17, -0.1, zt + 0.17), c + V(0.17, -0.1, zt + 1.1)], [0.013, 0.013], seg=6)
    deco(g, 'wood', hb)
    hs = Shape()
    o = c + V(0.17, -0.1, zt + 1.02)
    hs.prism([o + V(0.0, 0, -0.06), o + V(0.11, 0, -0.1), o + V(0.13, 0, 0.05), o + V(0.0, 0, 0.03)], Y * 0.016)
    hs.cyl(o + Z * 0.14, 0.022, 0.16, r2=0.002, seg=6)
    deco(g, 'steel', hs)

    # ----- front right: a pointed roof, and the dungeon at the foot
    c = T2
    z2 = 4.12
    for a, ss in ((45, ((15, 2.35, 0), (-18, 1.95, 0.2))), (-135, ((-64, 2.4, 0), (-108, 2.0, 0.3)))):
        p, at = drum('tower_wall', c, TR, a, W0, z1, batter=0.1)
        for q, z, mc in ss:
            o, n = at(q, z)
            scr(p, o + n * 0.012, n, not mc, mc)
        if a > 0:
            round_slit(p, at, -14, 2.62, 0.3)
        else:   # the dungeon's barred window
            o, n = at(-86, 2.02)
            fr = frame(o, Z.cross(n), -n, Z)
            fm, bk, br = Shape(), Shape(), Shape()
            for x0, x1, zz0, zz1 in ((-0.15, -0.1, -0.12, 0.12), (0.1, 0.15, -0.12, 0.12), (-0.15, 0.15, 0.1, 0.16), (-0.17, 0.17, -0.17, -0.11)):
                sb(fm, x0, x1, -0.05, 0.02, zz0, zz1, 0.006, fr)
            sb(bk, -0.11, 0.11, -0.026, 0.01, -0.12, 0.12, 0, fr)
            for x in (-0.05, 0, 0.05):
                sb(br, x - 0.008, x + 0.008, -0.044, -0.028, -0.12, 0.12, 0, fr)
            deco(p, 'trim', fm)
            deco(p, 'black', bk)
            deco(p, 'iron', br)
        p, at = drum('tower_wall', c, TR, a, z1 + 0.006, z2)
        if a > 0:
            o, n = at(12, 3.55)
            scr(p, o + n * 0.012, n, True)
            round_slit(p, at, -20, 3.5, 0.34)
        else:
            o, n = at(-80, 3.86)
            hanging('banner', o + n * 0.006, n, 0.38, 0.95, p, -0.36, 0.1)
    f = disc_floor('tower_floor', c, 0.44, z1 + 0.01)
    scr(f, c + V(0.0, 0.2, z1 + 0.14), Z)
    # barrels of oil and a coil of rope, under the roof
    q = Fine()
    o = c + V(-0.02, -0.16, z1 + 0.148)
    q.px.cyl(o + Z * 0.16, 0.18, 0.32, seg=10)
    q.look(lambda s: s.lathe([(0.13, 0), (0.155, 0.1), (0.155, 0.22), (0.13, 0.32)], o, seg=16))
    b = part('barrel', 'wood', q, 0.15)
    hp = Shape()
    for z, r_ in ((0.05, 0.147), (0.27, 0.147)):
        K.hoop(hp, [(r_ - 0.012, -0.014), (r_ + 0.006, -0.014), (r_ + 0.006, 0.014), (r_ - 0.012, 0.014)], o + Z * z, seg=16)
    deco(b, 'iron', hp)
    scr(b, o + Z * 0.32, Z, True, 0.15)
    anchor(f, o - Z * 0.008, Z, 0.15)
    cone_roof('tower_roof', c, 0.82, z2 + 0.008, 5.85, ((-35, 0.3, 0), (60, 0.36, 0.1)))
    # the prisoner on the straw, chained to the wall
    o = c + V(0.0, -0.02, W0)
    q = Fine()
    q.px.cyl(o + Z * 0.075, 0.42, 0.15, seg=14)
    q.look(lambda s: s.lathe([(0.42, 0.0), (0.42, 0.06), (0.36, 0.11), (0.2, 0.14), (0.02, 0.15)], o, seg=20))
    s = part('straw', 'straw', q)
    bl = Shape()
    for _ in range(60):
        a, r_ = RND.uniform(0, 360), RND.uniform(0.05, 0.4)
        p0 = o + pol(a, r_) + Z * (0.14 - 0.06 * (r_ / 0.42) ** 2)
        e = pol(RND.uniform(0, 360), RND.uniform(0.05, 0.1)) + Z * RND.uniform(-0.01, 0.03)
        bar(bl, p0 - e, p0 + e, 0.01, 0.006)
    deco(s, 'straw', bl)
    anchor(s, o + V(0, 0.0, 0.15), Z)

    def rags(p, k):
        h = Shape().blob(V(0, 0.02, 0.64) * k, (0.095 * k, 0.09 * k, 0.085 * k), seg=12, rings=8).blob(V(0, -0.055, 0.55) * k, (0.06 * k, 0.045 * k, 0.08 * k), seg=10, rings=7)
        deco(p, 'beard', h)
        ch = Shape()
        for j in range(7):
            K.torus(ch, V(0.15 + 0.012 * j, 0.0, 0.36 - 0.05 * j) * k, 0.018, 0.006, axis=X if j % 2 else Y, seg=8, ring=4)
        deco(p, 'iron', ch)
    person('prisoner', 'tunic', o + Z * 0.156, 0.62, rags, legs='skin', turn=-10)
    anchor(obj('crag_front2'), V(c.x, c.y, IT), Z)

    # ----- back right: the wizard's tower, with a wide room at the top
    c = T3
    z2, z3 = 4.14, 5.24
    for a, ss in ((-45, ((18, 2.3, 0), (-22, 1.95, 0.25))), (135, ((66, 2.3, 0), (104, 1.95, 0.25)))):
        p, at = drum('tower_wall', c, TR, a, W0, z1, batter=0.1)
        for q, z, mc in ss:
            o, n = at(q, z)
            scr(p, o + n * 0.012, n, not mc, mc)
        round_slit(p, at, -2 if a < 0 else 86, 2.62, 0.34)
        p, at = drum('tower_wall', c, TR, a, z1 + 0.006, z2)
        for q, z, mc in (((6, 3.4, 0), (-28, 3.72, 0.3)) if a < 0 else ((84, 3.4, 0),)):
            o, n = at(q, z)
            scr(p, o + n * 0.012, n, not mc, mc)
        if a > 0:
            ivy(p, lambda u, z: at(100 + u * 90, z), ((0.0, 3.0, 3.95, 0.3),), 60)
        # the study: timber and plaster, on corbels
        f = Fine()
        R = 0.74
        a0, a1 = a - 89.5, a + 89.5
        K.shell(f, lambda q, z: c + pol(q, R) + Z * z, lambda q, z: c + pol(q, R - 0.13) + Z * z, (a0, a1), (z2 + 0.15, z3), (14, 3), (7, 1))
        p = part('study_wall', 'plaster', f)
        tb, gl = Shape(), Shape()
        for zz, h in ((z2 + 0.19, 0.08), (z3 - 0.04, 0.08), (z2 + 0.44, 0.05)):
            K.slab_into(tb.bm, [[c + pol(a0 + (a1 - a0) * j / 14, R + 0.025) + Z * z for z in (zz - h / 2, zz + h / 2)] for j in range(15)], [[c + pol(a0 + (a1 - a0) * j / 14, R - 0.01) + Z * z for z in (zz - h / 2, zz + h / 2)] for j in range(15)])
        for k in range(5):
            q = a0 + 3 + (a1 - a0 - 6) * k / 4
            fr = frame(c, pol(q), pol(q + 90), Z)
            sb(tb, R - 0.01, R + 0.03, -0.035, 0.035, z2 + 0.16, z3 - 0.01, 0.005, fr)
            if k < 4 and k != (1 if a < 0 else 2):
                q += (a1 - a0 - 6) / 8
                fr = frame(c, pol(q), pol(q + 90), Z)
                sb(gl, R - 0.03, R + 0.006, -0.11, 0.11, z2 + 0.48, z3 - 0.1, 0, fr)
                sb(tb, R, R + 0.02, -0.008, 0.008, z2 + 0.48, z3 - 0.1, 0, fr)
                sb(tb, R, R + 0.02, -0.11, 0.11, z2 + 0.65, z2 + 0.666, 0, fr)
        deco(p, 'timber', tb)
        deco(p, 'lit', gl)
        q = a0 + 3 + (a1 - a0 - 6) * (3 if a < 0 else 5) / 8
        n = pol(q)
        scr(p, c + n * R + Z * (z2 + 0.66), n, True)
    f = Fine().cyl(c + Z * (z2 + 0.076), 0.76, 0.14, seg=28)
    p = part('study_floor', 'timber', f)
    corbels(p, c, 0.6, 0.76, z2 - 0.17, z2 + 0.01, 14, 'timber')
    zf = z2 + 0.146
    scr(p, c + V(-0.05, -0.4, zf), Z)
    o = c + V(-0.2, 0.12, zf + 0.008)

    def wizard(p_, k):
        h = Shape().cyl(V(0, 0, 0.68) * k, 0.15 * k, 0.016 * k, seg=18).cyl(V(0.0, 0.0, 0.8) * k, 0.09 * k, 0.24 * k, r2=0.03 * k, seg=14)
        h.lathe([(0.17 * k, 0.0), (0.15 * k, 0.15 * k), (0.115 * k, 0.36 * k)], V(0, 0, 0), seg=16)
        deco(p_, 'robe', h)
        b_ = Shape().blob(V(0, -0.075, 0.5) * k, (0.055 * k, 0.035 * k, 0.12 * k), seg=10, rings=8).blob(V(0, 0.04, 0.6) * k, (0.085 * k, 0.06 * k, 0.09 * k), seg=10, rings=8)
        deco(p_, 'beard', b_)
        s = Shape()
        for x, z in ((-0.05, 0.74), (0.045, 0.8), (0.0, 0.86), (-0.08, 0.2), (0.09, 0.27), (0.02, 0.12)):
            y = -0.075 if z > 0.6 else -0.155
            s.cyl(V(x, y + abs(x) * 0.4 + (z > 0.6) * (z - 0.7) * 0.22, z) * k, 0.018 * k, 0.012, axis=Y, seg=5, smooth=False)
        deco(p_, 'gold', s)
    w = person('wizard', 'robe', o, 0.6, wizard, turn=30, top=0.92)
    anchor(p, o - Z * 0.008, Z)
    # his cauldron on the fire
    o = c + V(0.3, -0.18, zf + 0.006)
    q = Fine()
    q.px.box(o + V(-0.17, -0.17, 0), o + V(0.17, 0.17, 0.33), 0)
    q.look(lambda s: s.lathe([(0.04, 0.09), (0.12, 0.12), (0.16, 0.2), (0.145, 0.28), (0.165, 0.32), (0.14, 0.32), (0.13, 0.27)], o, seg=20))
    k_ = part('cauldron', 'iron', q, 0.1)
    lg = Shape()
    for j in range(3):
        lg.tube([o + pol(j * 120, 0.1) + Z * 0.14, o + pol(j * 120, 0.14)], [0.018, 0.014], seg=6)
        bar(lg, o + pol(j * 120 + 60, 0.12) + Z * 0.025, o - pol(j * 120 + 60, 0.03) + Z * 0.04, 0.035)
    deco(k_, 'wood_b', lg)
    deco(k_, 'fire', Shape().cyl(o + Z * 0.07, 0.05, 0.08, r2=0.01, seg=7))
    br = Shape().cyl(o + Z * 0.28, 0.135, 0.02, seg=18)
    for x, y, r_ in ((0.04, 0.03, 0.035), (-0.05, -0.02, 0.045), (0.0, -0.07, 0.025), (0.07, -0.05, 0.02)):
        br.blob(o + V(x, y, 0.295), (r_, r_, r_ * 0.8), seg=8, rings=6)
    deco(k_, 'leaf_b', br)
    scr(k_, o + Z * 0.33, Z, True, 0.1)
    anchor(p, o - Z * 0.006, Z, 0.1)
    cone_roof('tower_roof', c, 0.98, z3 + 0.008, 7.05, ((-20, 0.28, 0), (75, 0.36, 0.1), (20, 0.62, 0.4)))


# ===================================================================== the gate =====================================================================
def gate():
    c = 0.0
    y0, y1 = -1.62, -1.44
    # the arch
    f = Fine()
    aw, ah, ztop = 0.68, 0.95, 3.0
    f.px.box(V(-0.495, y0, W0), V(-aw / 2, y1, ztop), 0).box(V(aw / 2, y0, W0), V(0.495, y1, ztop), 0).box(V(-0.48, y0 + 0.004, W0 + ah - 0.08), V(0.48, y1 - 0.004, ztop - 0.004), 0)
    out = arch(aw, ah)

    def front(q, ya, yb):
        L = [(-0.495, 0.0)] + [(x, z) for x, z in reversed(out[2:])][::-1]
        pts = [(-0.495, 0), (-aw / 2, 0)] + [(x, z) for x, z in out[:1:-1]] + [(aw / 2, 0), (0.495, 0), (0.495, ztop - W0), (-0.495, ztop - W0)]
        q.prism([V(x, ya, W0 + z) for x, z in pts], Y * (yb - ya))
    f.look(lambda q: front(q, y0, y1))
    g = part('gate_front', 'mortar', f)
    sk = lambda a, b, z, d: b > -aw / 2 - 0.1 and a < aw / 2 + 0.1 and z < W0 + ah + 0.04 - 0.35 * max(0, min(abs(a), abs(b)) if a * b > 0 else 0)  # noqa: E731
    stones(g, flat(V(0, y0, 0), X), 0.495, W0, ztop, 0.28, 0.165, sk)
    vs = Shape()
    ring = [(aw / 2, 0.0), (aw / 2, 0.19), (aw / 2, 0.38)] + [(x, z) for x, z in out[2:]] + [(-aw / 2, 0.38), (-aw / 2, 0.19), (-aw / 2, 0.0)]
    for (xa, za), (xb, zb) in zip(ring, ring[1:]):
        a, b = V(xa, y0, W0 + za), V(xb, y0, W0 + zb)
        e = (b - a)
        o = V(-e.z, 0, e.x).normalized() * -1
        if o.dot((a + b) / 2 - V(0, y0, W0 + 0.4)) < 0 and abs(o.x) > 0.3 or o.z < -0.3:
            o = -o
        e = e.normalized() * 0.005
        vs.prism([a + e, b - e, b - e + o * 0.11, a + e + o * 0.11], -Y * 0.04)
    deco(g, 'trim', vs)
    coat(g, V(0, y0, 2.76))
    # the back of the passage: a thick arch, held from above
    f = Fine()
    b0, b1 = -1.2, -0.87
    f.px.box(V(-0.495, b0, W0), V(-aw / 2, b1, ztop), 0).box(V(aw / 2, b0, W0), V(0.495, b1, ztop), 0).box(V(-0.48, b0 + 0.004, W0 + ah - 0.08), V(0.48, b1 - 0.004, ztop - 0.004), 0)
    f.look(lambda q: front(q, b0, b1))
    b = part('gate_back', 'mortar', f)
    stones(b, flat(V(0, b1, 0), -X), 0.495, W0, ztop, 0.28, 0.165, sk)
    for x, mc in ((-0.28, 0), (0.28, 0.2)):
        anchor(b, V(x, (b0 + b1) / 2, ztop), Z, mc)
    # the two turrets with their roofs
    for s in (-1, 1):
        t = V(s * 0.86, -1.6, 0)
        r = 0.355
        zt = 3.78
        f = Fine()
        f.px.cyl(t + Z * ((W0 + zt) / 2), r, zt - W0, seg=16)
        f.look(lambda q: q.lathe([(r + 0.07, W0), (r + 0.03, W0 + 0.14), (r, W0 + 0.3), (r, zt)], t, seg=24))
        p = part('gate_turret', 'mortar', f)
        sh = [Shape() for _ in STONES]

        def at(a, z, d=0.0):
            k = max(0.0, 1 - (z - W0) / 0.3)
            return t + V(math.cos(a), math.sin(a), 0) * (r + 0.07 * k * k + d) + Z * z, V(math.cos(a), math.sin(a), 0)
        lo, hi = ((-200, 12) if s < 0 else (-192, 20))
        K.round_slates(sh, at, lo * D2R, hi * D2R, W0 + 0.004, zt - 0.004, 0.28, 0.165, 0.016, 0.016, (0.6, 0.24, 0.16), RND)
        for m, q in zip(STONES, sh):
            deco(p, m, q)
        md = Shape()
        K.hoop(md, [(r - 0.01, -0.03), (r + 0.045, -0.02), (r + 0.045, 0.03), (r - 0.01, 0.04)], t + Z * 3.03, seg=24)
        K.hoop(md, [(r - 0.01, -0.05), (r + 0.05, -0.0), (r + 0.05, 0.05), (r - 0.01, 0.05)], t + Z * (zt - 0.052), seg=24)
        deco(p, 'trim', md)
        for z, a in ((2.05, -90), (3.4, -90 + s * 24)):
            o, n = at(a * D2R, z)
            slit(p, frame(o, Z.cross(n), -n, Z), 0.3)
        for a, z, mc in ((-90 + s * 8, 2.62, 0), (-90 + s * 52, 2.3, 0.25), (-90 + s * 60, 3.4, 0.5)):
            o, n = at(a * D2R, z)
            scr(p, o + n * 0.012, n, not mc, mc)
        # a torch by the gate
        o, n = at((-90 - s * 26) * D2R, 2.18)
        tc = Shape().tube([o, o + n * 0.09 + Z * 0.02, o + n * 0.12 + Z * 0.16], [0.012, 0.014, 0.024], seg=6)
        deco(p, 'iron', tc)
        deco(p, 'fire', Shape().blob(o + n * 0.12 + Z * 0.21, (0.032, 0.032, 0.06), seg=8, rings=6).cyl(o + n * 0.12 + Z * 0.28, 0.02, 0.06, r2=0.002, seg=6))
        cone_roof('turret_roof', t, 0.5, zt + 0.008, 4.92, ((-90 + s * 25, 0.34, 0),), 0.18, 0.15, 0.0)
    # the portcullis, half up
    f = Fine()
    yp = -1.33
    f.px.box(V(-0.42, yp - 0.05, 2.08), V(0.42, yp + 0.05, 2.96), 0)

    def grid(q):
        for k in range(7):
            x = -0.39 + 0.13 * k
            sb(q, x - 0.018, x + 0.018, yp - 0.03, yp + 0.03, 2.1, 2.96, 0.005)
            q.cyl(V(x, yp, 2.07), 0.003, 0.08, r2=0.025, seg=4)
        for k in range(6):
            z = 2.2 + 0.14 * k
            sb(q, -0.42, 0.42, yp - 0.036, yp + 0.022, z - 0.018, z + 0.018, 0.005)
    f.look(grid)
    p = part('portcullis', 'iron', f)
    pd = Shape()
    sb(pd, -0.1, 0.1, yp - 0.05, yp + 0.03, 2.2, 2.4, 0.008)
    deco(p, 'iron', pd)
    scr(p, V(0, yp - 0.05, 2.3), -Y, True)
    # the drawbridge, with chains to the turrets
    a, b = V(0, -2.0, 1.6), V(0, -3.08, 1.45)
    d = (b - a).normalized()
    fr = frame(a, X, d, X.cross(d))
    if fr.to_3x3().determinant() < 0 or (fr.to_3x3() @ Z).z < 0:
        fr = frame(a, -X, d, (-X).cross(d))
    L = (b - a).length
    f = Fine()
    f.px.box(V(-0.46, 0, -0.07), V(0.46, L, 0.07), 0, fr)
    f.look(lambda q: [sb(q, -0.46 + 0.0, 0.46, L * k / 9 + 0.006, L * (k + 1) / 9 - 0.006, 0.0, 0.07 - RND.uniform(0, 0.008), 0.008, fr) for k in range(9)])
    p = part('drawbridge', 'wood', f)
    bm, ir = Shape(), Shape()
    for x in (-0.38, 0.38):
        sb(bm, x - 0.05, x + 0.05, 0.0, L, -0.08, 0.004, 0.008, fr)
        sb(ir, x - 0.03, x + 0.03, 0.01, L - 0.01, 0.066, 0.08, 0, fr)
    deco(p, 'wood_b', bm)
    for s in (-1, 1):
        p0 = fr @ V(s * 0.42, L * 0.82, 0.08)
        sx = 1 if p0.x > 0 else -1
        p1 = V(sx * 0.6, -1.86, 2.86)
        n = 13
        for k in range(n):
            t = (k + 0.5) / n
            q = p0.lerp(p1, t) - Z * 0.12 * math.sin(math.pi * t)
            q1 = p0.lerp(p1, t + 0.02) - Z * 0.12 * math.sin(math.pi * (t + 0.02))
            e = (q1 - q).normalized()
            w = e.cross(X).normalized()
            K.torus(ir, q, 0.058, 0.012, axis=X if k % 2 else w, seg=8, ring=4)
    deco(p, 'iron', ir)
    anchor(p, fr @ V(0.0, 0.72, 0.068), fr.to_3x3() @ Z)
    # over the passage: a floor, the winch and its keeper, in a timbered room
    zf = ztop + 0.008
    p = part('gate_floor', 'floor', bx(-0.5, 0.5, y0 + 0.004, b1, zf, zf + 0.135, 0.3), bev=0.01)
    zf += 0.142
    q = Fine()
    o = V(0.0, -1.435, zf)
    q.px.box(o + V(-0.27, -0.16, 0), o + V(0.27, 0.16, 0.34), 0)

    def winch(s):
        for x in (-0.24, 0.24):
            s.prism([o + V(x - 0.02, -0.12, 0), o + V(x - 0.02, 0.12, 0), o + V(x - 0.02, 0.03, 0.3), o + V(x - 0.02, -0.03, 0.3)], X * 0.04)
        s.cyl(o + Z * 0.23, 0.065, 0.5, axis=X, seg=14)
    q.look(winch)
    w = part('winch', 'wood_b', q)
    ch, sp = Shape(), Shape()
    for k in range(9):
        K.torus(ch, o + V(-0.12 + 0.03 * k, 0, 0.23), 0.072, 0.012, axis=V(1, 0.15, 0), seg=12, ring=5)
    for k in range(2):
        a = 40 + 90 * k
        v = V(0, math.cos(a * D2R), math.sin(a * D2R)) * 0.17
        bar(sp, o + V(0.285, 0, 0.23) - v, o + V(0.285, 0, 0.23) + v, 0.024)
    deco(w, 'iron', ch)
    deco(w, 'wood', sp)
    scr(w, o + V(-0.16, 0, 0.34), Z, True)
    anchor(p, o + V(0.1, 0, -0.007), Z)
    person('gatekeeper', 'tunic', V(0.08, -1.1, zf), 0.52, helmet('iron'), 0.25, turn=0)
    anchor(p, V(0.08, -1.1, zf - 0.007), Z, 0.25)
    zc, ze = zf - 0.006, 3.8
    yb = -0.83
    f = Fine()
    xh, yf = 0.46, -1.7
    for r_ in ((-xh, xh, yf, yf + 0.1), (-xh, xh, yb - 0.1, yb)):
        f.px.box(V(r_[0], r_[2], zc), V(r_[1], r_[3], ze), 0)
    for s in (-1, 1):
        f.px.box(V(min(s * xh, s * (xh - 0.1)) + (0.002 if s < 0 else 0), yf + 0.05, zc + 0.002), V(max(s * xh, s * (xh - 0.1)) - (0.002 if s > 0 else 0), yb - 0.05, ze - 0.002), 0)

    def chamber(q):
        for r_ in ((-xh, xh, yf, yf + 0.1), (-xh, xh, yb - 0.1, yb), (-xh, -xh + 0.1, yf + 0.1, yb - 0.1), (xh - 0.1, xh, yf + 0.1, yb - 0.1)):
            q.box(V(r_[0], r_[2], zc), V(r_[1], r_[3], ze), 0)
        for y in (yf, yb - 0.1):
            q.prism([V(-xh, y, ze - 0.001), V(xh, y, ze - 0.001), V(0, y, ze + 0.62)], Y * 0.1)
    f.look(chamber)
    p = part('gate_chamber', 'plaster', f)
    tb, gl = Shape(), Shape()
    for y, s in ((yf, -1), (yb, 1)):
        fr = frame(V(0, y, 0), X, Y, Z)
        d0, d1 = (-0.03, 0.02) if s < 0 else (-0.02, 0.03)
        for x in (-xh + 0.035, xh - 0.035):
            sb(tb, x - 0.04, x + 0.04, d0, d1, zc, ze + 0.02, 0.005, fr)
        for z in (zc + 0.04, ze - 0.02):
            sb(tb, -xh, xh, d0, d1, z - 0.04, z + 0.04, 0.005, fr)
        for sx in (-1, 1):
            bar(tb, V(sx * xh, y + s * 0.006, ze), V(0, y + s * 0.006, ze + 0.6), 0.05, 0.06, side=Y)
            bar(tb, V(sx * (xh - 0.06), y + s * 0.004, zc + 0.06), V(sx * 0.2, y + s * 0.004, ze - 0.05), 0.045, 0.05, side=Y)
        sb(tb, -0.03, 0.03, d0, d1, ze, ze + 0.5, 0.005, fr)
        for x in (-0.12, 0.12):
            sb(gl, x - 0.055, x + 0.055, d0 * 0.6 if s < 0 else -0.01, 0.01 if s < 0 else d1 * 0.6, ze + 0.06, ze + 0.24, 0, fr)
    deco(p, 'timber', tb)
    deco(p, 'lit', gl)
    scr(p, V(0.0, yf - 0.012, 3.82), -Y, True)
    # its roof, gable to the front
    f = Fine()
    rx, rz0, rz1 = 0.6, 3.66, 4.56
    ry0, ry1 = yf - 0.14, yb + 0.12
    L = math.hypot(rx, rz1 - rz0)
    f.px.prism([V(-rx, ry0, rz0), V(rx, ry0, rz0), V(0, ry0, rz1)], Y * (ry1 - ry0))

    def slopes(q):
        n0 = V(rz1 - rz0, 0, rx).normalized()
        for s in (-1, 1):
            n = V(s * n0.x, 0, n0.z)
            q.prism([V(s * rx, ry0, rz0), V(0, ry0, rz1), V(0, ry0, rz1) - Z * 0.09, V(s * rx, ry0, rz0) - n * 0.05], Y * (ry1 - ry0))
    f.look(slopes)
    p = part('gate_roof', 'roof_c', f)
    gable_slates(p, rx, rz0, rz1, ry0, ry1, 0.0, L)
    for s, mc in ((1, 0), (-1, 0.2)):
        n = V(s * (rz1 - rz0), 0, rx).normalized()
        q = V(s * rx * 0.5, (ry0 + ry1) / 2, (rz0 + rz1) / 2)
        scr(p, q + n * 0.02, n, not mc, mc)
    rd = Shape()
    rd.cyl(V(0, (ry0 + ry1) / 2, rz1 - 0.005), 0.04, ry1 - ry0 + 0.04, axis=Y, seg=8)
    for y in (ry0, ry1):
        rd.cyl(V(0, y, rz1 + 0.09), 0.03, 0.2, r2=0.004, seg=8).blob(V(0, y, rz1 + 0.06), (0.04, 0.04, 0.04), seg=8, rings=6)
    deco(p, 'gold', rd)


def gable_slates(host, rx, z0, z1, y0, y1, xm, L, sides=(-1, 1)):
    """Slates on both slopes of a roof whose ridge runs along y."""
    sh = [Shape() for _ in ROOFS]
    ym, hw = (y0 + y1) / 2, (y1 - y0) / 2
    for s in sides:
        n = V(s * (z1 - z0), 0, rx).normalized()
        K.slates(sh, lambda u, v: (V(xm + s * rx * (1 - v / L), ym + u, z0 + (z1 - z0) * v / L), n), lambda v: hw, 0.0, L - 0.02, 0.18, 0.15, 0.012, 0.012, (0.55, 0.27, 0.18), RND, lean=0.02)
    for m, q in zip(ROOFS, sh):
        deco(host, m, q)


def coat(host, c):
    """The coat of arms over the gate: a shield with a dragon's wing and three stars."""
    f = Fine()
    out = [(-0.2, 0.17), (0.2, 0.17), (0.2, -0.03), (0.13, -0.15), (0, -0.23), (-0.13, -0.15), (-0.2, -0.03)]
    f.px.box(c + V(-0.18, -0.16, -0.17), c + V(0.18, 0.0, 0.17), 0)
    f.look(lambda q: q.prism([c + V(x, 0, z) for x, z in out], -Y * 0.15, 0.014))
    p = part('coat_of_arms', 'banner', f)
    g = Shape()
    q = [c + V(x * 0.95, -0.15, z * 0.95) for x, z in out]
    for a, b in zip(q, q[1:] + q[:1]):
        bar(g, a, b, 0.028, 0.022, side=Y)
    # a dragon with its wing up
    g.tube([c + V(x, -0.156, z) for x, z in ((-0.12, -0.09), (-0.06, -0.13), (0.0, -0.09), (0.0, -0.02), (-0.03, 0.04), (0.0, 0.1), (0.06, 0.1))], [0.006, 0.014, 0.024, 0.03, 0.022, 0.018, 0.012], seg=6)
    g.prism([c + V(x, -0.15, z) for x, z in ((0.0, 0.0), (0.05, 0.05), (0.14, 0.07), (0.12, 0.0), (0.13, -0.06), (0.07, -0.05), (0.04, -0.1))], -Y * 0.016)
    deco(p, 'banner_b', g)
    scr(p, c + V(0, -0.16, 0.0), -Y, True)
    anchor(host, c, -Y)


# ===================================================================== the curtain walls =====================================================================
def curtain():
    t = 0.32
    # each wall: outer face (origin, direction), half its length; the caps carry the walk behind the battlements
    left = (V(-2.21, 0.11, 0), -Y, 0.735)
    right = (V(2.21, 0.42, 0), Y, 1.035)
    for nm, (o, ex, hw), ub in (('left', left, 0.28), ('right', right, 0.35)):
        fr = wall_frame(o, ex)
        n = ex.cross(Z)
        f = Fine()
        f.px.box(V(-hw, 0, W0), V(hw, t, WH), 0, fr)
        f.look(lambda q: q.box(V(-hw, 0.0, W0), V(hw, t, WH), 0, fr))
        w = part('curtain', 'mortar', f)
        stones(w, flat(o, ex), hw, W0, WH)
        stones(w, flat(o - n * t, -ex), hw, W0 + 0.01, WH, 0.42, 0.2)
        pl = Shape()
        pl.prism([fr @ V(-hw, 0.0, W0), fr @ V(-hw, -0.07, W0), fr @ V(-hw, -0.07, W0 + 0.12), fr @ V(-hw, 0, W0 + 0.2)], ex * 2 * hw)
        deco(w, 'trim', pl)
        for u, z, mc in (((-0.42, 2.35, 0), (0.79 if nm == 'right' else 9, 1.95, 0), (-0.76 if nm == 'right' else 9, 2.55, 0.3))):
            if u < 5:
                scr(w, fr @ V(u, -0.012, z), n, not mc, mc)
        us = (-0.18,) if nm == 'left' else (-0.2, 0.86)
        for u in us:
            slit(w, fr @ Matrix.Translation(V(u, 0, 2.38)), 0.42)
        if nm == 'right':
            ivy(w, lambda u, z: flat(o, ex)(u, z), ((-0.72, 1.62, 2.3, 0.3), (-0.95, 1.62, 2.6, 0.2)), 80)
        # a buttress over one of its screws
        f = Fine()
        f.px.box(V(ub - 0.19, -0.3, W0), V(ub + 0.19, -0.004, 2.45), 0, fr)
        f.look(lambda q: q.prism([fr @ V(ub - 0.17, y, z) for y, z in ((-0.004, W0), (-0.36, W0), (-0.33, W0 + 0.2), (-0.26, W0 + 0.28), (-0.24, 2.3), (-0.004, 2.62))], ex * 0.34))
        b = part('buttress', 'mortar', f)
        fo = o + ex * ub + n * 0.245
        stones(b, flat(fo, ex), 0.17, W0 + 0.29, 2.3, 0.2, 0.15)
        cp = Shape().prism([fr @ V(ub - 0.19, y, z) for y, z in ((0.0, 2.6), (-0.27, 2.26), (-0.27, 2.32), (0.0, 2.68))], ex * 0.38)
        cp.prism([fr @ V(ub - 0.19, y, z) for y, z in ((-0.24, W0 + 0.3), (-0.37, W0 + 0.18), (-0.37, W0 + 0.24), (-0.24, W0 + 0.36))], ex * 0.38)
        deco(b, 'trim', cp)
        scr(b, fr @ V(ub, -0.3 + 0.045, 2.0), n, True)
        anchor(w, fr @ V(ub, 0, 2.0), n)
        cap(o, ex, hw, 'wall_walk', ((-0.36, 0), (0.42 if nm == 'left' else 0.62, 0.2)), w, 5 if nm == 'left' else 7)
        if nm == 'right':   # wooden stairs up to the walk
            s = Shape()
            for k in range(8):
                u = 0.98 - 0.125 * k
                z = W0 + (k + 1) * (WH - W0) / 8.4
                sb(s, u - 0.075, u + 0.075, t + 0.02, t + 0.34, z - 0.03, z, 0, fr)
            for y in (t + 0.04, t + 0.32):
                bar(s, fr @ V(1.05, y, W0 + 0.03), fr @ V(0.04, y, WH - 0.1), 0.04, 0.08, side=n)
            deco(w, 'wood', s)
    for s in (-1, 1):
        o, hw = V(s * 0.985, -1.24, 0), 0.475
        f = Fine()
        f.px.box(V(o.x - hw, o.y, W0), V(o.x + hw, o.y + t, WH), 0)
        f.look(lambda q: q.box(V(o.x - hw, o.y, W0), V(o.x + hw, o.y + t, WH), 0))
        w = part('curtain_front', 'mortar', f)
        stones(w, flat(o, X), hw, W0, WH)
        stones(w, flat(o + Y * t, -X), hw, W0 + 0.01, WH, 0.42, 0.2)
        anchor(w, V(o.x, o.y + t / 2, WH), Z)
        cap(o, X, hw, 'wall_walk', ((0.12 * s, 0),), None, 3)


def cap(o, ex, hw, name, us, host, n):
    """The top of a wall: a walk with battlements along the outside."""
    fr = wall_frame(o, ex)
    m = ex.cross(Z)
    z = WH + 0.006
    f = Fine().box(V(-hw, -0.07, z), V(hw, 0.5, z + 0.15), 0, fr, step=0.4)
    c = part(name, 'stone', f, bev=0.012)
    ld = Shape()
    sb(ld, -hw, hw, -0.09, 0.09, z + 0.146, z + 0.2, 0.008, fr)
    for k in range(int(2 * hw / 0.24)):
        u = -hw + 0.12 + 0.24 * k
        sb(ld, u - 0.04, u + 0.04, -0.06, 0.0, z - 0.1, z + 0.01, 0, fr)
    deco(c, 'trim', ld)
    jn = Shape()
    for k in range(1, int(2 * hw / 0.25)):
        sb(jn, -hw + 0.25 * k - 0.006, -hw + 0.25 * k + 0.006, 0.09, 0.5, z + 0.147, z + 0.153, 0, fr)
    decal(deco(c, 'mortar', jn))
    merlons(c, fr @ V(-hw, 0, 0), fr @ V(hw, 0, 0), z + 0.19, 0.14, n, 0.2, 0.2, d=-0.075)
    for u, mc in us:
        scr(c, fr @ V(u, 0.3, z + 0.15), Z, not mc, mc)
    if host:
        for u, mc in ((-hw + 0.3, 0), (hw - 0.3, 0.4)):
            anchor(host, fr @ V(u, 0.16, WH), Z, mc)


# ===================================================================== the keep =====================================================================
def keep():
    t = 0.16
    H = KH
    sides = {'front': (V(KC.x, KC.y - H, 0), X, H), 'right': (V(KC.x + H, KC.y, 0), Y, H - t - 0.004), 'back': (V(KC.x, KC.y + H, 0), -X, H), 'left': (V(KC.x - H, KC.y, 0), -Y, H - t - 0.004)}
    # where the screws are: (u, z, minCx)
    spots = {(0, 'front'): ((0.64, 2.45, 0), (0.12, 2.95, 0.2)), (0, 'right'): ((-0.555, 2.88, 0),), (0, 'back'): ((-0.4, 2.3, 0), (0.45, 2.7, 0.1)), (0, 'left'): ((-0.35, 2.4, 0), (0.4, 1.95, 0.2)),
             (1, 'front'): ((-0.6, 3.7, 0), (0.62, 4.5, 0.15)), (1, 'right'): ((-0.5, 4.55, 0), (0.25, 4.6, 0.3)), (1, 'back'): ((0.55, 3.7, 0), (-0.55, 4.5, 0.2)), (1, 'left'): ((0.5, 3.7, 0), (-0.5, 4.5, 0.3))}
    for k in range(2):
        z0, z1 = KZ[k] + (0.006 if k else 0), KZ[k + 1]
        for nm, (o, ex, hw) in sides.items():
            fr = wall_frame(o, ex)
            n = ex.cross(Z)
            w = part('keep_wall', 'mortar', Fine().box(V(-hw, 0, z0), V(hw, t, z1), 0, fr, step=0.5))
            hs = []
            if (k, nm) == (0, 'front'):
                hs = [(-0.1, 0.1, z0, z0 + 0.8)]
            if (k, nm) == (0, 'right'):   # the hall stands against this one
                hs = [(-0.27, 1, z0, z1)]
            stones(w, flat(o, ex), hw, z0, z1, 0.36, 0.183, hole(*hs) if hs else None)
            if nm in ('front', 'back'):
                quoins(w, o, ex, hw, z0, z1)
            for u, z, mc in spots[k, nm]:
                scr(w, fr @ V(u, -0.012, z), n, not mc, mc)
            if k == 0 and nm == 'left':
                ivy(w, flat(o, ex), ((-0.1, 1.62, 3.1, 0.35), (0.25, 1.62, 2.5, 0.3)), 80)
            if k == 0 and nm in ('left', 'back'):
                slit(w, fr @ Matrix.Translation(V(0.05 if nm == 'back' else -0.72, 0, 2.55)), 0.4)
            if k == 1 and nm != 'right':
                lancet('keep_window', w, fr @ Matrix.Translation(V(0, 0, 3.72)), 0.44, 0.78, True, 0.0 if nm == 'front' else 0.1)
            if k == 1 and nm == 'right':
                slit(w, fr @ Matrix.Translation(V(-0.1, 0, 4.42)), 0.36)
            if k == 0 and nm == 'front':
                keep_door(w, o)
            if k == 1:   # a string course at the seam
                st = Shape()
                sb(st, -hw - (0.04 if nm in ('front', 'back') else 0), hw + (0.04 if nm in ('front', 'back') else 0), -0.045, 0.01, z0, z0 + 0.09, 0.012, fr)
                deco(w, 'trim', st)
    ih = KH - t - 0.012
    floors = []
    for nm, z0, m in (('kitchen_floor', W0, 'stone_b'), ('bedroom_floor', KZ[1] - 0.004, 'floor'), ('attic_floor', KZ[2] - 0.006, 'floor')):
        p = part(nm, m, bx(KC.x - ih, KC.x + ih, KC.y - ih, KC.y + ih, z0, z0 + 0.14, 0.4), bev=0.01)
        j = Shape()
        for q in range(1, 9):
            y = KC.y - ih + 2 * ih * q / 9
            sb(j, KC.x - ih + 0.01, KC.x + ih - 0.01, y - 0.005, y + 0.005, z0 + 0.137, z0 + 0.143)
        decal(deco(p, 'wood_b' if m == 'floor' else 'mortar', j))
        floors.append((p, z0 + 0.14))
    kitchen(*floors[0])
    bedroom(*floors[1])
    attic(*floors[2])
    # the parapet on corbels, in two halves
    zp = KZ[2] + 0.006
    R, r = KH + 0.1, KH - 0.1
    for s in (-1, 1):   # front and left, back and right
        f = Fine()
        c = KC
        g = 0.004
        if s < 0:
            boxes = ((c.x - R, c.x + R, c.y - R, c.y - r), (c.x - R + 0.002, c.x - r, c.y - r - 0.05, c.y + r - g))
        else:
            boxes = ((c.x - R, c.x + R, c.y + r, c.y + R), (c.x + r, c.x + R - 0.002, c.y - r + g, c.y + r + 0.05))
        for i, b in enumerate(boxes):
            f.px.box(V(b[0], b[2], zp + 0.002 * i), V(b[1], b[3], zp + 0.36 - 0.002 * i), 0)
            f.look(lambda q: q.box(V(b[0], b[2], zp + 0.002 * i), V(b[1], b[3], zp + 0.36 - 0.002 * i), 0))
        p = part('keep_parapet', 'mortar', f)
        cb = Shape()
        for (o, ex, n, hw) in ((V(c.x, c.y + s * R, 0), X * -s, Y * s, R), (V(c.x + s * R, c.y, 0), Y * s, X * s, r)):
            fr = wall_frame(o, ex)
            stones(p, flat(o, ex), hw, zp + 0.01, zp + 0.35, 0.28, 0.17)
            nn = 7
            for q in range(nn):
                u = -hw + 0.07 + (2 * hw - 0.14) * q / (nn - 1)
                sb(cb, u - 0.045, u + 0.045, 0.03, 0.14, zp - 0.16, zp + 0.003, 0, fr)
                sb(cb, u - 0.045, u + 0.045, -0.0, 0.14, zp - 0.08, zp + 0.003, 0, fr)
            merlons(p, fr @ V(-hw, 0, 0), fr @ V(hw, 0, 0), zp + 0.35, 0.16, 5, 0.23, 0.22)
        for e in (-1, 1):   # the ends of the long side, round the corner
            stones(p, flat(V(c.x + e * R, c.y + s * (R + r) / 2, 0), Y * e), (R - r) / 2, zp + 0.01, zp + 0.35, 0.2, 0.17)
        deco(p, 'trim', cb)
        for (q, n, mc) in ((V(c.x - 0.45 * s, c.y + s * R, zp + 0.18), Y * s, 0), (V(c.x + s * R, c.y - 0.2 * s, zp + 0.18), X * s, 0.2)):
            scr(p, q + n * 0.012, n, not mc, mc)
    # the steep roof: four slopes and the finial
    zr0, zr1, a = zp + 0.17, 7.15, KH - 0.135
    for k in range(4):
        n0 = pol(-90 + 90 * k)
        e = Z.cross(n0)
        n = (n0 * (zr1 - zr0) + Z * a).normalized()
        L = math.hypot(a, zr1 - zr0)

        def surf(u, v, d=0.0):
            q = v / L
            return KC + n0 * (a * (1 - q)) + e * u + Z * (zr0 + (zr1 - zr0) * q) + n * d, n
        top = L * 0.93
        half = lambda v: a * (1 - v / L) - 0.004  # noqa: E731
        f = Fine()
        for sh in (f.px, f.bm):
            q = Shape() if sh is f.bm else sh
            d_ = -0.13
            O = [[surf(s * half(v), v)[0] for v in (0, top)] for s in (-1, 1)]
            I = [[surf(s * (half(v) - 0.09), v, d_)[0] if half(v) > 0.1 else surf(s * 0.004, v, d_ * 0.5)[0] for v in (0, top)] for s in (-1, 1)]
            K.slab_into(q.bm if isinstance(q, Shape) else q, O, I, False)
            if sh is f.bm:
                me = bpy.data.meshes.new('tmp')
                q.bm.to_mesh(me)
                q.bm.free()
                f.bm.from_mesh(me)
                bpy.data.meshes.remove(me)
        p = part('keep_roof', 'roof_c', f)
        sh = [Shape() for _ in ROOFS]
        K.slates(sh, surf, half, 0.0, top, 0.22, 0.17, 0.012, 0.012, (0.55, 0.27, 0.18), RND, lean=0.02)
        for m, q in zip(ROOFS, sh):
            deco(p, m, q)
        hp = Shape()
        bar(hp, surf(-a, 0, 0.02)[0], surf(-a * 0.07, top, 0.02)[0], 0.05, 0.04, side=n)
        deco(p, 'trim', hp)
        for v, u, mc in ((0.62, 0.0, 0), (1.3, 0.0, 0.25)):
            q, _ = surf(u, v, 0.02)
            scr(p, q, n, not mc, mc)
    o = KC + Z * (zr0 + (zr1 - zr0) * 0.9)
    f = Fine()
    f.px.cyl(o + Z * 0.14, 0.19, 0.28, r2=0.1, seg=10)
    f.look(lambda q: q.cyl(o + Z * 0.1, 0.19, 0.2, r2=0.06, seg=4, smooth=False).lathe([(0.055, 0.15), (0.09, 0.2), (0.09, 0.25), (0.04, 0.31), (0.02, 0.42), (0.012, 0.5)], o, seg=12))
    p = part('finial', 'gold', f)
    flag(p, o + Z * 0.45, 0.62, 1.25)
    scr(p, o + pol(-60, 0.145) + Z * 0.14, (pol(-60) * 0.28 + Z * 0.09).normalized(), True)


def keep_door(host, o):
    fr = wall_frame(o + X * 0.0, X)
    f = Fine()
    w, h = 0.5, 0.86
    f.px.box(V(-w / 2, -0.16, W0 + 0.002), V(w / 2, -0.002, W0 + h), 0, fr)
    f.look(lambda q: q.prism([fr @ V(x, -0.002, W0 + z) for x, z in arch(w, h)], -Y * 0.12, 0.01))
    d = part('keep_door', 'wood', f)
    fm, ir, jn = Shape(), Shape(), Shape()
    ring = [(w / 2, 0.0), (w / 2, 0.25)] + [(x, z) for x, z in arch(w, h)[2:]] + [(-w / 2, 0.25), (-w / 2, 0.0)]
    for (xa, za), (xb, zb) in zip(ring, ring[1:]):
        a, b = fr @ V(xa, -0.075, W0 + za), fr @ V(xb, -0.075, W0 + zb)
        bar(fm, a, b, 0.15, 0.1, side=Y)
    for x in (-0.14, -0.05, 0.05, 0.14):
        sb(jn, x - 0.005, x + 0.005, -0.125, -0.12, W0 + 0.02, W0 + 0.7, 0, fr)
    for z in (0.14, 0.62):
        sb(ir, -0.21, 0.17, -0.134, -0.118, W0 + z - 0.02, W0 + z + 0.02, 0, fr)
    K.torus(ir, fr @ V(0.15, -0.14, W0 + 0.34), 0.035, 0.009, axis=Y, seg=12, ring=5)
    deco(d, 'trim', fm)
    decal(deco(d, 'black', jn))
    deco(d, 'iron', ir)
    scr(d, fr @ V(0, -0.16 + 0.035, W0 + 0.38), -Y, True)
    anchor(host, fr @ V(0, 0, W0 + 0.38), -Y)


def kitchen(fl, z):
    z += 0.008
    # a hearth with a pot and a ham
    c = KC + V(-0.28, 0.48, z)
    f = Fine()
    f.px.box(c + V(-0.4, -0.2, 0), c + V(0.4, 0.24, 1.3), 0)

    def hearth(q):
        q.box(c + V(-0.4, -0.2, 0), c + V(0.4, 0.24, 0.1), 0.01)
        for s in (-1, 1):
            q.box(c + V(s * 0.33 - 0.07, -0.16, 0.08), c + V(s * 0.33 + 0.07, 0.24, 0.62), 0.01)
        q.box(c + V(-0.38, 0.17, 0.08), c + V(0.38, 0.24, 0.7), 0)
        q.box(c + V(-0.42, -0.2, 0.58), c + V(0.42, 0.24, 0.7), 0.014)
        r0, r1 = [c + V(x, y, 0.69) for x, y in ((-0.38, -0.17), (0.38, -0.17), (0.38, 0.24), (-0.38, 0.24))], [c + V(x, y, 1.3) for x, y in ((-0.16, 0.02), (0.16, 0.02), (0.16, 0.24), (-0.16, 0.24))]
        a, b = [q.bm.verts.new(v) for v in r0], [q.bm.verts.new(v) for v in r1]
        q.bm.faces.new(a)
        q.bm.faces.new(b)
        for i in range(4):
            q.bm.faces.new((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]))
    f.look(hearth)
    h = part('hearth', 'stone', f)
    lg, fi, pt = Shape(), Shape(), Shape()
    for a in (20, -25, 80):
        e = pol(a, 0.16)
        lg.cyl(c + V(0, 0.02, 0.14), 0.03, 0.34, axis=e, seg=7)
    for x, y, r in ((0, 0, 0.09), (-0.09, 0.03, 0.06), (0.08, 0.02, 0.065)):
        fi.cyl(c + V(x, y, 0.15 + r), r * 0.6, r * 2, r2=0.006, seg=7)
    pt.lathe([(0.05, 0.3), (0.1, 0.32), (0.12, 0.39), (0.1, 0.46), (0.115, 0.47)], c, seg=14)
    pt.tube([c + V(0, 0, 0.46), c + V(0, 0, 0.6)], [0.008, 0.008], seg=5)
    deco(h, 'wood_b', lg)
    deco(h, 'fire', fi)
    deco(h, 'iron', pt)
    scr(h, c + V(0, 0.12, 1.3), Z, True)
    anchor(fl, c + V(0, 0, -0.008), Z)
    # the table with a pie, cheese and bread
    c = KC + V(0.42, 0.05, z)
    f = Fine()
    f.px.box(c + V(-0.24, -0.4, 0.0), c + V(0.24, 0.4, 0.42), 0)
    f.look(lambda q: q.box(c + V(-0.25, -0.42, 0.35), c + V(0.25, 0.42, 0.41), 0.01))
    f.look(lambda q: [q.box(c + V(x - 0.03, y - 0.03, 0), c + V(x + 0.03, y + 0.03, 0.36), 0.006) for x in (-0.18, 0.18) for y in (-0.34, 0.34)])
    t = part('kitchen_table', 'wood', f)
    bd, ch, pl = Shape(), Shape(), Shape()
    bd.blob(c + V(0.05, -0.28, 0.46), (0.08, 0.12, 0.05), seg=12, rings=7).blob(c + V(-0.12, -0.24, 0.45), (0.06, 0.09, 0.045), seg=12, rings=7)
    bd.lathe([(0.09, 0.41), (0.11, 0.46), (0.1, 0.475), (0.02, 0.49)], c + V(0.04, 0.28, 0), seg=16)
    ch.cyl(c + V(-0.13, 0.17, 0.445), 0.075, 0.07, seg=14)
    pl.cyl(c + V(-0.14, 0.33, 0.44), 0.035, 0.07, r2=0.045, seg=10)
    deco(t, 'bread', bd)
    deco(t, 'gold', ch)
    deco(t, 'steel', pl)
    scr(t, c + V(0.0, 0.0, 0.412), Z)
    anchor(fl, c + V(0, 0, -0.008), Z)

    def cook(p, k):
        a = Shape().blob(V(0, -0.045, 0.32) * k, (0.115 * k, 0.085 * k, 0.17 * k), seg=14, rings=9)
        deco(p, 'apron', a)
        deco(p, 'white', Shape().cyl(V(0, 0, 0.7) * k, 0.082 * k, 0.05 * k, seg=14).blob(V(0, 0, 0.76) * k, (0.11 * k, 0.11 * k, 0.06 * k), seg=14, rings=8))
        deco(p, 'wood', Shape().tube([V(0.18, -0.1, 0.42) * k, V(0.2, -0.16, 0.24) * k], [0.01, 0.012], seg=6).blob(V(0.2, -0.17, 0.21) * k, (0.03, 0.02, 0.035), seg=8, rings=5))
    person('cook', 'gown', KC + V(-0.28, -0.32, z), 0.66, cook, turn=15, top=0.82)
    anchor(fl, KC + V(-0.28, -0.32, z - 0.008), Z)


def bedroom(fl, z):
    z += 0.008
    # a four-poster with somebody asleep in it
    c = KC + V(-0.26, 0.12, z)
    f = Fine()
    f.px.box(c + V(-0.36, -0.52, 0), c + V(0.36, 0.54, 0.34), 0)
    f.look(lambda q: q.box(c + V(-0.36, -0.52, 0.08), c + V(0.36, 0.54, 0.22), 0.012))
    f.look(lambda q: [q.lathe([(0.035, 0), (0.035, 0.24), (0.02, 0.27), (0.024, 0.6), (0.018, 1.02), (0.034, 1.05), (0.01, 1.12)], c + V(x, y, 0), seg=10) for x in (-0.34, 0.34) for y in (-0.5, 0.52)])
    f.look(lambda q: q.box(c + V(-0.34, 0.5, 0.2), c + V(0.34, 0.55, 0.66), 0.01))
    b = part('four_poster', 'wood_b', f)
    ma = Shape().box(c + V(-0.32, -0.48, 0.2), c + V(0.32, 0.5, 0.33), 0.03)
    deco(b, 'linen', ma)
    qu = Fine()
    qu.px.box(c + V(-0.33, -0.5, 0.345), c + V(0.33, 0.2, 0.52), 0)

    def quilt(q):
        n, m = 14, 16
        P = []
        for i in range(n + 1):
            r = []
            for j in range(m + 1):
                x, y = -0.37 + 0.74 * i / n, -0.52 + 0.74 * j / m
                e = max(0, abs(x) - 0.31) / 0.06
                hump = 0.13 * math.exp(-((x + 0.02) / 0.15) ** 2) * soft((y + 0.5) / 0.14)
                r.append(c + V(max(-0.345, min(0.345, x)), y, 0.375 + hump - 0.14 * e + 0.007 * math.sin(i * 1.57 + 0.8) * math.sin(j * 1.57)))
            P.append(r)
        K.sheet(q, P, 0.02)
    qu.look(quilt)
    s = part('princess', 'quilt', qu)
    pw = Shape()
    K.pillow(pw, c + V(0, 0.36, 0.38), (0.5, 0.24, 0.13), n=10)
    deco(b, 'white', pw)
    hr = Shape().blob(c + V(-0.02, 0.31, 0.46), (0.085, 0.085, 0.07), seg=12, rings=8)
    for s_ in (-1, 1):
        hr.tube([c + V(-0.02 + s_ * 0.06, 0.3, 0.45), c + V(-0.02 + s_ * 0.13, 0.24, 0.45), c + V(-0.02 + s_ * 0.13, 0.12, 0.45)], [0.03, 0.028, 0.012], seg=7)
    deco(s, 'hair', hr)
    deco(s, 'skin', Shape().blob(c + V(-0.02, 0.27, 0.475), (0.066, 0.068, 0.062), seg=12, rings=8))
    deco(s, 'linen', Shape().box(c + V(-0.33, 0.13, 0.37), c + V(0.33, 0.21, 0.42), 0.015).blob(c + V(-0.02, 0.17, 0.42), (0.14, 0.05, 0.06), seg=12, rings=6))
    scr(s, c + V(0, -0.18, 0.52), Z, True)
    anchor(b, c + V(0, -0.18, 0.34), Z)
    anchor(fl, c + V(0, 0, -0.008), Z)
    # curtain rails and curtains
    cu = Shape()
    for x in (-0.34, 0.34):
        bar(cu, c + V(x, -0.5, 1.03), c + V(x, 0.52, 1.03), 0.03)
    for y in (-0.5, 0.52):
        bar(cu, c + V(-0.34, y, 1.03), c + V(0.34, y, 1.03), 0.03)
    deco(b, 'wood_b', cu)
    ct = Shape()
    for x in (-0.34, 0.34):
        K.sheet(ct, [[c + V(x + 0.025 * math.sin(i * 1.6), 0.5 - 0.022 * i, zz) for zz in (0.24, 0.6, 1.02)] for i in range(12)], 0.01)
    deco(b, 'banner', ct)
    # a chest with a candle on it
    c = KC + V(0.5, 0.42, z)
    f = Fine()
    f.px.box(c + V(-0.2, -0.24, 0), c + V(0.2, 0.24, 0.3), 0)
    f.look(lambda q: q.box(c + V(-0.18, -0.24, 0), c + V(0.18, 0.24, 0.21), 0.01))
    f.look(lambda q: q.prism([c + V(x, -0.24, zz) for x, zz in ((-0.18, 0.215), (0.18, 0.215), (0.17, 0.27), (0.1, 0.305), (-0.1, 0.305), (-0.17, 0.27))], Y * 0.48, 0.008))
    p = part('chest', 'wood', f, 0.1)
    ir = Shape()
    for y in (-0.16, 0.16):
        sb(ir, -0.187, 0.187, y - 0.02, y + 0.02, 0, 0.215, 0, Matrix.Translation(c))
        ir.prism([c + V(x, y - 0.02, zz) for x, zz in ((-0.187, 0.215), (0.187, 0.215), (0.176, 0.275), (0.103, 0.312), (-0.103, 0.312), (-0.176, 0.275))], Y * 0.04)
    deco(p, 'iron', ir)
    scr(p, c + V(0, 0, 0.305), Z, True, 0.1)
    anchor(fl, c + V(0, 0, -0.008), Z, 0.1)
    # a round rug, and the washstand
    rg = Shape()
    for r, h in ((0.24, 0.012),):
        rg.cyl(KC + V(0.42, -0.36, z + 0.001), r, h, seg=24)
    decal(deco(fl, 'banner', rg))
    rg = Shape()
    K.hoop(rg, [(0.17, -0.002), (0.2, -0.002), (0.2, 0.004), (0.17, 0.004)], KC + V(0.42, -0.36, z + 0.006), seg=24)
    decal(deco(fl, 'banner_b', rg))
    scr(fl, KC + V(0.42, -0.36, z), Z)


def attic(fl, z):
    z += 0.008
    # the ghost
    c = KC + V(-0.12, -0.05, z)
    f = Fine()
    f.px.cyl(c + Z * 0.36, 0.21, 0.72, seg=12)

    def ghost(q):
        n, m = 28, 14
        rows = []
        for j in range(m + 1):
            t = j / m
            zz = 0.06 + 0.66 * t
            r = 0.21 * (1 - 0.32 * t) if t < 0.72 else 0.163 * math.sqrt(max(0, 1 - ((t - 0.72) / 0.285) ** 2))
            row = []
            for i in range(n):
                a = 2 * math.pi * i / n
                w = 1 + 0.16 * (1 - t) ** 2 * math.sin(a * 7)
                row.append(q.bm.verts.new(c + V(math.cos(a) * r * w, math.sin(a) * r * w + 0.05 * (1 - t) ** 2, zz + 0.05 * (1 - t) ** 3 * math.sin(a * 7 + 1))))
            rows.append(row)
        for a, b in zip(rows, rows[1:]):
            for i in range(n):
                q.bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])).smooth = True
        q.bm.faces.new(rows[0])
        q.bm.faces.new(rows[-1])
        for s in (-1, 1):
            q.tube([c + V(s * 0.12, -0.02, 0.42), c + V(s * 0.22, -0.09, 0.46), c + V(s * 0.25, -0.16, 0.54)], [0.055, 0.045, 0.028], seg=10)
    f.look(ghost)
    p = part('ghost', 'ghost', f)
    e = Shape()
    for s in (-1, 1):
        e.blob(c + V(s * 0.052, -0.137, 0.58), (0.022, 0.016, 0.034), seg=10, rings=7)
    e.blob(c + V(0, -0.155, 0.49), (0.026, 0.016, 0.036), seg=10, rings=7)
    deco(p, 'black', e)
    scr(p, c + V(0, 0, 0.722), Z, True)
    anchor(fl, c - Z * 0.008, Z)
    # an old portrait and a trunk
    c = KC + V(0.32, 0.34, z)
    f = Fine()
    f.px.box(c + V(-0.19, -0.16, 0), c + V(0.19, 0.16, 0.22), 0)
    f.look(lambda q: q.box(c + V(-0.19, -0.15, 0), c + V(0.19, 0.15, 0.215), 0.012))
    p = part('trunk', 'wood_b', f, 0.3)
    st = Shape()
    for x in (-0.11, 0.11):
        sb(st, x - 0.018, x + 0.018, -0.156, 0.156, -0.0, 0.222, 0, Matrix.Translation(c))
    deco(p, 'gold', st)
    scr(p, c + Z * 0.22, Z, True, 0.3)
    anchor(fl, c - Z * 0.008, Z, 0.3)


# ===================================================================== the great hall =====================================================================
def hall():
    xm, hx = (HX0 + HX1) / 2, (HX1 - HX0) / 2
    ym, t = (HY0 + HY1) / 2, 0.15
    # front, with the door between two tall windows
    o = V(xm, HY0, 0)
    w = part('hall_front', 'mortar', Fine().box(V(HX0, HY0, W0), V(HX1, HY0 + t, HE), 0, step=0.5))
    stones(w, flat(o, X), hx, W0, HE, 0.33, 0.176)
    quoins(w, o, X, hx, W0, HE, (1,), t)
    fr = wall_frame(o, X)
    for x in (-0.68, 0.68):
        lancet('hall_window', w, fr @ Matrix.Translation(V(x, 0, 1.98)), 0.4, 0.82, True, 0.0 if x < 0 else 0.1)
    f = Fine()
    dw, dh = 0.54, 0.94
    f.px.box(V(-dw / 2, -0.16, W0 + 0.002), V(dw / 2, -0.002, W0 + dh), 0, fr)
    f.look(lambda q: q.prism([fr @ V(x, -0.002, W0 + z) for x, z in arch(dw, dh)], -Y * 0.12, 0.01))
    d = part('hall_door', 'wood_b', f)
    fm, ir = Shape(), Shape()
    ring = [(dw / 2, 0.0), (dw / 2, 0.27)] + [(x, z) for x, z in arch(dw, dh)[2:]] + [(-dw / 2, 0.27), (-dw / 2, 0.0)]
    for (xa, za), (xb, zb) in zip(ring, ring[1:]):
        bar(fm, fr @ V(xa, -0.075, W0 + za), fr @ V(xb, -0.075, W0 + zb), 0.15, 0.1, side=Y)
    sb(ir, -0.006, 0.006, -0.126, -0.119, W0, W0 + dh - 0.06, 0, fr)
    for s in (-1, 1):
        for z in (0.16, 0.62):
            sb(ir, min(s * 0.03, s * 0.21), max(s * 0.03, s * 0.21), -0.134, -0.118, W0 + z - 0.02, W0 + z + 0.02, 0, fr)
        K.torus(ir, fr @ V(s * 0.05, -0.14, W0 + 0.4), 0.03, 0.008, axis=Y, seg=10, ring=5)
    deco(d, 'trim', fm)
    deco(d, 'iron', ir)
    scr(d, fr @ V(0, -0.125, W0 + 0.28), -Y, True)
    anchor(w, fr @ V(0, 0, W0 + 0.28), -Y)
    # back and gable in one piece
    f = Fine()
    f.px.box(V(HX0, HY1 - t, W0), V(HX1, HY1, HE), 0).box(V(HX1 - t, HY0 + t + 0.006, W0 + 0.002), V(HX1 - 0.002, HY1 - 0.05, HE - 0.002), 0)

    def back(q):
        q.box(V(HX0, HY1 - t, W0), V(HX1, HY1, HE), 0)
        q.box(V(HX1 - t, HY0 + t + 0.006, W0), V(HX1 - 0.002, HY1 - t, HE), 0)
        q.prism([V(HX1 - t, HY0 + 0.06, HE + 0.004), V(HX1 - t, HY1 - 0.06, HE + 0.004), V(HX1 - t, ym, HR - 0.18)], X * (t - 0.002))
    f.look(back)
    b = part('hall_back', 'mortar', f)
    o = V(xm, HY1, 0)
    stones(b, flat(o, -X), hx, W0, HE, 0.33, 0.176)
    quoins(b, o, -X, hx, W0, HE, (-1,), t)
    stones(b, flat(V(HX1 - 0.002, ym, 0), Y), 0.44, W0, HE, 0.33, 0.176)
    fr = wall_frame(o, -X)
    for x in (-0.55, 0.62):
        lancet('hall_window', b, fr @ Matrix.Translation(V(x, 0, 2.0)), 0.4, 0.78, True, 0.0 if x < 0 else 0.2)
    scr(b, fr @ V(0.05, -0.012, 2.6), Y, True)
    scr(b, fr @ V(0.05, -0.012, 1.95), Y, min_cx=0.25)
    fl = part('hall_floor', 'stone_b', bx(HX0 + 0.006, HX1 - t - 0.006, HY0 + t + 0.006, HY1 - t - 0.006, W0, W0 + 0.14, 0.35), bev=0.01)
    z = W0 + 0.148
    ck = Shape()
    for i in range(10):
        for j in range(5):
            if (i + j) % 2:
                a, b_ = HX0 + 0.02 + 0.184 * i, HY0 + t + 0.02 + 0.172 * j
                ck.bm.faces.new([ck.bm.verts.new(v) for v in (V(a, b_, z - 0.006), V(a + 0.18, b_, z - 0.006), V(a + 0.18, b_ + 0.168, z - 0.006), V(a, b_ + 0.168, z - 0.006))])
    decal(deco(fl, 'trim', ck))
    # the high table
    c = V(xm - 0.05, ym - 0.12, z)
    f = Fine()
    f.px.box(c + V(-0.62, -0.19, 0), c + V(0.62, 0.19, 0.43), 0)
    f.look(lambda q: q.box(c + V(-0.63, -0.19, 0.36), c + V(0.63, 0.19, 0.42), 0.01))
    f.look(lambda q: [q.box(c + V(x - 0.04, -0.15, 0), c + V(x + 0.04, 0.15, 0.37), 0.01) for x in (-0.5, 0, 0.5)])
    tb = part('high_table', 'wood', f)
    cl = Shape()
    K.sheet(cl, [[c + V(x, y, zz) for y, zz in ((0.14, 0.426), (-0.14, 0.426), (-0.2, 0.424), (-0.204, 0.3 + 0.012 * math.sin(i * 1.3)))] for i, x in ((i, -0.4 + 0.8 * i / 16) for i in range(17))], 0.008)
    deco(tb, 'linen', cl)
    fd, br, pl = Shape(), Shape(), Shape()
    fd.blob(c + V(0.24, 0.0, 0.485), (0.12, 0.075, 0.06), seg=14, rings=8)
    for s in (-1, 1):
        fd.tube([c + V(0.33, s * 0.04, 0.48), c + V(0.4, s * 0.055, 0.51)], [0.03, 0.014], seg=7)
    pl.cyl(c + V(0.25, 0, 0.437), 0.16, 0.012, seg=20)
    for x in (-0.12, -0.44, 0.52):
        pl.lathe([(0.034, 0.425), (0.01, 0.44), (0.01, 0.48), (0.034, 0.5), (0.037, 0.55)], c + V(x, 0.04, 0), seg=10)
    br.blob(c + V(-0.42, -0.08, 0.455), (0.07, 0.05, 0.04), seg=10, rings=6)
    deco(tb, 'bread', fd)
    deco(tb, 'gold', pl)
    deco(tb, 'bread', br)
    scr(tb, c + V(-0.26, 0, 0.434), Z)
    anchor(fl, c - Z * 0.008, Z)
    k = V(xm - 0.34, ym + 0.26, z)
    person('king', 'royal', k, 0.72, crown('gold', 'royal', 'beard'), turn=0)
    q = V(xm + 0.24, ym + 0.26, z)
    person('queen', 'gown', q, 0.68, crown('gold', 'gown', 'hair', True), turn=0)
    anchor(fl, k - Z * 0.008, Z)
    anchor(fl, q - Z * 0.008, Z)
    # the roof: two strips on each side, the ridge, and a chimney
    dy, dz = (HY1 - HY0) / 2 + 0.12, HR - HE + 0.1
    L = math.hypot(dy, dz)
    x0, x1 = HX0 + 0.004, HX1 - 0.04
    for s in (-1, 1):
        n = V(0, s * dz, dy).normalized()
        for i in range(2):
            a, b_ = (x0, xm - 0.003) if i == 0 else (xm + 0.003, x1)
            hw, mid = (b_ - a) / 2, (a + b_) / 2

            def surf(u, v, d=0.0):
                return V(mid + u, ym + s * dy * (1 - v / L), HR + 0.06 - dz + dz * v / L) + n * d, n
            f = Fine()
            K.shell(f, lambda u, v: surf(u, v)[0], lambda u, v: surf(u, v, -0.13)[0], (-hw, hw), (0.0, L - 0.05), (3, 4), (1, 1))
            p = part('hall_roof', 'roof_c', f)
            sh = [Shape() for _ in ROOFS]
            K.slates(sh, surf, lambda v: hw, 0.0, L - 0.05, 0.22, 0.17, 0.012, 0.012, (0.55, 0.27, 0.18), RND, lean=0.02)
            for m, q in zip(ROOFS, sh):
                deco(p, m, q)
            for u, v, mc in (((-0.1 if i else 0.1), 0.42, 0), ((0.12 if i else -0.12), 0.95, 0.3)):
                if s > 0 and i == 0 and v > 0.9:
                    continue
                scr(p, surf(u, v, 0.02)[0], n, not mc, mc)
            if s > 0 and i == 0:
                chimney(p, surf(0.05, 0.98)[0], n)
    f = Fine()
    zr = HR + 0.06
    pts = [(-0.2, -0.13), (0.2, -0.13), (0.2, -0.03), (0.0, 0.14), (-0.2, -0.03)]
    f.px.prism([V(x0, ym + y, zr + h) for y, h in pts], X * (x1 - x0))
    nr = 9
    f.look(lambda q: [q.prism([V(x0 + (x1 - x0) * k / nr + 0.004, ym + y * (0.94 if k % 2 else 1), zr + h * (0.94 if k % 2 else 1)) for y, h in pts], X * ((x1 - x0) / nr - 0.008), 0.008) for k in range(nr)])
    p = part('hall_ridge', 'roof', f)
    scr(p, V(xm + 0.3, ym - 0.1, zr + 0.055), V(0, -0.17, 0.2).normalized(), True)
    scr(p, V(xm - 0.35, ym - 0.1, zr + 0.055), V(0, -0.17, 0.2).normalized(), min_cx=0.2)


def chimney(host, p, n):
    zt = 4.85
    c = V(p.x, p.y + 0.02, 0)
    f = Fine()
    r = 0.17
    f.px.box(V(c.x - r, c.y - r, p.z - 0.02), V(c.x + r, c.y + r, zt), 0)
    f.look(lambda q: q.box(V(c.x - r + 0.02, c.y - r + 0.02, p.z - 0.3), V(c.x + r - 0.02, c.y + r - 0.02, zt - 0.02), 0))
    h = part('chimney', 'mortar', f)
    for ex in (X, -X, Y, -Y):
        m = ex.cross(Z)
        lo = p.z + (0.22 if m.y < 0 else -0.16 if m.y > 0 else 0.02)
        stones(h, flat(V(c.x, c.y, 0) + m * (r - 0.02), ex), r - 0.02, lo, zt - 0.1, 0.17, 0.11)
    cp = Shape().box(V(c.x - r - 0.04, c.y - r - 0.04, zt - 0.1), V(c.x + r + 0.04, c.y + r + 0.04, zt - 0.02), 0.012)
    pt = Shape()
    for x in (-0.075, 0.075):
        K.hoop(pt, [(0.04, 0), (0.06, 0), (0.05, 0.16), (0.036, 0.16)], V(c.x + x, c.y, zt - 0.02), seg=12)
    deco(h, 'trim', cp)
    deco(h, 'roof', pt)
    scr(h, V(c.x, c.y + r, 4.35), Y, True)


# ===================================================================== in the yard =====================================================================
def yard():
    z = IT + 0.012
    # the well
    c = V(-0.62, 0.46, z)
    f = Fine()
    f.px.cyl(c + Z * 0.17, 0.27, 0.34, seg=14)
    f.look(lambda q: K.hoop(q, [(0.19, 0), (0.25, 0), (0.25, 0.32), (0.19, 0.32)], c, seg=24))
    w = part('well', 'mortar', f)
    sh = [Shape() for _ in STONES]
    K.round_slates(sh, lambda a, h: (c + V(math.cos(a), math.sin(a), 0) * 0.25 + Z * h, V(math.cos(a), math.sin(a), 0)), 0, 2 * math.pi, 0.0, 0.3, 0.16, 0.1, 0.012, 0.016, (0.6, 0.24, 0.16), RND)
    for m, q in zip(STONES, sh):
        deco(w, m, q)
    rm = Shape()
    K.hoop(rm, [(0.18, 0.31), (0.285, 0.31), (0.285, 0.36), (0.18, 0.36)], c, seg=24)
    deco(w, 'trim', rm)
    deco(w, 'water', Shape().cyl(c + Z * 0.2, 0.19, 0.02, seg=20))
    pr = Shape()
    for s in (-1, 1):
        sb(pr, s * 0.235 - 0.025, s * 0.235 + 0.025, -0.03, 0.03, 0.34, 0.86, 0.006, Matrix.Translation(c))
    pr.cyl(c + Z * 0.72, 0.03, 0.54, axis=X, seg=10)
    deco(w, 'wood_b', pr)
    rp = Shape()
    for k in range(6):
        K.torus(rp, c + V(-0.06 + 0.024 * k, 0, 0.72), 0.036, 0.012, axis=X, seg=10, ring=5)
    rp.tube([c + V(0.05, -0.036, 0.72), c + V(0.05, -0.036, 0.52)], [0.008, 0.008], seg=5)
    deco(w, 'rope', rp)
    deco(w, 'wood', Shape().lathe([(0.05, 0.38), (0.065, 0.5)], c + V(0.05, -0.036, 0), seg=12))
    rf = Shape()
    for s in (-1, 1):
        rf.prism([c + V(-0.32, 0, 1.06), c + V(-0.32, s * 0.27, 0.82), c + V(-0.32, s * 0.27, 0.79), c + V(-0.32, 0, 1.03)], X * 0.64)
    deco(w, 'roof', rf)
    scr(w, c + V(0, -0.0, 0.34), Z, True)
    anchor(obj('courtyard'), V(c.x, c.y, IT), Z)
    # the smithy: a lean-to against the right wall
    x0, x1, y0, y1 = 1.12, 1.84, -0.52, 0.52
    f = Fine()
    f.px.prism([V(x0, y0, z + 0.86), V(x1, y0, z + 1.12), V(x1, y0, z + 1.25), V(x0, y0, z + 0.99)], Y * (y1 - y0))
    f.look(lambda q: q.prism([V(x0, y0, z + 0.9), V(x1, y0, z + 1.16), V(x1, y0, z + 1.22), V(x0, y0, z + 0.96)], Y * (y1 - y0)))
    r = part('smithy_roof', 'wood', f)
    n = V(-0.26, 0, 0.72).normalized()
    L = math.hypot(0.72, 0.26)
    sh = [Shape(), Shape()]
    K.slates(sh, lambda u, v: (V(x0 + 0.72 * v / L, (y0 + y1) / 2 + u, z + 0.962 + 0.26 * v / L), n), lambda v: (y1 - y0) / 2, 0.0, L, 0.15, 0.15, 0.012, 0.012, (0.6, 0.4), RND, lean=0.016)
    deco(r, 'wood_b', sh[0])
    deco(r, 'wood', sh[1])
    ps = Shape()
    for y in (y0 + 0.06, y1 - 0.06):
        sb(ps, x0 + 0.04, x0 + 0.11, y - 0.035, y + 0.035, z - 0.01, z + 0.95, 0.008)
        bar(ps, V(x0 + 0.075, y, z + 0.66), V(x0 + 0.32, y, z + 0.98), 0.04, side=Y)
    deco(r, 'timber', ps)
    scr(r, V((x0 + x1) / 2, -0.0, z + 1.12), n, True)
    c = V(1.62, 0.2, z)
    f = Fine()
    f.px.box(c + V(-0.19, -0.26, 0), c + V(0.19, 0.26, 0.36), 0)
    f.look(lambda q: q.box(c + V(-0.19, -0.26, 0), c + V(0.19, 0.26, 0.3), 0.012))
    g = part('forge', 'stone_b', f)
    co, fi = Shape(), Shape()
    co.box(c + V(-0.17, -0.24, 0.29), c + V(0.17, 0.24, 0.34), 0.01)
    for _ in range(26):
        q = c + V(RND.uniform(-0.12, 0.12), RND.uniform(-0.18, 0.18), 0.35)
        (fi if RND.random() < 0.55 else co).blob(q, (0.034, 0.034, 0.024), seg=6, rings=4)
    deco(g, 'black', co)
    deco(g, 'fire', fi)
    deco(g, 'stone', Shape().box(c + V(0.05, -0.2, 0.33), c + V(0.19, 0.2, 0.72), 0.012))
    anchor(g, c + V(-0.05, 0, 0.36), Z)
    # an anvil on its block, and the smith
    c2 = V(1.12, -0.1, z)
    an = Shape()
    deco(g, 'wood_b', Shape().cyl(c2 + V(0.12, 0.42, 0.09), 0.09, 0.18, seg=12))
    o = c2 + V(0.12, 0.42, 0.18)
    an.box(o + V(-0.05, -0.04, 0), o + V(0.05, 0.04, 0.05), 0.006).box(o + V(-0.09, -0.045, 0.05), o + V(0.07, 0.045, 0.1), 0.008).cyl(o + V(0.11, 0, 0.078), 0.04, 0.1, r2=0.005, axis=X, seg=8)
    deco(g, 'iron', an)

    def smith(p, k):
        deco(p, 'wood_b', Shape().blob(V(0, -0.045, 0.32) * k, (0.12 * k, 0.085 * k, 0.17 * k), seg=14, rings=9))
        deco(p, 'mane', Shape().blob(V(0, 0.02, 0.655) * k, (0.085 * k, 0.085 * k, 0.065 * k), seg=12, rings=8).blob(V(0, -0.06, 0.565) * k, (0.055 * k, 0.04 * k, 0.05 * k), seg=10, rings=6))
        hm = Shape()
        sb(hm, 0.13 * k, 0.23 * k, -0.2 * k, -0.14 * k, 0.6 * k, 0.66 * k, 0.005)
        deco(p, 'iron', hm)
        deco(p, 'wood', Shape().tube([V(0.17, -0.1, 0.52) * k, V(0.18, -0.17, 0.64) * k], [0.012, 0.012], seg=6))
    person('smith', 'linen', V(1.0, -0.05, z), 0.68, smith, 0.1, arms=((-0.16, -0.08, 0.36), (0.17, -0.1, 0.52)), turn=60)
    anchor(obj('courtyard2'), V(1.0, -0.05, IT), Z, 0.1)
    # the stable, against the left wall
    x0, x1, y0, y1 = -1.84, -1.04, -0.6, 0.62
    f = Fine()
    f.px.prism([V(x0, y0, z + 1.2), V(x1, y0, z + 1.08), V(x1, y0, z + 1.21), V(x0, y0, z + 1.33)], Y * (y1 - y0))
    f.look(lambda q: q.prism([V(x0, y0, z + 1.24), V(x1, y0, z + 1.12), V(x1, y0, z + 1.18), V(x0, y0, z + 1.3)], Y * (y1 - y0)))
    r = part('stable_roof', 'wood', f)
    n = V(0.12, 0, 0.8).normalized()
    L = math.hypot(0.8, 0.12)
    K.thatch(st := Shape(), lambda u, v: (V(x1 - 0.8 * v / L, (y0 + y1) / 2 + u, z + 1.182 + 0.12 * v / L), n), lambda v: (y1 - y0) / 2 + 0.02, 0.0, L, 0.06, 0.27, seed=4.2)
    deco(r, 'straw', st)
    ps = Shape()
    for y in (y0 + 0.05, y1 - 0.05):
        sb(ps, x1 - 0.12, x1 - 0.05, y - 0.035, y + 0.035, z - 0.01, z + 1.14, 0.008)
    deco(r, 'timber', ps)
    scr(r, V((x0 + x1) / 2, 0.0, z + 1.29), n, True)
    h = K.horse(B, 'stable_horse', V(-1.34, -0.2, z), 0.0, 'cob', 0.0, 'quilt')
    f = Fine()
    c = V(-1.52, 0.16, z)
    f.px.box(c + V(-0.2, -0.15, 0), c + V(0.2, 0.15, 0.27), 0)
    f.look(lambda q: q.box(c + V(-0.2, -0.15, 0), c + V(0.2, 0.15, 0.26), 0.02))
    b = part('hay_bale', 'straw', f, 0.2)
    bl, rp = Shape(), Shape()
    for _ in range(70):
        q = c + V(RND.uniform(-0.2, 0.2), RND.uniform(-0.15, 0.15), 0.26)
        e = pol(RND.uniform(0, 360), RND.uniform(0.03, 0.07)) + Z * RND.uniform(0, 0.02)
        if RND.random() < 0.5:
            q = c + V(RND.uniform(-0.2, 0.2), -0.152, RND.uniform(0.03, 0.24))
            e = V(RND.uniform(-0.05, 0.05), -0.01, RND.uniform(-0.03, 0.03))
        bar(bl, q - e, q + e, 0.008, 0.006)
    for x in (-0.1, 0.1):
        sb(rp, x - 0.01, x + 0.01, -0.157, 0.157, -0.002, 0.266, 0, Matrix.Translation(c))
    deco(b, 'straw', bl)
    deco(b, 'rope', rp)
    scr(b, c + Z * 0.262, Z, True, 0.2)
    # a practice dummy for the knights
    c = V(0.32, 0.46, z)
    f = Fine()
    f.px.cyl(c + Z * 0.36, 0.17, 0.72, seg=10)
    f.look(lambda q: q.cyl(c + Z * 0.16, 0.028, 0.32, seg=8).box(c + V(-0.16, -0.025, 0), c + V(0.16, 0.025, 0.05), 0.006).box(c + V(-0.025, -0.16, 0), c + V(0.025, 0.16, 0.05), 0.006).box(c + V(-0.26, -0.02, 0.45), c + V(0.26, 0.02, 0.49), 0.006))
    d = part('dummy', 'wood', f, 0.3)
    deco(d, 'straw', Shape().blob(c + V(0, 0, 0.4), (0.12, 0.1, 0.15), seg=12, rings=8).blob(c + V(0, 0, 0.63), (0.08, 0.08, 0.09), seg=12, rings=8))
    deco(d, 'iron', Shape().lathe([(0.1, 0.65), (0.085, 0.72), (0.04, 0.76)], c, seg=14))
    deco(d, 'banner', Shape().cyl(c + V(-0.2, -0.045, 0.45), 0.11, 0.025, axis=Y, seg=16, bev=0.005))
    scr(d, c + Z * 0.765, Z, True, 0.3)
    anchor(obj('courtyard2'), V(c.x, c.y, IT), Z, 0.3)


# ===================================================================== outside the walls =====================================================================
def outside():
    # a knight comes home over the drawbridge
    c = V(0.0, -2.72, 1.577)
    h = K.horse(B, 'horse', c, math.pi / 2, 'horse')
    s = c + V(0, -0.05, 0.93)
    f = Fine()
    f.px.box(s + V(-0.17, -0.17, 0.028), s + V(0.17, 0.17, 0.62), 0)
    f.look(lambda q: K.blend(q, [(s + V(0, 0, 0.16), (0.12, 0.1, 0.13)), (s + V(0, 0, 0.3), (0.13, 0.095, 0.1))] + [(s + V(x * 0.17, 0.08, 0.2), (0.05, 0.09, 0.05)) for x in (-1, 1)], 0.04))
    f.look(lambda q: [q.tube([s + V(x * 0.08, 0.0, 0.08), s + V(x * 0.2, 0.08, -0.02), s + V(x * 0.21, 0.04, -0.26), s + V(x * 0.21, 0.12, -0.3)], [0.06, 0.055, 0.04, 0.03], seg=9) for x in (-1, 1)])
    k = part('knight', 'steel', f)
    hl = Shape().lathe([(0.07, 0.4), (0.088, 0.44), (0.09, 0.54), (0.06, 0.6), (0.01, 0.625)], s, seg=16)
    deco(k, 'steel', hl)
    vs = Shape()
    sb(vs, -0.07, 0.07, 0.078, 0.096, 0.495, 0.512, 0, Matrix.Translation(s))
    for x in (-0.03, 0, 0.03):
        sb(vs, x - 0.005, x + 0.005, 0.08, 0.094, 0.43, 0.47, 0, Matrix.Translation(s))
    deco(k, 'black', vs)
    deco(k, 'banner', Shape().tube([s + V(0, 0.0, 0.62), s + V(0, -0.07, 0.72), s + V(0, -0.17, 0.66), s + V(0, -0.2, 0.55)], [0.02, 0.045, 0.04, 0.012], seg=8))
    sh = Shape().prism([s + V(-0.235, 0.08 + y, 0.2 + zz) for y, zz in ((-0.13, 0.13), (0.13, 0.13), (0.13, 0.0), (0.0, -0.17), (-0.13, 0.0))], -X * 0.022, 0.005)
    deco(k, 'banner', sh)
    deco(k, 'banner_b', Shape().prism([s + V(-0.258, 0.08 + y, 0.2 + zz) for y, zz in ((-0.025, 0.12), (0.025, 0.12), (0.025, -0.12), (0, -0.155), (-0.025, -0.12))], -X * 0.006))
    ln = Shape().tube([s + V(0.23, 0.12, -0.2), s + V(0.23, 0.12, 1.0)], [0.018, 0.012], seg=7)
    deco(k, 'wood', ln)
    pn = Shape()
    K.sheet(pn, [[s + V(0.235 + 0.0 + 0.02 * math.sin(u * 6), 0.12 - 0.36 * u, 0.94 - 0.09 * v * (1 - 0.7 * u) - 0.03 * u) for v in (-1, 1)] for u in (i / 8 for i in range(9))], 0.008)
    deco(k, 'banner', pn)
    scr(k, s + V(0, 0, 0.632), Z, True)
    bpy.context.view_layer.update()
    for o in (h, k):   # they climb with the bridge
        o.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(math.atan2(0.15, 1.08), 4, 'X') @ Matrix.Translation(-c) @ o.matrix_world
    # a striped tent on the bank, where he slept
    c = V(-2.55, -3.27, 1.362)
    f = Fine()
    r, z1, z2 = 0.36, 0.52, 1.0
    f.px.cyl(c + Z * (z1 / 2), r, z1, seg=12).cyl(c + Z * ((z1 - 0.01 + z2) / 2), r + 0.05, z2 - z1 + 0.01, r2=0.02, seg=12)
    n = 24

    def cloth(colour):
        q = Shape()
        for k_ in range(n // 2):
            a = 2 * math.pi * (k_ * 2 + colour) / n
            A = [a + 2 * math.pi / n * j / 2 for j in range(3)]
            P = lambda b, rr, zz: c + V(math.cos(b) * rr, math.sin(b) * rr, zz)  # noqa: E731
            K.sheet(q, [[P(b, r + 0.012 * math.sin(j * math.pi / 2), 0.0), P(b, r, z1)] for j, b in enumerate(A)], 0.012)
            K.sheet(q, [[P(b, r + 0.055, z1 - 0.09 + 0.04 * abs(j - 1)), P(b, r + 0.05, z1), P(b, r * 0.5, z1 + 0.2), P(b, 0.02, z2)] for j, b in enumerate(A)], 0.012)
        return q
    f.bm.free()
    f2 = cloth(0)
    f.bm = f2.bm
    t = part('tent', 'banner', f, 0.0)
    deco(t, 'white', cloth(1))
    op = Shape().prism([c + V(x, -r - 0.012, zz) for x, zz in ((-0.1, 0), (0.1, 0), (0.0, 0.42))], -Y * 0.01)
    deco(t, 'black', op)
    flag(t, c + Z * (z2 - 0.02), 0.3, 0.6, 0.5, 'banner_b', 'banner')
    q = pol(-55)
    nn = (q * (z2 - z1) + Z * (r + 0.05)).normalized()
    m = c + q * ((r + 0.05) * 0.5 + 0.01) + Z * ((z1 + z2) / 2)
    scr(t, m + nn * 0.02, nn, True)
    anchor(obj('bank'), V(c.x, c.y, 1.36), Z)
    # an old oak
    c = V(2.75, -3.26, 1.355)
    f = Fine()
    f.px.cyl(c + Z * 0.4, 0.17, 0.8, seg=10)
    f.look(lambda q: q.lathe([(0.2, 0), (0.13, 0.08), (0.105, 0.3), (0.11, 0.6), (0.14, 0.8)], c, seg=14))
    f.look(lambda q: [q.tube([c + Z * 0.6, c + pol(a, 0.17) + Z * 0.88, c + pol(a, 0.3) + Z * 1.15], [0.075, 0.05, 0.025], seg=7) for a in (20, 140, 260)])
    f.look(lambda q: [q.tube([c + pol(a, 0.08) + Z * 0.08, c + pol(a, 0.2) + Z * 0.03, c + pol(a, 0.3) - Z * 0.01], [0.06, 0.04, 0.015], seg=6) for a in (0, 80, 150, 230, 300)])
    p = part('oak_trunk', 'bark', f)
    anchor(p, c + Z * 0.8, Z)
    anchor(obj('bank2'), V(c.x, c.y, 1.36), Z)
    q = c + Z * 1.2
    f = Fine()
    f.px.lathe([(0.3, -0.394), (0.42, -0.2), (0.5, 0.05), (0.4, 0.3), (0.2, 0.48)], q, seg=12)
    lumps = [(V(0, 0, 0.1), 0.34), (V(0.27, 0.02, -0.02), 0.24), (V(-0.27, -0.02, 0.0), 0.25), (V(0.02, 0.2, 0.0), 0.23), (V(0.0, -0.2, -0.02), 0.23), (V(0.13, 0.05, 0.27), 0.22), (V(-0.14, -0.04, 0.26), 0.22)]
    f.look(lambda s_: K.blend(s_, [(q + v, r_) for v, r_ in lumps], 0.07))
    cr = part('oak_crown', 'leaf', f)
    lf = [Shape(), Shape()]
    for _ in range(520):
        v, r_ = RND.choice(lumps)
        d = V(RND.gauss(0, 1), RND.gauss(0, 1), RND.gauss(0.15, 1)).normalized()
        o = q + v + d * r_ * 0.95
        if any((o - q - w).length < rr * 0.86 for w, rr in lumps):
            continue
        a = d.orthogonal().normalized()
        a = (a * math.cos(_) + d.cross(a) * math.sin(_)).normalized()
        w = d.cross(a) * 0.03
        l_ = a * RND.uniform(0.07, 0.11) + d * 0.03
        s_ = lf[RND.random() < 0.45]
        s_.bm.faces.new([s_.bm.verts.new(x) for x in (o, o + l_ * 0.5 + w, o + l_, o + l_ * 0.5 - w)])
    decal(deco(cr, 'leaf', lf[0]))
    decal(deco(cr, 'leaf_b', lf[1]))
    scr(cr, K.hit(cr, q + Z * 3, -Z)[0] - Z * 0.0, Z, True)
    # two swans on the moat
    for i, (x, y, tn, w, mc) in enumerate(((3.36, 0.55, 0.5, 'moat2', 0.0), (-3.34, -0.62, 2.7, 'moat4', 0.25))):
        q = V(x, y, WT + 0.006)
        rt = Matrix.Rotation(tn, 3, 'Z')
        P = lambda a, b, zz: q + rt @ V(a, b, zz)  # noqa: E731,B023
        f = Fine()
        f.px.cyl(q + Z * 0.15, 0.2, 0.3, seg=10)
        f.look(lambda s2: K.blend(s2, [(P(0, 0.02, 0.09), (0.12, 0.17, 0.1), rt.to_quaternion()), (P(0, 0.2, 0.15), (0.05, 0.07, 0.05), rt.to_quaternion())], 0.035))
        f.look(lambda s2: s2.tube([P(0, -0.1, 0.1), P(0, -0.19, 0.2), P(0, -0.17, 0.32), P(0, -0.18, 0.4), P(0, -0.23, 0.42)], [0.055, 0.036, 0.03, 0.034, 0.036], seg=9))
        d = part('swan', 'swan', f, mc)
        wg = Shape()
        for s_ in (-1, 1):
            for j in range(4):
                wg.blob(P(s_ * (0.09 + 0.008 * j), 0.0 + 0.055 * j, 0.15 + 0.012 * j), (0.032, 0.09, 0.07 - 0.008 * j), seg=8, rings=6)
        deco(d, 'swan', wg)
        deco(d, 'beak', Shape().tube([P(0, -0.25, 0.415), P(0, -0.32, 0.395)], [0.02, 0.008], seg=6))
        e = Shape()
        for s_ in (-1, 1):
            e.blob(P(s_ * 0.03, -0.24, 0.43), (0.009, 0.009, 0.009), seg=6, rings=4)
        deco(d, 'black', e)
        scr(d, P(0, 0.05, 0.19), Z, True, mc)
        anchor(obj(w), V(x, y, WT), Z, mc)


bedrock()
bank()
moat()
crag()
cave()
towers()
gate()
curtain()
keep()
hall()
yard()
outside()

B.join()
if os.environ.get('NOBAKE') is None:
    K.bake_shading(ao_dist=0.36, ao=0.62, edge=0.14, grime=0.18, base=0.95, grain={'wood': ((7, 7, 2), 0.16), 'floor': ((2, 14, 6), 0.2), 'rock': ((1.4, 1.4, 5), 0.24), 'bedrock': ((1.2, 1.2, 5), 0.2), 'soil': ((2, 2, 6), 0.2), 'grass': ((2.4, 2.4, 1), 0.2)})
B.save(ROOT, 'castle')
