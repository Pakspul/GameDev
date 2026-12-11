"""Ironwing's Blender style sheet: what every unit sprite shares (docs/IRONWING.md, "Units from Blender").

- Units are field units: 1 Blender unit = 1 unit of the game's 360 x 640 field. A sprite's box is the size of
  its code drawing in games/ironwing/src/render/sprites.js (DEFS), so a model is never bigger than what can be
  hit (its hit radius `r` in src/config.js).
- Seen from straight above by an orthographic camera. The top of the picture is Blender's +Y. Aircraft fly nose
  down on the screen, as every air enemy is drawn, so their nose points to -Y (Blender's front).
- Light from the top left of the picture (-X, +Y, above), as the code drawings have it, with a soft fill.
- A dark outline around the shape, added to the picture after rendering (the game's code drawings have one).
- No ground and no shadow in the picture: the game draws a soft shadow from the sprite's shape.
- The colours of the enemy army: khaki and olive, gunmetal, a red marking, amber glass.
- Rendered at PX pixels per field unit, so Intel's close up stays sharp; the game scales the picture down.

Helpers: reset(), mat(), loft() (a body from cross sections), slab() (a flat outline with a thickness),
cyl(), ellipsoid(), mirror_x(), render_sprite() (the sprite PNG with its outline), render_preview() (a
three-quarter view to look at the model itself).
For ground vehicles (drawn along +X, the way they drive; their left side is +Y, the top of the picture):
box(), prism() (armour with sloped faces: a lower and an upper outline), part() (everything built inside it
belongs to one part, such as a turret, so it can be rendered as a sprite of its own), wheel(), at_pivot().
For buildings: sandbag(), sandbag_ring().
"""
import math
import os

import bpy  # first: bmesh comes with it
import bmesh  # noqa: E402
import numpy as np
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
SPRITES = os.path.join(ROOT, 'games', 'ironwing', 'sprites')
PX = 20                 # pixels per field unit in the sprite PNG
OUTLINE = 0.8           # field units of dark outline around the shape (about the code drawings' 0.9)
OUTLINE_RGB = (0x12, 0x0c, 0x0a)

# The enemy army.
PALETTE = {
    'khaki': '#a69d63',
    'khaki_dark': '#7f7a4c',
    'olive': '#66673a',
    'gunmetal': '#4d5058',
    'steel': '#9a9ea6',
    'soot': '#1c1b1a',
    'red': '#b8402e',
    'amber': '#e89a1c',
    'white': '#e9e6da',
    'sky': '#a9b5bf',          # the air-superiority grey-blue of the fifth-generation fighters
    'sky_dark': '#62748a',
    'radome': '#4a525c',
}


# ---- Scene ------------------------------------------------------------------------------------------------
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = 'NONE'
    return sc


