"""Helpers for building Unscrew "realism" models in Blender (docs/UNSCREW-BLENDER.md).

A model is a .blend scene that follows a few rules, so the game can turn it into a puzzle:

  * Every top-level object is one PART: it falls off once its screws are out. A part is one mesh with one material.
  * Children of a part:
      - an empty whose name starts with "screw" is a SCREW SLOT. Its arrow (local +Z) points out of the surface.
        Custom property force=1 makes it an anchor: always used when it's valid (put these under cover plates).
      - a mesh whose name ends in "_proxy" is the part's COLLISION SHAPE for the screw rays. It must be closed
        (watertight). Without one, the part's own mesh is used, so small parts don't need one.
      - any other mesh is DECORATION that moves and falls with the part (eyes, dots, bark lines).
  * Custom properties on a part: static=1 (never falls, has no screws: the ground), minCx=0.6 (only from that
    difficulty on; 0 to 1.6, see cfgFor in game.js). minCx also works on decoration.
  * Material names are palette keys: games/unscrew/real/real.js can recolour them per level.
  * Units are game units; Blender's -Y is the front the camera starts at. Keep within about 10 x 10 x 8.

These helpers are plain bpy, so they run in Blender's own Python console, through Blender MCP, or headless
with the bpy module. Blender itself checks nothing: games/unscrew/real/real.js and the model inspector do.
"""
import math
import bpy
import bmesh
from mathutils import Vector, Matrix

UP = Vector((0, 0, 1))


# ----- scene -----
def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'
    return sc


def link(obj, parent=None):
    bpy.context.scene.collection.objects.link(obj)
    if parent is not None:
        obj.parent = parent
        obj.matrix_parent_inverse = parent.matrix_world.inverted()
    return obj


def evaluated(obj):
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    return obj.evaluated_get(dg)


# ----- materials -----
def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


_MATS = {}


def mat(name, hex_color, rough=0.55, metal=0.0, emit=0.0, alpha=1.0):
    """One material per palette key. Blender stores linear colour; the hex is sRGB, like the game's palettes.
    emit > 0 makes it glow in its own colour (fire, candle flames). alpha < 1 is see-through glass: the game sees the room
    behind it and gives it no shadow, and it darkens nothing in bake_shading()."""
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    h = hex_color.lstrip('#')
    rgb = [srgb_to_linear(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)]
    bsdf = m.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = (*rgb, 1)
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metal
    if emit:
        bsdf.inputs['Emission Color'].default_value = (*rgb, 1)
        bsdf.inputs['Emission Strength'].default_value = emit
    if alpha < 1:
        bsdf.inputs['Alpha'].default_value = alpha
        m.surface_render_method = 'BLENDED'
    m.diffuse_color = (*rgb, alpha)
    _MATS[name] = m
    return m


def set_mat(obj, m):
    obj.data.materials.clear()
    obj.data.materials.append(m)
    return obj


# ----- mesh building -----
def mesh_obj(name, bm, material=None, smooth=True):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        me.shade_smooth()
    obj = bpy.data.objects.new(name, me)
    link(obj)
    if material:
        set_mat(obj, material)
    return obj


def ellipsoid(name, center, radii, material, seg=20, rings=10, shape=None, subsurf=1):
    """A smooth blob: a UV sphere scaled to radii, optionally reshaped per vertex by shape(v) -> v (local, unit sphere)."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1)
    for v in bm.verts:
        p = v.co.copy()
        if shape:
            p = shape(p)
        v.co = Vector((p.x * radii[0], p.y * radii[1], p.z * radii[2]))
    obj = mesh_obj(name, bm, material)
    obj.location = center
    if subsurf:
        sub = obj.modifiers.new('smooth', 'SUBSURF')
        sub.levels = subsurf
        sub.render_levels = subsurf
    return obj


def lathe(name, profile, material, seg=32, center=(0, 0, 0), subsurf=1, cap=True, ripple=None):
    """Revolve profile [(r, z), ...] (bottom to top) around Z. Closed when cap is set.
    ripple(a, z) -> factor on the radius, for bark ridges and lumpy rims."""
    bm = bmesh.new()
    rings = []
    for r, z in profile:
        ring = []
        for k in range(seg):
            a = 2 * math.pi * k / seg
            rr = r * (ripple(a, z) if ripple else 1)
            ring.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), z)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(seg):
            bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    if cap:
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = mesh_obj(name, bm, material)
    obj.location = center
    if subsurf:
        sub = obj.modifiers.new('smooth', 'SUBSURF')
        sub.levels = subsurf
        sub.render_levels = subsurf
    return obj


def tube(name, points, radii, material, seg=12, subsurf=1):
    """A closed tube along points with a radius per point (branches, roots, toes, ear tufts)."""
    return tubes(name, [(points, radii)], material, seg, subsurf)


def tubes(name, strands, material, seg=12, subsurf=1):
    """Several closed tubes in one mesh: [(points, radii), ...]."""
    bm = bmesh.new()
    for points, radii in strands:
        _tube(bm, points, radii, seg)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = mesh_obj(name, bm, material)
    if subsurf:
        sub = obj.modifiers.new('smooth', 'SUBSURF')
        sub.levels = subsurf
        sub.render_levels = subsurf
    return obj


def _tube(bm, points, radii, seg):
    pts = [Vector(p) for p in points]
    rings = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        a = t.orthogonal().normalized()
        b = t.cross(a).normalized()
        r = radii[i]
        rings.append([bm.verts.new(p + (a * math.cos(2 * math.pi * k / seg) + b * math.sin(2 * math.pi * k / seg)) * r)
                      for k in range(seg)])
    for ra, rb in zip(rings, rings[1:]):
        for k in range(seg):
            bm.faces.new((ra[k], ra[(k + 1) % seg], rb[(k + 1) % seg], rb[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


# ----- hard surfaces: boxes, cylinders, prisms and blobs merged into one mesh -----
class Shape:
    """Collects boxes, cylinders, prisms and blobs into one mesh, which becomes a part or a decoration with
    finish(). Every piece is closed, so the whole mesh is too, as a collision shape must be.
    Pieces in one mesh may overlap, but don't let their faces touch exactly: the game counts how often a screw
    ray crosses a part's surface to know whether it starts inside, and two faces at one spot count only once.
    Boxes are flat shaded with chamfered edges (bev); round pieces are smooth shaded."""

    def __init__(self):
        self.bm = bmesh.new()

    def _chamfer(self, verts, bev):
        if bev > 0:
            edges = list({e for v in verts for e in v.link_edges})
            bmesh.ops.bevel(self.bm, geom=list(verts) + edges, offset=bev, segments=1, affect='EDGES',
                            profile=0.5, clamp_overlap=True)

    def _smooth(self, verts, axis=None):
        for f in {f for v in verts for f in v.link_faces}:
            f.normal_update()
            if axis is None or abs(f.normal.dot(axis)) < 0.7:
                f.smooth = True

    def box(self, lo, hi, bev=0.015, frame=None):
        """A box from corner lo to corner hi; with frame (a 4x4 matrix) lo and hi are in that frame's axes."""
        lo, hi = Vector(lo), Vector(hi)
        size = hi - lo
        m = Matrix.Translation((lo + hi) / 2) @ Matrix.Diagonal((size.x, size.y, size.z, 1))
        if frame is not None:
            m = frame @ m
        vs = bmesh.ops.create_cube(self.bm, size=1, matrix=m)['verts']
        self._chamfer(vs, min(bev, min(size) * 0.3))
        return self

    def cyl(self, center, r, h, axis=(0, 0, 1), seg=16, r2=None, smooth=True, bev=0.0):
        """A cylinder (a cone frustum with r2) of height h around center, along axis."""
        ax = Vector(axis).normalized()
        m = Matrix.Translation(Vector(center)) @ ax.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        vs = bmesh.ops.create_cone(self.bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r,
                                   radius2=r if r2 is None else r2, depth=h, matrix=m)['verts']
        if smooth:
            self._smooth(vs, ax)
        self._chamfer(vs, bev)   # after smoothing: the bevel replaces the corner vertices
        return self

    def blob(self, center, radii, seg=16, rings=8, shape=None):
        """A smooth ellipsoid, optionally reshaped per vertex by shape(v) -> v on the unit sphere."""
        vs = bmesh.ops.create_uvsphere(self.bm, u_segments=seg, v_segments=rings, radius=1)['verts']
        c = Vector(center)
        for v in vs:
            p = shape(v.co.copy()) if shape else v.co
            v.co = c + Vector((p.x * radii[0], p.y * radii[1], p.z * radii[2]))
        self._smooth(vs)
        return self

    def lathe(self, profile, center=(0, 0, 0), seg=20, smooth=True):
        """Revolve [(r, z), ...] (bottom to top) around a vertical axis through center; closed at both ends."""
        c = Vector(center)
        rings = []
        for r, z in profile:
            rings.append([self.bm.verts.new(c + Vector((r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z)))
                          for k in range(seg)])
        faces = []
        for a, b in zip(rings, rings[1:]):
            for k in range(seg):
                faces.append(self.bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k])))
        faces.append(self.bm.faces.new(list(reversed(rings[0]))))
        faces.append(self.bm.faces.new(rings[-1]))
        if smooth:
            for f in faces[:-2]:
                f.smooth = True
        return self

    def prism(self, outline, offset, bev=0.0):
        """A flat polygon (3D points, in order) pushed along offset."""
        off = Vector(offset)
        bot = [self.bm.verts.new(Vector(p)) for p in outline]
        top = [self.bm.verts.new(Vector(p) + off) for p in outline]
        n = len(bot)
        self.bm.faces.new(bot)
        self.bm.faces.new(list(reversed(top)))
        for i in range(n):
            self.bm.faces.new((bot[i], top[i], top[(i + 1) % n], bot[(i + 1) % n]))
        self._chamfer(bot + top, bev)
        return self

    def tube(self, points, radii, seg=8):
        _tube(self.bm, points, radii, seg)
        return self

    def finish(self, name, material):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        return mesh_obj(name, self.bm, material, smooth=False)


# Outlines for plates: f(u, v) maps the unit square [-1,1]^2 to the shape, in plate units (x across, y up).
def disc(w, h):
    def f(u, v):
        return u * math.sqrt(max(0, 1 - v * v / 2)) * w / 2, v * math.sqrt(max(0, 1 - u * u / 2)) * h / 2
    return f


def scale_shape(w, h, tip=0.25):
    """A feather scale: round at the bottom, narrowing to a soft point at the top (tip down if h < 0)."""
    def f(u, v):
        x, y = u * math.sqrt(max(0, 1 - v * v / 2)), v * math.sqrt(max(0, 1 - u * u / 2))
        k = 1 - (1 - tip) * max(0, y) ** 1.6
        return x * k * w / 2, y * h / 2
    return f


def chevron(w, t, depth):
    """A V-shaped band (an owl's chest mark): w across, t thick, its ends depth higher than its middle, which is at 0."""
    def f(u, v):
        x = u * w / 2
        return x, v * t / 2 + depth * abs(u) ** 1.4
    return f


def leaf_shape(w, h):
    def f(u, v):
        x, y = u * math.sqrt(max(0, 1 - v * v / 2)), v * math.sqrt(max(0, 1 - u * u / 2))
        return x * (1 - 0.94 * y * y) ** 0.6 * w / 2, y * h / 2
    return f


def frame_at(point, normal, up=UP):
    """Rotation whose +Z is normal and whose +Y leans towards up."""
    n = Vector(normal).normalized()
    y = (Vector(up) - n * n.dot(up))
    if y.length < 1e-4:
        y = n.orthogonal()
    y.normalize()
    x = y.cross(n)
    return Matrix((x, y, n)).transposed().to_4x4()


def plate(name, outline, material, point, normal, target=None, thick=0.16, sink=0.012, grid=None, up=UP):
    """A cover plate of the given outline: a soft-edged pillow lying on target (each point dropped onto its surface,
    so it follows a curved body) or flat. It reaches sink below the surface and thick above it, so a screw under its
    middle counts as hidden (the game wants a cover at least 0.125 thick over a hidden screw, and its underside
    less than 0.02 below the host's surface, or the screw under it isn't drawn as hidden). Top and bottom meet
    at the rim, so the shape is closed, as a collision shape must be."""
    n0 = Vector(normal).normalized()
    fr = frame_at(point, n0, up)
    ax, ay = Vector(fr.col[0][:3]), Vector(fr.col[1][:3])
    P = Vector(point)
    ev = evaluated(target) if target is not None else None
    tinv = target.matrix_world.inverted() if target is not None else None
    size = max(max(abs(outline(u, v)[0]), abs(outline(u, v)[1])) for u in (-1, 0, 1) for v in (-1, 0, 1))
    N = grid or (8 if size < 0.35 else 10 if size < 0.7 else 14)  # finer grids only where a plate is big enough to curve
    surf, edge = {}, {}
    for i in range(N + 1):
        for j in range(N + 1):
            u, v = 2 * i / N - 1, 2 * j / N - 1
            x, y = outline(u, v)
            q = P + ax * x + ay * y
            if ev is not None:
                ok, loc, _, _ = ev.closest_point_on_mesh(tinv @ (q + n0 * 0.02))
                if ok:
                    q = target.matrix_world @ loc
            surf[i, j] = q
            edge[i, j] = max(abs(u), abs(v))
    # normals of the dropped surface itself, so the plate's thickness follows its own curve
    def nrm(i, j):
        a = surf[min(i + 1, N), j] - surf[max(i - 1, 0), j]
        b = surf[i, min(j + 1, N)] - surf[i, max(j - 1, 0)]
        c = a.cross(b)
        if c.length < 1e-9:
            return n0
        c.normalize()
        return c if c.dot(n0) > 0 else -c
    bm = bmesh.new()
    inv = (Matrix.Translation(P) @ fr).inverted()
    rot = inv.to_3x3()
    top, bot, out = {}, {}, {}
    for (i, j), q in surf.items():
        k = (1 - edge[i, j] ** 8) ** 0.25  # full thickness almost to the rim: the game tests covers 0.15 off-centre too
        nn = nrm(i, j)
        out[i, j] = rot @ nn
        if edge[i, j] >= 1:
            top[i, j] = bot[i, j] = bm.verts.new(inv @ (q - nn * sink))
        else:
            top[i, j] = bm.verts.new(inv @ (q + nn * (-sink + (thick + sink) * k)))
            bot[i, j] = bm.verts.new(inv @ (q - nn * sink))

    # Each face is wound so its normal points away from the plate: out on top, in underneath.
    # (Blender's recalc_face_normals gets confused by the rim where top and bottom meet.)
    def face(vs, want):
        f = bm.faces.new(vs)
        f.normal_update()
        if f.normal.dot(want) < 0:
            f.normal_flip()
    for i in range(N):
        for j in range(N):
            w = out[i, j] + out[i + 1, j] + out[i + 1, j + 1] + out[i, j + 1]
            face((top[i, j], top[i + 1, j], top[i + 1, j + 1], top[i, j + 1]), w)
            face((bot[i, j], bot[i + 1, j], bot[i + 1, j + 1], bot[i, j + 1]), -w)
    obj = mesh_obj(name, bm, material)
    obj.matrix_world = Matrix.Translation(P) @ fr
    return obj


# ----- models with a fine look and a simple collision shape (room.py, arcade.py) -----
def frame(origin, ex, ey, ez):
    """A 4x4 matrix with these axes, for the frame argument of Shape.box and Fine.box."""
    m = Matrix((Vector(ex), Vector(ey), Vector(ez))).transposed().to_4x4()
    m.translation = Vector(origin)
    return m


