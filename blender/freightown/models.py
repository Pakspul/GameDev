"""Freightown's models, built in Blender (docs/FREIGHTOWN.md, "Models from Blender").

One file, games/freightown/models/town.glb, holds every model as a top-level node. The game joins a model's meshes
into one and draws all copies of it in one go (instancing), so a model has no moving parts of its own: what moves
(the oil pump's beam, a truck's crate) is a model by itself.

One tile is 4 units. A model stands on z = 0 round the middle of its lot; Blender's -Y is its front, where the road is.
Materials are named by what they are. Four names mean something to the game:
    paint     tinted per copy (roofs, walls, cars, crates)
    window    glass by day, warm light at night
    lamp      glows at night        fire      always glows
The light is baked into vertex colours (bake_shading from Unscrew's kit), which the game multiplies with the colour.

    python3.13 -m venv .blender-venv && .blender-venv/bin/pip install bpy==5.3.0   # once, about 400 MB
    .blender-venv/bin/python blender/freightown/models.py                          # about a minute
"""
import math
import os
import random
import sys

import bpy  # first: bmesh comes with it
from mathutils import Vector, Matrix, noise  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'blender', 'unscrew'))
import unscrew_kit as K  # noqa: E402

OUT = os.path.join(ROOT, 'games', 'freightown', 'models', 'town.glb')
K.reset_scene()
random.seed(11)

COLORS = {
    'paint': '#ffffff', 'window': '#5f8fb0', 'lamp': '#fff0c0', 'fire': '#ff8a2a',
    'cream': '#f3e7d0', 'white': '#f7f5ef', 'sand': '#dcc7a0', 'brick': '#b9604a', 'brickDark': '#8f4738', 'stone': '#b9b6ae', 'slate': '#5a6675',
    'terracotta': '#cf6a45', 'wood': '#b58250', 'woodDark': '#7a5433', 'log': '#a4713f', 'logEnd': '#e4c08c',
    'concrete': '#c9c7c0', 'concreteDark': '#9b9a95', 'asphalt': '#54585f', 'steel': '#a5afb8', 'steelDark': '#6d7882', 'dark': '#2c3036',
    'lawn': '#86c05a', 'hedge': '#4f9440', 'leaf': '#62ad45', 'leaf2': '#86c24a', 'pine': '#3b7f49', 'bark': '#7a5638', 'soil': '#8f6a42', 'crop': '#e3bf4a', 'cropGreen': '#8fb63f',
    'red': '#d34b3a', 'yellow': '#f5bd35', 'orange': '#ef8433', 'blue': '#3f7fc4', 'teal': '#2f9c95', 'green': '#4c9a55', 'pink': '#e891ab', 'purple': '#7f5fb8',
    'water': '#6cc4de', 'ore': '#a8543f', 'rock': '#918c86', 'oil': '#23262c', 'pathway': '#e2d3b0', 'glass': '#8cc3dc', 'solar': '#26406e',
}
M = {k: K.mat(k, c, rough=0.7) for k, c in COLORS.items()}
X_AT = [0.0]


