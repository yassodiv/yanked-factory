"""Stickman look mockups. blender -b --factory-startup -P mock.py -- <variant 1|2|3> <out.jpg>"""
import bpy, math, sys
from mathutils import Vector

V = int(sys.argv[sys.argv.index("--") + 1])
OUT = sys.argv[sys.argv.index("--") + 2]
D = math.radians
MATS = {}


def lin(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple([x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [1])


def paint(c, emit=0.06, rough=0.6):
    k = ("p", c, emit)
    if k in MATS:
        return MATS[k]
    m = bpy.data.materials.new(c)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(c)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.3
    b.inputs["Emission Color"].default_value = lin(c)
    b.inputs["Emission Strength"].default_value = emit
    MATS[k] = m
    return m


def ink():
    if "ink" in MATS:
        return MATS["ink"]
    m = bpy.data.materials.new("ink")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs[0].default_value = lin("#141418")
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(e.outputs[0], o.inputs[0])
    m.use_backface_culling = True
    MATS["ink"] = m
    return m


def outline(o, t):
    o.data.materials.append(ink())
    md = o.modifiers.new("ol", "SOLIDIFY")
    md.thickness = t
    md.offset = 1
    md.use_flip_normals = True
    md.material_offset = len(o.data.materials) - 1
    md.use_rim = False


def smooth(o):
    for p in o.data.polygons:
        p.use_smooth = True


def sphere(loc, sc, mat, ol=0.0, seg=40):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=seg, ring_count=seg // 2, location=loc)
    o = bpy.context.active_object
    o.scale = sc
    o.data.materials.append(mat)
    smooth(o)
    if ol:
        outline(o, ol)
    return o


def limb(a, b, r, mat, ol=0.0, r2=None):
    a, b = Vector(a), Vector(b)
    d = b - a
    bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r2 if r2 is not None else r, depth=d.length, vertices=24,
                                    location=(a + b) / 2)
    o = bpy.context.active_object
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    o.data.materials.append(mat)
    smooth(o)
    if ol:
        outline(o, ol)
    # round ends
    for p in (a, b):
        sphere(p, (r if p is a else (r2 if r2 is not None else r),) * 3, mat, ol, seg=20)
    return o


def stroke(pts, r=0.012):
    cu = bpy.data.curves.new("s", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = 4
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    o = bpy.data.objects.new("s", cu)
    bpy.context.scene.collection.objects.link(o)
    cu.materials.append(ink())
    return o


def on_head(c, R, x, z, out=0.004):
    """point on the front of a sphere head centred at c"""
    y = -math.sqrt(max(0.0, R * R - x * x - z * z)) - out
    return (c[0] + x, c[1] + y, c[2] + z)


def face(c, R, sx, mood):
    """drawn face: dot eyes, brow strokes, line mouth. sx: head x-scale (egg heads)"""
    ex, ez = 0.33 * R, 0.12 * R
    for s in (-1, 1):
        p = on_head(c, R, s * ex, ez, -0.01)
        e = sphere(p, (0.09 * R, 0.03 * R, (0.13 if V != 3 else 0.17) * R), ink(), seg=20)
        if V == 3:  # little white glint
            sphere((p[0] + 0.03 * R, p[1] - 0.025 * R, p[2] + 0.05 * R), (0.025 * R, 0.01, 0.03 * R), paint("#ffffff", 1.0), seg=12)
        bz = 0.36 * R
        tilt = {"angry": 0.09, "worried": -0.07, "happy": 0.0, "smug": 0.04}[mood] * R
        a = on_head(c, R, s * (ex - 0.13 * R), bz + (tilt if mood != "smug" or s < 0 else 0) * -1)
        b = on_head(c, R, s * (ex + 0.12 * R), bz + (tilt if mood != "smug" or s < 0 else 0))
        stroke([a, b], 0.022 * R / 0.3)
    mz = -0.3 * R
    if mood == "happy":
        pts = [on_head(c, R, -0.2 * R, mz + 0.04 * R), on_head(c, R, 0, mz - 0.07 * R), on_head(c, R, 0.2 * R, mz + 0.04 * R)]
    elif mood == "angry":
        pts = [on_head(c, R, -0.17 * R, mz - 0.05 * R), on_head(c, R, 0, mz + 0.02 * R), on_head(c, R, 0.17 * R, mz - 0.05 * R)]
    elif mood == "worried":
        pts = [on_head(c, R, -0.18 * R, mz), on_head(c, R, -0.06 * R, mz + 0.035 * R), on_head(c, R, 0.06 * R, mz - 0.03 * R),
               on_head(c, R, 0.18 * R, mz)]
    else:
        pts = [on_head(c, R, -0.12 * R, mz), on_head(c, R, 0.1 * R, mz - 0.01 * R), on_head(c, R, 0.2 * R, mz + 0.05 * R)]
    stroke(pts, 0.02 * R / 0.3)


def person(x, kind, mood, wave=False):
    HEAD = "#f3efe6"
    R = {1: 0.27, 2: 0.26, 3: 0.33}[V]
    hz = {1: 1.42, 2: 1.40, 3: 1.22}[V]
    c = (x, 0, hz)
    sx = 1.0 if V != 3 else 0.94
    sphere(c, (R * sx, R, R * (1.0 if V != 3 else 1.06)), paint(HEAD, 0.12, 0.5), 0.012)
    face(c, R, sx, mood)
    cloth = {"soldier": "#6b7a4b", "worker": "#e07a2e", "lady": "#3d8fb8"}[kind]
    # hats / hair
    if kind == "soldier":
        sphere((x, 0, hz + R * 0.35), (R * 1.08, R * 1.08, R * 0.62), paint("#5a6840"), 0.01)
        sphere((x, 0, hz + R * 0.28), (R * 1.32, R * 1.32, R * 0.08), paint("#5a6840"), 0.008)
        if V != 1:
            for sg in (-1, 1):  # wide handlebar mustache, ends curl up
                stroke([on_head(c, R, sg * 0.03 * R, -0.13 * R, 0.0), on_head(c, R, sg * 0.2 * R, -0.17 * R, 0.0),
                        on_head(c, R, sg * 0.33 * R, -0.1 * R, 0.0), on_head(c, R, sg * 0.31 * R, -0.03 * R, 0.0)], 0.022 * R / 0.3)
    elif kind == "worker":
        sphere((x, 0, hz + R * 0.42), (R * 1.03, R * 1.03, R * 0.6), paint("#f2c230"), 0.01)
        sphere((x, -R * 0.75, hz + R * 0.38), (R * 0.6, R * 0.45, R * 0.06), paint("#f2c230"), 0.008)
    else:
        sphere((x, R * 0.15, hz + R * 0.12), (R * 1.04, R * 0.98, R * 0.95), paint("#2a1d18"), 0.01)
        sphere((x, R * 0.55, hz + R * 0.75), (R * 0.42,) * 3, paint("#2a1d18"), 0.01)
    # body
    sh = hz - R - 0.06  # shoulders
    hip = 0.62 if V != 3 else 0.5
    STK = "#1b1b20"
    if V == 1:  # true stick limbs, costume only on the torso
        r = 0.032
        stick = paint(STK, 0.02, 0.4)
        limb((x, 0, hz - R), (x, 0, sh), r, stick)
        if kind == "lady":
            bpy.ops.mesh.primitive_cone_add(radius1=0.3, radius2=0.13, depth=sh - hip + 0.18, vertices=32, location=(x, 0, (sh + hip - 0.18) / 2))
        else:
            bpy.ops.mesh.primitive_cone_add(radius1=0.17, radius2=0.19, depth=sh - hip, vertices=32, location=(x, 0, (sh + hip) / 2))
        t = bpy.context.active_object
        t.data.materials.append(paint(cloth))
        smooth(t)
        outline(t, 0.01)
        for s in (-1, 1):
            hand = (x + s * 0.42, -0.05, sh - 0.4) if not (wave and s > 0) else (x + 0.38, -0.05, sh + 0.42)
            elbow = (x + s * 0.3, 0, sh - 0.2) if not (wave and s > 0) else (x + 0.42, 0, sh + 0.05)
            limb((x + s * 0.17, 0, sh - 0.04), elbow, r, stick)
            limb(elbow, hand, r, stick)
            sphere(hand, (0.055,) * 3, stick)
            foot = (x + s * 0.13, -0.02, 0.04)
            limb((x + s * 0.07, 0, hip), foot, r, stick)
            sphere((foot[0], foot[1] - 0.05, 0.03), (0.07, 0.11, 0.035), stick)
    else:  # clothed slim (2) or stubby (3) limbs, white mitten hands
        r = 0.055 if V == 2 else 0.075
        tw = 0.2 if V == 2 else 0.25
        pants = {"soldier": "#55623b", "worker": "#2f4a6d", "lady": "#3d8fb8"}[kind]
        if kind == "lady":
            bpy.ops.mesh.primitive_cone_add(radius1=tw + 0.14, radius2=tw - 0.04, depth=sh - hip + 0.2, vertices=32, location=(x, 0, (sh + hip - 0.2) / 2))
        else:
            bpy.ops.mesh.primitive_cone_add(radius1=tw - 0.02, radius2=tw, depth=sh - hip + 0.05, vertices=32, location=(x, 0, (sh + hip) / 2))
        t = bpy.context.active_object
        t.data.materials.append(paint(cloth))
        smooth(t)
        t.modifiers.new("b", "BEVEL").width = 0.04
        outline(t, 0.01)
        sphere((x, 0, sh - 0.02), (tw, tw * 0.9, 0.09), paint(cloth), 0.01)
        for s in (-1, 1):
            hand = (x + s * (tw + 0.24), -0.05, sh - 0.42) if not (wave and s > 0) else (x + tw + 0.2, -0.05, sh + 0.4)
            elbow = (x + s * (tw + 0.12), 0, sh - 0.22) if not (wave and s > 0) else (x + tw + 0.24, 0, sh + 0.04)
            limb((x + s * (tw - 0.02), 0, sh - 0.05), elbow, r, paint(cloth), 0.008)
            limb(elbow, hand, r * 0.9, paint(cloth), 0.008)
            sphere(hand, (r * 1.25,) * 3, paint(HEAD, 0.12, 0.5), 0.008)
            leg_c = paint(pants if kind != "lady" else HEAD, 0.12 if kind == "lady" else 0.06)
            foot = (x + s * 0.11, -0.02, 0.08)
            limb((x + s * 0.09, 0, hip), foot, r if kind != "lady" else r * 0.7, leg_c, 0.008)
            sphere((foot[0], foot[1] - 0.05, 0.05), (r * 1.5, r * 2.2, r * 0.9), paint("#2b2522"), 0.008)


s = bpy.context.scene
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.render.engine = "BLENDER_EEVEE"
s.eevee.taa_render_samples = 32
s.render.resolution_x, s.render.resolution_y = 1080, 1080
s.view_settings.view_transform = "AgX"
try:
    s.view_settings.look = "AgX - Medium High Contrast"
except Exception:
    pass
w = bpy.data.worlds.new("w")
s.world = w
w.use_nodes = True
bg = w.node_tree.nodes["Background"]
bg.inputs[0].default_value = lin("#c9d6e6")
bg.inputs[1].default_value = 0.55
bpy.ops.mesh.primitive_plane_add(size=40)
bpy.context.active_object.data.materials.append(paint("#cdbb9e"))
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 2.2, 5), rotation=(D(90), 0, 0))
bpy.context.active_object.data.materials.append(paint("#e7dccb"))
L = bpy.data.lights.new("sun", "SUN")
L.energy = 3.6
L.angle = D(6)
L.color = (1.0, 0.9, 0.8)
o = bpy.data.objects.new("sun", L)
s.collection.objects.link(o)
o.rotation_euler = (D(45), 0, D(-38))
F = bpy.data.lights.new("fill", "SUN")
F.energy = 0.8
F.use_shadow = False
o = bpy.data.objects.new("fill", F)
s.collection.objects.link(o)
o.rotation_euler = (D(68), 0, D(10))
person(-1.05, "soldier", "angry")
person(0.0, "worker", "happy", wave=True)
person(1.05, "lady", "worried")
cd = bpy.data.cameras.new("c")
cd.lens = 45
cam = bpy.data.objects.new("c", cd)
s.collection.objects.link(cam)
cam.location = (0.0, -4.3, 1.05)
cam.rotation_euler = (D(87), 0, 0)
s.camera = cam
s.render.filepath = OUT
bpy.ops.render.render(write_still=True)