class Fine(Shape):
    """A Shape that builds two meshes at once: the look, whose boxes are cut into a grid (step) so bake_shading() has
    vertices to work with, and px, the same pieces plain, which Build.part() makes the part's collision shape: closed
    and quick to test. Soft or detailed looks go in with look() or by adding to bm; give those a plain box in px."""

    def __init__(self):
        super().__init__()
        self.px = Shape()

    def box(self, lo, hi, bev=0.0, frame=None, step=None, solid=True):
        """step: the grid size, one number or one per axis (None: no cuts). solid=False leaves it out of px."""
        lo, hi = Vector(lo), Vector(hi)
        size = hi - lo
        fr = frame if frame is not None else Matrix.Identity(4)
        m = fr @ Matrix.Translation((lo + hi) / 2) @ Matrix.Diagonal((size.x, size.y, size.z, 1))
        vs = bmesh.ops.create_cube(self.bm, size=1, matrix=m)['verts']
        if step:
            st = (step,) * 3 if isinstance(step, (int, float)) else step
            geom = list(vs) + list({e for v in vs for e in v.link_edges}) + list({f for v in vs for f in v.link_faces})
            r3 = fr.to_3x3()
            for ax in range(3):
                n = int(round(size[ax] / st[ax])) if st[ax] else 1
                no = Vector((0, 0, 0))
                no[ax] = 1
                for k in range(1, n):
                    c = Vector(lo)
                    c[ax] = lo[ax] + size[ax] * k / n
                    geom = bmesh.ops.bisect_plane(self.bm, geom=geom, dist=1e-6, plane_co=fr @ c, plane_no=r3 @ no)['geom']
        if solid:
            self.px.box(lo, hi, 0.0, frame)
        return self

    def look(self, fn):
        """fn(shape) adds pieces to the look only, not to the collision shape."""
        sh = Shape()
        fn(sh)
        me = bpy.data.meshes.new('tmp')
        sh.bm.to_mesh(me)
        sh.bm.free()
        self.bm.from_mesh(me)
        bpy.data.meshes.remove(me)
        return self

    def cyl(self, *a, **k):
        self.px.cyl(*a, **{**k, 'bev': 0.0})
        return super().cyl(*a, **k)

    def lathe(self, *a, **k):
        self.px.lathe(*a, **k)
        return super().lathe(*a, **k)

    def prism(self, outline, offset, bev=0.0):
        self.px.prism(outline, offset)
        return super().prism(outline, offset, bev)

    def blob(self, center, radii, seg=16, rings=8, shape=None):
        self.px.blob(center, radii, 10, 6, shape)
        return super().blob(center, radii, seg, rings, shape)


class Build:
    """What a build script needs to name and assemble a model: parts, decoration, screws, saving and exporting."""

    def __init__(self, mats):
        self.M = {k: mat(k, *v) for k, v in mats.items()}
        self.names = {}

    def uname(self, base):
        self.names[base] = self.names.get(base, 0) + 1
        return base if self.names[base] == 1 else f'{base}{self.names[base]}'

    def _mesh(self, name, m, sh, bev, seg):
        o = sh.finish(name, self.M[m])
        if bev:
            o.data.shade_smooth()  # the hardened bevel normals keep the flat faces flat
            bevel(o, bev, seg)
        return o

    def part(self, name, m, sh, min_cx=0.0, static=False, bev=0.0, seg=2):
        """sh becomes a part. bev rounds its edges (bevel()); a Fine shape also brings its collision shape."""
        o = part(self._mesh(self.uname(name), m, sh, bev, seg), static=static, min_cx=min_cx)
        px = getattr(sh, 'px', None)
        if px is not None and px.bm.verts:
            pr = px.finish(o.name + '_proxy', self.M[m])
            pr.display_type = 'WIRE'
            pr.hide_render = True
            decor(pr, o)
        return o

    def deco(self, host, m, sh, min_cx=0.0, bev=0.0, seg=1):
        px = getattr(sh, 'px', None)
        if px is not None:
            px.bm.free()
        return decor(self._mesh(self.uname(f'{host.name}-{m}'), m, sh, bev, seg), host, min_cx)

    def scr(self, obj, p, n=UP, force=False, min_cx=0.0):
        e = screw(obj, Vector(p), Vector(n).normalized(), force)
        if min_cx:
            e['minCx'] = round(min_cx, 2)
        return e

    def anchor(self, host, p, n=UP, min_cx=0.0):
        """A hidden screw: put it where another part covers host."""
        return self.scr(host, p, n, True, min_cx)

    def join(self):
        """Join a part's decorations that share a material (and minCx, and decal) into one mesh each, or into
        the part itself if it has that material and its own collision shape: fewer draw calls, and the same look. Call it before bake_shading(), once everything is in place; the hosts keep their names."""
        n = 0
        for host in [o for o in bpy.context.scene.objects if o.parent is None and o.type == 'MESH']:
            groups = {}
            if not host.modifiers and any(o.name.endswith('_proxy') for o in host.children):
                groups[host.data.materials[0].name, 0, 0] = [host]
            for o in host.children:
                if o.type == 'MESH' and not o.name.endswith('_proxy') and not o.modifiers and not o.children and len(o.data.materials) == 1:
                    groups.setdefault((o.data.materials[0].name, o.get('minCx', 0), o.get('decal', 0)), []).append(o)
            for g in groups.values():
                if len(g) < 2:
                    continue
                bm = bmesh.new()
                back = g[0].matrix_world.inverted()
                for o in g:
                    k = len(bm.verts)
                    bm.from_mesh(o.data)
                    bm.verts.ensure_lookup_table()
                    bmesh.ops.transform(bm, matrix=back @ o.matrix_world, verts=bm.verts[k:])
                bm.to_mesh(g[0].data)
                bm.free()
                for o in g[1:]:
                    bpy.data.objects.remove(o, do_unlink=True)
                    n += 1
        return n

    def save(self, root, name):
        """Save blender/unscrew/<name>.blend, export games/unscrew/real/<name>.glb and print the budget figures."""
        import os
        bpy.context.view_layer.update()
        out = os.path.join(root, 'games', 'unscrew', 'real', name + '.glb')
        os.makedirs(os.path.dirname(out), exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(root, 'blender', 'unscrew', name + '.blend'), compress=True)
        export_glb(out)
        obs = list(bpy.context.scene.objects)
        meshes = [o for o in obs if o.type == 'MESH' and not o.name.endswith('_proxy')]
        tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in meshes)
        print(f'{name}: {sum(o.parent is None for o in obs)} parts, {sum(o.name.startswith("screw") for o in obs)} screw slots, '
              f'{len(meshes)} meshes, {tris} triangles, {os.path.getsize(out) / 1e6:.1f} MB')


# ----- soft and organic shapes: they add to a Shape's look; give the part a box as its collision shape -----
def sheet(sh, P, thick, smooth=True):
    """A cloth: a grid of points P[i][j] (its outside), thick deep. Normals come from the grid itself."""
    na, nb = len(P), len(P[0])
    inner = []
    for i in range(na):
        row = []
        for j in range(nb):
            a = P[min(i + 1, na - 1)][j] - P[max(i - 1, 0)][j]
            b = P[i][min(j + 1, nb - 1)] - P[i][max(j - 1, 0)]
            row.append(P[i][j] - a.cross(b).normalized() * thick)
        inner.append(row)
    slab_into(sh.bm, P, inner, smooth)
    return sh


def pillow(sh, center, size, fr=None, n=18, plump=0.42, tuck=0.05, dents=None):
    """A stuffed cushion of size (w, d, t) around center: fat in the middle, thin at the seam, its sides pulled in
    between the corners. dents(u, v) -> 0..1 presses it in (buttons, a head). fr turns it (a 3x3 or 4x4 matrix)."""
    w, d, t = size
    r = fr.to_3x3() if fr is not None else Matrix.Identity(3)
    c = Vector(center)
    top, bot = {}, {}
    for i in range(n + 1):
        for j in range(n + 1):
            u, v = -math.cos(math.pi * i / n), -math.cos(math.pi * j / n)  # finer towards the seam
            x = u * w / 2 * (1 - tuck * (1 - v * v))
            y = v * d / 2 * (1 - tuck * (1 - u * u))
            h = ((1 - u * u) * (1 - v * v)) ** plump * t / 2
            dz = dents(u, v) * t * 0.3 if dents else 0
            if i in (0, n) or j in (0, n):
                top[i, j] = bot[i, j] = sh.bm.verts.new(c + r @ Vector((x, y, 0)))
            else:
                top[i, j] = sh.bm.verts.new(c + r @ Vector((x, y, h - dz)))
                bot[i, j] = sh.bm.verts.new(c + r @ Vector((x, y, -h)))
    for i in range(n):
        for j in range(n):
            q = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            sh.bm.faces.new([top[k] for k in q]).smooth = True
            sh.bm.faces.new([bot[k] for k in reversed(q)]).smooth = True
    return sh


def torus(sh, center, R, r, axis=(0, 0, 1), seg=28, ring=8, a0=0.0, a1=360.0, wobble=None):
    """A ring (or an arc from a0 to a1 degrees, closed at its ends): piping, hoops, handles. wobble(a) -> offset along axis."""
    q = Vector(axis).normalized().to_track_quat('Z', 'Y')
    c = Vector(center)
    full = abs(a1 - a0) >= 359.9
    rows = []
    for i in range(seg if full else seg + 1):
        a = math.radians(a0 + (a1 - a0) * i / seg)
        w = wobble(a) if wobble else 0
        rows.append([sh.bm.verts.new(c + q @ Vector(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b) + w)))
                     for b in (2 * math.pi * k / ring for k in range(ring))])
    pairs = list(zip(rows, rows[1:])) + ([(rows[-1], rows[0])] if full else [])
    for p, s in pairs:
        for k in range(ring):
            sh.bm.faces.new((p[k], s[k], s[(k + 1) % ring], p[(k + 1) % ring])).smooth = True
    if not full:
        sh.bm.faces.new(rows[0])
        sh.bm.faces.new(list(reversed(rows[-1])))
    return sh


def blend(sh, balls, res=0.05):
    """Ellipsoids melted into one smooth body (metaballs): animals, toys. balls: (center, radius or (rx, ry, rz)[, rotation])."""
    mb = bpy.data.metaballs.new('blend')
    mb.resolution = mb.render_resolution = res
    mb.threshold = 0.05
    for b in balls:
        rad = (b[1],) * 3 if isinstance(b[1], (int, float)) else b[1]
        e = mb.elements.new(type='ELLIPSOID')
        e.co = b[0]
        e.radius = 1.0
        e.stiffness = 2.0
        # with this threshold and stiffness the surface lies at 0.84 of an element's radius
        e.size_x, e.size_y, e.size_z = (x / 0.84 for x in rad)
        if len(b) > 2:
            e.rotation = b[2]
    o = bpy.data.objects.new('blend', mb)
    bpy.context.scene.collection.objects.link(o)
    me = bpy.data.meshes.new_from_object(evaluated(o))
    for p in me.polygons:
        p.use_smooth = True
    sh.bm.from_mesh(me)
    bpy.data.objects.remove(o)
    bpy.data.metaballs.remove(mb)
    bpy.data.meshes.remove(me)
    return sh


def letters(sh, text, fr, height, depth=0.03, fat=0.0, spacing=1.0, slant=0.0, curve=4):
    """Raised letters (Blender's own font) centred on fr's origin: fr's x along the line, y up, z out. fat thickens them; curve: how
    finely their bends are cut (2 for small ones)."""
    cu = bpy.data.curves.new('letters', 'FONT')
    cu.body = text
    cu.align_x, cu.align_y = 'CENTER', 'CENTER'
    cu.size = height / 0.7
    cu.extrude = depth / 2
    cu.offset = fat
    cu.space_character = spacing
    cu.shear = slant
    cu.resolution_u = curve
    o = bpy.data.objects.new('letters', cu)
    bpy.context.scene.collection.objects.link(o)
    me = bpy.data.meshes.new_from_object(evaluated(o))
    me.transform(fr @ Matrix.Translation((0, 0, depth / 2)))
    sh.bm.from_mesh(me)
    bpy.data.objects.remove(o)
    bpy.data.curves.remove(cu)
    bpy.data.meshes.remove(me)
    return sh


# ----- the Unscrew rules -----
def part(obj, static=False, min_cx=0.0):
    if static:
        obj['static'] = 1
    if min_cx:
        obj['minCx'] = round(min_cx, 2)
    return obj


def decor(obj, parent, min_cx=0.0):
    link_parent(obj, parent)
    if min_cx:
        obj['minCx'] = round(min_cx, 2)
    return obj


def link_parent(obj, parent):
    bpy.context.view_layer.update()  # matrix_world is stale right after setting location or rotation
    mw = obj.matrix_world.copy()
    obj.parent = parent
    obj.matrix_parent_inverse = parent.matrix_world.inverted()
    obj.matrix_world = mw
    return obj


def proxy(obj, subsurf=0):
    """A collision shape for obj: a linked copy of its mesh (so editing the shape updates both) with less smoothing."""
    pr = bpy.data.objects.new(obj.name + '_proxy', obj.data)
    link(pr)
    pr.matrix_world = obj.matrix_world.copy()
    link_parent(pr, obj)
    if subsurf:
        sub = pr.modifiers.new('smooth', 'SUBSURF')
        sub.levels = subsurf
    pr.display_type = 'WIRE'
    pr.hide_render = True
    return pr


def hit(obj, origin, direction):
    """Ray onto obj's final shape (modifiers included), in world space: (point, normal) or None."""
    ev = evaluated(obj)
    mi = obj.matrix_world.inverted()
    o = mi @ Vector(origin)
    d = (mi.to_3x3() @ Vector(direction)).normalized()
    ok, loc, nrm, _ = ev.ray_cast(o, d)
    if not ok:
        return None
    n = (obj.matrix_world.to_3x3().inverted().transposed() @ nrm).normalized()
    if n.dot(Vector(direction)) > 0:
        n = -n  # a ray from outside meets the outside: never trust a flipped face
    return obj.matrix_world @ loc, n


def screw(obj, point, normal, force=False, name='screw'):
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = 'SINGLE_ARROW'
    e.empty_display_size = 0.35
    link(e)
    e.matrix_world = Matrix.Translation(Vector(point)) @ frame_at(point, normal)
    link_parent(e, obj)
    if force:
        e['force'] = 1
    return e


def screw_on(obj, near, direction, force=False):
    """A screw on obj's surface where a ray along -direction from near (pushed outwards) meets it."""
    d = Vector(direction).normalized()
    h = hit(obj, Vector(near) + d * 3, -d)
    if h is None:
        return None
    return screw(obj, h[0], h[1], force)


def anchor_under(cover, host, point, normal):
    """The hidden screw a cover plate hides: on host, right under the cover's point."""
    return screw_on(host, point, normal, force=True)


def scatter_screws(obj, center, n=60, spacing=0.75, keep=lambda p, nrm: True, min_nz=-0.25):
    """Screw slots spread over a round part: rays from all around towards center. The game drops the ones that are
    blocked or too close to something, and hides the ones under a cover plate."""
    c = Vector(center)
    out = []
    golden = math.pi * (3 - math.sqrt(5))
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        r = math.sqrt(1 - z * z)
        d = Vector((math.cos(golden * i) * r, math.sin(golden * i) * r, z))
        h = hit(obj, c + d * 10, -d)
        if h is None:
            continue
        p, nrm = h
        if nrm.z < min_nz or not keep(p, nrm) or any((p - q).length < spacing for q in out):
            continue
        out.append(p)
        screw(obj, p, nrm)
    return out


def slab_into(bm, outer, inner, smooth=True):
    """Add a closed slab between two grids of points (outer[i][j], inner[i][j]) to bm: its two faces smooth,
    its four walls flat."""
    O = [[bm.verts.new(p) for p in row] for row in outer]
    I = [[bm.verts.new(p) for p in row] for row in inner]
    na, nb = len(O), len(O[0])
    faces = []
    for i in range(na - 1):
        for j in range(nb - 1):
            f = bm.faces.new((O[i][j], O[i + 1][j], O[i + 1][j + 1], O[i][j + 1]))
            g = bm.faces.new((I[i][j], I[i][j + 1], I[i + 1][j + 1], I[i + 1][j]))
            f.smooth = g.smooth = smooth
            faces += [f, g]
    for i in range(na - 1):
        for j in (0, nb - 1):
            faces.append(bm.faces.new((O[i][j], I[i][j], I[i + 1][j], O[i + 1][j])))
    for j in range(nb - 1):
        for i in (0, na - 1):
            faces.append(bm.faces.new((O[i][j], O[i][j + 1], I[i][j + 1], I[i][j])))
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    return bm


# ----- curved shells: hull panels, tanks, nozzles (shuttle.py) -----
class Curve:
    """A smooth line through rows (x, v1, v2, ...) in order of x: curve(x) -> (v1, v2, ...). A monotone cubic, so it never
    overshoots a point and is flat at every bump and dip. For the size of a hull along its length."""

    def __init__(self, rows):
        self.x = [r[0] for r in rows]
        self.v = [[r[k] for r in rows] for k in range(1, len(rows[0]))]
        self.m = [self._tangents(self.x, vs) for vs in self.v]

    @staticmethod
    def _tangents(xs, vs):
        n = len(xs)
        d = [(vs[i + 1] - vs[i]) / (xs[i + 1] - xs[i]) for i in range(n - 1)]
        m = [d[0]] + [0.0 if d[i - 1] * d[i] <= 0 else (d[i - 1] + d[i]) / 2 for i in range(1, n - 1)] + [d[-1]]
        for i in range(n - 1):
            if d[i] == 0:
                m[i] = m[i + 1] = 0.0
                continue
            a, b = m[i] / d[i], m[i + 1] / d[i]
            s = a * a + b * b
            if s > 9:
                k = 3 / math.sqrt(s)
                m[i], m[i + 1] = k * a * d[i], k * b * d[i]
        return m

    def __call__(self, x):
        x = min(max(x, self.x[0]), self.x[-1])
        i = 0
        while i < len(self.x) - 2 and self.x[i + 1] <= x:
            i += 1
        h = self.x[i + 1] - self.x[i]
        s = (x - self.x[i]) / h
        h00, h10, h01, h11 = 2 * s ** 3 - 3 * s ** 2 + 1, s ** 3 - 2 * s ** 2 + s, -2 * s ** 3 + 3 * s ** 2, s ** 3 - s ** 2
        return tuple(h00 * v[i] + h10 * h * m[i] + h01 * v[i + 1] + h11 * h * m[i + 1] for v, m in zip(self.v, self.m))


