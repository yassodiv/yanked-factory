"""v3 F8 story events: things that happen on screen on a beat. Keyframes only (no simulations), so renders
stay fast. Called from blender_scene.py after the set is built:

    fx_blender.bind(world=world, toon=toon, flat=flat, dust=dust, N=N, FPS=FPS, RNG=RNG, SET=SC["set"])
    info = fx_blender.run(event, f0, f1)   # -> {"focus": (x, y, z, size), "shake": (fa, fb) or None}

Event (one beat can have up to 3):
  {"do": "appear|drop|grow|move|burst|flood|fire|smoke|explode|rain|snow|crowd_run",
   "what": "story prop or prop name (world.PROPS)", "x": 0, "y": 6, "z": 0, "scale": 1,
   "color": "#hex", "n": 9, "level": 0.6, "stay": false}
A prop made by an event stays in the world for the rest of the reel. A later event with the same "what"
(burst, explode, fire, smoke, flood) acts on that same prop.
"""
import math

import bpy
from mathutils import Vector

DOS = ("appear", "drop", "grow", "move", "burst", "flood", "fire", "smoke", "explode", "rain", "snow", "crowd_run")
# default size (for the camera) and distance behind the cast of the story props
BIG = {"tank": 6.5, "ship": 7.5, "plane": 6.0, "tower": 9.0, "bridge": 10.0, "rocket": 7.0, "wave": 4.0, "train": 9.0,
       "house": 5.0, "shop": 5.0, "barn": 6.0, "crowd": 3.5, "money_pile": 2.5, "big_phone": 3.5, "newspaper": 3.5,
       "map_board": 3.0, "car": 2.5, "tractor": 3.0}
FAR = {"tank": 6.5, "ship": 7.0, "plane": 7.0, "tower": 8.0, "bridge": 9.0, "rocket": 6.5, "train": 7.0, "barn": 7.0}
LIFT = {"plane": 5.5}
INDOOR = ("living", "kitchen", "office")
REG = {}   # what -> (group, x, y, z, size) made by an earlier event
FLOODS = []  # (f0, f1, level): the camera stays above the liquid
_n = [0]


def bind(**kw):
    globals().update(kw)


# ---------------------------------------------------------------- helpers
def _uid(p):
    _n[0] += 1
    return f"fx{_n[0]}_{p}"


def _meshes(g):
    return [o for o in ([g] + list(g.children_recursive)) if o.type != "EMPTY"]


def _show(objs, f0, f1=None):
    """visible from f0 (to f1): hide_render keys, which the scene makes CONSTANT"""
    for o in objs:
        o.hide_render = True
        o.keyframe_insert("hide_render", frame=1)
        o.hide_render = False
        o.keyframe_insert("hide_render", frame=max(1, f0))
        if f1 is not None and f1 < N:
            o.hide_render = True
            o.keyframe_insert("hide_render", frame=max(f0 + 1, f1))
        o.hide_viewport = False


def _hide_from(objs, f):
    for o in objs:
        o.hide_render = False
        o.keyframe_insert("hide_render", frame=max(1, f - 1))
        o.hide_render = True
        o.keyframe_insert("hide_render", frame=max(1, f))


def _sc(o, f, s, sz=None):
    o.scale = (s, s, s if sz is None else sz)
    o.keyframe_insert("scale", frame=max(1, int(f)))


def _loc(o, f, x, y, z):
    o.location = (x, y, z)
    o.keyframe_insert("location", frame=max(1, int(f)))


def _num(v, d):
    try:
        return float(v)
    except (TypeError, ValueError):
        return d


def _place(ev):
    what = ev.get("what") or ""
    size = BIG.get(what, 2.0)
    s = max(0.2, min(3.0, _num(ev.get("scale"), 1.0)))
    y = _num(ev.get("y"), FAR.get(what, 3.0))
    z = _num(ev.get("z"), LIFT.get(what, 0.0))
    if SET in INDOOR:  # the back wall stands at y ~3.3: big things come in smaller and in front of it
        y = min(y, 2.4)
        if size > 4:
            s *= 0.45
    return _num(ev.get("x"), 0.0), y, z, s, size * s


