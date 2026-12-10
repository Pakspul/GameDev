"""Scrap Circuit's Blender kit: what every car made in Blender shares (docs/SCRAP-CIRCUIT.md, "Cars from Blender").

The rules a car follows, so the game can load it (src/render/models.js reads the .glb):

- Real size in metres. The game scales the car to its class's length (CONFIG.cars[cls].length), so a model
  can be built after the real car's measurements.
- The car faces +X, its left side is +Y, Z is up, the tyres stand on Z = 0, and the middle of its footprint is
  at the origin. The glTF export turns this into the game's axes (+x ahead, y up).
- One mesh: everything is joined into one object before the export, one glTF primitive per material.
- The material's name says how the game draws it:
    paint...   the body colour: the game paints it in the driver's colour (in Blender it's the car as you'd see
               it in the street); `paint_dark` is the same colour a little darker
    glass...   windows: dark and glossy
    lamp...    head lights and day lights: they glow
    tail...    rear lights: they glow brighter when the car brakes
    anything else keeps its own colour (black plastic, chrome, tyres, rims, the gun)

Helpers: reset(), mat(), curve() (a smooth curve through a table), Body (a body lofted along X from cross
sections, with patches that lie on its surface: lights, grilles, plates), cyl(), box(), wheel(), finish()
(join, smooth and export), render_views() (a sheet of four views to look at the model).
"""
import math
import os

import bpy  # first: bmesh comes with it
import bmesh  # noqa: E402
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
CARS = os.path.join(ROOT, 'games', 'scrap-circuit', 'cars')
HERE = os.path.dirname(os.path.abspath(__file__))


# ---- Scene and materials ------------------------------------------------------------------------------------
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'
    return sc