def shell(sh, outer, inner, a, b, fine, coarse=None):
    """A closed curved slab between two surfaces, outer(a, b) and inner(a, b) -> point, over a = (a0, a1) and b = (b0, b1).
    fine = (na, nb) cuts for the look; coarse the same for the collision shape of a Fine (default: a third of fine)."""
    def add(bm, n):
        A = [a[0] + (a[1] - a[0]) * k / n[0] for k in range(n[0] + 1)]
        B = [b[0] + (b[1] - b[0]) * k / n[1] for k in range(n[1] + 1)]
        slab_into(bm, [[outer(p, q) for q in B] for p in A], [[inner(p, q) for q in B] for p in A])
    add(sh.bm, fine)
    if getattr(sh, 'px', None) is not None:
        add(sh.px.bm, coarse or (max(1, math.ceil(fine[0] / 3)), max(1, math.ceil(fine[1] / 3))))
    return sh


def hoop(sh, loop, center=(0, 0, 0), axis=(0, 0, 1), seg=36, coarse=18):
    """Revolve a closed loop [(r, z), ...] that stays clear of the axis: a sleeve, a rocket nozzle, a tyre. Hollow, and closed."""
    q = Vector(axis).normalized().to_track_quat('Z', 'Y')
    c = Vector(center)

    def add(bm, n):
        rings = [[bm.verts.new(c + q @ Vector((r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z))) for k in range(n)]
                 for r, z in loop]
        for a, b in zip(rings, rings[1:] + rings[:1]):
            for k in range(n):
                bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k])).smooth = True
    add(sh.bm, seg)
    if getattr(sh, 'px', None) is not None:
        add(sh.px.bm, coarse)
    return sh


def turned(sh, profile, center=(0, 0, 0), axis=(0, 0, 1), seg=36, coarse=18):
    """Revolve [(r, z), ...] around axis, closed at both ends: tanks, domes, cones. Like Shape.lathe, in any direction."""
    q = Vector(axis).normalized().to_track_quat('Z', 'Y')
    c = Vector(center)

    def add(bm, n):
        rings = [[bm.verts.new(c + q @ Vector((max(r, 0.004) * math.cos(2 * math.pi * k / n), max(r, 0.004) * math.sin(2 * math.pi * k / n), z)))
                  for k in range(n)] for r, z in profile]
        for a, b in zip(rings, rings[1:]):
            for k in range(n):
                bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k])).smooth = True
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])
    add(sh.bm, seg)
    if getattr(sh, 'px', None) is not None:
        add(sh.px.bm, coarse)
    return sh


def skin(sh, surf, a, b, n=(1, 1), lift=0.006):
    """Paint: one thin sheet a hair above surf(a, b) -> (point, normal). Open underneath, so for decoration only: tiles, stripes,
    markings. Two triangles per cell, against twelve or more for Details.patch()."""
    A = [a[0] + (a[1] - a[0]) * k / n[0] for k in range(n[0] + 1)]
    B = [b[0] + (b[1] - b[0]) * k / n[1] for k in range(n[1] + 1)]
    P = [[surf(p, q) for q in B] for p in A]
    vs = [[sh.bm.verts.new(p + m * lift) for p, m in row] for row in P]
    for i in range(n[0]):
        for j in range(n[1]):
            f = sh.bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
            f.normal_update()
            if f.normal.dot(P[i][j][1]) < 0:
                f.normal_flip()
    return sh


# ----- building materials: bars, bolts, brickwork, thatch, wheels, people (mill.py, watertower.py) -----
def bar(sh, p0, p1, w, h=None, side=(0, 1, 0), bev=0.0):
    """A straight square bar from p0 to p1, w wide along side and h across it. For the look or decoration."""
    d = p1 - p0
    n = d.length
    d = d / n
    side = Vector(side)
    s = side - d * side.dot(d)
    s = (s if s.length > 1e-3 else d.orthogonal()).normalized()
    return Shape.box(sh, Vector((0, -w / 2, -(h or w) / 2)), Vector((n, w / 2, (h or w) / 2)), bev, frame(p0, d, s, d.cross(s)))


def bolts(sh, pts, n, r=0.022, h=0.014, seg=6):
    """Bolt or rivet heads at pts, standing out along n."""
    n = Vector(n)
    for p in pts:
        Shape.cyl(sh, Vector(p) + n * (h / 2 - 0.002), r, h, axis=n, seg=seg)
    return sh


def _tile(sh, q, lift, lean, rng):
    """One brick or shingle: a low block on the four corners q = [(point, normal), ...], the first two its lower edge."""
    k = lift * rng.uniform(0.75, 1.15)
    up = [k + lean, k + lean, k, k]
    lo = [sh.bm.verts.new(p - n * 0.004) for p, n in q]
    hi = [sh.bm.verts.new(p + n * t) for (p, n), t in zip(q, up)]
    fs = [sh.bm.faces.new(hi)] + [sh.bm.faces.new((lo[i], lo[(i + 1) % 4], hi[(i + 1) % 4], hi[i])) for i in range(4)]
    fs[0].normal_update()
    if fs[0].normal.dot(q[0][1]) < 0:
        for f in fs:
            f.normal_flip()


def slates(shapes, surf, half, v0, v1, w=0.2, h=0.08, gap=0.014, lift=0.014, weights=(0.75, 0.25), rng=None, skip=None, stagger=0.5, lean=0.0):
    """Courses of separate bricks, tiles or shingles on a surface, each a low block of its own, so the joints are real grooves.
    surf(u, v) -> (point, normal); half(v) is half the width at v. shapes get the bricks by weights: one Shape per colour.
    skip(u0, u1, v0, v1) leaves bricks out (under a door). lean lifts the lower edge of each one, for shingles that overlap."""
    rows = max(1, round((v1 - v0) / h))
    h = (v1 - v0) / rows
    for r in range(rows):
        a, b = v0 + r * h + gap / 2, v0 + (r + 1) * h - gap / 2
        hw = min(half(a), half(b))
        u = -hw - (w * stagger if r % 2 else 0)
        while u < hw - 0.01:
            c, d = max(u, -hw) + gap / 2, min(u + w, hw) - gap / 2
            u += w
            if d - c < 0.03 or (skip and skip(c, d, a, b)):
                continue
            _tile(rng.choices(shapes, weights[:len(shapes)])[0], [surf(c, a), surf(d, a), surf(d, b), surf(c, b)], lift, lean, rng)
    return shapes


def round_slates(shapes, surf, a0, a1, v0, v1, w=0.2, h=0.1, gap=0.014, lift=0.014, weights=(0.75, 0.25), rng=None, skip=None, lean=0.0):
    """Like slates(), for towers and cones: surf(a, v) -> (point, normal) with a an angle. Every course gets as many tiles as fit
    round it at that height, so they stay upright where a cone narrows. skip(a0, a1, v0, v1) leaves tiles out."""
    rows = max(1, round((v1 - v0) / h))
    h = (v1 - v0) / rows
    for r in range(rows):
        a, b = v0 + r * h + gap / 2, v0 + (r + 1) * h - gap / 2
        rad = (surf(a0 + 0.05, a)[0] - surf(a0, a)[0]).length / 0.05
        n = max(2, round(rad * (a1 - a0) / w))
        st = (a1 - a0) / n
        g = gap / 2 / max(rad, 0.02)
        for k in range(n + r % 2):
            c, d = a0 + (k - 0.5 * (r % 2)) * st, a0 + (k + 1 - 0.5 * (r % 2)) * st
            c, d = max(c, a0) + g, min(d, a1) - g
            if d - c < 0.2 * st or (skip and skip(c, d, a, b)):
                continue
            _tile(rng.choices(shapes, weights[:len(shapes)])[0], [surf(c, a), surf(d, a), surf(d, b), surf(c, b)], lift, lean, rng)
    return shapes


def crag(f, lo, hi, warp, step=0.22, coarse=0.6):
    """Rock: a box cut into a grid whose every point is moved by warp(p) -> p. As warp only looks at the place, two pieces of rock
    side by side still fit. The Fine shape f gets it as its look (flat facets) and, with a coarser grid, as its collision shape."""
    lo, hi = Vector(lo), Vector(hi)

    def add(bm, st):
        n = [max(1, round((hi[k] - lo[k]) / st)) for k in range(3)]
        vs = {}

        def at(i, j, k):
            key = (i, j, k)
            if key not in vs:
                vs[key] = bm.verts.new(warp(Vector((lo.x + (hi.x - lo.x) * i / n[0], lo.y + (hi.y - lo.y) * j / n[1], lo.z + (hi.z - lo.z) * k / n[2]))))
            return vs[key]
        fs = []
        for ax in range(3):
            u, v = (ax + 1) % 3, (ax + 2) % 3
            for end in (0, n[ax]):
                for i in range(n[u]):
                    for j in range(n[v]):
                        q = []
                        for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                            k = [0, 0, 0]
                            k[ax], k[u], k[v] = end, a, b
                            q.append(at(*k))
                        if not end:
                            q.reverse()
                        fs += [bm.faces.new((q[0], q[1], q[2])), bm.faces.new((q[0], q[2], q[3]))] if (i + j) % 2 else [bm.faces.new((q[0], q[1], q[3])), bm.faces.new((q[1], q[2], q[3]))]
        bmesh.ops.recalc_face_normals(bm, faces=fs)
    add(f.bm, step)
    add(f.px.bm, coarse)
    return f


