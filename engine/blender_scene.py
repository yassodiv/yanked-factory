"""Builds and renders one animated sketch inside Blender.

Run by sketch.py:  blender -b --factory-startup -P blender_scene.py -- scene.json
scene.json is written by sketch.py (timeline, lip-sync envelopes, cast, set, shots).
Renders JPG frames to <work>/frames/f_####.jpg and prints "FRAME n" after each frame.
"""
import json
import math
import os
import random
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
ARGS = sys.argv[sys.argv.index("--") + 1:]
SC = json.load(open(ARGS[0], encoding="utf-8"))
WORK = os.path.dirname(os.path.abspath(ARGS[0]))
FPS = SC["fps"]
N = SC["frames"]
RNG = random.Random(SC.get("seed", 7))
D = math.radians
# "lit": real light, shadows, haze, depth of field (v3). "flat": the old cel look.
LOOK = SC.get("look") or "lit"
LIT = LOOK != "flat"
# v3 F6: grey draft = fast Workbench render of the first seconds, to check staging and timing before the long render
DRAFT = bool(SC.get("draft"))

# Light moods. elev/az: key sun in degrees (az 0 = from behind the camera, + = from the left);
# k: sun colour temperature; e: sun strength; soft: sun angle (bigger = softer shadows);
# amb/ambs: sky light colour and strength; rim: back-light strength; haze/hz: far haze colour and amount;
# exp: exposure; sat: saturation.
MOODS = {
    "day": dict(sky="#6fa8e6", elev=50, az=40, k=5800, e=4.2, soft=3, amb="#b4cff0", ambs=0.5, rim=1.6, haze="#cfe3f5", hz=0.3, exp=0.0, sat=1.08),
    "golden": dict(sky="#7f9fcf", fill=0.32, elev=14, az=55, k=3200, e=5.5, soft=2, amb="#8aa3d1", ambs=0.32, rim=3.6, haze="#f3c690", hz=0.45, exp=0.15, sat=1.12),
    "morning": dict(sky="#9cc0ea", elev=22, az=-48, k=4600, e=3.8, soft=3, amb="#c0d4f0", ambs=0.48, rim=2.0, haze="#e6eef6", hz=0.5, exp=0.05, sat=1.02),
    "overcast": dict(sky="#bcc5cf", elev=62, az=10, k=6600, e=1.0, soft=30, amb="#d3dbe4", ambs=1.15, rim=0.0, haze="#cdd4db", hz=0.5, exp=0.1, sat=0.88),
    "night": dict(sky="#0c1330", fill=0.35, elev=38, az=-35, k=9500, e=1.0, soft=3, amb="#2a3a6a", ambs=0.22, rim=1.8, haze="#18213d", hz=0.4, exp=0.4, sat=0.95),
    "indoor_warm": dict(sky="#9fc4ea", elev=40, az=52, k=3900, e=3.4, soft=8, amb="#efd6bb", ambs=0.48, rim=1.6, haze="#f3e2cc", hz=0.12, exp=0.05, sat=1.08),
    "indoor_cool": dict(sky="#a9c8ea", elev=46, az=-42, k=6200, e=3.1, soft=10, amb="#d3dfee", ambs=0.55, rim=1.2, haze="#dde6ef", hz=0.12, exp=0.05, sat=1.02),
    "storm": dict(sky="#4d5866", elev=30, az=30, k=7200, e=0.9, soft=22, amb="#6e7d8f", ambs=0.7, rim=0.7, haze="#8995a2", hz=0.65, exp=0.15, sat=0.8),
    "studio": dict(sky="#dfe6ee", elev=44, az=34, k=5600, e=3.4, soft=8, amb="#e3e9f1", ambs=0.6, rim=1.8, haze="#ffffff", hz=0.0, exp=0.0, sat=1.0),
}
SET_MOOD = {"living": "indoor_warm", "kitchen": "indoor_cool", "office": "indoor_cool", "street": "golden", "park": "day",
            "station": "morning", "beach": "day", "factory": "indoor_cool", "farm": "golden"}
MOOD_NAME = SC.get("mood") if SC.get("mood") in MOODS else ("studio" if SC.get("sheet") else SET_MOOD.get(SC.get("set"), "day"))
MOOD = MOODS[MOOD_NAME]
# depth of field per shot (f-stop; smaller = softer background)
FSTOP = {"close": 0.55, "over": 0.65, "medium": 0.9, "low": 0.8, "wide": 1.8,  # low = small-world (diorama) blur
         "push": 0.7, "pull": 1.1, "orbit": 0.75, "high": 1.0, "two": 1.0, "face": 0.5,
         "drift": 1.6, "rise": 1.4}


def hexrgb(h, a=1.0):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    # sRGB -> linear
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (*c, a)


# ------------------------------------------------------------------ scene setup
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            s.render.engine = eng
            break
        except TypeError:
            pass
    try:
        s.eevee.taa_render_samples = SC.get("samples", 16)
    except Exception:
        pass
    pct = SC.get("scale", 100)
    s.render.resolution_x, s.render.resolution_y = 1080, 1920
    s.render.resolution_percentage = pct
    s.render.fps = FPS
    s.frame_start, s.frame_end = 1, N
    fmt = "PNG" if SC.get("frame_format") == "PNG" and not SC.get("still") else "JPEG"
    s.render.image_settings.file_format = fmt
    if fmt == "PNG":  # finals: no JPEG ringing around the outlines
        s.render.image_settings.color_mode = "RGB"
        s.render.image_settings.compression = 15
    else:
        s.render.image_settings.quality = 92
    s.render.filepath = os.path.join(WORK, "frames", "f_")
    s.render.use_file_extension = True
    if DRAFT:
        draft_setup(s)
        return s
    if not LIT:
        try:
            s.view_settings.view_transform = "Standard"
        except Exception:
            pass
        w = bpy.data.worlds.new("World")
        s.world = w
        w.use_nodes = True
        bg = w.node_tree.nodes.get("Background")
        bg.inputs[0].default_value = hexrgb(SC.get("set_info", {}).get("sky", "#dfe6ee"))
        bg.inputs[1].default_value = 0.6
        return s
    lit_setup(s)
    return s


def draft_setup(s):
    """Grey draft: Workbench engine, studio light, cavity and soft shadows, plain grey sky."""
    s.render.engine = "BLENDER_WORKBENCH"
    if SC.get("frame_end"):
        s.frame_end = max(1, min(N, int(SC["frame_end"])))
    for k, v in (("view_transform", "Standard"), ("look", "None"), ("exposure", 0.7)):  # studio light is dim
        try:
            setattr(s.view_settings, k, v)
        except Exception:
            pass
    try:
        s.display.render_aa = "FXAA"
    except Exception:
        pass
    sh = s.display.shading
    for k, v in (("light", "STUDIO"), ("color_type", "MATERIAL"), ("show_cavity", True), ("cavity_type", "WORLD"),
                 ("show_shadows", True), ("shadow_intensity", 0.35), ("show_object_outline", True)):
        try:
            setattr(sh, k, v)
        except Exception:
            pass
    w = bpy.data.worlds.new("World")
    s.world = w
    w.color = hexrgb("#a4adb8")[:3]


def draft_greys():
    """Workbench ignores shader nodes: give every material a grey of the same lightness as its colour,
    so ink lines stay dark, heads stay light and the staging reads."""
    for m in bpy.data.materials:
        col = None
        if m.use_nodes and m.node_tree:
            for n in m.node_tree.nodes:
                for name in ("Base Color", "Color"):
                    sock = n.inputs.get(name) if hasattr(n, "inputs") else None
                    if sock is not None and getattr(sock, "type", "") == "RGBA":
                        if not sock.is_linked:
                            col = tuple(sock.default_value)[:3]
                        elif n.type == "BSDF_PRINCIPLED":
                            col = (0.35, 0.35, 0.35)
                        break
                if col:
                    break
        col = col or tuple(m.diffuse_color)[:3]
        lum = 0.2126 * col[0] + 0.7152 * col[1] + 0.0722 * col[2]
        g = min(0.95, max(0.012, lum ** 0.6))  # studio light darkens: lift the mid tones
        m.diffuse_color = (g, g, g, 1.0)
    # Workbench ignores the material's backface culling, so the inverted-hull ink shells ("ol") would
    # cover every object: switch them off (Workbench draws its own outline)
    for o in bpy.data.objects:
        for md in o.modifiers:
            if md.type == "SOLIDIFY" and md.name.startswith("ol"):
                md.show_render = False
                md.show_viewport = False


