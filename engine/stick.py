"""Stickman characters for the Yanked engine (v3 F3, the "slim dressed" look Yasser picked).

A cast member with a "stick" dict is built here (blender_scene.make_char). Our own look: an off-white
round head with an ink outline, a face drawn with ink strokes that changes with the mood, a slim
dressed body with bending elbows and knees, white mitten hands and a costume kit. Same rig interface
as figure.Figure and the old Toon, so every action, walk, blink, look and lip-sync keeps working.

stick keys (all optional):
  build: slim | average | broad          age: kid | adult | old          height: 0.85-1.15
  skin: #hex head and hands (default off-white #f3efe6; keep it for the house look)
  hair: {style: none|short|buzz|spiky|bun|ponytail|long|curly|bald, color}
  headwear: {type: none|army_helmet|hard_hat|cap|pilot_cap|chef_hat|beret|top_hat|beanie, color}
  top: {type: tshirt|shirt|sweater|hoodie|jacket|suit|uniform|coat|labcoat|overalls|dress, color, color2}
  bottom: {type: pants|shorts|skirt, color}            shoes: {type: shoes|boots|sneakers, color}
  facial_hair: none|handlebar|walrus|beard|stubble  (mustaches are always wide or curled, never a short square one)
  glasses: none|round|square|sunglasses
  extras: [tie, bowtie, scarf, badge, backpack, blush, freckles, lashes, earrings]
  acc_color: #hex (tie, bow tie, scarf, backpack)        hands: #hex (gloves)        seed: int

Faces (beat field "face"): neutral, happy, laugh, sad, angry, scared, surprised, smug, confused, tired,
embarrassed. The speaker's face changes at the start of its beat and stays until its next beat
(laugh and surprised go back to neutral after the beat). While a character speaks, the drawn mouth is
replaced by the lip-sync mouth.
"""
import bisect
import math
import random
import zlib

import bmesh
import bpy
from mathutils import Vector

from figure import blob, capsule, clamp, col, cone, finish, from_bm, ring, shade, shell, sphere_bm

D = math.radians
HEAD = "#f3efe6"
INK = "#141418"
MOUTH = "#2a1216"
RF = 0.44  # head radius in face units (the face numbers of the old Toon; the face empty scales them)

TOPS = ("tshirt", "shirt", "sweater", "hoodie", "jacket", "suit", "uniform", "coat", "labcoat", "overalls", "dress")
TOP_COL = {"tshirt": "#3f7cc4", "shirt": "#e9e4d8", "sweater": "#b5523b", "hoodie": "#6c5b7b", "jacket": "#4a5568",
           "suit": "#2f3542", "uniform": "#5f6e45", "coat": "#7a5c3e", "labcoat": "#f4f4ef", "overalls": "#3b5f8a",
           "dress": "#3d8fb8"}
HATS = ("none", "army_helmet", "hard_hat", "cap", "pilot_cap", "chef_hat", "beret", "top_hat", "beanie")
HAT_COL = {"army_helmet": "#5a6840", "hard_hat": "#f2c230", "cap": "#c8423b", "pilot_cap": "#6b4a2f",
           "chef_hat": "#f7f6f0", "beret": "#8e2b35", "top_hat": "#22222a", "beanie": "#d06a3a"}
HAIRS = ("none", "short", "buzz", "spiky", "bun", "ponytail", "long", "curly", "bald")
FACIAL = ("none", "handlebar", "walrus", "beard", "stubble")

# face name -> brows, drawn mouth, eye style, eye scale (x, z), extras shown
FACES = {
    "neutral": dict(brow="none", mouth="soft", eyes="dot", es=(1.0, 1.0)),
    "happy": dict(brow="lift", mouth="smile", eyes="dot", es=(1.0, 1.0)),
    "laugh": dict(brow="lift", mouth="grin", eyes="arc", es=(1.0, 1.0)),
    "sad": dict(brow="sad", mouth="frown", eyes="dot", es=(1.0, 0.9)),
    "angry": dict(brow="angry", mouth="angry", eyes="dot", es=(1.0, 0.82)),
    "scared": dict(brow="scared", mouth="wavy", eyes="dot", es=(1.12, 1.25), fx=("sweat",)),
    "surprised": dict(brow="up", mouth="o", eyes="dot", es=(1.15, 1.35)),
    "smug": dict(brow="smug", mouth="smirk", eyes="lid", es=(1.0, 0.5)),
    "confused": dict(brow="confused", mouth="wavy", eyes="dot", es=(1.0, 1.0)),
    "tired": dict(brow="low", mouth="flat", eyes="lid", es=(1.0, 0.5)),
    "embarrassed": dict(brow="sad", mouth="wavy", eyes="dot", es=(1.0, 0.9), fx=("blush", "sweat")),
}
# brow pose per side (left = -x, right = +x): (inner end down in radians, + = angry / - = worried; lift in face units)
BROWS = {
    "none": ((0, 0), (0, 0)), "lift": ((0, 0.02), (0, 0.02)), "up": ((0, 0.055), (0, 0.055)),
    "angry": ((0.34, -0.014), (0.34, -0.014)), "sad": ((-0.36, 0.012), (-0.36, 0.012)),
    "scared": ((-0.36, 0.05), (-0.36, 0.05)), "smug": ((0.0, 0.045), (0.16, -0.012)),
    "confused": ((-0.22, 0.05), (0.22, -0.012)), "low": ((0.06, -0.028), (0.06, -0.028)),
}
# an action's own face when the beat gives none; TRANSIENT faces go back to neutral after the beat
ACTION_FACE = {"angry": "angry", "sad": "sad", "laugh": "laugh", "surprised": "surprised", "think": "confused",
               "facepalm": "tired", "dance": "happy", "wave": "happy", "jump": "happy", "shrug": "confused",
               "clap": "happy", "salute": "neutral", "cross_arms": "smug"}
TRANSIENT = ("laugh", "surprised")

MZ = -0.132  # mouth height (face units)
MOUTH_LINES = {  # drawn mouths (x, z) in face units
    "soft": [(-0.058, MZ + 0.01), (0, MZ - 0.012), (0.058, MZ + 0.01)],
    "smile": [(-0.088, MZ + 0.02), (-0.045, MZ - 0.017), (0, MZ - 0.03), (0.045, MZ - 0.017), (0.088, MZ + 0.02)],
    "frown": [(-0.075, MZ - 0.024), (0, MZ + 0.01), (0.075, MZ - 0.024)],
    "angry": [(-0.082, MZ - 0.012), (-0.03, MZ + 0.006), (0.03, MZ + 0.006), (0.082, MZ - 0.012)],
    "wavy": [(-0.08, MZ), (-0.027, MZ + 0.016), (0.027, MZ - 0.014), (0.08, MZ)],
    "smirk": [(-0.05, MZ), (0.045, MZ - 0.006), (0.09, MZ + 0.024)],
    "flat": [(-0.058, MZ), (0.058, MZ)],
}