def thatch(sh, surf, half, v0, v1, step=0.055, course=0.36, lift=0.012, ledge=0.035, rough=0.014, seed=0.0, fringe=0.03):
    """Reed thatch on a surface, for the look only: layers that thicken towards their cut lower edge, with streaks along the reed.
    surf(u, v) -> (point, normal), v runs from the eaves (v0) up to the top (v1); half(v) is half the width at v."""
    from mathutils import noise
    n = max(1, round((v1 - v0) / course))
    rows = []
    for c in range(n):
        for f, k in ((0.0, 1.0), (0.5, 0.55), (0.96, 0.08)):
            rows.append((v0 + (v1 - v0) * (c + f) / n, k, c))
    rows.append((v1, 0.0, n))
    nu = max(2, round(2 * max(half(v0), half(v1)) / step))
    grid = []
    for v, k, c in rows:
        hw = half(v)
        row = []
        for i in range(nu + 1):
            u = -hw + 2 * hw * i / nu
            t = noise.noise(Vector((u * 19 + seed, v * 1.7 + c * 3.1, seed * 0.7)))
            dv = fringe * noise.noise(Vector((u * 31, c * 5.3, seed + 9))) if k == 1.0 else 0
            p, m = surf(u, max(v0 - 0.02, v + dv))
            row.append(p + m * (lift + ledge * k + rough * t))
        grid.append(row)
    vs = [[sh.bm.verts.new(p) for p in r] for r in grid]
    want = surf(0, (v0 + v1) / 2)[1]
    f = []
    for a, b in zip(vs, vs[1:]):
        for i in range(nu):
            f.append(sh.bm.faces.new((a[i], a[i + 1], b[i + 1], b[i])))
    # a skirt all the way round, down to the slab underneath
    rim = [(0, i) for i in range(nu + 1)] + [(j, nu) for j in range(1, len(vs))] + [(len(vs) - 1, i) for i in range(nu - 1, -1, -1)] + [(j, 0) for j in range(len(vs) - 2, 0, -1)]
    low = []
    for j, i in rim:
        v = rows[j][0]
        hw = half(v)
        p, m = surf(-hw + 2 * hw * i / nu, v)
        low.append(sh.bm.verts.new(p - m * 0.02))
    for k in range(len(rim)):
        (j0, i0), (j1, i1) = rim[k], rim[(k + 1) % len(rim)]
        f.append(sh.bm.faces.new((vs[j1][i1], vs[j0][i0], low[k], low[(k + 1) % len(rim)])))
    for q in f:
        q.smooth = True
    g = f[nu * (len(vs) // 2) + nu // 2]
    g.normal_update()
    if g.normal.dot(want) < 0:
        for q in f:
            q.normal_flip()
    return sh


def spokes(sh, c, axis, r, n=4, w=0.075, h=0.07):
    """n spokes of a wheel round axis, as bars straight through its middle."""
    q = Vector(axis).normalized().to_track_quat('Z', 'Y')
    for k in range(n // 2):
        a = math.pi * k / (n // 2) + 0.3
        d = q @ Vector((math.cos(a), math.sin(a), 0))
        bar(sh, c - d * r, c + d * r, w, h, side=q @ Vector((-math.sin(a), math.cos(a), 0)))
    return sh


def figure(b, name, coat, c, h=0.72, legs='wood_b', arms=((-0.17, -0.06, 0.4), (0.17, -0.06, 0.4)), min_cx=0.0, half=None):
    """A little person of height h standing at c, looking to the front (-y): a part of Build b, without screws or a hat.
    half: half the width and depth of the collision shape; 0.16 or more hides an anchor under the feet.
    It needs the materials 'skin' and 'black'; arms are the hands' places for h = 0.72."""
    V = lambda x, y, z: Vector((x, y, z))  # noqa: E731
    k = h / 0.72
    f = Fine()
    hx, hy = half or (0.18 * k, 0.14 * k)
    f.px.box(c + V(-hx, -hy, 0), c + V(hx, hy, 0.74 * k), 0)
    f.look(lambda q: blend(q, [(c + V(0, 0, 0.36) * k, (0.125 * k, 0.1 * k, 0.17 * k)), (c + V(0, 0, 0.47) * k, (0.12 * k, 0.085 * k, 0.07 * k))] +
                           [(c + (V(s * 0.13, 0, 0.47) * 0.5 + V(*a) * 0.5) * k, (0.05 * k, 0.05 * k, 0.1 * k)) for s, a in zip((-1, 1), arms)], 0.045))
    for s, a in zip((-1, 1), arms):    # an arm that reaches far gets a forearm, so that its hand doesn't float
        u, v = V(s * 0.1, 0, 0.46), V(*a)
        if (v - u).length > 0.21:
            f.look(lambda q: q.tube([c + u * k, c + (u * 0.15 + v * 0.85) * k, c + (u * 0.02 + v * 0.98) * k], [0.045 * k, 0.034 * k, 0.03 * k], seg=8))  # noqa: B023
    p = b.part(name, coat, f, min_cx)
    lg = Shape()
    for s in (-1, 1):
        lg.tube([c + V(s * 0.055, 0, 0.0) * k, c + V(s * 0.06, 0, 0.26) * k], [0.052 * k, 0.062 * k], seg=10)
    b.deco(p, legs, lg)
    sk = Shape().blob(c + V(0, -0.005, 0.62) * k, (0.078 * k, 0.08 * k, 0.088 * k), seg=16, rings=10)
    for a in arms:
        sk.blob(c + V(*a) * k, (0.032 * k,) * 3, seg=8, rings=6)
    sk.blob(c + V(0, -0.085, 0.61) * k, (0.018 * k, 0.02 * k, 0.02 * k), seg=8, rings=5)
    b.deco(p, 'skin', sk)
    ey = Shape()
    for s in (-1, 1):
        ey.blob(c + V(s * 0.03, -0.074, 0.635) * k, (0.009 * k, 0.008 * k, 0.012 * k), seg=6, rings=4)
    b.deco(p, 'black', ey)
    return p


def apron(b, host, m, k=1.0, strings=None):
    """An apron on somebody of figure(), person() or folk() (dress/extra give the k), that follows the belly. strings: a material."""
    def at(a, z):
        w = max((1 - max(0.0, z - 0.36) ** 2 / 0.17 ** 2) ** 0.5, (max(0.0, 1 - (z - 0.47) ** 2 / 0.07 ** 2)) ** 0.5 * 0.93)
        g = 0.02 + 0.03 * soft((0.36 - z) / 0.2)
        return Vector(((0.125 * w + g) * math.sin(a), -(0.1 * w + g) * math.cos(a), z)) * k
    half = lambda z: 1.25 - 0.62 * soft((z - 0.3) / 0.09)  # noqa: E731
    zs = [0.15 + 0.33 * j / 12 for j in range(13)]
    b.deco(host, m, sheet(Shape(), [[at(half(z) * (-1 + 2 * i / 16), z) for z in zs] for i in range(17)], 0.008 * k))
    if strings:
        b.deco(host, strings, Shape().tube([at(math.pi * (-1 + 2 * i / 24), 0.315) * 1.0 for i in range(25)], [0.008 * k] * 25, seg=5))
    return host


def horse(b, name, c, turn=0.0, m='horse', min_cx=0.0, saddle='saddle'):
    """A horse standing at c, looking along +x (turned by turn), saddled: a part of Build b, with one screw on the saddle.
    It needs the materials 'mane', 'black' and 'wood_b', besides its own."""
    V = lambda x, y, z: Vector((x, y, z))  # noqa: E731
    rot = Matrix.Rotation(turn, 3, 'Z')
    P = lambda x, y, z: c + rot @ V(x, y, z)  # noqa: E731
    X = rot @ V(1, 0, 0)
    D2R = math.pi / 180
    fr = Matrix.Translation(c) @ rot.to_4x4()
    f = Fine()
    f.px.box(V(-0.5, -0.17, 0.0), V(0.42, 0.17, 1.02), 0, fr).box(V(0.3, -0.1, 0.55), V(0.66, 0.1, 1.2), 0, fr)
    e = lambda o, r: (P(*o), r, (rot.to_4x4()).to_quaternion())  # noqa: E731
    f.look(lambda q: blend(q, [e((-0.24, 0, 0.72), (0.23, 0.175, 0.19)), e((0.0, 0, 0.71), (0.22, 0.16, 0.17)), e((0.22, 0, 0.74), (0.19, 0.16, 0.19)),
                               e((0.38, 0, 0.88), (0.13, 0.085, 0.15)), e((0.48, 0, 1.0), (0.12, 0.075, 0.12)), e((0.6, 0, 1.0), (0.13, 0.075, 0.085)), e((0.72, 0, 0.92), (0.1, 0.06, 0.07)),
                               e((-0.33, 0.09, 0.55), (0.08, 0.06, 0.14)), e((-0.33, -0.09, 0.55), (0.08, 0.06, 0.14)), e((0.25, 0.09, 0.55), (0.065, 0.055, 0.13)), e((0.25, -0.09, 0.55), (0.065, 0.055, 0.13))], 0.04))

    def limbs(q):
        for x, k in ((0.25, 0.02), (-0.33, -0.05)):
            for y in (-0.095, 0.095):
                d = 0.05 if y > 0 else -0.03
                q.tube([P(x, y, 0.56), P(x + k * 0.6 + d * 0.5, y, 0.34), P(x + k + d, y, 0.3), P(x + d * 0.7, y, 0.08)], [0.055, 0.036, 0.038, 0.03], seg=10)
        for y in (-0.045, 0.045):
            q.cyl(P(0.5, y, 1.13), 0.026, 0.11, axis=rot @ V(-0.1, y * 2, 1), r2=0.004, seg=8)
    f.look(limbs)
    p = b.part(name, m, f, min_cx)
    mn = Shape()
    for x in (0.25, -0.33):
        for y in (-0.095, 0.095):
            mn.cyl(P(x + (0.05 if y > 0 else -0.03) * 0.7 + 0.008, y, 0.042), 0.047, 0.084, r2=0.036, seg=10)
    blend(mn, [e((0.42, 0, 1.08), (0.05, 0.03, 0.06)), e((0.36, 0, 1.02), (0.05, 0.035, 0.07)), e((0.29, 0, 0.95), (0.05, 0.035, 0.06)), e((0.52, 0, 1.1), (0.05, 0.03, 0.035))], 0.03)
    mn.tube([P(-0.45, 0, 0.82), P(-0.55, 0, 0.75), P(-0.58, 0, 0.55), P(-0.56, 0.01, 0.36)], [0.03, 0.05, 0.055, 0.012], seg=10)
    b.deco(p, 'mane', mn)
    ey = Shape()
    for y in (-0.068, 0.068):
        ey.blob(P(0.585, y, 1.02), (0.014, 0.012, 0.015), seg=8, rings=5)
    b.deco(p, 'black', ey)
    sd = Shape()
    n, k = 8, 10
    sheet(sd, [[P(-0.2 + 0.3 * i / n, 0.182 * math.sin((-95 + 190 * j / k) * D2R), 0.71 + (0.196 + 0.03 * (abs(i / n - 0.5) * 2) ** 3) * math.cos((-95 + 190 * j / k) * D2R)) for j in range(k, -1, -1)] for i in range(n + 1)], 0.03)
    b.deco(p, saddle, sd)
    hs = Shape()
    hs.blob(P(-0.05, 0, 0.91), (0.11, 0.11, 0.05), seg=14, rings=8)
    hs.blob(P(0.07, 0, 0.955), (0.024, 0.024, 0.045), seg=8, rings=6)
    for y in (-0.19, 0.19):
        bar(hs, P(-0.03, y, 0.75), P(-0.03, y, 0.48), 0.02, 0.02, side=X)
        torus(hs, P(-0.03, y, 0.44), 0.04, 0.01, axis=X, seg=12, ring=5)
    b.deco(p, 'wood_b', hs)
    b.scr(p, P(-0.05, 0, 0.955), UP, True, min_cx)
    return p


def bend(sh, fn, start=0):
    """Move every vertex of sh from index start on through fn(point) -> point: lettering wrapped round a tank.
    Blender's letters are loose fronts, backs and sides; welded first, or some of them end up inside out."""
    sh.bm.verts.ensure_lookup_table()
    bmesh.ops.remove_doubles(sh.bm, verts=sh.bm.verts[start:], dist=1e-5)
    sh.bm.verts.ensure_lookup_table()
    for v in sh.bm.verts[start:]:
        v.co = fn(v.co.copy())
    return sh


# ----- houses and gardens: plots of land, plants, people (cottage.py, villa.py) -----
def sb(sh, x0, x1, y0, y1, z0, z1, bev=0.0, fr=None):
    """A plain box for the look or for decoration, in the axes of fr."""
    return Shape.box(sh, Vector((x0, y0, z0)), Vector((x1, y1, z1)), bev, fr)


def bx(x0, x1, y0, y1, z0, z1, step=0.4, sh=None, bev=0.0, fr=None):
    """A box for a part: its look cut into a grid, and the plain box as its collision shape."""
    return (sh or Fine()).box(Vector((x0, y0, z0)), Vector((x1, y1, z1)), bev, fr, step=step)


def solid(lo, hi, *looks):
    """A Fine whose collision shape is one plain box, drawn by looks: functions that add to a Shape."""
    f = Fine()
    f.px.box(Vector(lo), Vector(hi), 0)
    for fn in looks:
        f.look(fn)
    return f


def decal(o):
    """Paint: it darkens nothing around it in bake_shading()."""
    o['decal'] = 1
    return o


def soft(t):
    """Smoothly from 0 to 1."""
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def flat(o, ex, d=0.0):
    """The surface of an upright wall through o, ex to the right as you look at it: surf(u, z) -> (point, normal)."""
    ex = Vector(ex)
    n = ex.cross(UP)
    return lambda u, z: (Vector(o) + ex * u + UP * z + n * d, n)


def person(b, name, coat, c, h=0.72, dress=None, turn=0.0, legs='wood_b', arms=((-0.17, -0.06, 0.4), (0.17, -0.06, 0.4)), min_cx=0.0, top=0.74, force=True):
    """figure() with one screw on the head, looking to the front and then turned by turn degrees. dress(part, k) adds hats, hair
    and clothes as decoration, at the origin and k = h / 0.72 big."""
    p = figure(b, name, coat, Vector((0, 0, 0)), h, legs, arms, min_cx, half=(0.17, 0.165))
    if dress:
        dress(p, h / 0.72)
    b.scr(p, Vector((0, 0, top * h / 0.72)), UP, force, min_cx)
    bpy.context.view_layer.update()
    p.matrix_world = Matrix.Translation(Vector(c)) @ Matrix.Rotation(math.radians(turn), 4, 'Z') @ p.matrix_world
    bpy.context.view_layer.update()
    return p


def leaf(sh, o, d, s, fold=0.0, n=None):
    """One leaf or petal: a diamond around o, d its half length, s its half width; fold lifts its sides along n."""
    f = n * fold if n is not None else Vector((0, 0, 0))
    return sh.bm.faces.new([sh.bm.verts.new(v) for v in (o - d, o + s + f, o + d, o - s + f)])


def foliage(shapes, balls, count, size, rng, weights=None, droop=0.2, core=None):
    """Leaves all over a few balls [(centre, (rx, ry, rz)), ...], shared out over shapes (one per colour): a crown, a hedge, a bush.
    core: a Shape that gets the balls themselves, a little smaller, so that you can't look through it."""
    vol = [r[0] * r[1] + r[1] * r[2] + r[0] * r[2] for _, r in balls]
    for c, r in balls:
        if core is not None:
            core.blob(c, [x * 0.86 for x in r], seg=12, rings=8)
    for (c, r), v in zip(balls, vol):
        c = Vector(c)
        for _ in range(round(count * v / sum(vol))):
            n = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0.12, 1))).normalized()
            p = c + Vector((n.x * r[0], n.y * r[1], n.z * r[2])) * rng.uniform(0.86, 1.04)
            if any(((p - Vector(c2)).x / r2[0]) ** 2 + ((p - Vector(c2)).y / r2[1]) ** 2 + ((p - Vector(c2)).z / r2[2]) ** 2 < 0.7 for c2, r2 in balls if c2 is not c):
                continue
            t = n.orthogonal().normalized()
            a = rng.uniform(0, 2 * math.pi)
            d = (t * math.cos(a) + n.cross(t) * math.sin(a) + n * rng.uniform(0.0, 0.5) - UP * droop).normalized()
            s = d.cross(n)
            if s.length < 1e-3:
                continue
            k = size * rng.uniform(0.75, 1.25)
            leaf(rng.choices(shapes, weights)[0], p, d * k, s.normalized() * k * 0.55, k * 0.2, n)
    return shapes


def climber(b, host, surf, stems, leaves, blooms=(), stem='bark', count=60, size=0.05, rng=None, bloom=0.03, share=0.25, min_cx=0.0):
    """Ivy, roses or wisteria up a wall. stems: (u, v0, v1, spread) on surf(u, v) -> (point, normal); leaves and blooms: material
    names; a share of the leaves carry a flower of radius bloom."""
    lf, st, fl = [Shape() for _ in leaves], Shape(), [Shape() for _ in blooms]
    for u0, v0, v1, sp in stems:
        at = lambda t: u0 + 0.3 * sp * math.sin(t * 5 + u0 * 3)  # noqa: B023, E731
        pts = []
        for k in range(7):
            p, n = surf(at(k / 6), v0 + (v1 - v0) * k / 6)
            pts.append(p + n * 0.02)
        st.tube(pts, [0.014 * (1 - 0.6 * k / 6) for k in range(7)], seg=4)
        for _ in range(count):
            t = rng.random() ** 1.25
            p, n = surf(at(t) + rng.gauss(0, sp * 0.4 * (1.15 - t)), v0 + (v1 - v0) * t)
            ex = UP.cross(n)
            ex = ex.normalized() if ex.length > 1e-3 else n.orthogonal().normalized()
            up = n.cross(ex)
            a = rng.uniform(-0.9, 0.9) - math.pi / 2
            d = ex * math.cos(a) + up * math.sin(a)
            o = p + n * rng.uniform(0.022, 0.05)
            leaf(rng.choice(lf), o, d * size * rng.uniform(0.55, 0.9), n.cross(d) * size * rng.uniform(0.4, 0.6), 0.012, n)
            if blooms and rng.random() < share:
                r = bloom * rng.uniform(0.7, 1.15)
                rng.choice(fl).blob(o + n * r * 0.6 + ex * rng.uniform(-0.03, 0.03), (r, r, r), seg=6, rings=4)
    b.deco(host, stem, st, min_cx)
    for m, q in list(zip(leaves, lf)) + list(zip(blooms, fl)):
        if q.bm.faces:
            decal(b.deco(host, m, q, min_cx))
        else:
            q.bm.free()


def tufts(sh, spots, rng, h=(0.07, 0.16), blades=5, w=0.013, spread=0.04):
    """Tussocks of long grass at spots, as single triangles."""
    for p in spots:
        for _ in range(blades):
            k, a = rng.uniform(*h), rng.uniform(0, 6.28)
            o = Vector(p) + Vector((rng.uniform(-spread, spread), rng.uniform(-spread, spread), -0.01))
            s = Vector((-math.sin(a), math.cos(a), 0)) * w
            sh.bm.faces.new([sh.bm.verts.new(v) for v in (o - s, o + s, o + Vector((math.cos(a) * k * 0.4, math.sin(a) * k * 0.4, k)))])
    return sh


def strata(sh, o, ex, length, n, z0, z1, wave=0.035):
    """A wavy band of another colour on an upright cut face from o along ex: layers in the soil. Paint, so mark it as a decal."""
    N = max(6, round(length / 0.16))
    vs = []
    for k in range(N + 1):
        p = Vector(o) + ex * (0.03 + (length - 0.06) * k / N) + n * 0.004
        q = p.x + p.y
        a = wave * math.sin(q * 2.3 + z0 * 20) + wave * 0.6 * math.sin(q * 6.1 + z0 * 9)
        vs.append((sh.bm.verts.new(p + UP * (z0 + a)), sh.bm.verts.new(p + UP * (z1 + a * 0.6 + 0.012 * math.sin(q * 11)))))
    for e, f in zip(vs, vs[1:]):
        sh.bm.faces.new((e[0], f[0], f[1], e[1]))
    return sh


def slab(sh, outline, z0, z1, bev=0.0):
    """An upright prism on a ground plan [(x, y), ...]; it may have inner corners, like an L."""
    return sh.prism([Vector((x, y, z0)) for x, y in outline], UP * (z1 - z0), bev)


def hollow(f, outline, side, z0, z1, u0, u1, v0, v1, depth, step=0.06, even=False):
    """A block of ground on a plan outline, with a burrow in the upright face over its edge number side: u0..u1 along that edge,
    v0..v1 high and depth deep, rounded in the look and square in the collision shape of the Fine f. The two corners of the edge
    must be right angles and the ground behind it deeper than depth. Returns the frame of the burrow's back wall: x to the right
    as you look in, y up, z out. even: a smooth mouth for a burrow much wider than it is high (the first ones don't have it, so that they
    stay as they are when they are built again)."""
    pts = [Vector((x, y, 0)) for x, y in outline]
    n = len(pts)
    area = sum(pts[i].x * pts[(i + 1) % n].y - pts[(i + 1) % n].x * pts[i].y for i in range(n))
    if area < 0:
        pts.reverse()
        side = (n - 2 - side) % n
        L = (pts[(side + 1) % n] - pts[side]).length
        u0, u1 = L - u1, L - u0
    a, b = pts[side], pts[(side + 1) % n]
    L = (b - a).length
    ex = (b - a) / L
    out = ex.cross(UP)
    # the look: every face but the burrow's, which is a grid pushed in where the burrow is
    g = Shape()
    lo = [g.bm.verts.new(p + UP * z0) for p in pts]
    hi = [g.bm.verts.new(p + UP * z1) for p in pts]
    fs = [g.bm.faces.new(list(reversed(lo))), g.bm.faces.new(hi)]
    for i in range(n):
        if i != side:
            j = (i + 1) % n
            fs.append(g.bm.faces.new((lo[i], lo[j], hi[j], hi[i])))
    nu, nv = max(2, round(L / step)), max(2, round((z1 - z0) / step))
    um, vm, hu, hv = (u0 + u1) / 2, (v0 + v1) / 2, (u1 - u0) / 2, (v1 - v0) / 2

    def at(i, j):
        u, z = L * i / nu, z0 + (z1 - z0) * j / nv
        q = (abs((u - um) / hu) ** 3 + abs((z - vm) / hv) ** 3) ** (1 / 3)
        d = 0.0
        if even and 0 < i < nu and 0 < j < nv and q > 0.3:                    # onto the rim by the shortest way
            a_, b_, r = u, z, q
            for _ in range(4):
                gu = math.copysign(abs((a_ - um) / hu) ** 2, a_ - um) / hu / r ** 2
                gv = math.copysign(abs((b_ - vm) / hv) ** 2, b_ - vm) / hv / r ** 2
                t = (1 - r) / (gu * gu + gv * gv)
                a_, b_ = a_ + gu * t, b_ + gv * t
                r = (abs((a_ - um) / hu) ** 3 + abs((b_ - vm) / hv) ** 3) ** (1 / 3)
            if math.hypot(a_ - u, b_ - z) < 0.62 * step:
                return a + ex * a_ + UP * b_
        if 0 < i < nu and 0 < j < nv and q > 0:
            if not even and abs(1 - 1 / q) * math.hypot(u - um, z - vm) < 0.56 * step:     # near the rim: onto it, for a smooth mouth
                u, z = um + (u - um) / q, vm + (z - vm) / q
            elif q < 1:
                d = depth * 1.02 * soft((1 - q) / 0.2 + 0.4)
        return a + ex * u + UP * z - out * d
    P = [[g.bm.verts.new(at(i, j)) for j in range(nv + 1)] for i in range(nu + 1)]
    for i in range(nu):
        for j in range(nv):
            q = g.bm.faces.new((P[i][j], P[i + 1][j], P[i + 1][j + 1], P[i][j + 1]))
            q.normal_update()
            q.smooth = abs(q.normal.dot(out)) < 0.97
    me = bpy.data.meshes.new('tmp')
    g.bm.to_mesh(me)
    g.bm.free()
    f.bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    # what screws and rays see: the ground behind the burrow, and four blocks round its mouth
    back = [p.copy() for p in pts]
    back[side] -= out * depth
    back[(side + 1) % n] -= out * depth
    f.px.prism([p + UP * z0 for p in back], UP * (z1 - z0))
    fr = frame(a, ex, UP, out)
    e = 0.004
    for x0, x1, y0, y1 in ((0.0, u0, z0, z1), (u1, L, z0, z1), (u0 - e, u1 + e, z0, v0), (u0 - e, u1 + e, v1, z1)):
        if x1 - x0 > 0.02 and y1 - y0 > 0.01:
            f.px.box(Vector((x0, y0, -depth - e)), Vector((x1, y1, 0)), 0, fr)
    return frame(a + ex * um + UP * vm - out * depth, ex, UP, out)


# ----- streets, vehicles and who's in them (fireengine.py, canalhouse.py) -----
def place(sh, fr):
    """Moves everything in a Shape by a matrix."""
    bmesh.ops.transform(sh.bm, matrix=fr, verts=list(sh.bm.verts))
    return sh


def at_(c, turn=0.0, size=1.0):
    """A place to build something at: c, turned by turn degrees and size times as big."""
    return Matrix.Translation(Vector(c)) @ Matrix.Rotation(math.radians(turn), 4, 'Z') @ Matrix.Scale(size, 4)


def facing(o, d):
    """The frame of an upright face through o that looks along d (level): x to the right as you look at it, y up, z out."""
    d = Vector(d).normalized()
    return frame(o, UP.cross(d), UP, d)


def text(b, host, m, s, fr, h, depth=0.012, fat=0.003, spacing=1.05, min_cx=0.0):
    """Lettering on a face with frame fr (facing()), centred on its origin."""
    return decal(b.deco(host, m, letters(Shape(), s, fr, h, depth, fat, spacing), min_cx))


def joints(sh, x0, x1, y0, y1, z, dx, dy, w=0.005, bond=False):
    """The joints of paving or a floor as flat paint: every dx and dy. bond staggers the short ones, for bricks and boards along x."""
    def quad(a, b, c, d):
        sh.bm.faces.new([sh.bm.verts.new((p, q, z + 0.0025)) for p, q in ((a, c), (b, c), (b, d), (a, d))])
    nx, ny = max(1, round((x1 - x0) / dx)), max(1, round((y1 - y0) / dy))
    for k in range(1, ny):
        y = y0 + (y1 - y0) * k / ny
        quad(x0, x1, y - w, y + w)
    if not bond:
        for k in range(1, nx):
            x = x0 + (x1 - x0) * k / nx
            quad(x - w, x + w, y0, y1)
        return sh
    for r in range(ny):
        for k in range(nx + r % 2):
            x = x0 + (x1 - x0) * (k + (0 if r % 2 else 0.5)) / nx
            if x0 + 0.02 < x < x1 - 0.02:
                quad(x - w, x + w, y0 + (y1 - y0) * r / ny, y0 + (y1 - y0) * (r + 1) / ny)
    return sh


def stripes(sh, fr, w, h, step, lean=1.0, share=0.5, lift=0.004):
    """Slanting stripes on a w by h rectangle centred on fr's origin, cut off at its edges: paint, so mark it as a decal."""
    def clip(poly, ax, lim, keep):
        out = []
        for p, q in zip(poly, poly[1:] + poly[:1]):
            a, b = keep * (p[ax] - lim) >= 0, keep * (q[ax] - lim) >= 0
            if a:
                out.append(p)
            if a != b:
                t = (lim - p[ax]) / (q[ax] - p[ax])
                out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
        return out
    k = -math.ceil((w + abs(lean) * h) / step)
    while k * step < w + abs(lean) * h:
        x = -w / 2 + k * step
        poly = [(x, -h / 2), (x + step * share, -h / 2), (x + step * share + lean * h, h / 2), (x + lean * h, h / 2)]
        for lim, keep in ((-w / 2, 1), (w / 2, -1)):
            poly = clip(poly, 0, lim, keep) if poly else poly
        if len(poly) > 2 and max(p[0] for p in poly) - min(p[0] for p in poly) > 1e-3:
            sh.bm.faces.new([sh.bm.verts.new(fr @ Vector((p[0], p[1], lift))) for p in poly])
        k += 1
    return sh


def human(b, host, fr, coat, legs='down', lean=0.0, trousers='denim', hair='hair', skin='skin', arms=((-0.16, -0.16, 0.12), (0.16, -0.16, 0.12)), style='short', feet='black', nod=0.0):
    """Someone who doesn't stand up straight, as decoration on a part: fr puts the hips, looking to -y. legs: 'down' for sitting,
    'out' for lying, None for in the bath. lean tips the upper body back, in degrees; nod the head forward. arms: where the hands are.
    0.47 high above the hips; scale fr for someone bigger (at_). Returns the frame of the upper body, to put a hat in (head at z 0.4)."""
    V = lambda x, y, z: Vector((x, y, z))  # noqa: E731
    up = fr @ Matrix.Rotation(math.radians(-lean), 4, 'X')
    c = Shape()
    blend(c, [(V(0, 0, 0.12), (0.115, 0.09, 0.15)), (V(0, 0, 0.24), (0.12, 0.08, 0.07))], 0.045)
    for s, h in zip((-1, 1), arms):
        c.tube([V(s * 0.11, 0, 0.255), V(s * 0.155, h[1] * 0.4, (0.25 + h[2]) / 2 - 0.02)], [0.042, 0.036], seg=7)
    head = Matrix.Translation((0, 0, 0.32)) @ Matrix.Rotation(math.radians(nod), 4, 'X') @ Matrix.Translation((0, 0, -0.32))
    fc = Shape().blob(V(0, -0.005, 0.395), (0.078, 0.08, 0.088), seg=14, rings=9).blob(V(0, -0.085, 0.385), (0.018, 0.02, 0.02), seg=7, rings=5)
    sk = Shape().cyl(V(0, 0, 0.3), 0.034, 0.08, seg=8)
    for s, h in zip((-1, 1), arms):
        sk.tube([V(s * 0.155, h[1] * 0.4, (0.25 + h[2]) / 2 - 0.02), V(*h)], [0.03, 0.026], seg=7).blob(V(*h), (0.032,) * 3, seg=7, rings=5)
    bk = Shape()
    for s in (-1, 1):
        bk.blob(V(s * 0.03, -0.074, 0.41), (0.009, 0.008, 0.012), seg=6, rings=4)
    b.deco(host, coat, place(c, up))
    b.deco(host, skin, place(sk, up))
    b.deco(host, skin, place(fc, up @ head))
    b.deco(host, 'black', place(bk, up @ head))
    if hair:
        hr = Shape().blob(V(0, 0.016, 0.425), (0.085, 0.078, 0.07), seg=12, rings=7)
        if style == 'long':
            hr.blob(V(0, 0.05, 0.35), (0.075, 0.045, 0.11), seg=10, rings=7)
        if style == 'bun':
            hr.blob(V(0, 0.04, 0.51), (0.04, 0.04, 0.036), seg=9, rings=6)
        b.deco(host, hair, place(hr, up @ head))
    if legs:
        lg, ft = Shape(), Shape()
        for s in (-1, 1):
            if legs == 'down':
                lg.tube([V(s * 0.055, 0.02, 0.05), V(s * 0.06, -0.2, 0.06), V(s * 0.06, -0.23, 0.03), V(s * 0.06, -0.235, -0.19)], [0.062, 0.055, 0.052, 0.045], seg=8)
                ft.blob(V(s * 0.06, -0.265, -0.2), (0.04, 0.07, 0.03), seg=8, rings=5)
            else:
                lg.tube([V(s * 0.055, 0.02, 0.05), V(s * 0.062, -0.22, 0.075), V(s * 0.058, -0.46, 0.035)], [0.06, 0.05, 0.036], seg=8)
                ft.blob(V(s * 0.058, -0.49, 0.06), (0.032, 0.03, 0.055), seg=8, rings=5)
        b.deco(host, trousers, place(lg, fr))
        b.deco(host, feet, place(ft, fr))
    return up @ head


def cat(b, name, c, turn=0.0, m='cat', m2='white', pose='sit', size=1.0, min_cx=0.0, force=True):
    """A cat at c, looking to the front and then turned: a part of Build b with one screw on its back. pose: 'sit' or 'curl'
    (asleep). It needs 'black', and is about 0.36 high sitting (0.2 asleep) for size 1."""
    V = lambda x, y, z: Vector((x, y, z))  # noqa: E731
    g = at_(c, turn, size)
    f, w, k = Fine(), Shape(), Shape()
    if pose == 'sit':
        f.px.box(V(-0.16, -0.16, 0), V(0.16, 0.18, 0.3), 0)
        f.look(lambda q: blend(q, [(V(0, 0.05, 0.1), (0.095, 0.115, 0.1)), (V(0, -0.01, 0.18), (0.068, 0.075, 0.1)), (V(0, -0.05, 0.31), (0.068, 0.062, 0.058))], 0.035))
        f.look(lambda q: [q.tube([V(s * 0.04, -0.06, 0.2), V(s * 0.042, -0.09, 0.02)], [0.03, 0.022], seg=7) for s in (-1, 1)])
        f.look(lambda q: q.tube([V(0.05, 0.13, 0.03), V(0.15, 0.1, 0.03), V(0.16, -0.02, 0.03), V(0.1, -0.09, 0.03)], [0.024, 0.024, 0.022, 0.012], seg=7))
        h, up = V(0, -0.05, 0.31), 0.0
        w.blob(V(0, -0.065, 0.19), (0.04, 0.034, 0.07), seg=8, rings=6)
        for s in (-1, 1):
            w.blob(V(s * 0.042, -0.1, 0.018), (0.024, 0.03, 0.017), seg=7, rings=4)
        top, n = V(0, 0.13, 0.17), V(0, 0.75, 0.66)
    else:
        f.px.box(V(-0.19, -0.17, 0), V(0.19, 0.17, 0.17), 0)
        f.look(lambda q: blend(q, [(V(-0.05, 0.03, 0.08), (0.12, 0.12, 0.08)), (V(0.06, 0.02, 0.085), (0.11, 0.12, 0.085)), (V(0.09, -0.07, 0.09), (0.066, 0.06, 0.055))], 0.035))
        f.look(lambda q: q.tube([V(-0.13, 0.08, 0.04), V(-0.18, -0.03, 0.035), V(-0.1, -0.13, 0.035), V(0.02, -0.14, 0.035)], [0.028, 0.027, 0.026, 0.014], seg=7))
        h, up = V(0.09, -0.07, 0.09), 1.0
        w.blob(h + V(0, -0.052, -0.012), (0.028, 0.018, 0.02), seg=7, rings=5)
        top, n = V(-0.02, 0.03, 0.17), V(0, 0, 1)
    f.look(lambda q: [q.cyl(h + V(s * 0.04, 0.0, 0.062), 0.026, 0.05, axis=V(s * 0.25, 0, 1), r2=0.003, seg=6) for s in (-1, 1)])
    for s in (-1, 1):
        k.blob(h + V(s * 0.026, -0.056, 0.01), (0.009, 0.006, 0.012 if not up else 0.003), seg=6, rings=4)
    k.blob(h + V(0, -0.064, -0.008), (0.007, 0.005, 0.005), seg=6, rings=4)
    place(f.px, g)
    place(f, g)
    p = b.part(name, m, f, min_cx)
    b.deco(p, m2, place(w, g))
    b.deco(p, 'black', place(k, g))
    b.scr(p, g @ top, g.to_3x3() @ n, force, min_cx)
    return p


def folk(b, name, coat, legs, c, turn, h, hair, style, arms, extra=None, min_cx=0.0):
    """Somebody in the street or at home: person() with shoes and hair. style: 'short', 'long', 'tails' or 'bun'; extra(part, k) adds
    clothes and what they hold, like person()'s dress. It needs 'skin', 'black' and the hair's material."""
    V = lambda x, y, z: Vector((x, y, z))  # noqa: E731

    def dress(p, k):
        hr = Shape().blob(V(0, 0.018, 0.655) * k, (0.086 * k, 0.08 * k, 0.072 * k), seg=12, rings=7)
        if style == 'tails':
            for s in (-1, 1):
                hr.tube([V(s * 0.08, 0.03, 0.66) * k, V(s * 0.125, 0.04, 0.62) * k, V(s * 0.12, 0.05, 0.53) * k], [0.022 * k, 0.03 * k, 0.008 * k], seg=7)
        if style == 'long':
            hr.blob(V(0, 0.05, 0.57) * k, (0.08 * k, 0.05 * k, 0.12 * k), seg=10, rings=7)
        if style == 'bun':
            hr.blob(V(0, 0.05, 0.735) * k, (0.042 * k, 0.042 * k, 0.038 * k), seg=9, rings=6)
        b.deco(p, hair, hr)
        b.deco(p, 'black', Shape().blob(V(-0.056, -0.025, 0.022) * k, (0.05 * k, 0.08 * k, 0.03 * k), seg=8, rings=5).blob(V(0.056, -0.025, 0.022) * k, (0.05 * k, 0.08 * k, 0.03 * k), seg=8, rings=5))
        if extra:
            extra(p, k)
    return person(b, name, coat, c, h, dress, turn, legs, arms, min_cx, top=0.745)


def bicycle(b, name, c, d, m, min_cx=0.0, crate='wood'):
    """A bicycle standing at c and pointing along d, with a crate over the front wheel that takes its screw: a part of Build b, 1.2 long
    and 0.33 wide to the screws. It needs 'black', 'steel' and 'rubber'."""
    V = lambda x, y, z: Vector((x, y, z))  # noqa: E731
    d = Vector(d).normalized()
    c = Vector(c) + UP * 0.24
    o = V(-d.y, d.x, 0)
    if o.x < 0:
        o = -o
    fr = frame(c, d, UP.cross(d), UP)
    f = Fine()
    f.px.box(V(-0.6, -0.165, -0.236), V(0.62, 0.165, 0.5), 0, fr)

    def look(q):
        for a, e in ((V(-0.36, 0, 0), V(0.05, 0, -0.02)), (V(-0.36, 0, 0), V(-0.12, 0, 0.27)), (V(0.05, 0, -0.02), V(-0.14, 0, 0.36)), (V(0.05, 0, -0.02), V(0.27, 0, 0.26)), (V(-0.12, 0, 0.27), V(0.26, 0, 0.32)), (V(0.38, 0, 0), V(0.24, 0, 0.42))):
            bar(q, c + d * a.x + UP * a.z, c + d * e.x + UP * e.z, 0.03, side=o)
    f.look(look)
    p = b.part(name, m, f, min_cx)
    ty, sp, st = Shape(), Shape(), Shape()
    for x in (-0.36, 0.38):
        torus(ty, c + d * x, 0.21, 0.02, axis=o, seg=26, ring=6)
        spokes(sp, c + d * x, o, 0.2, 10, 0.007, 0.007)
    torus(sp, c + d * 0.05 - UP * 0.02, 0.05, 0.01, axis=o, seg=14, ring=5)
    st.blob(c - d * 0.15 + UP * 0.39, (0.06, 0.09, 0.03), seg=10, rings=6)
    st.tube([c + d * 0.19 + UP * 0.42 - o * 0.17, c + d * 0.24 + UP * 0.43, c + d * 0.19 + UP * 0.42 + o * 0.17], [0.014, 0.012, 0.014], seg=6)
    b.deco(p, 'black', ty)
    b.deco(p, 'steel', sp)
    b.deco(p, 'rubber', st)
    b.deco(p, crate, Shape().box(V(0.3, -0.16, 0.22), V(0.58, 0.16, 0.42), 0.012, fr))
    b.scr(p, fr @ V(0.44, 0, 0.42), UP, True, min_cx)
    return p


# ----- things that stand around, and bodywork (camper.py, kitchen.py) -----
def thing(b, name, m, c, half, h, look, host=None, turn=0.0, mc=0.0, at=None, n=UP, gap=0.006, more=()):
    """Something that stands at c, turned by turn degrees: a part of Build b with one screw, and a hidden one under it in host.
    look(shape) draws it around the origin, looking to -y. To the screws it is a box, half = (hx, hy) wide and h high: at least 0.165 each
    way if it hides one. The screw sits at at (default: the middle of the top; False: only what you put on it hides screws) and points along n; more holds others: (at, n, minCx).
    Returns the part and deco(material, look, paint=False, min_cx=0) for the rest of it, drawn around the origin as well."""
    hx, hy = (max(x, 0.165) for x in half) if host is not None else half
    g = at_(c, turn)
    r = g.to_3x3()

    def put(q, fn):
        fn(q)
        place(q, g)
    f = Fine()
    f.px.box(Vector((-hx, -hy, 0)), Vector((hx, hy, h)), 0, g)
    f.look(lambda q: put(q, look))
    p = b.part(name, m, f, mc)
    if at is not False:
        b.scr(p, g @ Vector(at or (0, 0, h)), r @ Vector(n), True, mc)
    for a, k, x in more:
        b.scr(p, g @ Vector(a), r @ Vector(k), False, max(mc, x))
    if host is not None:
        b.anchor(host, Vector(c) - UP * gap, UP, mc)

    def deco(m2, fn, paint=False, min_cx=0.0):
        q = Shape()
        put(q, fn)
        o = b.deco(p, m2, q, min_cx)
        return decal(o) if paint else o
    return p, deco


def into(sh, fn, m):
    """Draws with fn(shape) into sh, and moves only that by the matrix m."""
    t = Shape()
    fn(t)
    place(t, m)
    me = bpy.data.meshes.new('tmp')
    t.bm.to_mesh(me)
    t.bm.free()
    sh.bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    return sh


def den(b, host, name, m, c, hx, z, look, turn=0.0, h=0.56, gap=0.007):
    """Somebody in a burrow or a cave (hollow()), a thing() drawn around c and looking out of it along -y. The screw is in front, z high (0.17
    or more, or the floor is in its way): draw something round there. The hidden one is at the back, out of its way, on host's floor.
    c lies 0.24 in from the face, and the hole must be 0.7 deep. Returns the part, its frame for human() and the like, and deco()."""
    V = lambda x, y, w: Vector((x, y, w))  # noqa: E731
    g = at_(c, turn)
    back = Matrix.Translation(V(0, -0.12, 0))
    p, d = thing(b, name, m, g @ V(0, 0.12, 0), (hx, 0.302), h, lambda q: into(q, look, back), None, turn, 0.0, (0, -0.305, z), V(0, -1, 0), gap)
    b.anchor(host, g @ V(0, 0.24, 0) - UP * gap, UP)
    return p, g, lambda m2, fn, paint=False: d(m2, lambda q: into(q, fn, back), paint)


def strip(sh, F, us, lo, hi, nz, th, d=0.0):
    """A curved panel on a surface F(u, z, d) -> (point, normal), between the heights lo(u) and hi(u): us are its places along u, nz the cuts
    in height, th its thickness inwards, d how far it stands off the surface. lo can follow a wheel arch."""
    rows = [[(u, lo(u) + (hi(u) - lo(u)) * j / nz) for j in range(nz + 1)] for u in us]
    slab_into(sh.bm, [[F(u, z, d)[0] for u, z in r] for r in rows], [[F(u, z, d - th)[0] for u, z in r] for r in rows])
    return sh


def ringed(sh, F, rect, hole, th, n=48, m=3, power=4.5, d=0.0):
    """A curved panel with a round-cornered opening, on the same kind of surface. rect = (u0, u1, z0, z1); hole = (u, z, half width, half
    height); power 2 makes the opening an ellipse, more a rounder and rounder rectangle."""
    u0, u1, z0, z1 = rect
    hu, hz, a, b = hole
    pw = lambda x: math.copysign(abs(x) ** (2 / power), x)  # noqa: E731
    rings = []
    for r in range(m + 1):
        row = []
        for k in range(n):
            t = 2 * math.pi * k / n
            c, s = math.cos(t), math.sin(t)
            q = max(abs(c), abs(s))
            ou, oz = u0 + (u1 - u0) * (c / q + 1) / 2, z0 + (z1 - z0) * (s / q + 1) / 2
            iu, iz = hu + a * pw(c), hz + b * pw(s)
            row.append((iu + (ou - iu) * r / m, iz + (oz - iz) * r / m))
        rings.append(row)
    O = [[sh.bm.verts.new(F(u, z, d)[0]) for u, z in r] for r in rings]
    I = [[sh.bm.verts.new(F(u, z, d - th)[0]) for u, z in r] for r in rings]
    fs = []
    for r in range(m):
        for k in range(n):
            j = (k + 1) % n
            for q in ((O[r][k], O[r + 1][k], O[r + 1][j], O[r][j]), (I[r][k], I[r][j], I[r + 1][j], I[r + 1][k])):
                fs.append(sh.bm.faces.new(q))
                fs[-1].smooth = True
    for k in range(n):
        j = (k + 1) % n
        fs.append(sh.bm.faces.new((O[0][k], O[0][j], I[0][j], I[0][k])))
        fs.append(sh.bm.faces.new((O[m][k], I[m][k], I[m][j], O[m][j])))
    bmesh.ops.recalc_face_normals(sh.bm, faces=fs)
    return sh


def soil_face(b, host, o, ex, ln, n, z0, z1, rng, skip=None, mats=('soil_b', 'soil_c'), stones=('rock', 'rock_b')):
    """The cut face of a block of soil: two wavy layers and stones. skip(u, z) keeps the stones out of a burrow; with one, the layers go."""
    o, ex = Vector(o), Vector(ex)
    if skip is None:
        for m, a, c, w in ((mats[0], 0.2, 0.34, 0.035), (mats[1], 0.5, 0.56, 0.025)):
            decal(b.deco(host, m, strata(Shape(), o, ex, ln, Vector(n), z0 + a, z0 + c, w)))
    q = [Shape() for _ in stones]
    for i in range(round(ln * 3)):
        u, z, r = rng.uniform(0.12, ln - 0.12), rng.uniform(z0 + 0.08, z1 - 0.12), rng.uniform(0.03, 0.085)
        if skip and skip(u, z):
            continue
        d = (0.3, 1.0) if abs(ex.y) > 0.5 else (1.0, 0.3)
        q[i % len(q)].blob(o + ex * u + UP * z, (r * d[0], r * d[1], r * 0.7), seg=7, rings=5)
    for m, s in zip(stones, q):
        if s.bm.faces:
            b.deco(host, m, s)
        else:
            s.bm.free()


def fir_tree(b, c, h, host, mc=0.0, seed=0.0, r=0.21, tiers=6, m=('fir', 'fir_b'), points=22, gap=0.006):
    """A fir: ragged tiers of branches round a trunk, one part with its screw at the tip. It needs the material 'bark'."""
    c = Vector(c)
    r *= h
    f = Fine()
    f.px.cyl(c + UP * (h * 0.09), max(0.18, h * 0.05), h * 0.18, seg=8)
    f.px.cyl(c + UP * (h * 0.59), r * 0.95, h * 0.82, r2=0.03, seg=10)

    def tier(q, k, lift, trim):
        t = k / (tiers - 1)
        z0 = h * (0.15 + 0.63 * t)
        rr = r * (1 - 0.74 * t)
        hh = h * (0.29 - 0.075 * t)
        rot = seed + k * 1.3
        lo = []
        for i in range(points):
            a = 2 * math.pi * i / points + rot
            w = (1.0 if i % 2 else 0.74) * (1 + 0.1 * math.sin(i * 2.7 + k))
            lo.append(q.bm.verts.new(c + Vector((math.cos(a) * rr * w * trim, math.sin(a) * rr * w * trim, z0 - (0.03 * h * (1 - 0.6 * t) if i % 2 else 0) + lift + (1 - trim) * hh * 0.8))))
        top = q.bm.verts.new(c + UP * (z0 + hh + lift))
        bot = q.bm.verts.new(c + UP * (z0 + h * 0.05 + lift))
        for i in range(points):
            j = (i + 1) % points
            q.bm.faces.new((lo[i], lo[j], top))
            q.bm.faces.new((lo[j], lo[i], bot))
    f.look(lambda q: [tier(q, k, 0, 1) for k in range(tiers)])
    p = b.part('fir', m[0], f, mc)
    b.deco(p, 'bark', Shape().cyl(c + UP * h * 0.1, h * 0.032, h * 0.22, r2=h * 0.024, seg=9))
    if len(m) > 1:
        s = Shape()
        for k in range(tiers):
            tier(s, k, 0.01, 0.6)
        decal(b.deco(p, m[1], s))
    b.scr(p, c + UP * (h + 0.005), UP, True, mc)
    b.anchor(host, c - UP * gap, UP, mc)
    return p


# ----- limbs, coats and small machinery (robot.py, giraffe.py) -----
def span(a, b, n):
    """n + 1 numbers from a to b."""
    return [a + (b - a) * i / n for i in range(n + 1)]


def loft(sh, rings, smooth=True, ends=False):
    """A closed body through rings of points; ends shades its flat ends smooth as well."""
    vs = [[sh.bm.verts.new(p) for p in r] for r in rings]
    n = len(vs[0])
    for a, b in zip(vs, vs[1:]):
        for i in range(n):
            sh.bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])).smooth = smooth
    sh.bm.faces.new(list(reversed(vs[0]))).smooth = ends
    sh.bm.faces.new(vs[-1]).smooth = ends
    return sh


