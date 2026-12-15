"""Worlds for the sketches (v3 F2): detailed sets and a prop kit, all built in code.

Imported by blender_scene.py, which calls bind(...) with its helpers, then build(name, info, props).
Coordinates: x = left/right, y = depth (+ is away from the camera), z = up. The cast stands on y = 0,
roughly x -3..3; the camera looks from -y. Keep the strip y -1.5..0.8 free so nothing blocks the cast.

Props can be placed by name from the job: "props": [{"name": "crate", "x": 2.4, "y": 1.4, "rot": 20,
"scale": 1.0, "color": "#hex"}]. See PROPS for the names.
"""
import math

import bpy
from mathutils import Matrix

D = math.radians
O = 0.018  # outline thickness for props


def bind(**kw):
    globals().update(kw)


# ------------------------------------------------------------------ building blocks
def _finish(o, mat, parent, loc, rot, bevel=0.0, outline=O, smooth=False):
    o.data.materials.append(mat)
    if smooth:
        for p in o.data.polygons:
            p.use_smooth = True
    if bevel:
        b = o.modifiers.new("bv", "BEVEL")
        b.width = bevel
        b.segments = 2
        b.limit_method = "ANGLE"
    if outline and LIT is not None:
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
    o.rotation_euler = [D(a) for a in rot]
    return o


def _m(color):
    return color if isinstance(color, bpy.types.Material) else toon(color)


def box(name, color, loc, dims, parent=None, rot=(0, 0, 0), bevel=0.02, outline=O):
    """Box with its full size dims (x, y, z) centred on loc; the size is in the mesh, so outlines stay even."""
    o = mesh_obj("cube", name, 1.0)
    o.data.transform(Matrix.Diagonal((dims[0], dims[1], dims[2], 1)))
    return _finish(o, _m(color), parent, loc, rot, bevel=bevel if min(dims) > bevel * 3 else 0, outline=outline)


def cyl(name, color, loc, r, h, parent=None, rot=(0, 0, 0), verts=20, r2=None, outline=O, bevel=0.0):
    """Cylinder (or cone when r2 is given) of height h standing on loc (loc is the bottom centre)."""
    if r2 is None:
        o = mesh_obj("cyl", name, r, depth=h, verts=verts)
    else:
        o = mesh_obj("cone", name, r, r2=r2, depth=h, verts=verts)
    o.data.transform(Matrix.Translation((0, 0, h / 2)))
    return _finish(o, _m(color), parent, loc, rot, outline=outline, smooth=True, bevel=bevel)


def ball(name, color, loc, r, parent=None, sc=(1, 1, 1), outline=O, sub=2, ico=False):
    o = mesh_obj("ico", name, r, sub=sub) if ico else mesh_obj("sphere", name, r, seg=24, rings=12)
    o.data.transform(Matrix.Diagonal((sc[0], sc[1], sc[2], 1)))
    return _finish(o, _m(color), parent, loc, (0, 0, 0), outline=outline, smooth=not ico)


def plane(name, mat, loc, size, rot=(0, 0, 0), parent=None, sc=(1, 1)):
    o = mesh_obj("plane", name, size)
    o.data.transform(Matrix.Diagonal((sc[0], sc[1], 1, 1)))
    return _finish(o, _m(mat), parent, loc, rot, outline=0)


def glow(color, s=1.25):
    return flat(color, s)


def tex(key, kind, c1, c2, c3="#000000", scale=1.0, w=0.5, h=0.25, rough=0.7, mortar=0.02, stretch=(1, 1, 1), noise=0.25, vertical=False):
    """Lit textured material: kind = noise | brick | checker. Coordinates are object space in metres * scale."""
    k = "tex_" + key
    if k in MATS:
        return MATS[k]
    if not LIT:
        return toon(c1)
    m = bpy.data.materials.new(k)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale * stretch[0], scale * stretch[1], scale * stretch[2])
    if vertical:  # walls: the pattern runs along x and z instead of x and y
        mp.inputs["Rotation"].default_value = (D(90), 0, 0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.0
    nz.inputs["Detail"].default_value = 4.0
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    if kind == "brick":
        t = nt.nodes.new("ShaderNodeTexBrick")
        t.inputs["Color1"].default_value = hexrgb(c1)
        t.inputs["Color2"].default_value = hexrgb(c2)
        t.inputs["Mortar"].default_value = hexrgb(c3)
        t.inputs["Scale"].default_value = 1.0
        t.inputs["Mortar Size"].default_value = mortar
        t.inputs["Brick Width"].default_value = w
        t.inputs["Row Height"].default_value = h
        t.offset = 0.5
        nt.links.new(mp.outputs["Vector"], t.inputs["Vector"])
        col = t.outputs["Color"]
    elif kind == "checker":
        t = nt.nodes.new("ShaderNodeTexChecker")
        t.inputs["Color1"].default_value = hexrgb(c1)
        t.inputs["Color2"].default_value = hexrgb(c2)
        t.inputs["Scale"].default_value = 1.0
        nt.links.new(mp.outputs["Vector"], t.inputs["Vector"])
        col = t.outputs["Color"]
    else:
        t = nt.nodes.new("ShaderNodeMix")
        t.data_type = "RGBA"
        t.inputs[6].default_value = hexrgb(c1)
        t.inputs[7].default_value = hexrgb(c2)
        nt.links.new(nz.outputs["Fac"], t.inputs[0])
        col = t.outputs[2]
    # a little noise on top of every pattern so nothing looks like flat CG paint
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = "MULTIPLY"
    mx.inputs[0].default_value = noise
    nt.links.new(col, mx.inputs[6])
    nt.links.new(nz.outputs["Color"], mx.inputs[7])
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    nt.links.new(mx.outputs[2], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.05
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.25
    m.diffuse_color = hexrgb(c1)
    MATS[k] = m
    return m


def group(name, x=0.0, y=0.0, rot=0.0, s=1.0, z=0.0, parent=None):
    g = empty(name, (x, y, z), parent)
    g.rotation_euler = (0, 0, D(rot))
    g.scale = (s, s, s)
    return g


# ------------------------------------------------------------------ props (each builds around its own origin)
def p_sofa(g, c="#c8553d"):
    box("sofa_seat", c, (0, 0, 0.28), (1.9, 0.8, 0.3), g)
    box("sofa_back", c, (0, 0.32, 0.65), (1.9, 0.22, 0.6), g)
    for s in (-1, 1):
        box(f"sofa_arm{s}", c, (s * 0.88, 0, 0.45), (0.22, 0.8, 0.5), g)
    for i, s in enumerate((-0.45, 0.45)):
        box(f"sofa_cush{i}", shade(c, 1.12), (s, -0.05, 0.47), (0.8, 0.66, 0.1), g, bevel=0.04)
    box("sofa_pillow", "#f2cc8f", (-0.6, 0.2, 0.68), (0.36, 0.12, 0.32), g, rot=(0, 0, 8), bevel=0.05)


def p_armchair(g, c="#3d5a80"):
    box("ac_seat", c, (0, 0, 0.28), (0.85, 0.8, 0.3), g)
    box("ac_back", c, (0, 0.32, 0.68), (0.85, 0.2, 0.62), g)
    for s in (-1, 1):
        box(f"ac_arm{s}", c, (s * 0.42, 0, 0.48), (0.18, 0.8, 0.42), g)


def p_coffee_table(g, c="#9c6644"):
    box("ct_top", c, (0, 0, 0.42), (1.1, 0.55, 0.06), g)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"ct_leg{sx}{sy}", shade(c, 0.8), (sx * 0.48, sy * 0.22, 0.2), (0.05, 0.05, 0.4), g, outline=0)
    cyl("ct_mug", "#f4f1de", (0.25, 0, 0.45), 0.05, 0.1, g)
    box("ct_book", "#e07a5f", (-0.2, 0.05, 0.47), (0.3, 0.22, 0.04), g, rot=(0, 0, 12))


def p_table(g, c="#b08968"):
    box("tb_top", c, (0, 0, 0.76), (1.4, 0.8, 0.06), g)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"tb_leg{sx}{sy}", shade(c, 0.8), (sx * 0.62, sy * 0.32, 0.37), (0.06, 0.06, 0.74), g, outline=0)


def p_chair(g, c="#7f5539"):
    box("ch_seat", c, (0, 0, 0.45), (0.45, 0.45, 0.05), g)
    box("ch_back", c, (0, 0.2, 0.75), (0.45, 0.05, 0.55), g)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"ch_leg{sx}{sy}", shade(c, 0.8), (sx * 0.19, sy * 0.19, 0.22), (0.04, 0.04, 0.44), g, outline=0)


