"""Rebuild one 1600x640 Cycles layer in a new background Blender process.
Use Blender 4.3.2. The eight indices here follow the UI button order.
"""

import math
import os
import random
import sys
from math import cos, exp, pi, sin

import bpy
from mathutils import Vector

b = bpy
D = b.data
if not b.app.background:
    raise RuntimeError("Run in a dedicated background process")
b.ops.wm.read_factory_settings(use_empty=True)
s = b.context.scene

args = sys.argv[sys.argv.index("--") + 1 :]
names = "Melancholic Dreamy Calm Anxious Nostalgic Hopeful Lonely Furious".split()
if len(args) != 2 or args[0] not in names:
    raise ValueError(
        "Usage: blender -b --factory-startup --python-exit-code 1 -P scripts/prism.py -- Dreamy output-directory"
    )
m = names.index(args[0])
RES, SAMPLES = 1920, 12
s.render.engine = "CYCLES"
s.cycles.samples = SAMPLES
s.cycles.use_denoising = False
s.cycles.max_bounces = 9
s.cycles.glossy_bounces = 3
s.cycles.transmission_bounces = 8
s.cycles.diffuse_bounces = 0
s.cycles.use_adaptive_sampling = False
s.render.resolution_x = RES
s.render.resolution_y = RES * 9 // 16
s.render.resolution_percentage = 100
s.view_settings.view_transform = "Standard"
s.render.filter_size = 1.42
s.world = D.worlds.new("Darkroom")
s.world.color = (0.04, 0.054, 0.06)
s.render.image_settings.color_mode = "RGB"
s.render.image_settings.color_depth = "8"

title, primary, secondary, shade, count, angle, rad = [
    ("Rain After Midnight", "729aff", "daaaff", "121125", 18500, 0.36, 168),
    ("Floating Memories", "71ffda", "ffc077", "080e15", 26400, -0.31, 194),
    ("Room to Breathe", "9cdeb1", "fff4bd", "0e1914", 5200, 0.03, 220),
    ("Fragments in Motion", "ff164e", "ff76cf", "14050d", 16000, -0.56, 148),
    ("Traces on Tape", "ffa551", "ffdd99", "1a100c", 14300, 0.18, 211),
    ("A Light Ahead", "6ce9fd", "ffd652", "051721", 18700, -0.46, 166),
    ("Echoes Without Answers", "8482ff", "72bafc", "080c20", 3800, 0.59, 149),
    ("Pressure Into Fire", "ff4f13", "ffbe20", "1c0806", 27500, -0.17, 210),
][m]
s.name = "Emotional Particle / " + title


def rgb(h):
    return [int(h[i : i + 2], 16) for i in (0, 2, 4)]


def palette(c):
    if m == 1:
        return c
    if c == "080e15":
        return shade
    r, g, b = rgb(c)
    if g > r * 1.08 or b > r * 1.14:
        base = primary
    elif r > b * 1.13:
        base = secondary
    else:
        return c
    bright = max(r, g, b)
    white = min(r, g, b) / bright
    if c in [
        "71ffda",
        "15ead4",
        "18d9e3",
        "47ffda",
        "3ccec9",
        "55fff3",
        "57dfcc",
        "2bdedf",
        "082020",
        "092028",
        "092534",
        "298180",
    ]:
        white = 0
    if c in ["96efd6", "5eb9ac", "96f6dc", "79cfbe"]:
        white = 0.38
    return "".join(
        "%02x" % int(bright * (white + (1 - white) * v / 255)) for v in rgb(base)
    )


from functools import lru_cache

palette = lru_cache(None)(palette)
random.seed(97 + m * 31 if m != 1 else 97)
rnd = random.random
norm = random.gauss


def group(name):
    global coll
    coll = D.collections.new(name)
    s.collection.children.link(coll)


group("00   /   Optical bench")


def obj(name, data, pt=(0, 0, 0), mat=None):
    o = D.objects.new(name, data)
    coll.objects.link(o)
    o.location = pt
    if mat:
        data.materials.append(mat)
    return o


camera = D.cameras.new("Front elevation")
camera.type = "ORTHO"
camera.ortho_scale = 19.2
s.camera = obj("Camera", camera, (0, 0, 25))


def xyz(x, y, z):
    return ((x - 960) / 100, (540 - y) / 100, z / 100)