def flowing(points, radii, n=4):
    """A line through points with n steps between each two, bending softly (Catmull-Rom), with its radii: for Shape.tube(*flowing(...)).
    Cables, tails, eels: with only the points themselves a tube has a kink at each of them."""
    p = [Vector(q) for q in points]
    r = list(radii) if isinstance(radii, (list, tuple)) else [radii] * len(p)
    pts, rs = [], []
    for i in range(len(p) - 1):
        a, b, c, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]
        for k in range(n):
            t = k / n
            pts.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
            rs.append(r[i] + (r[i + 1] - r[i]) * t)
    return pts + [p[-1]], rs + [r[-1]]


def looped(sh, loops, smooth=False):
    """A closed ring through loops of points: the last joins the first. Frames, collars, scarves."""
    vs = [[sh.bm.verts.new(p) for p in r] for r in loops]
    n = len(vs[0])
    for a, b in zip(vs, vs[1:] + vs[:1]):
        for i in range(n):
            sh.bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])).smooth = smooth
    return sh


def sweep(f, loop, a0, a1, at, st=0.12, warp=None, px=None, px_st=0.14):
    """A piece of something round, between two angles: loop [(r, z), ...] is its cross-section, a closed outline, at(a, r, z) -> point.
    st is the cut in units along the rim; warp(p, a, r, z) -> p roughens the look only. px: a simpler outline for the collision shape of
    the Fine f (default: the same one). Buns, patties, domes."""
    def add(bm, lp, n, w):
        rows = []
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n
            rows.append([bm.verts.new(w(at(a, r, z), a, r, z) if w else at(a, r, z)) for r, z in lp])
        m = len(lp)
        fs = []
        for p, q in zip(rows, rows[1:]):
            for j in range(m):
                fs.append(bm.faces.new((p[j], q[j], q[(j + 1) % m], p[(j + 1) % m])))
                fs[-1].smooth = True
        fs += [bm.faces.new(list(reversed(rows[0]))), bm.faces.new(rows[-1])]
        bmesh.ops.recalc_face_normals(bm, faces=fs)
    big = max(r for r, _ in loop)
    add(f.bm, loop, max(2, math.ceil((a1 - a0) * big / st)), warp)
    if getattr(f, 'px', None) is not None:
        add(f.px.bm, px or loop, max(2, math.ceil((a1 - a0) / px_st)), None)
    return f


