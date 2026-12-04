"""Ironwing's hangar (enemy type "hangar"): a hardened aircraft shelter (docs/IRONWING.md, "Earth's buildings").

Builds the model with the style sheet in kit.py, saves blender/ironwing/shelter.blend and renders
games/ironwing/sprites/hangar.png (38 x 42 field units, the doors at the bottom of the picture like the code
drawing's; the game turns it to the base's taxiway).
Headless, from the repository root:   .blender-venv/bin/python blender/ironwing/shelter.py [preview.png]

What makes it a hardened aircraft shelter from above: a long, low arch of concrete, cast in sections (the seams
across it), painted in big blobs of camouflage; a thick headwall at the front with two heavy sliding doors on a
track and a striped sill; at the back the exhaust vent with its blast deflector. Real ones are 20 to 25 m wide;
here 1.35 units a metre, wide enough for the F-35A parked on the base. No marking: the army hides these.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402
import bmesh  # noqa: E402  (after bpy, which kit imports)

W, H = 38, 42          # sprites.js: ["hangar", 38, 42, ...]
HW, HH = 16.4, 9.0     # the arch's half width and height


sc = K.setup(W, H)
M = {
    'concrete': K.camo('has_camo', '#b9b19d', '#8c8566', scale=0.03, amount=0.55, rough=0.9),
    'seam': K.mat('has_seam', '#4c473d', 0.9),
    'wall': K.mat('has_wall', '#a9a18c', 0.9),
    'door': K.mat('has_door', '#6b6e5a', 0.55, metal=0.4),
    'door_rib': K.mat('has_door_rib', '#565946', 0.55, metal=0.4),
    'yellow': K.mat('has_yellow', '#e2b83a', 0.6),
    'soot': K.mat('has_soot', '#2a2622', 0.9),
    'metal': K.mat('has_metal', 'gunmetal', 0.4, metal=0.7),
}


def arch(name, y0, y1, grow, material, seg=28):
    """The arch from y0 to y1: a flattened half-ellipse in X and Z, `grow` units bigger all round."""
    bm = bmesh.new()
    rows = []
    for y in (y0, y1):
        row = []
        for i in range(seg + 1):
            t = math.pi * i / seg
            c, s = math.cos(t), math.sin(t)
            row.append(bm.verts.new(((HW + grow) * math.copysign(abs(c) ** 0.8, c), y, (HH + grow) * s ** 0.7)))
        rows.append(row)
    a, b = rows
    for i in range(seg):
        bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    bm.faces.new(a)
    bm.faces.new(list(reversed(b)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return K.obj(name, bm, material, True)


# The doors face -Y (the bottom of the picture: sprites.js draws them at +y, which is down the screen).
front, back = -17.0, 17.4
K.box('apron', (-17.5, 17.5), (front - 3.0, front + 0.2), (-0.2, 0.2), M['wall'], bevel=0.1)
arch('seams', front + 0.5, back - 0.5, -0.12, M['seam'])
sections = 6
L = (back - 0.5) - (front + 0.5)
for k in range(sections):
    y0 = front + 0.5 + L * k / sections + 0.22
    y1 = front + 0.5 + L * (k + 1) / sections - 0.22
    arch('section', y0, y1, 0.0, M['concrete'])
# The headwall at the front, the doors on their track, the striped sill.
K.box('headwall', (-17.8, 17.8), (front - 0.6, front + 1.4), (0, 10.4), M['wall'], bevel=0.3)
for s in (-1, 1):
    K.box('door', sorted((s * 0.15, s * 13.0)), (front - 1.9, front - 0.5), (0, 8.6), M['door'], bevel=0.12)
    for k in range(4):
        x = s * (2.0 + k * 3.0)
        K.box('door_rib', (x - 0.35, x + 0.35), (front - 2.05, front - 1.8), (0.5, 8.3), M['door_rib'], bevel=0.03)
for k in range(9):
    x = -13.5 + k * 3.0
    K.box('sill', (x, x + 1.5), (front - 2.9, front - 2.1), (0.2, 0.35), M['yellow'], bevel=0)
K.box('track', (-17.5, 17.5), (front - 2.2, front - 1.95), (0.2, 0.4), M['metal'], bevel=0)
# At the back: the exhaust vent in the end wall, and the blast deflector before it.
K.box('endwall', (-12.0, 12.0), (back - 0.6, back + 0.4), (0, 7.4), M['wall'], bevel=0.25)
K.box('vent', (-4.0, 4.0), (back + 0.2, back + 0.5), (1.0, 5.0), M['soot'], bevel=0.05)
K.prism('deflector', [(x, y, 0) for x, y in ((-6.5, back + 1.2), (6.5, back + 1.2), (6.5, back + 2.4), (-6.5, back + 2.4))],
        [(x, y, 4.2) for x, y in ((-6.0, back + 1.9), (6.0, back + 1.9), (6.0, back + 2.3), (-6.0, back + 2.3))], M['wall'], bevel=0.15)

K.save_blend('shelter')
K.render_sprite('hangar', W, H)
if len(sys.argv) > 1 and sys.argv[-1].endswith('.png'):
    K.render_preview(os.path.abspath(sys.argv[-1]), dist=85)