class Model:
    """Collects shapes per material; done() makes the meshes. m['brick'].box(...)"""

    def __init__(self, name, width=6):
        X_AT[0] += width / 2 + 3
        self.root = bpy.data.objects.new(name, None)
        K.link(self.root)
        self.root.location = (X_AT[0], 0, 0)
        X_AT[0] += width / 2 + 3
        self.name, self.s = name, {}

    def __getitem__(self, mat):
        if mat not in self.s:
            self.s[mat] = K.Shape()
        return self.s[mat]

    def done(self):
        for mat, s in self.s.items():
            o = s.finish(self.name + '_' + mat, M[mat])
            o.parent = self.root
            o.matrix_parent_inverse.identity()

    # Pieces every building uses
    def windows(self, face, at, us, zs, w, h, mat='window', depth=0.03):
        """A grid of panes on a wall: face 'f' front, 'b' back, 'l' left, 'r' right, at that wall's coordinate."""
        for u in us:
            for z in zs:
                self.pane(face, at, u, z, w, h, mat, depth)

    def pane(self, face, at, u, z, w, h, mat='window', depth=0.03):
        lo, hi = {'f': ((u - w / 2, at - depth, z), (u + w / 2, at + 0.02, z + h)), 'b': ((u - w / 2, at - 0.02, z), (u + w / 2, at + depth, z + h)),
                  'l': ((at - depth, u - w / 2, z), (at + 0.02, u + w / 2, z + h)), 'r': ((at - 0.02, u - w / 2, z), (at + depth, u + w / 2, z + h))}[face]
        self[mat].box(lo, hi, bev=0)

    def gable(self, mat, x0, x1, y0, y1, z, h, over=0.12, thick=0.12, along='x', wall=None):
        """A pitched roof of two slabs over a box, its ridge along x or y; wall fills the ends."""
        for sgn in (-1, 1):
            if along == 'x':
                ym, half = (y0 + y1) / 2, (y1 - y0) / 2
                k = (half + over) / half
                a, b = Vector((x0 - over, ym + sgn * half * k, z - h * (k - 1))), Vector((x0 - over, ym, z + h))
                n = Vector((0, sgn * h, half)).normalized() * thick
                self[mat].prism([a, b, b + Vector((0, 0, thick * 1.15)), a + n], (x1 - x0 + 2 * over, 0, 0))
            else:
                xm, half = (x0 + x1) / 2, (x1 - x0) / 2
                k = (half + over) / half
                a, b = Vector((xm + sgn * half * k, y0 - over, z - h * (k - 1))), Vector((xm, y0 - over, z + h))
                n = Vector((sgn * h, 0, half)).normalized() * thick
                self[mat].prism([a, b, b + Vector((0, 0, thick * 1.15)), a + n], (0, y1 - y0 + 2 * over, 0))
        if wall:
            if along == 'x':
                self[wall].prism([(x0, y0, z), (x0, y1, z), (x0, (y0 + y1) / 2, z + h)], (x1 - x0, 0, 0))
            else:
                self[wall].prism([(x0, y0, z), (x1, y0, z), ((x0 + x1) / 2, y0, z + h)], (0, y1 - y0, 0))

    def sawtooth(self, x0, x1, y0, y1, z, h, n, roof, glass='window'):
        """A factory's roof of n teeth, their glass facing the front."""
        d = (y1 - y0) / n
        for k in range(n):
            y = y0 + k * d
            self[roof].prism([(x0, y + 0.05, z), (x0, y + d, z), (x0, y + 0.05, z + h)], (x1 - x0, 0, 0))
            self[glass].box((x0 + 0.12, y + 0.0, z + 0.12), (x1 - 0.12, y + 0.06, z + h - 0.1), bev=0)

    def tree(self, x, y, h=1.5, mat='leaf', r=0.42):
        self['bark'].cyl((x, y, h * 0.2), 0.06, h * 0.4, seg=5)
        off = Vector((x * 3, y * 3, h))
        self[mat].blob((x, y, h * 0.62), (r, r, h * 0.4), seg=8, rings=5, shape=lambda p: p * (1 + 0.22 * noise.noise(p * 2 + off)))

    def bush(self, x, y, r=0.2, mat='hedge'):
        self[mat].blob((x, y, r * 0.55), (r, r, r * 0.8), seg=7, rings=4)

    def chimney(self, x, y, h, r=0.22, mat='concrete', band='red'):
        self[mat].cyl((x, y, h / 2), r, h, seg=12, r2=r * 0.72)
        if band:
            self[band].cyl((x, y, h * 0.93), r * 0.79, h * 0.09, seg=12)
            self[band].cyl((x, y, h * 0.75), r * 0.84, h * 0.08, seg=12)
        self['dark'].cyl((x, y, h + 0.005), r * 0.5, 0.02, seg=10)

    def crates(self, x, y, n=3, mat='wood', size=0.34):
        for k in range(n):
            a, b = (k % 2) * size * 1.12, (k // 2) * size * 1.08
            self[mat].box((x + a, y, b), (x + a + size, y + size, b + size), bev=0.02)

    def container(self, x, y, z, mat, along='x', l=1.5):
        w, h = 0.6, 0.6
        a, b = (l, w) if along == 'x' else (w, l)
        self[mat].box((x - a / 2, y - b / 2, z), (x + a / 2, y + b / 2, z + h), bev=0.03)

    def logs(self, x, y, l=1.6, along='x', rows=3, r=0.13):
        for j in range(rows):
            for i in range(rows - j):
                a, z = (i - (rows - j - 1) / 2) * r * 2.02, r + j * r * 1.76
                c = (x, y + a, z) if along == 'x' else (x + a, y, z)
                ax = (1, 0, 0) if along == 'x' else (0, 1, 0)
                self['log'].cyl(c, r, l, axis=ax, seg=8)
                self['logEnd'].cyl(c, r * 0.8, l + 0.02, axis=ax, seg=8)

    def base(self, w, mat='concrete', h=0.06, d=None):
        d = d or w
        self[mat].box((-w / 2, -d / 2, -0.05), (w / 2, d / 2, h), bev=0.02)


# ---- Homes --------------------------------------------------------------------------------------------------
def homes():
    m = Model('house_a')
    m.base(3.8, 'lawn')
    m['pathway'].box((-0.65, -1.9, 0.05), (-0.25, -0.95, 0.085), bev=0)
    m['cream'].box((-1.25, -0.95, 0), (1.05, 1.0, 1.25), bev=0.03)
    m.gable('paint', -1.25, 1.05, -0.95, 1.0, 1.25, 0.95, wall='cream')
    m['cream'].box((0.1, -1.35, 0), (1.05, -0.9, 1.15), bev=0.03)
    m.gable('paint', 0.1, 1.05, -1.35, 0.1, 1.15, 0.6, along='y', wall='cream')
    m['brick'].box((-0.95, 0.35, 1.5), (-0.65, 0.65, 2.5), bev=0.02)
    m['woodDark'].box((-0.62, -0.99, 0.06), (-0.28, -0.94, 0.78), bev=0)
    m.pane('f', -0.95, -0.97, 0.5, 0.36, 0.42); m.pane('f', -1.35, 0.58, 0.4, 0.5, 0.45); m.pane('f', -1.35, 0.58, 1.18, 0.26, 0.24)
    m.windows('l', -1.25, [-0.35, 0.5], [0.45], 0.42, 0.45); m.windows('r', 1.05, [-0.2, 0.55], [0.45], 0.42, 0.45); m.windows('b', 1.0, [-0.7, 0.4], [0.45], 0.45, 0.45)
    m['white'].box((-0.85, -1.3, 0.92), (-0.05, -0.93, 0.99), bev=0.01)
    m['white'].cyl((-0.8, -1.25, 0.48), 0.03, 0.9, seg=5)
    m.tree(1.45, 1.3, 1.7); m.tree(-1.5, 1.45, 1.25, 'leaf2', 0.36)
    for x in (-1.6, -1.25, 1.35, 1.65):
        m.bush(x, -1.65, 0.19)
    m['white'].box((-1.85, -1.86, 0.05), (-0.8, -1.82, 0.3), bev=0).box((-0.1, -1.86, 0.05), (1.85, -1.82, 0.3), bev=0)
    m.done()

    m = Model('house_b')
    m.base(3.8, 'lawn')
    m['pathway'].box((0.45, -1.9, 0.05), (1.35, 0.0, 0.08), bev=0).box((-0.9, -1.0, 0.05), (0.5, -0.75, 0.085), bev=0)
    m['paint'].box((-1.4, -0.7, 0), (0.35, 1.15, 1.9), bev=0.03)
    m['slate'].prism([(-1.55, -0.85, 1.88), (0.5, -0.85, 1.88), (0.5, 1.3, 1.88), (-1.55, 1.3, 1.88)], (0, 0, 0.08))
    m.gable('slate', -1.4, 0.35, -0.7, 1.15, 1.95, 0.7, along='y', wall='paint')
    m['white'].box((0.35, -0.2, 0), (1.45, 1.05, 1.0), bev=0.03)
    m['slate'].box((0.3, -0.35, 1.0), (1.55, 1.15, 1.1), bev=0.02)
    m['steel'].box((0.5, -0.24, 0.06), (1.3, -0.19, 0.76), bev=0)
    m['woodDark'].box((-0.7, -0.74, 0.06), (-0.36, -0.69, 0.75), bev=0)
    m['white'].box((-0.95, -1.05, 0.86), (-0.1, -0.68, 0.93), bev=0.01)
    m.windows('f', -0.7, [-1.08, 0.0], [0.4], 0.36, 0.45); m.windows('f', -0.7, [-1.05, -0.52, 0.01], [1.2], 0.34, 0.45)
    m.windows('l', -1.4, [-0.2, 0.65], [0.4, 1.2], 0.42, 0.45); m.windows('b', 1.15, [-1.0, 0.0], [0.4, 1.2], 0.42, 0.45); m.windows('r', 0.35, [0.0, 0.7], [1.25], 0.4, 0.42)
    m.tree(-1.55, -1.45, 1.5, 'leaf2', 0.38); m.tree(1.4, 1.5, 1.3)
    m['hedge'].box((-1.85, 1.6, 0), (0.9, 1.84, 0.36), bev=0.06).box((-1.86, -0.9, 0), (-1.66, 1.6, 0.36), bev=0.06)
    m.done()

    m = Model('house_c')
    m.base(3.8, 'lawn')
    m['white'].box((-1.45, -0.55, 0), (1.45, 0.95, 1.05), bev=0.02)
    m['paint'].box((-0.2, -0.85, 1.05), (1.6, 1.05, 2.0), bev=0.02)
    m['dark'].box((-0.28, -0.93, 2.0), (1.68, 1.13, 2.07), bev=0.01).box((-1.53, -0.63, 1.05), (-0.2, 1.03, 1.12), bev=0.01)
    m['wood'].box((-0.35, -0.6, 0.0), (0.2, -0.54, 1.05), bev=0)
    m['dark'].box((-0.2, -0.63, 0.06), (0.1, -0.59, 0.78), bev=0)
    m.pane('f', -0.55, -0.92, 0.2, 0.85, 0.68); m.pane('f', -0.55, 0.85, 0.2, 0.9, 0.68); m.pane('f', -0.85, 0.7, 1.25, 1.4, 0.52)
    m.windows('r', 1.6, [-0.3, 0.5], [1.25], 0.5, 0.5); m.windows('l', -1.45, [0.2], [0.3], 0.8, 0.5); m.windows('b', 1.05, [0.2, 1.1], [1.25], 0.5, 0.5); m.windows('b', 0.95, [-0.9, 0.3], [0.3], 0.6, 0.5)
    m['pathway'].box((-1.6, 1.15, 0.04), (0.7, 1.8, 0.09), bev=0)
    m['water'].box((-1.45, 1.25, 0.06), (0.55, 1.7, 0.1), bev=0)
    m['pathway'].box((-0.25, -1.9, 0.05), (0.15, -0.6, 0.085), bev=0)
    m.tree(-1.35, -1.35, 1.4, 'leaf', 0.4); m.bush(1.4, -1.4, 0.24); m.bush(1.0, -1.55, 0.19); m.tree(1.5, 1.5, 1.2, 'leaf2', 0.34)
    m.done()

    # Level 2: a terrace in brick, and a small block of flats
    m = Model('town_a')
    m.base(3.9, 'concrete')
    for k, (x, wall) in enumerate(((-1.23, 'brick'), (0, 'paint'), (1.23, 'brickDark'))):
        h = 3.0 + (0.22 if k == 1 else 0)
        m[wall].box((x - 0.615, -1.0, 0), (x + 0.615, 1.2, h), bev=0.02)
        m['white'].box((x - 0.64, -1.1, h), (x + 0.64, 1.22, h + 0.14), bev=0.02).box((x - 0.62, -1.03, 0.98), (x + 0.62, -0.98, 1.06), bev=0)
        m['slate'].prism([(x - 0.6, -0.95, h + 0.14), (x + 0.6, -0.95, h + 0.14), (x + 0.6, 1.1, h + 0.14), (x - 0.6, 1.1, h + 0.14)], (0, 0, 0.1))
        m['white'].box((x - 0.5, -1.18, 0.1), (x - 0.08, -0.98, 1.1), bev=0.01)
        m['teal' if k == 1 else 'woodDark'].box((x - 0.44, -1.21, 0.1), (x - 0.14, -1.17, 0.86), bev=0)
        m['stone'].box((x - 0.52, -1.42, 0), (x - 0.06, -1.18, 0.1), bev=0)
        m.pane('f', -1.0, x + 0.26, 0.35, 0.4, 0.5)
        m.windows('f', -1.0, [x - 0.28, x + 0.28], [1.25, 2.15], 0.34, 0.56)
        m.windows('b', 1.2, [x - 0.28, x + 0.28], [0.35, 1.25, 2.15], 0.34, 0.5)
        m['brick'].box((x + 0.35, 0.3, h), (x + 0.58, 0.6, h + 0.6), bev=0.01)
    m.windows('l', -1.845, [-0.4, 0.6], [0.4, 1.25, 2.15], 0.36, 0.5); m.windows('r', 1.845, [-0.4, 0.6], [0.4, 1.25, 2.15], 0.36, 0.5)
    m.tree(1.45, -1.6, 1.25, 'leaf2', 0.3); m.tree(-0.55, 1.65, 1.2, 'leaf', 0.32); m.tree(0.9, 1.6, 1.4, 'leaf', 0.34)
    m['hedge'].box((-1.85, -1.72, 0), (-1.3, -1.5, 0.3), bev=0.05)
    m.done()

    m = Model('town_b')
    m.base(3.9, 'concrete')
    m['paint'].box((-1.6, -1.0, 0.0), (1.6, 1.1, 3.9), bev=0.03)
    m['white'].box((-0.42, -1.1, 0), (0.42, -0.9, 4.15), bev=0.02)
    m['concreteDark'].box((-1.68, -1.08, 3.9), (1.68, 1.18, 4.02), bev=0.02).box((0.6, 0.1, 4.0), (1.2, 0.8, 4.4), bev=0.02)
    m['steel'].cyl((-0.9, 0.4, 4.3), 0.26, 0.55, seg=10)
    for k in range(4):
        z = 0.25 + k * 0.93
        for sx in (-1, 1):
            m.pane('f', -1.0, sx * 1.02, z + 0.12, 0.85, 0.56)
            m['white'].box((sx * 1.02 - 0.52, -1.38, z - 0.02), (sx * 1.02 + 0.52, -1.0, z + 0.05), bev=0.01)
            m['glass'].box((sx * 1.02 - 0.52, -1.38, z + 0.05), (sx * 1.02 + 0.52, -1.35, z + 0.3), bev=0)
        if k:
            m.pane('f', -1.1, 0, z + 0.1, 0.44, 0.5)
        m.windows('l', -1.6, [-0.45, 0.5], [z + 0.12], 0.5, 0.5); m.windows('r', 1.6, [-0.45, 0.5], [z + 0.12], 0.5, 0.5); m.windows('b', 1.1, [-1.1, 0, 1.1], [z + 0.12], 0.55, 0.5)
    m['dark'].box((-0.24, -1.14, 0.06), (0.24, -1.09, 0.85), bev=0)
    m.tree(-1.55, -1.62, 1.15, 'leaf', 0.3); m.tree(1.55, -1.62, 1.15, 'leaf', 0.3); m.tree(0.5, 1.6, 1.4, 'leaf2', 0.34); m.bush(-1.0, 1.6, 0.25)
    m.done()

    # Level 3: two by two tiles
    m = Model('tower_a', 9)
    m.base(7.8, 'concrete')
    m['lawn'].box((-3.6, -3.6, 0.05), (-1.6, 3.6, 0.09), bev=0).box((1.9, 1.2, 0.05), (3.6, 3.6, 0.09), bev=0)
    m['stone'].box((-2.3, -2.4, 0), (3.2, 2.2, 1.2), bev=0.04)
    m['paint'].box((-1.7, -1.7, 1.2), (1.7, 1.7, 10.4), bev=0.05)
    m['white'].box((-1.95, -0.7, 1.2), (1.95, 0.7, 11.2), bev=0.05)
    m['concreteDark'].box((-1.1, -1.1, 10.4), (1.1, 1.1, 11.7), bev=0.04)
    m['steel'].cyl((0.4, 0.3, 12.5), 0.05, 1.7, seg=6); m['red'].blob((0.4, 0.3, 13.4), (0.09, 0.09, 0.09), seg=6, rings=4)
    for k in range(10):
        z = 1.5 + k * 0.9
        m.windows('f', -1.7, [-1.25, 0, 1.25], [z], 0.8 if k % 3 else 0.7, 0.55); m.windows('b', 1.7, [-1.2, 0, 1.2], [z], 0.8, 0.55)
        for sx, f in ((-1.7, 'l'), (1.7, 'r')):
            m.windows(f, sx, [-1.2, 1.2], [z], 0.7, 0.55); m.windows(f, sx * 1.95 / 1.7, [0], [z], 1.0, 0.55)
        for x in (-0.62, 0.62):
            m['white'].box((x - 0.5, -2.02, z - 0.12), (x + 0.5, -1.68, z - 0.05), bev=0)
            m['glass'].box((x - 0.5, -2.02, z - 0.05), (x + 0.5, -1.99, z + 0.17), bev=0)
    m.windows('f', -2.4, [-1.75, -0.6, 1.5, 2.6], [0.25], 0.9, 0.7); m.pane('r', 3.2, -0.2, 0.25, 3.4, 0.7); m['dark'].box((0.1, -2.44, 0.05), (0.8, -2.38, 0.95), bev=0)
    m['yellow'].box((0.0, -2.85, 1.0), (0.9, -2.38, 1.08), bev=0.01)
    m['lawn'].box((1.9, -2.2, 1.2), (3.0, 2.0, 1.27), bev=0)
    for x, y, h in ((-3.0, -2.8, 2.0), (-3.1, -0.6, 2.3), (-2.9, 1.7, 1.9), (-3.0, 3.2, 1.6), (2.7, 3.0, 2.0), (-0.5, 3.1, 1.7), (3.3, -3.2, 1.6)):
        m.tree(x, y, h, 'leaf' if h > 1.8 else 'leaf2', 0.5)
    m.tree(2.5, -1.2, 1.0, 'leaf2', 0.3); m.done()
    m = Model('tower_b', 9)
    m.base(7.8, 'pathway')
    for x, y, h, wall in ((-1.75, 0.9, 11.6, 'paint'), (1.8, -0.7, 8.6, 'white')):
        r = 1.45
        m[wall].box((x - r, y - r, 0), (x + r, y + r, h), bev=0.12)
        m['slate'].box((x - r * 0.7, y - r * 0.7, h), (x + r * 0.7, y + r * 0.7, h + 0.5), bev=0.04)
        n = int((h - 1.4) / 0.85)
        for k in range(n):
            z = 1.35 + k * 0.85
            for f, c in (('f', y - r), ('b', y + r)):
                m.pane(f, c, x, z, 2.3, 0.42)
            for f, c in (('l', x - r), ('r', x + r)):
                m.pane(f, c, y, z, 2.3, 0.42)
        m['dark'].box((x - 1.1, y - r - 0.03, 0.05), (x + 1.1, y - r + 0.02, 0.95), bev=0)
        m['wood'].box((x - 1.2, y - r - 0.5, 0.98), (x + 1.2, y - r, 1.06), bev=0.01)
        m['lawn'].box((x - 1.0, y - 1.0, h + 0.5), (x + 1.0, y + 1.0, h + 0.56), bev=0)
    m['water'].box((-1.0, -3.2, 0.05), (0.4, -1.8, 0.09), bev=0)
    for x, y, h in ((-3.2, -2.9, 1.9), (-2.3, -3.1, 1.5), (3.2, 2.2, 2.2), (2.0, 2.9, 1.8), (0.8, 3.2, 2.0), (3.3, -3.2, 1.6), (-3.4, 3.3, 1.7)):
        m['lawn'].cyl((x, y, 0.06), 0.55, 0.06, seg=12); m.tree(x, y, h, 'leaf2' if h < 1.8 else 'leaf', 0.48)
    m.done()


# ---- Shops --------------------------------------------------------------------------------------------------
def awning(m, x0, x1, y, z, n, a='red', b='white', d=0.45):
    w = (x1 - x0) / n
    for k in range(n):
        m[a if k % 2 == 0 else b].prism([(x0 + k * w, y, z), (x0 + k * w, y - d, z - 0.2), (x0 + k * w, y - d, z - 0.26), (x0 + k * w, y, z - 0.07)], (w, 0, 0))


def shops():
    m = Model('shop_a')
    m.base(3.9)
    m['cream'].box((-1.6, -0.9, 0), (1.6, 1.3, 1.6), bev=0.03)
    m['white'].box((-1.66, -0.96, 1.6), (1.66, 1.36, 1.78), bev=0.02)
    m['paint'].box((-1.5, -1.02, 1.28), (1.5, -0.88, 1.72), bev=0.02)
    m['white'].box((-0.8, -1.05, 1.4), (0.8, -1.0, 1.6), bev=0)
    m.pane('f', -0.9, -0.85, 0.2, 1.1, 0.75); m.pane('f', -0.9, 0.95, 0.2, 0.9, 0.75); m['woodDark'].box((-0.12, -0.95, 0.06), (0.3, -0.89, 0.95), bev=0)
    awning(m, -1.5, 1.5, -0.98, 1.25, 8)
    m.windows('l', -1.6, [0.2], [0.4], 1.0, 0.6); m.windows('r', 1.6, [0.2], [0.4], 1.0, 0.6)
    m['steel'].box((0.4, 0.3, 1.78), (1.1, 0.9, 2.1), bev=0.03); m['dark'].cyl((0.75, 0.6, 2.12), 0.2, 0.04, seg=10)
    m.crates(-1.5, -1.45, 2, 'wood', 0.3); m['green'].blob((-1.18, -1.3, 0.34), (0.28, 0.13, 0.08), seg=8, rings=4); m.crates(0.9, -1.45, 2, 'wood', 0.3); m['orange'].blob((1.22, -1.3, 0.34), (0.28, 0.13, 0.08), seg=8, rings=4)
    m.tree(-1.5, 1.65, 1.2, 'leaf2', 0.3); m.done()

    m = Model('shop_b')
    m.base(3.9)
    m['paint'].box((-1.55, -0.6, 0), (1.55, 1.35, 1.4), bev=0.12)
    m['white'].box((-1.6, -0.66, 1.0), (1.6, 1.4, 1.16), bev=0.02)
    m.pane('f', -0.6, 0, 0.35, 2.7, 0.6); m['red'].box((-0.2, -0.66, 0.05), (0.2, -0.6, 0.95), bev=0)
    m['steel'].cyl((-0.7, 0.2, 2.1), 0.05, 1.5, seg=6).cyl((0.7, 0.2, 2.1), 0.05, 1.5, seg=6)
    m['yellow'].box((-1.0, 0.1, 1.95), (1.0, 0.3, 2.75), bev=0.06); m['red'].box((-0.8, 0.06, 2.12), (0.8, 0.11, 2.58), bev=0); m['lamp'].box((-0.6, 0.03, 2.28), (0.6, 0.07, 2.42), bev=0)
    for x in (-1.1, 0.0, 1.1):
        m['wood'].cyl((x, -1.35, 0.32), 0.24, 0.05, seg=10); m['steel'].cyl((x, -1.35, 0.55), 0.025, 1.05, seg=5)
        m['orange' if x else 'teal'].cyl((x, -1.35, 1.08), 0.42, 0.18, r2=0.03, seg=8)
    m.windows('l', -1.55, [0.35], [0.4], 1.1, 0.5); m.windows('r', 1.55, [0.35], [0.4], 1.1, 0.5)
    m.done()

    m = Model('shop2_a')
    m.base(3.9)
    m['white'].box((-1.7, -1.2, 0), (1.7, 1.4, 3.2), bev=0.03)
    m['paint'].box((-1.76, -1.27, 1.12), (1.76, 1.46, 1.42), bev=0.02).box((-1.76, -1.27, 3.1), (1.76, 1.46, 3.36), bev=0.02)
    m.windows('f', -1.2, [-1.1, 0.0, 1.1], [0.14], 0.95, 0.9); m.windows('f', -1.2, [-1.1, 0, 1.1], [1.6, 2.35], 0.92, 0.58)
    for f, c in (('l', -1.7), ('r', 1.7)):
        m.windows(f, c, [-0.6, 0.6], [0.2, 1.6, 2.35], 0.9, 0.58)
    m.windows('b', 1.4, [-1, 0, 1], [1.6, 2.35], 0.7, 0.55)
    m['paint'].box((1.4, -1.75, 1.5), (1.55, -1.25, 2.9), bev=0.02); m['lamp'].box((1.36, -1.65, 1.65), (1.59, -1.35, 2.75), bev=0)
    awning(m, -1.6, 1.6, -1.25, 1.12, 10, 'teal', 'white', 0.35)
    m['steel'].box((-1.1, 0.0, 3.36), (-0.2, 0.7, 3.75), bev=0.03).cyl((0.8, 0.5, 3.65), 0.22, 0.6, seg=10)
    m['wood'].box((-0.7, -1.75, 0.18), (0.3, -1.55, 0.24), bev=0); m.done()

    m = Model('shop2_b')
    m.base(3.9)
    m['brick'].box((-1.7, -1.1, 0), (1.7, 1.4, 2.5), bev=0.02); m['glass'].box((-1.2, -0.7, 2.5), (1.2, 1.0, 3.5), bev=0.03)
    m['dark'].box((-1.3, -0.8, 3.5), (1.3, 1.1, 3.6), bev=0.02).box((-1.76, -1.16, 2.45), (1.76, 1.46, 2.58), bev=0.01)
    m.windows('f', -1.1, [-1.15, 1.15], [0.15], 0.85, 1.0); m.windows('f', -0.7, [-0.8, 0, 0.8], [2.65], 0.6, 0.7); m['paint'].box((-0.6, -1.3, 0), (0.6, -1.0, 2.9), bev=0.03)
    m['dark'].box((-0.36, -1.34, 0.05), (0.36, -1.28, 1.05), bev=0); m['lamp'].box((-0.4, -1.34, 1.95), (0.4, -1.29, 2.6), bev=0)
    m.windows('f', -1.1, [-1.15, 1.15], [1.45], 0.85, 0.65)
    for f, c in (('l', -1.7), ('r', 1.7)):
        m.windows(f, c, [-0.4, 0.7], [0.3, 1.45], 0.8, 0.62)
    awning(m, -1.62, -0.68, -1.12, 1.35, 4, 'paint', 'white', 0.35); awning(m, 0.68, 1.62, -1.12, 1.35, 4, 'paint', 'white', 0.35)
    m.tree(-1.5, -1.6, 1.1, 'leaf2', 0.27); m.tree(1.5, -1.6, 1.1, 'leaf2', 0.27); m.done()

    m = Model('shop3_a', 9)
    m.base(7.8)
    m['white'].box((-3.5, -3.0, 0), (3.5, 3.2, 2.4), bev=0.05); m['paint'].box((-3.6, -3.1, 2.1), (3.6, 3.3, 2.5), bev=0.04)
    m.windows('f', -3.0, [-2.7, -1.6, 1.6, 2.7], [0.2], 0.95, 1.6); m['window'].box((-0.95, -3.35, 0.05), (0.95, -2.95, 2.0), bev=0.04)
    for f, c in (('l', -3.5), ('r', 3.5)):
        m.windows(f, c, [-2.2, -0.9, 0.4, 1.7], [0.3], 1.0, 1.4)
    m['glass'].box((-1.6, -1.4, 2.5), (2.6, 2.4, 9.6), bev=0.06); m['white'].box((-1.75, 0.3, 2.5), (2.75, 0.9, 10.2), bev=0.04)
    for k in range(9):
        z = 2.75 + k * 0.76
        m.pane('f', -1.4, 0.5, z, 3.9, 0.46); m.pane('b', 2.4, 0.5, z, 3.9, 0.46)
        for f, c in (('l', -1.6), ('r', 2.6)):
            m.pane(f, c, -0.6, z, 1.4, 0.46); m.pane(f, c, 1.65, z, 1.2, 0.46)
    m['paint'].box((-1.0, -1.52, 8.7), (2.0, -1.38, 9.4), bev=0.03); m['lamp'].box((-0.7, -1.56, 8.9), (1.7, -1.5, 9.2), bev=0)
    m['steel'].box((0.6, 1.2, 9.6), (1.8, 2.0, 10.1), bev=0.03); m['lawn'].box((-3.2, -2.7, 2.5), (-1.9, 2.9, 2.56), bev=0)
    for x in (-3.2, -2.1, 2.1, 3.2):
        m.tree(x, -3.5, 1.4, 'leaf2', 0.34)
    m.done()


# ---- Factories ---------------------------------------------------------------------------------------------
def factories():
    m = Model('sawmill', 9)
    m.base(7.8, 'pathway')
    m['paint'].box((-3.4, -0.6, 0), (1.2, 3.2, 2.1), bev=0.04); m.gable('slate', -3.4, 1.2, -0.6, 3.2, 2.1, 1.2, over=0.25, wall='paint')
    m['wood'].box((-3.5, -2.2, 1.55), (1.3, -0.5, 1.65), bev=0.01)
    for x in (-3.3, -1.1, 1.1):
        m['woodDark'].box((x - 0.07, -2.1, 0), (x + 0.07, -1.96, 1.55), bev=0)
    m['dark'].box((-2.6, -0.64, 0.05), (-0.9, -0.58, 1.5), bev=0); m.windows('f', -0.6, [0.2], [0.7], 1.1, 0.6); m.windows('l', -3.4, [0.4, 1.4, 2.4], [0.8], 0.6, 0.6); m.windows('b', 3.2, [-2.6, -1.1, 0.4], [0.8], 0.8, 0.6)
    m['steel'].cyl((2.4, 2.2, 2.0), 0.75, 2.6, seg=14).cyl((2.4, 2.2, 0.45), 0.35, 0.7, r2=0.75, seg=14).cyl((2.4, 2.2, 3.6), 0.75, 0.6, r2=0.1, seg=14)
    m['steelDark'].tube([(1.2, 1.4, 2.7), (1.7, 1.8, 3.5), (2.4, 2.2, 3.8)], [0.13] * 3, seg=6)
    for a in range(4):
        m['steelDark'].box((2.4 + 0.6 * math.cos(a * 1.57 + 0.78) - 0.05, 2.2 + 0.6 * math.sin(a * 1.57 + 0.78) - 0.05, 0), (2.4 + 0.6 * math.cos(a * 1.57 + 0.78) + 0.05, 2.2 + 0.6 * math.sin(a * 1.57 + 0.78) + 0.05, 1.0), bev=0)
    m.logs(2.4, -0.6, 2.0, 'x', 4, 0.17); m.logs(2.5, -2.4, 1.9, 'x', 3, 0.17)
    for k in range(3):
        m['wood'].box((-2.9 + k * 1.1, -3.4, 0.05), (-2.0 + k * 1.1, -2.6, 0.35 + 0.2 * (k % 2)), bev=0.02)
    m.done()

    m = Model('foodworks', 9)
    m.base(7.8)
    m['cream'].box((-1.4, -1.8, 0), (3.4, 2.6, 2.3), bev=0.04); m['paint'].box((-1.5, -1.9, 2.3), (3.5, 2.7, 2.55), bev=0.03).box((-1.42, -1.84, 1.35), (3.42, 2.64, 1.6), bev=0.01)
    m['cream'].box((0.6, 0.0, 2.5), (3.0, 2.2, 4.3), bev=0.04); m['paint'].box((0.5, -0.1, 4.3), (3.1, 2.3, 4.5), bev=0.03)
    m.windows('f', -1.8, [2.3, 0.9], [1.65], 0.9, 0.5); m.windows('f', 0.0, [1.2, 2.4], [2.9, 3.6], 0.7, 0.45); m.windows('r', 3.4, [-1.0, 0.4, 1.8], [1.65], 0.8, 0.5); m.windows('r', 3.0, [0.6, 1.6], [2.9, 3.6], 0.6, 0.45); m.windows('b', 2.6, [-0.6, 0.8, 2.2], [0.7, 1.65], 0.8, 0.5)
    for x in (-0.7, 0.8, 2.3):
        m['steelDark'].box((x - 0.5, -1.86, 0.05), (x + 0.5, -1.79, 1.1), bev=0); m['dark'].box((x - 0.55, -2.0, 0.0), (x + 0.55, -1.8, 0.3), bev=0)
    for y in (-1.7, 0.1, 1.9):
        m['white'].cyl((-2.6, y, 2.1), 0.82, 4.2, seg=16).cyl((-2.6, y, 4.4), 0.82, 0.5, r2=0.12, seg=16); m['steel'].cyl((-2.6, y, 1.5), 0.84, 0.08, seg=16).cyl((-2.6, y, 3.0), 0.84, 0.08, seg=16)
    m['steelDark'].box((-2.8, -2.0, 4.65), (-2.4, 2.2, 4.85), bev=0.02); m['steelDark'].tube([(-2.6, 1.9, 4.7), (-1.0, 1.6, 4.6), (0.7, 1.2, 4.0)], [0.12] * 3, seg=6)
    m.chimney(3.0, -0.9, 4.2, 0.2, 'brick', None); m.crates(1.2, -3.2, 4, 'wood', 0.5); m['green'].blob((1.75, -2.95, 1.1), (0.45, 0.2, 0.1), seg=8, rings=4); m.done()

    m = Model('steelworks', 9)
    m.base(7.8, 'concreteDark')
    m['steelDark'].box((-3.4, -0.6, 0), (1.4, 3.2, 3.0), bev=0.04); m['paint'].box((-3.45, -0.65, 2.1), (1.45, 3.25, 2.5), bev=0.01)
    m.gable('slate', -3.4, 1.4, -0.6, 3.2, 3.0, 0.9, over=0.15, wall='steelDark'); m['slate'].box((-3.0, 1.0, 3.75), (1.0, 1.6, 4.2), bev=0.03); m['fire'].box((-2.8, 0.96, 3.9), (0.8, 1.64, 4.05), bev=0)
    m['fire'].box((-2.4, -0.64, 0.05), (-0.6, -0.58, 1.6), bev=0); m['dark'].box((-2.55, -0.7, 1.6), (-0.45, -0.55, 1.75), bev=0).box((-2.55, -0.7, 0), (-2.4, -0.55, 1.7), bev=0).box((-0.6, -0.7, 0), (-0.45, -0.55, 1.7), bev=0)
    m.windows('l', -3.4, [0.3, 1.3, 2.3], [1.2], 0.6, 0.6); m.windows('b', 3.2, [-2.6, -1.0, 0.6], [1.2], 0.9, 0.6)
    m['brickDark'].cyl((2.6, 1.6, 1.3), 0.95, 2.6, r2=0.8, seg=14); m['steelDark'].cyl((2.6, 1.6, 3.4), 0.8, 1.7, r2=0.5, seg=14).cyl((2.6, 1.6, 2.65), 0.95, 0.14, seg=14).cyl((2.6, 1.6, 4.6), 0.34, 0.9, seg=10)
    m['fire'].cyl((2.6, 1.6, 5.07), 0.27, 0.06, seg=10); m['rock'].tube([(2.6, 1.6, 4.3), (1.9, 0.9, 4.4), (1.6, 0.3, 3.3), (1.5, 0.2, 1.0)], [0.16] * 4, seg=6)
    m.chimney(3.1, -0.5, 6.2, 0.3); m.chimney(2.1, -0.6, 5.4, 0.28)
    m['ore'].cyl((-2.6, -2.6, 0.4), 0.95, 0.75, r2=0.1, seg=10); m['steel'].box((-0.8, -3.0, 0.05), (1.2, -2.7, 0.25), bev=0.01).box((-0.8, -2.55, 0.05), (1.2, -2.25, 0.25), bev=0.01).box((-0.7, -2.9, 0.25), (1.1, -2.45, 0.42), bev=0.01)
    m.done()

    m = Model('chemworks', 9)
    m.base(7.8)
    for x, y, r, h in ((-2.4, 2.0, 1.15, 2.0), (0.4, 2.2, 1.0, 1.7), (-2.6, -0.7, 0.9, 1.5)):
        m['white'].cyl((x, y, h / 2), r, h, seg=18).cyl((x, y, h + 0.12), r, 0.24, r2=r * 0.4, seg=18); m['paint'].cyl((x, y, h * 0.7), r * 1.012, h * 0.18, seg=18); m['steel'].cyl((x, y, h + 0.02), r * 1.03, 0.06, seg=18)
    for x, h, c in ((2.4, 5.6, 'steel'), (3.2, 4.4, 'white')):
        m[c].cyl((x, 1.6, h / 2), 0.32, h, seg=12).blob((x, 1.6, h), (0.32, 0.32, 0.22), seg=12, rings=6)
        for k in range(3):
            m['yellow'].cyl((x, 1.6, h * (0.35 + 0.25 * k)), 0.46, 0.07, seg=12)
    m['pink'].blob((2.6, -0.7, 1.25), (0.85, 0.85, 0.85), seg=16, rings=10)
    for a in range(5):
        c, s = math.cos(a * 1.257), math.sin(a * 1.257); m['steelDark'].tube([(2.6 + 0.8 * c, -0.7 + 0.8 * s, 0), (2.6 + 0.75 * c, -0.7 + 0.75 * s, 1.2)], [0.05] * 2, seg=5)
    m['yellow'].tube([(-2.4, 0.9, 1.0), (-2.4, 0.3, 1.0), (0.4, 0.3, 1.0), (2.4, 0.3, 1.0), (2.4, 1.3, 1.0)], [0.09] * 5, seg=6); m['steel'].tube([(-1.3, 2.0, 2.4), (0.4, 2.0, 2.7), (2.4, 1.6, 3.2)], [0.09] * 3, seg=6).tube([(0.4, 1.4, 0.7), (0.4, 0.5, 0.7), (2.6, 0.45, 0.7), (2.6, 0.0, 0.8)], [0.08] * 4, seg=6)
    m['cream'].box((-1.1, -3.0, 0), (1.5, -1.0, 1.5), bev=0.03); m['paint'].box((-1.2, -3.1, 1.5), (1.6, -0.9, 1.65), bev=0.02); m.windows('f', -3.0, [-0.6, 0.9], [0.55], 0.8, 0.5); m['dark'].box((0.0, -3.04, 0.05), (0.34, -2.98, 0.9), bev=0); m.windows('r', 1.5, [-2.0], [0.55], 1.2, 0.5)
    m.chimney(-0.9, 0.9, 4.8, 0.2, 'white', 'red'); m['fire'].cyl((-0.9, 0.9, 4.86), 0.09, 0.12, seg=8); m.done()

    m = Model('furnifab', 9)
    m.base(7.8)
    m['brick'].box((-3.4, -1.8, 0), (2.2, 3.2, 1.9), bev=0.03); m['white'].box((-3.45, -1.85, 1.75), (2.25, 3.25, 1.92), bev=0.01); m.sawtooth(-3.4, 2.2, -1.8, 3.2, 1.9, 0.95, 4, 'paint')
    m.windows('f', -1.8, [-2.7, -1.6], [0.6], 0.75, 0.75); m.windows('l', -3.4, [-1.1, 0.1, 1.3, 2.5], [0.6], 0.7, 0.75); m.windows('b', 3.2, [-2.6, -1.3, 0, 1.3], [0.6], 0.75, 0.75)
    for x in (-0.3, 1.2):
        m['woodDark'].box((x - 0.55, -1.86, 0.05), (x + 0.55, -1.79, 1.3), bev=0)
    m['brickDark'].box((2.4, 0.8, 0), (3.4, 2.6, 2.8), bev=0.03); m['slate'].box((2.3, 0.7, 2.8), (3.5, 2.7, 2.95), bev=0.02); m.windows('r', 3.4, [1.7], [0.6, 1.7], 1.0, 0.6); m.windows('f', 0.8, [2.9], [0.6, 1.7], 0.6, 0.6)
    m.chimney(2.9, 3.05, 4.6, 0.24, 'brick', None)
    m['purple'].box((-3.0, -3.2, 0.12), (-1.8, -2.6, 0.45), bev=0.06).box((-3.0, -2.7, 0.12), (-1.8, -2.5, 0.85), bev=0.05); m['wood'].box((-0.9, -3.2, 0.5), (0.1, -2.6, 0.58), bev=0.01)
    for x, y in ((-0.85, -3.15), (0.05, -3.15), (-0.85, -2.65), (0.05, -2.65)):
        m['wood'].box((x - 0.04, y - 0.04, 0.05), (x + 0.04, y + 0.04, 0.5), bev=0)
    m.container(2.6, -1.0, 0.05, 'purple', 'y', 2.2); m.container(2.6, -1.0, 0.68, 'orange', 'y', 2.2); m.done()

    m = Model('elecfab', 9)
    m.base(7.8)
    m['lawn'].box((-3.7, -3.7, 0.05), (3.7, -2.5, 0.09), bev=0)
    m['white'].box((-3.3, -1.7, 0), (3.3, 3.2, 2.4), bev=0.25); m.pane('f', -1.7, 0, 0.75, 5.6, 0.9); m.pane('l', -3.3, 0.7, 0.75, 3.8, 0.9); m.pane('r', 3.3, 0.7, 0.75, 3.8, 0.9); m.pane('b', 3.2, 0, 0.75, 5.6, 0.9)
    m['paint'].box((-3.32, -1.72, 1.95), (3.32, 3.22, 2.15), bev=0.2)
    for x in (-2.4, -1.2, 0.0):
        for y in (-0.6, 0.6, 1.8):
            m['solar'].prism([(x - 0.5, y - 0.4, 2.45), (x - 0.5, y + 0.4, 2.8), (x - 0.5, y + 0.4, 2.72), (x - 0.5, y - 0.4, 2.4)], (1.0, 0, 0))
    m['steel'].cyl((2.1, 1.4, 2.8), 0.08, 0.9, seg=6); m['white'].cyl((2.1, 1.25, 3.35), 0.12, 0.3, r2=0.72, axis=(0, -0.7, 0.7), seg=16); m['dark'].box((1.4, -0.9, 2.4), (2.7, -0.1, 2.8), bev=0.04)
    m['paint'].box((-0.7, -2.2, 0), (0.7, -1.6, 1.4), bev=0.06); m.pane('f', -2.2, 0, 0.1, 1.0, 1.0); m['pathway'].box((-0.5, -3.75, 0.05), (0.5, -2.2, 0.1), bev=0)
    for x in (-3.0, -1.9, 1.9, 3.0):
        m.tree(x, -3.1, 1.3, 'leaf2', 0.36)
    m['teal'].box((1.6, -2.45, 0.05), (3.0, -2.3, 0.6), bev=0.03); m.done()


# ---- On the land ---------------------------------------------------------------------------------------------
def land():
    m = Model('lumber', 9)
    m['pathway'].box((-1.6, -3.8, -0.05), (3.7, 1.6, 0.04), bev=0)
    m['log'].box((-0.4, -1.0, 0), (2.4, 1.0, 1.3), bev=0.03); m.gable('paint', -0.4, 2.4, -1.0, 1.0, 1.3, 0.85, over=0.2, wall='log')
    m['woodDark'].box((0.6, -1.04, 0.04), (1.1, -0.98, 0.95), bev=0); m.windows('f', -1.0, [0.1, 1.75], [0.5], 0.5, 0.4); m.windows('r', 2.4, [0], [0.5], 0.8, 0.4)
    m.logs(2.4, -2.8, 2.0, 'x', 4, 0.17); m.logs(-0.2, -2.6, 1.8, 'x', 3, 0.17)
    m['yellow'].box((-1.3, 0.2, 0.2), (-0.7, 0.9, 0.7), bev=0.04); m['steelDark'].tube([(-1.0, 0.5, 0.6), (-1.3, -0.3, 2.3), (-0.9, -1.5, 2.0)], [0.08, 0.07, 0.05], seg=6); m['dark'].blob((-0.9, -1.5, 1.8), (0.16, 0.16, 0.2), seg=6, rings=4)
    for x, y in ((-2.6, -2.6), (-3.1, -1.2), (-2.0, -1.0), (3.2, 2.0), (-0.6, 2.0)):
        m['bark'].cyl((x, y, 0.1), 0.15, 0.24, seg=7); m['logEnd'].cyl((x, y, 0.225), 0.12, 0.02, seg=7)
    for x, y, h in ((-3.0, 0.4, 2.8), (-2.6, 2.0, 3.3), (-3.2, 3.2, 2.7), (-1.2, 3.2, 3.2), (0.3, 3.0, 2.8), (1.8, 3.3, 3.3), (3.2, 3.2, 2.9), (-3.3, -3.3, 2.5)):
        pine(m, x, y, h)
    m.done()

    m = Model('farm', 9)
    m['soil'].box((-3.85, -0.5, -0.05), (3.85, 3.85, 0.05), bev=0)
    for k in range(9):
        y = -0.15 + k * 0.45
        m['crop' if k % 6 < 4 else 'cropGreen'].box((-3.7, y, 0.04), (3.7 if k > 3 else 0.4, y + 0.26, 0.42 if k % 6 < 4 else 0.28), bev=0.07)
    m['pathway'].box((-3.85, -3.85, -0.05), (3.85, -0.5, 0.04), bev=0)
    m['paint'].box((0.9, -1.9, 0), (3.2, 0.9, 1.7), bev=0.03); m.gable('slate', 0.9, 3.2, -1.9, 0.9, 1.7, 1.15, over=0.18, along='y', wall='paint')
    m['white'].box((1.5, -1.95, 0.04), (2.6, -1.88, 1.3), bev=0); m['paint'].box((1.6, -1.98, 0.1), (2.02, -1.93, 1.2), bev=0).box((2.08, -1.98, 0.1), (2.5, -1.93, 1.2), bev=0); m['white'].box((1.8, -1.96, 1.75), (2.3, -1.9, 2.2), bev=0)
    m['steel'].cyl((0.2, -1.1, 1.5), 0.55, 3.0, seg=14).blob((0.2, -1.1, 3.0), (0.55, 0.55, 0.4), seg=14, rings=6)
    m['cream'].box((-3.2, -2.7, 0), (-1.6, -1.4, 1.1), bev=0.03); m.gable('terracotta', -3.2, -1.6, -2.7, -1.4, 1.1, 0.65, wall='cream'); m.windows('f', -2.7, [-2.8, -2.0], [0.4], 0.36, 0.38); m['woodDark'].box((-2.55, -2.74, 0.04), (-2.25, -2.68, 0.7), bev=0)
    m['green'].box((-0.9, -3.0, 0.25), (-0.1, -2.6, 0.6), bev=0.04).box((-0.45, -3.02, 0.6), (-0.1, -2.58, 0.95), bev=0.03); m['dark'].cyl((-0.25, -2.8, 0.26), 0.26, 0.62, axis=(0, 1, 0), seg=10).cyl((-0.8, -2.8, 0.16), 0.16, 0.5, axis=(0, 1, 0), seg=10)
    for x, y in ((-1.2, -1.5), (-0.8, -1.35), (-1.0, -1.0)):
        m['crop'].cyl((x, y, 0.2), 0.2, 0.36, axis=(1, 0, 0), seg=10)
    m.tree(-3.4, -1.1, 1.7); m.tree(3.5, -3.2, 1.5, 'leaf2'); m.done()

    m = Model('mine', 9)
    m['soil'].box((-3.8, -3.8, -0.05), (3.8, 3.8, 0.03), bev=0)
    m['concrete'].box((-1.1, 0.0, 0), (1.3, 2.2, 0.9), bev=0.04)
    for sx in (-1, 1):
        for y0, y1 in ((0.2, 0.9), (2.0, 1.3)):
            m['paint'].tube([(0.1 + sx * 1.0, y0, 0.8), (0.1 + sx * 0.35, y1, 4.8)], [0.09] * 2, seg=5)
        m['paint'].tube([(0.1 + sx * 0.35, 1.0, 4.7), (0.1 + sx * 0.7, 3.4, 0.2)], [0.08] * 2, seg=5)
    for z, w in ((1.9, 0.83), (3.1, 0.62), (4.1, 0.47)):
        for y in (1.1 - w * 0.85, 1.1 + w * 0.85):
            m['paint'].box((0.1 - w, y - 0.05, z), (0.1 + w, y + 0.05, z + 0.1), bev=0)
        for x in (0.1 - w, 0.1 + w):
            m['paint'].box((x - 0.05, 1.1 - w * 0.85, z), (x + 0.05, 1.1 + w * 0.85, z + 0.1), bev=0)
    m['steelDark'].cyl((0.1, 1.1, 5.1), 0.62, 0.12, axis=(1, 0, 0), seg=18); m['yellow'].cyl((0.1, 1.1, 5.1), 0.42, 0.14, axis=(1, 0, 0), seg=14); m['steelDark'].box((-0.4, 0.8, 4.75), (0.6, 1.4, 4.85), bev=0)
    m['steel'].box((1.9, 0.6, 0), (3.5, 2.8, 1.8), bev=0.03); m.gable('slate', 1.9, 3.5, 0.6, 2.8, 1.8, 0.5, along='y', wall='steel'); m.windows('f', 0.6, [2.7], [0.8], 0.9, 0.5); m.windows('r', 3.5, [1.7], [0.8], 1.2, 0.5)
    m['steelDark'].prism([(-1.0, 0.6, 0.8), (-1.0, 0.6, 1.0), (-2.7, -1.6, 2.2), (-2.7, -1.6, 2.0)], (0.35, -0.27, 0)); m['steelDark'].box((-2.7, -1.9, 0), (-2.55, -1.75, 2.0), bev=0)
    m['ore'].cyl((-2.6, -2.3, 0.62), 1.15, 1.3, r2=0.08, seg=11).cyl((-1.2, -3.0, 0.36), 0.7, 0.75, r2=0.06, seg=9); m['rock'].cyl((-2.9, 2.6, 0.5), 1.0, 1.0, r2=0.1, seg=9)
    m['yellow'].box((1.2, -2.6, 0.25), (2.3, -1.9, 0.75), bev=0.04).box((1.9, -2.55, 0.7), (2.35, -1.95, 1.15), bev=0.03); m['ore'].blob((1.5, -2.25, 0.8), (0.4, 0.3, 0.2), seg=8, rings=4)
    for x in (1.45, 2.1):
        m['dark'].cyl((x, -2.25, 0.22), 0.22, 0.85, axis=(0, 1, 0), seg=10)
    m.done()

    m = Model('well', 9)
    m['pathway'].box((-3.7, -3.7, -0.05), (3.7, 3.7, 0.03), bev=0)
    m['concrete'].box((-2.4, 0.4, 0), (2.0, 1.8, 0.2), bev=0.02)
    for y in (0.75, 1.45):
        m['paint'].tube([(-0.9, y, 0.2), (-0.2, 1.1, 2.5)], [0.09] * 2, seg=5).tube([(0.5, y, 0.2), (-0.2, 1.1, 2.5)], [0.09] * 2, seg=5)
    m['steelDark'].box((0.9, 0.7, 0.2), (1.8, 1.5, 0.8), bev=0.05); m['steelDark'].cyl((-1.95, 1.1, 0.5), 0.1, 0.7, seg=8); m['dark'].cyl((-1.95, 1.1, 0.24), 0.3, 0.1, seg=10)
    for x in (-2.5, -0.9):
        m['white'].cyl((x, -1.8, 0.85), 0.7, 1.7, seg=16).cyl((x, -1.8, 1.8), 0.7, 0.2, r2=0.2, seg=16); m['paint'].cyl((x, -1.8, 1.2), 0.71, 0.25, seg=16)
    m['steel'].tube([(-1.95, 1.1, 0.4), (-1.95, 0.0, 0.4), (-2.5, -1.2, 0.4)], [0.07] * 3, seg=6)
    m['steel'].box((0.9, -2.9, 0), (2.9, -1.6, 1.2), bev=0.03); m['slate'].box((0.8, -3.0, 1.2), (3.0, -1.5, 1.32), bev=0.02); m.windows('f', -2.9, [2.3], [0.5], 0.7, 0.4); m['dark'].box((1.2, -2.94, 0.04), (1.6, -2.88, 0.85), bev=0)
    m['oil'].cyl((2.6, 2.7, 0.04), 0.6, 0.03, seg=12).cyl((-3.0, 2.8, 0.04), 0.45, 0.03, seg=12); m.done()
    m = Model('well_arm')                       # the pump's beam: nods about its origin
    m['paint'].box((-1.75, -0.13, -0.08), (1.3, 0.13, 0.17), bev=0.02); m['paint'].cyl((-1.75, 0, -0.15), 0.42, 0.24, axis=(0, 1, 0), seg=12); m['steelDark'].box((0.8, -0.3, -0.45), (1.4, 0.3, 0.05), bev=0.04)
    m['dark'].box((-2.17, -0.03, -1.5), (-2.11, 0.03, -0.2), bev=0); m.done()


def pine(m, x, y, h, mat='pine'):
    m['bark'].cyl((x, y, h * 0.1), 0.09, h * 0.22, seg=5)
    for k in range(3):
        z = h * (0.2 + 0.25 * k); m[mat].cyl((x, y, z + h * 0.17), 0.62 * (1 - 0.27 * k) * h / 2.8, h * 0.36, r2=0.03, seg=7, smooth=False)


# ---- Transport and town ---------------------------------------------------------------------------------------
def transport():
    m = Model('station', 9)
    m.base(7.8)
    m['concrete'].box((-3.8, 1.7, 0), (3.8, 3.7, 0.4), bev=0.03); m['yellow'].box((-3.8, 3.5, 0.4), (3.8, 3.6, 0.42), bev=0).box((-3.8, 1.75, 0.4), (3.8, 1.85, 0.42), bev=0)
    for x in (-3.0, -1.0, 1.0, 3.0):
        m['steelDark'].box((x - 0.07, 2.6, 0.4), (x + 0.07, 2.74, 2.0), bev=0)
    m['paint'].prism([(-3.6, 1.8, 2.2), (-3.6, 2.67, 1.95), (-3.6, 3.6, 2.2), (-3.6, 3.6, 2.3), (-3.6, 2.67, 2.05), (-3.6, 1.8, 2.3)], (7.2, 0, 0))
    m['brick'].box((-3.2, -1.8, 0), (0.6, 0.6, 1.9), bev=0.03); m.gable('slate', -3.2, 0.6, -1.8, 0.6, 1.9, 0.9, over=0.2, wall='brick'); m['white'].box((-1.8, -2.0, 0), (-0.8, -1.7, 2.6), bev=0.03); m['dark'].cyl((-1.3, -2.02, 2.2), 0.28, 0.06, axis=(0, 1, 0), seg=14); m['white'].cyl((-1.3, -2.05, 2.2), 0.22, 0.06, axis=(0, 1, 0), seg=14); m.gable('slate', -1.8, -0.8, -2.0, -1.0, 2.6, 0.5, over=0.1, along='y', wall='white')
    m['woodDark'].box((-1.55, -2.04, 0.05), (-1.05, -1.98, 1.1), bev=0); m.windows('f', -1.8, [-2.6, 0.0], [0.6], 0.7, 0.75); m.windows('b', 0.6, [-2.5, -1.3, -0.1], [0.6], 0.7, 0.75); m.windows('l', -3.2, [-0.6], [0.6], 1.2, 0.75)
    cs = ['red', 'blue', 'yellow', 'teal', 'orange', 'green']
    for k in range(3):
        for j in range(2 if k != 1 else 1):
            m.container(2.4, -2.9 + k * 0.72, 0.05 + j * 0.62, cs[(k * 2 + j) % 6], 'x', 1.9)
    m['yellow'].box((1.2, -0.4, 0), (1.4, -0.2, 3.0), bev=0.01).box((3.5, -0.4, 0), (3.7, -0.2, 3.0), bev=0.01).box((1.2, 1.2, 0), (1.4, 1.4, 3.0), bev=0.01).box((3.5, 1.2, 0), (3.7, 1.4, 3.0), bev=0.01)
    m['yellow'].box((1.1, -0.45, 3.0), (3.8, -0.15, 3.25), bev=0.02).box((1.1, 1.15, 3.0), (3.8, 1.45, 3.25), bev=0.02).box((2.2, -0.45, 3.25), (2.6, 1.45, 3.45), bev=0.02); m['dark'].box((2.35, 0.4, 1.6), (2.45, 0.5, 3.3), bev=0); m.container(2.4, 0.45, 1.05, 'orange', 'x', 1.7)
    m.done()

    m = Model('depot', 9)
    m.base(7.8, 'asphalt')
    m['white'].box((-3.5, 0.4, 0), (3.5, 3.4, 2.4), bev=0.04); m['paint'].box((-3.55, 0.35, 1.7), (3.55, 3.45, 2.1), bev=0.01); m['slate'].box((-3.6, 0.3, 2.4), (3.6, 3.5, 2.55), bev=0.02)
    for k in range(5):
        x = -2.7 + k * 1.35; m['steelDark'].box((x - 0.48, 0.34, 0.25), (x + 0.48, 0.41, 1.45), bev=0); m['dark'].box((x - 0.55, 0.1, 0), (x + 0.55, 0.4, 0.28), bev=0.01); m['yellow'].box((x - 0.55, 0.08, 0.2), (x + 0.55, 0.11, 0.28), bev=0)
    m['steel'].cyl((-1.6, 1.6, 3.2), 0.06, 1.4, seg=6).cyl((1.6, 1.6, 3.2), 0.06, 1.4, seg=6); m['paint'].box((-2.2, 1.5, 3.0), (2.2, 1.7, 4.2), bev=0.05); m['lamp'].box((-1.8, 1.44, 3.35), (0.7, 1.5, 3.55), bev=0).box((-1.8, 1.44, 3.7), (0.7, 1.5, 3.9), bev=0); m['lamp'].prism([(0.95, 1.5, 3.3), (0.95, 1.5, 3.9), (1.7, 1.5, 3.6)], (0, -0.06, 0))
    cs = ['red', 'teal', 'yellow', 'blue', 'orange']
    for k in range(4):
        for j in range([2, 3, 1, 2][k]):
            m.container(-2.8 + (k // 2) * 0.05, -3.2 + k * 0.7, 0.05 + 0.62 * j, cs[(k + j * 2) % 5], 'x', 1.7)
    m['white'].box((1.6, -3.5, 0), (3.4, -2.4, 1.1), bev=0.03); m['slate'].box((1.5, -3.6, 1.1), (3.5, -2.3, 1.2), bev=0.01); m.windows('b', -2.4, [2.1, 2.9], [0.4], 0.5, 0.45); m.windows('l', 1.6, [-2.95], [0.4], 0.6, 0.45)
    m.done()

    m = Model('airport', 17)
    m.base(15.8, 'lawn')
    m['asphalt'].box((-7.8, 4.4, 0.03), (7.8, 7.4, 0.1), bev=0).box((-6.2, -2.2, 0.03), (6.8, 3.2, 0.1), bev=0).box((-6.2, 3.0, 0.03), (-4.4, 4.6, 0.1), bev=0).box((5.0, 3.0, 0.03), (6.8, 4.6, 0.1), bev=0)
    for k in range(9):
        m['white'].box((-6.4 + k * 1.5, 5.82, 0.1), (-5.6 + k * 1.5, 5.98, 0.115), bev=0)
    for s in (-1, 1):
        for k in range(5):
            m['white'].box((s * 7.35 - 0.3, 4.75 + k * 0.52, 0.1), (s * 7.35 + 0.3, 4.98 + k * 0.52, 0.115), bev=0)
        for k in range(8):
            m['lamp'].blob((-7.0 + k * 2.0, 5.9 + s * 1.62, 0.16), (0.09, 0.09, 0.09), seg=6, rings=4)
    m['yellow'].box((-5.35, -1.2, 0.1), (-5.25, 5.4, 0.115), bev=0).box((5.85, -1.2, 0.1), (5.95, 5.4, 0.115), bev=0).box((-5.35, 0.45, 0.1), (5.95, 0.55, 0.115), bev=0)
    m['white'].box((-4.6, -5.6, 0), (3.0, -2.8, 1.9), bev=0.08)
    m['paint'].prism([(-4.9, -6.0, 1.95), (-4.9, -2.5, 2.35), (-4.9, -2.5, 2.55), (-4.9, -6.0, 2.12)], (8.2, 0, 0)); m.pane('b', -2.8, -0.8, 0.3, 7.0, 1.3); m.pane('f', -5.6, -0.8, 0.3, 7.0, 1.2); m['dark'].box((-1.5, -5.66, 0.05), (-0.1, -5.58, 1.1), bev=0)
    for x in (-2.8, 1.2):
        m['steel'].box((x - 0.22, -2.9, 0.9), (x + 0.22, -0.9, 1.35), bev=0.04); m['steelDark'].cyl((x, -1.1, 0.5), 0.1, 0.9, seg=6)
    m['concrete'].cyl((5.0, -4.4, 2.6), 0.55, 5.2, r2=0.45, seg=12); m['window'].cyl((5.0, -4.4, 5.55), 0.8, 0.8, r2=1.05, seg=8, smooth=False); m['white'].cyl((5.0, -4.4, 6.05), 1.12, 0.2, seg=8, smooth=False).cyl((5.0, -4.4, 5.1), 0.85, 0.16, seg=8, smooth=False); m['steel'].cyl((5.0, -4.4, 6.7), 0.04, 1.2, seg=5); m['fire'].blob((5.0, -4.4, 7.3), (0.09, 0.09, 0.09), seg=6, rings=4)
    m['steel'].cyl((-6.2, -4.3, 0.2), 1.5, 3.0, axis=(0, 1, 0), seg=20); m['dark'].box((-7.3, -2.82, 0.05), (-5.1, -2.77, 1.1), bev=0); m['asphalt'].box((-4.6, -7.7, 0.03), (6.8, -6.3, 0.1), bev=0)
    for k in range(7):
        m['white'].box((-4.2 + k * 0.9, -7.55, 0.1), (-4.15 + k * 0.9, -6.5, 0.115), bev=0)
    for k, c in ((0, 'red'), (2, 'blue'), (3, 'white'), (5, 'yellow')):
        m[c].box((-3.95 + k * 0.9, -7.4, 0.2), (-3.5 + k * 0.9, -6.6, 0.42), bev=0.06); m['dark'].box((-3.9 + k * 0.9, -7.2, 0.4), (-3.55 + k * 0.9, -6.75, 0.6), bev=0.05)
    m['orange'].cyl((7.3, 3.7, 1.35), 0.16, 0.8, axis=(1, 0, 0), r2=0.08, seg=8); m['steel'].cyl((6.9, 3.7, 0.75), 0.03, 1.4, seg=5)
    for x, y in ((-7.3, -7.2), (-6.0, -7.1), (7.3, -7.2), (7.3, -5.6), (7.3, -2.0), (-7.3, -0.8), (-7.3, 1.2)):
        m.tree(x, y, 1.8, 'leaf', 0.5)
    m.done()

    m = Model('park')
    m.base(3.8, 'lawn')
    m['pathway'].cyl((0, 0, 0.07), 0.95, 0.04, seg=20).box((-0.22, -1.9, 0.05), (0.22, 1.9, 0.085), bev=0).box((-1.9, -0.22, 0.05), (1.9, 0.22, 0.085), bev=0)
    m['stone'].lathe([(0.0, 0.05), (0.6, 0.05), (0.62, 0.3), (0.52, 0.3), (0.5, 0.2), (0.0, 0.2)], seg=18); m['water'].cyl((0, 0, 0.23), 0.5, 0.04, seg=18); m['stone'].cyl((0, 0, 0.4), 0.09, 0.5, seg=8).cyl((0, 0, 0.66), 0.08, 0.08, r2=0.26, seg=12); m['water'].blob((0, 0, 0.72), (0.2, 0.2, 0.12), seg=8, rings=5)
    for x, y, h, c in ((-1.3, -1.3, 1.8, 'leaf'), (1.35, 1.2, 2.0, 'leaf'), (-1.25, 1.3, 1.5, 'leaf2'), (1.4, -1.35, 1.4, 'leaf2'), (0.75, 1.55, 1.2, 'leaf2'), (-1.6, 0.6, 1.2, 'leaf')):
        m.tree(x, y, h, c, 0.46)
    for x, y in ((-0.75, -1.1), (0.75, -1.1)):
        m['wood'].box((x - 0.25, y - 0.09, 0.2), (x + 0.25, y + 0.09, 0.26), bev=0).box((x - 0.25, y + 0.06, 0.26), (x + 0.25, y + 0.1, 0.44), bev=0)
    for x, y, c in ((0.6, -1.65, 'pink'), (1.0, -0.6, 'yellow'), (-0.6, 0.75, 'pink'), (-0.55, 1.6, 'red')):
        m[c].blob((x, y, 0.13), (0.16, 0.16, 0.1), seg=6, rings=4)
    m.done()

    m = Model('truck')                             # front -Y; about 1.5 long
    m['dark'].box((-0.27, -0.72, 0.12), (0.27, 0.75, 0.22), bev=0.01)
    m['paint'].box((-0.29, -0.76, 0.18), (0.29, -0.3, 0.72), bev=0.05); m['window'].box((-0.25, -0.775, 0.42), (0.25, -0.74, 0.64), bev=0).box((-0.3, -0.66, 0.42), (0.3, -0.45, 0.62), bev=0); m['lamp'].box((-0.24, -0.775, 0.24), (-0.12, -0.75, 0.32), bev=0).box((0.12, -0.775, 0.24), (0.24, -0.75, 0.32), bev=0); m['red'].box((-0.26, 0.74, 0.2), (0.26, 0.765, 0.26), bev=0)
    m['steel'].box((-0.3, -0.26, 0.22), (0.3, 0.75, 0.28), bev=0.01)
    for y in (-0.5, 0.25, 0.55):
        m['dark'].cyl((0, y, 0.13), 0.13, 0.6, axis=(1, 0, 0), seg=9)
    m.done()
    m = Model('truck_load')                        # what's on it: tinted by the cargo
    m['paint'].box((-0.27, -0.22, 0.28), (0.27, 0.23, 0.72), bev=0.03).box((-0.27, 0.27, 0.28), (0.27, 0.72, 0.72), bev=0.03); m['white'].box((-0.275, -0.03, 0.27), (0.275, 0.05, 0.725), bev=0).box((-0.275, 0.46, 0.27), (0.275, 0.54, 0.725), bev=0); m.done()
    m = Model('crate')
    m['paint'].box((-0.22, -0.22, 0), (0.22, 0.22, 0.42), bev=0.03); m['woodDark'].box((-0.23, -0.05, 0.0), (0.23, 0.05, 0.43), bev=0); m.done()
    for name, h in (('car_a', 0.42), ('car_b', 0.52)):
        m = Model(name)
        b = name == 'car_b'
        m['paint'].box((-0.22, -0.46, 0.1), (0.22, 0.46, 0.29), bev=0.05); m['window'].box((-0.19, -0.2, 0.28), (0.19, 0.42 if b else 0.3, h), bev=0.05); m['paint'].box((-0.17, -0.13, h - 0.03), (0.17, 0.38 if b else 0.22, h + 0.02), bev=0.02)
        m['lamp'].box((-0.19, -0.475, 0.18), (-0.09, -0.45, 0.24), bev=0).box((0.09, -0.475, 0.18), (0.19, -0.45, 0.24), bev=0); m['red'].box((-0.19, 0.45, 0.18), (0.19, 0.47, 0.23), bev=0)
        for y in (-0.28, 0.28):
            m['dark'].cyl((0, y, 0.1), 0.1, 0.46, axis=(1, 0, 0), seg=8)
        m.done()
    m = Model('loco')                              # front -Y; about 3.2 long
    m['dark'].box((-0.42, -1.55, 0.18), (0.42, 1.55, 0.42), bev=0.03); m['paint'].box((-0.45, -1.6, 0.4), (0.45, -0.7, 1.35), bev=0.1).box((-0.4, -0.7, 0.4), (0.4, 1.55, 1.12), bev=0.06); m['yellow'].box((-0.46, -1.55, 0.62), (0.46, 1.5, 0.74), bev=0.02)
    m['window'].box((-0.36, -1.63, 0.9), (0.36, -1.55, 1.22), bev=0).box((-0.47, -1.35, 0.9), (0.47, -0.95, 1.2), bev=0); m['lamp'].box((-0.32, -1.63, 0.5), (-0.16, -1.57, 0.6), bev=0).box((0.16, -1.63, 0.5), (0.32, -1.57, 0.6), bev=0); m['steelDark'].box((-0.25, -0.4, 1.12), (0.25, 0.3, 1.22), bev=0.02).cyl((0, 0.8, 1.2), 0.16, 0.2, seg=10)
    for y in (-1.2, -0.7, 0.7, 1.2):
        m['steelDark'].cyl((0, y, 0.18), 0.18, 0.76, axis=(1, 0, 0), seg=10)
    m.done()
    m = Model('wagon')
    m['dark'].box((-0.42, -1.45, 0.24), (0.42, 1.45, 0.4), bev=0.02)
    for y in (-1.1, -0.7, 0.7, 1.1):
        m['steelDark'].cyl((0, y, 0.18), 0.18, 0.76, axis=(1, 0, 0), seg=10)
    m.done()
    m = Model('wagon_load')
    for y in (-0.72, 0.72):
        m['paint'].box((-0.42, y - 0.68, 0.4), (0.42, y + 0.68, 1.15), bev=0.03)
        for k in range(4):
            m['white'].box((-0.43, y - 0.5 + k * 0.32, 0.45), (0.43, y - 0.47 + k * 0.32, 1.1), bev=0)
    m.done()
    m = Model('plane')                             # front -Y; about 4.4 long
    m['white'].tube([(0, -2.25, 0.62), (0, -2.05, 0.68), (0, -1.6, 0.74), (0, 0.9, 0.76), (0, 1.7, 0.86), (0, 2.25, 0.98)], [0.06, 0.24, 0.38, 0.38, 0.24, 0.07], seg=12)
    m['paint'].prism([(-0.05, 1.45, 0.95), (-0.05, 2.25, 0.98), (-0.05, 2.4, 1.95), (-0.05, 1.95, 1.95)], (0.1, 0, 0))
    for s in (-1, 1):
        m['steel'].prism([(s * 0.2, -0.55, 0.62), (s * 2.3, 0.65, 0.78), (s * 2.3, 0.95, 0.78), (s * 0.2, 0.45, 0.62)], (0, 0, 0.07)); m['paint'].prism([(s * 2.26, 0.65, 0.78), (s * 2.36, 0.65, 0.78), (s * 2.4, 1.0, 1.15), (s * 2.3, 1.0, 1.15)], (0, 0.12, 0))
        m['steel'].prism([(s * 0.1, 1.75, 0.95), (s * 0.9, 2.15, 1.0), (s * 0.9, 2.35, 1.0), (s * 0.1, 2.2, 0.95)], (0, 0, 0.05)); m['paint'].cyl((s * 0.85, -0.15, 0.5), 0.17, 0.6, axis=(0, 1, 0), seg=10); m['dark'].cyl((s * 0.85, -0.46, 0.5), 0.13, 0.02, axis=(0, 1, 0), seg=10)
        for k in range(8):
            m['window'].box((s * 0.375 - 0.02, -1.25 + k * 0.32, 0.8), (s * 0.375 + 0.02, -1.13 + k * 0.32, 0.92), bev=0)
    m['paint'].box((-0.388, -1.5, 0.66), (0.388, 1.0, 0.72), bev=0); m['window'].box((-0.2, -2.0, 0.84), (0.2, -1.82, 0.97), bev=0); m['dark'].cyl((0, -1.5, 0.12), 0.12, 0.12, axis=(1, 0, 0), seg=8).cyl((-0.4, 0.3, 0.12), 0.12, 0.12, axis=(1, 0, 0), seg=8).cyl((0.4, 0.3, 0.12), 0.12, 0.12, axis=(1, 0, 0), seg=8); m['steel'].cyl((0, -1.5, 0.3), 0.03, 0.4, seg=5).cyl((-0.4, 0.3, 0.35), 0.03, 0.45, seg=5).cyl((0.4, 0.3, 0.35), 0.03, 0.45, seg=5)
    m.done()


def scenery():
    lump = lambda seed, k=0.25: (lambda p: p * (1 + k * noise.noise(p * 1.7 + Vector((seed, seed * 2, 0)))))
    m = Model('tree_a'); m['bark'].cyl((0, 0, 0.4), 0.11, 0.8, seg=5); m['paint'].blob((0, 0, 1.35), (0.72, 0.72, 0.8), seg=8, rings=5, shape=lump(1)); m.done()
    m = Model('tree_b'); pine(m, 0, 0, 2.7, 'paint'); m.done()
    m = Model('tree_c'); m['white'].cyl((0, 0, 0.45), 0.07, 0.9, seg=5); m['paint'].blob((0, 0, 1.5), (0.45, 0.45, 0.95), seg=7, rings=5, shape=lump(4, 0.2)); m.done()
    m = Model('rock_ore'); m['rock'].blob((0, 0, 0.22), (0.6, 0.5, 0.42), seg=7, rings=4, shape=lump(2, 0.5)); m['ore'].blob((0.42, 0.2, 0.16), (0.4, 0.34, 0.36), seg=6, rings=4, shape=lump(3, 0.5)); m.done()
    m = Model('tuft'); [m['paint'].cyl((x, y, 0.16), 0.05, 0.34, r2=0.012, axis=(ax, ay, 1), seg=4) for x, y, ax, ay in ((0, 0, 0, 0), (0.1, 0.05, 0.3, 0.1), (-0.1, 0.03, -0.3, 0.1), (0.02, -0.1, 0, -0.35), (0, 0.12, 0.1, 0.3))]; m.done()
    m = Model('seep'); m['oil'].cyl((0, 0, 0.02), 0.75, 0.05, seg=11).cyl((0.7, 0.4, 0.02), 0.34, 0.05, seg=9); m['rock'].blob((-0.6, 0.45, 0.08), (0.22, 0.18, 0.15), seg=6, rings=4); m.done()
    m = Model('lamp_post'); m['steelDark'].cyl((0, 0, 0.75), 0.035, 1.5, seg=5).box((-0.03, -0.42, 1.46), (0.03, 0.0, 1.51), bev=0); m['lamp'].box((-0.06, -0.46, 1.4), (0.06, -0.24, 1.46), bev=0); m.done()
    m = Model('crossing'); m['white'].cyl((0, 0, 0.55), 0.04, 1.1, seg=5); m['red'].box((-0.26, -0.03, 0.98), (0.26, 0.0, 1.06), bev=0, frame=Matrix.Translation((0, 0, 1.02)) @ Matrix.Rotation(0.6, 4, 'Y') @ Matrix.Translation((0, 0, -1.02))); m['white'].box((-0.26, -0.035, 0.98), (0.26, 0.005, 1.06), bev=0, frame=Matrix.Translation((0, 0, 1.02)) @ Matrix.Rotation(-0.6, 4, 'Y') @ Matrix.Translation((0, 0, -1.02))); m['dark'].box((-0.18, -0.05, 0.7), (0.18, 0.01, 0.82), bev=0); m['fire'].blob((-0.1, -0.06, 0.76), (0.045, 0.03, 0.045), seg=6, rings=4).blob((0.1, -0.06, 0.76), (0.045, 0.03, 0.045), seg=6, rings=4); m.done()
    # Building sites: a scaffold (one tile, stretched for bigger lots) and a tower crane
    m = Model('scaffold')
    for x in (-1.5, 0, 1.5):
        for y in (-1.5, 1.5):
            m['yellow'].box((x - 0.05, y - 0.05, 0), (x + 0.05, y + 0.05, 2.2), bev=0)
    for z in (0.75, 1.5, 2.2):
        for y in (-1.5, 1.5):
            m['yellow'].box((-1.55, y - 0.04, z - 0.04), (1.55, y + 0.04, z + 0.04), bev=0); m['wood'].box((-1.5, y - (0.0 if y < 0 else 0.35), z - 0.1), (1.5, y + (0.35 if y < 0 else 0.0), z - 0.05), bev=0)
        for x in (-1.5, 1.5):
            m['yellow'].box((x - 0.04, -1.5, z - 0.04), (x + 0.04, 1.5, z + 0.04), bev=0)
    m['concrete'].box((-1.2, -1.2, 0), (1.2, 1.2, 0.5), bev=0.02); m.done()
    m = Model('crane')
    for x in (-0.18, 0.18):
        for y in (-0.18, 0.18):
            m['yellow'].box((x - 0.04, y - 0.04, 0), (x + 0.04, y + 0.04, 6.0), bev=0)
    for k in range(8):
        m['yellow'].box((-0.2, -0.2, 0.7 * k + 0.5), (0.2, -0.16, 0.7 * k + 0.56), bev=0).box((-0.2, 0.16, 0.7 * k + 0.8), (0.2, 0.2, 0.7 * k + 0.86), bev=0)
    m['concrete'].box((-0.5, -0.5, 0), (0.5, 0.5, 0.3), bev=0.02); m['yellow'].box((-0.12, -3.2, 6.0), (0.12, 1.3, 6.2), bev=0.01).box((-0.05, -0.05, 6.2), (0.05, 0.05, 6.9), bev=0); m['concrete'].box((-0.2, 0.9, 5.6), (0.2, 1.3, 6.0), bev=0.02); m['white'].box((0.1, -0.5, 5.6), (0.4, -0.1, 6.0), bev=0.02)
    m['dark'].tube([(0, -3.1, 6.2), (0, 0, 6.9), (0, 1.2, 6.2)], [0.02] * 3, seg=4).box((-0.01, -2.6, 3.6), (0.01, -2.58, 6.0), bev=0); m['orange'].box((-0.3, -2.75, 3.4), (0.3, -2.43, 3.6), bev=0.01); m.done()


homes(); shops(); factories(); land(); transport(); scenery()

# Light and wear, baked into vertex colours.
K.bake_shading(ao_dist=1.3, ao_rays=28, ao=0.72, edge=0.14, grime=0.07, grime_scale=0.9, base=0.95)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
K.export_glb(OUT)
for o in [o for o in bpy.context.scene.objects if o.type == 'EMPTY']:
    print(f'{o.name:12}', sum(len(p.vertices) - 2 for c in o.children for p in c.data.polygons), 'triangles')
print('wrote', OUT, os.path.getsize(OUT) // 1024, 'KB')