# near-equal shades, for fewer_shades()
FAMILIES = (('black', 'dark', 'rubber', 'belt'), ('metal', 'steel'), ('paint', 'helmet'), ('wood', 'leather'), ('red', 'c_red'), ('rock', 'rock_b'), ('concrete', 'concrete_b'))


def fewer_shades(families=FAMILIES):
    """Give the small things on one part one shade out of each family of near-equal ones, so that join() makes one mesh of them:
    the host's own where it has one, else the first of the family that is there."""
    for host in [o for o in bpy.context.scene.objects if o.parent is None and o.type == 'MESH']:
        own = host.data.materials[0].name
        things = [o for o in host.children if o.type == 'MESH' and not o.name.endswith('_proxy') and len(o.data.materials) == 1]
        for family in families:
            mine = [o for o in things if o.data.materials[0].name in family]
            names = {o.data.materials[0].name for o in mine} | ({own} & set(family))
            if len(names) > 1:
                to = bpy.data.materials[own if own in family else next(f for f in family if f in names)]
                for o in mine:
                    if o.data.users > 1:
                        o.data = o.data.copy()
                    o.data.materials[0] = to


def gear(sh, c, axis, r, n, h, tooth=0.05):
    """A cog wheel round c."""
    fr = Matrix.Translation(Vector(c)) @ frame_at(Vector(c), Vector(axis)).to_3x3().to_4x4()
    pts = []
    for k in range(n):
        for u, rr in ((0.0, r), (0.22, r + tooth), (0.5, r + tooth), (0.72, r)):
            a = 2 * math.pi * (k + u) / n
            pts.append(fr @ Vector((rr * math.cos(a), rr * math.sin(a), -h / 2)))
    Shape.prism(sh, pts, fr.to_3x3() @ UP * h, 0)
    return sh


def heart(sh, fr, s, d=0.03, n=24):
    """A heart 2 s wide and d thick, upright in the frame fr (facing())."""
    pts = [(16 * math.sin(t) ** 3, 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t) + 2.5) for t in (2 * math.pi * i / n for i in range(n))]
    return Shape.prism(sh, [fr @ Vector((x * s / 16, y * s / 16, 0)) for x, y in pts], fr.to_3x3() @ UP * d)


class Limb:
    """The surface round a bent line: a neck, a leg, an arm. rows: (point, half width across, half depth) from one end to the other;
    side is the direction of angle 0 and is kept square to the line. limb(u, t, d) -> (point, normal), u along it in units, t in degrees."""

    def __init__(self, rows, side):
        self.side = Vector(side).normalized()
        ps = [Vector(r[0]) for r in rows]
        us = [0.0]
        for a, b in zip(ps, ps[1:]):
            us.append(us[-1] + (b - a).length)
        self.length = us[-1]
        self.c = Curve([(u, *p, *r[1:]) for u, p, r in zip(us, ps, rows)])

    def frame(self, u):
        """Centre, direction, side and third axis (the depth) at u."""
        a, b = self.c(u - 0.02), self.c(u + 0.02)
        d = Vector([q - p for p, q in zip(a[:3], b[:3])]).normalized()
        s = (self.side - d * self.side.dot(d)).normalized()
        return Vector(self.c(u)[:3]), d, s, d.cross(s)

    def point(self, u, t, d=0.0):
        c, _, s, w = self.frame(u)
        a, b = self.c(u)[3:5]
        t = math.radians(t)
        return c + s * (a + d) * math.cos(t) + w * (b + d) * math.sin(t)

    def __call__(self, u, t, d=0.0):
        a = self.point(u + 0.01, t, d) - self.point(u - 0.01, t, d)
        b = self.point(u, t + 1, d) - self.point(u, t - 1, d)
        n = a.cross(b).normalized()
        p = self.point(u, t, d)
        return p, n if n.dot(p - self.frame(u)[0]) > 0 else -n

    def shell(self, f, u, t, th, look=0.07, n=(6, 10), coarse=(2, 6)):
        """A panel of it for the Fine f, between u = (u0, u1) and t = (t0, t1): look thick to see, th thick for the screws."""
        def add(q, k, w):
            us, ts = span(*u, k[0]), span(*t, k[1])
            slab_into(q.bm, [[self.point(a, b) for b in ts] for a in us], [[self.point(a, b, -w) for b in ts] for a in us])
        add(f, n, look)
        add(f.px, coarse, th)
        return f


