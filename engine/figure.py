"""Designed cartoon characters for the Yanked engine (used by blender_scene.py).

A character with a "design" dict is built here instead of the old bean Toon. The design is
written by Claude from a text prompt in the factory app. Every part is generated from
code (no downloaded models) and rigged the same way as Toon, so all actions, walking,
blinking, looking and lip-sync keep working.

design keys (all optional):
  kind: human | animal | robot
  height 0.7-1.3, build: slim | average | stocky | round
  head: {shape: round|oval|square|long|pear|wide, size 0.8-1.4}
  skin: #hex (fur or metal colour for animals and robots), skin2: #hex (muzzle, belly)
  eyes: {style: round|almond|wide|sleepy|dots|led, size 0.7-1.4, spacing 0.8-1.25, color: #hex iris}
  brows: {style: thin|normal|bushy|none, color}
  nose: none|button|round|long|pointy|big|snout     ears: none|human|cat|dog|bunny|bear|mouse|fox
  mouth: {width 0.7-1.4}
  hair: {style: none|bald|buzz|short|messy|spiky|quiff|side_part|mohawk|bob|long|ponytail|pigtails|bun|afro|curly|mullet, color}
  facial_hair: none|stubble|mustache|beard|goatee
  top: {type: tshirt|hoodie|shirt|suit|jacket|sweater|dress|tank|uniform|labcoat|none, color, color2}
  bottom: {type: pants|jeans|shorts|skirt|none, color}
  shoes: {type: sneakers|boots|formal|none, color}
  hands: #hex (gloves), tail: none|cat|dog|fox|bunny|devil
  accessories: [glasses, sunglasses, tie, bowtie, cap, beanie, tophat, crown, headband, headphones,
                earrings, necklace, scarf, backpack, watch, freckles, blush, mole, lashes, antenna, badge]
  acc_color: #hex
"""
import math
import random
import zlib

import bmesh
import bpy
from mathutils import Vector

D = math.radians
OL = 0.011


def bind(**kw):
    globals().update(kw)


# ------------------------------------------------------------------ small helpers
def col(v, d):
    v = str(v or "")
    return v if len(v) == 7 and v[0] == "#" and all(c in "0123456789abcdefABCDEF" for c in v[1:]) else d


def shade(h, f):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) for i in (0, 2, 4)]
    c = [max(0, min(255, int(x * f if f < 1 else x + (255 - x) * (f - 1)))) for x in c]
    return "#%02x%02x%02x" % tuple(c)


def clamp(v, a, b, d):
    try:
        return max(a, min(b, float(v)))
    except (TypeError, ValueError):
        return d


def finish(o, color=None, mat=None, outline=OL, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), smooth=True):
    o.data.materials.append(mat or toon(color))
    if smooth:
        for p in o.data.polygons:
            p.use_smooth = True
    if outline:
        o.data.materials.append(outline_mat())
        md = o.modifiers.new("ol", "SOLIDIFY")
        md.thickness = outline
        md.offset = 1
        md.use_flip_normals = True
        md.material_offset = len(o.data.materials) - 1
        md.use_rim = False
    if parent:
        o.parent = parent
    o.location = loc
    o.rotation_euler = [D(a) for a in rot]
    o.scale = scale
    return o


def from_bm(name, bm):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    link(o)
    return o


def sphere_bm(seg=32, rings=16):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0)
    return bm


def blob(name, rx, ry, rz, color=None, deform=None, seg=32, rings=16, **kw):
    """Ellipsoid; deform(x, y, z) works on unit-sphere coordinates and returns new ones."""
    bm = sphere_bm(seg, rings)
    for v in bm.verts:
        x, y, z = v.co
        if deform:
            x, y, z = deform(x, y, z)
        v.co = Vector((x * rx, y * ry, z * rz))
    return finish(from_bm(name, bm), color, **kw)


def shell(name, rx, ry, rz, keep, color=None, thick=0.022, deform=None, seg=96, rings=48, **kw):
    """Part of an ellipsoid surface (keep(x, y, z) on unit coords), thickened inward. Used for hair, hats, beards."""
    bm = sphere_bm(seg, rings)
    inside = {v: bool(keep(*v.co)) for v in bm.verts}
    # Outside verts next to the kept part move onto the cut line (found by bisection along each edge),
    # so the edge of the hair/hat is smooth instead of following the sphere grid in steps.
    moves, gone = {}, []
    for v in bm.verts:
        if inside[v]:
            continue
        ins = [e.other_vert(v) for e in v.link_edges if inside[e.other_vert(v)]]
        if not ins:
            gone.append(v)
            continue
        acc = Vector((0, 0, 0))
        for u in ins:
            a, b = u.co.copy(), v.co.copy()
            lo, hi = 0.0, 1.0
            for _ in range(12):
                m = (lo + hi) / 2
                if keep(*a.lerp(b, m).normalized()):
                    lo = m
                else:
                    hi = m
            acc += a.lerp(b, lo).normalized()
        moves[v] = acc.normalized() if acc.length else v.co.copy()
    for v, p in moves.items():
        v.co = p
    bmesh.ops.delete(bm, geom=gone, context="VERTS")
    for v in bm.verts:
        x, y, z = v.co
        if deform:
            x, y, z = deform(x, y, z)
        v.co = Vector((x * rx, y * ry, z * rz))
    o = from_bm(name, bm)
    if thick:
        md = o.modifiers.new("th", "SOLIDIFY")
        md.thickness = thick
        md.offset = -1
        md.use_rim = True
    return finish(o, color, **kw)


def capsule(name, r_top, r_bot, length, color=None, seg=24, rings=12, **kw):
    """Rounded limb hanging down -Z from its origin (top sphere centre) by `length`."""
    bm = sphere_bm(seg, rings)
    for v in bm.verts:
        x, y, z = v.co
        if z >= -1e-6:
            v.co = Vector((x * r_top, y * r_top, z * r_top))
        else:
            v.co = Vector((x * r_bot, y * r_bot, z * r_bot - length))
    return finish(from_bm(name, bm), color, **kw)


