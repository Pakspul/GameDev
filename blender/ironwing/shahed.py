"""Ironwing's Drone (enemy type "drone"), modelled on the Shahed-136 (docs/IRONWING.md, "Earth's aircraft").

Builds the model with the style sheet in kit.py, saves blender/ironwing/shahed.blend and renders the sprite
games/ironwing/sprites/drone.png (18 x 18 field units, nose down, like every air enemy). The pusher propeller
isn't in the model: the renderer draws it in code behind the tail, blurred and flickering (sprite "prop").
Headless, from the repository root:   .blender-venv/bin/python blender/ironwing/shahed.py [preview.png]
With a path, it also renders a three-quarter view of the model there.

What makes it a Shahed-136 from above: a cropped delta wing that runs from a third of the way back to the
tail, almost the whole length; a slim round body that sticks out ahead of the wing with the warhead in its
nose; small upright fins at the wingtips; the engine in the tail with a pusher propeller behind it.
Real size 3.5 m long, 2.5 m span; here 15.6 x 11.1 units (4.45 units a metre: far bigger than to scale, so a
swarm reads, with its length about twice the hit radius of 8 in config.js). Light grey with a dark tail, the
army's red on the warhead and a chevron on each wing.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402

W, H = 18, 18          # the sprite's box in field units (sprites.js: ["drone", 18, 18, ...])
S = 4.45               # field units a metre
NOSE = 1.75            # metres from the nose to the middle of the model


def P(x, d):
    """A point x metres to the side and d metres back from the nose, in field units."""
    return (x * S, (d - NOSE) * S)


def outline(pts):
    return [P(x, d) for x, d in pts]


sc = K.setup(W, H)
M = {
    'skin': K.mat('shahed_skin', '#a3a8ae', 0.55),
    'wing': K.mat('shahed_wing', '#959ba2', 0.55),
    'dark': K.mat('shahed_dark', '#4b4f56', 0.5),
    'metal': K.mat('shahed_metal', 'gunmetal', 0.35, metal=0.8),
    'soot': K.mat('shahed_soot', 'soot', 0.6),
    'red': K.mat('shahed_red', 'red', 0.45),
}

# ---- Body: nose (the warhead) to the engine. (d metres back, half width, half height, height of its middle) ----
st = [(0.0, 0.03, 0.03, 0.3), (0.12, 0.12, 0.12, 0.3), (0.35, 0.21, 0.21, 0.3), (0.7, 0.25, 0.25, 0.3),
      (2.6, 0.25, 0.25, 0.3), (3.15, 0.21, 0.21, 0.3), (3.42, 0.12, 0.12, 0.3)]
K.loft('body', [((d - NOSE) * S, w * S, h * S, z * S) for d, w, h, z in st], M['skin'], seg=24)
K.loft('warhead', [((d - NOSE) * S, w * S * 1.03, h * S * 1.03, z * S) for d, w, h, z in st[:4]], M['red'], seg=24, subsurf=1)
# The engine in the tail: a dark cowling, its cooling scoop on top, and the propeller hub.
K.loft('engine', [((d - NOSE) * S, w * S * 1.05, h * S * 1.05, z * S) for d, w, h, z in st[-3:]], M['dark'], seg=24, subsurf=1)
K.slab('scoop', outline([(-0.09, 2.75), (0.09, 2.75), (0.09, 3.1), (-0.09, 3.1)]), M['soot'], thick=0.2, z=(0.3 + 0.24) * S, bevel=0.04)
K.cyl('hub', (0, (3.42 - NOSE) * S, 0.3 * S), (0, (3.5 - NOSE) * S, 0.3 * S), 0.07 * S, M['metal'], seg=16, r2=0.03 * S)

# ---- Wing: a cropped delta from a third of the way back to the tail, the elevons along its back edge ----
K.mirror_x(K.slab('wing', outline([(0.2, 1.05), (1.24, 2.82), (1.25, 3.2), (0.2, 3.22)]), M['wing'], thick=0.07 * S, z=0.27 * S, taper=0.05, bevel=0.05))
K.mirror_x(K.slab('elevon', outline([(0.3, 3.04), (1.2, 3.02), (1.2, 3.2), (0.3, 3.21)]), M['dark'], thick=0.075 * S, z=0.27 * S, bevel=0.02))
# Upright fins at the wingtips, above and below the wing: from above, a thin strip along each tip.
K.mirror_x(K.slab('fin', outline([(1.2, 2.55), (1.3, 2.55), (1.3, 3.3), (1.2, 3.3)]), M['dark'], thick=0.55 * S, z=0.27 * S, bevel=0.03))

# ---- Markings: the army's red chevron on each wing, pointing at the nose ----
for s in (1, -1):
    cx, cy = P(0.72 * s, 2.55)
    K.slab('mark', [(cx, cy - 0.75), (cx + 0.85, cy + 0.5), (cx + 0.45, cy + 0.5), (cx, cy - 0.15), (cx - 0.45, cy + 0.5), (cx - 0.85, cy + 0.5)],
           M['red'], thick=0.05, z=0.27 * S + 0.2, bevel=0.0)

K.save_blend('shahed')
K.render_sprite('drone', W, H)
if len(sys.argv) > 1 and sys.argv[-1].endswith('.png'):
    K.render_preview(os.path.abspath(sys.argv[-1]), dist=40)