def _make(ev, f_show):
    """the event's prop (or the one an earlier event made); returns (group, x, y, z, size) or None"""
    what = ev.get("what") or ""
    if not what or what not in world.PROPS:
        return None
    if what in REG and ev.get("do") in ("burst", "explode", "fire", "smoke", "flood"):
        return REG[what]
    x, y, z, s, size = _place(ev)
    kw = {"n": max(1, min(16, int(_num(ev.get("n"), 9))))} if what == "crowd" else {}
    g = world.put(what, x=x, y=y, s=s, z=z, color=ev.get("color") or None, **kw)
    if g is None:
        return None
    _show(_meshes(g), f_show)
    REG[what] = (g, x, y, z, size)
    return REG[what]


def _pieces(x, y, z, f, color, n=14, spread=3.0, up=4.0, size=2.0):
    """chunks that fly out and land (burst, explode); bigger props break into bigger chunks"""
    mat = toon(color)
    k0 = max(1.0, size / 2.5)
    spread *= max(1.0, size / 4.0)
    for k in range(n):
        d = (0.25 + 0.25 * RNG.random()) * k0
        o = world.box(_uid(f"chunk{k}"), mat, (x, y, z), (d, d * RNG.uniform(0.4, 1.0), d * RNG.uniform(0.3, 0.9)), outline=0.012)
        _show([o], f)
        a = RNG.uniform(0, 2 * math.pi)
        vx, vy = math.cos(a) * spread * RNG.uniform(0.5, 1.0), math.sin(a) * spread * 0.6 * RNG.uniform(0.5, 1.0)
        vz = up * RNG.uniform(0.6, 1.2)
        T = 22
        for j in range(0, T + 1, 2):
            t = j / FPS
            zz = max(0.12, z + vz * t - 9.0 * t * t)
            _loc(o, f + j, x + vx * t * 1.6, y + vy * t * 1.6, zz)
            o.rotation_euler = (j * 0.3, j * 0.2, j * 0.25)
            o.keyframe_insert("rotation_euler", frame=f + j)
            if zz <= 0.12 and j > 4:
                break


def _flash(x, y, z, f, r=2.2):
    o = world.ball(_uid("flash"), flat("#fff1a8", 3.0), (x, y, z), 1.0, outline=0)
    _show([o], f, f + 12)
    _sc(o, f, 0.2)
    _sc(o, f + 4, r)
    _sc(o, f + 11, 0.05)


def _smoke(x, y, z, f0, f1, dark=True, every=5, size=1.2):
    mat = toon("#4a4e57" if dark else "#c9ccd1")
    k = 0
    for f in range(f0, f1, every):
        if k >= 30:
            break
        o = world.ball(_uid(f"puff{k}"), mat, (x, y, z), 0.5, outline=0, ico=True, sub=1)
        life = 34
        _show([o], f, min(N, f + life))
        dx = RNG.uniform(-0.4, 0.4)
        _loc(o, f, x + RNG.uniform(-0.2, 0.2), y, z)
        _sc(o, f, 0.25 * size)
        _loc(o, f + life * 0.6, x + dx, y + 0.3, z + 2.2 * size)
        _sc(o, f + life * 0.6, 1.5 * size)
        _loc(o, f + life, x + dx * 1.5, y + 0.5, z + 3.4 * size)
        _sc(o, f + life, 0.05)
        k += 1


def _top(rec):
    """height of a registered prop (world space), so fire sits on it"""
    g = rec[0]
    bpy.context.view_layer.update()
    zs = []
    for o in _meshes(g):
        for c in o.bound_box:
            zs.append((o.matrix_world @ Vector(c)).z)
    return max(zs) if zs else 2.0