def p_desk(g, c="#d4a373"):
    box("dk_top", c, (0, 0, 0.74), (1.5, 0.7, 0.05), g)
    box("dk_drawers", shade(c, 0.9), (0.5, 0, 0.36), (0.45, 0.62, 0.7), g)
    box("dk_leg", shade(c, 0.85), (-0.7, 0, 0.36), (0.05, 0.62, 0.7), g, outline=0)
    p_monitor(group("dk_mon", 0.0, 0.12, 0, 1, 0.77, parent=g))


def p_monitor(g, c="#22252e"):
    box("mn_screen", c, (0, 0, 0.32), (0.62, 0.04, 0.38), g)
    box("mn_glow", glow("#8fd0ff", 1.15), (0, -0.025, 0.32), (0.56, 0.01, 0.32), g, outline=0, bevel=0)
    box("mn_stand", c, (0, 0.02, 0.07), (0.06, 0.04, 0.14), g, outline=0)
    box("mn_foot", c, (0, 0.02, 0.01), (0.25, 0.16, 0.02), g, outline=0)


def p_laptop(g, c="#9aa0a8"):
    box("lp_base", c, (0, 0, 0.012), (0.36, 0.25, 0.02), g, outline=0.008)
    box("lp_lid", c, (0, 0.13, 0.13), (0.36, 0.02, 0.24), g, rot=(-12, 0, 0), outline=0.008)
    box("lp_glow", glow("#bfe0ff", 1.15), (0, 0.115, 0.13), (0.32, 0.005, 0.2), g, rot=(-12, 0, 0), outline=0, bevel=0)


def p_office_chair(g, c="#2b2d42"):
    box("oc_seat", c, (0, 0, 0.5), (0.5, 0.5, 0.08), g, bevel=0.03)
    box("oc_back", c, (0, 0.24, 0.85), (0.48, 0.07, 0.55), g, bevel=0.04)
    cyl("oc_post", "#555b66", (0, 0, 0.1), 0.03, 0.4, g, outline=0)
    for i in range(5):
        a = i / 5 * 2 * math.pi
        box(f"oc_foot{i}", "#555b66", (math.cos(a) * 0.17, math.sin(a) * 0.17, 0.06), (0.34, 0.04, 0.03), g, rot=(0, 0, math.degrees(a)), outline=0)


def p_tv(g, c="#1d1f24"):
    box("tv_unit", "#8d6e63", (0, 0, 0.25), (1.6, 0.45, 0.5), g)
    box("tv_screen", c, (0, 0.05, 0.95), (1.25, 0.06, 0.72), g)
    box("tv_glow", glow("#6fb6ff", 1.15), (0, 0.015, 0.95), (1.15, 0.01, 0.62), g, outline=0, bevel=0)


def p_bookshelf(g, c="#8d6e63"):
    box("bs_frame", c, (0, 0, 1.0), (1.0, 0.35, 2.0), g)
    cols = ["#e63946", "#457b9d", "#f4a261", "#2a9d8f", "#e9c46a", "#6d597a", "#f1faee"]
    for r in range(4):
        z = 0.15 + r * 0.47
        box(f"bs_shelf{r}", shade(c, 0.75), (0, -0.04, z), (0.92, 0.3, 0.03), g, outline=0, bevel=0)
        x = -0.4
        k = 0
        while x < 0.38:
            w = 0.05 + ((r * 7 + k * 3) % 4) * 0.015
            hh = 0.26 + ((r + k) % 3) * 0.05
            box(f"bs_b{r}_{k}", cols[(r * 3 + k) % len(cols)], (x + w / 2, -0.06, z + hh / 2 + 0.015), (w, 0.22, hh), g, outline=0, bevel=0)
            x += w + 0.01
            k += 1


def p_floor_lamp(g, c="#3d405b"):
    cyl("fl_base", c, (0, 0, 0), 0.18, 0.04, g, outline=0)
    cyl("fl_pole", c, (0, 0, 0.04), 0.025, 1.45, g, outline=0)
    cyl("fl_shade", "#f6e7cb", (0, 0, 1.42), 0.3, 0.36, g, r2=0.18)
    ball("fl_bulb", glow("#fff1c9", 1.6), (0, 0, 1.5), 0.07, g, outline=0)


def p_plant(g, c="#4caf6e"):
    cyl("pl_pot", "#e07a5f", (0, 0, 0), 0.2, 0.42, g, r2=0.15)
    for i in range(5):
        a = i / 5 * 2 * math.pi
        ball(f"pl_leaf{i}", shade(c, 0.85 + 0.08 * (i % 3)), (math.cos(a) * 0.14, math.sin(a) * 0.14, 0.62 + (i % 2) * 0.12), 0.22, g, ico=True, sub=1)
    ball("pl_top", c, (0, 0, 0.86), 0.24, g, ico=True, sub=1)


def p_tree(g, c="#4f9d5a"):
    cyl("tr_trunk", "#7a5235", (0, 0, 0), 0.16, 1.9, g, r2=0.11)
    for i, (x, y, z, r) in enumerate(((0, 0, 2.3, 0.95), (-0.55, 0.1, 1.95, 0.65), (0.58, -0.05, 2.0, 0.7), (0.1, 0.2, 2.85, 0.6))):
        ball(f"tr_crown{i}", shade(c, 0.88 + 0.08 * i), (x, y, z), r, g, ico=True, sub=2)


def p_pine(g, c="#2f6b4f"):
    cyl("pn_trunk", "#6b4a2e", (0, 0, 0), 0.12, 0.6, g)
    for i in range(3):
        cyl(f"pn_tier{i}", shade(c, 0.9 + 0.07 * i), (0, 0, 0.5 + i * 0.6), 0.9 - i * 0.22, 1.1, g, r2=0.0, verts=10)


def p_palm(g, c="#3f9b4f"):
    for i in range(6):
        cyl(f"pm_seg{i}", "#a47148", (math.sin(i * 0.18) * 0.12 * i, 0, i * 0.5), 0.13 - i * 0.008, 0.52, g, verts=10, rot=(0, 6, 0))
    top = (math.sin(5 * 0.18) * 0.6 + 0.15, 0, 3.0)
    for k in range(7):
        a = k / 7 * 2 * math.pi
        # each leaf starts at the crown and droops outward (tilt about y first, then turn about z)
        box(f"pm_leaf{k}", c, (top[0] + math.cos(a) * 0.62, math.sin(a) * 0.62, top[2] - 0.22), (1.3, 0.34, 0.04), g,
            rot=(0, 24, math.degrees(a)), outline=0.012)
    ball("pm_nut", "#6b4a2e", (top[0], 0, top[2] - 0.1), 0.14, g)


def p_bush(g, c="#5a9e4b"):
    for i, (x, z, r) in enumerate(((0, 0.32, 0.42), (-0.4, 0.25, 0.32), (0.42, 0.26, 0.34))):
        ball(f"bu_{i}", shade(c, 0.9 + 0.07 * i), (x, 0, z), r, g, ico=True, sub=2)


def p_bench(g, c="#a47148"):
    for i in range(3):
        box(f"be_slat{i}", c, (0, -0.15 + i * 0.15, 0.45), (1.5, 0.12, 0.04), g, bevel=0.01)
    for i in range(2):
        box(f"be_back{i}", c, (0, 0.26, 0.65 + i * 0.16), (1.5, 0.04, 0.11), g, bevel=0.01)
    for s in (-1, 1):
        box(f"be_leg{s}", "#2b2d42", (s * 0.65, 0.04, 0.3), (0.06, 0.5, 0.6), g)


def p_street_lamp(g, c="#2d3142"):
    cyl("sl_pole", c, (0, 0, 0), 0.06, 3.4, g)
    box("sl_arm", c, (0.25, 0, 3.4), (0.55, 0.06, 0.06), g, outline=0)
    ball("sl_bulb", glow("#fff3c4", 1.8), (0.5, 0, 3.3), 0.14, g, outline=0)
    cyl("sl_hood", c, (0.5, 0, 3.34), 0.22, 0.12, g, r2=0.08)


def p_car(g, c="#e63946"):
    box("car_body", c, (0, 0, 0.55), (2.4, 1.1, 0.5), g, bevel=0.08)
    box("car_cab", c, (-0.1, 0, 1.0), (1.3, 1.0, 0.45), g, bevel=0.08)
    for s in (-1, 1):
        box(f"car_win{s}", "#9cc8e0", (-0.1, s * 0.5, 1.0), (1.15, 0.02, 0.32), g, outline=0, bevel=0)
    for sx in (-0.78, 0.78):
        for sy in (-0.52, 0.52):
            cyl(f"car_wh{sx}{sy}", "#222226", (sx, sy, 0.3), 0.3, 0.2, g, rot=(90, 0, 0), verts=18)
    for s in (-1, 1):
        ball(f"car_light{s}", glow("#fff1c9", 1.4), (-1.2, s * 0.36, 0.62), 0.09, g, outline=0)