def srgb(c):
    c = int(c[1:3], 16) / 255, int(c[3:5], 16) / 255, int(c[5:7], 16) / 255
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def mat(name, color, rough=0.5, metal=0.0, coat=0.0, emit=0.0):
    """A plain material. `color` is a hex colour or a PALETTE key."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    rgb = srgb(PALETTE.get(color, color))
    b.inputs['Base Color'].default_value = (*rgb, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    if emit:
        b.inputs['Emission Color'].default_value = (*rgb, 1)
        b.inputs['Emission Strength'].default_value = emit
    m.diffuse_color = (*rgb, 1)
    return m


def camo(name, base, spots, scale=0.09, rough=0.55, amount=0.5):
    """Two-tone camouflage: blobs of `spots` over `base`, from a noise texture in object space."""
    m = mat(name, base, rough)
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = scale * 10
    nz.inputs['Detail'].default_value = 1.5
    nz.inputs['Roughness'].default_value = 0.4
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'CONSTANT'
    ramp.color_ramp.elements[0].color = (*srgb(PALETTE.get(base, base)), 1)
    ramp.color_ramp.elements[1].position = amount
    ramp.color_ramp.elements[1].color = (*srgb(PALETTE.get(spots, spots)), 1)
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    return m


def obj(name, bm, material, smooth=False, bevel=0.0, subsurf=0, parent=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(material)
    for p in o.data.polygons:
        p.use_smooth = smooth
    if bevel:
        mod = o.modifiers.new('bevel', 'BEVEL')
        mod.width = bevel
        mod.segments = 2
        mod.limit_method = 'ANGLE'
        mod.angle_limit = math.radians(35)
    if subsurf:
        mod = o.modifiers.new('subsurf', 'SUBSURF')
        mod.levels = mod.render_levels = subsurf
    if parent:
        o.parent = parent
    return o


def loft(name, stations, material, seg=20, smooth=True, subsurf=1, shape=2.0):
    """A body along Y from cross sections: stations = [(y, half_width, half_height, z_center), ...] from one end
    to the other. A section is a superellipse (`shape` 2 = an ellipse, more = squarer). Both ends are closed
    with a point."""
    bm = bmesh.new()
    rings = []
    for y, w, h, z in stations:
        ring = []
        for i in range(seg):
            a = math.tau * i / seg
            ca, sa = math.cos(a), math.sin(a)
            x = w * math.copysign(abs(ca) ** (2 / shape), ca)
            zz = z + h * math.copysign(abs(sa) ** (2 / shape), sa)
            ring.append(bm.verts.new((x, y, zz)))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    for ring, (y, w, h, z) in ((rings[0], stations[0]), (rings[-1], stations[-1])):
        tip = bm.verts.new((0, y, z))
        for i in range(seg):
            j = (i + 1) % seg
            bm.faces.new((ring[j], ring[i], tip) if ring is rings[0] else (ring[i], ring[j], tip))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj(name, bm, material, smooth, subsurf=subsurf)


def slab(name, outline, material, thick=0.3, z=0.0, taper=0.0, bevel=0.06):
    """A flat part from an outline in the XY plane (a list of (x, y), counter-clockwise), `thick` high, its middle
    at height z. `taper` pulls the top face's edges in, so the part reads as a wing, not a board."""
    bm = bmesh.new()
    lo = [bm.verts.new((x, y, z - thick / 2)) for x, y in outline]
    cx = sum(p[0] for p in outline) / len(outline)
    cy = sum(p[1] for p in outline) / len(outline)
    hi = [bm.verts.new((x + (cx - x) * taper, y + (cy - y) * taper, z + thick / 2)) for x, y in outline]
    bm.faces.new(hi)
    bm.faces.new(list(reversed(lo)))
    n = len(outline)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj(name, bm, material, False, bevel=bevel)


def cyl(name, a, b, r, material, seg=16, r2=None, smooth=True):
    """A cylinder (or a cone, with r2) from point a to point b."""
    a, b = Vector(a), Vector(b)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=(b - a).length)
    o = obj(name, bm, material, smooth)
    for p in o.data.polygons:  # flat ends: a hatch, a muzzle (smooth ones would look like a ball from above)
        if abs(p.normal.z) > 0.9:
            p.use_smooth = False
    o.location = (a + b) / 2
    o.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler()
    return o


def ellipsoid(name, center, radii, material, seg=24, rings=12):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1)
    for v in bm.verts:
        v.co = Vector((v.co.x * radii[0], v.co.y * radii[1], v.co.z * radii[2]))
    o = obj(name, bm, material, True)
    o.location = center
    return o


def mirror_x(o):
    """Mirror an object across X = 0 (a wing, a tail), keeping it as one object."""
    mod = o.modifiers.new('mirror', 'MIRROR')
    mod.use_axis[0] = True
    o.modifiers.move(len(o.modifiers) - 1, 0)
    return o


# ---- Ground vehicles ----------------------------------------------------------------------------------------
def box(name, xs, ys, zs, material, bevel=0.06):
    """A block from x0..x1, y0..y1, z0..z1."""
    (x0, x1), (y0, y1), (z0, z1) = xs, ys, zs
    lo = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    return prism(name, [(x, y, z0) for x, y in lo], [(x, y, z1) for x, y in lo], material, bevel)


def prism(name, lower, upper, material, bevel=0.06, smooth=False):
    """A solid between two outlines with as many points each: `lower` and `upper` are lists of (x, y, z),
    counter-clockwise seen from above. Sloped armour, a glacis, a turret with its cheeks, a ship's hull."""
    bm = bmesh.new()
    lo = [bm.verts.new(p) for p in lower]
    hi = [bm.verts.new(p) for p in upper]
    bm.faces.new(hi)
    bm.faces.new(list(reversed(lo)))
    n = len(lo)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj(name, bm, material, smooth, bevel=bevel)


