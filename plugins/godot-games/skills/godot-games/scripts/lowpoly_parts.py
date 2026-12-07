"""Low-poly part toolkit for Blender -> Godot GLB generators.

Usage inside a generator (run with: blender -b --python gen.py -- <out.glb>):
    import sys, os; sys.path.insert(0, os.path.dirname(__file__))
    from lowpoly_parts import reset, material, Part, export
    reset()
    BODY = material("body", (0.93, 0.42, 0.25))   # sRGB 0..1, stored linear
    body = Part("body")
    body.sphere(BODY, (0, 0.1, 0), (0.12, 0.07, 0.1))
    leg = Part("leg_0", pivot=(0.05, 0.08, 0.1))   # pivot = joint in Godot space
    leg.cone(BODY, (0.05, 0.08, 0.1), (0.07, 0.0, 0.14), 0.015)
    export([body, leg], sys.argv[sys.argv.index("--") + 1])

Parts are authored in GODOT axes (x right, y up, z forward) relative to the
model root; each part becomes one mesh object whose origin is its pivot. The
glTF exporter turns Blender Z-up into Godot Y-up, so the GLB reads back in
Godot coordinates (MeshInstance3D.position == pivot).
"""
import bpy, bmesh, math, os, sys
from mathutils import Matrix, Vector, Euler


def lin(c):
    f = lambda v: ((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92
    return (f(c[0]), f(c[1]), f(c[2]), 1.0)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


_mats = {}
def material(name, rgb, rough=0.7):
    if name not in _mats:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = lin(rgb)
        b.inputs["Roughness"].default_value = rough
        _mats[name] = m
    return _mats[name]


def g2b(v):
    return Vector((v[0], -v[2], v[1]))


class Part:
    def __init__(self, name, pivot=(0, 0, 0)):
        self.name = name
        self.pivot = Vector(pivot)
        self.bm = bmesh.new()
        self.mats = []

    def _mi(self, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        return self.mats.index(mat)

    def _finish(self, geom_verts, geom_faces, center, scale, rot, mat):
        m = (Matrix.Translation(center) @ Euler(rot, 'XYZ').to_matrix().to_4x4()
             @ Matrix.Diagonal((*scale, 1.0)))
        bmesh.ops.transform(self.bm, matrix=m, verts=geom_verts)
        idx = self._mi(mat)
        for f in geom_faces:
            f.material_index = idx
            f.smooth = False

    def sphere(self, mat, center, radii, segs=8, rings=5, rot=(0, 0, 0)):
        r = bmesh.ops.create_uvsphere(self.bm, u_segments=segs, v_segments=rings, radius=1.0)
        vs = r["verts"]
        fs = list({f for v in vs for f in v.link_faces})
        self._finish(vs, fs, Vector(center), radii, rot, mat)

    def cone(self, mat, base, tip, r, segs=6, r2=0.0):
        """Cone/frustum from base point to tip point (godot space)."""
        base, tip = Vector(base), Vector(tip)
        d = tip - base
        L = d.length
        r = bmesh.ops.create_cone(self.bm, cap_ends=True, segments=segs, radius1=r, radius2=r2, depth=L)
        vs = r["verts"]
        fs = list({f for v in vs for f in v.link_faces})
        rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
        bmesh.ops.transform(self.bm, matrix=Matrix.Translation((base + tip) / 2) @ rot, verts=vs)
        idx = self._mi(mat)
        for f in fs:
            f.material_index = idx
            f.smooth = False

    def box(self, mat, center, size, rot=(0, 0, 0)):
        r = bmesh.ops.create_cube(self.bm, size=1.0)
        vs = r["verts"]
        fs = list({f for v in vs for f in v.link_faces})
        self._finish(vs, fs, Vector(center), size, rot, mat)

    def build(self, coll):
        bm = self.bm
        for v in bm.verts:
            v.co = g2b(v.co - self.pivot)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(self.name)
        bm.to_mesh(me)
        bm.free()
        for m in self.mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(self.name, me)
        ob.location = g2b(self.pivot)
        coll.objects.link(ob)
        return ob


def export(parts, path):
    coll = bpy.context.scene.collection
    for p in parts:
        p.build(coll)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_yup=True,
                              export_apply=True, export_materials='EXPORT')
    print("EXPORTED", path)