def lit_setup(s):
    """v3 look: AgX colour, soft shadows, fast GI (ambient occlusion), sky light, far haze and bloom."""
    M = MOOD
    for vt in ("AgX", "Filmic"):
        try:
            s.view_settings.view_transform = vt
            break
        except Exception:
            pass
    for lk in ("AgX - Medium High Contrast", "Medium High Contrast", "AgX - Punchy", "Punchy"):
        try:
            s.view_settings.look = lk
            break
        except Exception:
            pass
    s.view_settings.exposure = M["exp"]
    print("COLOR", s.view_settings.view_transform, s.view_settings.look, flush=True)
    ev = s.eevee
    for k, v in (("use_shadows", True), ("shadow_ray_count", 2), ("shadow_step_count", 6), ("use_fast_gi", True),
                 ("fast_gi_distance", 1.5), ("use_raytracing", False), ("shadow_resolution_scale", 1.0)):
        try:
            setattr(ev, k, v)
        except Exception:
            pass
    # world: the camera sees the set's sky colour; everything is lit by the mood's sky light
    w = bpy.data.worlds.new("World")
    s.world = w
    w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputWorld")
    lp = nt.nodes.new("ShaderNodeLightPath")
    seen = nt.nodes.new("ShaderNodeBackground")
    seen.inputs[1].default_value = 1.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs[2], ramp.inputs[0])
    r = ramp.color_ramp
    r.interpolation = "EASE"
    r.elements[0].position, r.elements[0].color = 0.0, hexrgb(M["haze"] if M["hz"] > 0 else M["sky"])
    r.elements[1].position, r.elements[1].color = 0.45, hexrgb(M["sky"])
    nt.links.new(ramp.outputs[0], seen.inputs[0])
    lightbg = nt.nodes.new("ShaderNodeBackground")
    lightbg.inputs[0].default_value = hexrgb(M["amb"])
    lightbg.inputs[1].default_value = M["ambs"]
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
    nt.links.new(lightbg.outputs[0], mix.inputs[1])
    nt.links.new(seen.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    w.mist_settings.start = 3.5
    w.mist_settings.depth = 26
    w.mist_settings.falloff = "QUADRATIC"
    s.view_layers[0].use_pass_mist = True
    compositor(s)


def compositor(s):
    """Far haze from the mist pass, a soft bloom on bright things, mood saturation."""
    M = MOOD
    try:
        ng = bpy.data.node_groups.new("yf_comp", "CompositorNodeTree")
        ng.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        N_ = ng.nodes.new
        rl = N_("CompositorNodeRLayers")
        img = rl.outputs["Image"]
        if M["hz"] > 0:
            mul = N_("ShaderNodeMath")
            mul.operation = "MULTIPLY"
            ng.links.new(rl.outputs["Mist"], mul.inputs[0])
            mul.inputs[1].default_value = M["hz"]
            hz = N_("ShaderNodeMix")
            hz.data_type = "RGBA"
            ng.links.new(mul.outputs[0], hz.inputs["Factor"])
            ng.links.new(img, hz.inputs[6])
            hz.inputs[7].default_value = hexrgb(M["haze"])
            img = hz.outputs[2]
        gl = N_("CompositorNodeGlare")
        try:
            gl.inputs["Type"].default_value = "Bloom"
        except Exception:
            gl.glare_type = "BLOOM"
        for nm, v in (("Threshold", 0.85), ("Strength", 0.35), ("Size", 0.6), ("Quality", "Medium")):
            try:
                gl.inputs[nm].default_value = v
            except Exception:
                pass
        ng.links.new(img, gl.inputs["Image"])
        img = gl.outputs[0]
        if abs(M["sat"] - 1.0) > 0.01:
            hs = N_("CompositorNodeHueSat")
            ng.links.new(img, hs.inputs["Image"])
            hs.inputs["Saturation"].default_value = M["sat"]
            img = hs.outputs[0]
        go = N_("NodeGroupOutput")
        ng.links.new(img, go.inputs[0])
        s.compositing_node_group = ng
        s.render.use_compositing = True
    except Exception as ex:  # never lose a render over the compositor
        print("COMPOSITOR_SKIPPED", ex, flush=True)


def kelvin(k):
    """Approximate RGB (linear) of a colour temperature."""
    t = k / 100.0
    r = 255 if t <= 66 else 329.7 * (t - 60) ** -0.1332
    g = 99.47 * math.log(t) - 161.12 if t <= 66 else 288.12 * (t - 60) ** -0.0755
    b = 255 if t >= 66 else (0 if t <= 19 else 138.52 * math.log(t - 10) - 305.04)
    c = [max(0, min(255, v)) / 255 for v in (r, g, b)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def lights():
    """Key sun + back rim from the mood (lit look), or the old sun + fill (flat look)."""
    if not LIT:
        sun = bpy.data.lights.new("sun", "SUN")
        sun.energy = 3.2
        sun.angle = D(8)
        so = bpy.data.objects.new("sun", sun)
        link(so)
        so.rotation_euler = (D(52), D(-8), D(28))
        fill = bpy.data.lights.new("fill", "AREA")
        fill.energy = 250
        fill.size = 6
        fo = bpy.data.objects.new("fill", fill)
        link(fo)
        fo.location = (-3, -5, 4)
        fo.rotation_euler = (D(55), 0, D(-30))
        return
    M = MOOD
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = M["e"]
    sun.color = kelvin(M["k"])
    sun.angle = D(M["soft"])
    for k, v in (("shadow_cascade_max_distance", 40), ("shadow_maximum_resolution", 0.002)):
        try:
            setattr(sun, k, v)
        except Exception:
            pass
    so = bpy.data.objects.new("sun", sun)
    link(so)
    so.rotation_euler = (D(90 - M["elev"]), 0, D(-M["az"]))
    if M["rim"] > 0:
        rim = bpy.data.lights.new("rim", "SUN")
        rim.energy = M["rim"]
        rim.color = kelvin(max(2500, M["k"] - 600))
        rim.angle = D(6)
        rim.use_shadow = False
        ro = bpy.data.objects.new("rim", rim)
        link(ro)
        ro.rotation_euler = (D(90 - max(18, M["elev"])), 0, D(180 - M["az"] * 0.5))
    # soft fill from the camera side, no shadow: keeps faces readable when the key comes from the side
    fl = bpy.data.lights.new("fill", "SUN")
    fl.energy = M["e"] * M.get("fill", 0.22)
    fl.color = hexrgb(M["amb"])[:3]
    fl.angle = D(40)
    fl.use_shadow = False
    flo = bpy.data.objects.new("fill", fl)
    link(flo)
    flo.rotation_euler = (D(68), 0, D(M["az"] * -0.25))


MATS = {}


def paint(color, key, emit=0.0, rough=0.62, spec=0.28):
    """Lit material: takes real light and shadow. A little emission keeps cartoon colours bright in the shade."""
    m = bpy.data.materials.new("p_" + key)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    col = hexrgb(color)
    b.inputs["Base Color"].default_value = col
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = spec
    if emit > 0:
        b.inputs["Emission Color"].default_value = col
        b.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = col
    MATS[key] = m
    return m


def emit(color, strength=1.0):
    key = "emit" + color + str(strength)
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs[0].default_value = hexrgb(color)
    e.inputs[1].default_value = strength
    nt.links.new(e.outputs[0], out.inputs[0])
    MATS[key] = m
    return m


def toon(color, name=None):
    key = name or color
    if key in MATS:
        return MATS[key]
    if LIT:
        return paint(color, key, emit=0.06)
    m = bpy.data.materials.new("m_" + key)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    dif = nt.nodes.new("ShaderNodeBsdfDiffuse")
    s2r = nt.nodes.new("ShaderNodeShaderToRGB")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    emi = nt.nodes.new("ShaderNodeEmission")
    r = ramp.color_ramp
    r.interpolation = "CONSTANT"
    r.elements[0].position, r.elements[0].color = 0.0, (0.55, 0.55, 0.62, 1)
    r.elements[1].position, r.elements[1].color = 0.22, (0.86, 0.86, 0.9, 1)
    e = r.elements.new(0.55)
    e.color = (1, 1, 1, 1)
    nt.links.new(dif.outputs[0], s2r.inputs[0])
    nt.links.new(s2r.outputs[0], ramp.inputs[0])
    mix.inputs[0].default_value = 1.0
    nt.links.new(ramp.outputs[0], mix.inputs[6])
    mix.inputs[7].default_value = hexrgb(color)
    nt.links.new(mix.outputs[2], emi.inputs[0])
    nt.links.new(emi.outputs[0], out.inputs[0])
    m.diffuse_color = hexrgb(color)
    MATS[key] = m
    return m


def flat(color, strength=1.0):
    key = "flat" + color + str(strength)
    if key in MATS:
        return MATS[key]
    if LIT:
        if strength >= 1.15:  # windows, bulbs, glints, sun discs: real glow (bloom picks it up)
            m = emit(color, strength * 1.6)
            MATS[key] = m
            return m
        # face details and paint: lit, a bit brighter in the shade so faces stay readable
        return paint(color, key, emit=0.18, rough=0.5, spec=0.35)
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emi = nt.nodes.new("ShaderNodeEmission")
    emi.inputs[0].default_value = hexrgb(color)
    emi.inputs[1].default_value = strength
    nt.links.new(emi.outputs[0], out.inputs[0])
    MATS[key] = m
    return m


def outline_mat():
    if "outline" in MATS:
        return MATS["outline"]
    m = emit("#15151c") if LIT else flat("#15151c")
    m.use_backface_culling = True
    MATS["outline"] = m
    return m


def link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


def mesh_obj(kind, name, size=1.0, **kw):
    if kind == "sphere":
        bpy.ops.mesh.primitive_uv_sphere_add(radius=size, segments=kw.get("seg", 32), ring_count=kw.get("rings", 16))
    elif kind == "ico":
        bpy.ops.mesh.primitive_ico_sphere_add(radius=size, subdivisions=kw.get("sub", 2))
    elif kind == "cube":
        bpy.ops.mesh.primitive_cube_add(size=size)
    elif kind == "cyl":
        bpy.ops.mesh.primitive_cylinder_add(radius=size, depth=kw.get("depth", 1), vertices=kw.get("verts", 24))
    elif kind == "cone":
        bpy.ops.mesh.primitive_cone_add(radius1=size, radius2=kw.get("r2", 0), depth=kw.get("depth", 1), vertices=kw.get("verts", 24))
    elif kind == "torus":
        bpy.ops.mesh.primitive_torus_add(major_radius=size, minor_radius=kw.get("minor", 0.02), major_segments=32, minor_segments=8)
    elif kind == "plane":
        bpy.ops.mesh.primitive_plane_add(size=size)
    o = bpy.context.active_object
    o.name = name
    return o


def add(kind, name, color, loc=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), parent=None, size=1.0,
        smooth=True, outline=0.0, mat=None, **kw):
    o = mesh_obj(kind, name, size, **kw)
    o.data.materials.append(mat or toon(color))
    if smooth and kind not in ("cube", "plane"):
        try:
            o.data.shade_smooth()
        except Exception:
            for p in o.data.polygons:
                p.use_smooth = True
    if outline:
        o.data.materials.append(outline_mat())
        md = o.modifiers.new("ol", "SOLIDIFY")
        md.thickness = outline
        md.offset = 1
        md.use_flip_normals = True
        md.material_offset = 1
        md.use_rim = False
    if parent:
        o.parent = parent
    o.location = loc
    o.scale = scale
    o.rotation_euler = [D(a) for a in rot]
    return o


def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None)
    link(e)
    if parent:
        e.parent = parent
    e.location = loc
    return e