def wheel(name, center, r, width, material, seg=20):
    """A wheel standing on the ground, its axle along Y."""
    x, y, z = center
    return cyl(name, (x, y - width / 2, z), (x, y + width / 2, z), r, material, seg=seg)


class part:
    """Everything made inside `with part('turret', pivot) as t:` belongs to t: its objects (t.objs) can be left
    out of one sprite and rendered alone as another, turned around `pivot` (x, y) by the game."""
    def __init__(self, name, pivot=(0, 0)):
        self.name, self.pivot, self.objs = name, pivot, []

    def __enter__(self):
        self._before = set(bpy.data.objects)
        return self

    def __exit__(self, *exc):
        self.objs += [o for o in bpy.data.objects if o not in self._before and o.type == 'MESH']
        return False

    @property
    def names(self):
        return [o.name for o in self.objs]


def at_pivot(p, on=True):
    """Move a part so its pivot is at the middle of the picture (on), or back where it belongs (off)."""
    dx, dy = (-p.pivot[0], -p.pivot[1]) if on else (p.pivot[0], p.pivot[1])
    for o in p.objs:
        if o.parent is None:
            o.location.x += dx
            o.location.y += dy


def render_part(name, w, h, p, everything):
    """Render part p alone, its pivot in the middle of a w x h sprite (a turret the game turns)."""
    keep = set(p.names)
    at_pivot(p, True)
    render_sprite(name, w, h, hide=[o.name for o in everything if o.name not in keep])
    at_pivot(p, False)


def meshes():
    return [o for o in bpy.data.objects if o.type == 'MESH']


# ---- Light and camera ---------------------------------------------------------------------------------------
def light_rig(sc):
    """The style's light: a sun from the top left of the picture and above, and a soft sky for the shadows."""
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
    sc.collection.objects.link(sun)
    sun.data.energy = 4.6
    sun.data.angle = math.radians(6)
    sun.rotation_euler = Vector((-0.75, 0.7, 0.85)).normalized().to_track_quat('Z', 'Y').to_euler()
    fill = bpy.data.objects.new('fill', bpy.data.lights.new('fill', 'SUN'))
    sc.collection.objects.link(fill)
    fill.data.energy = 0.7
    fill.data.angle = math.radians(40)
    fill.rotation_euler = Vector((0.6, -0.5, 0.8)).normalized().to_track_quat('Z', 'Y').to_euler()
    w = bpy.data.worlds.new('sky')
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (0.62, 0.66, 0.72, 1)
    bg.inputs['Strength'].default_value = 0.4


def top_camera(sc, w, h):
    """An orthographic camera straight above, framing w x h field units around the origin."""
    cam = bpy.data.objects.get('top') or bpy.data.objects.new('top', bpy.data.cameras.new('top'))
    if cam.name not in sc.collection.objects:
        sc.collection.objects.link(cam)
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = max(w, h)
    cam.data.clip_end = 200
    cam.location = (0, 0, 50)
    cam.rotation_euler = (0, 0, 0)
    sc.camera = cam
    sc.render.resolution_x = round(w * PX)
    sc.render.resolution_y = round(h * PX)
    sc.render.resolution_percentage = 100
    return cam


def cycles(sc, samples=64):
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'


def setup(w, h):
    """A fresh scene with the style's light and a top camera for a w x h sprite."""
    sc = reset()
    light_rig(sc)
    top_camera(sc, w, h)
    cycles(sc)
    return sc


# ---- Output ------------------------------------------------------------------------------------------------
def _outline(path, px):
    """Put a dark outline `px` pixels wide behind the picture's shape (straight alpha, sRGB)."""
    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size
    a = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)
    bpy.data.images.remove(img)
    alpha = a[..., 3]
    pad = px + 2
    big = np.pad(alpha, pad)
    grow = np.zeros_like(alpha)
    for dy in range(-px, px + 1):
        for dx in range(-px, px + 1):
            d = math.hypot(dx, dy)
            if d > px + 0.5:
                continue
            k = min(1.0, px + 0.5 - d)  # a soft last pixel
            grow = np.maximum(grow, k * big[pad + dy:pad + dy + h, pad + dx:pad + dx + w])
    col = np.array([c / 255 for c in OUTLINE_RGB], dtype=np.float32)
    ao = alpha + grow * (1 - alpha)
    rgb = np.where(ao[..., None] > 0, (a[..., :3] * alpha[..., None] + col * (grow * (1 - alpha))[..., None]) / np.maximum(ao, 1e-6)[..., None], 0)
    out = np.dstack([rgb, ao]).astype(np.float32)
    res = bpy.data.images.new('outlined', w, h, alpha=True)
    res.pixels = out.ravel()
    res.filepath_raw = path
    res.file_format = 'PNG'
    res.save()
    bpy.data.images.remove(res)
    _palette(path)