def p_bus_stop(g, c="#457b9d"):
    for s in (-1, 1):
        box(f"bs_post{s}", "#2b2d42", (s * 0.9, 0.3, 1.2), (0.06, 0.06, 2.4), g, outline=0)
    box("bs_roof", c, (0, 0.05, 2.42), (2.1, 0.9, 0.08), g)
    box("bs_glass", "#cfe8f3", (0, 0.35, 1.2), (1.8, 0.02, 1.5), g, outline=0.008, bevel=0)
    p_bench(group("bs_bench", 0, 0.12, 0, 0.8, parent=g))


def p_crate(g, c="#b07d48"):
    box("cr_box", c, (0, 0, 0.3), (0.6, 0.6, 0.6), g, bevel=0.01)
    for s in (-1, 1):
        box(f"cr_slat{s}", shade(c, 0.78), (0, -0.305, 0.3 + s * 0.18), (0.6, 0.02, 0.08), g, outline=0, bevel=0)
    box("cr_x", shade(c, 0.78), (0, -0.31, 0.3), (0.75, 0.02, 0.07), g, rot=(0, 45, 0), outline=0, bevel=0)


def p_box_stack(g, c="#c9a26b"):
    for i, (x, y, z, s) in enumerate(((0, 0, 0, 0.5), (0.52, 0.05, 0, 0.45), (0.2, 0, 0.5, 0.42))):
        box(f"bx_{i}", shade(c, 0.92 + 0.06 * i), (x, y, z + s / 2), (s, s, s), g, bevel=0.01)
        box(f"bx_tape{i}", "#e9d8a6", (x, y, z + s + 0.002), (0.08, s, 0.004), g, outline=0, bevel=0)


def p_barrel(g, c="#3a6ea5"):
    cyl("br_body", c, (0, 0, 0), 0.3, 0.9, g)
    for z in (0.15, 0.75):
        cyl(f"br_ring{z}", shade(c, 0.7), (0, 0, z), 0.31, 0.05, g, outline=0)


def p_fence(g, c="#d8c3a5", n=6):
    for i in range(n):
        box(f"fe_post{i}", c, (-n * 0.5 / 2 + i * 0.5, 0, 0.5), (0.08, 0.08, 1.0), g)
    for z in (0.35, 0.75):
        box(f"fe_rail{z}", c, (-0.25 + 0.0, 0, z), (n * 0.5, 0.05, 0.08), g)


def p_haystack(g, c="#e9c46a"):
    box("hs_bale", c, (0, 0, 0.4), (1.2, 0.8, 0.8), g, bevel=0.1)
    for s in (-1, 1):
        box(f"hs_band{s}", shade(c, 0.7), (s * 0.3, 0, 0.4), (0.05, 0.82, 0.82), g, outline=0, bevel=0.1)


def p_umbrella(g, c="#e76f51"):
    cyl("um_pole", "#f1faee", (0, 0, 0), 0.03, 2.2, g, outline=0)
    cyl("um_top", c, (0, 0, 1.9), 1.2, 0.4, g, r2=0.05, verts=12)


def p_rock(g, c="#8d99ae"):
    ball("rk_0", c, (0, 0, 0.18), 0.45, g, sc=(1.2, 0.9, 0.6), ico=True, sub=1)
    ball("rk_1", shade(c, 0.88), (0.45, 0.1, 0.1), 0.25, g, sc=(1, 0.9, 0.7), ico=True, sub=1)


def p_traffic_cone(g, c="#f77f00"):
    box("tc_base", "#2b2d42", (0, 0, 0.02), (0.4, 0.4, 0.04), g, outline=0)
    cyl("tc_cone", c, (0, 0, 0.04), 0.16, 0.6, g, r2=0.03)
    cyl("tc_band", "#f1faee", (0, 0, 0.3), 0.11, 0.09, g, r2=0.09, outline=0)


def p_trash_can(g, c="#2a9d8f"):
    cyl("tcn_body", c, (0, 0, 0), 0.26, 0.85, g, r2=0.3)
    cyl("tcn_lid", shade(c, 0.8), (0, 0, 0.85), 0.32, 0.06, g)


def p_sign(g, c="#2a9d8f"):
    cyl("sg_pole", "#555b66", (0, 0, 0), 0.04, 2.0, g, outline=0)
    box("sg_board", c, (0, 0, 2.05), (0.9, 0.05, 0.5), g)
    box("sg_band", "#f1faee", (0, -0.03, 2.05), (0.7, 0.01, 0.08), g, outline=0, bevel=0)


def p_cart(g, c="#a8a8a8"):
    box("ct_basket", c, (0, 0, 0.7), (0.9, 0.55, 0.5), g, bevel=0.02)
    for sx in (-0.38, 0.38):
        for sy in (-0.22, 0.22):
            cyl(f"ct_wh{sx}{sy}", "#222226", (sx, sy, 0.08), 0.08, 0.06, g, rot=(90, 0, 0), verts=12, outline=0)
    box("ct_frame", "#555b66", (0, 0, 0.3), (0.85, 0.5, 0.04), g, outline=0)


def p_window(g, c="#ffffff", sky="#bfe3f5", w=1.4, h=1.2):
    box("wn_frame", c, (0, 0, 0), (w + 0.16, 0.08, h + 0.16), g)
    box("wn_glass", glow(sky, 1.15), (0, -0.03, 0), (w, 0.04, h), g, outline=0, bevel=0)
    box("wn_bar_v", c, (0, -0.05, 0), (0.05, 0.03, h), g, outline=0, bevel=0)
    box("wn_bar_h", c, (0, -0.05, 0), (w, 0.03, 0.05), g, outline=0, bevel=0)
    box("wn_sill", c, (0, -0.1, -h / 2 - 0.06), (w + 0.3, 0.2, 0.05), g)


def p_door(g, c="#8d6e63"):
    box("dr_frame", "#f1faee", (0, 0, 1.05), (1.05, 0.08, 2.15), g)
    box("dr_leaf", c, (0, -0.03, 1.02), (0.9, 0.06, 2.02), g)
    ball("dr_knob", "#e9c46a", (0.32, -0.08, 1.0), 0.04, g, outline=0)


def p_picture(g, c="#3d405b"):
    box("pc_frame", c, (0, 0, 0), (0.8, 0.04, 0.6), g)
    box("pc_art", "#81b29a", (0, -0.02, 0), (0.66, 0.02, 0.46), g, outline=0, bevel=0)
    ball("pc_sun", "#f2cc8f", (0.15, -0.035, 0.08), 0.08, g, sc=(1, 0.2, 1), outline=0)


def p_fridge(g, c="#e8eef2"):
    box("fr_body", c, (0, 0, 0.95), (0.8, 0.7, 1.9), g, bevel=0.04)
    box("fr_gap", "#9aa7b1", (0, -0.355, 1.25), (0.8, 0.01, 0.02), g, outline=0, bevel=0)
    for z in (0.75, 1.55):
        box(f"fr_h{z}", "#9aa7b1", (0.3, -0.38, z), (0.04, 0.04, 0.35), g, outline=0)


def p_stove(g, c="#f4f1ea"):
    box("sv_body", c, (0, 0, 0.45), (0.8, 0.65, 0.9), g)
    box("sv_top", "#2b2d42", (0, 0, 0.91), (0.8, 0.65, 0.02), g, outline=0, bevel=0)
    box("sv_door", "#2b2d42", (0, -0.33, 0.42), (0.6, 0.01, 0.4), g, outline=0, bevel=0)
    cyl("sv_pot", "#d9534f", (-0.17, 0, 0.92), 0.16, 0.22, g)
    cyl("sv_pan", "#555b66", (0.2, 0.05, 0.92), 0.15, 0.05, g)


def p_counter(g, c="#f4f1ea", w=2.4, top="#5a6b7d"):
    box("co_body", c, (0, 0, 0.44), (w, 0.62, 0.88), g)
    box("co_top", top, (0, -0.02, 0.9), (w + 0.04, 0.68, 0.05), g)
    n = max(1, int(w / 0.6))
    for i in range(n):
        x = -w / 2 + (i + 0.5) * w / n
        box(f"co_door{i}", shade(c, 0.95), (x, -0.315, 0.44), (w / n - 0.05, 0.01, 0.74), g, outline=0.008, bevel=0)
        box(f"co_knob{i}", "#9aa7b1", (x + w / n / 2 - 0.1, -0.33, 0.7), (0.02, 0.02, 0.1), g, outline=0, bevel=0)