def col(c, k=1):
    if isinstance(c, str):
        c = palette(c)
    if isinstance(c, str):
        c = tuple((int(c[i : i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))
    return tuple(v * k for v in c)


def add(*args):
    return tuple(map(sum, zip(*args)))


def mat(name, shader):
    m = D.materials.new(name)
    m.use_nodes = True
    m.cycles.emission_sampling = "NONE"
    n = m.node_tree.nodes
    n.clear()
    out = n.new("ShaderNodeOutputMaterial")
    out.location = (390, 0)
    sh = n.new("ShaderNode" + shader)
    m.node_tree.links.new(sh.outputs[0], out.inputs[0])
    return m, sh


inks = {}


def emit(c, k=1):
    key = (c, k)
    if key in inks:
        return inks[key]
    m, q = mat("Lumen  •  " + str(c) + " / " + str(k), "Emission")
    q.inputs[0].default_value = (*col(c, k), 1)
    inks[key] = m
    return m


def metal(name, c, gloss, rough=0.16, trans=0, ior=1.48):
    m, q = mat(name, "BsdfPrincipled")
    for i, v in [
        ("Base Color", (*col(c), 1)),
        ("Metallic", gloss),
        ("Roughness", rough),
        ("Transmission Weight", trans),
        ("IOR", ior),
    ]:
        q.inputs[i].default_value = v
    if trans == 0:
        q.inputs["Emission Color"].default_value = (*col(c, 0.08), 1)
        q.inputs["Emission Strength"].default_value = 1.0
    return m


def mesh(name, verts, faces, m=None):
    me = D.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    return obj(name, me, mat=m)


def smooth(o):
    for f in o.data.polygons:
        f.use_smooth = True
    return o


ink, q = mat("Photometric gradient", "Emission")
a = ink.node_tree.nodes.new("ShaderNodeVertexColor")
a.layer_name = "Tint"
a.location = (-240, 0)
ink.node_tree.links.new(a.outputs[0], q.inputs[0])


def tinted(name, vs, fs, cs):
    o = mesh(name, vs, fs, ink)
    att = o.data.color_attributes.new(name="Tint", type="FLOAT_COLOR", domain="POINT")
    att.data.foreach_set("color", [v for c in cs for v in (*c, 1)])
    return o


def line(name, ps, th, m, cycle=False, bevel=1):
    cr = D.curves.new(name, "CURVE")
    cr.dimensions = "3D"
    cr.bevel_resolution = bevel
    cr.bevel_depth = th / 200
    sp = cr.splines.new("POLY")
    sp.points.add(len(ps) - 1)
    for p, pt in zip(sp.points, ps):
        p.co = (*xyz(*pt[:3]), 1)
        if len(pt) > 3:
            p.radius = pt[3]
    sp.use_cyclic_u = cycle
    return obj(name, cr, mat=m)


def studio(x, y, z, w, h, c, k, angle):
    ps = [
        xyz(
            x + i * w * cos(angle) - j * h * sin(angle),
            y + j * h * cos(angle) + i * w * sin(angle),
            z,
        )
        for i, j in [(-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)]
    ]
    o = mesh("Bounce card", ps, [(0, 1, 2, 3)], emit(c, k))
    o.visible_camera = False


studio(130, -460, 900, 1830, 360, "c9eaff", 2.3, -0.46)
studio(2170, 460, 820, 260, 1350, "acffe6", 1.8, -0.32)
studio(-530, 680, 700, 130, 1600, "c8f6ff", 2, 0.1)
studio(1400, 1790, 800, 1740, 100, "ffc284", 1.3, -0.54)
studio(0, 1790, 320, 1700, 70, "6affea", 2, 0.16)
studio(510, 90, 1500, 1060, 100, "eefaff", 1.25, -0.5)
studio(90, -1440, 500, 3700, 480, "ccf5ff", 5, -0.35)
studio(-200, 1050, 450, 180, 1600, "69eeff", 4, 0.63)
studio(2400, 1150, 600, 140, 2000, "ffbc7d", 4, 0.86)
group("01   /   Obsidian chassis")
vs = []
cs = []
fs = []
for j in range(137):
    y = j * 8 - 4
    for i in range(243):
        x = i * 8 - 8
        vs.append(xyz(x, y, -430))
        u = (x - 960) / 960
        v = (y - 405) / 325
        c = add(
            col("080e15"),
            col("092028", exp(-u * u * 1.55 - v * v * 1.62)),
            col("092534", exp(-((u + 0.48) ** 2 * 6 + v * v * 3))),
            col("082020", exp(-((u - 0.52) ** 2 * 6 + v * v * 3))),
            col("121e2a", exp(-((u + 0.9) ** 2 * 5 + (y / 290) ** 2))),
            col("111b22", exp(-((u - 0.93) ** 2 * 5 + (y / 310) ** 2))),
        )
        c = add(
            c, col("298180", 0.56 * exp(-((x - 960) ** 2 + (y - 365) ** 2) / 160**2))
        )
        cs.append(c)
        if i * j:
            k = j * 243 + i
            fs.append((k - 244, k - 1, k, k - 243))
tinted("Deep sea  /  matte", vs, fs, cs)
group("05   /   Resonance field")
cy = 365


def ribbon(t, a, p):
    e = max(0, 1 - abs(t) ** 2) ** 1.3
    x = 960 + t * 740
    y = (
        cy
        + 81 * t * t
        + e
        * (
            98 * sin(9.6 * t - 0.45)
            - 68 * sin(5.7 * t + 0.03)
            + 36 * sin(12 * t + 0.42)
        )
    )
    y += e * (
        a * 74 * cos(7 * t + 0.9)
        + a * 29 * sin(13 * t - 1.2)
        + p * 75 * sin(7 * t + 0.4)
    )
    y = 375 + 208 * math.tanh((y - 375) / 195) + 57 * exp(-(((t - 0.56) / 0.24) ** 2))
    z = (
        e * (112 * sin(8 * t + p) + 79 * a * cos(11 * t + a))
        - 35
        - 145 * exp(-((t / 0.25) ** 2))
    )
    if m == 0:
        y = 407 + e * (
            102 * cos(t * 8 + 0.4) + 32 * sin(t * 13 + a) + 38 * a * sin(6 * t + p)
        )
    if m == 2:
        y = 417 + e * (44 * sin(5 * t) + 34 * a * cos(5 * t) + 23 * p)
    if m == 3:
        h = math.floor(t * 45) / 45
        y = 398 + e * (
            91 * sin(32 * h) + 57 * cos(67 * h) + 39 * a * sin(18 * t + p) + 17 * p
        )
    if m == 4:
        y = 410 + e * (
            77 * sin(11 * t + a * 0.7) + 50 * cos(7 * t + p) + 31 * a * cos(t * 13)
        )
    if m == 5:
        y = 428 + e * (
            76 * sin(11 * t + 0.9)
            - 104 * abs(sin(t * 6.2))
            + 54 * a * cos(t * 7)
            + 36 * p
        )
    if m == 6:
        y = 426 + e * (126 * sin(6 * t) + 17 * a * cos(6 * t) + 19 * p)
    if m == 7:
        y = 425 + e * (
            94 * sin(14 * t)
            - 98 * abs(sin(24 * t + 0.1 * a)) ** 6
            + 53 * a * cos(8 * t)
            + 44 * p * sin(t * 22)
        )
    if m != 1:
        y = 388 + 207 * math.tanh((y - 388) / 185)
    return x, y, z


glass = metal("Borosilicate   /   mint", "d4fff8", 0, 0.002, 1, 1.33)
water = metal("Opal   /   water", "edffff", 0, 0.001, 1, 1.45)
gold = metal("Champagne gold", "ffbf5a", 0.99, 0.037)


def frost(m, hue):
    n = m.node_tree.nodes
    L = m.node_tree.links.new

    def nod(t, x, y):
        q = n.new("ShaderNode" + t)
        q.location = x, y
        return q

    geom = nod("NewGeometry", -1140, 200)

    def lamp(direction, power, k, colour, y):
        d = nod("VectorMath", -890, y)
        d.operation = "DOT_PRODUCT"
        L(geom.outputs[1], d.inputs[0])
        d.inputs[1].default_value = Vector(direction).normalized()
        pos = nod("Math", -680, y)
        pos.operation = "MAXIMUM"
        pos.inputs[1].default_value = 0
        L(d.outputs[1], pos.inputs[0])
        if direction[2] == 1:
            inv = nod("Math", -490, y)
            inv.operation = "SUBTRACT"
            inv.inputs[0].default_value = 1
            L(pos.outputs[0], inv.inputs[1])
            pos = inv
        p = nod("Math", -290, y)
        p.operation = "POWER"
        p.inputs[1].default_value = power
        L(pos.outputs[0], p.inputs[0])
        c = nod("VectorMath", -110, y)
        c.operation = "SCALE"
        c.inputs[0].default_value = col(colour, k)
        L(p.outputs[0], c.inputs[3])
        return c

    lights = [
        lamp((0, 0, 1), 3, 1.22, hue, 1100),
        lamp((-0.44, 0.58, 0.71), 78, 0.64, "cdffff", 780),
        lamp((-0.38, 0.58, 0.72), 320, 2.9, "ffffff", 460),
        lamp((0.67, -0.53, 0.47), 96, 1.1, "ffc37e", 140),
        lamp((0.5, 0.73, 0.4), 52, 0.73, "65f6ff", -200),
    ]
    src = lights[0]
    for i, t in enumerate(lights[1:]):
        op = nod("VectorMath", 100 + i * 180, 660)
        op.operation = "ADD"
        L(src.outputs[0], op.inputs[0])
        L(t.outputs[0], op.inputs[1])
        src = op
    bs = n.get("Principled BSDF")
    bs.location = (860, 640)
    n.get("Material Output").location = (1210, 620)
    L(src.outputs[0], bs.inputs["Emission Color"])
    bs.inputs["Emission Strength"].default_value = 1


frost(water, "62d6f2")
frost(glass, "3ccec9")
frost(gold, "ffad43")


def sphere(x, y, z, r, m, name="Droplet"):
    import bmesh

    me = D.meshes.new(name)
    bm = bmesh.new()
    n = 128 if r > 50 else (48 if r > 9 else 24)
    bmesh.ops.create_uvsphere(bm, u_segments=n, v_segments=n // 2, radius=r / 100)
    bm.to_mesh(me)
    bm.free()
    return smooth(obj(name, me, xyz(x, y, z), m))


# optical filaments, some dim, some fine and bright
for j in range(5):
    a = [-0.58, 0.48, 0.05, 1.27, -1.42][j]
    p = [0.95, -0.9, 0.11, 0.08, 0.44][j]
    hue = ["55fff3", "57dfcc", "a3f9ed", "ffb86a", "78bfff"][j]
    for i in range(4 if m == 6 else 12 if m == 2 else 27 if j < 3 else 12):
        u = i / 27
        ps = []
        for l in range(421):
            t = l / 210 - 1
            x, y, z = ribbon(t, a + u * 0.52, p + u * 0.48)
            ps.append(
                (
                    x,
                    y,
                    z,
                    ((1 - abs(t) ** 3) ** 1.3)
                    * (0.62 + 0.38 * cos(11 * t + u * 3 + j)),
                )
            )
        line(
            "Partial %02d" % j,
            ps,
            1.38 if i == 0 else 0.72,
            emit(
                hue, (3.5 if i == 0 else 0.42) if j < 3 else (2.1 if i == 0 else 0.23)
            ),
            False,
            0,
        )
# particle cloud
group("06   /   Suspended granules")
from bmesh import new, ops

bm = new()
ops.create_icosphere(bm, subdivisions=1, radius=1)
bm.verts.index_update()
template = [tuple(v.co) for v in bm.verts]
faces = [tuple(v.index for v in f.verts) for f in bm.faces]
bm.free()


def reset():
    global vs, fs, cs
    vs = []
    fs = []
    cs = []


def dot(x, y, z, r, color):
    p = len(vs)
    for dx, dy, dz in template:
        vs.append(xyz(x + r * dx, y + r * dy, z + r * dz))
        cs.append(color)
    fs.extend([(p + i, p + j, p + k) for i, j, k in faces])


def end(name):
    tinted(name, vs, fs, cs)
    reset()


reset()
for i in range(count):
    j = random.randrange(5)
    a = [-0.58, 0.48, 0.05, 1.27, -1.42][j]
    p = [0.95, -0.9, 0.11, 0.08, 0.44][j]
    t = rnd() * 2 - 1
    e = (1 - t * t) ** 0.7
    u = rnd()
    x, y, z = ribbon(t, a + u * 0.52, p + u * 0.48)
    sigma = (rnd() ** 4 * 66 + 2) * e + 1
    x += norm(0, sigma * 0.52)
    y += norm(0, sigma)
    z += norm(0, sigma * 1.6)
    if 161 < y < 780 and math.hypot(x - 960, y - 732) > 196:
        tint = ["75ffde", "2bdedf", "affff5", "ffc077", "70c5ff"][j]
        r = (0.44 + 1.07 * rnd() ** 3 + 3.8 * rnd() ** 48) * (0.48 + 0.52 * e)
        c = col(tint, (0.08 + 3 * rnd() ** 4 + 15 * rnd() ** 40) * (0.10 + 0.90 * e))
        dot(x, y, z, r, c)
end("Granular cloud   /   5 harmonics")
for i in range(700 if m in (6, 2) else 2200):
    x = 960 + norm(0, 407)
    y = 419 + norm(0, 144)
    if not (222 < x < 1698 and 165 < y < 806 and math.hypot(x - 960, y - 732) > 201):
        continue
    dot(
        x,
        y,
        norm(-100, 130),
        0.53 + 1.32 * rnd() ** 4,
        col(random.choice(["ffc487", "a7fff2", "4fcdf5"]), 0.08 + rnd() ** 5 * 2.4),
    )
end("Airborne dust")
for i in range(20 if m in (6, 2) else 105):
    t = norm(0, 0.52)
    if abs(t) > 1:
        continue
    x, y, z = ribbon(t, norm(0.1, 0.84), norm(0.1, 1))
    y += norm(0, 65)
    if (
        182 < y < 753
        and math.hypot(x - 960, y - 365) > 144
        and math.hypot(x - 960, y - 732) > 202
    ):
        r = 1.6 + 9 * rnd() ** 4
        sphere(x, y, z + 115, r, random.choice([gold, water, glass]))
for x, y, r in (
    []
    if m in (3, 6, 7)
    else [
        (425, 360, 23),
        (640, 550, 29),
        (780, 247, 14),
        (1250, 469, 23),
        (1441, 312, 32),
        (1478, 532, 12),
        (1175, 543, 9),
        (721, 265, 6),
        (498, 598, 8),
        (1498, 339, 7),
        (1340, 578, 16),
        (360, 508, 9),
        (368, 523, 5),
    ]
):
    sphere(x, y, 169, r, water if r > 12 else gold)
    if r > 12:
        sphere(x, y, 165, r * 0.075, emit("affff3", 6))
if m in (0, 3, 5, 7):
    for i in range([440, 0, 0, 480, 0, 245, 0, 360][m]):
        t = rnd() * 1.83 - 0.915
        x, y, z = ribbon(t, rnd(), rnd())
        y += norm(0, 83)
        if not (195 < y < 673 and math.hypot(x - 960, y - 732) > 205):
            continue
        dx, dy = {0: (-5, 27), 3: (37, 0), 5: (7, -15), 7: (19 * t, -30)}[m]
        k = 0.25 + rnd()
        line(
            "Trail",
            [(x, y, z, 1), (x + dx * k, y + dy * k, z, 0.04 if m != 3 else 1)],
            0.65 + rnd() ** 3 * 1.8,
            emit(random.choice(["71ffda", "ffc077"]), random.choice([0.2, 0.6, 1.8])),
            False,
            0,
        )
group("07   /   The prism")
sphere(
    960, cy, 146, [105, 118, 97, 92, 112, 106, 77, 122][m], glass, "Main optical lens"
)
sphere(960, cy, 146, 23, water, "Pearl")
sphere(960, cy, 146, 6, emit("ffefbc", 98), "Exciter")
for j in range(2):
    for i in range(360):
        a = rnd() * 2 * pi
        r = norm(64, 5.6)
        x = 960 + r * cos(a)
        y = cy + r * (0.38 * sin(a) + cos(a) * (-0.36 if j == 0 else 0.35))
        z = 146 + sin(a) * r * 0.8
        dot(
            x,
            y,
            z,
            0.35 + rnd() * 0.88,
            col("ffb65d" if j == 0 else "80fff6", 1.92 * rnd()),
        )
end("Core spectrum")
for j in range(3):
    pts = []
    for i in range(480):
        a = i * pi / 240
        r = rad + j * 4
        pts.append(
            (
                960 + r * cos(a),
                cy + r * (0.31 * sin(a) + angle * cos(a)),
                146 + r * 0.93 * sin(a),
                0.7 + 0.28 * cos(3 * a + j),
            )
        )
    line(
        "Satellite ring",
        pts,
        0.91 if not j else 0.45,
        emit("ffd395", 1.4 if not j else 0.6),
        True,
    )
for i in range(900):
    a = rnd() * 2 * pi
    r = norm(rad + 3, 4)
    dot(
        960 + r * cos(a),
        cy + r * (0.31 * sin(a) + angle * cos(a)) + norm(0, 2),
        146 + r * 0.93 * sin(a),
        0.25 + rnd() ** 4 * 1.35,
        col("ffca7e", rnd() * 4),
    )
end("Orbital dust")
group("08   /   Diffusion")
veil = ink.copy()
veil.name = "Optical diffusion"
nodes = veil.node_tree.nodes
L = veil.node_tree.links.new
tr = nodes.new("ShaderNodeBsdfTransparent")
tr.location = (0, -180)
op = nodes.new("ShaderNodeAddShader")
op.location = (240, 0)
L(nodes.get("Emission").outputs[0], op.inputs[0])
L(tr.outputs[0], op.inputs[1])
L(op.outputs[0], nodes.get("Material Output").inputs[0])
nodes.get("Material Output").location = (475, 0)


def flare(x, y, z, rx, ry, c, k, mode=0):
    n = 48
    vs.append(xyz(x, y, z))
    cs.append(col(c, k))
    for i in range(1, 17):
        u = i / 16
        power = (
            exp(-u * u * 6.8)
            if not mode
            else (1 + 0.45 * exp(-(((u - 0.73) / 0.12) ** 2))) * (1 - u**6) ** 2
        )
        for j in range(n):
            a = 2 * pi * j / n
            t = len(vs)
            vs.append(xyz(x + rx * u * cos(a), y + ry * u * sin(a), z))
            cs.append(col(c, k * power))
            p = t + 1 if j < n - 1 else t + 1 - n
            fs.append((t - n, p - n, p, t) if i > 1 else (t - n - j + 47, t, p))


def mist(name):
    o = tinted(name, vs, fs, cs)
    o.data.materials[0] = veil
    o.visible_glossy = False
    o.visible_transmission = False
    reset()


for j in range(65):
    t = j / 32 - 1
    x, y, z = ribbon(t, 0.1, 0.15)
    flare(x, y, -360, 152, 173, "15ead4" if t < 0 else "18d9e3", 0.019 * (1 - t * t))
mist("Mist")
for i in range(75):
    t = rnd() * 1.87 - 0.94
    x, y, z = ribbon(t, norm(0.1, 0.8), norm(0.1, 0.5))
    y += norm(0, 82)
    if not (
        203 < y < 720
        and math.hypot(x - 960, y - 732) > 240
        and math.hypot(x - 960, y - 365) > 160
    ):
        continue
    r = 4 + 19 * rnd() ** 2
    flare(
        x,
        y,
        289 + i,
        r,
        r,
        random.choice(["58f6ff", "ffe4a0", "5affdb"]),
        0.006 + 0.06 * rnd() ** 2,
        1,
    )
mist("Circles of confusion")
flare(960, 365, 312, 285, 285, "47ffda", 0.104)
flare(960, 365, 313, 136, 107, "ffb45d", 0.28)
flare(960, 365, 314, 385, 4, "fff4bb", 0.63)
flare(960, 365, 315, 315, 21, "ffbd68", 0.22)
flare(960, 365, 316, 71, 71, "ffdda0", 0.66)
mist("Bloom")
s.use_nodes = True
tree = s.node_tree
tree.nodes.clear()
rl = tree.nodes.new("CompositorNodeRLayers")
rl.location = (-500, 0)
g = tree.nodes.new("CompositorNodeGlare")
g.glare_type = "FOG_GLOW"
g.quality = "HIGH"
g.threshold = 1.05
g.size = 8 if RES >= 2304 else 7
g.mix = 0
g.location = (-265, 0)
tree.links.new(rl.outputs["Image"], g.inputs[0])
g2 = tree.nodes.new("CompositorNodeGlare")
g2.glare_type = "FOG_GLOW"
g2.quality = "HIGH"
g2.threshold = 1.6
g2.size = 9 if RES >= 2304 else 8
g2.mix = -0.27
tree.links.new(g.outputs[0], g2.inputs[0])
out = tree.nodes.new("CompositorNodeComposite")
out.location = (230, 0)
tree.links.new(g2.outputs[0], out.inputs[0])
s.render.use_border = True
s.render.use_crop_to_border = True
s.render.border_min_x = 160 / 1920
s.render.border_max_x = 1760 / 1920
s.render.border_min_y = 300 / 1080
s.render.border_max_y = 940 / 1080
s.render.image_settings.file_format = "PNG"
s.render.image_settings.compression = 55
s.render.filepath = os.path.abspath(os.path.join(args[1], names[m] + ".png"))
b.ops.render.render(write_still=True)