def rbox(name, sx, sy, sz, color=None, bevel=0.35, **kw):
    """Rounded box with half-sizes sx, sy, sz."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
    o = from_bm(name, bm)
    md = o.modifiers.new("bv", "BEVEL")
    md.width = min(sx, sy, sz) * bevel
    md.segments = 4
    o.modifiers.move(0, 0) if False else None
    o = finish(o, color, **kw)
    # bevel must run before the outline shell
    if "ol" in o.modifiers:
        o.modifiers.move(o.modifiers.find("bv"), 0)
    return o


def cone(name, r1, r2, depth, color=None, seg=20, **kw):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r1, radius2=r2, depth=depth)
    return finish(from_bm(name, bm), color, **kw)


def ring(name, major, minor, color=None, **kw):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, major_segments=40, minor_segments=10)
    o = bpy.context.active_object
    o.name = name
    return finish(o, color, **kw)


def glow(color, strength=1.6):
    return flat(color, strength)


# ------------------------------------------------------------------ the character
class Figure:
    def __init__(self, c, x):
        d = c.get("design") or {}
        self.c, self.d, self.id, self.home = c, d, c["id"], x
        try:
            seed = int(d.get("seed"))
        except (TypeError, ValueError):
            seed = zlib.crc32(str(self.id).encode())
        self.rng = random.Random(seed)
        kind = d.get("kind", "human")
        self.kind = kind if kind in ("human", "animal", "robot") else "human"
        robot, animal = self.kind == "robot", self.kind == "animal"
        hf = clamp(d.get("height"), 0.7, 1.3, 1.0)
        build = d.get("build", "average")
        head = d.get("head") or {}
        hs = clamp(head.get("size"), 0.8, 1.4, 1.0)
        self.skin = skin = col(d.get("skin"), "#b8c2cc" if robot else "#d9a066" if animal else "#f1c27d")
        self.skin2 = col(d.get("skin2"), shade(skin, 1.45))
        top = d.get("top") or {}
        bottom = d.get("bottom") or {}
        shoes = d.get("shoes") or {}
        self.acc = set(a for a in (d.get("accessories") or []) if isinstance(a, str))
        self.acc_color = col(d.get("acc_color"), "#e6b422")
        hair = d.get("hair") or {}
        self.hair_color = col(hair.get("color"), "#3b2a20")
        ttype = top.get("type", "none" if (animal or robot) else "tshirt")
        tcol = col(top.get("color"), "#4a7bd0")
        tcol2 = col(top.get("color2"), "#ffffff" if ttype in ("suit", "jacket", "labcoat") else shade(tcol, 0.7))
        if ttype == "none":
            tcol = skin
        btype = bottom.get("type", "none" if (animal or robot) else "pants")
        bcol = col(bottom.get("color"), "#3b4252")
        if btype == "none":
            bcol = skin
        stype = shoes.get("type", "none" if animal else "sneakers")
        scol = col(shoes.get("color"), "#2d2f3a")
        hands = col(d.get("hands"), skin)

        # proportions (feet at z=0, facing -Y)
        r = 0.27 * hs
        hshape = head.get("shape", "square" if robot else "round")
        rx, ry, rz = {"oval": (0.92, 1.0, 1.12), "long": (0.86, 0.98, 1.25), "wide": (1.16, 1.0, 0.94),
                      "pear": (1.0, 1.0, 1.05), "square": (1.0, 0.95, 1.0)}.get(hshape, (1.0, 1.0, 1.0))
        rx, ry, rz = rx * r, ry * r, rz * r
        self.hr = (rx, ry, rz)
        leg = 0.5 * hf
        torso = 0.4 * (0.75 + 0.25 * hf)
        foot = 0.09
        hip = foot + leg
        sw = {"slim": 0.19, "average": 0.22, "stocky": 0.27, "round": 0.25}.get(build, 0.22)
        depth = {"slim": 0.13, "average": 0.15, "stocky": 0.17, "round": 0.2}.get(build, 0.15)
        self.tz = hip
        sh = hip + torso
        head_c = sh + 0.05 + rz * 0.95
        self.head_z = head_c
        self.h = head_c / 1.25

        self.root = empty(f"{self.id}_root", (x, 0, 0))
        self.bob = empty(f"{self.id}_bob", (0, 0, 0), self.root)
        self.tilt = empty(f"{self.id}_tilt", (0, 0, hip), self.bob)
        T = self.tilt
        L = lambda zz: zz - hip  # world z -> tilt-local z

        # ---- torso
        bulge = build == "round"

        def tdef(xx, yy, zz):
            k = 1 + 0.12 * zz if not bulge else 1 + 0.22 * (1 - zz * zz) - 0.06 * zz
            ky = 1 if not bulge else 1 + 0.3 * max(0.0, 1 - (zz + 0.25) ** 2) * (1 if yy < 0 else 0.3)
            return xx * k, yy * ky, zz

        if robot:
            self.torso = rbox(f"{self.id}_torso", sw, depth, torso * 0.55, tcol, parent=T, loc=(0, 0, L(hip + torso * 0.5)))
        else:
            self.torso = blob(f"{self.id}_torso", sw, depth, torso * 0.58, tcol, deform=tdef, parent=T, loc=(0, 0, L(hip + torso * 0.48)))
        # pelvis in trouser colour
        if ttype not in ("dress", "labcoat"):
            blob(f"{self.id}_pelvis", sw * 0.8, depth * 0.85, 0.1, bcol if btype != "skirt" else bcol, parent=T, loc=(0, 0, L(hip + 0.03)))
        # neck
        capsule(f"{self.id}_neck", 0.055 * (1.2 if robot else 1), 0.06, 0.06, shade(skin, 0.8) if robot else skin, outline=0, parent=T,
                loc=(0, 0.01, L(sh + 0.06)))
        self.clothes(T, L, ttype, tcol, tcol2, btype, bcol, sw, depth, hip, sh, torso)

        # ---- head
        self.headp = empty(f"{self.id}_head", (0, 0, L(head_c)), T)
        Hd = self.headp
        if hshape == "square":
            rbox(f"{self.id}_skull", rx, ry, rz, skin, bevel=0.5 if not robot else 0.3, parent=Hd)
        else:
            def hdef(xx, yy, zz):
                if hshape == "pear":
                    k = 1 + 0.16 * max(0.0, -zz)
                    return xx * k, yy * (1 + 0.05 * max(0.0, -zz)), zz
                return xx, yy, zz
            blob(f"{self.id}_skull", rx, ry, rz, skin, deform=hdef, seg=40, rings=20, parent=Hd)
        self.face_and_head(Hd, d, hs, robot, animal)
        self.hair_and_hats(Hd, hair.get("style", "none" if (robot or animal) else "short"))

        # ---- arms
        long_sleeve = ttype in ("hoodie", "shirt", "suit", "jacket", "sweater", "labcoat", "uniform")
        short_sleeve = ttype in ("tshirt", "dress")
        arm_col = shade(skin, 0.85) if robot else skin
        self.arms = {}
        for s in (-1, 1):
            shp = empty(f"{self.id}_sh{s}", (s * (sw * 0.93), 0, L(sh - 0.1)), T)
            blob(f"{self.id}_shoulder{s}", 0.058, 0.058, 0.058, tcol if ttype != "tank" and ttype != "none" else arm_col, parent=shp, outline=0)
            if long_sleeve:
                capsule(f"{self.id}_upper{s}", 0.062, 0.055, 0.42, tcol, parent=shp)
                ring(f"{self.id}_cuff{s}", 0.052, 0.014, tcol2, outline=0, parent=shp, loc=(0, 0, -0.42))
            else:
                capsule(f"{self.id}_upper{s}", 0.05, 0.043, 0.43, arm_col, parent=shp)
                if short_sleeve:
                    capsule(f"{self.id}_sleeve{s}", 0.068, 0.064, 0.1, tcol, parent=shp)
            # hand: mitten + thumb
            blob(f"{self.id}_hand{s}", 0.055, 0.04, 0.068, hands, parent=shp, loc=(0, 0, -0.5))
            blob(f"{self.id}_thumb{s}", 0.022, 0.022, 0.035, hands, parent=shp, loc=(-s * 0.03, -0.035, -0.47), rot=(0, s * 30, 0))
            if s == 1 and "watch" in self.acc:
                ring(f"{self.id}_watch", 0.05, 0.012, "#222831", outline=0, parent=shp, loc=(0, 0, -0.41))
            shp.rotation_euler = (0, D(-s * 12), 0)
            self.arms[s] = shp

        # ---- legs (on bob so they stay planted when the body tilts)
        self.legs = {}
        for s in (-1, 1):
            hp = empty(f"{self.id}_hip{s}", (s * sw * 0.45, 0, hip), self.bob)
            ll = leg - 0.03
            leg_skin = shade(skin, 0.85) if robot else skin
            if btype in ("pants", "jeans"):
                capsule(f"{self.id}_leg{s}", 0.08, 0.062, ll, bcol, parent=hp)
            else:
                capsule(f"{self.id}_leg{s}", 0.065, 0.05, ll, leg_skin, parent=hp)
                if btype == "shorts":
                    capsule(f"{self.id}_short{s}", 0.088, 0.08, 0.16, bcol, parent=hp)
            fz = -(hip - 0.055)
            if stype == "none":
                blob(f"{self.id}_foot{s}", 0.07, 0.1, 0.05, hands if animal else leg_skin, parent=hp, loc=(0, -0.03, fz))
            else:
                big = stype == "sneakers"
                blob(f"{self.id}_foot{s}", 0.075 if big else 0.065, 0.12 if big else 0.11, 0.06, scol, parent=hp, loc=(0, -0.035, fz),
                     deform=lambda xx, yy, zz: (xx, yy, max(zz, -0.55)))
                if big:
                    blob(f"{self.id}_sole{s}", 0.078, 0.122, 0.02, "#f4f4f4", parent=hp, loc=(0, -0.035, fz - 0.03), outline=0)
                if stype == "boots":
                    capsule(f"{self.id}_boot{s}", 0.07, 0.068, 0.1, scol, parent=hp, loc=(0, 0, fz + 0.15))
            self.legs[s] = hp

        if d.get("tail") and d.get("tail") != "none":
            self.make_tail(T, L, d["tail"], hip, depth)
        if "backpack" in self.acc:
            rbox(f"{self.id}_pack", sw * 0.75, 0.07, torso * 0.38, self.acc_color, parent=T, loc=(0, depth + 0.06, L(hip + torso * 0.55)))
            for s in (-1, 1):
                capsule(f"{self.id}_strap{s}", 0.018, 0.018, torso * 0.7, shade(self.acc_color, 0.7), outline=0, parent=T,
                        loc=(s * sw * 0.55, -depth * 0.55, L(sh - 0.02)), rot=(-8, 0, 0))

        # idle breathing
        dr = self.bob.driver_add("scale", 2).driver
        dr.type = "SCRIPTED"
        ph = RNG.uniform(0, 6)
        dr.expression = f"1+0.014*sin(frame/7+{ph:.2f})"
        dr2 = self.bob.driver_add("scale", 0).driver
        dr2.type = "SCRIPTED"
        dr2.expression = f"1-0.007*sin(frame/7+{ph:.2f})"

    # .............................................................. clothes
    def clothes(self, T, L, ttype, tcol, tcol2, btype, bcol, sw, depth, hip, sh, torso):
        i = self.id
        front = -depth * 0.92
        top_z = L(sh - 0.02)
        if ttype in ("tshirt", "sweater", "tank", "uniform"):
            ring(f"{i}_collar", 0.07, 0.016, tcol2, outline=0, parent=T, loc=(0, 0.005, L(sh + 0.02)), scale=(1, 0.9, 1))
        if ttype == "hoodie":
            shell(f"{i}_hood", sw * 0.78, 0.13, 0.12, lambda x, y, z: y > -0.25, tcol, thick=0.03, parent=T, loc=(0, 0.04, L(sh + 0.04)))
            blob(f"{i}_pocket", sw * 0.55, 0.012, torso * 0.12, shade(tcol, 0.88), outline=0, parent=T,
                 loc=(0, -depth * 1.04, L(hip + torso * 0.25)))
            for s in (-1, 1):
                capsule(f"{i}_string{s}", 0.008, 0.008, torso * 0.32, "#f2f2f2", outline=0, parent=T, loc=(s * 0.035, front + 0.01, top_z))
        if ttype in ("suit", "jacket", "labcoat"):
            # shirt V in front, lapels
            cone(f"{i}_shirtv", 0.075, 0.0, torso * 0.55, tcol2, outline=0, parent=T, loc=(0, front - 0.004, L(sh - torso * 0.27)),
                 rot=(180, 0, 0), scale=(1, 0.18, 1))
            for s in (-1, 1):
                cone(f"{i}_lapel{s}", 0.05, 0.0, torso * 0.42, shade(tcol, 0.78), outline=0.005, parent=T,
                     loc=(s * 0.06, front - 0.01, L(sh - torso * 0.24)), rot=(180, s * 12, 0), scale=(1, 0.15, 1))
            if ttype == "suit" and "bowtie" not in self.acc:
                self.acc.add("tie")
            for k in range(2):
                blob(f"{i}_btn{k}", 0.012, 0.006, 0.012, shade(tcol, 0.6), outline=0, parent=T, loc=(0.0, front - 0.012, L(hip + torso * (0.18 + 0.14 * k))))
        if ttype in ("shirt", "uniform"):
            for k in range(4):
                blob(f"{i}_btn{k}", 0.01, 0.005, 0.01, shade(tcol, 0.6), outline=0, parent=T, loc=(0, front - 0.012, L(hip + torso * (0.15 + 0.2 * k))))
            for s in (-1, 1):
                cone(f"{i}_col{s}", 0.045, 0.0, 0.07, shade(tcol, 1.15), outline=0.005, parent=T, loc=(s * 0.04, front + 0.04, L(sh + 0.01)),
                     rot=(160, s * 30, 0), scale=(1, 0.3, 1))
        if ttype == "uniform" or "badge" in self.acc:
            cone(f"{i}_badge", 0.03, 0.03, 0.006, "#f2c14e", seg=5, outline=0, parent=T, loc=(-sw * 0.45, front - 0.01, L(sh - torso * 0.25)), rot=(90, 0, 0))
        if ttype in ("dress", "labcoat"):
            r1, r2 = sw * 0.95, sw * (1.55 if ttype == "dress" else 1.25)
            ln = 0.32 if ttype == "dress" else 0.42
            cone(f"{i}_skirt", r2, r1, ln, tcol if ttype == "dress" else tcol, parent=T, loc=(0, 0, L(hip + 0.08 - ln / 2)), scale=(1, depth / sw * 1.05, 1))
        if btype == "skirt":
            cone(f"{i}_skirt", sw * 1.35, sw * 0.92, 0.22, bcol, parent=T, loc=(0, 0, L(hip - 0.04)), scale=(1, depth / sw * 1.1, 1))
        if "tie" in self.acc:
            c = self.acc_color if self.acc_color != "#e6b422" else "#c0392b"
            cone(f"{i}_tieknot", 0.022, 0.016, 0.03, c, outline=0.004, parent=T, loc=(0, front - 0.012, L(sh - 0.02)), rot=(180, 0, 0), scale=(1, 0.5, 1))
            cone(f"{i}_tie", 0.035, 0.012, torso * 0.5, c, seg=4, outline=0.004, parent=T, loc=(0, front - 0.012, L(sh - 0.04 - torso * 0.25)),
                 rot=(180, 0, 45), scale=(1, 0.35, 1))
        if "bowtie" in self.acc:
            c = self.acc_color if self.acc_color != "#e6b422" else "#c0392b"
            for s in (-1, 1):
                cone(f"{i}_bow{s}", 0.03, 0.0, 0.06, c, seg=4, outline=0.004, parent=T, loc=(s * 0.03, front - 0.01, L(sh - 0.01)), rot=(0, -s * 90, 0))
        if "necklace" in self.acc:
            ring(f"{i}_neck", 0.085, 0.008, self.acc_color, outline=0, parent=T, loc=(0, -0.01, L(sh - 0.005)), rot=(15, 0, 0))
        if "scarf" in self.acc:
            c = self.acc_color if self.acc_color != "#e6b422" else "#d64045"
            ring(f"{i}_scarf", 0.075, 0.035, c, parent=T, loc=(0, 0, L(sh + 0.03)))
            capsule(f"{i}_scarft", 0.032, 0.03, 0.16, c, parent=T, loc=(0.05, front + 0.03, L(sh)), rot=(8, 0, 6))

    # .............................................................. face
    def face_and_head(self, Hd, d, hs, robot, animal):
        i = self.id
        rx, ry, rz = self.hr
        fs = ry / 0.44  # face units: same numbers as the old Toon face, scaled to this head
        self.fs = fs
        F = self.face = empty(f"{i}_face", (0, 0, 0), Hd)
        F.scale = (fs, fs, fs)
        square = (d.get("head") or {}).get("shape") == "square" or robot

        def surf(xr, zr):  # front surface y (real units) at real x, z
            if square:
                return -ry * 0.98
            k = 1 - (xr / rx) ** 2 - (zr / rz) ** 2
            return -ry * math.sqrt(max(0.04, k))

        cv = lambda v: v / fs  # real -> face units
        eyes = d.get("eyes") or {}
        es = clamp(eyes.get("size"), 0.7, 1.45, 1.0)
        sp = clamp(eyes.get("spacing"), 0.8, 1.25, 1.0)
        style = eyes.get("style", "led" if robot else "round")
        iris = col(eyes.get("color"), "#6fd6ff" if robot else "#5b3a29")
        ex, ez = 0.145 * sp, 0.04
        self.eyes, self.pupils = [], []
        for s in (-1, 1):
            xr, zr = ex * s * fs, ez * fs
            base = empty(f"{i}_eyeb{s}", (s * ex, cv(surf(xr, zr)) + 0.03, ez), F)
            base.scale = (es * 0.82, es * 0.82, es * 0.82)
            if not square:  # turn each eye to follow the curve of the head
                nx, ny = xr / (rx * rx), surf(xr, zr) / (ry * ry)
                base.rotation_euler = (0, 0, math.atan2(nx, -ny) * 0.85)
            ep = empty(f"{i}_eye{s}", (0, 0, 0), base)
            wsc = {"almond": (0.13, 0.07, 0.1), "wide": (0.13, 0.07, 0.16), "sleepy": (0.115, 0.07, 0.13)}.get(style, (0.115, 0.07, 0.14))
            if style == "led":
                blob(f"{i}_eyew{s}", 0.11, 0.03, 0.12, mat=glow(iris, 1.8), outline=0, parent=ep)
                pu = blob(f"{i}_pup{s}", 0.035, 0.015, 0.045, mat=glow("#ffffff", 2.2), outline=0, parent=ep, loc=(0, -0.03, -0.01))
            elif style == "dots":
                pu = blob(f"{i}_pup{s}", 0.055, 0.03, 0.07, mat=flat("#14141a"), outline=0, parent=ep, loc=(0, -0.03, -0.01))
                blob(f"{i}_glint{s}", 0.016, 0.01, 0.02, mat=flat("#ffffff", 1.5), outline=0, parent=pu, loc=(0.02, -0.026, 0.025))
            else:
                blob(f"{i}_eyew{s}", *wsc, mat=flat("#ffffff"), outline=0.012, parent=ep)
                iz = 0.075 if style != "almond" else 0.065
                pu = blob(f"{i}_pup{s}", 0.062, 0.03, iz, mat=flat(iris), outline=0, parent=ep, loc=(0, -0.06, -0.01))
                blob(f"{i}_pupil{s}", 0.034, 0.018, iz * 0.55, mat=flat("#111116"), outline=0, parent=pu, loc=(0, -0.012, 0))
                blob(f"{i}_glint{s}", 0.017, 0.01, 0.021, mat=flat("#ffffff", 1.5), outline=0, parent=pu, loc=(0.024, -0.026, 0.028))
                if style == "sleepy":
                    shell(f"{i}_lid{s}", wsc[0] * 1.08, wsc[1] * 1.15, wsc[2] * 1.08, lambda x, y, z: z > 0.05, self.skin, thick=0.0, outline=0.006, parent=ep)
            if "lashes" in self.acc:
                for k in range(2):
                    cone(f"{i}_lash{s}{k}", 0.012, 0.0, 0.05, "#15151c", seg=6, outline=0, parent=ep,
                         loc=(s * (0.08 + 0.03 * k), -0.03, 0.11 - 0.025 * k), rot=(0, s * (50 + 25 * k), 0))
            self.eyes.append(ep)
            self.pupils.append(pu)
        # brows
        brows = d.get("brows") or {}
        bst = brows.get("style", "none" if robot else "normal")
        bcol = col(brows.get("color"), self.hair_color if not animal else shade(self.skin, 0.55))
        self.bz = ez + 0.14 * es * 0.82 + 0.035
        self.brows = []
        bsx, bsz = {"thin": (0.075, 0.011), "bushy": (0.1, 0.032), "none": (0.0, 0.0)}.get(bst, (0.085, 0.019))
        for s in (-1, 1):
            if bst == "none":
                b = empty(f"{i}_brow{s}", (s * ex, cv(surf(ex * fs, self.bz * fs)), self.bz), F)
            else:
                b = rbox(f"{i}_brow{s}", bsx, 0.015, bsz, mat=flat(bcol), bevel=0.45, outline=0, parent=F,
                         loc=(s * ex, cv(surf(ex * s * fs, self.bz * fs)) - 0.01, self.bz))
            self.brows.append(b)
        # nose / snout
        nose = d.get("nose", "snout" if animal else "none" if robot else "button")
        mz = -0.2
        my = None
        if nose == "snout":
            mr = (rx * 0.5, ry * 0.36, rz * 0.36)
            sy, sz = surf(0, -0.32 * rz) - mr[1] * 0.35, -0.32 * rz
            blob(f"{i}_muzzle", *mr, self.skin2, parent=Hd, loc=(0, sy, sz))
            blob(f"{i}_nose", rx * 0.17, ry * 0.12, rz * 0.11, mat=flat("#1d1a1f"), outline=0.006, parent=Hd, loc=(0, sy - mr[1] * 0.9, sz + mr[2] * 0.45))
            my = cv(sy - mr[1] * 0.92)
            mz = cv(sz - mr[2] * 0.25)
            if (d.get("ears") or "") in ("cat", "fox"):
                for s in (-1, 1):
                    for k in (-1, 1):
                        capsule(f"{i}_wh{s}{k}", 0.004, 0.004, 0.14, "#2a2a33", outline=0, parent=Hd,
                                loc=(s * mr[0] * 0.8, sy - mr[1] * 0.6, sz + 0.01 * k), rot=(0, s * (-80 - 12 * k), 0))
        elif nose != "none":
            nz = -0.07
            nsz = {"button": (0.045, 0.04, 0.04), "round": (0.065, 0.06, 0.06), "big": (0.09, 0.085, 0.085), "long": (0.045, 0.11, 0.05),
                   "pointy": (0.04, 0.09, 0.04)}.get(nose, (0.045, 0.04, 0.04))
            ny = cv(surf(0, nz * fs)) - nsz[1] * 0.55
            if nose == "pointy":
                cone(f"{i}_nose", 0.045, 0.0, 0.12, shade(self.skin, 0.95), outline=0.01, parent=F, loc=(0, ny - 0.02, nz), rot=(90, 0, 0))
            else:
                blob(f"{i}_nose", *nsz, shade(self.skin, 0.93), outline=0.01, parent=F, loc=(0, ny, nz))
        # mouth (lip-sync scales it)
        mw = clamp((d.get("mouth") or {}).get("width"), 0.7, 1.4, 1.0)
        self.mouth_w = 0.11 * mw
        if my is None:
            my = cv(surf(0, mz * fs)) - 0.01
        # unit mesh + object scale, because lip-sync animates the object's scale
        if robot:
            self.mouth = blob(f"{i}_mouth", 1, 1, 1, mat=glow(iris, 1.6), outline=0, parent=F, loc=(0, my, mz), scale=(self.mouth_w, 0.02, 0.02))
        else:
            self.mouth = blob(f"{i}_mouth", 1, 1, 1, mat=flat("#4a1426"), outline=0, parent=F, loc=(0, my, mz), scale=(self.mouth_w, 0.03, 0.02))
            blob(f"{i}_tongue", 1, 1, 1, mat=flat("#ff8a99"), outline=0, parent=self.mouth, loc=(0, 0.004, -0.4), scale=(0.6, 0.5, 0.45))
        # cheeks, freckles, mole
        if "blush" in self.acc or (not robot and "noblush" not in self.acc and self.kind == "human" and self.rng.random() < 0.0):
            pass
        if "blush" in self.acc:
            for s in (-1, 1):
                xr, zr = 0.27 * s * fs * sp, -0.1 * fs
                blob(f"{i}_cheek{s}", 0.06, 0.02, 0.035, mat=flat("#ff9aa8"), outline=0, parent=F, loc=(0.27 * s * sp, cv(surf(xr, zr)) + 0.005, -0.1))
        if "freckles" in self.acc:
            for s in (-1, 1):
                for k in range(3):
                    fx, fz = s * (0.2 + 0.05 * k) * sp, -0.07 - 0.02 * (k % 2)
                    blob(f"{i}_frk{s}{k}", 0.012, 0.006, 0.012, mat=flat(shade(self.skin, 0.6)), outline=0, parent=F,
                         loc=(fx, cv(surf(fx * fs, fz * fs)) + 0.002, fz))
        if "mole" in self.acc:
            blob(f"{i}_mole", 0.012, 0.006, 0.012, mat=flat("#3a2418"), outline=0, parent=F, loc=(0.12, cv(surf(0.12 * fs, -0.17 * fs)) + 0.002, -0.17))
        # facial hair
        fh = d.get("facial_hair", "none")
        hcol = self.hair_color
        if fh in ("mustache", "beard"):
            for s in (-1, 1):
                blob(f"{i}_stache{s}", 0.075, 0.03, 0.03, hcol, outline=0.006, parent=F, loc=(s * 0.055, my - 0.012, mz + 0.055), rot=(0, s * 12, 0))
        if fh in ("beard", "stubble"):
            mzr = mz * fs / rz

            def keep(x, y, z):
                if z > -0.05 or y > 0.55:
                    return False
                return not (y < -0.3 and abs(x) < 0.38 and mzr - 0.2 < z < mzr + 0.2)
            shell(f"{i}_beard", rx * (1.07 if fh == "beard" else 1.01), ry * (1.1 if fh == "beard" else 1.01), rz * (1.08 if fh == "beard" else 1.01),
                  keep, hcol if fh == "beard" else shade(self.skin, 0.78), thick=0.03 if fh == "beard" else 0.0,
                  outline=OL if fh == "beard" else 0, parent=Hd)
        if fh == "goatee":
            blob(f"{i}_goatee", 0.06, 0.035, 0.06, hcol, outline=0.006, parent=F, loc=(0, my + 0.01, mz - 0.11))
        # glasses
        if "glasses" in self.acc or "sunglasses" in self.acc:
            gy = cv(surf(ex * fs, ez * fs)) - 0.05 * es
            for s in (-1, 1):
                ring(f"{i}_gl{s}", 0.125 * es * 0.82, 0.016, mat=flat("#1a1a22"), outline=0, parent=F, loc=(s * ex, gy, ez), rot=(90, 0, 0))
                if "sunglasses" in self.acc:
                    blob(f"{i}_lens{s}", 0.125 * es * 0.82, 0.01, 0.115 * es * 0.82, mat=flat("#111116"), outline=0, parent=F, loc=(s * ex, gy, ez))
            blob(f"{i}_glb", max(0.02, ex - 0.13 * es * 0.82) + 0.01, 0.012, 0.012, mat=flat("#1a1a22"), outline=0, parent=F, loc=(0, gy, ez + 0.02))
        # ears
        ears = d.get("ears", "none" if robot else "human" if not animal else "bear")
        self.make_ears(Hd, ears)
        if robot:
            for s in (-1, 1):
                capsule(f"{i}_bolt{s}", 0.045, 0.045, 0.05, shade(self.skin, 0.7), parent=Hd, loc=(s * (rx + 0.02), 0, 0), rot=(0, s * 90, 0))
        if "earrings" in self.acc:
            for s in (-1, 1):
                blob(f"{i}_earring{s}", 0.018, 0.018, 0.018, mat=flat(self.acc_color, 1.2), outline=0, parent=Hd, loc=(s * rx * 1.0, 0.0, -0.45 * rz))

    def make_ears(self, Hd, ears):
        i, (rx, ry, rz) = self.id, self.hr
        inner = "#f5a3b5"
        for s in (-1, 1):
            if ears == "human":
                blob(f"{i}_ear{s}", 0.035, 0.05, 0.07, self.skin, parent=Hd, loc=(s * rx * 1.06, 0.03, -0.08 * rz), rot=(0, 0, s * 10))
            elif ears in ("cat", "fox"):
                big = 1.25 if ears == "fox" else 1.0
                cone(f"{i}_ear{s}", 0.09 * big, 0.0, 0.17 * big, self.skin, seg=4 if False else 16, parent=Hd,
                     loc=(s * rx * 0.55, 0.02, rz * 0.88), rot=(0, s * 22, 0), scale=(1, 0.5, 1))
                cone(f"{i}_eari{s}", 0.05 * big, 0.0, 0.1 * big, mat=flat(inner if ears == "cat" else "#fff3e6"), outline=0, parent=Hd,
                     loc=(s * rx * 0.55, -0.02, rz * 0.86), rot=(0, s * 22, 0), scale=(1, 0.3, 1))
            elif ears == "dog":
                blob(f"{i}_ear{s}", 0.07, 0.035, 0.15, shade(self.skin, 0.75), parent=Hd, loc=(s * rx * 0.98, 0.03, 0.1 * rz), rot=(0, s * 18, 0))
            elif ears == "bunny":
                blob(f"{i}_ear{s}", 0.055, 0.03, 0.2, self.skin, parent=Hd, loc=(s * rx * 0.35, 0.02, rz + 0.17), rot=(0, s * 10, 0))
                blob(f"{i}_eari{s}", 0.03, 0.02, 0.15, mat=flat(inner), outline=0, parent=Hd, loc=(s * rx * 0.35, -0.012, rz + 0.17), rot=(0, s * 10, 0))
            elif ears == "bear":
                blob(f"{i}_ear{s}", 0.07, 0.04, 0.07, self.skin, parent=Hd, loc=(s * rx * 0.72, 0.03, rz * 0.8))
                blob(f"{i}_eari{s}", 0.04, 0.02, 0.04, mat=flat(self.skin2), outline=0, parent=Hd, loc=(s * rx * 0.72, -0.01, rz * 0.8))
            elif ears == "mouse":
                blob(f"{i}_ear{s}", 0.13, 0.03, 0.13, self.skin, parent=Hd, loc=(s * rx * 0.85, 0.04, rz * 0.75))
                blob(f"{i}_eari{s}", 0.09, 0.02, 0.09, mat=flat(inner), outline=0, parent=Hd, loc=(s * rx * 0.85, 0.015, rz * 0.75))

    # .............................................................. hair and hats
    def hair_and_hats(self, Hd, style):
        i, (rx, ry, rz), c = self.id, self.hr, self.hair_color
        hats = [h for h in ("cap", "beanie", "tophat", "crown", "headband", "headphones") if h in self.acc]
        hatted = any(h in ("cap", "beanie", "tophat") for h in hats)
        rng = self.rng

        square = (self.d.get("head") or {}).get("shape") == "square" or self.kind == "robot"
        sq = (lambda x, y, z: tuple(v / max(abs(x), abs(y), abs(z), 1e-3) ** 0.85 for v in (x, y, z))) if square else None

        def zcut(x, y, front=0.58, back=-0.5):
            t = min(1.0, max(0.0, (y + 0.6) / 1.1))
            return front + (back - front) * t + (0.025 * math.sin(x * 9) if y < -0.3 else 0)

        def cap_keep(front=0.58, back=-0.5):
            return lambda x, y, z: z > zcut(x, y, front, back) or (abs(x) > 0.82 and z > -0.2 and y > -0.1)

        if style in ("short", "messy", "spiky", "quiff", "side_part", "long", "ponytail", "pigtails", "bun", "curly", "mullet", "buzz"):
            sc = 1.03 if style == "buzz" else 1.07
            shell(f"{i}_hair", rx * sc, ry * sc, rz * sc, cap_keep(0.62 if style == "side_part" else 0.58), c,
                  thick=0.01 if style == "buzz" else 0.03, deform=sq, parent=Hd)
        elif style == "bob":
            shell(f"{i}_hair", rx * 1.12, ry * 1.1, rz * 1.08,
                  lambda x, y, z: (z > 0.42 + 0.04 * math.sin(x * 13)) or (y > -0.35 and z > -0.6), c, thick=0.035, deform=sq, parent=Hd)
        elif style == "afro" and not hatted:
            def lump(x, y, z):
                k = 1 + 0.06 * math.sin(7 * x + 3) * math.sin(6 * z + 1) + 0.05 * math.sin(9 * y)
                return x * k, y * k, z * k
            shell(f"{i}_hair", rx * 1.45, ry * 1.35, rz * 1.3, lambda x, y, z: not (y < -0.45 and z < 0.25), c, thick=0.04, deform=lump,
                  parent=Hd, loc=(0, ry * 0.12, rz * 0.3))
        if style == "afro" and hatted:
            shell(f"{i}_hair", rx * 1.08, ry * 1.08, rz * 1.08, cap_keep(), c, thick=0.03, parent=Hd)
        if not hatted:
            if style == "messy":
                for k in range(14):
                    p = Vector((rng.uniform(-0.75, 0.75), rng.uniform(-0.75, 0.6), 0.9)).normalized()
                    lean = rng.uniform(-25, 25)
                    cone(f"{i}_tuft{k}", 0.038, 0.0, 0.085, c, outline=0.008, parent=Hd, loc=(p.x * rx * 1.04, p.y * ry * 1.04, p.z * rz * 1.04),
                         rot=(math.degrees(-p.y) * 1.2 - 12, math.degrees(p.x) * 1.2 + lean, 0), scale=(1, 0.55, 1))
            if style == "spiky":
                for k in range(9):
                    a = (k / 9) * 2 * math.pi
                    p = Vector((math.cos(a) * 0.45, math.sin(a) * 0.45 + 0.1, 0.85)).normalized()
                    cone(f"{i}_spike{k}", 0.065, 0.0, 0.2, c, parent=Hd, loc=(p.x * rx, p.y * ry, p.z * rz),
                         rot=(math.degrees(-p.y) * 1.1, math.degrees(p.x) * 1.1, 0))
            if style == "quiff":
                blob(f"{i}_quiff", rx * 0.62, ry * 0.38, rz * 0.3, c, parent=Hd, loc=(0, -ry * 0.55, rz * 0.88), rot=(-28, 0, 0))
            if style == "side_part":
                blob(f"{i}_swoop", rx * 0.75, ry * 0.4, rz * 0.22, c, parent=Hd, loc=(rx * 0.2, -ry * 0.62, rz * 0.7), rot=(-25, 0, -12))
            if style == "mohawk":
                for k in range(6):
                    t = -0.55 + k * 0.28
                    p = Vector((0, t, math.sqrt(max(0.05, 1 - t * t)))).normalized()
                    cone(f"{i}_mohawk{k}", 0.06, 0.0, 0.2, c, parent=Hd, loc=(0, p.y * ry, p.z * rz), rot=(math.degrees(-p.y), 0, 0),
                         scale=(0.45, 1, 1))
            if style == "bun":
                blob(f"{i}_bun", rx * 0.42, rx * 0.42, rx * 0.4, c, parent=Hd, loc=(0, ry * 0.45, rz * 1.02))
            if style == "curly":
                for k in range(18):
                    a, b = rng.uniform(0, 2 * math.pi), rng.uniform(0.15, 1.0)
                    p = Vector((math.cos(a) * (1 - b * b) ** 0.5, math.sin(a) * (1 - b * b) ** 0.5 * 0.9 + 0.1, b)).normalized()
                    if p.y < -0.5 and p.z < 0.5:
                        continue
                    blob(f"{i}_curl{k}", rx * 0.2, rx * 0.2, rx * 0.2, c, outline=0.008, parent=Hd, loc=(p.x * rx * 1.08, p.y * ry * 1.08, p.z * rz * 1.08))
        if style in ("long", "mullet"):
            ln = 1.35 if style == "long" else 0.85
            blob(f"{i}_back", rx * 1.0, ry * 0.42, rz * ln * 0.75, c, parent=Hd, loc=(0, ry * 0.55, -rz * (ln - 0.75)))
            if style == "long":
                for s in (-1, 1):
                    capsule(f"{i}_lock{s}", rx * 0.26, rx * 0.2, rz * 1.15, c, parent=Hd, loc=(s * rx * 0.88, ry * 0.05, rz * 0.15))
        if style == "ponytail":
            blob(f"{i}_tie", rx * 0.16, rx * 0.16, rx * 0.16, self.acc_color, outline=0.006, parent=Hd, loc=(0, ry * 1.02, rz * 0.25))
            capsule(f"{i}_tail", rx * 0.28, rx * 0.12, rz * 1.1, c, parent=Hd, loc=(0, ry * 1.15, rz * 0.2), rot=(-25, 0, 0))
        if style == "pigtails":
            for s in (-1, 1):
                capsule(f"{i}_pig{s}", rx * 0.24, rx * 0.12, rz * 0.9, c, parent=Hd, loc=(s * rx * 1.02, ry * 0.15, rz * 0.2), rot=(0, s * -28, 0))
        # hats
        ac = self.acc_color if self.acc_color != "#e6b422" else "#d64045"
        if "cap" in self.acc:
            shell(f"{i}_cap", rx * 1.12, ry * 1.12, rz * 1.12, lambda x, y, z: z > 0.22, ac, thick=0.025, deform=sq, parent=Hd)
            blob(f"{i}_brim", rx * 0.75, ry * 0.55, 0.018, ac, parent=Hd, loc=(0, -ry * 0.95, rz * 0.3), rot=(-8, 0, 0))
        if "beanie" in self.acc:
            shell(f"{i}_beanie", rx * 1.13, ry * 1.13, rz * 1.16, lambda x, y, z: z > 0.05, ac, thick=0.03, parent=Hd)
            ring(f"{i}_bfold", rx * 1.08, 0.035, shade(ac, 0.8), parent=Hd, loc=(0, 0, rz * 0.12), scale=(1, ry / rx, 1))
            blob(f"{i}_pom", 0.06, 0.06, 0.06, "#f4f4f4", parent=Hd, loc=(0, 0, rz * 1.2))
        if "tophat" in self.acc:
            capsule(f"{i}_tophat", rx * 0.62, rx * 0.62, 0.001, "#1f1f27", parent=Hd, loc=(0, 0, rz * 0.9), scale=(1, 1, 1))
            cone(f"{i}_hatbody", rx * 0.6, rx * 0.62, rz * 0.9, "#1f1f27", parent=Hd, loc=(0, 0, rz * 1.3))
            cone(f"{i}_hatbrim", rx * 1.0, rx * 1.0, 0.02, "#1f1f27", parent=Hd, loc=(0, 0, rz * 0.88))
            cone(f"{i}_hatband", rx * 0.615, rx * 0.635, 0.05, ac, outline=0, parent=Hd, loc=(0, 0, rz * 0.96))
        if "crown" in self.acc:
            cone(f"{i}_crown", rx * 0.55, rx * 0.6, 0.08, mat=flat("#f2c14e", 1.1), outline=0.008, parent=Hd, loc=(0, 0, rz * 1.02))
            for k in range(5):
                a = k / 5 * 2 * math.pi
                cone(f"{i}_cpt{k}", 0.03, 0.0, 0.07, mat=flat("#f2c14e", 1.1), outline=0.005, parent=Hd,
                     loc=(math.cos(a) * rx * 0.55, math.sin(a) * rx * 0.55, rz * 1.02 + 0.07))
        if "headband" in self.acc:
            ring(f"{i}_hband", rx * 1.04, 0.025, ac, outline=0.006, parent=Hd, loc=(0, 0, rz * 0.45), rot=(-12, 0, 0), scale=(1, ry / rx, 1))
        if "headphones" in self.acc:
            arc = ring(f"{i}_hpband", rx * 1.14, 0.022, "#2b2d42", parent=Hd, loc=(0, 0.02, 0.0), rot=(90, 0, 0), scale=(1, rz / rx * 1.12, 1))
            bm = bmesh.new()
            bm.from_mesh(arc.data)
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < -0.02], context="VERTS")
            bm.to_mesh(arc.data)
            bm.free()
            for s in (-1, 1):
                capsule(f"{i}_hpcup{s}", 0.075, 0.075, 0.04, ac, parent=Hd, loc=(s * (rx + 0.04), 0.02, -0.02), rot=(0, s * 90, 0))
        if "antenna" in self.acc or (self.kind == "robot" and "noantenna" not in self.acc):
            capsule(f"{i}_ant", 0.012, 0.012, 0.15, "#5c6370", outline=0, parent=Hd, loc=(0, 0, rz + 0.15))
            blob(f"{i}_antb", 0.035, 0.035, 0.035, mat=glow("#ff5a5f", 2.0), outline=0.006, parent=Hd, loc=(0, 0, rz + 0.17))

    def make_tail(self, T, L, kind, hip, depth):
        i, c = self.id, self.skin
        base = (0, depth + 0.02, L(hip + 0.08))
        if kind == "bunny":
            blob(f"{i}_tail", 0.07, 0.07, 0.07, "#f7f7f7", parent=T, loc=base)
        elif kind == "fox":
            blob(f"{i}_tail", 0.09, 0.09, 0.26, c, parent=T, loc=(0, depth + 0.15, L(hip + 0.12)), rot=(-55, 0, 0))
            blob(f"{i}_tailtip", 0.06, 0.06, 0.08, "#fafafa", parent=T, loc=(0, depth + 0.33, L(hip + 0.26)), rot=(-55, 0, 0))
        elif kind == "devil":
            capsule(f"{i}_tail", 0.018, 0.015, 0.35, "#b3242b", parent=T, loc=base, rot=(-130, 0, 0))
            cone(f"{i}_tailtip", 0.05, 0.0, 0.08, "#b3242b", seg=4, parent=T, loc=(0, depth + 0.3, L(hip + 0.32)), rot=(-40, 0, 0))
        else:  # cat / dog
            ln = 0.42 if kind == "cat" else 0.22
            capsule(f"{i}_tail", 0.035, 0.022, ln, c, parent=T, loc=base, rot=(-140 if kind == "cat" else -125, 0, 0))