def bind(**kw):
    globals().update(kw)


# ------------------------------------------------------------------ helpers
def ell(cx, cz, rx, rz, n=24):
    return [(cx + rx * math.cos(2 * math.pi * k / n), cz + rz * math.sin(2 * math.pi * k / n)) for k in range(n)]


def on_head(x, z, off=0.006):
    """Point on the front of the head (face units), `off` out from the surface."""
    v = Vector((x, -math.sqrt(max(1e-6, RF * RF - x * x - z * z)), z))
    return v * ((RF + off) / v.length)


def stroke(name, pts, r, parent, mat, loc=(0, 0, 0), cyclic=False):
    """Ink line: a bevelled curve through pts (parent space)."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = 3
    cu.resolution_u = 10
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    sp.use_cyclic_u = cyclic
    o = bpy.data.objects.new(name, cu)
    link(o)
    cu.materials.append(mat)
    o.parent = parent
    o.location = loc
    return o


def patch(name, pts, off, mat, parent, cuts=2, thick=0.004):
    """Flat shape drawn on the head: polygon (x, z) in face units, filled and bent onto the sphere."""
    bm = bmesh.new()
    vs = [bm.verts.new((x, 0.0, z)) for x, z in pts]
    es = [bm.edges.new((vs[k], vs[(k + 1) % len(vs)])) for k in range(len(vs))]
    bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=es)
    if cuts:
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
    for v in bm.verts:
        x, _, z = v.co
        v.co = on_head(x, z, off)
    bm.normal_update()
    if sum(f.normal.dot(f.calc_center_median()) for f in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    o = from_bm(name, bm)
    o.data.materials.append(mat)
    for p in o.data.polygons:
        p.use_smooth = True
    if thick:
        md = o.modifiers.new("th", "SOLIDIFY")
        md.thickness = thick
        md.offset = 1
    o.parent = parent
    return o


def _sup(x, y, z, e):
    r = math.hypot(x, y)
    if r > 1e-9:
        k = r ** e / r
        x, y = x * k, y * k
    return x, y, math.copysign(abs(z) ** e, z)


def pill(name, rx, ry, rz, color=None, taper=0.0, e=0.45, keep=None, thick=0.0, seg=40, rings=28, **kw):
    """Rounded cylinder (torso, skirts). taper > 0 = wider at the top. keep(x, y, z) on unit coords cuts a layer
    out of it (clothes details), thick makes that layer solid."""
    bm = sphere_bm(seg, rings)
    for v in bm.verts:
        v.co = Vector(_sup(*v.co, e))
    if keep:
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keep(*v.co)], context="VERTS")
    for v in bm.verts:
        x, y, z = v.co
        t = 1 + taper * z
        v.co = Vector((x * rx * t, y * ry * t, z * rz))
    o = from_bm(name, bm)
    if thick:
        md = o.modifiers.new("th", "SOLIDIFY")
        md.thickness = thick
        md.offset = 1
        md.use_rim = True
    return finish(o, color, **kw)


def _mat(kind, c):
    key = "stick_" + kind + c
    if key in MATS_:
        return MATS_[key]
    if kind == "ink":
        m = emit(c, 1.0)
    elif kind == "skin" and LIT:
        m = paint(c, key, emit=0.12, rough=0.5, spec=0.3)
    else:
        m = toon(c)
    MATS_[key] = m
    return m


MATS_ = {}


def drive(obj, idx, expr, var_src):
    """Driver on obj.rotation_euler[idx]; var_src: {name: (object, data path)}."""
    dr = obj.driver_add("rotation_euler", idx).driver
    dr.type = "SCRIPTED"
    for nm, (tgt, path) in var_src.items():
        v = dr.variables.new()
        v.name = nm
        v.type = "SINGLE_PROP"
        v.targets[0].id = tgt
        v.targets[0].data_path = path
    dr.expression = expr


def part(d, key, field="type"):
    v = d.get(key)
    if isinstance(v, dict):
        return v
    if isinstance(v, str):
        return {field: v}
    return {}


# ------------------------------------------------------------------ the character
class Stick:
    stick = True

    def __init__(self, c, x):
        d = c.get("stick") or {}
        if not isinstance(d, dict):
            d = {}
        self.c, self.d, self.id, self.home = c, d, c["id"], x
        i = self.id
        try:
            seed = int(d.get("seed"))
        except (TypeError, ValueError):
            seed = zlib.crc32(str(i).encode())
        self.rng = random.Random(seed)
        age = d.get("age") if d.get("age") in ("kid", "adult", "old") else "adult"
        build = d.get("build") if d.get("build") in ("slim", "average", "broad") else "average"
        kid, old = age == "kid", age == "old"
        self.kid = kid
        hf = clamp(d.get("height"), 0.85, 1.15, 1.0) * (0.97 if old else 1.0)
        k = 0.72 if kid else 1.0
        self.skin = skin = col(d.get("skin"), HEAD)
        self.ink = _mat("ink", INK)
        self.skinmat = _mat("skin", skin)

        hair = part(d, "hair", "style")
        hstyle = hair.get("style") or hair.get("type")
        hstyle = hstyle if hstyle in HAIRS else ("bald" if old else "short")
        self.hair_color = col(hair.get("color"), "#bdbab4" if old else "#2a1d18")
        hw = part(d, "headwear")
        hat = hw.get("type") if hw.get("type") in HATS else "none"
        hat_col = col(hw.get("color"), HAT_COL.get(hat, "#333333"))
        top = part(d, "top")
        ttype = top.get("type") if top.get("type") in TOPS else "tshirt"
        tcol = col(top.get("color"), TOP_COL[ttype])
        c2 = "#f4f1ea" if ttype in ("jacket", "suit", "labcoat") else "#e2d9c6" if ttype == "overalls" else shade(tcol, 0.72)
        if ttype == "labcoat":
            c2 = "#7fa7c9"
        tcol2 = col(top.get("color2"), c2)
        bottom = part(d, "bottom")
        btype = bottom.get("type") if bottom.get("type") in ("pants", "shorts", "skirt") else "pants"
        if ttype == "dress":
            btype = "none"
        bdef = {"uniform": shade(tcol, 0.88), "suit": tcol, "overalls": tcol}.get(ttype, "#34425a")
        bcol = col(bottom.get("color"), bdef)
        if ttype == "overalls":
            bcol = tcol
        shoes = part(d, "shoes")
        stype = shoes.get("type") if shoes.get("type") in ("shoes", "boots", "sneakers") else ("boots" if ttype == "uniform" else "shoes")
        scol = col(shoes.get("color"), "#2b2522")
        fh = d.get("facial_hair")
        fh = (fh.get("style") or fh.get("type")) if isinstance(fh, dict) else fh
        fh = {"mustache": "handlebar", "moustache": "handlebar"}.get(fh, fh)
        fh = fh if fh in FACIAL and not kid else "none"
        gl = d.get("glasses")
        gl = gl if gl in ("round", "square", "sunglasses") else ("round" if gl is True else "none")
        self.extras = set(a for a in (d.get("extras") or d.get("accessories") or []) if isinstance(a, str))
        if ttype == "suit" and "bowtie" not in self.extras:
            self.extras.add("tie")
        if ttype == "uniform":
            self.extras.add("badge")
        self.acc_color = col(d.get("acc_color"), "#c0392b")
        hands = col(d.get("hands"), skin)

        # proportions (feet on z=0, facing -Y)
        R = 0.25 if kid else 0.26
        lr = {"slim": 0.046, "average": 0.052, "broad": 0.06}[build] * (0.86 if kid else 1)
        tw = {"slim": 0.168, "average": 0.195, "broad": 0.235}[build] * (0.84 if kid else 1)
        td = tw * 0.8
        ankle = 0.085 * (0.85 if kid else 1)
        leg = 0.53 * hf * k
        hip = ankle + leg
        torso = 0.46 * hf * (0.78 if kid else 1)
        sh = hip + torso
        head_c = sh + R + 0.06
        self.R, self.lr, self.tw, self.td, self.hip, self.sh = R, lr, tw, td, hip, sh
        self.tz, self.head_z, self.h, self.hr = hip, head_c, head_c / 1.25, (R, R, R)
        self.top_z = head_c + R * (1.9 if hat in ("chef_hat", "top_hat") else 1.25)
        taper = {"slim": 0.05, "average": 0.08, "broad": 0.12}[build]
        t0, t1 = hip - 0.13, sh + 0.035
        self.tor = ((t0 + t1) / 2, (t1 - t0) / 2, taper)

        self.root = empty(f"{i}_root", (x, 0, 0))
        self.bob = empty(f"{i}_bob", (0, 0, 0), self.root)
        self.tilt = empty(f"{i}_tilt", (0, 0, hip), self.bob)
        T = self.tilt
        self.L = L = lambda zz: zz - hip

        # ---- body
        body_col = tcol2 if ttype == "overalls" else tcol
        tcz, trz, _ = self.tor
        pill(f"{i}_torso", tw, td, trz, body_col, taper=taper, parent=T, loc=(0, 0, L(tcz)), outline=0.01)
        if btype in ("pants", "shorts") and ttype not in ("coat", "labcoat"):
            zw = self.zp(hip + 0.07)
            self.layer("pants", bcol, lambda x, y, z: z < zw, grow=1.02, thick=0.004, outline=0.007)
        capsule(f"{i}_neck", 0.042 * (0.9 if kid else 1), 0.045, R * 0.25 + 0.08, mat=self.skinmat, outline=0.006, parent=T,
                loc=(0, 0, L(head_c - R * 0.75)))
        self.clothes(ttype, tcol, tcol2, btype, bcol)

        # ---- head and face
        self.headp = empty(f"{i}_head", (0, 0, L(head_c)), T)
        Hd = self.headp
        blob(f"{i}_skull", R, R, R, mat=self.skinmat, seg=48, rings=24, outline=0.012, parent=Hd)
        fs = R / RF
        self.face = F = empty(f"{i}_face", (0, 0, 0), Hd)
        F.scale = (fs, fs, fs)
        self.build_face(F)
        self.facial_hair(F, fh)
        self.glasses(F, gl)
        self.hair(Hd, hstyle, hat)
        self.headwear(Hd, hat, hat_col)

        # ---- arms: shoulder (actions turn it) > elbow (bends by itself with the arm pose) > elbow2 (actions may key it)
        long_sleeve = ttype not in ("tshirt", "dress")
        sleeve_col = tcol2 if ttype == "overalls" else tcol
        ax, az = tw + lr * 0.45, sh - 0.07
        ua, fa = 0.245 * k * hf ** 0.5, 0.225 * k * hf ** 0.5  # hands hang at the upper thigh and can reach the face
        self.arms, self.elbows = {}, {}
        for s in (-1, 1):
            shp = empty(f"{i}_sh{s}", (s * ax, 0, L(az)), T)
            blob(f"{i}_shoulder{s}", lr * 1.12, lr * 1.08, lr * 1.12, sleeve_col, parent=shp, outline=0.008)
            if long_sleeve:
                capsule(f"{i}_upper{s}", lr, lr * 0.96, ua, sleeve_col, parent=shp, outline=0.008)
            else:
                capsule(f"{i}_upper{s}", lr * 0.82, lr * 0.8, ua, mat=self.skinmat, parent=shp, outline=0.008)
                capsule(f"{i}_sleeve{s}", lr * 1.18, lr * 1.12, ua * 0.5, sleeve_col, parent=shp, outline=0.008)
            el = empty(f"{i}_el{s}", (0, 0, -ua), shp)
            el2 = empty(f"{i}_el2{s}", (0, 0, 0), el)
            if long_sleeve:
                capsule(f"{i}_fore{s}", lr * 0.96, lr * 0.9, fa, sleeve_col, parent=el2, outline=0.008)
                if ttype in ("sweater", "coat", "uniform", "hoodie"):
                    ring(f"{i}_cuff{s}", lr * 0.92, lr * 0.28, shade(sleeve_col, 0.82), outline=0, parent=el2, loc=(0, 0, -fa + 0.012))
            else:
                capsule(f"{i}_fore{s}", lr * 0.8, lr * 0.76, fa, mat=self.skinmat, parent=el2, outline=0.008)
            hm = self.skinmat if hands == skin else None
            blob(f"{i}_hand{s}", lr * 1.2, lr * 1.08, lr * 1.26, hands, mat=hm, parent=el2, outline=0.008, loc=(0, -lr * 0.1, -fa - lr * 0.85))
            shp.rotation_euler = (0, D(-s * 12), 0)
            # elbow bends forward as the arm comes forward, and further up when the arm is raised sideways
            drive(el, 0, "-(0.12+0.45*max(0.0,-rx))", {"rx": (shp, "rotation_euler[0]")})
            drive(el, 1, f"{-s}*0.35*max(0.0,{-s}*ry-1.2)", {"ry": (shp, "rotation_euler[1]")})
            self.arms[s], self.elbows[s] = shp, el2

        # ---- legs (on bob, so they stay planted when the body tilts); knees bend with the leg swing
        lx = tw * 0.46
        th, sn = leg * 0.5, leg * 0.5
        skin_leg = btype in ("skirt", "none")
        legc = bcol if btype == "pants" else None
        self.legs = {}
        for s in (-1, 1):
            hp = empty(f"{i}_hip{s}", (s * lx, 0, hip), self.bob)
            kn = empty(f"{i}_knee{s}", (0, 0, -th), hp)
            if btype == "pants":
                capsule(f"{i}_thigh{s}", lr * 1.14, lr * 1.04, th, legc, parent=hp, outline=0.008)
                capsule(f"{i}_shin{s}", lr * 1.04, lr * 0.96, sn, legc, parent=kn, outline=0.008)
            else:
                r0 = lr * (0.78 if skin_leg else 0.9)
                capsule(f"{i}_thigh{s}", r0, r0 * 0.95, th, mat=self.skinmat, parent=hp, outline=0.008)
                capsule(f"{i}_shin{s}", r0 * 0.95, r0 * 0.88, sn, mat=self.skinmat, parent=kn, outline=0.008)
                if btype == "shorts":
                    capsule(f"{i}_short{s}", lr * 1.32, lr * 1.26, th * 0.6, bcol, parent=hp, outline=0.008)
            fz = -sn - (ankle - 0.03)
            blob(f"{i}_shoe{s}", lr * 1.5, lr * 2.3, 0.05, scol, parent=kn, loc=(0, -lr * 0.95, fz), outline=0.008,
                 deform=lambda xx, yy, zz: (xx, yy, max(zz, -0.6)))
            if stype == "sneakers":
                blob(f"{i}_sole{s}", lr * 1.56, lr * 2.36, 0.013, "#f2f0ea", parent=kn, loc=(0, -lr * 0.95, fz - 0.024), outline=0)
            if stype == "boots":
                capsule(f"{i}_boot{s}", lr * 1.24, lr * 1.2, 0.1, scol, parent=kn, loc=(0, 0, -sn + 0.085), outline=0.008)
            drive(kn, 0, "0.04+1.1*max(0.0,a)+0.35*max(0.0,-a)", {"a": (hp, "rotation_euler[0]")})
            self.legs[s] = hp

        self.extras_body(T, L)

        # idle breathing
        dr = self.bob.driver_add("scale", 2).driver
        dr.type = "SCRIPTED"
        ph = RNG.uniform(0, 6)
        dr.expression = f"1+0.012*sin(frame/7+{ph:.2f})"
        dr2 = self.bob.driver_add("scale", 0).driver
        dr2.type = "SCRIPTED"
        dr2.expression = f"1-0.006*sin(frame/7+{ph:.2f})"

        self._ev, self._speech = [], []

    # .............................................................. torso layers and clothes
    def zp(self, zw):
        tcz, trz, _ = self.tor
        return (zw - tcz) / trz

    def front_y(self, zw, x=0.0):
        """Front surface y of the torso at world height zw (x = sideways offset)."""
        tcz, trz, taper = self.tor
        zz = max(-0.999, min(0.999, self.zp(zw)))
        rad = max(0.0, 1 - abs(zz) ** (2 / 0.45)) ** (0.45 / 2)
        ry, rx = self.td * (1 + taper * zz) * rad, self.tw * (1 + taper * zz) * rad
        return -ry * math.sqrt(max(0.0, 1 - (x / max(rx, 1e-4)) ** 2))

    def layer(self, name, color, keep, grow=1.025, thick=0.003, outline=0.006):
        tcz, trz, taper = self.tor
        return pill(f"{self.id}_{name}", self.tw * grow, self.td * grow, trz * grow, color, taper=taper, keep=keep, thick=thick,
                    outline=outline, parent=self.tilt, loc=(0, 0, self.L(tcz)))

    def band(self, name, color, xc, hw, zmin, grow=1.035, thick=0.005, outline=0.006, n=72):
        """A strip that runs over the torso at unit x = xc (half width hw), from the front up over the shoulder and down
        the back, for every point with unit z >= zmin. Built as one clean quad strip: cutting it out of the torso mesh
        (layer) leaves loose, jagged pieces on the shoulder cap."""
        tcz, trz, taper = self.tor
        e = 0.45

        def surf(x, a):  # point on the unit superellipse pill at sideways x, in direction a of the y-z plane (0 = front)
            dy, dz = -math.cos(a), math.sin(a)
            lo, hi = 0.0, 1.5
            for _ in range(40):
                m = (lo + hi) / 2
                v = math.hypot(x, m * dy) ** (2 / e) + abs(m * dz) ** (2 / e)
                lo, hi = (m, hi) if v < 1 else (lo, m)
            return x, lo * dy, lo * dz

        def world(p):
            x, y, z = p
            t = 1 + taper * z
            return Vector((x * self.tw * grow * t, y * self.td * grow * t, z * trz * grow))

        rows = []
        for k in range(n + 1):
            a = math.pi * k / n
            pa, pb = surf(xc - hw, a), surf(xc + hw, a)
            if min(pa[2], pb[2]) >= zmin:
                rows.append((world(pa), world(pb)))
        bm = bmesh.new()
        vs = [(bm.verts.new(a), bm.verts.new(b)) for a, b in rows]
        for (a0, b0), (a1, b1) in zip(vs, vs[1:]):
            bm.faces.new((a0, b0, b1, a1))
        bm.normal_update()
        if bm.faces and sum(f.normal.dot(f.calc_center_median()) for f in bm.faces) < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        o = from_bm(f"{self.id}_{name}", bm)
        if thick:
            md = o.modifiers.new("th", "SOLIDIFY")
            md.thickness = thick
            md.offset = 1
            md.use_rim = True
        return finish(o, color, outline=outline, parent=self.tilt, loc=(0, 0, self.L(tcz)))

    def dot(self, name, x, zw, r, color, depth=0.4):
        return blob(f"{self.id}_{name}", r, r * depth, r, color, outline=0, parent=self.tilt, loc=(x, self.front_y(zw, x) - r * 0.15, self.L(zw)))

    def clothes(self, ttype, tcol, tcol2, btype, bcol):
        i, T, L, hip, sh, tw = self.id, self.tilt, self.L, self.hip, self.sh, self.tw
        zp = self.zp
        dark = shade(tcol, 0.78)
        if ttype in ("tshirt", "sweater", "hoodie", "dress"):
            ring(f"{i}_collar", 0.056, 0.014, shade(tcol, 0.8), outline=0, parent=T, loc=(0, 0.004, L(sh + 0.028)), scale=(1, 0.85, 1))
        if ttype == "sweater":
            zb = zp(hip + 0.03)
            self.layer("hem", dark, lambda x, y, z: z < zb, thick=0.004)
        if ttype == "hoodie":
            shell(f"{i}_hood", tw * 0.72, 0.12, 0.11, lambda x, y, z: y > -0.2, tcol, thick=0.03, parent=T, loc=(0, 0.06, L(sh + 0.03)))
            z0, z1 = zp(hip + 0.03), zp(hip + 0.15)
            self.layer("pocket", dark, lambda x, y, z: y < 0 and abs(x) < 0.5 and z0 < z < z1, thick=0.004)
        if ttype in ("shirt", "uniform", "coat"):
            for s in (-1, 1):
                cone(f"{i}_col{s}", 0.05, 0.0, 0.075, shade(tcol, 1.12) if ttype == "shirt" else dark, outline=0.005, parent=T,
                     loc=(s * 0.04, self.front_y(sh) * 0.55, L(sh + 0.015)), rot=(158, s * 32, 0), scale=(1, 0.3, 1))
        if ttype in ("shirt", "uniform"):
            for kk in range(4):
                zw = hip + 0.06 + (sh - hip - 0.12) * kk / 3
                self.dot(f"btn{kk}", 0, zw, 0.011, shade(tcol, 0.55))
        if ttype == "uniform":
            zb = zp(hip + 0.035)
            self.layer("belt", "#3b2c1f", lambda x, y, z: abs(z - zb) < 0.09, grow=1.035, thick=0.006)
            self.dot("buckle", 0, hip + 0.035, 0.026, "#d8b45a", depth=0.3)
            z0, z1 = zp(sh - 0.17), zp(sh - 0.08)
            self.layer("pockets", dark, lambda x, y, z: y < 0 and 0.2 < abs(x) < 0.62 and z0 < z < z1, thick=0.004)
        if ttype in ("jacket", "suit", "labcoat"):
            # open front shows the shirt in a V
            zv = zp(hip + 0.02)
            self.layer("shirtv", tcol2, lambda x, y, z: y < 0 and z > zv and abs(x) < 0.08 + 0.34 * max(0.0, (z - zv) / (1 - zv)) ** 1.6,
                       grow=1.012, thick=0.0, outline=0.0)
            for kk in range(2 if ttype != "labcoat" else 3):
                zw = hip + 0.03 + 0.07 * kk
                self.dot(f"btn{kk}", tw * 0.16, zw, 0.012, shade(tcol, 0.55))
        if ttype == "overalls":
            zt = zp(sh - 0.12)
            self.layer("bib", tcol, lambda x, y, z: y < 0.05 and abs(x) < 0.52 and z < zt, grow=1.03, thick=0.005)
            for s in (-1, 1):
                self.band(f"strap{s}", tcol, s * 0.39, 0.11, zt - 0.02)
            for s in (-1, 1):
                self.dot(f"obtn{s}", s * tw * 0.36, sh - 0.13, 0.016, "#e3b448")
        if ttype in ("coat", "labcoat"):
            ztop, zbot = hip + 0.06, hip - (hip - 0.085) * 0.5
            hz = (ztop - zbot) / 2
            pill(f"{i}_coattail", tw * 1.02, self.td * 1.05, hz, tcol, taper=-0.12, parent=T, loc=(0, 0, L((ztop + zbot) / 2)), outline=0.009)
            if ttype == "coat":
                for kk in range(3):
                    for s in (-1, 1):
                        self.dot(f"cbtn{kk}{s}", s * tw * 0.22, hip + 0.02 + 0.09 * kk, 0.012, shade(tcol, 0.5))
        if ttype == "dress":
            ztop, zbot = hip + 0.08, hip - (hip - 0.085) * 0.42
            hz = (ztop - zbot) / 2
            pill(f"{i}_skirt", tw * 1.0, self.td * 1.05, hz, tcol, taper=-0.42, parent=T, loc=(0, 0, L((ztop + zbot) / 2)), outline=0.009)
        if btype == "skirt":
            ztop, zbot = hip + 0.05, hip - (hip - 0.085) * 0.4
            hz = (ztop - zbot) / 2
            pill(f"{i}_skirt", tw * 1.0, self.td * 1.05, hz, bcol, taper=-0.3, parent=T, loc=(0, 0, L((ztop + zbot) / 2)), outline=0.009)

    def extras_body(self, T, L):
        i, sh, tw, ac = self.id, self.sh, self.tw, self.acc_color
        if "tie" in self.extras:
            y = self.front_y(sh - 0.03) - 0.006
            cone(f"{i}_tieknot", 0.022, 0.016, 0.03, ac, outline=0.004, parent=T, loc=(0, y, L(sh - 0.005)), rot=(180, 0, 0), scale=(1, 0.5, 1))
            ln = (sh - self.hip) * 0.6
            y2 = self.front_y(sh - 0.03 - ln / 2) - 0.008
            cone(f"{i}_tie", 0.034, 0.012, ln, ac, seg=4, outline=0.004, parent=T, loc=(0, y2, L(sh - 0.02 - ln / 2)),
                 rot=(180, 0, 45), scale=(1, 0.35, 1))
        if "bowtie" in self.extras:
            y = self.front_y(sh - 0.01) - 0.008
            for s in (-1, 1):
                cone(f"{i}_bow{s}", 0.028, 0.0, 0.055, ac, seg=4, outline=0.004, parent=T, loc=(s * 0.027, y, L(sh + 0.005)), rot=(0, -s * 90, 0))
        if "scarf" in self.extras:
            ring(f"{i}_scarf", 0.07, 0.034, ac, parent=T, loc=(0, 0, L(sh + 0.03)), outline=0.006)
            capsule(f"{i}_scarft", 0.03, 0.028, 0.16, ac, parent=T, loc=(0.05, self.front_y(sh) + 0.02, L(sh + 0.01)), rot=(8, 0, 6), outline=0.006)
        if "badge" in self.extras:
            zw = sh - 0.1
            cone(f"{i}_badge", 0.026, 0.026, 0.006, "#e3b448", seg=5, outline=0, parent=T, loc=(-tw * 0.45, self.front_y(zw, -tw * 0.45) - 0.004, L(zw)),
                 rot=(90, 0, 0))
        if "backpack" in self.extras:
            figure_rbox = __import__("figure").rbox
            figure_rbox(f"{i}_pack", tw * 0.72, 0.07, (sh - self.hip) * 0.36, ac, parent=T, loc=(0, self.td + 0.06, L((sh + self.hip) / 2 + 0.03)))

    # .............................................................. face
    def build_face(self, F):
        i, ink = self.id, self.ink
        ex, ez = 0.145, 0.053
        self.eyes, self.pupils, self.eshape, self.arcs, self.lids = [], [], [], [], []
        for s in (-1, 1):
            p = on_head(s * ex, ez + 0.01, 0.0)
            base = empty(f"{i}_eyeb{s}", tuple(p), F)
            base.rotation_euler = (-math.asin((ez + 0.01) / RF), 0, math.atan2(s * ex, -p.y))
            ep = empty(f"{i}_eye{s}", (0, 0, 0), base)  # blinks scale this
            shp = empty(f"{i}_eyes{s}", (0, 0, 0), ep)  # face expressions scale this
            pu = blob(f"{i}_pup{s}", 0.04, 0.022, 0.057, mat=ink, outline=0, seg=24, rings=12, parent=shp, loc=(0, -0.004, -0.01))
            arc = stroke(f"{i}_arc{s}", [(-0.045, -0.012, -0.02), (0, -0.02, 0.022), (0.045, -0.012, -0.02)], 0.016, ep, ink)
            lid = stroke(f"{i}_lid{s}", [(-0.052, -0.014, 0.018), (0, -0.024, 0.024), (0.052, -0.014, 0.018)], 0.013, ep, ink)
            if "lashes" in self.extras:
                for kk in range(2):
                    stroke(f"{i}_lash{s}{kk}", [(s * (0.03 + 0.016 * kk), -0.02, 0.045 - 0.01 * kk),
                                                (s * (0.055 + 0.02 * kk), -0.02, 0.07 - 0.012 * kk)], 0.009, shp, ink)
            self.eyes.append(ep)
            self.pupils.append(pu)
            self.eshape.append(shp)
            self.arcs.append(arc)
            self.lids.append(lid)
        # brows: origin at the brow centre so actions can tilt and lift them
        self.bz = bz = 0.158
        self.brows = []
        for s in (-1, 1):
            cx = s * 0.145
            o = on_head(cx, bz, 0.012)
            # outer end a little lower: seen from a camera above eye level the head's curve lifts it
            pts = [on_head(cx + s * dx, bz + dz, 0.012) - o for dx, dz in ((-0.058, -0.003), (0, 0.007), (0.058, -0.013))]
            self.brows.append(stroke(f"{i}_brow{s}", pts, 0.022, F, ink, loc=tuple(o)))
        # drawn mouths (one shows at a time)
        self.mouths = {}
        for nm, pts in MOUTH_LINES.items():
            self.mouths[nm] = [stroke(f"{i}_m_{nm}", [on_head(x, z, 0.008) for x, z in pts], 0.017, F, ink)]
        mdark = flat(MOUTH)
        self.mouths["o"] = [patch(f"{i}_m_o", ell(0, MZ - 0.01, 0.036, 0.046), 0.006, mdark, F),
                            stroke(f"{i}_m_oring", [on_head(x, z, 0.01) for x, z in ell(0, MZ - 0.01, 0.036, 0.046, 12)], 0.012, F, ink, cyclic=True)]
        grin = [(-0.088, MZ + 0.018)] + [(-0.088 * math.cos(math.pi * kk / 12), MZ + 0.018 - 0.085 * math.sin(math.pi * kk / 12)) for kk in range(1, 12)] + [(0.088, MZ + 0.018)]
        self.mouths["grin"] = [patch(f"{i}_m_grin", grin, 0.006, mdark, F),
                               patch(f"{i}_m_tongue", ell(0.0, MZ - 0.048, 0.04, 0.02), 0.009, flat("#d9707e"), F, cuts=1),
                               stroke(f"{i}_m_grinl", [on_head(x, z, 0.01) for x, z in grin], 0.011, F, ink, cyclic=True)]
        # lip-sync mouth (scaled per frame while speaking, hidden otherwise)
        self.mouth_w, self.mouth_base, self.mouth_amp = 0.075, 0.012, 0.085
        my = on_head(0, MZ, 0.0).y + 0.008
        self.mouth = blob(f"{i}_mouth", 1, 1, 1, mat=mdark, outline=0, parent=F, loc=(0, my, MZ), scale=(self.mouth_w, 0.02, self.mouth_base))
        self.tongue = blob(f"{i}_tongue", 1, 1, 1, mat=flat("#d9707e"), outline=0, parent=self.mouth, loc=(0, -0.1, -0.45), scale=(0.55, 0.5, 0.42))
        # extras that come and go with the face
        self.fx = {}
        self.fx["blush"] = [patch(f"{i}_blush{s}", ell(s * 0.25, -0.075, 0.062, 0.034), 0.004, flat("#f2a0a6"), F, cuts=1) for s in (-1, 1)]
        drop = blob(f"{i}_sweat", 0.03, 0.018, 0.042, mat=flat("#9fd8ff", 1.0), outline=0.006, parent=F, loc=(0.37, -0.2, 0.17))
        drop2 = cone(f"{i}_sweat2", 0.026, 0.0, 0.05, mat=flat("#9fd8ff", 1.0), outline=0.006, parent=F, loc=(0.37, -0.2, 0.2), seg=16)
        self.fx["sweat"] = [drop, drop2]
        if "blush" in self.extras:
            self.fx_always = {"blush"}
        else:
            self.fx_always = set()
        if "freckles" in self.extras:
            for s in (-1, 1):
                for kk in range(3):
                    fx, fz = s * (0.2 + 0.045 * kk), -0.06 - 0.022 * (kk % 2)
                    patch(f"{i}_frk{s}{kk}", ell(fx, fz, 0.011, 0.011, 8), 0.004, flat("#c99a7a"), F, cuts=0)
        if "earrings" in self.extras:
            for s in (-1, 1):
                blob(f"{i}_earring{s}", 0.03, 0.03, 0.03, mat=flat("#e3b448", 1.0), outline=0.004, parent=F, loc=(s * 0.43, 0.0, -0.12))

    def facial_hair(self, F, fh):
        i = self.id
        hm = toon(self.hair_color)
        if fh == "handlebar":
            for sg in (-1, 1):
                pts = [(sg * 0.012, MZ + 0.072), (sg * 0.088, MZ + 0.055), (sg * 0.15, MZ + 0.09), (sg * 0.138, MZ + 0.122)]
                stroke(f"{i}_stache{sg}", [on_head(x, z, 0.012) for x, z in pts], 0.03, F, hm)
        elif fh == "walrus":
            pts = [(-0.12, MZ + 0.085), (0, MZ + 0.095), (0.12, MZ + 0.085), (0.175, MZ + 0.04), (0.2, MZ - 0.02), (0.15, MZ + 0.005),
                   (0.1, MZ + 0.012), (0.05, MZ + 0.0), (0, MZ + 0.014), (-0.05, MZ + 0.0), (-0.1, MZ + 0.012), (-0.15, MZ + 0.005),
                   (-0.2, MZ - 0.02), (-0.175, MZ + 0.04)]
            patch(f"{i}_walrus", pts, 0.016, hm, F, thick=0.012)
        elif fh in ("beard", "stubble"):
            pts = [(-0.4, 0.02), (-0.37, -0.16), (-0.28, -0.3), (-0.14, -0.385), (0, -0.405), (0.14, -0.385), (0.28, -0.3),
                   (0.37, -0.16), (0.4, 0.02), (0.31, -0.03), (0.21, -0.1), (0.12, MZ - 0.05), (0.0, MZ - 0.06), (-0.12, MZ - 0.05),
                   (-0.21, -0.1), (-0.31, -0.03)]
            if fh == "beard":
                patch(f"{i}_beard", pts, 0.01, hm, F, thick=0.03)
                for sg in (-1, 1):
                    pts2 = [(sg * 0.01, MZ + 0.06), (sg * 0.09, MZ + 0.05), (sg * 0.15, MZ + 0.01)]
                    stroke(f"{i}_bstache{sg}", [on_head(x, z, 0.014) for x, z in pts2], 0.03, F, hm)
            else:
                patch(f"{i}_stubble", pts, 0.003, toon(shade(self.skin, 0.8)), F, thick=0.0)

    def glasses(self, F, gl):
        if gl == "none":
            return
        i = self.id
        frame = flat("#1a1a22")
        ex, ez = 0.145, 0.06
        for s in (-1, 1):
            if gl == "sunglasses":
                patch(f"{i}_lens{s}", ell(s * ex, ez, 0.092, 0.07), 0.03, flat("#111116"), F, cuts=1)
            shape = ell(s * ex, ez, 0.088, 0.088, 20) if gl == "round" else \
                [(s * ex + 0.096 * math.copysign(min(1, abs(math.cos(a)) * 1.6), math.cos(a)), ez + 0.07 * math.copysign(min(1, abs(math.sin(a)) * 1.6), math.sin(a)))
                 for a in [2 * math.pi * kk / 16 for kk in range(16)]]
            stroke(f"{i}_gl{s}", [on_head(x, z, 0.032) for x, z in shape], 0.012, F, frame, cyclic=True)
            stroke(f"{i}_glarm{s}", [on_head(s * (ex + 0.092), ez + 0.01, 0.032), on_head(s * 0.4, ez + 0.02, 0.02)], 0.011, F, frame)
        stroke(f"{i}_glb", [on_head(-0.06, ez + 0.01, 0.034), on_head(0, ez + 0.03, 0.036), on_head(0.06, ez + 0.01, 0.034)], 0.011, F, frame)

    # .............................................................. hair and hats (head units: R)
    def hair(self, Hd, style, hat):
        i, R, c, rng = self.id, self.R, self.hair_color, self.rng
        hatted = hat != "none"
        covered = hat in ("army_helmet", "hard_hat", "pilot_cap", "beanie", "chef_hat", "top_hat")
        if style in ("none",):
            return
        if style == "bald":
            for s in (-1, 1):
                blob(f"{i}_fringe{s}", R * 0.16, R * 0.42, R * 0.26, c, parent=Hd, loc=(s * R * 0.93, R * 0.22, -R * 0.02), outline=0.006)
            return

        def zcut(x, y, front, back):
            t = min(1.0, max(0.0, (y + 0.6) / 1.1))
            return front + (back - front) * t + (0.012 * math.sin(x * 9) if y < -0.3 else 0)

        front, back = (0.5, -0.35) if style not in ("long",) else (0.5, -0.55)
        g = 1.02 if style == "buzz" else 1.05
        if not (covered and style in ("short", "buzz", "spiky", "curly")):  # nothing would show under the hat
            shell(f"{i}_hair", R * g, R * g, R * g, lambda x, y, z: z > zcut(x, y, front, back) or (abs(x) > 0.86 and z > -0.25 and y > -0.15),
                  c, thick=0.008 if style == "buzz" else 0.022, parent=Hd, outline=0.008)
        if style == "spiky" and not hatted:
            for kk in range(9):
                a = kk / 9 * 2 * math.pi
                p = Vector((math.cos(a) * 0.45, math.sin(a) * 0.45 + 0.12, 0.85)).normalized()
                cone(f"{i}_spike{kk}", R * 0.22, 0.0, R * 0.6, c, parent=Hd, loc=tuple(p * R * 1.02),
                     rot=(math.degrees(-p.y) * 1.1, math.degrees(p.x) * 1.1, 0), outline=0.006)
        if style == "bun":
            blob(f"{i}_bun", R * 0.36, R * 0.36, R * 0.34, c, parent=Hd, loc=(0, R * 0.62, R * 0.74), outline=0.008)
        if style == "ponytail":
            blob(f"{i}_ptie", R * 0.12, R * 0.12, R * 0.12, self.acc_color, parent=Hd, loc=(0, R * 1.02, R * 0.25), outline=0.004)
            capsule(f"{i}_tail", R * 0.24, R * 0.1, R * 1.1, c, parent=Hd, loc=(0, R * 1.12, R * 0.22), rot=(-22, 0, 0), outline=0.008)
        if style == "long":
            blob(f"{i}_back", R * 0.98, R * 0.42, R * 0.95, c, parent=Hd, loc=(0, R * 0.55, -R * 0.55), outline=0.008)
            for s in (-1, 1):
                capsule(f"{i}_lock{s}", R * 0.24, R * 0.2, R * 1.05, c, parent=Hd, loc=(s * R * 0.86, R * 0.12, R * 0.1), outline=0.008)
        if style == "curly" and not hatted:
            for kk in range(16):
                a, b = rng.uniform(0, 2 * math.pi), rng.uniform(0.3, 1.0)
                p = Vector((math.cos(a) * (1 - b * b) ** 0.5, math.sin(a) * (1 - b * b) ** 0.5 * 0.9 + 0.12, b)).normalized()
                if p.y < -0.45 and p.z < 0.6:
                    continue
                blob(f"{i}_curl{kk}", R * 0.22, R * 0.22, R * 0.22, c, parent=Hd, loc=tuple(p * R * 1.06), outline=0.006)

    def headwear(self, Hd, hat, hc):
        i, R = self.id, self.R
        if hat == "army_helmet":
            blob(f"{i}_helmet", R * 1.1, R * 1.1, R * 0.66, hc, parent=Hd, loc=(0, 0, R * 0.34), outline=0.01,
                 deform=lambda x, y, z: (x, y, max(z, -0.2)))
            blob(f"{i}_hbrim", R * 1.34, R * 1.34, R * 0.07, hc, parent=Hd, loc=(0, 0, R * 0.26), outline=0.008)
        elif hat == "hard_hat":
            blob(f"{i}_hhat", R * 1.04, R * 1.04, R * 0.62, hc, parent=Hd, loc=(0, 0, R * 0.4), outline=0.01,
                 deform=lambda x, y, z: (x, y, max(z, -0.15)))
            blob(f"{i}_hhbrim", R * 0.62, R * 0.5, R * 0.06, hc, parent=Hd, loc=(0, -R * 0.78, R * 0.36), outline=0.008)
            blob(f"{i}_hhridge", R * 0.14, R * 1.0, R * 0.62, shade(hc, 0.9), parent=Hd, loc=(0, 0.0, R * 0.44), outline=0.006)
        elif hat == "cap":
            shell(f"{i}_cap", R * 1.08, R * 1.08, R * 1.08, lambda x, y, z: z > 0.22, hc, thick=0.022, parent=Hd, outline=0.008)
            # v3 F8: a dark band where the cap meets the head, and a darker brim on light caps, so a white
            # cap never reads as a bald head
            hx = col(hc, "#c8423b").lstrip("#")
            light = sum(int(hx[j:j + 2], 16) for j in (0, 2, 4)) / 765 > 0.62
            ring(f"{i}_cband", R * 1.07, R * 0.07, shade("#" + hx, 0.45 if light else 0.7), outline=0, parent=Hd, loc=(0, 0, R * 0.27))
            blob(f"{i}_brim", R * 0.72, R * 0.55, R * 0.06, shade("#" + hx, 0.55) if light else hc, parent=Hd, loc=(0, -R * 0.95, R * 0.3), rot=(-8, 0, 0), outline=0.008)
            blob(f"{i}_cbtn", R * 0.09, R * 0.09, R * 0.05, shade(hc, 0.8), parent=Hd, loc=(0, 0, R * 1.08), outline=0)
        elif hat == "pilot_cap":
            shell(f"{i}_pcap", R * 1.06, R * 1.06, R * 1.06, lambda x, y, z: z > -0.45 and not (y < -0.35 and z < 0.42), hc, thick=0.02, parent=Hd, outline=0.008)
            ring(f"{i}_gstrap", R * 1.08, R * 0.05, "#3a3a3a", outline=0, parent=Hd, loc=(0, 0, R * 0.52), rot=(-8, 0, 0))
            for s in (-1, 1):
                ring(f"{i}_gog{s}", R * 0.2, R * 0.05, "#5a5a5a", outline=0.004, parent=Hd, loc=(s * R * 0.26, -R * 0.86, R * 0.6), rot=(80, 0, 0))
                blob(f"{i}_glens{s}", R * 0.19, R * 0.04, R * 0.19, mat=flat("#9fd3e6", 1.0), outline=0, parent=Hd, loc=(s * R * 0.26, -R * 0.86, R * 0.6), rot=(-10, 0, 0))
        elif hat == "chef_hat":
            cone(f"{i}_chband", R * 0.86, R * 0.86, R * 0.34, hc, seg=32, parent=Hd, loc=(0, 0, R * 0.82), outline=0.008)
            for kk, (px, pz, pr) in enumerate(((0, 1.38, 0.6), (-0.42, 1.22, 0.45), (0.42, 1.22, 0.45), (0, 1.2, 0.5))):
                blob(f"{i}_puff{kk}", R * pr, R * pr, R * pr * 0.9, hc, parent=Hd, loc=(R * px, R * 0.05 * kk, R * pz), outline=0.008)
        elif hat == "beret":
            blob(f"{i}_beret", R * 1.08, R * 1.02, R * 0.3, hc, parent=Hd, loc=(R * 0.12, R * 0.05, R * 0.8), rot=(0, 12, 0), outline=0.008)
            cone(f"{i}_bstem", R * 0.05, R * 0.03, R * 0.14, hc, parent=Hd, loc=(R * 0.18, R * 0.05, R * 1.12), outline=0)
        elif hat == "top_hat":
            cone(f"{i}_tbody", R * 0.6, R * 0.64, R * 0.95, hc, seg=32, parent=Hd, loc=(0, 0, R * 1.32), outline=0.008)
            cone(f"{i}_tbrim", R * 1.0, R * 1.0, R * 0.04, hc, seg=32, parent=Hd, loc=(0, 0, R * 0.86), outline=0.006)
            cone(f"{i}_tband", R * 0.645, R * 0.655, R * 0.14, self.acc_color, seg=32, outline=0, parent=Hd, loc=(0, 0, R * 0.95))
        elif hat == "beanie":
            shell(f"{i}_beanie", R * 1.1, R * 1.1, R * 1.14, lambda x, y, z: z > 0.12, hc, thick=0.03, parent=Hd, outline=0.008)
            ring(f"{i}_bfold", R * 1.06, R * 0.11, shade(hc, 0.82), parent=Hd, loc=(0, 0, R * 0.22), outline=0.006)
            blob(f"{i}_pom", R * 0.2, R * 0.2, R * 0.2, "#f4f4f4", parent=Hd, loc=(0, 0, R * 1.2), outline=0.006)

    # .............................................................. faces over time
    def add_face(self, f, name, revert_at=None):
        name = name if name in FACES else "neutral"
        self._ev.append((max(1, int(f)), name, None))
        if revert_at:
            self._ev.append((int(revert_at), "neutral", int(f)))

    def speak(self, segs):
        for f0, env in segs:
            self._speech.append((max(1, f0 - 1), f0 + len(env) + 1))

    def _pose(self, f, name):
        st = FACES[name]
        for idx, s in enumerate((-1, 1)):
            tilt, dz = BROWS[st["brow"]][idx]
            b = self.brows[idx]
            keyi(b, "rotation_euler", 1, f, -s * tilt)
            keyi(b, "location", 2, f, self.bz + dz)
            sx, sz = st["es"]
            keyi(self.eshape[idx], "scale", 0, f, sx)
            keyi(self.eshape[idx], "scale", 2, f, sz)

    def finalize(self):
        """Key the faces and the mouths: brows and eye shapes ease in over 3 frames; drawn parts switch."""
        n_frames = max(1, bpy.context.scene.frame_end)
        hard = {}
        for f, nm, trig in self._ev:
            if trig is None:
                hard[f] = nm
        evs = dict(hard)
        for f, nm, trig in self._ev:
            if trig is not None and not any(trig < hf <= f for hf in hard) and f not in evs:
                evs[f] = nm
        if 1 not in evs:
            evs[1] = "neutral"
        tl = []
        for f in sorted(evs):
            if not tl or tl[-1][1] != evs[f]:
                tl.append((f, evs[f]))
        prev = None
        for f, nm in tl:
            if prev and f - 3 > prev[0]:
                self._pose(f - 3, prev[1])
            self._pose(f, nm)
            prev = (f, nm)
        starts = [f for f, _ in tl]

        def face_at(f):
            return tl[max(0, bisect.bisect_right(starts, f) - 1)][1]

        talk = sorted(self._speech)

        def speaking(f):
            return any(a <= f <= b for a, b in talk)

        groups = {"mouth": [self.mouth, self.tongue], "arc": self.arcs, "lid": self.lids, "dot": self.pupils}
        for nm, objs in self.mouths.items():
            groups["m_" + nm] = objs
        for nm, objs in self.fx.items():
            groups["fx_" + nm] = objs

        def state(f):
            st = FACES[face_at(f)]
            sp = speaking(f)
            on = {"mouth"} if sp else {"m_" + st["mouth"]}
            on.add("arc" if st["eyes"] == "arc" else "dot")
            if st["eyes"] == "lid":
                on.add("lid")
            for e in st.get("fx", ()):
                on.add("fx_" + e)
            for e in self.fx_always:
                on.add("fx_" + e)
            return on

        last = None
        for f in range(1, n_frames + 1):
            cur = state(f)
            if cur == last:
                continue
            for g, objs in groups.items():
                v = g in cur
                if last is None or (g in last) != v:
                    for o in objs:
                        o.hide_render = not v
                        o.keyframe_insert("hide_render", frame=f)
            last = cur
