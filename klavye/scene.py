"""Agac evde manyetik klavye tanitimi: 480 kare, 24 fps, 96 BPM (1 vurus = 15 kare). Birim: desimetre.
kullanim: python scene.py  ->  klavye/build/sahne.blend"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from util import *; import keyboard as K
S = bpy.context.scene; S.frame_start, S.frame_end = 1, 480; S.render.fps = 24; random.seed(11)
pi, sin, cos = math.pi, math.sin, math.cos
SNAP = 360; CUTS = [1, 120, 180, 240, 375]
FL, EAVE, RIDGE, XW, YB, YF = -7.5, 13., 23., 19., 24., -26.   # zemin, sacak, mahya, yan duvar, arka/on duvar
FX = 2.5                                                          # somine merkezi

# ---------------------------------------------------------------- malzemeler
M_table = texmat("Masa", "wood_table_worn", 7.5, "U", (1.05, .92, .80), .95, 1.35, (.18, .62), 1.2, coat=.12, var=.16)
M_wall = texmat("Duvar", "wood_planks", 15, "U", (1, .86, .70), .95, .62, (.35, 1.), 1.2)
M_floor = texmat("Zemin", "weathered_brown_planks", 18, "U", (1, .84, .66), 1.05, .85, (.25, .85), 1.)
M_roof = texmat("Cati", "weathered_brown_planks", 18, "U", (1, .80, .60), 1., .6, (.4, 1.), 1.)
M_beam = texmat("Kiris", "rough_wood", 6, "V", (1., .70, .44), 1.25, .62, (.4, 1.), 1.3, var=.15)
M_bark = texmat("Kabuk", "bark_brown_02", 10, "V", (1, .86, .68), .85, .75, (.5, 1.), 1.5)
M_stone = texmat("Tas", "rustic_stone_wall_02", 13, "U", (1., .90, .80), .7, .72, (.45, 1.), 1.4)
M_hearth = texmat("Ocak tasi", "stone_tiles_02", 14, "U", (1, .88, .76), .8, .7, (.35, .9), 1.)
M_soot = texmat("Is", "rustic_stone_wall_02", 9, "U", (.30, .24, .20), .5, .5, (.7, 1.), 1.2)
M_log = texmat("Odun", "pine_bark", 6, "V", (1, .78, .6), .9, .8, (.6, 1.), 1.5, var=.2)
M_rug = texmat("Hali", "poly_wool_herringbone", 2.7, "U", (.55, .20, .11), 1.2, .9, (.8, 1.), 1.)
M_iron = mat("Dokme demir", (.018, .017, .016), .55, .8, bump=.3, bscale=30); M_brass = mat("Pirinc dekor", (.80, .50, .20), .28, 1.)
M_rope = mat("Halat", (.20, .125, .06), .95, bump=1., bscale=9); M_cut = mat("Odun kesiti", (.52, .33, .17), .8, bump=.5, bscale=6)

# ---------------------------------------------------------------- ahsap masa
random.seed(5); y = -5.2
for i, w in enumerate((1.95, 2.25, 1.9, 2.3, 2.05)):
    box(f"Masa tahta {i}", (19 + random.uniform(-.12, .12), w - .035, .62), (0, y + w / 2, -.31 + random.uniform(-.006, .006)), (random.uniform(-.0015, .0015), 0, 0), M_table, .045, "Masa", seed=40 + i, segs=3); y += w
for x in (-7.2, 7.2):
    box("Masa kiris", (.9, 9.6, .8), (x, 0, -1.0), m=M_table, c="Masa")
    for yy in (-3.8, 3.8): box("Masa ayak", (.95, .95, 6.1), (x, yy, -4.45), m=M_table, c="Masa")
box("Masa bag", (14, .6, .9), (0, 0, -5.2), m=M_table, c="Masa")

# ---------------------------------------------------------------- oda
def quad(name, vs, m, uvs, c="Oda"):
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], [list(range(len(vs)))]); u = me.uv_layers.new(name="UVMap")
    for l, q in zip(me.loops, uvs): u.data[l.index].uv = q
    me.materials.append(m); return obj(name, me, c)
def wall_with_hole(name, origin, ux, W, holes, gable):
    """Dikey duzlem; daire pencere delikleriyle. ux: yatay yon."""
    bm = bmesh.new(); o = Vector(origin); ux = Vector(ux); top = [(W, EAVE)] + ([(W / 2, RIDGE)] if gable else []) + [(0, EAVE)]
    outer = [(0, FL), (W, FL)] + top; E = []
    def loop(ps): vs = [bm.verts.new((a, b, 0)) for a, b in ps]; E.extend(bm.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs)))
    loop(outer)
    for hx, hz, r in holes: loop([(hx + r * cos(2 * pi * k / 64), hz + r * sin(2 * pi * k / 64)) for k in range(64)])
    bmesh.ops.triangle_fill(bm, edges=E, use_beauty=True, use_dissolve=False); uv = uvlayer(bm)
    for f in bm.faces:
        for l in f.loops: a, b, _ = l.vert.co; l[uv].uv = (a / 15 + .13, b / 15)
    for v in bm.verts: a, b, _ = v.co; v.co = o + ux * a + Vector((0, 0, b))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(M_wall); ob = obj(name, me, "Oda")
    s = ob.modifiers.new("k", "SOLIDIFY"); s.thickness = .8; s.offset = 0; return ob
WIN = (-10.2, 5.6, 4.1); WIN2 = (4.0, 5.2, 4.3)    # arka duvar (x,z,r), sag duvar (y,z,r)
wall_with_hole("Arka duvar", (-XW, YB, 0), (1, 0, 0), 2 * XW, [(WIN[0] + XW, WIN[1], WIN[2])], True)
wall_with_hole("On duvar", (-XW, YF, 0), (1, 0, 0), 2 * XW, [], True)
wall_with_hole("Sag duvar", (XW, YF, 0), (0, 1, 0), YB - YF, [(WIN2[0] - YF, WIN2[1], WIN2[2])], False)
wall_with_hole("Sol duvar", (-XW, YF, 0), (0, 1, 0), YB - YF, [], False)
def window(c, ax, r):
    pts = [Vector(c) + (Vector(ax) * cos(a) + Vector((0, 0, 1)) * sin(a)) * (r + .15) for a in [2 * pi * k / 72 for k in range(73)]]
    tube("Pencere cerceve", pts, .38, M_beam, 10, closed_ends=False)
    n = Vector((0, 0, 1)).cross(Vector(ax))
    for a in (0, pi / 2):
        d = Vector(ax) * cos(a) + Vector((0, 0, 1)) * sin(a); tube("Pencere kayit", [Vector(c) - d * r, Vector(c) + d * r], .16, M_beam, 8)
window((WIN[0], YB - .1, WIN[1]), (1, 0, 0), WIN[2]); window((XW - .1, WIN2[0], WIN2[1]), (0, 1, 0), WIN2[2])
L_ = YB - YF
quad("Zemin", [(-XW, YF, FL), (XW, YF, FL), (XW, YB, FL), (-XW, YB, FL)], M_floor, [(0, 0), (0, 2 * XW / 18), (L_ / 18, 2 * XW / 18), (L_ / 18, 0)])
sl = math.hypot(XW, RIDGE - EAVE)
for s in (-1, 1): quad("Cati", [(s * XW, YF, EAVE), (s * XW, YB, EAVE), (0, YB, RIDGE), (0, YF, RIDGE)], M_roof, [(0, 0), (L_ / 18, 0), (L_ / 18, sl / 18), (0, sl / 18)])
ang = math.atan2(RIDGE - EAVE, XW)
for i, yy in enumerate(range(-22, 24, 5)):
    for s in (-1, 1): box(f"Mertek {i}{s}", (sl + .6, .8, 1.0), (s * XW / 2, yy, (EAVE + RIDGE) / 2 - .5), (0, s * ang, 0), M_beam, .08)
box("Mahya", (1.2, L_, 1.4), (0, (YB + YF) / 2, RIDGE - .9), m=M_beam)
for i, yy in enumerate((-7, 5.5, 17)): box(f"Baglama {i}", (2 * XW, 1.1, 1.3), (0, yy, EAVE - .4), m=M_beam, bevel=.12, cuts=14, wob=.35)
for s in (-1, 1):
    box("Sacak kirisi", (1.1, L_, 1.2), (s * (XW - .5), (YB + YF) / 2, EAVE - .5), m=M_beam)
    for yy in (-7, 11.5, YB - .8): box("Dikme", (1.2, 1.2, EAVE - FL), (s * (XW - .6), yy, (EAVE + FL) / 2), m=M_beam, bevel=.12, cuts=10, wob=.3)
box("Supurgelik", (2 * XW, .3, 1.0), (0, YB - .55, FL + .5), m=M_beam)
# hali
lathe("Hali", [(0, .10), (7.6, .10), (7.8, .06), (7.8, 0)], M_rug, 96, "Oda", (1.5, 12.0, FL))
me = bpy.data.objects["Hali"].data; u = me.uv_layers.new(name="UVMap")
for l in me.loops: co = me.vertices[l.vertex_index].co; u.data[l.index].uv = (co.x / 2.7, co.y / 2.7)

# ---------------------------------------------------------------- somine
OW, OZ0, OZ1, FD = 9.6, -4.3, 3.0, 5.2; FY = YB - FD      # agiz genisligi, taban, ust, derinlik
gridbox("Somine sol", (3.4, FD, OZ1 - FL), (FX - OW / 2 - 1.7, FY + FD / 2, (OZ1 + FL) / 2), M_stone)
gridbox("Somine sag", (3.4, FD, OZ1 - FL), (FX + OW / 2 + 1.7, FY + FD / 2, (OZ1 + FL) / 2), M_stone)
gridbox("Somine baca", (OW + 4.6, FD - .8, RIDGE - OZ1), (FX, FY + FD / 2 + .4, (RIDGE + OZ1) / 2 + .6), M_stone, .2)
gridbox("Ocak tabani", (OW + 8.4, FD + 3.2, OZ0 - FL), (FX, FY + FD / 2 - 1.6, (OZ0 + FL) / 2), M_stone, .18, .28)
box("Ocak tabla", (OW + 8.9, FD + 3.7, .42), (FX, FY + FD / 2 - 1.75, OZ0 + .12), m=M_hearth, bevel=.1)
box("Ocak ic arka", (OW, .4, OZ1 - OZ0), (FX, YB - .7, (OZ0 + OZ1) / 2), m=M_soot, bevel=0)
for s in (-1, 1): box("Ocak ic yan", (.3, FD - .4, OZ1 - OZ0), (FX + s * (OW / 2 - .1), FY + FD / 2 + .25, (OZ0 + OZ1) / 2), m=M_soot, bevel=0)
box("Ocak ic tavan", (OW, FD, .3), (FX, FY + FD / 2 + .3, OZ1 + .1), m=M_soot, bevel=0)
box("Somine rafi", (OW + 7.6, 2.3, 1.15), (FX, FY - .35, OZ1 + .60), m=M_beam, bevel=.16, cuts=16, wob=.4)
MZ = OZ1 + 1.20; MY = FY - .45
# odunlar + koz
def ember_mat():
    m = bpy.data.materials.new("Koz"); m.use_nodes = True; t = NT(m.node_tree); p = m.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = (.02, .014, .011, 1); p.inputs["Roughness"].default_value = .95
    tc = t.n("ShaderNodeTexCoord"); a = t.n("ShaderNodeTexVoronoi"); a.inputs["Scale"].default_value = 2.6; b = t.n("ShaderNodeTexNoise", noise_dimensions="4D"); b.inputs["Scale"].default_value = 1.1
    t.l(tc.outputs["Object"], a.inputs["Vector"]); t.l(tc.outputs["Object"], b.inputs["Vector"]); W = b.inputs["W"]
    W.default_value = 0; W.keyframe_insert("default_value", frame=1); W.default_value = 9; W.keyframe_insert("default_value", frame=480)
    v = t.m("MULTIPLY", t.smoothstep(a.outputs[0], .5, .05), t.smoothstep(b.outputs[0], .38, .72)); c = t.n("ShaderNodeValToRGB"); e = c.color_ramp.elements
    e[0].color = (.5, .02, .0, 1); e[1].color = (1, .38, .07, 1); t.l(v, c.inputs[0]); t.l(c.outputs[0], p.inputs["Emission Color"]); t.l(t.m("MULTIPLY", v, 9.), p.inputs["Emission Strength"]); return m
M_ember = ember_mat(); fz = OZ0 + .34; fy = FY + 2.5
bm = bmesh.new(); random.seed(2)
for _ in range(170):
    a, q = random.uniform(0, 2 * pi), random.random() ** .5; s = random.uniform(.14, .34); r_ = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=s)["verts"]
    for v in r_: v.co += Vector((q * 2.9 * cos(a), q * 1.0 * sin(a), .12 + .42 * (1 - q) * random.random())) + noise.noise_vector(v.co * 5 + Vector((a, q, 0))) * s * .45
me = bpy.data.meshes.new("Koz"); bm.to_mesh(me); bm.free(); me.materials.append(M_ember); obj("Koz", me, "Ates", (FX, fy, fz))
def log(name, a, b, r, m=M_log, c="Ates"):
    a, b = Vector(a), Vector(b); n = 9; pts = [a.lerp(b, i / n) + noise.noise_vector(a.lerp(b, i / n) * .8) * .1 for i in range(n + 1)]
    o = tube(name, pts, [r * random.uniform(.94, 1.06) for _ in pts], m, 22, c, .12, 2.); o.data.materials.append(M_cut)
    for f in o.data.polygons:
        if len(f.vertices) > 4: f.material_index = 1
    return o
log("Kutuk1", (FX - 2.6, fy - .3, fz + .55), (FX + 1.9, fy + .3, fz + .62), .46, M_ember); log("Kutuk2", (FX - 1.7, fy + .7, fz + .75), (FX + 2.7, fy - .5, fz + .8), .42, M_ember)
log("Kutuk3", (FX - 1.5, fy - .5, fz + 1.35), (FX + 1.6, fy + .7, fz + 1.65), .36, M_log)
for i in range(7): x = FX - 2.4 + i * .8; tube("Izgara", [(x, fy - 1.5, fz + .85), (x, fy - 1.42, fz + .2), (x, fy + 1.2, fz + .2)], .07, M_iron, 8, "Ates")
tube("Izgara", [(FX - 2.7, fy - 1.46, fz + .55), (FX + 2.7, fy - 1.46, fz + .55)], .06, M_iron, 8, "Ates")
# alev kartlari (Mantaflow dizisi)
fdir = os.path.join(B, "fire"); have = os.path.exists(os.path.join(fdir, "0001.jpg"))
def flame_card(i, x, y, w, h, off, flip, k):
    m = bpy.data.materials.new(f"Alev{i}"); m.use_nodes = True; m.surface_render_method = "BLENDED"; m.use_transparency_overlap = True; nt = m.node_tree; nt.nodes.clear(); t = NT(nt)
    out = t.n("ShaderNodeOutputMaterial"); em = t.n("ShaderNodeEmission"); tr = t.n("ShaderNodeBsdfTransparent"); add = t.n("ShaderNodeAddShader"); lp = t.n("ShaderNodeLightPath")
    if have:
        im = bpy.data.images.load(os.path.join(fdir, "0001.jpg")); im.source = "SEQUENCE"; im.name = f"alev{i}"; ti = t.n("ShaderNodeTexImage", image=im, extension="CLIP")
        iu = ti.image_user; iu.frame_duration = 480; iu.frame_start = 1 - off; iu.frame_offset = 0; iu.use_cyclic = True; iu.use_auto_refresh = True
        c = t.mix(1., ti.outputs[0], ti.outputs[1], "MULTIPLY"); t.l(c, em.inputs[0])
    else: em.inputs[0].default_value = (1, .3, .05, 1)
    em.inputs[1].default_value = k; t.l(em.outputs[0], add.inputs[0]); t.l(tr.outputs[0], add.inputs[1]); t.l(add.outputs[0], out.inputs[0])
    me = bpy.data.meshes.new(f"Alev{i}"); me.from_pydata([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)], [], [(0, 1, 2, 3)]); u = me.uv_layers.new(name="UVMap")
    for l, q in zip(me.loops, ((0, 0), (1, 0), (1, 1), (0, 1)) if not flip else ((1, 0), (0, 0), (0, 1), (1, 1))): u.data[l.index].uv = q
    me.materials.append(m); o = obj(f"Alev{i}", me, "Ates", (x, y, fz + .15)); o.visible_shadow = False; return o
flame_card(0, FX, fy - .1, 7.0, 8.75, 0, False, 3.0); flame_card(1, FX - .5, fy + .7, 6.6, 7.6, 173, True, 2.2); flame_card(2, FX + .7, fy - .75, 5.6, 5.6, 331, False, 1.8)

# ---------------------------------------------------------------- agac govdesi, dallar, yaprak
random.seed(21); TX, TY = -14.6, 14.5
def trunk_pts(): return [(TX + .9 * sin(z * .16), TY + .6 * cos(z * .13), z) for z in [FL - 1 + i * .5 for i in range(66)]]
tr_ = tube("Agac govdesi", trunk_pts(), [2.55 + 1.5 * math.exp(-(i * .5) / 2.2) - .012 * i for i in range(66)], M_bark, 160, "Agac", .16, .9, 10)
def disp(o, s): 
    t = bpy.data.textures.new("k", "IMAGE"); t.image = img(M_bark["disp"], True); d = o.modifiers.new("k", "DISPLACE"); d.texture = t; d.texture_coords = "UV"; d.strength = s; d.mid_level = .5
disp(tr_, .5); tips = []
def branch(name, p0, d, L, r0, depth=0):
    p = Vector(p0); d = Vector(d).normalized(); pts = [p.copy()]; n = max(5, int(L / .5))
    for i in range(n):
        d = (d + noise.noise_vector(p * .45 + Vector((depth * 9, 0, 0))) * .30).normalized(); p = p + d * L / n; pts.append(p.copy())
        if depth and i > n * .3: tips.append((p.copy(), d.copy()))
        if depth < 2 and i > 2 and random.random() < (.32 if depth == 0 else .3): branch(name, p, d + Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-.3, .6))) * .9, L * random.uniform(.25, .45), r0 * (1 - i / n) * .55 + .03, depth + 1)
    tube(name, pts, [r0 * (1 - .82 * i / n) + .02 for i in range(n + 1)], M_bark, 20 if depth == 0 else 8, "Agac", .15, 1.2, 6)
branch("Dal", (TX + 1.5, TY - 1, 9.5), (1, -.25, .22), 17, 1.15); branch("Dal", (TX + 1.0, TY - 2, 8.6), (.25, -1, .42), 15, .9); branch("Dal", (TX + .8, TY + .5, 13), (.8, -.6, .5), 12, .8)
M_leaf = mat("Yaprak", (.05, .12, .025), .55); t = NT(M_leaf.node_tree); p = M_leaf.node_tree.nodes["Principled BSDF"]; at = t.n("ShaderNodeVertexColor", layer_name="renk"); t.l(at.outputs[0], p.inputs["Base Color"]); p.inputs["Subsurface Weight"].default_value = .15
vs, fs, cs = [], [], []
def leaf(p, d, s):
    x = Vector(d).normalized(); y_ = x.cross(Vector((random.uniform(-1, 1), random.uniform(-1, 1), 1))).normalized(); z_ = x.cross(y_); b = len(vs); h = random.random(); g = (.035 + .10 * h, .10 + .09 * h, .018 + .01 * h, 1) if h < .82 else (.35, .16, .03, 1)
    for a, w, dz in ((0, 0, 0), (.28, .26, .02), (.62, .24, -.03), (1, 0, -.16)):
        for sg in ((0,) if w == 0 else (-1, 0, 1)): vs.append(p + x * a * s + y_ * w * sg * s + z_ * (dz + abs(sg) * .06) * s); cs.append(g)
    fs.extend([(b, b + 2, b + 1), (b, b + 3, b + 2), (b + 1, b + 2, b + 5, b + 4), (b + 2, b + 3, b + 6, b + 5), (b + 4, b + 5, b + 7), (b + 5, b + 6, b + 7)])
tips = [q for q in tips if q[0].z > 7.2]
for p_, d_ in tips:
    for _ in range(9): leaf(p_ + Vector([random.gauss(0, .22) for _ in range(3)]), d_ + Vector([random.gauss(0, .8) for _ in range(3)]) + Vector((0, 0, -.35)), random.uniform(.42, .85))
# sarmasik: baglama kirisi ve raf boyunca
def ivy(a, b, n, sag=0.):
    a, b = Vector(a), Vector(b)
    for i in range(n): q = random.random(); p_ = a.lerp(b, q) + Vector((0, random.uniform(-.2, .2), -sag * 4 * q * (1 - q) + random.gauss(0, .16))); leaf(p_, (random.gauss(0, 1), -.6 + random.gauss(0, .5), random.gauss(-.6, .6)), random.uniform(.3, .6))
ivy((-14, 16.4, EAVE - 1.0), (18, 16.4, EAVE - 1.0), 620, .3)
for x in (-6, 1, 9, 14):
    for _ in range(3): ivy((x + random.uniform(-1, 1), 16.4, EAVE - 1.0), (x + random.uniform(-1, 1), 16.3, EAVE - random.uniform(2.5, 5)), 45)
me = bpy.data.meshes.new("Yapraklar"); me.from_pydata(vs, [], fs); ca = me.color_attributes.new("renk", "FLOAT_COLOR", "POINT")
ca.data.foreach_set("color", [c for q in cs for c in q]); me.shade_smooth(); me.materials.append(M_leaf); obj("Yapraklar", me, "Agac"); print("yaprak", len(fs) // 6)
for i in range(7): z = -1.2 + i * .34; pc = Vector((TX + .9 * sin(z * .16), TY + .6 * cos(z * .13), z)); tube("Halat", [pc + Vector((3.0 * cos(a), 3.0 * sin(a), .05 * sin(5 * a))) for a in [2 * pi * k / 60 for k in range(61)]], .17, M_rope, 8, "Agac", closed_ends=False)

# ---------------------------------------------------------------- isik zinciri
M_bulb = mat("Ampul", (1, .8, .5), .3, emit=(1, .50, .16), estr=26); bm = bmesh.new(); wires = []
def string(a, b, n, sag):
    a, b = Vector(a), Vector(b); pts = []
    for i in range(n * 3 + 1): q = i / (n * 3); pts.append(a.lerp(b, q) - Vector((0, 0, sag * 4 * q * (1 - q))))
    tube("Kablo", pts, .035, M_iron, 5, "Isiklar")
    for i in range(1, n * 3, 3):
        for v in bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=.125)["verts"]: v.co.z *= 1.25; v.co += pts[i] - Vector((0, 0, .2))
string((-18, 4.8, EAVE - 1), (-2, 4.8, EAVE - 1), 12, 1.8); string((-2, 4.8, EAVE - 1), (18, 4.8, EAVE - 1), 14, 2.2)
string((-13, 16.2, EAVE - 1.1), (3, 16.2, EAVE - 1.1), 13, 1.9); string((3, 16.2, EAVE - 1.1), (18, 16.2, EAVE - 1.1), 12, 1.7)
me = bpy.data.meshes.new("Ampuller"); bm.to_mesh(me); bm.free(); me.shade_smooth(); me.materials.append(M_bulb); obj("Ampuller", me, "Isiklar")

# ---------------------------------------------------------------- dekor (Poly Haven, CC0)
def imp(i, loc, rz=0, s=1., rx=0, ry=0, only=None):
    with bpy.data.libraries.load(os.path.join(A, "models", i, i + ".blend")) as (a, b): b.objects = [n for n in a.objects if not n.startswith(("wdg", "Sphere", "rig", "Camera", "Light")) and (only is None or only(n))]
    e = empty("D_" + i, "Dekor", loc); e.rotation_euler = (rx, ry, rz); e.scale = (10 * s,) * 3
    for o in b.objects:
        if o.type != "MESH": bpy.data.objects.remove(o); continue
        for md in [m for m in o.modifiers if m.type in ("SUBSURF", "ARMATURE")]: o.modifiers.remove(md)
        o.parent = e; o.matrix_parent_inverse = Matrix(); col("Dekor").objects.link(o)
    return e
lant = imp("Lantern_01", (4.9, 2.9, 0), .6, 1.0); imp("potted_plant_04", (-4.9, 3.0, 0), .4, 1.0)
only = lambda n: n[-2:] in ("01", "02", "03", "04")
bk = imp("book_encyclopedia_set_01", (6.9, 1.6, 0), 0, 1., only=only); bk.rotation_euler = (0, -pi / 2, .35); bk.location = (7.6, 1.2, .2)
imp("mid_century_lounge_chair", (13.2, 10.5, FL), -2.2 + pi / 2 - .9); imp("throw_pillows_01", (-7.0, 13.5, FL + .1), .5, 1.2)
imp("wicker_basket_01", (FX - 8.0, FY - 2.4, FL), .2, 1.7); imp("mantel_clock_01", (FX + .2, MY + .1, MZ), 0, 1.15); imp("Ukulele_01", (-7.2, YB - 1.1, -1.4), 0, 1.) if False else None
imp("brass_candleholders", (FX - 9.6, MY, MZ), 0, .62, only=lambda n: n.endswith("03")); imp("brass_candleholders", (FX + 6.2, MY, MZ), 0, .7, only=lambda n: n.endswith(("01", "02")))
imp("book_encyclopedia_set_01", (FX + 1.9, MY + .1, MZ), 0, .85, only=lambda n: n[-2:].isdigit() and 1 <= int(n[-2:]) <= 9)
imp("potted_plant_01", (FX + 10.2, 17.0, FL), .7, 1.0); imp("wooden_bookshelf_worn", (15.2, YB - 3.4, FL), 0, .9)
rnd = random.Random(1)
for i, z in enumerate((3.0, 6.3, 9.7, 13.1)): imp("decorative_book_set_01", (10.6, YB - 3.5, FL + z * .9 + .35), 0, .9, only=lambda n, i=i: "book_" in n and n[-2:].isdigit() and i * 22 <= int(n[-2:]) < i * 22 + 20).location.x -= i * 22 * .028 * 9
imp("treasure_chest", (-16.0, 6.0, FL), pi / 2, 1.1); imp("wooden_axe", (FX + 7.9, FY - .5, FL + 2.2), .3, 1.2, .18); imp("fern_02", (-12.0, 9.5, FL), .3, .9); imp("wooden_lantern_01", (FX + 6.9, FY - 2.3, OZ0 + .35), -.4, .75)
random.seed(9)
for i in range(7): a = random.uniform(-.2, .2); log(f"Istif{i}", (FX - 9.4, FY - 2.7 + (i % 3) * .75, FL + 1.0 + (i // 3) * .65), (FX - 6.6 + a, FY - 2.6 + (i % 3) * .75 + a, FL + 1.1 + (i // 3) * .65), .36, M_log, "Dekor")
# kupa + kahve
M_mug = mat("Kupa", (.62, .52, .40), .30, bump=.15, bscale=10, Coat_Weight=.5); M_cof = mat("Kahve", (.035, .014, .006), .06)
mx, my = -3.5, 1.35
lathe("Kupa", [(0, 0), (.36, 0), (.40, .03), (.42, .10), (.43, .85), (.425, .90), (.405, .91), (.385, .88), (.38, .15), (0, .12)], M_mug, 64, "Masa", (mx, my, 0)); lathe("Kahve", [(0, .74), (.383, .74)], M_cof, 48, "Masa", (mx, my, 0))
tube("Kupa kulp", [(mx - .40 - .27 * sin(a), my, .47 + .27 * cos(a)) for a in [pi * k / 16 for k in range(17)]], .055, M_mug, 12, "Masa")

# ---------------------------------------------------------------- manyetik taban
PADH = .10; M_pad = mat("Taban", (.016, .018, .018), .32, .7, bump=.1, bscale=300); CY = (.32, .78, 1., 1)
bm = bmesh.new(); loft(bm, rect(2.7, .86), [(.03, .36, .0), (.005, .40, .015), (0, .40, .03), (0, .40, .075), (.02, .38, PADH), (.085, .33, PADH), (.090, .33, PADH - .012), (.118, .30, PADH - .012), (.123, .30, PADH), (.3, .12, PADH)], 16, cap0=True, cap1=True)
me = bpy.data.meshes.new("Taban"); bm.to_mesh(me); bm.free(); smooth(me, 30); me.materials.append(M_pad); obj("Manyetik taban", me, "Klavye")
bm = bmesh.new(); loft(bm, rect(2.7, .86), [(.091, .33, PADH - .008), (.117, .30, PADH - .008)], 16); me = bpy.data.meshes.new("Halka"); bm.to_mesh(me); bm.free()
M_ring = mat("Isik halkasi", (0, 0, 0), .5, emit=CY[:3], estr=0); me.materials.append(M_ring); obj("Isik halkasi", me, "Klavye")
bm = bmesh.new(); loft(bm, rect(2.7, .86), [(-.004, .40, .034), (-.004, .40, .05)], 16); me = bpy.data.meshes.new("Pirinc serit"); bm.to_mesh(me); bm.free(); me.shade_smooth(); me.materials.append(M_brass); obj("Taban serit", me, "Klavye")

# ---------------------------------------------------------------- klavye
WORD = "MANYETİK"; tmp = {}; 
for k in K.keys(): tmp.setdefault(k["lab"], k)
presses = [dict(x=tmp[c]["x"], y=tmp[c]["y"], f=round(180 + 4 + i * 7.5 - 3.75 + .01), lab=c) for i, c in enumerate(WORD)]
root, LY, caps, knob = K.build(presses, SNAP)
ss = lambda x: 0 if x <= 0 else 1 if x >= 1 else x * x * (3 - 2 * x)
expo = lambda x: 0 if x <= 0 else 1 - 2 ** (-9 * x) if x < 1 else 1
ALL = list(range(1, 481)); lerp = lambda a, b, t: a + (b - a) * t
def snapshock(f): d = f - SNAP; return 0 if d < 0 else math.exp(-d / 5.) * sin(d * 1.05)
REST = PADH + K.PIV + .014; 
def kz(f):
    if f < 100: return REST
    z = REST + .004 * sin(f * 2.4) * ss((f - 100) / 12) * (1 - ss((f - 118) / 6))
    up = 1 - math.exp(-max(0, f - 119) / 15.) * (cos(max(0, f - 119) / 9.) * .92 + .08); z += 1.02 * up
    z += .95 * ss((f - 228) / 26) * (f >= 180)
    return z + .035 * sin(2 * pi * f / 90) * ss((f - 140) / 30) - .10 * snapshock(f)
def krot(f):
    up = ss((f - 120) / 30); w = ss((f - 140) / 30)
    if f < 180: rx, rz, ry = .40 * up, -.16 * up, .055 * sin((f - 119) / 7.) * math.exp(-max(0, f - 119) / 16.) * (f > 119)
    elif f < 240: rx, rz, ry = .20, .10, 0
    elif f < 375: t_ = (f - 240) / 135; rx, rz, ry = lerp(.10, .16, t_), lerp(-.42, .30, ss(t_) * .6 + t_ * .4), 0
    else: t_ = (f - 375) / 105; rx, rz, ry = .42, lerp(.38, -.18, 1 - (1 - t_) ** 1.8), .0
    return (rx + .018 * sin(2 * pi * f / 110) * w + .05 * snapshock(f), ry + .014 * sin(2 * pi * f / 83 + 1) * w, rz)
bake_keys(root, "location", ALL, lambda f: (0, 0, kz(f))); bake_keys(root, "rotation_euler", ALL, krot)
def ex(f, d0=0., d1=0.):
    if f < 240: return 0
    if f >= SNAP - d1: return 0
    o = expo((f - 239 - d0) / 46) * (1 + .10 * ss((f - 270) / 74)); c = max(0, (f - (340 - d1)) / 20); return max(0, o * (1 - c ** 2.6))
ORD = {"alt": 0, "bobin": .5, "pcb": 1, "plaka": 1.5, "anahtar": 2, "cerceve": 2.5, "tus": 0}
for k, e in LY.items(): bake_keys(e, "location", ALL, lambda f, k=k: (0, 0, -K.PIV + K.LAY[k] * ex(f, 0, 5 - ORD[k])))
def basma(f, pf): q = f - pf; return .046 * (ss((q + 2.5) / 2.5) if q <= 0 else 1 - ss((q - 1) / 4.5))
for p in presses: bake_keys(bpy.data.objects["SAP_" + p["lab"]], "location", ALL, lambda f, pf=p["f"]: (0, 0, -basma(f, pf)))
random.seed(33); pr = {(p["lab"]): p["f"] for p in presses}
for k in caps + [dict(o=knob, x=7.5 * K.U, y=2 * K.U, lab="KNOB")]:
    o = k["o"]; b = o.location.copy(); dist = math.hypot(k["x"], k["y"]); ph = random.uniform(0, 6.28); amp = random.uniform(.0, .045); rv = [random.uniform(-.06, .06) for _ in range(3)]; pf = pr.get(k["lab"]) if k["lab"] != "KNOB" else None
    def loc(f, d=dist, ph=ph, amp=amp, b=b, pf=pf):
        e = ex(f, 6 - d * 3, 2.0 * (1 - d / 1.7)); z = b.z + e * (amp + .07 * (1 - d / 1.6) + .012 * sin(f / 13 + ph))
        if pf: z -= basma(f, pf)
        return (b.x * (1 + .06 * e), b.y * (1 + .10 * e), z)
    bake_keys(o, "location", ALL, loc)
    if k["lab"] == "KNOB": bake_keys(o, "rotation_euler", ALL, lambda f: (0, 0, f * .012))
    else: bake_keys(o, "rotation_euler", ALL, lambda f, d=dist, rv=rv, ph=ph: tuple(r * ex(f, 6 - d * 3, 2.0 * (1 - d / 1.7)) * (1 + .25 * sin(f / 17 + ph)) for r in rv))
def ringpow(f): return 9 * ss((f - 84) / 22) * (1 + .15 * sin(f * .42)) + 16 * math.exp(-max(0, f - 119) / 12.) * (f >= 119) + 26 * math.exp(-max(0, f - SNAP) / 12.) * (f >= SNAP) + .03
es = M_ring.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
for f in range(1, 481, 2): es.default_value = ringpow(f); es.keyframe_insert("default_value", frame=f)

# manyetik alan cizgileri (yukselis ve kenetlenmede belirir)
def field_mat():
    m = bpy.data.materials.new("Alan"); m.use_nodes = True; m.surface_render_method = "BLENDED"; nt = m.node_tree; nt.nodes.clear(); t = NT(nt); out = t.n("ShaderNodeOutputMaterial"); em = t.n("ShaderNodeEmission"); em.inputs[0].default_value = CY
    tr = t.n("ShaderNodeBsdfTransparent"); add = t.n("ShaderNodeAddShader"); uv = t.n("ShaderNodeUVMap", uv_map="UVMap"); s = t.n("ShaderNodeSeparateXYZ"); t.l(uv.outputs[0], s.inputs[0])
    F = t.n("ShaderNodeValue"); F.name = "faz"; P = t.n("ShaderNodeValue"); P.name = "guc"
    w = t.m("SINE", t.m("SUBTRACT", t.m("MULTIPLY", s.outputs[1], 14.), F.outputs[0])); w = t.m("MULTIPLY_ADD", t.m("POWER", t.m("MULTIPLY_ADD", w, .5, .5), 2.5), .86, .14)
    ed = t.m("MULTIPLY", t.smoothstep(s.outputs[1], 0, .12), t.smoothstep(s.outputs[1], 1, .88)); t.l(t.m("MULTIPLY", t.m("MULTIPLY", w, ed), P.outputs[0]), em.inputs[1])
    t.l(em.outputs[0], add.inputs[0]); t.l(tr.outputs[0], add.inputs[1]); t.l(add.outputs[0], out.inputs[0])
    for f in range(1, 481, 2):
        F.outputs[0].default_value = f * .33; F.outputs[0].keyframe_insert("default_value", frame=f)
        P.outputs[0].default_value = 5.5 * ss((f - 119) / 14) * (1 - ss((f - 172) / 10)); P.outputs[0].keyframe_insert("default_value", frame=f)
    return m
M_field = field_mat(); fld = empty("ALAN", "Klavye", (0, 0, PADH))
for i in range(9):
    x = (i - 4) * .27
    for yy in (-.22, .22):
        L = 1.0; pts = [(x * (1 + .28 * sin(pi * q)), yy * (1 + .8 * sin(pi * q)), q * L) for q in [j / 24 for j in range(25)]]
        o = tube(f"Alan{i}", pts, .0036, M_field, 6, "Klavye", closed_ends=False, tile=1., parent=fld); o.visible_shadow = False
bake_keys(fld, "scale", ALL, lambda f: (1, 1, max(.001, kz(f) - K.PIV - PADH)))

# ---------------------------------------------------------------- toz zerreleri + kivilcim
def motes(name, n, area, size, color, k, speed, seed, burst=False):
    rnd = random.Random(seed); m = mat(name, (0, 0, 0), 1, emit=color, estr=k); me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1); bm.to_mesh(me); bm.free(); me.materials.append(m); fr = list(range(1, 482, 4))
    for i in range(n):
        p = [rnd.uniform(*a) for a in area]; s = size * rnd.uniform(.5, 1.5); o = obj(f"{name}{i}", me, "Zerreler"); o.scale = (s, s, s); o.visible_shadow = False; ph = [rnd.uniform(0, 6.28) for _ in range(3)]; H = area[2][1] - area[2][0]; sp = speed * rnd.uniform(.6, 1.5)
        def fn(f, p=p, ph=ph, sp=sp, o=o, s=s):
            z = area[2][0] + (p[2] - area[2][0] + sp * f) % H; return (p[0] + .28 * sin(f * .021 + ph[0]) + .1 * sin(f * .06 + ph[2]), p[1] + .28 * sin(f * .017 + ph[1]), z)
        bake_keys(o, "location", fr if speed < .02 else ALL, fn)
        if speed >= .02: bake_keys(o, "scale", ALL, lambda f, fn=fn, s=s: (s * max(.001, 1 - (fn(f)[2] - area[2][0]) / H),) * 3)
        else:    # tur atlama anini gizle
            bake_keys(o, "scale", ALL, lambda f, fn=fn, s=s: (s * max(.001, min(1, 6 * min((fn(f)[2] - area[2][0]) / H, 1 - (fn(f)[2] - area[2][0]) / H))),) * 3)
motes("Toz", 110, ((-6, 6), (-4, 9), (.1, 6)), .009, (1, .62, .30), 3.5, .004, 1); motes("Kivilcim", 34, ((FX - 2, FX + 2), (fy - .8, fy + .8), (fz + .8, fz + 7)), .035, (1, .30, .05), 45, .07, 2)

# ---------------------------------------------------------------- isiklar
import json; flick = [1.] * 481
fj = os.path.join(B, "fire_lum.json")
if os.path.exists(fj): q = json.load(open(fj)); av = sum(q) / len(q); flick = [1] + [1 + .75 * (v / av - 1) for v in q]
else: flick = [1 + .22 * noise.noise(Vector((f * .11, 0, 0))) + .14 * noise.noise(Vector((f * .37, 5, 0))) for f in range(481)]
def light(name, typ, loc, target, e, color, **kw):
    l = bpy.data.lights.new(name, typ); l.energy = e; l.color = color
    for k, v in kw.items(): setattr(l, k, v)
    o = obj(name, l, "Isiklar", loc)
    if target: o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o
FIRE = (1, .40, .115); fire_l = []
fire_l.append((light("Ates ana", "AREA", (FX, FY + .6, OZ0 + 3.4), (FX - .6, 0, -.5), 9000, FIRE, size=6.5, size_y=4.5, shape="RECTANGLE"), 9000))
fire_l.append((light("Ates ic", "POINT", (FX, fy - .2, fz + 2.4), None, 2600, FIRE, shadow_soft_size=1.0), 2600))
fire_l.append((light("Ates halka", "AREA", (FX, 14, 1.2), (0, 0, 1.0), 1500, (1, .47, .17), size=5), 1500))
for o, e in fire_l: bake_keys(o.data, "energy", ALL, lambda f, e=e: e * flick[f])
light("Ay arka", "AREA", (WIN[0], YB + 2.5, WIN[1] + 1), (0, 2, -2), 2600, (.36, .56, 1), size=7); light("Ay sag", "AREA", (XW + 2.5, WIN2[0], WIN2[1] + 1), (0, -1, 0), 4200, (.38, .58, 1), size=7)
light("Anahtar isik", "AREA", (-6.5, -7.5, 9), (0, 0, 1), 900, (1, .74, .50), size=5); light("Dolgu", "AREA", (3.5, -11, 5), (0, 0, 1), 300, (.72, .84, 1), size=8)
light("Oda sicak sol", "AREA", (-9, 6, EAVE - 2.6), (-9, 12, FL), 1500, (1, .56, .24), size=9); light("Oda sicak sag", "AREA", (10, 8, EAVE - 2.6), (9, 15, FL), 1500, (1, .56, .24), size=9)
light("Raf isigi", "AREA", (FX, FY - 5, EAVE - 2), (FX, YB, 5), 900, (1, .60, .30), size=10)
light("Fener", "POINT", (4.9, 2.9, .95), None, 26, (1, .52, .18), shadow_soft_size=.12); M_wick = mat("Fitil", (0, 0, 0), 1, emit=(1, .48, .12), estr=60); lathe("Fener alev", [(0, 0), (.055, .06), (.05, .13), (.022, .24), (0, .30)], M_wick, 16, "Dekor", (4.9, 2.9, .80)).visible_shadow = False
light("Ahsap fener", "POINT", (FX + 6.9, FY - 2.3, OZ0 + 1.6), None, 60, (1, .5, .17), shadow_soft_size=.3)
mg = light("Miknatis isigi", "AREA", (0, 0, PADH + .02), (0, 0, 3), 0, CY[:3], size=2.3, size_y=.55, shape="RECTANGLE"); bake_keys(mg.data, "energy", ALL, lambda f: 1.1 * ringpow(f))
key = bpy.data.objects["Anahtar isik"].data; bake_keys(key, "energy", ALL, lambda f: 330 if 180 <= f < 240 else 900)
of = light("On dolgu", "AREA", (.6, -8.5, 1.3), (0, 0, 1.4), 170, (1, .80, .62), size=7, size_y=1.6, shape="RECTANGLE"); of.data.use_shadow = False; bake_keys(of.data, "energy", ALL, lambda f: 0 if f < 120 else 60 if 180 <= f < 240 else 170)
w = bpy.data.worlds.new("Gece"); S.world = w; w.use_nodes = True; t = NT(w.node_tree); bg = w.node_tree.nodes["Background"]; env = t.n("ShaderNodeTexEnvironment", image=img(os.path.join(A, "hdri", "pond_bridge_night.hdr"))); mp = t.n("ShaderNodeMapping"); tc = t.n("ShaderNodeTexCoord")
t.l(tc.outputs["Generated"], mp.inputs[0]); mp.inputs["Rotation"].default_value = (0, 0, 2.2); t.l(mp.outputs[0], env.inputs[0]); lp = t.n("ShaderNodeLightPath")
c = t.mix(lp.outputs["Is Camera Ray"], (.026, .021, .020, 1), t.mix(1., env.outputs[0], (.55, .85, 1.7, 1), "MULTIPLY")); t.l(c, bg.inputs[0])

# ---------------------------------------------------------------- kameralar
def cam(name, lens, fst, pos, tgt, foc, f0, f1):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_start = .05; cd.clip_end = 400; cd.dof.use_dof = True; cd.dof.aperture_fstop = fst; cd.dof.aperture_blades = 0; o = obj(name, cd, "Kameralar"); fr = list(range(max(1, f0 - 2), min(480, f1 + 2) + 1)); n = f1 - f0; prev = [None]
    def rot(f):
        u = (f - f0) / n; q = (Vector(tgt(u, f)) - Vector(pos(u, f))).to_track_quat("-Z", "Y").to_euler("XYZ", prev[0]) if prev[0] else (Vector(tgt(u, f)) - Vector(pos(u, f))).to_track_quat("-Z", "Y").to_euler()
        prev[0] = q; return tuple(q)
    hand = lambda f, a: Vector((noise.noise((f * .012, 1, 0)), noise.noise((f * .012, 7, 0)), noise.noise((f * .012, 13, 0)))) * a
    p2 = pos; pos = lambda u, f: Vector(p2(u, f)) + hand(f, .05 if name == "K1" else .02)
    bake_keys(o, "location", fr, lambda f: tuple(pos((f - f0) / n, f))); bake_keys(o, "rotation_euler", fr, rot)
    def fd(f): u = (f - f0) / n; d = (Vector(tgt(u, f)) - Vector(pos(u, f))).normalized(); return (Vector(foc(u, f)) - Vector(pos(u, f))).dot(d)
    bake_keys(cd, "dof.focus_distance", fr, fd); mk = S.timeline_markers.new(name, frame=f0); mk.camera = o; return o
mixv = lambda a, b, t: tuple(lerp(x, y, t) for x, y in zip(a, b)); eo = lambda u: 1 - (1 - max(0, min(1, u))) ** 2
c1 = cam("K1", 27, .45, lambda u, f: mixv((-7.8, -17.5, 5.6), (-2.3, -8.2, 2.5), ss(u) * .55 + u * .45), lambda u, f: mixv((1.5, 8, 1.6), (.35, 2, .55), u), lambda u, f: (0, 0, .4), 1, 120)
c2 = cam("K2", 40, .30, lambda u, f: mixv((-1.35, -4.5, .95), (-.75, -5.0, 1.65), eo(u)), lambda u, f: (0, 0, lerp(.42, kz(f) - .12, .8)), lambda u, f: (-.1, -.45, kz(f)), 120, 180)
def macro_t(u): return (lerp(-.60, .42, ss((u - .12) / .78)), -.05, 0)
c3 = cam("K3", 43, .72, lambda u, f: (lerp(-1.15, .30, ss((u - .08) / .84)), -1.80, kz(f) + .95), lambda u, f: (macro_t(u)[0], .04, kz(f) + .12), lambda u, f: (macro_t(u)[0], .0, kz(f) + .14), 180, 240)
c4 = cam("K4", 44, .42, lambda u, f: (lerp(-1.5, 1.3, ss(u)), lerp(-5.6, -5.0, u), kz(f) + lerp(1.55, 1.2, u)), lambda u, f: (0, 0, kz(f) + .10 * min(1, ex(f) + .0)), lambda u, f: (0, -.3, kz(f) + .1), 240, 375)
c5 = cam("K5", 45, .36, lambda u, f: mixv((1.10, -5.15, 3.1), (-.35, -5.9, 2.85), eo(u)), lambda u, f: (lerp(.1, 0, u), 0, kz(f) + .02), lambda u, f: (0, -.25, kz(f) + .08), 375, 480)
S.camera = c1
for n in ('Dolgu', 'Oda sicak sol', 'Oda sicak sag', 'Raf isigi', 'Ates halka', 'Ahsap fener'): bpy.data.objects[n].data.use_shadow = False

# ---------------------------------------------------------------- render + kompozisyon
r = S.render; r.engine = "BLENDER_EEVEE"; r.resolution_x, r.resolution_y = 2560, 1440; e = S.eevee
e.taa_render_samples = 20; e.use_raytracing = True; e.ray_tracing_method = "SCREEN"; e.ray_tracing_options.resolution_scale = "2" if isinstance(e.ray_tracing_options.resolution_scale, str) else 2
e.use_fast_gi = True; e.fast_gi_method = "GLOBAL_ILLUMINATION"; e.fast_gi_distance = 0; e.shadow_ray_count = 2; e.shadow_step_count = 6; e.use_shadow_jitter_viewport = True; e.use_bokeh_jittered = False; e.bokeh_max_size = 120
e.shadow_pool_size = "1024"; e.use_overscan = True; e.overscan_size = 4; e.clamp_surface_indirect = 8
r.use_motion_blur = True; r.motion_blur_shutter = .5; e.motion_blur_steps = 1; r.film_transparent = False
S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"; S.view_settings.exposure = 0.
g = bpy.data.node_groups.new("Komp", "CompositorNodeTree"); g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor"); t = NT(g)
rl = t.n("CompositorNodeRLayers"); go = t.n("NodeGroupOutput"); gl = t.n("CompositorNodeGlare"); gl.inputs["Type"].default_value = "Bloom"; gl.inputs["Quality"].default_value = "High"
gl.inputs["Threshold"].default_value = 1.6; gl.inputs["Strength"].default_value = .22; gl.inputs["Size"].default_value = .55; gl.inputs["Clamp"].default_value = True; gl.inputs["Maximum"].default_value = 30
dn = t.n("CompositorNodeDenoise"); t.l(rl.outputs["Image"], dn.inputs["Image"]); t.l(dn.outputs[0], gl.inputs["Image"]); r.compositor_device = "GPU"   # OIDN: CUDA; t.l(gl.outputs["Image"], go.inputs[0]); S.compositing_node_group = g; r.use_compositing = True
r.image_settings.file_format = "PNG"; r.image_settings.color_depth = "8"; r.image_settings.compression = 15
bpy.context.preferences.system.gpu_backend = "VULKAN"
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(B, "sahne.blend"), compress=False)
bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile(compress=True)
print("KAYDEDILDI", round(os.path.getsize(os.path.join(B, "sahne.blend")) / 1e6), "MB", "ucgen", sum(len(o.data.polygons) for o in S.objects if o.type == "MESH"))