def p_water_cooler(g, c="#e8eef2"):
    box("wc_body", c, (0, 0, 0.5), (0.36, 0.36, 1.0), g)
    cyl("wc_bottle", "#9fd3f5", (0, 0, 1.0), 0.15, 0.45, g)


def p_whiteboard(g, c="#ffffff"):
    box("wb_board", c, (0, 0, 0), (1.6, 0.04, 0.95), g)
    for i, (x, h, col) in enumerate(((-0.4, 0.25, "#ff6b6b"), (-0.1, 0.4, "#ffd166"), (0.2, 0.15, "#06d6a0"), (0.5, 0.32, "#118ab2"))):
        box(f"wb_bar{i}", col, (x, -0.025, -0.3 + h / 2), (0.16, 0.01, h), g, outline=0, bevel=0)


def p_clock(g, c="#2b2d42"):
    cyl("ck_face", "#f1faee", (0, 0, 0), 0.32, 0.06, g, rot=(90, 0, 0), verts=28)
    cyl("ck_rim", c, (0, 0.01, 0), 0.35, 0.05, g, rot=(90, 0, 0), verts=28, outline=0)
    box("ck_h", c, (0.0, -0.07, 0.08), (0.03, 0.01, 0.18), g, outline=0, bevel=0)
    box("ck_m", c, (0.08, -0.07, 0.0), (0.2, 0.01, 0.03), g, outline=0, bevel=0)


def p_tractor(g, c="#2a9d8f"):
    box("tx_body", c, (0.2, 0, 0.9), (1.6, 0.8, 0.6), g, bevel=0.05)
    box("tx_cab", c, (-0.4, 0, 1.6), (0.8, 0.8, 0.8), g, bevel=0.04)
    box("tx_win", "#9cc8e0", (-0.4, -0.41, 1.65), (0.6, 0.02, 0.5), g, outline=0, bevel=0)
    cyl("tx_big", "#222226", (-0.5, -0.5, 0.65), 0.65, 0.3, g, rot=(90, 0, 0), verts=20)
    cyl("tx_big2", "#222226", (-0.5, 0.8, 0.65), 0.65, 0.3, g, rot=(90, 0, 0), verts=20)
    cyl("tx_small", "#222226", (0.85, -0.45, 0.38), 0.38, 0.22, g, rot=(90, 0, 0), verts=18)
    cyl("tx_small2", "#222226", (0.85, 0.67, 0.38), 0.38, 0.22, g, rot=(90, 0, 0), verts=18)
    cyl("tx_pipe", "#555b66", (0.6, 0, 1.2), 0.05, 0.7, g, outline=0)


def p_train(g, c="#2a6f97"):
    box("tn_body", c, (0, 0, 1.75), (9.0, 2.6, 2.7), g, bevel=0.12)
    box("tn_stripe", "#f1faee", (0, -1.31, 1.3), (9.0, 0.02, 0.22), g, outline=0, bevel=0)
    box("tn_roof", shade(c, 0.8), (0, 0, 3.15), (8.8, 2.3, 0.15), g, bevel=0.05)
    for i in range(6):
        box(f"tn_win{i}", glow("#ffeec2", 1.15), (-3.6 + i * 1.45, -1.31, 2.15), (1.0, 0.03, 0.75), g, outline=0, bevel=0)
    box("tn_under", "#222226", (0, 0, 0.35), (8.6, 2.2, 0.4), g, outline=0)


def p_machine(g, c="#5c6b73"):
    box("mc_body", c, (0, 0, 1.0), (1.8, 1.2, 2.0), g, bevel=0.05)
    box("mc_panel", "#2b2d42", (0.3, -0.61, 1.3), (0.8, 0.02, 0.6), g, outline=0, bevel=0)
    for i, col in enumerate(("#e63946", "#2a9d8f", "#e9c46a")):
        ball(f"mc_btn{i}", glow(col, 1.3), (0.05 + i * 0.25, -0.64, 1.15), 0.06, g, outline=0)
    cyl("mc_pipe", "#8d99ae", (-0.6, 0.2, 2.0), 0.12, 1.4, g)
    cyl("mc_tank", shade(c, 1.12), (-0.5, 0.2, 0.0), 0.35, 1.2, g)