def _palette(path):
    """Store the sprite with a palette of 256 colours: no visible difference at the game's sizes, and about a
    ninth of the bytes (the game's download budget, docs/IRONWING.md). Needs Pillow in the venv; without it the
    PNG stays full colour."""
    try:
        from PIL import Image
    except ImportError:
        print('no Pillow: full-colour PNG (pip install pillow)')
        return
    im = Image.open(path).convert('RGBA')
    im.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(path, optimize=True)


def render_sprite(name, w, h, hide=()):
    """Render the scene from above into games/ironwing/sprites/<name>.png (w x h field units), with the outline.
    `hide`: objects left out of this sprite (a turret drawn as its own sprite)."""
    sc = bpy.context.scene
    top_camera(sc, w, h)
    sc.render.film_transparent = True
    hidden = [o for o in sc.objects if o.name in hide]
    for o in hidden:
        o.hide_render = True
    os.makedirs(SPRITES, exist_ok=True)
    path = os.path.join(SPRITES, name + '.png')
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    for o in hidden:
        o.hide_render = False
    _outline(path, round(OUTLINE * PX))
    print('sprite', os.path.relpath(path, ROOT), f'{sc.render.resolution_x}x{sc.render.resolution_y}')
    return path


def render_preview(path, size=900, az=35, el=38, dist=60):
    """A three-quarter view on a neutral background, to look at the model itself (not used by the game)."""
    sc = bpy.context.scene
    was = sc.camera, sc.render.resolution_x, sc.render.resolution_y, sc.render.film_transparent
    cam = bpy.data.objects.new('preview', bpy.data.cameras.new('preview'))
    sc.collection.objects.link(cam)
    cam.data.lens = 85
    a, e = math.radians(az), math.radians(el)
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam.location = d * dist
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = cam
    sc.render.resolution_x = sc.render.resolution_y = size
    sc.render.film_transparent = False
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    sc.camera, sc.render.resolution_x, sc.render.resolution_y, sc.render.film_transparent = was
    bpy.data.objects.remove(cam)
    print('preview', path)


def save_blend(name):
    path = os.path.join(ROOT, 'blender', 'ironwing', name + '.blend')
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
    print('saved', os.path.relpath(path, ROOT))


# ---- Buildings ----------------------------------------------------------------------------------------------
def sandbag(name, x, y, ang, size, material, z=0.0):
    """One sandbag lying on the ground (or on the course below it, at height z): a soft pillow `size` = (length,
    width, height), its length along the angle `ang` (radians, from +X)."""
    l, w, h = size
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector((v.co.x * l, v.co.y * w, v.co.z * h + h / 2))
    o = obj(name, bm, material, True)
    mod = o.modifiers.new('round', 'BEVEL')  # a soft brick, not an egg: flat on top, round at the edges
    mod.width = min(w, h) * 0.42
    mod.segments = 4
    o.location = (x, y, z)
    o.rotation_euler = (0, 0, ang)
    return o


def sandbag_ring(name, r, n, size, material, courses=2, gap=None, z=0.0):
    """A ring of sandbags `courses` high around the origin, n to a course, each course turned half a bag.
    `gap`: (from, to) angles in radians with no bags (a way in)."""
    out = []
    for k in range(courses):
        for i in range(n):
            a = math.tau * (i + 0.5 * (k % 2)) / n
            if gap and gap[0] <= (a % math.tau) <= gap[1]:
                continue
            out.append(sandbag(name, r * math.cos(a), r * math.sin(a), a + math.pi / 2, size, material, z + k * size[2] * 0.85))
    return out


# ---- Ground: textures and stamps (docs/IRONWING.md, "The ground in the units' style") ------------------------
# The ground is painted by the game into cached strips, never per frame. What comes from Blender for it is small:
# tileable textures the painters fill with, and stamps (props seen from above with their shadow) they draw once.
# Both at GPX pixels a unit: the strips are about 2 to 4 pixels a unit on a phone, and nothing of the ground is
# shown close up, so the units' 20 would only cost download.
GROUND = os.path.join(SPRITES, 'ground')
GPX = 4