def srgb(c):
    c = int(c[1:3], 16) / 255, int(c[3:5], 16) / 255, int(c[5:7], 16) / 255
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def mat(name, color, rough=0.5, metal=0.0, coat=0.0, emit=0.0):
    """A plain material: `color` is a hex colour. The name says how the game draws it (see the top)."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    rgb = srgb(color)
    b.inputs['Base Color'].default_value = (*rgb, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    if emit:
        b.inputs['Emission Color'].default_value = (*rgb, 1)
        b.inputs['Emission Strength'].default_value = emit
    m.diffuse_color = (*rgb, 1)
    return m


# ---- Curves -------------------------------------------------------------------------------------------------
def curve(table):
    """A smooth function through [(x, value), ...] that never overshoots (monotone cubic, Fritsch-Carlson).
    Flat beyond both ends."""
    pts = sorted(table)
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    n = len(xs)
    d = [(ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]) for i in range(n - 1)]
    m = [d[0]] + [0.0 if d[i - 1] * d[i] <= 0 else (d[i - 1] + d[i]) / 2 for i in range(1, n - 1)] + [d[-1]]
    for i in range(n - 1):
        if d[i] == 0:
            m[i] = m[i + 1] = 0.0
        else:
            a, b = m[i] / d[i], m[i + 1] / d[i]
            s = a * a + b * b
            if s > 9:
                t = 3 / math.sqrt(s)
                m[i], m[i + 1] = t * a * d[i], t * b * d[i]

    def f(x):
        if x <= xs[0]:
            return ys[0]
        if x >= xs[-1]:
            return ys[-1]
        lo, hi = 0, n - 1
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if xs[mid] <= x:
                lo = mid
            else:
                hi = mid
        h = xs[hi] - xs[lo]
        t = (x - xs[lo]) / h
        t2, t3 = t * t, t * t * t
        return ((2 * t3 - 3 * t2 + 1) * ys[lo] + (t3 - 2 * t2 + t) * h * m[lo]
                + (-2 * t3 + 3 * t2) * ys[hi] + (t3 - t2) * h * m[hi])
    return f


def smoothstep(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


# ---- Meshes -------------------------------------------------------------------------------------------------
def obj(name, bm, mats):
    """A mesh object from a bmesh, with its materials (a list; faces' material_index points into it)."""
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    for m in mats:
        o.data.materials.append(m)
    return o


class Body:
    """A body lofted along X. `section(x)` gives the left half of the cross section at x as a list of (y, z),
    from the bottom middle (y = 0) round the side to the top middle (y = 0), always with as many points; the
    right half is its mirror. `deform(x, y, z)` may move the points afterwards (a nose that leans back).

    A point on the surface has two coordinates: x, and s, a float index into the section's list (s = 3.5 is
    halfway between its 4th and 5th point), with `side` +1 (left) or -1 (right). patch() lays a part on the
    surface over a region of (x, s), so a light or a grille follows the body's curves however coarse its mesh."""

    def __init__(self, section, deform=None):
        self.section = section
        self.deform = deform or (lambda x, y, z: (x, y, z))

    def point(self, x, s, side=1):
        half = self.section(x)
        s = min(max(s, 0.0), len(half) - 1.0)
        i = min(int(s), len(half) - 2)
        t = s - i
        y = lerp(half[i][0], half[i + 1][0], t) * side
        z = lerp(half[i][1], half[i + 1][1], t)
        return Vector(self.deform(x, y, z))

    def normal(self, x, s, side=1, e=1e-3):
        dx = self.point(x + e, s, side) - self.point(x - e, s, side)
        ds = self.point(x, s + e * 20, side) - self.point(x, s - e * 20, side)
        n = ds.cross(dx) if side > 0 else dx.cross(ds)
        if n.length < 1e-9:
            return Vector((0, side, 0))
        n.normalize()
        return n

    def mesh(self, name, stations, mats, face_mat):
        """The body itself: a ring of vertices per station. face_mat(i, j, centre) gives the material's index in
        `mats` for the face between stations i and i+1 and section points j and j+1."""
        bm = bmesh.new()
        rings = []
        M = None
        for x in stations:
            half = self.section(x)
            M = len(half)
            loop = half + [(-y, z) for y, z in reversed(half[1:-1])]
            rings.append([bm.verts.new(self.deform(x, y, z)) for y, z in loop])
        n = 2 * M - 2
        for i in range(len(rings) - 1):
            for k in range(n):
                a, b = rings[i][k], rings[i][(k + 1) % n]
                c, d = rings[i + 1][(k + 1) % n], rings[i + 1][k]
                f = bm.faces.new((a, b, c, d))
                j = k if k <= M - 2 else 2 * M - 3 - k
                cen = (a.co + b.co + c.co + d.co) / 4
                f.material_index = face_mat(i, j, cen)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        return obj(name, bm, mats)

    def patch(self, name, material, region, na=16, nb=6, lift=0.004, thick=0.0, sides=(1, -1)):
        """A part lying on the surface, `lift` metres above it: region(a, b) -> (x, s) for a, b in 0..1 maps a
        grid onto the surface. `thick` gives it edges down into the body, so it reads from the side too."""
        bm = bmesh.new()
        for side in sides:
            top, bot = [], []
            for ia in range(na + 1):
                rt, rb = [], []
                for ib in range(nb + 1):
                    x, s = region(ia / na, ib / nb)
                    p, nrm = self.point(x, s, side), self.normal(x, s, side)
                    q = p + nrm * lift
                    if abs(q.y) < 0.008:
                        q.y = 0.0                  # a patch across the middle: both halves meet without a seam
                    rt.append(bm.verts.new(q))
                    if thick:
                        rb.append(bm.verts.new(p - nrm * thick))
                top.append(rt)
                bot.append(rb)
            for ia in range(na):
                for ib in range(nb):
                    q = (top[ia][ib], top[ia + 1][ib], top[ia + 1][ib + 1], top[ia][ib + 1])
                    bm.faces.new(q if side > 0 else q[::-1])
            if thick:
                edge = ([(ia, 0) for ia in range(na)] + [(na, ib) for ib in range(nb)]
                        + [(ia, nb) for ia in range(na, 0, -1)] + [(0, ib) for ib in range(nb, 0, -1)])
                for k in range(len(edge)):
                    (a0, b0), (a1, b1) = edge[k], edge[(k + 1) % len(edge)]
                    q = (top[a0][b0], bot[a0][b0], bot[a1][b1], top[a1][b1])
                    bm.faces.new(q if side > 0 else q[::-1])
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        return obj(name, bm, [material])


def cyl(name, a, b, r, material, seg=16, r2=None):
    """A cylinder (or a cone, with r2) from point a to point b."""
    a, b = Vector(a), Vector(b)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=(b - a).length)
    o = obj(name, bm, [material])
    o.location = (a + b) / 2
    o.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler()
    return o


def box(name, xs, ys, zs, material, bevel=0.0):
    """A block from x0..x1, y0..y1, z0..z1, with bevelled edges."""
    (x0, x1), (y0, y1), (z0, z1) = xs, ys, zs
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector((lerp(x0, x1, v.co.x + 0.5), lerp(y0, y1, v.co.y + 0.5), lerp(z0, z1, v.co.z + 0.5)))
    o = obj(name, bm, [material])
    if bevel:
        mod = o.modifiers.new('bevel', 'BEVEL')
        mod.width = bevel
        mod.segments = 1
    return o


def lathe(name, profile, material, seg=24, center=(0, 0, 0), axis_y=1):
    """A round part turned around an axis along Y: profile = [(r, y), ...] from the inside out (a tyre, a rim).
    axis_y = -1 mirrors it, for the right side of the car."""
    bm = bmesh.new()
    rings = []
    cx, cy, cz = center
    for r, y in profile:
        ring = []
        for k in range(seg):
            a = math.tau * k / seg
            ring.append(bm.verts.new((cx + r * math.cos(a), cy + y * axis_y, cz + r * math.sin(a))))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(seg):
            q = (r0[k], r0[(k + 1) % seg], r1[(k + 1) % seg], r1[k])
            bm.faces.new(q)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj(name, bm, [material])


def apply_modifiers(o):
    bpy.context.view_layer.objects.active = o
    with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]):
        for m in list(o.modifiers):
            bpy.ops.object.modifier_apply(modifier=m.name)


