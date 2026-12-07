"""Render one or more GLBs side by side with an auto-framed ortho camera.
    blender -b --python preview_glb.py -- out.png a.glb [b.glb ...]
Env: PREVIEW_SIZE (default 900), PREVIEW_ANGLE=iso|front|top (default iso)."""
import bpy, sys, os
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
out, files = args[0], args[1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
x = 0.0
for f in files:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(f))
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == 'MESH']
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    if not pts:
        continue
    mnx = min(p.x for p in pts); mxx = max(p.x for p in pts)
    roots = [o for o in new if o.parent is None]
    for r in roots:
        r.location.x += x - mnx
    x += (mxx - mnx) * 1.25
bpy.context.view_layer.update()
obs = [o for o in bpy.data.objects if o.type == 'MESH']
pts = [o.matrix_world @ Vector(c) for o in obs for c in o.bound_box]
mn = Vector([min(p[i] for p in pts) for i in range(3)])
mx = Vector([max(p[i] for p in pts) for i in range(3)])
c = (mn + mx) / 2
s = max(mx - mn)
angle = os.environ.get("PREVIEW_ANGLE", "iso")
off = {"iso": Vector((1, -1.6, 1.1)), "front": Vector((0, -1, 0.15)), "top": Vector((0, -0.05, 1))}[angle]
cam = bpy.data.cameras.new("cam"); cam.type = 'ORTHO'; cam.ortho_scale = s * 1.45
co = bpy.data.objects.new("cam", cam); sc.collection.objects.link(co)
co.location = c + off.normalized() * s * 3
co.rotation_euler = (c - co.location).to_track_quat('-Z', 'Y').to_euler()
sc.camera = co
sun = bpy.data.lights.new("sun", 'SUN'); sun.energy = 4
so = bpy.data.objects.new("sun", sun); so.rotation_euler = (0.7, 0.2, 0.9); sc.collection.objects.link(so)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.6, 0.66, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.8
size = int(os.environ.get("PREVIEW_SIZE", "900"))
r = sc.render; r.engine = 'BLENDER_EEVEE'
aspect = max(1.0, (mx.x - mn.x) / max(mx.z - mn.z, 1e-3))
r.resolution_x = int(size * min(aspect, 3)); r.resolution_y = size
r.filepath = os.path.abspath(out)
bpy.ops.render.render(write_still=True)
print("PREVIEW", r.filepath)