def obj_color(o, tone):
    """A grey tone in the object's colour (read by the Object Info node in materials made with `toned`)."""
    o.color = (tone, tone, tone, 1)
    return o


def tile_noise(nt, period, size, detail=2.0, rough=0.5, shift=0.0, kind='noise'):
    """A noise that repeats every `period` field units in X and Y, so a texture tiles without a seam: the field
    position is put on a torus in four dimensions (a flat one: no stretching). `size` is about the size of its
    features in field units. kind 'noise' gives Noise's Fac (0..1), 'edge' Voronoi's distance to the nearest edge
    (cracks), 'cell' Voronoi's random colour per cell. `shift` gives another noise of the same kind."""
    N = nt.nodes
    geo = N.new('ShaderNodeNewGeometry')
    sep = N.new('ShaderNodeSeparateXYZ')
    nt.links.new(geo.outputs['Position'], sep.inputs[0])
    r = period / (math.tau * size)

    def trig(axis, fn):
        a = N.new('ShaderNodeMath'); a.operation = 'MULTIPLY'; a.inputs[1].default_value = math.tau / period
        nt.links.new(sep.outputs[axis], a.inputs[0])
        b = N.new('ShaderNodeMath'); b.operation = fn
        nt.links.new(a.outputs[0], b.inputs[0])
        c = N.new('ShaderNodeMath'); c.operation = 'MULTIPLY_ADD'; c.inputs[1].default_value = r; c.inputs[2].default_value = shift
        nt.links.new(b.outputs[0], c.inputs[0])
        return c.outputs[0]

    vec = N.new('ShaderNodeCombineXYZ')
    nt.links.new(trig('X', 'COSINE'), vec.inputs[0])
    nt.links.new(trig('X', 'SINE'), vec.inputs[1])
    nt.links.new(trig('Y', 'COSINE'), vec.inputs[2])
    w = trig('Y', 'SINE')
    if kind == 'noise':
        t = N.new('ShaderNodeTexNoise')
        t.noise_dimensions = '4D'
        t.inputs['Scale'].default_value = 1.0
        t.inputs['Detail'].default_value = detail
        t.inputs['Roughness'].default_value = rough
        nt.links.new(vec.outputs[0], t.inputs['Vector']); nt.links.new(w, t.inputs['W'])
        return t.outputs['Fac']
    t = N.new('ShaderNodeTexVoronoi')
    t.voronoi_dimensions = '4D'
    t.inputs['Scale'].default_value = 1.0
    if kind == 'edge':
        t.feature = 'DISTANCE_TO_EDGE'
    nt.links.new(vec.outputs[0], t.inputs['Vector']); nt.links.new(w, t.inputs['W'])
    return t.outputs['Distance'] if kind == 'edge' else t.outputs['Color']


def math_node(nt, op, a, b=None, clamp=False):
    """A Math node: `a` and `b` are sockets or numbers."""
    n = nt.nodes.new('ShaderNodeMath')
    n.operation = op
    n.use_clamp = clamp
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]


def ramp_node(nt, fac, stops, interp='LINEAR'):
    """A colour ramp from `fac`: stops = [(position, hex colour or PALETTE key, alpha=1), ...]."""
    r = nt.nodes.new('ShaderNodeValToRGB')
    r.color_ramp.interpolation = interp
    els = r.color_ramp.elements
    while len(els) < len(stops):
        els.new(0.5)
    for e, s in zip(els, stops):
        e.position = s[0]
        e.color = (*srgb(PALETTE.get(s[1], s[1])), s[2] if len(s) > 2 else 1)
    nt.links.new(fac, r.inputs['Fac'])
    return r.outputs['Color']


def mix_node(nt, fac, a, b, blend='MIX'):
    """Mix two colours (sockets or hex colours) by `fac` (a socket or a number)."""
    m = nt.nodes.new('ShaderNodeMix')
    m.data_type = 'RGBA'
    m.blend_type = blend
    for key, v in (('Factor', fac), ('A', a), ('B', b)):
        sock = m.inputs[key] if key == 'Factor' else m.inputs[6 if key == 'A' else 7]
        if isinstance(v, str):
            sock.default_value = (*srgb(PALETTE.get(v, v)), 1)
        elif isinstance(v, (int, float)):
            sock.default_value = v
        else:
            nt.links.new(v, sock)
    return m.outputs[2]