def cells(seeds, rect, scale=(1.0, 1.0), gap=0.05, cut=0.22):
    """The spots of a giraffe: what is nearest to each of the seeds [(a, b), ...] on the rectangle (a0, a1, b0, b1), as polygons with gap
    between them and their corners cut off. scale turns a and b into units, so that the gaps are as wide everywhere."""
    sa, sb = scale
    P = [Vector((a * sa, b * sb)) for a, b in seeds]
    a0, a1, b0, b1 = rect[0] * sa, rect[1] * sa, rect[2] * sb, rect[3] * sb
    out = []

    def clip(poly, o, n):
        res = []
        for p, q in zip(poly, poly[1:] + poly[:1]):
            da, db = (p - o).dot(n), (q - o).dot(n)
            if da >= 0:
                res.append(p)
            if (da >= 0) != (db >= 0):
                res.append(p + (q - p) * (da / (da - db)))
        return res
    for i, p in enumerate(P):
        poly = [Vector(v) for v in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]
        for j, q in enumerate(P):
            if i != j and (p - q).length < 3:
                n = (p - q).normalized()
                poly = clip(poly, (p + q) / 2 + n * gap / 2, n)
                if not poly:
                    break
        if len(poly) < 3:
            continue
        area = abs(sum(u.x * v.y - v.x * u.y for u, v in zip(poly, poly[1:] + poly[:1]))) / 2
        if area < 0.012:
            continue
        r = []
        for u, v, w in zip(poly[-1:] + poly[:-1], poly, poly[1:] + poly[:1]):
            r += [v + (u - v) * cut, v + (w - v) * cut]
        out.append([Vector((v.x / sa, v.y / sb)) for v in r])
    return out


def spots(sh, surf, polys, lift=0.016, step=0.12, rings=(0.9, 0.5)):
    """Polygons (cells()) as low, soft-edged plates on surf(a, b) -> (point, normal): decoration that follows a curved body."""
    for poly in polys:
        pts = []
        for p, q in zip(poly, poly[1:] + poly[:1]):
            k = max(1, math.ceil((surf(*q)[0] - surf(*p)[0]).length / step))
            pts += [p + (q - p) * i / k for i in range(k)]
        m = sum(pts, Vector((0, 0))) / len(pts)
        rows = []
        for k, h in ((1.0, -0.004),) + tuple((r, lift) for r in rings):
            row = []
            for p in pts:
                o, n = surf(*(m + (p - m) * k))
                row.append(sh.bm.verts.new(o + n * h))
            rows.append(row)
        o, n0 = surf(*m)
        mid = sh.bm.verts.new(o + n0 * lift)
        fs = []
        j = len(pts)
        for a, b in zip(rows, rows[1:]):
            fs += [sh.bm.faces.new((a[i], a[(i + 1) % j], b[(i + 1) % j], b[i])) for i in range(j)]
        fs += [sh.bm.faces.new((rows[-1][i], rows[-1][(i + 1) % j], mid)) for i in range(j)]
        fs[-1].normal_update()
        for f in fs:
            f.smooth = True
            if fs[-1].normal.dot(n0) < 0 and f is not fs[-1]:
                f.normal_flip()
        if fs[-1].normal.dot(n0) < 0:
            fs[-1].normal_flip()
    return sh


# ----- a slice of the world that comes apart as well (pitstop.py, funfair.py) -----
class Site:
    """The ground a model stands on, in slabs that are parts themselves: foundation, soil, ground. It remembers which slab lies where,
    so that whatever is put down gets its hidden screw in the right one. z: the height of the ground; gap: what stands on something
    stands this far above it."""

    def __init__(self, b, z, gap=0.007, seam=0.006):
        self.b, self.z, self.gap, self.seam, self.layers = b, z, gap, seam, {}

    def slabs(self, layer, rows, z0, z1, m, bev=0.02, step=0.45):
        """rows: [(y0, y1, (x0, x1, ...)), ...], each cut at its own places along x. m: a material, or m(x0, x1, y0, y1).
        Returns [(part, x0, x1, y0, y1), ...], their sizes without the seams."""
        out, g = [], self.seam
        d = self.layers.setdefault(layer, {})
        lo, hi = min(r[0] for r in rows), max(r[1] for r in rows)
        for y0, y1, xs in rows:
            for k in range(len(xs) - 1):
                r = (xs[k] + (g if k else 0), xs[k + 1] - (g if k < len(xs) - 2 else 0), y0 + (g if y0 > lo else 0), y1 - (g if y1 < hi else 0))
                p = self.b.part(layer, m if isinstance(m, str) else m(*r), bx(*r, z0, z1, step=step), bev=bev)
                d[xs[k], xs[k + 1], y0, y1] = p
                out.append((p, *r))
        return out

    def at(self, x, y, layer='ground'):
        for (x0, x1, y0, y1), o in self.layers[layer].items():
            if x0 <= x <= x1 and y0 <= y <= y1:
                return o
        raise ValueError(f'no {layer} at {x}, {y}')

    def stand(self, name, m, x, y, half, h, look, host=None, z=None, turn=0.0, mc=0.0, at=None, n=UP, more=()):
        """thing() on the ground, or on host at height z."""
        z = self.z if z is None else z
        return thing(self.b, name, m, Vector((x, y, z + self.gap)), half, h, look, host or self.at(x, y), turn, mc, at, n, self.gap, more)

    def folk(self, name, coat, legs, x, y, turn, h, hair, style, arms, extra=None, host=None, z=None, mc=0.0):
        z = self.z if z is None else z
        self.b.anchor(host or self.at(x, y), Vector((x, y, z)), UP, mc)
        return folk(self.b, name, coat, legs, Vector((x, y, z + self.gap)), turn, h, hair, style, arms, extra, mc)


def glazed(b, name, m, x0, x1, y0, y1, z0, z1, n, sill, head, mc=0.0, skip=(), glass='glass', mullion=0.028):
    """A wall of n panes between mullions, along x or y (whichever is longer): to the screws a plain wall. skip: panes left open."""
    along = 1 if y1 - y0 > x1 - x0 else 0
    f = Fine()
    f.px.box((x0, y0, z0), (x1, y1, z1), 0)
    a0, a1 = (y0, y1) if along else (x0, x1)
    cut = lambda q, u0, u1, w0, w1, za, zb: q.box((w0, u0, za), (w1, u1, zb), 0) if along else q.box((u0, w0, za), (u1, w1, zb), 0)  # noqa: E731
    w0, w1 = (x0, x1) if along else (y0, y1)

    def look(q):
        for za, zb in ((z0, z0 + sill), (z1 - head, z1)):
            cut(q, a0, a1, w0, w1, za, zb)
        for k in range(n + 1):
            u = a0 + (a1 - a0) * k / n
            cut(q, max(a0, u - mullion), min(a1, u + mullion), w0, w1, z0, z1)
    f.look(look)
    p = b.part(name, m, f, mc, bev=0.008, seg=1)
    g, wm = Shape(), (w0 + w1) / 2
    for k in range(n):
        if k not in skip:
            cut(g, a0 + (a1 - a0) * k / n + 0.02, a0 + (a1 - a0) * (k + 1) / n - 0.02, wm - 0.01, wm + 0.01, z0 + sill - 0.01, z1 - head + 0.01)
    b.deco(p, glass, g)
    return p