def p_conveyor(g, c="#2b2d42", w=5.0):
    box("cv_belt", c, (0, 0, 0.8), (w, 0.8, 0.1), g, bevel=0.03)
    box("cv_frame", "#8d99ae", (0, 0, 0.72), (w + 0.1, 0.9, 0.08), g, outline=0)
    for i in range(int(w // 1.2) + 1):
        box(f"cv_leg{i}", "#8d99ae", (-w / 2 + 0.2 + i * 1.2, 0, 0.36), (0.08, 0.7, 0.72), g, outline=0)
    for i in range(int(w // 1.1)):
        box(f"cv_box{i}", shade("#c9a26b", 0.9 + (i % 3) * 0.06), (-w / 2 + 0.5 + i * 1.1, 0, 1.03), (0.45, 0.45, 0.36), g, bevel=0.01)


def p_shelving(g, c="#e76f51"):
    for s in (-1, 1):
        box(f"sh_post{s}", c, (s * 1.0, 0, 1.3), (0.08, 0.6, 2.6), g, outline=0)
    for r in range(4):
        box(f"sh_lvl{r}", "#8d99ae", (0, 0, 0.2 + r * 0.75), (2.0, 0.6, 0.05), g, outline=0)
        for k in range(3):
            if (r + k) % 2 == 0:
                box(f"sh_bx{r}{k}", shade("#c9a26b", 0.92 + 0.05 * k), (-0.6 + k * 0.6, 0, 0.45 + r * 0.75), (0.5, 0.45, 0.45), g, bevel=0.01)


def p_lifeguard(g, c="#e63946"):
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"lg_leg{sx}{sy}", "#f1faee", (sx * 0.5, sy * 0.5, 1.0), (0.1, 0.1, 2.0), g, outline=0)
    box("lg_hut", c, (0, 0, 2.5), (1.4, 1.3, 1.0), g, bevel=0.03)
    box("lg_roof", "#f1faee", (0, 0, 3.05), (1.6, 1.5, 0.12), g)
    box("lg_win", "#9cc8e0", (0, -0.66, 2.55), (0.9, 0.02, 0.45), g, outline=0, bevel=0)


def p_towel(g, c="#2a9d8f"):
    box("tw_cloth", c, (0, 0, 0.01), (0.9, 1.7, 0.02), g, outline=0, bevel=0)
    for i in range(3):
        box(f"tw_stripe{i}", "#f1faee", (0, -0.6 + i * 0.6, 0.022), (0.9, 0.12, 0.005), g, outline=0, bevel=0)


def p_house(g, c="#f4a259", h=None):
    h = h or 3.0
    box("hs_body", c, (0, 0, h / 2), (2.6, 2.0, h), g, bevel=0.03)
    roof = shade(c, 0.6)
    for s in (-1, 1):
        box(f"hs_roof{s}", roof, (s * 0.68, 0, h + 0.45), (1.6, 2.2, 0.12), g, rot=(0, s * 32, 0))
    for r in range(max(1, int((h - 0.4) // 1.2))):
        for k in (-0.65, 0.65):
            if r == 0 and k < 0:
                continue
            box(f"hs_win{r}{k}", glow("#ffe9b0", 1.15) if NIGHT else "#9cc8e0", (k, -1.0, 0.9 + r * 1.2), (0.55, 0.04, 0.6), g, outline=0.01, bevel=0)
    box("hs_door", "#5e3b2b", (-0.65, -1.01, 0.55), (0.6, 0.04, 1.1), g, outline=0.01, bevel=0)


def p_shop(g, c="#6c91c2"):
    box("sp_body", c, (0, 0, 1.9), (3.2, 2.0, 3.8), g, bevel=0.03)
    box("sp_glass", glow("#ffeec2", 1.15), (0.35, -1.0, 0.95), (1.9, 0.04, 1.3), g, outline=0, bevel=0)
    box("sp_door", "#2b2d42", (-1.05, -1.01, 0.95), (0.7, 0.04, 1.6), g, outline=0, bevel=0)
    stripes = ["#e63946", "#f1faee"]
    for i in range(8):
        box(f"sp_awn{i}", stripes[i % 2], (-1.4 + i * 0.4, -1.3, 2.0), (0.4, 0.7, 0.06), g, rot=(-22, 0, 0), outline=0, bevel=0)
    box("sp_sign", "#f1faee", (0, -1.02, 2.6), (2.4, 0.05, 0.45), g, outline=0.01)
    for r in range(2):
        for k in (-0.8, 0.0, 0.8):
            box(f"sp_win{r}{k}", glow("#ffe9b0", 1.15) if NIGHT else "#9cc8e0", (k, -1.0, 3.1 + r * 0.0), (0.5, 0.04, 0.55), g, outline=0.01, bevel=0)


def p_barn(g, c="#b23a48"):
    box("bn_body", c, (0, 0, 1.8), (5.0, 3.5, 3.6), g, bevel=0.04)
    for s in (-1, 1):
        box(f"bn_roof{s}", "#5c4033", (s * 1.35, 0, 4.25), (3.1, 3.8, 0.16), g, rot=(0, s * 36, 0))
    box("bn_door", shade(c, 0.85), (0, -1.76, 1.2), (1.9, 0.04, 2.4), g, outline=0.012, bevel=0)
    for s in (-1, 1):
        box(f"bn_x{s}", "#f1faee", (0, -1.79, 1.2), (2.4, 0.02, 0.1), g, rot=(0, s * 51, 0), outline=0, bevel=0)
    box("bn_trim", "#f1faee", (0, -1.79, 1.2), (1.95, 0.02, 2.45), g, outline=0, bevel=0)


def p_cloud(g, c="#ffffff"):
    for i, (x, z, r) in enumerate(((0, 0, 1.0), (-1.0, -0.2, 0.75), (1.0, -0.15, 0.8), (0.4, 0.4, 0.7))):
        ball(f"cl_{i}", flat(c, 1.0), (x, 0, z), r, g, sc=(1.2, 0.6, 0.8), outline=0)


# ------------------------------------------------------------------ story props (v3 F8: big things the narrator talks about)
def p_tank(g, c="#8d99ae"):
    """big storage tank (molasses, oil, water)"""
    cyl("tk_body", c, (0, 0, 0), 2.2, 4.6, g, verts=32)
    cyl("tk_roof", shade(c, 0.85), (0, 0, 4.6), 2.25, 0.7, g, verts=32, r2=0.3)
    for k in range(4):
        cyl(f"tk_band{k}", shade(c, 0.75), (0, 0, 0.6 + k * 1.1), 2.24, 0.1, g, verts=32, outline=0)
    for k in range(9):
        box(f"tk_rung{k}", "#5c6b73", (1.1, -1.95, 0.4 + k * 0.5), (0.5, 0.05, 0.05), g, outline=0, bevel=0)
    for s in (-1, 1):
        box(f"tk_rail{s}", "#5c6b73", (1.1 + s * 0.25, -1.95, 2.3), (0.05, 0.05, 4.4), g, outline=0, bevel=0)


def p_ship(g, c="#c0392b"):
    box("sh_hull", "#2b2d42", (0, 0, 0.75), (7.0, 2.2, 1.5), g, bevel=0.08)
    box("sh_stripe", c, (0, 0, 1.38), (7.05, 2.25, 0.25), g, outline=0, bevel=0)
    box("sh_bow", "#2b2d42", (3.9, 0, 0.95), (1.6, 1.55, 1.1), g, rot=(0, 0, 45), bevel=0.05)
    box("sh_deck", "#f1faee", (-0.8, 0, 2.2), (3.2, 1.7, 1.4), g, bevel=0.04)
    box("sh_bridge", "#f1faee", (-1.2, 0, 3.25), (1.8, 1.5, 0.7), g, bevel=0.03)
    for k in range(4):
        box(f"sh_win{k}", "#9cc8e0", (-2.0 + k * 0.6, -0.86, 2.3), (0.35, 0.03, 0.35), g, outline=0, bevel=0)
    cyl("sh_funnel", c, (0.4, 0, 2.9), 0.38, 1.4, g)


def p_plane(g, c="#f1faee"):
    """passenger plane, nose to +x; put it high with z"""
    cyl("pl_body", c, (-3.0, 0, 0), 0.55, 6.0, g, rot=(0, 90, 0), verts=24)
    ball("pl_nose", c, (3.0, 0, 0), 0.55, g, sc=(1.4, 1, 1))
    box("pl_wing", shade(c, 0.85), (0.2, 0, -0.1), (1.6, 7.0, 0.12), g, rot=(0, 0, -12))
    box("pl_tail", "#e63946", (-2.7, 0, 0.9), (1.0, 0.1, 1.3), g, rot=(0, -20, 0))
    box("pl_stab", shade(c, 0.85), (-2.8, 0, 0.2), (0.7, 2.4, 0.08), g)
    for k in range(8):
        box(f"pl_win{k}", "#2b2d42", (-2.0 + k * 0.6, -0.54, 0.18), (0.22, 0.03, 0.2), g, outline=0, bevel=0)


def p_tower(g, c="#6c7a89"):
    box("tw_body", c, (0, 0, 5.0), (2.4, 2.4, 10.0), g, bevel=0.05)
    for r in range(8):
        for k in (-0.6, 0.0, 0.6):
            box(f"tw_win{r}{k}", glow("#ffe9b0", 1.15) if NIGHT else "#9cc8e0", (k, -1.21, 1.0 + r * 1.15), (0.4, 0.03, 0.6), g, outline=0, bevel=0)
    box("tw_top", shade(c, 0.8), (0, 0, 10.2), (2.0, 2.0, 0.4), g)
    cyl("tw_mast", "#2b2d42", (0, 0, 10.4), 0.06, 2.2, g, outline=0)
    ball("tw_light", glow("#e63946", 1.6), (0, 0, 12.65), 0.12, g, outline=0)


def p_bridge(g, c="#c1440e"):
    box("br_deck", "#5c6b73", (0, 0, 3.0), (16.0, 2.2, 0.35), g, bevel=0.03)
    for s in (-1, 1):
        box(f"br_pier{s}", "#8d99ae", (s * 4.5, 0, 1.4), (0.8, 1.6, 2.8), g)
        box(f"br_post{s}", c, (s * 4.5, 0, 5.5), (0.5, 0.5, 5.0), g)
        for k in range(6):
            x0 = s * 4.5
            box(f"br_cab{s}{k}", c, (x0 - s * (0.6 + k * 0.6), -1.0, 3.2 + (5 - k) * 0.6), (0.05, 0.05, (5 - k) * 1.2 + 0.4), g, outline=0, bevel=0)
    box("br_top", c, (0, 0, 7.9), (9.5, 0.4, 0.35), g)


def p_rocket(g, c="#f1faee"):
    cyl("rk_body", c, (0, 0, 0.8), 0.7, 5.0, g, verts=28)
    cyl("rk_nose", "#e63946", (0, 0, 5.8), 0.7, 1.6, g, verts=28, r2=0.02)
    ball("rk_win", "#9cc8e0", (0, -0.66, 4.3), 0.28, g, sc=(1, 0.3, 1))
    for k in range(4):
        a = k * 90
        box(f"rk_fin{k}", "#e63946", (0.85 * math.cos(D(a)), 0.85 * math.sin(D(a)), 1.2), (0.6, 0.1, 1.4), g, rot=(0, 0, a))
    cyl("rk_engine", "#2b2d42", (0, 0, 0.2), 0.5, 0.6, g, r2=0.62)


def p_wave(g, c="#3a86c8"):
    """a big wave front (flood, tsunami, molasses with color); faces -y (the camera)"""
    cyl("wv_body", c, (-7, 0.4, 1.6), 1.6, 14.0, g, rot=(0, 90, 0), verts=24, outline=0.02)
    box("wv_base", c, (0, 1.6, 0.8), (14.0, 2.6, 1.6), g, bevel=0)
    for k in range(14):
        ball(f"wv_foam{k}", shade(c, 1.6) if c.lower() != "#3a86c8" else "#eaf4fb", (-6.5 + k, -0.4 + 0.15 * (k % 2), 3.05), 0.45, g, sc=(1.2, 1, 0.7), outline=0)


CROWD_COLS = ("#6c757d", "#8d99ae", "#a5a58d", "#7f5539", "#5e6472", "#b08968", "#4a5759", "#9a8c98")


def p_crowd(g, c="", n=9):
    """simple background extras (no faces), rows of 3-4"""
    for k in range(int(n)):
        row, col = divmod(k, 4)
        x = (col - 1.5) * 0.9 + (0.45 if row % 2 else 0)
        y = row * 0.8
        h = 1.15 + 0.12 * ((k * 7) % 3)
        col_ = c or CROWD_COLS[k % len(CROWD_COLS)]
        cyl(f"cr_body{k}", col_, (x, y, 0), 0.26, h, g, verts=14)
        ball(f"cr_head{k}", "#e9d8c4" if k % 3 else "#c99e7c", (x, y, h + 0.24), 0.22, g)


def p_money_pile(g, c="#2d9b5a"):
    k = 0
    for r, (n, z) in enumerate(((5, 0.0), (4, 0.25), (3, 0.5), (2, 0.75), (1, 1.0))):
        for i in range(n):
            box(f"mp_stack{k}", shade(c, 0.92 + 0.06 * (i % 2)), (-0.55 * (n - 1) / 2 * 1.0 + i * 0.55, r * 0.05, z + 0.12), (0.5, 0.26, 0.24), g, bevel=0.01, outline=0.008)
            box(f"mp_band{k}", "#f2e8cf", (-0.55 * (n - 1) / 2 + i * 0.55, r * 0.05 - 0.131, z + 0.12), (0.1, 0.01, 0.25), g, outline=0, bevel=0)
            k += 1
    for i in range(6):
        cyl(f"mp_coin{i}", "#e9c46a", (-1.6 + (i % 3) * 0.35, -0.4 + (i // 3) * 0.3, 0), 0.14, 0.05 + 0.05 * (i % 3), g, outline=0.006)


def p_big_phone(g, c="#1d1f24"):
    box("ph_body", c, (0, 0, 1.6), (1.6, 0.18, 3.2), g, bevel=0.12)
    box("ph_screen", glow("#7ec8f2", 1.2), (0, -0.095, 1.6), (1.4, 0.02, 2.85), g, outline=0, bevel=0)
    for k in range(4):
        box(f"ph_msg{k}", "#f1faee" if k % 2 else "#2a9d8f", (-0.2 + 0.4 * (k % 2), -0.11, 2.6 - k * 0.55), (0.9, 0.02, 0.35), g, outline=0, bevel=0)
    box("ph_notch", c, (0, -0.11, 2.95), (0.4, 0.02, 0.08), g, outline=0, bevel=0)


def p_newspaper(g, c="#f2ecdc"):
    """giant front page, no real text: a headline bar, a photo box and column lines"""
    box("np_page", c, (0, 0, 1.7), (2.4, 0.05, 3.2), g, rot=(0, 0, 0), bevel=0)
    box("np_head", "#1d1f24", (0, -0.03, 2.9), (2.1, 0.01, 0.4), g, outline=0, bevel=0)
    box("np_photo", "#8d99ae", (-0.5, -0.03, 1.95), (1.0, 0.01, 1.0), g, outline=0, bevel=0)
    for k in range(9):
        box(f"np_line{k}", "#6c757d", (0.6, -0.03, 2.35 - k * 0.14), (0.8, 0.01, 0.05), g, outline=0, bevel=0)
    for k in range(5):
        box(f"np_lineb{k}", "#6c757d", (0, -0.03, 1.2 - k * 0.14), (2.0, 0.01, 0.05), g, outline=0, bevel=0)


def p_map_board(g, c="#e9dcc0"):
    box("mb_board", c, (0, 0, 1.9), (2.8, 0.08, 1.9), g)
    for i, (x, z, w, h, col) in enumerate(((-0.7, 2.1, 0.9, 0.7, "#9cc47a"), (0.3, 1.7, 1.1, 0.8, "#b5cf8e"), (0.9, 2.3, 0.6, 0.5, "#8fbf6a"))):
        ball(f"mb_land{i}", col, (x, -0.05, z), 1, g, sc=(w / 2, 0.02, h / 2), outline=0)
    ball("mb_pin", "#e63946", (0.15, -0.1, 1.85), 0.09, g, outline=0)
    for s in (-1, 1):
        box(f"mb_leg{s}", "#5e3b2b", (s * 1.1, 0.1, 0.55), (0.08, 0.08, 1.1), g, outline=0)


PROPS = {
    "tank": p_tank, "ship": p_ship, "plane": p_plane, "tower": p_tower, "bridge": p_bridge, "rocket": p_rocket,
    "wave": p_wave, "crowd": p_crowd, "money_pile": p_money_pile, "big_phone": p_big_phone,
    "newspaper": p_newspaper, "map_board": p_map_board,
    "sofa": p_sofa, "armchair": p_armchair, "coffee_table": p_coffee_table, "table": p_table, "chair": p_chair,
    "desk": p_desk, "monitor": p_monitor, "laptop": p_laptop, "office_chair": p_office_chair, "tv": p_tv,
    "bookshelf": p_bookshelf, "floor_lamp": p_floor_lamp, "plant": p_plant, "tree": p_tree, "pine": p_pine,
    "palm": p_palm, "bush": p_bush, "bench": p_bench, "street_lamp": p_street_lamp, "car": p_car,
    "bus_stop": p_bus_stop, "crate": p_crate, "box_stack": p_box_stack, "barrel": p_barrel, "fence": p_fence,
    "haystack": p_haystack, "umbrella": p_umbrella, "rock": p_rock, "traffic_cone": p_traffic_cone,
    "trash_can": p_trash_can, "sign": p_sign, "cart": p_cart, "door": p_door, "picture": p_picture,
    "fridge": p_fridge, "stove": p_stove, "counter": p_counter, "water_cooler": p_water_cooler,
    "whiteboard": p_whiteboard, "clock": p_clock, "tractor": p_tractor, "machine": p_machine,
    "shelving": p_shelving, "lifeguard_tower": p_lifeguard, "towel": p_towel, "house": p_house, "shop": p_shop,
    "barn": p_barn, "train": p_train, "conveyor": p_conveyor, "window": p_window, "cloud": p_cloud,
}
_count = {}


def put(name, x=0.0, y=0.0, rot=0.0, s=1.0, z=0.0, color=None, **kw):
    """Place a prop by name. Returns its group empty (or None for an unknown name)."""
    f = PROPS.get(name)
    if not f:
        print("PROP_UNKNOWN", name, flush=True)
        return None
    n = _count[name] = _count.get(name, 0) + 1
    g = group(f"{name}_{n}", x, y, rot, s, z)
    if color:
        f(g, color, **kw)
    else:
        f(g, **kw)
    # give every part a unique name so two copies never clash
    for o in g.children_recursive:
        o.name = f"{name}{n}_{o.name}"
    return g


def shade(c, k):
    c = c.lstrip("#")
    r, g_, b = (int(c[i:i + 2], 16) for i in (0, 2, 4))
    f = lambda v: max(0, min(255, int(v * k)))
    return "#%02x%02x%02x" % (f(r), f(g_), f(b))


# ------------------------------------------------------------------ rooms and grounds
def room(info, floor_mat, wall_mat, depth=3.2, width=6.5, trim="#ffffff"):
    """Floor, back wall with a skirting board, and two side walls angled slightly open."""
    plane("floor", floor_mat, (0, 0, 0), 40)
    box("wall_back", wall_mat, (0, depth + 0.1, 3.5), (2 * width + 2, 0.2, 7.0), outline=0, bevel=0)
    box("skirting", trim, (0, depth - 0.02, 0.07), (2 * width + 2, 0.06, 0.14), outline=0, bevel=0)
    for s in (-1, 1):
        box(f"wall_side{s}", wall_mat, (s * width, depth / 2 - 2.0, 3.5), (0.2, depth + 8.0, 7.0), rot=(0, 0, s * 4), outline=0, bevel=0)


def hills(color, y=28.0, n=7, h=6.0, spread=60.0):
    """Far background: soft hills (the haze from the mist pass fades them into the sky)."""
    for i in range(n):
        x = -spread / 2 + i * spread / (n - 1)
        ball(f"hill{i}", shade(color, 0.92 + 0.05 * (i % 3)), (x, y + (i % 2) * 6, -h * 0.35), h * (0.9 + 0.3 * ((i * 7) % 3)), sc=(1.8, 0.8, 0.55), outline=0, ico=True, sub=3)


def skyline(y=26.0, n=12, color="#7d8aa3"):
    for i in range(n):
        x = -30 + i * 5.2
        h = 6 + (i * 37 % 7) * 2.2
        box(f"far_bld{i}", shade(color, 0.9 + 0.04 * (i % 3)), (x, y + (i % 3) * 3, h / 2), (4.2, 3.0, h), outline=0, bevel=0)


def clouds(y=34.0):
    for i in range(4):
        put("cloud", -14 + i * 9.5, y + (i % 2) * 4, 0, 2.0 + (i % 2) * 0.6, z=13 + (i % 3) * 2.5)


# ------------------------------------------------------------------ sets
def set_living(info):
    room(info, tex("wood", "brick", "#8c7560", "#7f6853", "#57463a", scale=1.0, w=1.4, h=0.16, mortar=0.006, noise=0.3),
         tex("wall_living", "noise", info["wall"], shade(info["wall"], 0.94), scale=0.6, noise=0.1))
    plane("rug", tex("rug", "checker", "#f2cc8f", "#e9b872", scale=2.0, noise=0.2), (0.3, 0.9, 0.006), 3.0, sc=(1.4, 0.8))
    put("sofa", -0.3, 2.45, 0, 1.0, color=info.get("accent", "#c8553d"))
    put("coffee_table", 0.4, 1.35)
    put("bookshelf", -3.3, 2.75)
    put("floor_lamp", 2.1, 2.6)
    put("plant", 2.9, 2.5)
    put("tv", 4.2, 1.5, rot=-70)
    put("window", 1.3, 3.15, z=2.1, sky=info["sky"], w=1.3, h=1.2)
    put("picture", -1.0, 3.17, z=2.0)
    put("picture", -0.1, 3.17, z=2.3, color="#e07a5f", s=0.7)
    put("door", -4.8, 2.4, rot=-82)


def set_kitchen(info):
    room(info, tex("tiles", "checker", "#e9e1d3", "#cfc4b2", scale=1.6, noise=0.15),
         tex("wall_kitchen", "brick", info["wall"], shade(info["wall"], 0.97), "#ffffff", scale=2.2, w=0.3, h=0.15, mortar=0.04, noise=0.05, vertical=True))
    put("counter", -0.6, 2.85, w=3.6)
    put("stove", 1.6, 2.85)
    put("fridge", -2.9, 2.75)
    for i, x in enumerate((-1.8, -0.6, 0.6, 1.6)):
        box(f"upper{i}", "#f4f1ea", (x, 3.0, 2.35), (1.1, 0.4, 0.7))
    put("window", 0.0, 3.15, z=1.55, sky=info["sky"], w=1.1, h=0.6)
    put("table", 3.3, 1.2)
    put("chair", 3.3, 1.9, rot=180)
    put("chair", 3.3, 0.5)
    put("plant", -3.8, 2.5, s=0.8)
    cyl("hanging_cord", "#2b2d42", (0.3, 1.0, 2.6), 0.01, 3.0, outline=0)
    cyl("hanging_shade", "#e9c46a", (0.3, 1.0, 2.45), 0.32, 0.25, r2=0.08)
    ball("hanging_bulb", glow("#fff1c9", 1.6), (0.3, 1.0, 2.45), 0.07, outline=0)


def set_office(info):
    room(info, tex("carpet", "noise", "#8f99a6", "#7d8794", scale=4.0, noise=0.2),
         tex("wall_office", "noise", info["wall"], shade(info["wall"], 0.96), scale=0.5, noise=0.08), depth=3.6)
    # window wall with the city outside
    for i, x in enumerate((-2.6, -0.9, 0.8)):
        put("window", x, 3.55, z=1.9, sky=info["sky"], w=1.5, h=1.6)
    skyline(y=14, n=9, color="#9fb3c8")
    put("desk", -1.0, 2.2)
    put("office_chair", -1.0, 1.6, rot=180)
    put("desk", 2.0, 2.4, rot=-8)
    put("office_chair", 2.0, 1.8, rot=170)
    put("whiteboard", 2.9, 3.5, z=1.7)
    put("water_cooler", 3.9, 2.6)
    put("plant", -3.6, 2.7)
    put("shelving", -4.3, 1.6, rot=80, s=0.8)
    for i, x in enumerate((-2.0, 1.0)):
        box(f"ceil_light{i}", glow("#f4fbff", 1.3), (x, 1.2, 3.6), (1.4, 0.3, 0.05), outline=0, bevel=0)


def set_street(info):
    plane("road", tex("asphalt", "noise", "#4a4f5c", "#3d424e", scale=2.5, noise=0.3, rough=0.85), (0, 0, -0.01), 80)
    box("sidewalk", tex("paving", "brick", "#c9c3b8", "#bdb6aa", "#9c958a", scale=1.4, w=0.6, h=0.6, mortar=0.03), (0, -1.2, 0.06), (60, 4.6, 0.12), outline=0, bevel=0)
    box("curb", "#a8a196", (0, 1.13, 0.08), (60, 0.16, 0.16), outline=0, bevel=0)
    for x in range(-12, 13, 3):
        box(f"lane{x}", "#f1faee", (x, 3.1, 0.0), (1.4, 0.12, 0.01), outline=0, bevel=0)
    box("far_sidewalk", tex("paving", "brick", "#c9c3b8", "#bdb6aa", "#9c958a"), (0, 6.0, 0.06), (60, 1.8, 0.12), outline=0, bevel=0)
    cols = ["#f4a259", "#5b8e7d", "#bc4b51", "#8cb369", "#e9c46a", "#6c91c2", "#c08497"]
    for i, x in enumerate(range(-12, 13, 3)):
        if i % 3 == 1:
            put("shop", x, 8.0, color=cols[i % len(cols)])
        else:
            put("house", x, 8.0, color=cols[i % len(cols)], h=3.0 + (i * 37 % 4) * 0.8)
    skyline(y=24, n=12)
    put("street_lamp", 2.6, 1.4, rot=180)
    put("street_lamp", -5.0, 1.4, rot=180)
    put("tree", -2.8, 0.85, s=0.8)
    put("trash_can", 1.4, 0.9)
    put("car", 4.0, 2.4, rot=0, color="#e63946")
    put("bus_stop", -6.5, 0.7)
    clouds()


def set_park(info):
    plane("grass", tex("grass", "noise", "#7fc35a", "#6aae4a", scale=1.5, noise=0.35, rough=0.9), (0, 0, 0), 120)
    box("path", tex("gravel", "noise", "#e8d8b0", "#d6c497", scale=6.0, noise=0.3), (0, 0.2, 0.01), (60, 2.2, 0.02), outline=0, bevel=0)
    for i, (x, y, kind) in enumerate(((-3.6, 3.2, "tree"), (-1.4, 5.0, "pine"), (1.9, 3.8, "tree"), (4.2, 5.5, "pine"), (6.5, 4.0, "tree"), (-6.5, 4.5, "tree"))):
        put(kind, x, y, s=0.9 + 0.1 * (i % 3))
    for x in (-2.4, 0.3, 3.2, 5.2):
        put("bush", x, 2.0 + (x % 2) * 0.4, s=0.8)
    put("bench", -1.6, 1.7)
    put("street_lamp", 2.9, 1.5, rot=180)
    put("trash_can", -0.4, 1.6, s=0.9)
    plane("pond", flat("#6fb6e6", 1.0) if not LIT else tex("pond", "noise", "#5aa7d8", "#78bde6", scale=0.8, noise=0.1, rough=0.15), (2.8, 9.0, 0.02), 6, sc=(1.3, 0.6))
    hills("#6aa84f", y=32)
    clouds()


def set_station(info):
    plane("ground", tex("gravel_tr", "noise", "#8a8378", "#6f695f", scale=5.0, noise=0.35), (0, 0, -0.9), 120)
    box("platform", tex("concrete", "brick", "#c7c2b8", "#bdb7ac", "#a39d92", scale=0.8, w=1.0, h=1.0, mortar=0.01), (0, -1.5, -0.45), (60, 6.0, 0.9), outline=0, bevel=0)
    box("edge", "#e9c46a", (0, 1.35, 0.005), (60, 0.25, 0.01), outline=0, bevel=0)
    for k in (-0.7, 0.7):
        box(f"rail{k}", "#8d99ae", (0, 3.4 + k, -0.78), (60, 0.08, 0.1), outline=0, bevel=0)
    for i in range(-20, 21):
        box(f"sleeper{i}", "#6b4a2e", (i * 0.8, 3.4, -0.86), (0.25, 2.2, 0.08), outline=0, bevel=0)
    put("train", 1.5, 3.4, z=-0.9)
    box("far_platform", tex("concrete", "brick", "#c7c2b8", "#bdb7ac", "#a39d92"), (0, 7.2, -0.45), (60, 3.0, 0.9), outline=0, bevel=0)
    for x in range(-12, 13, 4):
        box(f"pillar{x}", "#2b2d42", (x, 7.5, 1.5), (0.18, 0.18, 3.0))
    box("canopy", "#3a6ea5", (0, 7.4, 3.05), (30, 3.6, 0.15))
    put("clock", -1.5, 7.3, z=2.4)
    put("bench", -4.0, 7.5)
    put("sign", 3.0, 7.0, color="#3a6ea5")
    put("bench", -2.6, 0.9)
    put("sign", 4.2, 0.9, color="#3a6ea5")
    put("trash_can", 2.4, 0.9)
    skyline(y=24, n=12, color="#8f9bb3")


def set_beach(info):
    plane("sand", tex("sand", "noise", "#ecd9a8", "#dfc78f", scale=3.0, noise=0.25, rough=0.95), (0, 0, 0), 120)
    plane("sea", flat("#3f9bd1", 1.0) if not LIT else tex("sea", "noise", "#2f8fcc", "#4fb0e0", scale=0.25, stretch=(0.3, 1, 1), noise=0.1, rough=0.08), (0, 46, 0.03), 80, sc=(1, 1))
    box("foam", "#f1faee", (0, 6.0, 0.03), (80, 0.5, 0.02), outline=0, bevel=0)
    box("wet_sand", tex("wetsand", "noise", "#cdb57f", "#c2a86f", scale=3.0, noise=0.2, rough=0.4), (0, 5.0, 0.01), (80, 2.0, 0.01), outline=0, bevel=0)
    put("palm", -3.4, 2.6, s=1.0)
    put("palm", 4.0, 3.4, rot=40, s=1.15)
    put("umbrella", 1.8, 2.0, color="#e76f51")
    put("towel", 1.8, 1.9, rot=80, color="#2a9d8f")
    put("lifeguard_tower", -6.0, 4.5)
    put("rock", 6.0, 6.0)
    put("rock", -1.5, 5.6, s=0.6)
    put("bush", -5.0, 2.0, s=0.7, color="#6aa84f")
    clouds(y=40)


def set_factory(info):
    room(info, tex("factory_floor", "noise", "#9aa0a6", "#868c92", scale=1.2, noise=0.35),
         tex("brick_wall", "brick", "#9c4a3c", "#8a4034", "#c9c0b0", scale=1.6, w=0.5, h=0.2, mortar=0.03, noise=0.2, vertical=True), depth=5.5, width=8.0)
    for i, x in enumerate((-3.0, 0.0, 3.0)):
        put("window", x, 5.45, z=3.6, sky=info["sky"], w=2.0, h=1.8)
    box("stripe_floor", "#e9c46a", (0, 1.2, 0.004), (16, 0.12, 0.008), outline=0, bevel=0)
    put("conveyor", 0.0, 2.4, w=7.0)
    put("machine", -3.8, 3.8)
    put("machine", 3.6, 4.0, rot=-15, color="#4f6d7a")
    put("shelving", 5.6, 2.0, rot=-80)
    put("barrel", -2.4, 1.4)
    put("barrel", -1.9, 1.7, color="#e63946")
    put("crate", 2.6, 1.2)
    put("box_stack", 3.4, 1.4)
    put("traffic_cone", -1.0, 1.0)
    for i, x in enumerate((-3.0, 0.0, 3.0)):
        cyl(f"lamp_cord{i}", "#2b2d42", (x, 2.0, 4.2), 0.01, 2.0, outline=0)
        cyl(f"lamp_shade{i}", "#3d5a80", (x, 2.0, 4.0), 0.45, 0.3, r2=0.1)
        ball(f"lamp_bulb{i}", glow("#fff1c9", 1.7), (x, 2.0, 4.0), 0.1, outline=0)
    for i in range(3):
        cyl(f"pipe{i}", "#8d99ae", (-8, 5.2 - i * 0.3, 4.5 + i * 0.35), 0.1, 16, rot=(0, 90, 0), outline=0)


def set_farm(info):
    plane("field", tex("farm_grass", "noise", "#9cc65a", "#86b04a", scale=1.2, noise=0.35, rough=0.9), (0, 0, 0), 120)
    box("dirt_path", tex("dirt", "noise", "#a0907a", "#8f7f69", scale=3.0, noise=0.3), (0, 0.1, 0.01), (60, 2.4, 0.02), outline=0, bevel=0)
    put("fence", -2.0, 1.6, n=8)
    put("fence", 3.6, 1.6, n=6)
    put("barn", -1.5, 8.5)
    put("haystack", 2.8, 3.0)
    put("haystack", 3.9, 3.6, rot=20)
    put("tractor", 5.6, 5.0, rot=-25)
    put("tree", -5.5, 4.0)
    put("tree", 7.0, 8.0, s=1.2)
    for r in range(8):
        box(f"crop{r}", "#6a994e", (0, 13 + r * 1.3, 0.15), (40, 0.45, 0.3), outline=0, bevel=0)
    hills("#7cae4d", y=34)
    clouds()


SETS = {"living": set_living, "kitchen": set_kitchen, "office": set_office, "street": set_street,
        "park": set_park, "station": set_station, "beach": set_beach, "factory": set_factory, "farm": set_farm}
OUTDOOR = {"street", "park", "station", "beach", "farm"}
NIGHT = False


def build(name, info, props=(), night=False):
    """Build a set by name, then the job's extra props. Returns True when the set is known."""
    global NIGHT
    NIGHT = night
    f = SETS.get(name)
    if not f:
        return False
    f(info)
    for p in props or ():
        if not isinstance(p, dict):
            continue
        try:
            put(str(p.get("name", "")), float(p.get("x", 0)), float(p.get("y", 1.4)), float(p.get("rot", 0)),
                max(0.3, min(3.0, float(p.get("scale", 1.0)))), color=p.get("color") if isinstance(p.get("color"), str) and p.get("color", "").startswith("#") else None)
        except Exception as err:  # a bad prop never stops the render
            print("PROP_SKIPPED", p, err, flush=True)
    return True


# ------------------------------------------------------------------ living world (v3 F4)
def _drive(o, path, idx, expr):
    fc = o.driver_add(path, idx)
    fc.driver.type = "SCRIPTED"
    fc.driver.expression = expr  # simple expressions (sin, frame) run without Python scripts enabled
    return fc


def _top(o):
    """World position of the top centre of an object's bounding box."""
    from mathutils import Vector
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return (sum(p.x for p in pts) / 8, sum(p.y for p in pts) / 8, max(p.z for p in pts))


def _cycle(o, path):
    ad = o.animation_data
    if not ad or not ad.action:
        return
    try:
        curves = list(ad.action.fcurves)
    except AttributeError:  # Blender 5 layered actions
        curves = [fc for layer in ad.action.layers for strip in layer.strips for bag in strip.channelbags for fc in bag.fcurves]
    for fc in curves:
        if fc.data_path == path or path is None:
            fc.modifiers.new("CYCLES")


def puffs(name, at, color, n=5, period=72, rise=2.4, r=0.32, drift=0.5, phase=0):
    """A loop of smoke or steam puffs rising from a point: each ball grows, rises, drifts and shrinks."""
    mat = toon(color)
    for i in range(n):
        b = ball(f"{name}_puff{i}", mat, at, r, outline=0, sub=2)
        b.scale = (0, 0, 0)
        off = phase + i * period // n
        for f, u in ((0, 0.0), (period // 6, 0.25), (period // 2, 0.6), (period - 1, 1.0), (period, 1.0)):
            k = 0.0 if u in (0.0, 1.0) else (0.55 + 0.9 * u)
            b.scale = (k, k, k)
            b.location = (at[0] + drift * u + 0.12 * math.sin(i * 2.1), at[1] + 0.1 * u, at[2] + rise * u)
            b.keyframe_insert("scale", frame=f + off)
            b.keyframe_insert("location", frame=f + off)
        _cycle(b, None)


def animate():
    """Make the set move a little: trees and bushes sway, clouds drift, the sea and foam move,
    smoke and steam rise from pipes. Called once after build()."""
    bpy.context.view_layer.update()
    obs = list(bpy.data.objects)
    for k, o in enumerate(obs):
        n = o.name
        if o.type != "EMPTY" or "_" not in n:
            continue
        kind = n.rsplit("_", 1)[0]
        ph = round(0.7 * k, 2)
        if kind in ("tree", "pine", "palm"):
            amp = 0.03 if kind == "palm" else 0.016
            _drive(o, "rotation_euler", 0, f"sin(frame*0.07+{ph})*{amp}")
            _drive(o, "rotation_euler", 1, f"sin(frame*0.053+{ph + 1.3})*{amp * 1.4}")
        elif kind in ("bush", "haystack"):
            _drive(o, "rotation_euler", 1, f"sin(frame*0.09+{ph})*0.012")
        elif kind == "cloud":
            x0 = round(o.location.x, 3)
            _drive(o, "location", 0, f"{x0}+frame*{0.006 + 0.002 * (k % 3)}")
    for o in obs:
        if o.name == "foam" or o.name == "wet_sand":
            y0 = round(o.location.y, 3)
            _drive(o, "location", 1, f"{y0}+sin(frame*0.045)*0.22")
        elif o.name.endswith("mc_pipe"):
            puffs(o.name, _top(o), "#f1f1ee", n=5, period=80, rise=1.6, r=0.22, drift=0.25)
        elif o.name.endswith("tx_pipe"):
            puffs(o.name, _top(o), "#6b6b70", n=5, period=60, rise=2.0, r=0.2, drift=-0.6)
    for m in bpy.data.materials:
        if "sea" in m.name.lower() and m.node_tree:
            mp = next((nd for nd in m.node_tree.nodes if nd.type == "MAPPING"), None)
            if mp:
                fc = mp.inputs["Location"].driver_add("default_value", 0)
                fc.driver.type = "SCRIPTED"
                fc.driver.expression = "frame*0.003"