def cut(target, cutter):
    """Cut `cutter` out of `target` (a wheel arch); the new faces take the cutter's material."""
    mod = target.modifiers.new('cut', 'BOOLEAN')
    mod.operation = 'DIFFERENCE'
    mod.solver = 'EXACT'
    mod.material_mode = 'TRANSFER'
    mod.object = cutter
    apply_modifiers(target)
    bpy.data.objects.remove(cutter)


def smooth(o, angle=35):
    """Smooth shading, with sharp edges where faces meet at more than `angle` degrees."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    lim = math.radians(angle)
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        if len(e.link_faces) == 2:
            e.smooth = e.link_faces[0].normal.angle(e.link_faces[1].normal, 0) < lim
    bm.to_mesh(o.data)
    bm.free()


# ---- Finishing ----------------------------------------------------------------------------------------------
def meshes():
    return [o for o in bpy.context.scene.objects if o.type == 'MESH']


def join(name):
    """Every mesh in the scene into one object (with all their materials)."""
    obs = meshes()
    for o in obs:
        apply_modifiers(o)
    bpy.context.view_layer.objects.active = obs[0]
    with bpy.context.temp_override(active_object=obs[0], selected_editable_objects=obs, selected_objects=obs):
        bpy.ops.object.join()
    o = obs[0]
    o.name = o.data.name = name
    with bpy.context.temp_override(object=o, active_object=o, selected_editable_objects=[o]):
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return o


def stats(o):
    tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
    xs = [v.co.x for v in o.data.vertices]
    ys = [v.co.y for v in o.data.vertices]
    zs = [v.co.z for v in o.data.vertices]
    print(f'{o.name}: {tris} triangles, {len(o.data.materials)} materials, '
          f'{max(xs) - min(xs):.3f} long, {max(ys) - min(ys):.3f} wide, {max(zs):.3f} high, lowest {min(zs):.3f}')
    return tris


def export_glb(name):
    """games/scrap-circuit/cars/<name>.glb: positions, normals and materials only."""
    os.makedirs(CARS, exist_ok=True)
    path = os.path.join(CARS, name + '.glb')
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_apply=True, export_yup=True,
                              export_texcoords=False, export_normals=True, export_materials='EXPORT',
                              export_cameras=False, export_lights=False, export_animations=False,
                              export_skins=False, export_morph=False, export_extras=False)
    print('exported', os.path.relpath(path, ROOT), os.path.getsize(path), 'bytes')
    return path


def save_blend(name):
    path = os.path.join(HERE, name + '.blend')
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
    print('saved', os.path.relpath(path, ROOT))


# ---- Looking at it ------------------------------------------------------------------------------------------
def render_views(path, size=640, samples=24, views=None):
    """A sheet of views (three-quarter front and rear, side, top) on a grey floor, rendered with Cycles, to look
    at the model itself. Not used by the game."""
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.view_settings.view_transform = 'AgX'
    sc.render.resolution_x = sc.render.resolution_y = size
    sc.render.image_settings.file_format = 'PNG'
    w = bpy.data.worlds.new('sky')
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (0.75, 0.8, 0.88, 1)
    bg.inputs['Strength'].default_value = 0.9
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
    sc.collection.objects.link(sun)
    sun.data.energy = 3.5
    sun.data.angle = math.radians(8)
    sun.rotation_euler = Vector((-0.4, 0.5, 0.9)).normalized().to_track_quat('Z', 'Y').to_euler()
    floor = bpy.data.objects.new('floor', bpy.data.meshes.new('floor'))
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=400)
    bm.to_mesh(floor.data)
    bm.free()
    floor.data.materials.append(mat('floor', '#7a7c80', rough=0.9))
    sc.collection.objects.link(floor)
    views = views or [('front', 35, 18, 11), ('rear', 215, 20, 11), ('side', 90, 4, 12), ('top', 0, 90, 13)]
    files = []
    for tag, az, el, dist in views:
        cam = bpy.data.objects.new('cam_' + tag, bpy.data.cameras.new('cam_' + tag))
        sc.collection.objects.link(cam)
        cam.data.lens = 70
        a, e = math.radians(az), math.radians(min(el, 89.9))
        d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
        target = Vector((0, 0, 0.6))
        cam.location = target + d * dist
        cam.rotation_euler = (-d).to_track_quat('-Z', 'Y' if el < 89 else 'X').to_euler()
        sc.camera = cam
        f = f'{path}.{tag}.png'
        sc.render.filepath = f
        bpy.ops.render.render(write_still=True)
        files.append(f)
    bpy.data.objects.remove(floor)
    bpy.data.objects.remove(sun)
    try:
        from PIL import Image
        ims = [Image.open(f) for f in files]
        sheet = Image.new('RGB', (size * 2, size * ((len(ims) + 1) // 2)), (40, 40, 40))
        for k, im in enumerate(ims):
            sheet.paste(im.convert('RGB'), ((k % 2) * size, (k // 2) * size))
        sheet.save(path)
        for f in files:
            os.remove(f)
        print('views', path)
    except ImportError:
        print('views', files)