def toned(nt, color):
    """`color` (a socket) times the object's grey tone (obj_color): one material, a slightly different shade on
    every slab or pebble."""
    info = nt.nodes.new('ShaderNodeObjectInfo')
    return mix_node(nt, 1.0, color, info.outputs['Color'], 'MULTIPLY')


def plane(name, x0, x1, y0, y1, material, z=0.0):
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, z)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    bm.faces.new(vs)
    return obj(name, bm, material)


def _save_ground(path, fmt):
    """Store a ground picture small: an opaque texture as WebP, a stamp as a PNG with a palette."""
    try:
        from PIL import Image
    except ImportError:
        print('no Pillow: left as rendered')
        return path
    im = Image.open(path)
    if fmt == 'webp':
        out = path[:-4] + '.webp'
        im.convert('RGB').save(out, 'WEBP', quality=82, method=6)
        os.remove(path)
        return out
    im.convert('RGBA').quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(path, optimize=True)
    return path


STAMP_SHADOW = 0.55    # how dark a stamp's shadow is, against the shadow catcher's: about the units' drop shadows


def _with_shadow(path, shadow_path):
    """The prop (path) over its shadow alone: the shadow catcher's picture made black, its alpha scaled to
    STAMP_SHADOW, and the catcher's faint haze where there is no shadow taken out."""
    from PIL import Image
    prop = np.asarray(Image.open(path).convert('RGBA'), dtype=np.float32) / 255
    full = np.asarray(Image.open(shadow_path).convert('RGBA'), dtype=np.float32) / 255
    os.remove(shadow_path)
    sa = np.clip((full[..., 3] - 0.06) / 0.94, 0, 1) * STAMP_SHADOW
    shadow = np.zeros_like(full)
    shadow[..., :3] = (0.12, 0.09, 0.05)
    shadow[..., 3] = sa
    pa = prop[..., 3:4]
    oa = pa + shadow[..., 3:4] * (1 - pa)
    rgb = (prop[..., :3] * pa + shadow[..., :3] * shadow[..., 3:4] * (1 - pa)) / np.maximum(oa, 1e-6)
    out = np.dstack([rgb, oa])
    Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA').save(path)


def render_texture(name, size):
    """Render the scene from above into sprites/ground/<name>.webp: an opaque, tileable texture of size x size field
    units around the origin. Build the scene so it repeats every `size` units (tile_noise, things at the edges
    copied to the other side)."""
    sc = bpy.context.scene
    top_camera(sc, size, size)
    sc.render.resolution_x = sc.render.resolution_y = round(size * GPX)
    sc.render.film_transparent = False
    os.makedirs(GROUND, exist_ok=True)
    path = os.path.join(GROUND, name + '.png')
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    out = _save_ground(path, 'webp')
    print('texture', os.path.relpath(out, ROOT), f'{sc.render.resolution_x}x{sc.render.resolution_y}', os.path.getsize(out), 'bytes')
    return out


def render_stamp(name, w, h, hide=(), ground=True):
    """Render the scene from above into sprites/ground/<name>.png (w x h field units around the origin): the prop
    with the shadow it casts on the ground (a shadow catcher), on a clear background, no outline: the ground's
    things must stay calmer than the units. `hide`: objects left out."""
    sc = bpy.context.scene
    top_camera(sc, w, h)
    sc.render.resolution_x = round(w * GPX)
    sc.render.resolution_y = round(h * GPX)
    sc.render.film_transparent = True
    hidden = [o for o in sc.objects if o.name in hide]
    for o in hidden:
        o.hide_render = True
    os.makedirs(GROUND, exist_ok=True)
    path = os.path.join(GROUND, name + '.png')
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)          # the prop alone
    if ground:
        catcher = plane('_catcher', -w, w, -h, h, mat('_catcher', '#808080'), z=0.0)
        catcher.is_shadow_catcher = True
        sc.render.filepath = path[:-4] + '_shadow.png'
        bpy.ops.render.render(write_still=True)      # the prop with its shadow
        bpy.data.objects.remove(catcher)
        _with_shadow(path, sc.render.filepath)
    for o in hidden:
        o.hide_render = False
    _save_ground(path, 'png')
    print('stamp', os.path.relpath(path, ROOT), f'{sc.render.resolution_x}x{sc.render.resolution_y}', os.path.getsize(path), 'bytes')
    return path