def tyre(q, hub, c, r, w, axis=(0, 1, 0), seg=20, rim=0.58):
    """A wheel: its tyre in the Shape q and its rim in hub."""
    turned(q, [(r * rim, -w / 2), (r * 0.92, -w / 2), (r, -w * 0.32), (r, w * 0.32), (r * 0.92, w / 2), (r * rim, w / 2)], c, axis=axis, seg=seg)
    hub.cyl(c, r * (rim - 0.06), w + 0.012, axis=axis, seg=max(10, seg * 2 // 3))


def duck(d, k=1.0, at=(0, 0, 0), m='duck', turn=0.0):
    """A bath duck looking to -y, drawn with a deco() of thing(). It needs 'beak' and 'black'."""
    V = lambda x, y, z: Vector((x, y, z))  # noqa: E731
    fr = at_(at, turn, k)
    d(m, lambda q: into(q, lambda s: blend(s, [(V(0, 0.03, 0.12), (0.14, 0.17, 0.11)), (V(0, -0.07, 0.3), (0.095, 0.1, 0.095)), (V(0, 0.19, 0.2), (0.06, 0.06, 0.05))], 0.035 / min(k, 1) ** 0.6), fr))
    d('beak', lambda q: into(q, lambda s: s.blob(V(0, -0.18, 0.285), (0.05, 0.06, 0.022), seg=10, rings=6), fr))
    d('black', lambda q: into(q, lambda s: [s.blob(V(e * 0.05, -0.145, 0.335), (0.016,) * 3, seg=6, rings=4) for e in (-1, 1)], fr))


def snail(d, k=1.0, at=(0, 0, 0), turn=0.0, line='car_b'):
    """A snail looking to -y, about 0.5 long and 0.36 high for k = 1. It needs 'snail', 'shell', 'black' and line for the spiral."""
    V = lambda x, y, z: Vector((x, y, z))  # noqa: E731
    fr = at_(at, turn, k)
    I = lambda fn: (lambda q: into(q, fn, fr))  # noqa: E731
    d('snail', I(lambda s: blend(s, [(V(0, 0.12, 0.04), (0.07, 0.17, 0.045)), (V(0, -0.1, 0.05), (0.07, 0.13, 0.05)), (V(0, -0.19, 0.13), (0.055, 0.055, 0.095))], 0.03)))
    d('snail', I(lambda s: [s.tube([V(e * 0.025, -0.2, 0.2), V(e * 0.055, -0.24, 0.33)], [0.012, 0.009], seg=6) for e in (-1, 1)]))
    d('black', I(lambda s: [s.blob(V(e * 0.055, -0.242, 0.335), (0.018,) * 3, seg=7, rings=5) for e in (-1, 1)]))
    d('shell', I(lambda s: s.blob(V(0, 0.06, 0.2), (0.1, 0.155, 0.155), seg=20, rings=12)))
    d(line, I(lambda s: [s.tube([V(e * (0.098 - 0.004 * abs(8 - j)), 0.06 + (0.018 + 0.0062 * j) * math.cos(j * 0.62), 0.2 + (0.018 + 0.0062 * j) * math.sin(j * 0.62)) for j in range(18)], [0.0095] * 18, seg=5) for e in (-1, 1)]))


# ----- surface detail: hatches, vents, windows, lights -----
class Details:
    """Small decoration on parts' surfaces, the detail that gives a model its scale: access hatches, vents, rows
    of windows, lights. Everything of one material on one part (and one minCx) is batched into one mesh, so
    hundreds of details cost a draw call per material, not one each. Call flush() once at the end.

    A surface is a function surf(a, b) -> (point, outward normal) over a parameter rectangle, so details follow
    any curved body: a hull at (y, angle), a wing at (span, chord). Sizes are in game units; the local scale of
    a and b is measured on the surface. Decoration blocks no screw rays, but a detail under a screw head looks
    wrong: pass the screws' positions as avoid (screw_points())."""

    def __init__(self, seed=1):
        import random
        self.rng = random.Random(seed)
        self.bms = {}

    def _bm(self, host, mat, min_cx):
        if isinstance(mat, str):
            mat = bpy.data.materials[mat]
        key = (host.name, mat.name, round(min_cx, 2))
        if key not in self.bms:
            self.bms[key] = (host, mat, min_cx, bmesh.new())
        return self.bms[key][3]

    @staticmethod
    def scale(surf, a, b, d=1e-3):
        """Units per step of a and of b at (a, b)."""
        pa = (surf(a + d, b)[0] - surf(a - d, b)[0]).length / (2 * d)
        pb = (surf(a, b + d)[0] - surf(a, b - d)[0]).length / (2 * d)
        return pa, pb

    def patch(self, host, mat, surf, a0, a1, b0, b1, lift=0.0, thick=0.012, na=None, nb=None, min_cx=0.0):
        """A thin plate lying on the surface between a0..a1 and b0..b1, from lift - 0.004 to lift + thick."""
        sa, sb = self.scale(surf, (a0 + a1) / 2, (b0 + b1) / 2)
        na = na or max(1, min(8, math.ceil(abs(a1 - a0) * sa / 0.3)))
        nb = nb or max(1, min(8, math.ceil(abs(b1 - b0) * sb / 0.3)))
        A = [a0 + (a1 - a0) * k / na for k in range(na + 1)]
        B = [b0 + (b1 - b0) * k / nb for k in range(nb + 1)]
        P = [[surf(a, b) for b in B] for a in A]
        outer = [[p + n * (lift + thick) for p, n in row] for row in P]
        inner = [[p + n * (lift - 0.004) for p, n in row] for row in P]
        slab_into(self._bm(host, mat, min_cx), outer, inner, smooth=False)

    def vent(self, host, frame_mat, slat_mat, surf, a, b, la, lb, slats=4, min_cx=0.0):
        """A grille: a dark frame la x lb (units) centred on (a, b), slats across it along b."""
        sa, sb = self.scale(surf, a, b)
        da, db = la / 2 / sa, lb / 2 / sb
        self.patch(host, frame_mat, surf, a - da, a + da, b - db, b + db, thick=0.01, min_cx=min_cx)
        gap = 2 * da / (slats + 1)
        for k in range(slats):
            ak = a - da + gap * (k + 1)
            self.patch(host, slat_mat, surf, ak - gap * 0.22, ak + gap * 0.22, b - db * 0.86, b + db * 0.86,
                       lift=0.006, thick=0.014, na=1, nb=1, min_cx=min_cx)

    def window_row(self, host, lit_mat, dark_mat, surf, a0, a1, b, size=(0.07, 0.05), step=0.13, dark=0.3,
                   avoid=(), clear=0.24, min_cx=0.0):
        """A row of small windows along a at b: most lit, some dark (a real ship is never lit everywhere)."""
        sa, sb = self.scale(surf, (a0 + a1) / 2, b)
        da, db = size[0] / 2 / sa, size[1] / 2 / sb
        a = a0
        while a <= a1:
            p = surf(a, b)[0]
            if all((p - q).length > clear for q in avoid):
                m = dark_mat if self.rng.random() < dark else lit_mat
                self.patch(host, m, surf, a - da, a + da, b - db, b + db, thick=0.008, na=1, nb=1, min_cx=min_cx)
            a += step / sa

    def scatter(self, host, surf, a0, a1, b0, b1, count, mats, sizes=((0.2, 0.6), (0.2, 0.4)), avoid=(),
                clear=0.22, keep=lambda a, b: True, vents=0.25, vent_mats=None, tries=40, clusters=1, spread=0.45,
                module=0.1, min_cx=0.0):
        """Up to count access hatches (or vents, a share of them) on the rectangle, apart from each other, clear of
        the avoid points by clear, and where keep(a, b) holds. They gather around a few random spots (clusters,
        spread in units), leaving the rest of the surface calm: detail spread evenly reads as camouflage. Sizes
        are rounded to module, as real hatches come in standard sizes. clusters=0 spreads them evenly."""
        rng, placed = self.rng, []
        centres = [(rng.uniform(a0, a1), rng.uniform(b0, b1)) for _ in range(clusters)]
        q = (lambda x: max(module, round(x / module) * module)) if module else (lambda x: x)
        for _ in range(count):
            for _ in range(tries):
                la, lb = q(rng.uniform(*sizes[0])), q(rng.uniform(*sizes[1]))
                if centres:
                    ca, cb = rng.choice(centres)
                    sa, sb = self.scale(surf, ca, cb)
                    a = min(a1, max(a0, rng.gauss(ca, spread / sa)))
                    b = min(b1, max(b0, rng.gauss(cb, spread / sb)))
                else:
                    a, b = rng.uniform(a0, a1), rng.uniform(b0, b1)
                sa, sb = self.scale(surf, a, b)
                da, db = la / 2 / sa, lb / 2 / sb
                if a - da < a0 or a + da > a1 or b - db < b0 or b + db > b1 or not keep(a, b):
                    continue
                if any(abs(a - pa) < da + qa + 0.06 / sa and abs(b - pb) < db + qb + 0.06 / sb for pa, pb, qa, qb in placed):
                    continue
                corners = [surf(a + x * da, b + y * db)[0] for x in (-1, 0, 1) for y in (-1, 0, 1)]
                if any(min((c - q).length for c in corners) < clear for q in avoid):
                    continue
                placed.append((a, b, da, db))
                if vent_mats and rng.random() < vents:
                    self.vent(host, vent_mats[0], vent_mats[1], surf, a, b, la, lb, slats=max(3, int(la / 0.09)), min_cx=min_cx)
                else:
                    self.patch(host, rng.choice(mats), surf, a - da, a + da, b - db, b + db, min_cx=min_cx)
                break
        return placed

    def flush(self):
        out = []
        for (hn, mn, mc), (host, mat, min_cx, bm) in self.bms.items():
            o = mesh_obj(f'{hn}-{mn}-detail', bm, mat, smooth=False)
            out.append(decor(o, host, min_cx))
        self.bms = {}
        return out


def screw_points():
    """Where every screw slot is, in world space (to keep details clear of them)."""
    bpy.context.view_layer.update()
    return [o.matrix_world.translation.copy() for o in bpy.context.scene.objects if o.name.startswith('screw')]


def bevel(obj, width=0.03, segments=2, angle=35.0):
    """Round off obj's sharp edges (those bending more than angle degrees), so they catch the light like real,
    machined edges: the most visible difference between a model and a primitive. A modifier, applied at export
    (and by bake_shading). Keep width below a third of the thinnest wall; leave proxies alone."""
    b = obj.modifiers.new('bevel', 'BEVEL')
    b.width = width
    b.segments = segments
    b.limit_method = 'ANGLE'
    b.angle_limit = math.radians(angle)
    b.profile = 0.6
    b.harden_normals = True
    b.use_clamp_overlap = True
    return obj


# ----- baked shading -----
SHADE = 'shade'   # the colour attribute bake_shading() writes; export_glb() exports it as the mesh's vertex colours


def _glows(obj):
    m = obj.active_material
    if m is None or not m.use_nodes:
        return False
    b = m.node_tree.nodes.get('Principled BSDF')
    return b is not None and b.inputs['Emission Strength'].default_value > 0


def _clear(obj):
    """Whether obj is see-through (alpha in mat())."""
    m = obj.active_material
    b = m.node_tree.nodes.get('Principled BSDF') if m is not None and m.use_nodes else None
    return b is not None and b.inputs['Alpha'].default_value < 1


def _hemisphere(n):
    """n directions spread evenly over the half sphere around +Z, denser towards +Z (cosine weighted)."""
    golden = math.pi * (3 - math.sqrt(5))
    out = []
    for i in range(n):
        r = math.sqrt((i + 0.5) / n)
        a = golden * i
        out.append(Vector((r * math.cos(a), r * math.sin(a), math.sqrt(max(0.0, 1 - r * r)))))
    return out


def cull_hidden(lift=0.0015, step=0.05):
    """Deletes the faces nobody can ever see: those buried in the part itself or in another piece on it, like the back of a stone band and
    the foot of a hat. What sits on one part comes off with it, so they stay hidden. Call it after join() and before bake_shading().
    Only closed, opaque pieces hide something; collision shapes, and looks that are their own collision shape, stay whole. Returns how many went.
    Every closed piece is tested by itself: pieces that share a plane would spoil one count of the surfaces a ray crosses."""
    import numpy as np
    from mathutils.bvhtree import BVHTree
    gone, rays = 0, [Vector(v).normalized() for v in ((0.313, 0.227, 0.922), (-0.611, 0.437, -0.271), (0.241, -0.817, 0.163))]

    def islands(o):
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.transform(o.matrix_world)
        done = set()
        for f0 in bm.faces:
            if f0 in done:
                continue
            island, todo, closed = [], [f0], True
            done.add(f0)
            while todo:
                f = todo.pop()
                island.append(f)
                for e in f.edges:
                    closed = closed and len(e.link_faces) == 2
                    for g in e.link_faces:
                        if g not in done:
                            done.add(g)
                            todo.append(g)
            if closed:
                idx = {v: i for i, v in enumerate({v for f in island for v in f.verts})}
                pts = [v.co.copy() for v in idx]
                yield pts, [[idx[v] for v in f.verts] for f in island]
        bm.free()

    def inside(tree, p, ray):
        odd = False
        for _ in range(100):
            q = tree.ray_cast(p, ray)[0]
            if q is None:
                return odd
            odd, p = not odd, q + ray * 1e-5
        return False
    for host in [o for o in bpy.context.scene.objects if o.parent is None and o.type == 'MESH']:
        kids = [o for o in host.children if o.type == 'MESH']
        proxy = any(o.name.endswith('_proxy') for o in kids)
        group = [host] + [o for o in kids if not o.name.endswith('_proxy')]
        solid = [i for o in group if not _clear(o) and o.get('minCx', 0) <= host.get('minCx', 0) for i in islands(o)]
        if not solid:
            continue
        trees = [BVHTree.FromPolygons(v, p) for v, p in solid]
        lo, hi = np.array([[min(p[k] for p in v) for k in range(3)] for v, _ in solid]), np.array([[max(p[k] for p in v) for k in range(3)] for v, _ in solid])

        def buried(p):
            a = np.array(p)
            return any(all(inside(trees[i], p, ray) for ray in rays) for i in np.nonzero(((lo < a) & (hi > a)).all(1))[0])  # noqa: B023
        for o in group:
            if (o is host and not proxy) or o.data.users > 1:
                continue
            bm = bmesh.new()
            bm.from_mesh(o.data)
            m, r = o.matrix_world, o.matrix_world.to_3x3()
            out = []
            for f in bm.faces:
                c, n = m @ f.calc_center_median(), (r @ f.normal).normalized() * lift
                if not buried(c + n):
                    continue
                w = [m @ v.co for v in f.verts]     # all over the face, a point every step: a long beam can have its middle and its ends covered
                if all(buried(e.lerp(c, t) + n) for a, b in zip(w, w[1:] + w[:1]) for k in range(max(1, 2 * math.ceil((b - a).length / 2 / step)))
                       for e in (a.lerp(b, k / max(1, 2 * math.ceil((b - a).length / 2 / step))),) for t in (0.02, 0.35, 0.7)):
                    out.append(f)
            if out and len(out) < len(bm.faces):
                gone += len(out)
                bmesh.ops.delete(bm, geom=out, context='FACES')
                bm.to_mesh(o.data)
            bm.free()
    return gone


def bake_shading(ao_dist=0.32, ao_rays=20, ao=0.6, edge=0.16, grime=0.14, grime_scale=1.3, base=0.86, seed=0, grain=None, decal_ao=1.0):
    """Bake light and wear into every mesh's vertex colours, which the game multiplies with the material colour
    (so palettes keep working): darker where pieces meet and in grooves (ambient occlusion over a short distance,
    so a room inside a hull isn't darkened by the hull around it), lighter on outer edges (worn paint catching the
    light), and blotchy grime so no surface is one flat colour. Glowing materials stay as they are.
    grain: {material name: ((sx, sy, sz), amount)} adds streaks, noise stretched by that scale in the object's own axes
    (small along the wood, large across it), for wood and woven cloth.
    Run it last, just before export: it applies every modifier, so the vertex colours match what's exported.
    Paint a hair above a surface would cast a dark smudge on it: set obj['decal'] = 1 on it, and it casts nothing.
    Lettering among ribs and a dial in a deep rim turn grey all over, because all their corners lie in the shade: decal_ao below 1 spares decals.
    The finer a mesh, the finer the shading: a big flat face gets only its corners' values."""
    import os
    from mathutils.bvhtree import BVHTree
    from mathutils import noise
    if os.environ.get('UNSCREW_DRAFT'):  # a quick look while building: UNSCREW_DRAFT=1 python blender/unscrew/<name>.py
        ao_rays = 5
    dg = bpy.context.evaluated_depsgraph_get()
    meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH' and not o.name.endswith('_proxy')]
    # apply modifiers (subdivision, bevels), so what's baked is what's exported
    for o in meshes:
        if o.modifiers:
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
            mats = list(o.data.materials)
            o.modifiers.clear()
            o.data = me
            for i, m in enumerate(mats):
                if i < len(me.materials):
                    me.materials[i] = m
    bpy.context.view_layer.update()
    # ray trees in world space: one over the whole model, for the pieces that easy levels leave out (minCx), and one without
    # them for all the others, so a bench that isn't there leaves no shadow on the floor
    def optional(o):
        while o:
            if o.get('minCx'):
                return True
            o = o.parent
        return False
    opt = {o.name for o in meshes if optional(o)}
    decals = {o.name for o in meshes if o.pop('decal', None) or _clear(o)}

    def ray_tree(objs):
        verts, polys = [], []
        for o in objs:
            mw = o.matrix_world
            k = len(verts)
            verts.extend(mw @ v.co for v in o.data.vertices)
            polys.extend([k + i for i in p.vertices] for p in o.data.polygons)
        return BVHTree.FromPolygons(verts, polys, epsilon=0.0)
    solid = [o for o in meshes if o.name not in decals]
    trees = [ray_tree([o for o in solid if o.name not in opt]), ray_tree(solid)]
    dirs = _hemisphere(ao_rays)
    off = Vector((seed * 17.3, seed * 5.1, seed * 9.7))
    for o in meshes:
        me = o.data
        if SHADE in me.color_attributes:
            me.color_attributes.remove(me.color_attributes[SHADE])
        attr = me.color_attributes.new(SHADE, 'BYTE_COLOR', 'CORNER')
        if _glows(o):
            for c in attr.data:
                c.color = (1, 1, 1, 1)
            continue
        tree = trees[o.name in opt]
        mw, nm = o.matrix_world, o.matrix_world.to_3x3().inverted().transposed()
        # how convex each vertex is: the mean bend of its edges (positive outwards)
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.verts.ensure_lookup_table()
        convex = [0.0] * len(bm.verts)
        for v in bm.verts:
            angs = [e.calc_face_angle_signed(0.0) for e in v.link_edges if len(e.link_faces) == 2]
            if angs:
                convex[v.index] = max(angs)
        bm.free()
        cache = {}
        gr = (grain or {}).get(o.active_material.name if o.active_material else '')
        shift = Vector((sum(map(ord, o.name)) * 0.37 % 50, 0, 0))  # no two boards share a pattern
        cn = me.corner_normals
        for li, loop in enumerate(me.loops):
            n = (nm @ cn[li].vector).normalized()
            key = (loop.vertex_index, round(n.x, 2), round(n.y, 2), round(n.z, 2))
            if key not in cache:
                p = mw @ me.vertices[loop.vertex_index].co
                q = n.to_track_quat('Z', 'Y')
                occ = 0.0
                for d in dirs:
                    hit = tree.ray_cast(p + n * 0.004, q @ d, ao_dist)
                    if hit[0] is not None:
                        occ += (1 - hit[3] / ao_dist) ** 0.7
                occ *= (decal_ao if o.name in decals else 1.0) / len(dirs)
                wear = min(1.0, max(0.0, convex[loop.vertex_index]) / (math.pi / 2))
                g = noise.fractal(p * grime_scale + off, 0.6, 2.2, 3)
                dirt = 1 - grime * min(1.0, max(0.0, 0.5 + 0.7 * g))
                if gr:
                    v = me.vertices[loop.vertex_index].co
                    dirt *= 1 - gr[1] * min(1.0, max(0.0, 0.5 + 0.9 * noise.noise(Vector((v.x * gr[0][0], v.y * gr[0][1], v.z * gr[0][2])) + shift)))
                k = base * (1 - ao * occ) * dirt + edge * wear * (1 - occ)
                k = min(1.0, max(0.0, k))
                cache[key] = (k, k, k, 1.0)
            attr.data[li].color = cache[key]
        me.color_attributes.active_color = attr


def tint(obj, fn):
    """Colour on top of the baked shading: multiplies every corner's colour by fn(point, normal) -> (r, g, b), 0 to 1, in world space.
    For what no single material can do: a crust that browns towards the top, a leaf that is paler at its rib, dust on a wheel.
    Call it after bake_shading(). It works in every palette, because the game multiplies it with the material's colour."""
    attr = obj.data.color_attributes.get(SHADE)
    if attr is None:
        return obj
    mw, nm = obj.matrix_world, obj.matrix_world.to_3x3().inverted().transposed()
    cn = obj.data.corner_normals
    for li, loop in enumerate(obj.data.loops):
        k = fn(mw @ obj.data.vertices[loop.vertex_index].co, (nm @ cn[li].vector).normalized())
        c = attr.data[li].color
        attr.data[li].color = (c[0] * k[0], c[1] * k[1], c[2] * k[2], 1.0)
    return obj


# ----- export -----
def export_glb(path):
    """Export the scene for the game: modifiers applied, custom properties as extras, Y up, and the baked
    shading (bake_shading) as vertex colours where a mesh has it."""
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_extras=True, export_apply=True,
                              export_yup=True, export_texcoords=False, export_normals=True,
                              export_materials='EXPORT', export_cameras=False, export_lights=False,
                              export_animations=False, export_skins=False, export_morph=False,
                              export_vertex_color='NAME', export_vertex_color_name=SHADE)
    slim(path)


def mix_colours(root, name, rough=0.72):
    """Draws the small things on one part in one go: every material that no palette of the model repaints gives its colour to the vertices,
    on top of the baked shading, and what then shares the plain material 'mix' becomes one mesh. Glass, metal and what glows stay apart.
    Call it after bake_shading(). It reads the palettes of model name in real.js, so export again after a palette gets a new key."""
    import os
    import re
    js = open(os.path.join(root, 'games', 'unscrew', 'real', 'real.js'), encoding='utf-8').read()
    i = js.index(f"{{name:'{name}'")
    keep = set(re.findall(r"(\w+):'#", js[i:js.index(']}', i)]))

    def flat(o):
        m = o.active_material
        b = m.node_tree.nodes.get('Principled BSDF')
        v = lambda k: b.inputs[k].default_value  # noqa: E731
        return m.name not in keep and v('Alpha') == 1 and v('Emission Strength') == 0 and v('Metallic') < 0.25 and SHADE in o.data.color_attributes
    mix, n = mat('mix', '#ffffff', rough), 0
    for host in [o for o in bpy.context.scene.objects if o.parent is None and o.type == 'MESH']:
        proxy = any(o.name.endswith('_proxy') for o in host.children)
        groups = {(0, 0): [host]} if proxy and flat(host) else {}
        for o in host.children:
            if o.type == 'MESH' and not o.name.endswith('_proxy') and not o.children and flat(o):
                groups.setdefault((o.get('minCx', 0), o.get('decal', 0)), []).append(o)
        for g in groups.values():
            if len(g) < 2:
                continue
            for o in g:
                if o.data.users > 1:
                    o.data = o.data.copy()
                me, k = o.data, o.active_material.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value
                old = [tuple(c.color) for c in me.color_attributes[SHADE].data]
                me.color_attributes.remove(me.color_attributes[SHADE])
                a = me.color_attributes.new(SHADE, 'FLOAT_COLOR', 'CORNER')
                for c, q in zip(a.data, old):
                    c.color = (q[0] * k[0], q[1] * k[1], q[2] * k[2], 1)
                me.color_attributes.active_color = a
                me.materials.clear()
                me.materials.append(mix)
            with bpy.context.temp_override(active_object=g[0], object=g[0], selected_objects=g, selected_editable_objects=g):
                bpy.ops.object.join()
            me = g[0].data
            while len(me.materials) > 1:
                me.materials.pop()
            me.color_attributes.active_color = me.color_attributes[SHADE]
            n += len(g) - 1
    return n


def slim(path):
    """Rewrite a .glb's vertex colours from 16 to 8 bits a channel: 4 bytes less for every vertex, and no difference to see."""
    import json
    import struct
    data = open(path, 'rb').read()
    n = struct.unpack('<I', data[12:16])[0]
    doc, body = json.loads(data[20:20 + n]), data[28 + n:]
    mixed = {i for i, m in enumerate(doc.get('materials', [])) if m.get('name') == 'mix'}       # whole colours (mix_colours()): dark ones need the 16 bits
    colours = {a for m in doc['meshes'] for p in m['primitives'] if p.get('material') not in mixed for k, a in p['attributes'].items() if k.startswith('COLOR_')}
    views = {}
    for i, a in enumerate(doc['accessors']):
        views.setdefault(a.get('bufferView'), []).append(i)
    out = bytearray()
    for v, view in enumerate(doc['bufferViews']):
        start = view.get('byteOffset', 0)
        chunk = body[start:start + view['byteLength']]
        acc = [doc['accessors'][i] for i in views.get(v, [])]
        if len(acc) == 1 and views[v][0] in colours and acc[0]['componentType'] == 5123 and 'byteStride' not in view:
            chunk = bytes((x + 128) // 257 for x in struct.unpack(f'<{len(chunk) // 2}H', chunk))
            acc[0]['componentType'] = 5121
            acc[0]['normalized'] = True
        out += b'\0' * (-len(out) % 4)
        view['byteOffset'], view['byteLength'] = len(out), len(chunk)
        out += chunk
    out += b'\0' * (-len(out) % 4)
    doc['buffers'][0]['byteLength'] = len(out)
    js = json.dumps(doc, separators=(',', ':')).encode()
    js += b' ' * (-len(js) % 4)
    with open(path, 'wb') as f:
        f.write(struct.pack('<4sII', b'glTF', 2, 28 + len(js) + len(out)) + struct.pack('<I4s', len(js), b'JSON') + js + struct.pack('<I4s', len(out), b'BIN\0') + out)