def key(o, path, f, value=None, interp=None):
    if value is not None:
        setattr(o, path, value)
    o.keyframe_insert(path, frame=f)


def keyi(o, path, idx, f, value):
    getattr(o, path)[idx] = value
    o.keyframe_insert(path, index=idx, frame=f)


# ------------------------------------------------------------------ sets
def build_set(name):
    info = SC["set_info"]
    # v3 F2: detailed worlds and props from world.py; the old simple sets below stay as a fallback
    if not SC.get("old_sets") and world.build(name, info, SC.get("props") or [], night=MOOD_NAME == "night"):
        lights()
        if SC.get("living", True):
            try:
                world.animate()
            except Exception as err:  # a living-world error never stops the render
                print("ANIMATE_SKIPPED", err, flush=True)
        return
    floor =add("plane", "floor", info["floor"], loc=(0, 0, 0), size=40, smooth=False)
    wall = add("plane", "wall", info["wall"], loc=(0, 3.2, 6), rot=(90, 0, 0), size=40, smooth=False)
    O = 0.02
    if LIT and name in ("street", "park"):
        wall.hide_render = True  # outdoors: the real sky and far haze, not a painted wall
    if name == "kitchen":
        add("cube", "counter", "#f4f1ea", loc=(0, 2.7, 0.5), scale=(4.5, 0.5, 0.5), outline=O)
        add("cube", "countertop", "#5a6b7d", loc=(0, 2.65, 1.02), scale=(4.6, 0.6, 0.04), outline=O)
        add("cube", "fridge", "#e8eef2", loc=(-3.0, 2.6, 1.15), scale=(0.65, 0.55, 1.15), outline=O)
        add("cube", "fridge_h", "#9aa7b1", loc=(-2.55, 2.0, 1.4), scale=(0.03, 0.05, 0.3))
        add("cube", "window", "#bfe3ff", loc=(0.8, 3.15, 2.2), scale=(1.0, 0.02, 0.65), mat=flat("#cfeaff", 1.2))
        add("cube", "winframe", "#ffffff", loc=(0.8, 3.17, 2.2), scale=(1.1, 0.02, 0.75), outline=O)
        add("cylinder" if False else "cyl", "pot", "#d9534f", loc=(1.9, 2.6, 1.17), size=0.2, depth=0.26, outline=O)
        add("cube", "shelf", "#b5835a", loc=(-0.9, 3.1, 2.3), scale=(0.8, 0.12, 0.04), outline=O)
        for i, c in enumerate(["#ffcc4d", "#7ad1a6", "#ff8fa3"]):
            add("cyl", f"jar{i}", c, loc=(-1.4 + i * 0.45, 3.05, 2.48), size=0.11, depth=0.28, outline=O)
    elif name == "office":
        add("cube", "desk", "#c08a5b", loc=(0, 2.2, 0.74), scale=(1.6, 0.55, 0.04), outline=O)
        for x in (-1.5, 1.5):
            add("cube", f"leg{x}", "#8a5f3c", loc=(x, 2.2, 0.37), scale=(0.05, 0.5, 0.37))
        add("cube", "monitor", "#2b2f3a", loc=(0.5, 2.35, 1.15), scale=(0.5, 0.03, 0.32), outline=O)
        add("cube", "screen", "#6ec1ff", loc=(0.5, 2.31, 1.15), scale=(0.45, 0.01, 0.27), mat=flat("#7cc8ff", 1.1))
        add("cyl", "plantpot", "#e07a5f", loc=(-1.2, 2.3, 0.9), size=0.14, depth=0.25, outline=O)
        add("ico", "plant", "#4caf6e", loc=(-1.2, 2.3, 1.2), size=0.25, outline=O)
        add("cube", "window", "#cfeaff", loc=(-1.6, 3.15, 2.2), scale=(1.0, 0.02, 0.8), mat=flat("#d6eeff", 1.2))
        for i in range(6):
            add("cube", f"blind{i}", "#ffffff", loc=(-1.6, 3.12, 1.55 + i * 0.26), scale=(1.02, 0.02, 0.03))
        add("cube", "board", "#ffffff", loc=(1.7, 3.15, 2.1), scale=(0.9, 0.02, 0.55), outline=O)
        add("cube", "chart1", "#ff6b6b", loc=(1.4, 3.12, 2.0), scale=(0.08, 0.01, 0.2))
        add("cube", "chart2", "#ffd166", loc=(1.7, 3.12, 2.1), scale=(0.08, 0.01, 0.3))
        add("cube", "chart3", "#06d6a0", loc=(2.0, 3.12, 1.9), scale=(0.08, 0.01, 0.12))
    elif name == "street":
        floor.data.materials[0] = toon("#5b6170")
        add("cube", "sidewalk", "#c9c3b8", loc=(0, 1.6, 0.06), scale=(20, 1.4, 0.06), smooth=False)
        cols = ["#f4a259", "#5b8e7d", "#bc4b51", "#8cb369", "#f4e285", "#6c91c2"]
        for i in range(-4, 5):
            h = 2.6 + (i * 37 % 5) * 0.6
            c = cols[i % len(cols)]
            add("cube", f"bld{i}", c, loc=(i * 2.2, 4.2, h / 2), scale=(1.6 if LIT else 1.0, 1.0, h if LIT else h / 2), outline=O)
            for r in range(int(h // 0.9)):
                for k in (-0.45, 0.45):
                    add("cube", f"win{i}{r}{k}", "#fff3c4", loc=(i * 2.2 + k, 3.68 if LIT else 3.18, 0.8 + r * 0.9), scale=(0.18, 0.01, 0.25),
                        mat=flat("#fff1b8", 1.25 if LIT else 1.0))
        add("cyl", "lamp", "#2d3142", loc=(2.4, 2.2, 1.6), size=0.05, depth=3.2)
        add("sphere", "lampbulb", "#fff6d5", loc=(2.4, 2.2, 3.25), size=0.18, mat=flat("#fff3c4", 2.0))
        for x in (-3, -1, 1, 3):
            add("cube", f"stripe{x}", "#ffffff", loc=(x, -1.5, 0.005), scale=(0.4, 0.06, 0.005), smooth=False)
    elif name == "park":
        floor.data.materials[0] = toon("#8fd16a")
        wall.data.materials[0] = toon(info["sky"])
        add("cube", "path", "#e8d8b0", loc=(0, 0.5, 0.01), scale=(20, 0.9, 0.01), smooth=False)
        for i, x in enumerate((-3.4, -1.2, 2.0, 3.8)):
            y = 3.0 + (i % 2) * 1.2
            add("cyl", f"trunk{i}", "#8b5a3c", loc=(x, y, 0.8), size=0.13, depth=1.6, outline=O)
            add("ico", f"crown{i}", ["#4caf6e", "#5cbf72", "#3e9d5d"][i % 3], loc=(x, y, 2.0), size=0.85, sub=2, outline=O)
        add("cube", "bench", "#b5835a", loc=(-1.6, 1.9, 0.45), scale=(0.9, 0.25, 0.04), outline=O)
        add("cube", "benchback", "#b5835a", loc=(-1.6, 2.12, 0.75), scale=(0.9, 0.03, 0.18), outline=O)
        add("sphere", "sun", "#fff1a8", loc=(2.6, 9, 6.5), size=0.9, mat=flat("#fff3b0", 1.6))
        for i in range(3):
            c = add("sphere", f"cloud{i}", "#ffffff", loc=(-2.5 + i * 2.6, 9, 5.6 + (i % 2) * 0.7), scale=(1.3, 0.5, 0.45),
                    mat=flat("#ffffff", 1.0))
    else:  # living room (default)
        add("cube", "couch", info.get("accent", "#e76f51"), loc=(-0.2, 2.65, 0.45), scale=(1.6, 0.45, 0.32), outline=O)
        add("cube", "couchback", info.get("accent", "#e76f51"), loc=(-0.2, 2.95, 0.9), scale=(1.6, 0.15, 0.45), outline=O)
        for x in (-1.85, 1.45):
            add("cube", f"arm{x}", info.get("accent", "#e76f51"), loc=(x, 2.7, 0.6), scale=(0.15, 0.45, 0.45), outline=O)
        add("cyl", "rug", "#f2cc8f", loc=(0, 0.6, 0.006), size=2.2, depth=0.01, verts=48)
        add("cube", "frame1", "#3d405b", loc=(-0.9, 3.17, 2.3), scale=(0.45, 0.02, 0.33), outline=O)
        add("cube", "art1", "#81b29a", loc=(-0.9, 3.15, 2.3), scale=(0.38, 0.01, 0.26))
        add("cube", "frame2", "#3d405b", loc=(0.6, 3.17, 2.45), scale=(0.3, 0.02, 0.3), outline=O)
        add("cube", "art2", "#f4a261", loc=(0.6, 3.15, 2.45), scale=(0.24, 0.01, 0.24))
        add("cyl", "lamppole", "#3d405b", loc=(2.4, 2.6, 0.9), size=0.04, depth=1.8)
        add("cone", "shade", "#f6e7cb", loc=(2.4, 2.6, 1.9), size=0.35, r2=0.2, depth=0.4, outline=O)
        add("ico", "plant", "#4caf6e", loc=(-2.6, 2.6, 1.0), size=0.4, outline=O)
        add("cyl", "plantpot", "#e07a5f", loc=(-2.6, 2.6, 0.45), size=0.22, depth=0.5, outline=O)
    lights()


# ------------------------------------------------------------------ characters
class Toon:
    def __init__(self, c, x):
        self.c = c
        self.id = c["id"]
        self.home = x
        body = c.get("body", "bean")
        sx, sz = {"bean": (1.0, 1.0), "round": (1.12, 0.82), "tall": (0.85, 1.18), "small": (0.8, 0.72)}.get(body, (1.0, 1.0))
        self.h = sz
        self.tz, self.head_z, self.bz, self.mouth_w = 0.35, 1.25 * sz, 0.22, 0.11
        col = c.get("color", "#6cc3ff")
        O = 0.018
        self.root = empty(f"{self.id}_root", (x, 0, 0))
        self.bob = empty(f"{self.id}_bob", (0, 0, 0), self.root)
        self.tilt = empty(f"{self.id}_tilt", (0, 0, 0.35), self.bob)  # pivot near hips
        T = self.tilt
        z = lambda v: v * sz - 0.35  # height relative to tilt pivot
        self.body = add("sphere", f"{self.id}_body", col, loc=(0, 0, z(0.98)), scale=(0.5 * sx, 0.44 * sx, 0.68 * sz),
                        parent=T, outline=O)
        belly = c.get("belly")
        if belly:
            add("sphere", f"{self.id}_belly", belly, loc=(0, -0.2 * sx, z(0.78)), scale=(0.34 * sx, 0.26 * sx, 0.38 * sz), parent=T)
        # face
        self.face = empty(f"{self.id}_face", (0, 0, z(1.22)), T)
        F = self.face
        ex = 0.16 * sx
        ey = -0.42 * sx
        self.eyes = []
        self.pupils = []
        for s in (-1, 1):
            ep = empty(f"{self.id}_eye{s}", (s * ex, ey, 0.04), F)
            add("sphere", f"{self.id}_eyew{s}", "#ffffff", loc=(0, 0, 0), scale=(0.115, 0.07, 0.14), parent=ep, mat=flat("#ffffff"),
                outline=0.012)
            pu = add("sphere", f"{self.id}_pup{s}", "#111111", loc=(0, -0.06, -0.01), scale=(0.055, 0.03, 0.07), parent=ep,
                     mat=flat("#14141a"))
            add("sphere", f"{self.id}_glint{s}", "#ffffff", loc=(0.02, -0.085, 0.025), scale=(0.016, 0.01, 0.02), parent=ep,
                mat=flat("#ffffff", 1.5))
            self.eyes.append(ep)
            self.pupils.append(pu)
        self.brows = []
        for s in (-1, 1):
            b = add("cube", f"{self.id}_brow{s}", "#2a2a33", loc=(s * ex, ey - 0.03, 0.22), scale=(0.08, 0.015, 0.018), parent=F,
                    mat=flat("#2a2a33"))
            self.brows.append(b)
        self.mouth = add("sphere", f"{self.id}_mouth", "#3a1020", loc=(0, ey - 0.03, -0.2), scale=(0.11, 0.03, 0.02), parent=F,
                         mat=flat("#4a1426"))
        add("sphere", f"{self.id}_tongue", "#ff7a8a", loc=(0, 0.004, -0.4), scale=(0.6, 0.5, 0.45), parent=self.mouth,
            mat=flat("#ff8a99"))
        for s in (-1, 1):
            add("sphere", f"{self.id}_cheek{s}", "#ff9aa8", loc=(s * 0.27 * sx, ey + 0.06, -0.12), scale=(0.06, 0.02, 0.035), parent=F,
                mat=flat("#ffa3b1"))
        # arms
        self.arms = {}
        for s in (-1, 1):
            sh = empty(f"{self.id}_sh{s}", (s * 0.47 * sx, 0, z(1.05)), T)
            add("cyl", f"{self.id}_arm{s}", col, loc=(0, 0, -0.26), size=0.07, depth=0.5, parent=sh, outline=O)
            add("sphere", f"{self.id}_hand{s}", c.get("hands", "#ffffff"), loc=(0, 0, -0.53), size=0.1, parent=sh, outline=O)
            sh.rotation_euler = (0, D(-s * 12), 0)
            self.arms[s] = sh
        # legs (on bob so they stay planted when tilting)
        self.legs = {}
        for s in (-1, 1):
            hp = empty(f"{self.id}_hip{s}", (s * 0.18 * sx, 0, 0.42), self.bob)
            add("cyl", f"{self.id}_leg{s}", col, loc=(0, 0, -0.17), size=0.09, depth=0.36, parent=hp, outline=O)
            add("sphere", f"{self.id}_foot{s}", c.get("shoes", "#33334a"), loc=(0, -0.06, -0.38), scale=(0.13, 0.19, 0.08),
                parent=hp, outline=O)
            self.legs[s] = hp
        self.accessories(c, F, T, sx, sz, z)
        # idle bob driver
        dr = self.bob.driver_add("scale", 2).driver
        dr.type = "SCRIPTED"
        ph = RNG.uniform(0, 6)
        dr.expression = f"1+0.018*sin(frame/7+{ph:.2f})"
        dr2 = self.bob.driver_add("scale", 0).driver
        dr2.type = "SCRIPTED"
        dr2.expression = f"1-0.010*sin(frame/7+{ph:.2f})"

    def accessories(self, c, F, T, sx, sz, z):
        hat = c.get("hat", "none")
        hc = c.get("hat_color", "#2b2d42")
        top = z(1.62)
        if hat == "cap":
            add("sphere", f"{self.id}_cap", hc, loc=(0, 0, top - 0.03), scale=(0.4 * sx, 0.38 * sx, 0.16), parent=T, outline=0.015)
            add("cyl", f"{self.id}_brim", hc, loc=(0, -0.38 * sx, top - 0.06), scale=(0.28, 0.2, 1), size=1, depth=0.025, parent=T,
                outline=0.012)
        elif hat == "tophat":
            add("cyl", f"{self.id}_tb", hc, loc=(0, 0, top + 0.18), size=0.24, depth=0.45, parent=T, outline=0.015)
            add("cyl", f"{self.id}_tbr", hc, loc=(0, 0, top - 0.04), size=0.4, depth=0.03, parent=T, outline=0.012)
            add("cyl", f"{self.id}_tband", "#c0392b", loc=(0, 0, top + 0.02), size=0.245, depth=0.07, parent=T)
        elif hat == "beanie":
            add("sphere", f"{self.id}_bn", hc, loc=(0, 0, top - 0.05), scale=(0.42 * sx, 0.4 * sx, 0.26), parent=T, outline=0.015)
            add("sphere", f"{self.id}_pom", "#ffffff", loc=(0, 0, top + 0.22), size=0.09, parent=T, outline=0.012)
        elif hat == "bow":
            for s in (-1, 1):
                add("cone", f"{self.id}_bow{s}", hc, loc=(0.18 * s + 0.1, -0.1, top - 0.02), rot=(0, 90 * s, 0), size=0.12,
                    depth=0.2, parent=T, outline=0.012)
        elif hat == "hair":
            for i, a in enumerate((-25, 0, 25)):
                add("cone", f"{self.id}_hair{i}", hc, loc=(math.sin(D(a)) * 0.15, 0, top + 0.04), rot=(0, a, 0), size=0.09,
                    depth=0.3, parent=T, outline=0.012)
        if c.get("glasses"):
            for s in (-1, 1):
                add("torus", f"{self.id}_gl{s}", "#111111", loc=(s * 0.16 * sx, -0.47 * sx, 0.04), rot=(90, 0, 0), size=0.13,
                    minor=0.018, parent=F, mat=flat("#1a1a22"))
            add("cube", f"{self.id}_glb", "#111111", loc=(0, -0.48 * sx, 0.06), scale=(0.04, 0.01, 0.012), parent=F, mat=flat("#1a1a22"))
        if c.get("tie"):
            add("cone", f"{self.id}_tie", c["tie"], loc=(0, -0.43 * sx, z(0.95)), rot=(180, 0, 0), size=0.07, depth=0.3, parent=T,
                outline=0.01)


# ------------------------------------------------------------------ animation helpers
def arm(t, s, f, ry=None, rx=None):
    a = t.arms[s]
    if rx is not None:
        keyi(a, "rotation_euler", 0, f, D(rx))
    if ry is not None:
        keyi(a, "rotation_euler", 1, f, D(-s * ry))


def rest_arms(t, f):
    for s in (-1, 1):
        arm(t, s, f, ry=12, rx=0)
        elbow(t, s, f, 0, 0)


def elbow(t, s, f, bend=0.0, side=0.0):
    """Extra elbow bend on top of the automatic one (stick figures only). bend: forearm forward/up, side: toward the body."""
    el = getattr(t, "elbows", None)
    if not el:
        return
    keyi(el[s], "rotation_euler", 0, f, D(-bend))
    keyi(el[s], "rotation_euler", 1, f, D(s * side))


def brows(t, f, mode):
    if getattr(t, "stick", False):  # stick faces key their own brows (FACES in stick.py)
        return
    for s, b in zip((-1, 1), t.brows):
        if mode == "angry":  # inner ends down (checked on a render: the old signs were swapped)
            keyi(b, "rotation_euler", 1, f, D(-s * 22))
            keyi(b, "location", 2, f, t.bz - 0.03)
        elif mode == "sad":
            keyi(b, "rotation_euler", 1, f, D(s * 20))  # inner ends up
            keyi(b, "location", 2, f, t.bz)
        elif mode == "up":
            keyi(b, "rotation_euler", 1, f, 0)
            keyi(b, "location", 2, f, t.bz + 0.06)
        else:
            keyi(b, "rotation_euler", 1, f, 0)
            keyi(b, "location", 2, f, t.bz)


def eyes_scale(t, f, sz):
    if getattr(t, "stick", False):  # stick faces show laugh and surprise with their own eyes
        return
    for e in t.eyes:
        keyi(e, "scale", 0, f, sz if sz > 1 else 1)
        keyi(e, "scale", 2, f, sz)


def look(t, f, dx, dz=0.0):
    for p in t.pupils:
        keyi(p, "location", 0, f, dx)
        keyi(p, "location", 2, f, -0.01 + dz)


def act(t, action, f0, f1, other_x, mark):
    """Key one action on toon t over frames f0..f1. other_x = x of the one being talked to."""
    L = max(8, f1 - f0)
    side = 1 if other_x > t.home else -1  # arm on the side facing the other character
    T = t.tilt
    if action == "wave":
        arm(t, side, f0, ry=12)
        for i, f in enumerate(range(f0 + 4, f0 + min(L, 40), 6)):
            arm(t, side, f, ry=150 + (12 if i % 2 else -12))
        arm(t, side, min(f1, f0 + 46), ry=12)
    elif action == "point":
        arm(t, side, f0, ry=12, rx=0)
        arm(t, side, f0 + 5, ry=88, rx=-10)
        arm(t, side, f1 - 4, ry=88, rx=-10)
        arm(t, side, f1, ry=12, rx=0)
    elif action == "shrug":
        brows(t, f0, "none")
        for s in (-1, 1):
            arm(t, s, f0, ry=12, rx=0)
            arm(t, s, f0 + 6, ry=55, rx=-35)
            arm(t, s, f0 + min(L - 2, 30), ry=55, rx=-35)
            arm(t, s, f0 + min(L, 38), ry=12, rx=0)
        brows(t, f0 + 6, "up")
        brows(t, f0 + min(L, 38), "none")
        keyi(T, "location", 2, f0, t.tz)
        keyi(T, "location", 2, f0 + 6, t.tz + 0.07)
        keyi(T, "location", 2, f0 + min(L, 38), t.tz)
    elif action in ("jump", "surprised"):
        h = 0.7 if action == "jump" else 0.35
        keyi(t.root, "location", 2, f0, 0)
        keyi(T, "scale", 2, f0, 1)
        keyi(T, "scale", 2, f0 + 3, 0.82)
        keyi(t.root, "location", 2, f0 + 4, 0)
        keyi(T, "scale", 2, f0 + 6, 1.12)
        keyi(t.root, "location", 2, f0 + 11, h)
        keyi(T, "scale", 2, f0 + 12, 1.0)
        keyi(t.root, "location", 2, f0 + 18, 0)
        if action == "jump":
            dust(mark, f0 + 18, big=True)
        keyi(T, "scale", 2, f0 + 19, 0.86)
        keyi(T, "scale", 2, f0 + 23, 1.0)
        if action == "surprised":
            eyes_scale(t, f0, 1)
            eyes_scale(t, f0 + 3, 1.35)
            eyes_scale(t, f1, 1.2)
            eyes_scale(t, f1 + 6, 1)
            brows(t, f0 + 3, "up")
            brows(t, f1 + 6, "none")
            for s in (-1, 1):
                arm(t, s, f0, ry=12)
                arm(t, s, f0 + 5, ry=130)
                arm(t, s, f0 + min(L, 30), ry=130)
                arm(t, s, f0 + min(L, 30) + 8, ry=12)
        else:
            for s in (-1, 1):
                arm(t, s, f0 + 4, ry=12)
                arm(t, s, f0 + 10, ry=150)
                arm(t, s, f0 + 20, ry=12)
    elif action == "laugh":
        keyi(T, "rotation_euler", 0, f0, 0)
        for i, f in enumerate(range(f0 + 3, f1, 4)):
            keyi(T, "rotation_euler", 0, f, D(8 if i % 2 else 3))
        keyi(T, "rotation_euler", 0, f1, 0)
        eyes_scale(t, f0, 1)
        eyes_scale(t, f0 + 3, 0.35)
        eyes_scale(t, f1, 0.35)
        eyes_scale(t, f1 + 4, 1)
        for s in (-1, 1):
            arm(t, s, f0, ry=12, rx=0)
            arm(t, s, f0 + 5, ry=20, rx=-55)
            arm(t, s, f1, ry=20, rx=-55)
            arm(t, s, f1 + 6, ry=12, rx=0)
    elif action == "angry":
        brows(t, f0, "none")
        brows(t, f0 + 4, "angry")
        brows(t, f1 + 8, "none")
        keyi(t.root, "location", 0, f0, mark)
        for i, f in enumerate(range(f0 + 2, f0 + min(L, 24), 2)):
            keyi(t.root, "location", 0, f, mark + (0.03 if i % 2 else -0.03))
        keyi(t.root, "location", 0, f0 + min(L, 24) + 1, mark)
        for s in (-1, 1):
            arm(t, s, f0, ry=12)
            arm(t, s, f0 + 4, ry=30, rx=-20)
            arm(t, s, f1, ry=30, rx=-20)
            arm(t, s, f1 + 6, ry=12, rx=0)
    elif action == "sad":
        keyi(T, "rotation_euler", 0, f0, 0)
        keyi(T, "rotation_euler", 0, f0 + 8, D(-10))
        keyi(T, "rotation_euler", 0, f1, D(-10))
        keyi(T, "rotation_euler", 0, f1 + 8, 0)
        brows(t, f0, "none")
        brows(t, f0 + 6, "sad")
        brows(t, f1 + 8, "none")
        look(t, f0, 0, 0)
        look(t, f0 + 6, 0, -0.03)
        look(t, f1 + 8, 0, 0)
        for s in (-1, 1):
            arm(t, s, f0, ry=12)
            arm(t, s, f0 + 8, ry=4)
            arm(t, s, f1 + 8, ry=12)
    elif action == "facepalm":
        s = side
        el = bool(getattr(t, "elbows", None))  # stick: angles solved for the hand on the face
        ry, rx = (20, -135) if el else (-18, -135)
        arm(t, s, f0, ry=12, rx=0)
        elbow(t, s, f0, 0, 0)
        arm(t, s, f0 + 6, ry=ry, rx=rx)
        elbow(t, s, f0 + 6, -50, 0)
        arm(t, s, f1, ry=ry, rx=rx)
        elbow(t, s, f1, -50, 0)
        arm(t, s, f1 + 6, ry=12, rx=0)
        elbow(t, s, f1 + 6, 0, 0)
        keyi(T, "rotation_euler", 0, f0, 0)
        keyi(T, "rotation_euler", 0, f0 + 7, D(-8))
        keyi(T, "rotation_euler", 0, f1, D(-8))
        keyi(T, "rotation_euler", 0, f1 + 6, 0)
    elif action == "think":
        s = side
        el = bool(getattr(t, "elbows", None))  # stick: hand under the chin
        ry, rx = (35, -75) if el else (-10, -120)
        arm(t, s, f0, ry=12, rx=0)
        elbow(t, s, f0, 0, 0)
        arm(t, s, f0 + 7, ry=ry, rx=rx)
        elbow(t, s, f0 + 7, 60, 30)
        arm(t, s, f1, ry=ry, rx=rx)
        elbow(t, s, f1, 60, 30)
        arm(t, s, f1 + 6, ry=12, rx=0)
        elbow(t, s, f1 + 6, 0, 0)
        look(t, f0, 0, 0)
        look(t, f0 + 6, 0.025 * side, 0.035)
        look(t, f1 + 6, 0, 0)
    elif action == "dance":
        for i, f in enumerate(range(f0, f1, 7)):
            up = i % 2
            arm(t, 1, f, ry=150 if up else 40)
            arm(t, -1, f, ry=40 if up else 150)
            keyi(t.root, "rotation_euler", 2, f, D(12 if up else -12))
            keyi(t.root, "location", 2, f, 0.12 if up else 0)
        rest_arms(t, f1 + 4)
        keyi(t.root, "rotation_euler", 2, f1 + 4, 0)
        keyi(t.root, "location", 2, f1 + 4, 0)
    elif action == "nod":
        hp = getattr(t, "headp", None) or T
        keyi(hp, "rotation_euler", 0, f0, 0)
        for i, f in enumerate(range(f0 + 4, f0 + min(L, 28), 6)):
            keyi(hp, "rotation_euler", 0, f, D(14 if i % 2 == 0 else -3))
        keyi(hp, "rotation_euler", 0, f0 + min(L, 28) + 3, 0)
    elif action == "salute":
        s = -1  # right hand
        arm(t, s, f0, ry=12, rx=0)
        elbow(t, s, f0, 0, 0)
        arm(t, s, f0 + 7, ry=-15, rx=-150)  # stick angles solved for the hand at the brow
        elbow(t, s, f0 + 7, -50, 60)
        arm(t, s, max(f0 + 8, f1 - 6), ry=-15, rx=-150)
        elbow(t, s, max(f0 + 8, f1 - 6), -50, 60)
        arm(t, s, f1, ry=12, rx=0)
        elbow(t, s, f1, 0, 0)
    elif action == "clap":
        for s in (-1, 1):
            arm(t, s, f0, ry=12, rx=0)
            elbow(t, s, f0, 0, 0)
            elbow(t, s, f0 + 5, 25, 30)
            for i, f in enumerate(range(f0 + 5, f0 + min(L, 40), 4)):
                arm(t, s, f, ry=-6 if i % 2 else 8, rx=-62)
            arm(t, s, f0 + min(L, 40) + 4, ry=12, rx=0)
            elbow(t, s, f0 + min(L, 40) + 4, 0, 0)
    elif action == "cross_arms":
        for s in (-1, 1):
            arm(t, s, f0, ry=12, rx=0)
            elbow(t, s, f0, 0, 0)
            rx = -55 if s > 0 else -47  # one forearm over the other
            arm(t, s, f0 + 7, ry=0, rx=rx)
            elbow(t, s, f0 + 7, 10, 80)
            arm(t, s, max(f0 + 8, f1 - 4), ry=0, rx=rx)
            elbow(t, s, max(f0 + 8, f1 - 4), 10, 80)
            arm(t, s, f1 + 4, ry=12, rx=0)
            elbow(t, s, f1 + 4, 0, 0)
    elif action == "talk":
        s = side
        arm(t, s, f0, ry=12, rx=0)
        arm(t, s, f0 + 6, ry=35, rx=-40)
        if L > 30:
            arm(t, s, f0 + L // 2, ry=28, rx=-25)
            arm(t, -s, f0 + L // 2, ry=12, rx=0)
            arm(t, -s, f0 + L // 2 + 6, ry=32, rx=-35)
            arm(t, -s, f1, ry=12, rx=0)
        arm(t, s, f1, ry=12, rx=0)


_dust_n = [0]


def dust(x, f, big=False, y=0.0):
    """v3 F4: a small puff of dust at the feet (walk steps, jump landings)."""
    if not SC.get("living", True) or f < 2 or f > N:
        return
    _dust_n[0] += 1
    mat = toon(SC.get("dust") or "#d8cfc0")
    n, r = (5, 0.13) if big else (3, 0.08)
    for i in range(n):
        a = (i / n) * math.pi + (0.3 if _dust_n[0] % 2 else 0)
        dx, dy = math.cos(a) * (1.0 if big else 0.6), -math.sin(a) * 0.4
        b = world.ball(f"dust{_dust_n[0]}_{i}", mat, (x, y, 0.04), r, outline=0, sub=1)
        for fr, u, k in ((f - 1, 0, 0), (f, 0.05, 0.6), (f + 5, 0.5, 1.0), (f + 14, 1.0, 0)):
            b.scale = (k, k, k * 0.8)
            b.location = (x + dx * 0.35 * u, y + dy * 0.35 * u, 0.04 + 0.12 * u)
            b.keyframe_insert("scale", frame=fr)
            b.keyframe_insert("location", frame=fr)


def walk(t, x0, x1, f0, f1):
    # pin legs and arms just before the walk, or the keys ease across the whole sketch and the legs
    # drift into the walk pose long before it starts
    for s in (-1, 1):
        keyi(t.legs[s], "rotation_euler", 0, max(1, f0 - 2), 0)
        for idx in (0, 1):
            hold(t.arms[s], "rotation_euler", idx, f0 - 2)
    keyi(t.root, "location", 0, f0, x0)
    keyi(t.root, "location", 0, f1, x1)
    face = 90 if x1 > x0 else -90
    keyi(t.root, "rotation_euler", 2, f0 - 1, D(face))
    keyi(t.root, "rotation_euler", 2, f1, D(face))
    keyi(t.root, "rotation_euler", 2, f1 + 5, 0)
    for i, f in enumerate(range(f0, f1 + 1, 5)):
        a = 28 if i % 2 else -28
        for s in (-1, 1):
            keyi(t.legs[s], "rotation_euler", 0, f, D(a * s))
            arm(t, s, f, ry=12, rx=-a * s * 0.8)
        keyi(t.root, "location", 2, f, 0.06 if i % 2 else 0)
        if i % 2 == 0 and i:
            dust(x0 + (x1 - x0) * (f - f0) / max(1, f1 - f0), f)
    for s in (-1, 1):
        keyi(t.legs[s], "rotation_euler", 0, f1 + 2, 0)
    rest_arms(t, f1 + 3)
    keyi(t.root, "location", 2, f1 + 2, 0)


def blinks(t, busy=()):
    """busy: (start, end) frame ranges where an action animates the eyes (laugh, surprised); no blink there."""
    f = RNG.randint(20, 70)
    while f < N - 6:
        if not any(a - 4 <= f <= b for a, b in busy):
            for e in t.eyes:
                keyi(e, "scale", 2, f, 1)
                keyi(e, "scale", 2, f + 2, 0.08)
                keyi(e, "scale", 2, f + 4, 1)
        f += RNG.randint(60, 130)


def _curves(o):
    ad = o.animation_data
    if not ad or not ad.action:
        return []
    try:
        return list(ad.action.fcurves)
    except AttributeError:  # Blender 5 layered actions
        return [fc for layer in ad.action.layers for strip in layer.strips for bag in strip.channelbags for fc in bag.fcurves]


def _fcurve(o, path, idx):
    for fc in _curves(o):
        if fc.data_path == path and fc.array_index == idx:
            return fc
    return None


def hold(o, path, idx, f):
    """Key the value the channel already has at frame f, so the next change starts there instead of drifting
    across the whole previous line."""
    if f < 2:
        return
    fc = _fcurve(o, path, idx)
    if fc is not None:
        keyi(o, path, idx, f, fc.evaluate(f))


def lipsync(t, segs):
    m = t.mouth
    base = getattr(t, "mouth_base", 0.02)
    amp = getattr(t, "mouth_amp", 0.11)
    w = t.mouth_w
    if hasattr(t, "speak"):  # stick: the lip-sync mouth shows only while speaking
        t.speak(segs)
    keyi(m, "scale", 2, 1, base)
    keyi(m, "scale", 0, 1, w)
    for f0, env in segs:
        keyi(m, "scale", 2, max(1, f0 - 1), base)
        for i, v in enumerate(env):
            f = f0 + i
            keyi(m, "scale", 2, f, base + amp * v)
            keyi(m, "scale", 0, f, w * (1 - 0.23 * v))
        keyi(m, "scale", 2, f0 + len(env) + 1, base)
        keyi(m, "scale", 0, f0 + len(env) + 1, w)


# ------------------------------------------------------------------ camera
def camera_setup():
    cd = bpy.data.cameras.new("cam")
    cd.lens = 32
    cam = bpy.data.objects.new("cam", cd)
    link(cam)
    tgt = empty("cam_target", (0, 0, 1.0))
    con = cam.constraints.new("TRACK_TO")
    con.target = tgt
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    bpy.context.scene.camera = cam
    if LIT:
        cd.dof.use_dof = True
        cd.dof.focus_object = tgt
        cd.dof.aperture_blades = 6
    return cam, tgt


def key_fstop(cam, kind, f):
    if not LIT:
        return
    cam.data.dof.aperture_fstop = FSTOP.get(kind, 2.8)
    cam.data.dof.keyframe_insert("aperture_fstop", frame=f)


def step_fstop(cam):
    """f-stop changes on the cut, not across the shot."""
    for fc in _curves(cam.data):
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT"


# v3 F4: every shot is a path p(u) -> (camera, target), u = 0..1 along the shot. The path is sampled every
# 2 frames with an ease-in-out, so moves start and stop softly and orbits are real arcs; cuts stay hard.
SHOTS = ("wide", "medium", "close", "over", "low", "push", "pull", "orbit", "high", "two", "face", "drift", "rise")


def _lerp(a, b, u):
    return tuple(a[j] + (b[j] - a[j]) * u for j in range(3))


def _line(ca, cb, ta, tb):
    return lambda u: (_lerp(ca, cb, u), _lerp(ta, tb, u))


def shot_path(kind, sx, others, toons, hz=1.25, turn=1):
    """Return p(u) -> (cam_loc, target_loc). hz = speaker's head height; turn = orbit direction when the
    speaker stands in the middle."""
    xs = [t.home for t in toons] or [0]
    cx = (min(xs) + max(xs)) / 2
    span = max(xs) - min(xs)
    k = hz / 1.25
    if kind == "close":
        return _line((sx * 0.85, -2.7, hz + 0.2), (sx * 0.85, -2.35, hz + 0.17), (sx, 0, hz), (sx, 0, hz))
    if kind == "medium":
        return _line((sx * 0.6, -3.6, 1.4 * k), (sx * 0.6, -3.3, 1.38 * k), (sx, 0, 1.05 * k), (sx, 0, 1.08 * k))
    if kind == "over":
        ox = others[0] if others else sx - 1.5
        return _line((ox + (ox - sx) * 0.35, -1.9, 1.6 * k), (ox + (ox - sx) * 0.3, -1.75, 1.6 * k), (sx, 0, 1.2 * k), (sx, 0, 1.2 * k))
    if kind == "low":
        return _line((sx * 0.5, -2.6, 0.45), (sx * 0.5, -2.4, 0.5), (sx, 0, 1.2 * k), (sx, 0, 1.25 * k))
    if kind == "push":  # slow push-in from a medium to a close-up
        return _line((sx * 0.6, -4.1, 1.42 * k), (sx * 0.85, -2.25, hz + 0.15), (sx, 0, 1.05 * k), (sx, 0, hz - 0.02))
    if kind == "pull":  # starts on the face and pulls back to show the scene
        return _line((sx * 0.85, -2.3, hz + 0.15), (sx * 0.4 + cx * 0.3, -5.2 - span * 0.3, 1.6 * k), (sx, 0, hz), (sx * 0.7 + cx * 0.3, 0.3, 1.05 * k))
    if kind == "high":  # looking down: small, sad, tired
        return _line((sx * 0.6, -3.1, 2.75 * k), (sx * 0.6, -2.85, 2.6 * k), (sx, 0, 0.95 * k), (sx, 0, 1.0 * k))
    if kind == "face":  # extreme close-up of the head
        return _line((sx * 0.92, -1.75, hz + 0.06), (sx * 0.92, -1.6, hz + 0.05), (sx, 0, hz + 0.02), (sx, 0, hz + 0.02))
    if kind == "two":  # speaker and the nearest listener in one frame
        ox = min(others, key=lambda x: abs(x - sx)) if others else sx - 1.5
        m = (sx + ox) / 2
        d = 3.3 + abs(sx - ox) * 0.75
        return _line((m - (sx - m) * 0.25, -d, 1.45 * k), (m - (sx - m) * 0.3, -d + 0.3, 1.42 * k),
                     (m + (sx - m) * 0.15, 0, 1.05 * k), (m + (sx - m) * 0.15, 0, 1.08 * k))
    if kind == "orbit":  # arc around the speaker, swinging toward the middle of the set
        R, h, c = 3.1, 1.35 * k, (sx, 0, hz - 0.12)
        a0 = math.atan2(sx * 0.6 - sx, R)
        sweep = D(32) * (-1 if sx > 0.3 else (1 if sx < -0.3 else turn))

        def orbit(u):
            a = a0 + sweep * u
            x = max(-5.5, min(5.5, sx + R * math.sin(a)))
            return (x, -R * math.cos(a), h - 0.08 * u), c
        return orbit
    d = 5.0 + span * 0.62
    hm = sum(t.head_z for t in toons) / max(1, len(toons)) / 1.25
    if kind == "drift":  # v3 F7: slow sideways dolly across the whole set (narrator over the world)
        s = turn * (1.6 + span * 0.3)
        return _line((cx - s, -d - 0.6, 1.9 * hm), (cx + s, -d - 0.3, 1.8 * hm), (cx - s * 0.4, 0.8, 1.2 * hm), (cx + s * 0.4, 0.8, 1.25 * hm))
    if kind == "rise":  # v3 F7: crane up from low to high, revealing the set (story openers)
        return _line((cx + turn * 0.8, -d + 1.2, 0.6), (cx + turn * 0.3, -d - 1.2, 3.6 * hm), (cx, 0.8, 1.6 * hm), (cx, 0.4, 0.9 * hm))
    # wide (v3 F2: wider and a little higher, so the cast stands in the lower half and the world shows above)
    return _line((cx, -d, 1.75 * hm), (cx, -d + 0.45, 1.72 * hm), (cx, 0.6, 1.3 * hm), (cx, 0.6, 1.32 * hm))


def ease(u):
    return 0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, u)))


def key_shot(cam, tgt, f0, f1, path, eased=True):
    f1 = max(f0 + 1, f1)
    frames = list(range(f0, f1, 2)) + [f1]
    for f in frames:
        u = (f - f0) / (f1 - f0)
        c, t = path(ease(u) if eased else u)
        cam.location = c
        cam.keyframe_insert("location", frame=f)
        tgt.location = t
        tgt.keyframe_insert("location", frame=f)


def auto_shot(i, action, face, prev, has_others, n_beats):
    """Pick a shot for a beat with camera 'auto': the hook pushes in, actions and faces pick their angle,
    and talk cycles through angles so the same shot never comes twice in a row."""
    want = []
    if i == 0:
        want = ["push"]
    elif action in ("walk_in", "walk_out", "dance", "jump"):
        want = ["wide", "medium"]
    elif action in ("facepalm", "think"):  # the gesture is the joke: keep the face and hands in frame
        want = ["close", "medium"]
    elif action == "surprised" or face in ("surprised", "scared"):
        want = ["push", "face"]
    elif action == "angry" or face == "angry":
        want = ["low", "push"]
    elif action == "sad" or face in ("sad", "tired"):
        want = ["high", "pull"]
    elif face == "smug":
        want = ["face", "close"]
    elif action in ("laugh", "clap"):
        want = ["two", "medium"] if has_others else ["medium"]
    elif i == n_beats - 1:
        want = ["pull", "wide"]
    cycle = ["close", "over", "orbit", "medium", "two", "close", "push"] if has_others else ["close", "orbit", "medium", "push"]
    want += cycle[i % len(cycle):] + cycle[:i % len(cycle)]
    for kind in want:
        if kind != prev and (has_others or kind not in ("over", "two")):
            return kind
    return "medium"


SPLIT = {"push": "close", "pull": "medium", "close": "medium", "medium": "close", "over": "close", "two": "close",
         "orbit": "close", "low": "medium", "high": "close", "face": "medium", "wide": "medium", "drift": "wide", "rise": "wide"}


def above_liquid(path, g0, g1):
    """v3 F8: during a flood the camera stays above the liquid (and looks a little higher)"""
    lv = max([lv for (a, b, lv) in fx_blender.FLOODS if a <= g1 and b >= g0] or [0])
    if not lv:
        return path

    def p(u):
        c, t = path(u)
        return (c[0], c[1], max(c[2], lv + 0.45)), (t[0], t[1], max(t[2], lv + 0.25))
    return p


def shake(cam, tgt, spans, amount=1.0):
    """Hand-held feel: a small noise on the camera all the time, stronger on the given (f0, f1) spans."""
    if amount <= 0:
        return
    for o, base in ((tgt, 0.010), (cam, 0.008)):
        for idx in (0, 2):
            fc = _fcurve(o, "location", idx)
            if fc is None:
                continue
            m = fc.modifiers.new("NOISE")
            m.scale, m.strength, m.phase, m.depth = 22.0, base * amount, 7.0 * (idx + 1) + (3 if o is cam else 0), 1
            for j, (f0, f1) in enumerate(spans):
                m = fc.modifiers.new("NOISE")
                m.scale, m.strength, m.phase, m.depth = 3.5, base * 3.2 * amount, 31.0 + j * 5 + idx, 0
                m.use_restricted_range = True
                m.frame_start, m.frame_end = f0, f1
                m.blend_in, m.blend_out = 2, min(10, max(2, (f1 - f0) // 2))


def linearize():
    for o in bpy.data.objects:
        ad = o.animation_data
        if not ad or not ad.action:
            continue
        try:
            curves = ad.action.fcurves
        except AttributeError:  # Blender 5 layered actions
            curves = []
            for layer in ad.action.layers:
                for strip in layer.strips:
                    for bag in strip.channelbags:
                        curves.extend(bag.fcurves)
        for fc in curves:
            if fc.data_path == "hide_render":  # stick faces: parts switch on the frame, no easing
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"
                continue
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"
                kp.easing = "AUTO"
            if o.name == "cam" or o.name == "cam_target":
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"


import figure  # noqa: E402
import stick  # noqa: E402

figure.bind(toon=toon, flat=flat, empty=empty, outline_mat=outline_mat, link=link, RNG=RNG)
stick.bind(toon=toon, flat=flat, empty=empty, link=link, RNG=RNG, paint=paint, emit=emit, keyi=keyi, LIT=LIT)
import world  # noqa: E402

world.bind(mesh_obj=mesh_obj, toon=toon, flat=flat, empty=empty, outline_mat=outline_mat, hexrgb=hexrgb, MATS=MATS, LIT=LIT)
import fx_blender  # noqa: E402

fx_blender.bind(world=world, toon=toon, flat=flat, dust=dust, N=N, FPS=FPS, RNG=RNG, SET=SC.get("set"))


def make_char(c, x):
    if c.get("stick"):
        return stick.Stick(c, x)
    return figure.Figure(c, x) if c.get("design") else Toon(c, x)


def beat_face(b):
    """(face, transient) for a beat: the beat's own face, else the action's face."""
    if b.get("face") in stick.FACES:
        return b["face"], False
    f = stick.ACTION_FACE.get(b.get("action") or "talk")
    return (f or "neutral"), f in stick.TRANSIENT


FIG_BROWS = {"angry": "angry", "sad": "sad", "scared": "sad", "embarrassed": "sad", "surprised": "up", "confused": "up"}


def sheet():
    """Character sheet for review: front, three-quarter and face close-up as separate JPGs."""
    s = bpy.context.scene
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 720, 1080, 100
    add("plane", "floor", "#d9dee6", size=40, smooth=False)
    add("plane", "wall", "#eef1f6", loc=(0, 2.5, 6), rot=(90, 0, 0), size=40, smooth=False)
    lights()
    t = make_char(SC["cast"][0], 0)
    rest_arms(t, 1)
    brows(t, 1, "none")
    look(t, 1, 0, 0)
    if t.mouth:
        keyi(t.mouth, "scale", 0, 1, t.mouth_w)
    if hasattr(t, "finalize"):
        t.add_face(1, SC.get("face") or "neutral")
        t.finalize()
    cd = bpy.data.cameras.new("cam")
    cd.lens = 50
    cam = bpy.data.objects.new("cam", cd)
    link(cam)
    tgt = empty("cam_target", (0, 0, 1.0))
    con = cam.constraints.new("TRACK_TO")
    con.target = tgt
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    s.camera = cam
    hz = t.head_z
    top = getattr(t, "top_z", None) or hz + (t.hr[2] if hasattr(t, "hr") else 0.35)
    top += 0.18
    half = top * 0.56
    dist = half / math.tan(math.atan(18 / 50))
    views = [("front", 0, (0, -dist, top * 0.5), (0, 0, top * 0.48)),
             ("three", -38, (0, -dist, top * 0.5), (0, 0, top * 0.48)),
             ("face", -14, (0, -1.25, hz + 0.03), (0, 0, hz - 0.02))]
    s.frame_set(1)
    for name, rz, cl, tl in views:
        t.root.rotation_euler = (0, 0, D(rz))
        cam.location = cl
        tgt.location = tl
        s.render.filepath = os.path.join(WORK, name + ".jpg")
        bpy.ops.render.render(write_still=True)
        print("FRAME " + name, flush=True)
    print("BLENDER_DONE", flush=True)


# ------------------------------------------------------------------ main
def main():
    scene = reset()
    if SC.get("sheet"):
        return sheet()
    build_set(SC["set"])
    cast = SC["cast"]
    toons = {}
    for c in cast:
        toons[c["id"]] = make_char(c, c["x"])
    tl = list(toons.values())
    busy = {cid: [] for cid in toons}
    for b in SC["beats"]:
        if b.get("action") in ("laugh", "surprised") and b["who"] in busy:
            busy[b["who"]].append((b["f0"], b["f1"] + 8))
    for t in tl:
        blinks(t, busy.get(t.id, ()))
        rest_arms(t, 1)
        brows(t, 1, "none")
        look(t, 1, 0, 0)
    # off-screen start for characters who walk in on their first beat
    first = {}
    for b in SC["beats"]:
        first.setdefault(b["who"], b)
    for cid, b in first.items():
        if b.get("action") == "walk_in" and cid in toons:
            t = toons[cid]
            off = 3.6 if t.home > 0 else -3.6
            keyi(t.root, "location", 0, 1, off)
            keyi(t.root, "location", 0, max(1, b["f0"] - 1), off)
    cam, tgt = camera_setup()
    prev_shot, prev_kind, shake_spans = None, None, []
    # v3 F8 story events: things happen on the beat; on auto camera the first event of a beat leads the shot
    fxi = {}
    for i, b in enumerate(SC["beats"]):
        for ev in (b.get("fx") or [])[:3]:
            if not isinstance(ev, dict):
                continue
            try:
                r = fx_blender.run(ev, b["f0"], b["f1"])
            except Exception as err:  # an event error never stops the render
                print("FX_ERROR", ev.get("do"), err, flush=True)
                r = None
            if r:
                fxi.setdefault(i, r)
                if r.get("shake"):
                    shake_spans.append(r["shake"])
    lips = {cid: [] for cid in toons}
    for i, b in enumerate(SC["beats"]):
        who = toons.get(b["who"])
        f0, f1 = b["f0"], b["f1"]
        others = [t.home for t in tl if t is not who]
        if who:
            other_x = others[0] if others else who.home + 1
            a = b.get("action") or "talk"
            if a == "walk_in":
                off = 3.6 if who.home > 0 else -3.6
                walk(who, off, who.home, f0, f0 + min(36, max(12, (f1 - f0) // 2)))
            elif a == "walk_out":
                off = 3.8 if who.home > 0 else -3.8
                walk(who, who.home, off, f0 + 4, f1)
            elif a not in ("idle", "none"):
                act(who, a, f0, f1, other_x, who.home)
            # face: stick figures change their drawn face; designed/bean characters only move their brows
            face, transient = beat_face(b)
            if hasattr(who, "add_face"):
                who.add_face(f0, face, revert_at=(f1 + 6) if transient else None)
            elif b.get("face") in FIG_BROWS and a not in ("shrug", "surprised", "angry", "sad"):
                brows(who, f0 + 3, FIG_BROWS[b["face"]])
                brows(who, f1, "none")
            if b.get("env"):
                lips[who.id].append((b["s0"], b["env"]))
            # listeners look at the speaker and turn a little toward them; hold the old pose until just
            # before this line so heads and eyes turn in ~4 frames instead of drifting over the previous line
            for t in tl:
                for p in t.pupils:
                    hold(p, "location", 0, f0 - 4)
                    hold(p, "location", 2, f0 - 4)
                if a not in ("walk_in", "walk_out", "dance"):
                    hold(t.root, "rotation_euler", 2, f0 - 4)
            for t in tl:
                if t is who:
                    look(t, f0, 0.0)
                    continue
                d = 1 if who.home > t.home else -1
                look(t, f0, 0.025 * d)
                if a not in ("walk_in", "walk_out"):
                    keyi(t.root, "rotation_euler", 2, f0, D(14 * d))
            if a not in ("walk_in", "walk_out", "dance"):
                keyi(who.root, "rotation_euler", 2, f0, 0)
        # camera (v3 F4): the beat's shot or the auto shot list; a long auto line gets a cut half way
        bact = b.get("action") or "talk"
        sx = who.home if who else 0
        fs = f0 if i else 1
        auto = b.get("cam") not in SHOTS
        if auto and not who:  # v3 F7 narrator over the set: establishing moves, never the same twice in a row
            kind = next(k for k in (["rise"] if i == 0 else []) + ["drift", "wide", "rise", "drift"] if k != prev_kind)
        else:
            kind = auto_shot(i, bact, b.get("face") or "", prev_kind, bool(others), len(SC["beats"])) if auto else b["cam"]
        if auto and i in fxi:  # v3 F8: frame the event
            path = above_liquid(fx_blender.shot(fxi[i]["focus"], 1 if i % 2 else -1), fs, f1)
            key_shot(cam, tgt, fs, f1, path)
            key_fstop(cam, "wide", fs)
            prev_shot, prev_kind = (("fx", i), path), "wide"
            continue
        parts = [(fs, f1, kind)]
        if auto and f1 - fs > FPS * 3.6 and bact not in ("walk_in", "walk_out", "dance"):
            mid = (fs + f1) // 2
            parts = [(fs, mid, kind), (mid + 1, f1, SPLIT.get(kind, "medium"))]
        for g0, g1, kd in parts:
            if prev_shot and prev_shot[0] == (kd, sx):
                # same speaker, same shot: keep moving from where the camera is instead of jumping back
                (pc0, pt0), (pc1, pt1) = prev_shot[1](0), prev_shot[1](1)
                fwd = lambda p, q: tuple(q[j] + (q[j] - p[j]) * 0.5 for j in range(3))
                path = _line(pc1, fwd(pc0, pc1), pt1, fwd(pt0, pt1))
            else:
                path = shot_path(kd, sx, others, tl, who.head_z if who else 1.25, turn=1 if i % 2 else -1)
            path = above_liquid(path, g0, g1)
            key_shot(cam, tgt, g0, g1, path)
            key_fstop(cam, kd, g0)
            prev_shot, prev_kind = ((kd, sx), path), kd
        if bact in ("surprised", "angry", "jump") or b.get("face") in ("scared", "surprised", "angry"):
            shake_spans.append((fs, min(f1, fs + 24)))
    for cid, segs in lips.items():
        lipsync(toons[cid], segs)
    for t in tl:
        if hasattr(t, "finalize"):
            t.finalize()
    linearize()
    shake(cam, tgt, shake_spans, float(SC.get("shake", 1)))
    if DRAFT:
        draft_greys()
        cam.data.dof.use_dof = False
    elif LIT:
        step_fstop(cam)
    os.makedirs(os.path.join(WORK, "frames"), exist_ok=True)

    def post(sc, *a):
        print(f"FRAME {sc.frame_current}", flush=True)

    bpy.app.handlers.render_post.append(post)
    if SC.get("still"):
        scene.frame_set(max(1, min(N, int(SC["still"]))))
        scene.render.filepath = os.path.join(WORK, "still.jpg")
        bpy.ops.render.render(write_still=True)
    else:
        bpy.ops.render.render(animation=True)
    print("BLENDER_DONE", flush=True)


main()