# ---------------------------------------------------------------- events
def run(ev, f0, f1):
    do = ev.get("do")
    if do not in DOS:
        print("FX_UNKNOWN", do, flush=True)
        return None
    f1 = max(f0 + 6, f1)
    end = N if ev.get("stay") else f1
    x, y, z, s, size = _place(ev)
    info = {"focus": (x, y, max(1.0, z + size * 0.45), max(2.5, size)), "shake": None}

    if do in ("appear", "grow", "drop", "move"):
        rec = _make(ev, f0)
        if not rec:
            return None
        g, x, y, z, size = rec
        info["focus"] = (x, y, max(1.0, z + size * 0.45), max(2.5, size))
        base = tuple(g.scale)[0]
        if do == "appear":
            _sc(g, f0, base * 0.02)
            _sc(g, f0 + 5, base * 1.15)
            _sc(g, f0 + 9, base)
            dust(x, f0 + 2, big=True, y=y)
        elif do == "grow":
            _sc(g, f0, base * 0.15)
            _sc(g, max(f0 + 8, f1 - 4), base)
        elif do == "drop":
            fall = 10
            for j, u in ((0, 0.0), (4, 0.4), (7, 0.7), (fall, 1.0)):
                _loc(g, f0 + j, x, y, z + 12.0 * (1 - u * u))
            fi = f0 + fall
            _sc(g, fi, base)
            _sc(g, fi + 2, base * 1.12, base * 0.8)
            _sc(g, fi + 7, base)
            dust(x, fi, big=True, y=y)
            info["shake"] = (fi, fi + 12)
        else:  # move: comes in from the far side and stops at x ("through": true = crosses and leaves)
            side = -1 if x >= 0 else 1
            x0 = x + side * (10 + size)
            x1 = x - side * (10 + size) if ev.get("through", False) else x
            _loc(g, f0, x0, y, z)
            _loc(g, f1, x1, y, z)
            info["focus"] = (x, y, info["focus"][2], info["focus"][3] + 4)
        return info

    if do in ("burst", "explode"):
        rec = _make(ev, 1)  # it was there before it broke
        cz = z + 1.0
        col = ev.get("color") or "#8d99ae"
        if rec:
            g, x, y, z, size = rec
            cz = z + size * 0.4
            _hide_from(_meshes(g), f0 + 2)
            info["focus"] = (x, y, max(1.0, cz), max(2.5, size))
        _pieces(x, y, cz, f0 + 1, col, n=18 if do == "explode" else 16, spread=3.5 if do == "explode" else 2.6, size=size)
        _smoke(x, y, max(0.5, cz * 0.4), f0 + 1, f0 + 16, dark=False, every=3, size=max(1.0, size * 0.22))
        if do == "explode":
            _flash(x, y, cz, f0, r=max(2.0, size * 0.5))
            _smoke(x, y, cz, f0 + 3, min(end, f0 + 40), dark=True, every=3, size=max(1.0, size * 0.25))
        dust(x, f0 + 2, big=True, y=y)
        info["shake"] = (f0, f0 + (18 if do == "explode" else 10))
        return info

    if do == "flood":
        col = ev.get("color") or "#3a86c8"
        level = max(0.2, min(2.0, _num(ev.get("level"), 0.6)))
        rise = min(int(1.6 * FPS), max(8, int((f1 - f0) * 0.6)))
        root = world.group(_uid("flood"), 0, 2.0, 0, 1.0, 0)
        slab = world.box(_uid("liquid"), toon(col), (0, 0, 0.5), (40.0, 18.0, 1.0), root, outline=0, bevel=0)
        _show([slab], f0, end)
        root.scale = (1, 1, 0.01)
        root.keyframe_insert("scale", frame=f0)
        root.scale = (1, 1, level)
        root.keyframe_insert("scale", frame=f0 + rise)
        # the wave rushes from far behind toward the cast, stops behind them and sinks while the liquid takes over
        # (it used to end at y -1.2, in front of the cast, and filled the whole frame for ~0.5 s on close shots)
        wv = world.put("wave", x=0, y=14, s=1.0, color=col)
        if wv is not None:
            hit = f0 + rise
            _show(_meshes(wv), f0, min(N, hit + 8))
            _loc(wv, f0, 0, 14, 0)
            _sc(wv, f0, 1.4, 0.8)
            _loc(wv, hit, 0, 3.2, 0)
            _sc(wv, hit, 1.5, 1.1)
            _sc(wv, hit + 8, 1.5, 0.15)
        root.scale = (1, 1, 0.01)
        root.keyframe_insert("scale", frame=f0 + rise // 2)
        FLOODS.append((f0, end, level))
        info["focus"] = (0, 2.0, 1.6, 6.0)
        info["shake"] = (f0 + rise // 3, f0 + rise)
        return info

    if do in ("fire", "smoke"):
        rec = _make(ev, 1) if ev.get("what") else None
        fx, fy, fz = x, y, z
        if rec:
            g, fx, fy, _, size = rec
            fz = _top(rec) * 0.85
        if do == "fire":
            for k in range(5):
                c = ("#ff6b1a", "#ffb000", "#ff8c1a", "#ffd23f", "#ff5a1a")[k]
                ox, oy = RNG.uniform(-0.6, 0.6) * max(1, size * 0.15), RNG.uniform(-0.3, 0.3)
                fl = world.cyl(_uid(f"flame{k}"), flat(c, 2.2), (fx + ox, fy + oy - 0.5, fz), 0.45, 1.6, r2=0.02, verts=10, outline=0)
                _show([fl], f0, end)
                _sc(fl, f0, 0.05)
                for f in range(f0 + 3, end + 1, 3):
                    h = RNG.uniform(0.7, 1.35)
                    _sc(fl, f, RNG.uniform(0.85, 1.1), h)
            _smoke(fx, fy, fz + 1.4, f0 + 4, end, dark=True, every=6)
        else:
            _smoke(fx, fy, fz + 0.3, f0, end, dark=bool(ev.get("dark", True)), every=4)
        info["focus"] = (fx, fy, max(1.0, fz + 1.0), max(3.0, size))
        return info

    if do in ("rain", "snow"):
        n = max(20, min(120, int(_num(ev.get("n"), 70))))
        rain = do == "rain"
        mat = flat("#bcd7ef" if rain else "#ffffff", 1.0)
        T = 9 if rain else 60
        for k in range(n):
            px, py = RNG.uniform(-7, 7), RNG.uniform(-1.5, 7)
            o = (world.cyl(_uid(f"drop{k}"), mat, (px, py, 9), 0.015, 0.4, verts=6, outline=0) if rain
                 else world.ball(_uid(f"flake{k}"), mat, (px, py, 9), 0.05, outline=0, ico=True, sub=1))
            _show([o], f0, end)
            t = f0 - int(RNG.random() * T)
            while t < end:
                a, b = max(f0, t), t + T
                za = 9.0 * (1 - (a - t) / T)
                drift = 0.0 if rain else 0.4 * math.sin(k)
                _loc(o, a, px, py, za)
                _loc(o, b, px + drift, py, 0.0)
                t = b + 1
        info["focus"] = (0, 2.0, 1.6, 6.0)
        return info

    if do == "crowd_run":
        ev2 = dict(ev, what="crowd")
        x, y, z, s, size = _place(ev2)
        g = world.put("crowd", x=x, y=y, s=s, z=0, color=ev.get("color") or None,
                      n=max(3, min(16, int(_num(ev.get("n"), 9)))))
        if g is None:
            return None
        _show(_meshes(g), f0, end)
        side = -1 if x >= 0 else 1
        x0, x1 = x + side * 12, x - side * 12
        steps = max(2, (f1 - f0) // 4)
        for j in range(steps + 1):
            f = f0 + j * (f1 - f0) // steps
            _loc(g, f, x0 + (x1 - x0) * j / steps, y, 0.15 if j % 2 else 0.0)
        info["focus"] = (x, y, 1.2, 5.0)
        return info
    return None


def shot(focus, turn=1):
    """camera path for an event beat: frames the event, slow push in. Returns p(u) -> (cam, target)."""
    x, y, z, size = focus
    dist = 3.5 + size * 1.25
    c0 = (x * 0.6 - turn * 0.8, y - dist, z * 0.7 + 0.9)
    c1 = (x * 0.6 - turn * 0.4, y - dist * 0.88, z * 0.7 + 0.8)
    t0 = (x, y, z)

    def path(u):
        return tuple(c0[j] + (c1[j] - c0[j]) * u for j in range(3)), t0
    return path
