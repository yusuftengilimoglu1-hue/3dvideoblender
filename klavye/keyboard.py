"""65% Turkce Q manyetik klavye. Birim: desimetre. Klavye merkezi (0,0), alt yuzey z=0."""
from util import *
U = .1905; PIV = .14
ROWS = [
    [("Esc", 1, "o")] + [(c, 1, "a") for c in "1234567890*-"] + [("←", 2, "g")],
    [("Tab", 1.5, "g")] + [(c, 1, "a") for c in "QWERTYUIOPĞÜ"] + [("ENTER", 1.5, "o"), ("PgUp", 1, "g")],
    [("Caps", 1.75, "g")] + [(c, 1, "a") for c in "ASDFGHJKLŞİ,"] + [(None, 1.25, ""), ("PgDn", 1, "g")],
    [("Shift", 1.25, "g")] + [(c, 1, "a") for c in "<ZXCVBNMÖÇ."] + [("Shift", 1.75, "g"), ("↑", 1, "g"), ("End", 1, "g")],
    [("Ctrl", 1.25, "g"), ("Win", 1.25, "g"), ("Alt", 1.25, "g"), ("", 6.25, "a"), ("AltGr", 1, "g"), ("Fn", 1, "g"), ("Ctrl", 1, "g"), ("←", 1, "g"), ("↓", 1, "g"), ("→", 1, "g")],
]
HGT = [.100, .093, .087, .087, .087]; SLOPE = [.13, .08, .0, -.06, -.08]
LAY = {"tus": .66, "cerceve": .42, "anahtar": .26, "plaka": .15, "pcb": -.02, "bobin": -.20, "alt": -.40}

def keys():
    out = []
    for r, row in enumerate(ROWS):
        x = 0
        for lab, w, k in row:
            if lab is not None: out.append(dict(lab=lab, w=w, k=k, r=r, x=(x + w / 2 - 8) * U, y=(2 - r) * U))
            x += w
    return out

def led_group(presses, snap):
    """Tus altindaki isik: taban parlaklik + basislardan yayilan halkalar. Cikti: siddet."""
    g = bpy.data.node_groups.new("LED", "ShaderNodeTree"); g.interface.new_socket("Siddet", in_out="OUTPUT", socket_type="NodeSocketFloat"); t = NT(g)
    out = t.n("NodeGroupOutput"); tc = t.n("ShaderNodeTexCoord"); tc.object = bpy.data.objects["KLAVYE"]
    sep = t.n("ShaderNodeSeparateXYZ"); t.l(tc.outputs["Object"], sep.inputs[0]); X, Y = sep.outputs[0], sep.outputs[1]
    fr = t.n("ShaderNodeValue", label="kare"); F = fr.outputs[0]
    F.default_value = 1; F.keyframe_insert("default_value", frame=1); F.default_value = 480; F.keyframe_insert("default_value", frame=480)
    for lay in g.animation_data.action.layers:
        for st in lay.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    for k in fc.keyframe_points: k.interpolation = "LINEAR"
    # acilis suzulmesi: soldan saga f126-160
    sweep = t.smoothstep(t.m("SUBTRACT", t.m("MULTIPLY_ADD", F, .11, -126 * .11 - 1.9), X), 0, .5)
    total = t.m("MULTIPLY", sweep, .42)
    for x, y, f0, sp, amp, wid, tau in [(p["x"], p["y"], p["f"], .075, 2.6, .09, 11) for p in presses] + [(0, 0, snap, .13, 4.5, .22, 16)]:
        d = t.m("SQRT", t.m("ADD", t.m("POWER", t.m("ABSOLUTE", t.m("SUBTRACT", X, x)), 2.), t.m("POWER", t.m("ABSOLUTE", t.m("SUBTRACT", Y, y)), 2.)))
        dt = t.m("SUBTRACT", F, f0); e = t.m("DIVIDE", t.m("SUBTRACT", d, t.m("MULTIPLY", dt, sp)), wid)
        w = t.m("EXPONENT", t.m("MULTIPLY", t.m("MULTIPLY", e, e), -1.)); dec = t.m("EXPONENT", t.m("DIVIDE", dt, -tau))
        total = t.m("ADD", total, t.m("MULTIPLY", t.m("MULTIPLY", w, t.m("MULTIPLY", dec, t.m("GREATER_THAN", dt, 0.))), amp))
    t.l(total, out.inputs[0]); return g

AMB = (1., .42, .10, 1)

def add_led(m, k, mask=None):
    t = NT(m.node_tree); p = m.node_tree.nodes["Principled BSDF"]; g = t.n("ShaderNodeGroup"); g.node_tree = bpy.data.node_groups["LED"]
    v = t.m("MULTIPLY", g.outputs[0], k)
    if mask == "alt":   # yalnizca tusun alt etekleri parlasin
        tc = t.n("ShaderNodeTexCoord"); s = t.n("ShaderNodeSeparateXYZ"); t.l(tc.outputs["Object"], s.inputs[0])
        v = t.m("MULTIPLY", v, t.m("POWER", t.smoothstep(s.outputs[2], .072, -.005), 2.))
    p.inputs["Emission Color"].default_value = AMB; t.l(v, p.inputs["Emission Strength"])

def dish(q, d=.0075): q = max(0, min(1, q)); return -d * (1 - (1 - q) ** 2)

def keycap(K, mats, font):
    w = K["w"] * U; r = K["r"]; h = HGT[r]; sl = SLOPE[r]; ent = K["lab"] == "ENTER"
    if ent:   # ISO Enter: ust 1.5u, alt 1.25u
        poly = [(-.5 * U, -1.5 * U), (.75 * U, -1.5 * U), (.75 * U, .5 * U), (-.75 * U, .5 * U), (-.75 * U, -.5 * U), (-.5 * U, -.5 * U)]
    else: poly = rect(w, U)
    d = 1 if K["lab"] else -.55   # bosluk cubugu bombeli
    zf = lambda x, y, z: z + sl * (y + (U / 2 if ent else 0)) * max(0, z / h) ** 2
    prof = [(.040, .02, .060), (.017, .012, .0), (.0065, .012, 0), (.0052, .013, .002), (.0060, .014, .012), (.0105, .017, .035), (.0185, .021, h * .72), (.0232, .024, h * .90), (.0262, .025, h * .96), (.0305, .025, h * .99), (.036, .024, h)]
    for ins in (.041, .047, .054, .062, .071, .080): prof.append((ins, max(.004, .024 - (ins - .036) * .4), h + d * dish((ins - .036) / .048)))
    bm = bmesh.new(); loft(bm, poly, prof, 6, cap0=True, cap1=True, zf=zf)
    # govde ucu (artı sap yuvasi)
    v0 = bmesh.ops.create_cone(bm, segments=20, radius1=.028, radius2=.028, depth=.055, cap_ends=True)["verts"]; bmesh.ops.translate(bm, verts=v0, vec=(0, 0, .035))
    me = bpy.data.meshes.new("tus_" + (K["lab"] or "bosluk"))
    bm.to_mesh(me); bm.free(); smooth(me, 50); me.materials.append(mats[K["k"]]); me.materials.append(mats["yazi_" + K["k"]])
    if K["lab"]:
        lab = "Enter" if ent else K["lab"]; cu = bpy.data.curves.new("t", "FONT"); cu.body = lab; cu.font = font
        cu.size = .098 if len(lab) == 1 else .046; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.resolution_u = 5
        ot = bpy.data.objects.new("t", cu); bpy.context.scene.collection.objects.link(ot); dg = bpy.context.evaluated_depsgraph_get()
        tm = bpy.data.meshes.new_from_object(ot.evaluated_get(dg)); bpy.data.objects.remove(ot)
        xs = [v.co.x for v in tm.vertices]; ys = [v.co.y for v in tm.vertices]; cx = (min(xs) + max(xs)) / 2
        cy = (min(ys) + max(ys)) / 2 if len(lab) == 1 and lab in "←→↑↓*-<" else cu.size * .0
        b2 = bmesh.new(); b2.from_mesh(tm); bmesh.ops.triangulate(b2, faces=b2.faces)
        bmesh.ops.subdivide_edges(b2, edges=[e for e in b2.edges if e.calc_length() > .02], cuts=2)
        for v in b2.verts:
            v.co.x -= cx; v.co.y -= cy; e = min(w / 2 - abs(v.co.x), U / 2 - abs(v.co.y))
            v.co.z = zf(v.co.x, v.co.y, h) + dish((e - .036) / .048) + .0011
        for f in b2.faces: f.material_index = 1; f.smooth = True
        bmesh.ops.recalc_face_normals(b2, faces=b2.faces)
        for f in b2.faces:
            if f.normal.z < 0: f.normal_flip()
        b2.from_mesh(me); b2.to_mesh(me); b2.free()
    return me

def pcb_texture():
    p = os.path.join(B, "pcb.png")
    if os.path.exists(p): return p
    from PIL import Image, ImageDraw
    rnd = random.Random(3); im = Image.new("RGB", (2048, 660), (8, 26, 20)); d = ImageDraw.Draw(im)
    for _ in range(420):
        x, y = rnd.randrange(0, 2048, 16), rnd.randrange(0, 660, 12); p = [(x, y)]
        for _ in range(4):
            k = rnd.choice([(1, 0), (1, 1), (1, -1), (0, 1)]); n = rnd.randrange(2, 12) * 12; x += k[0] * n; y += k[1] * n; p.append((x, y))
        d.line(p, fill=(16, 52, 38), width=3)
        for q in (p[0], p[-1]): d.ellipse((q[0] - 5, q[1] - 5, q[0] + 5, q[1] + 5), fill=(190, 130, 55)); d.ellipse((q[0] - 2, q[1] - 2, q[0] + 2, q[1] + 2), fill=(5, 8, 7))
    im.save(os.path.join(B, "pcb.png")); return os.path.join(B, "pcb.png")

def build(presses, snap):
    os.makedirs(B, exist_ok=True)
    root = empty("KLAVYE", "Klavye"); led_group(presses, snap)
    font = bpy.data.fonts.load(os.path.join(HERE, "fonts", "Inter-SemiBold.otf"))
    M = {"a": mat("Tus krem", (.70, .61, .47), .52, bump=.10, bscale=260), "g": mat("Tus yesil", (.030, .075, .052), .50, bump=.10, bscale=260), "o": mat("Tus turuncu", (.72, .17, .030), .48, bump=.10, bscale=260),
         "yazi_a": mat("Yazi koyu", (.022, .045, .035), .55), "yazi_g": mat("Yazi krem", (.72, .62, .47), .5), "yazi_o": mat("Yazi krem2", (.85, .74, .58), .5)}
    for k in "ago": add_led(M[k], 1.15, "alt")
    add_led(M["yazi_g"], .55); add_led(M["yazi_o"], .5); add_led(M["yazi_a"], .05)
    alu = mat("Eloksal yesil", (.020, .050, .036), .34, .85, bump=.12, bscale=420); brass = mat("Pirinc", (.83, .53, .22), .24, 1., bump=.06, bscale=300)
    brassb = mat("Pirinc plaka", (.78, .47, .19), .33, 1.); add_led(brassb, .16)
    blk = mat("Siyah plastik", (.012, .012, .013), .42); stem = mat("Sap", (.85, .22, .03), .35); steel = mat("Celik", (.62, .62, .64), .22, 1.); foam = mat("Kopuk", (.035, .035, .038), .95)
    clear = mat("Anahtar govde", (.30, .28, .25), .22, Coat_Weight=.6); add_led(clear, .16); copper = mat("Bakir", (.86, .36, .18), .22, 1.)
    W, D = 16 * U, 5 * U; case = rect(W + .15, D + .15); R0 = .055; off = Vector((0, 0, -PIV))
    L = {k: empty("K_" + k, "Klavye", off, root) for k in LAY}
    def part(name, lay, build_fn, mats, ang=35, z=0):
        bm = bmesh.new(); build_fn(bm); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); smooth(me, ang)
        for m in mats: me.materials.append(m)
        return obj(name, me, "Klavye", (0, 0, z), parent=L[lay])
    r = lambda ins: max(.008, R0 - ins)
    ring = lambda P: [(i, r(i), z) for i, z in P]
    part("Cerceve", "cerceve", lambda bm: loft(bm, case, ring([(.002, .098), (0, .100), (0, .204), (.003, .212), (.010, .217), (.058, .217), (.0635, .2145), (.066, .208), (.066, .098)]), 10, close=True), [alu])
    part("Serit", "alt", lambda bm: loft(bm, case, ring([(.006, .084), (.004, .086), (.004, .096), (.006, .098), (.05, .098), (.05, .084)]), 10, close=True), [brass])
    part("Alt kasa", "alt", lambda bm: loft(bm, case, ring([(.05, .0), (.035, 0), (.012, .010), (.002, .030), (0, .040), (0, .080), (.003, .084), (.060, .084), (.064, .080), (.064, .022)]), 10, cap0=True, cap1=True), [alu])
    def feet(bm):
        for x in (-1.25, 1.25):
            for y in (-.36, .36): loft(bm, rect(.34, .07, x, y), [(0, .03, .002), (0, .03, -.010), (.006, .025, -.014)], 6, cap1=True)
    part("Ayaklar", "alt", feet, [foam])
    part("Agirlik", "alt", lambda bm: loft(bm, rect(1.5, .36), [(0, .06, .002), (0, .06, -.004), (.006, .055, -.007)], 8, cap1=True), [brass])
    ks = keys(); sw = [(k["x"] + (0 if k["lab"] != "ENTER" else .0), k["y"], k) for k in ks]
    # plaka: kare delikli
    def plate(bm):
        h = .073; z0, z1 = .118, .130; X = W / 2 + .004
        def b(x0, x1, y0, y1):
            if x1 - x0 < 1e-4 or y1 - y0 < 1e-4: return
            v = [bm.verts.new((x, y, z)) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
            for q in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): bm.faces.new([v[i] for i in q])
        for rr in range(5):
            yc = (2 - rr) * U; b(-X, X, yc + h, yc + U / 2); b(-X, X, yc - U / 2, yc - h); xs = sorted(x for x, y, k in sw if k["r"] == rr); last = -X
            for x in xs: b(last, x - h, yc - h, yc + h); last = x + h
            b(last, X, yc - h, yc + h)
    part("Plaka", "plaka", plate, [brassb])
    basilan = {p["lab"] for p in presses}   # basilan tuslarin sapi ayri nesne: tusla birlikte iner, kapagi delmez
    def sap(bm, x, y, mi=1):
        for s in ((.052, .016), (.016, .052)): loft(bm, rect(*s, x, y), [(0, .003, .176), (0, .003, .222), (.002, .002, .224)], 2, cap1=True, mi=mi)
        loft(bm, rect(.062, .062, x, y), [(0, .030, .176), (0, .030, .196), (.002, .028, .198)], 4, cap1=True, mi=mi)
    def switches(bm):
        for x, y, k in sw:
            a = len(bm.faces); c = lambda s: rect(s, s, x, y)
            loft(bm, c(.138), [(.006, .008, .062), (0, .010, .068), (0, .010, .130)], 3, cap0=True, mi=0)
            loft(bm, c(.152), [(0, .012, .130), (0, .012, .138), (.004, .012, .141), (.020, .014, .176), (.024, .012, .180)], 3, cap1=True, mi=0)
            if k["lab"] not in basilan: sap(bm, x, y)
            loft(bm, c(.040), [(.001, .019, .046), (0, .020, .048), (0, .020, .064)], 4, cap0=True, mi=2)
    part("Anahtarlar", "anahtar", switches, [clear, stem, steel], 40)
    for x, y, k in sw:
        if k["lab"] in basilan: part("SAP_" + k["lab"], "anahtar", lambda bm: sap(bm, x, y, 0), [stem], 40)
    # PCB
    pm = mat("PCB", rough=.38, Coat_Weight=.3); t = NT(pm.node_tree); ti = t.n("ShaderNodeTexImage", image=img(pcb_texture())); tc = t.n("ShaderNodeTexCoord")
    t.l(tc.outputs["Generated"], ti.inputs[0]); t.l(ti.outputs[0], pm.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    part("PCB", "pcb", lambda bm: loft(bm, rect(W - .01, D - .01), [(0, .03, .040), (0, .03, .052)], 6, cap0=True, cap1=True), [pm])
    def chips(bm):
        rnd = random.Random(8); loft(bm, rect(.13, .13, .32, .0), [(0, .004, .051), (0, .004, .064), (.003, .004, .066)], 2, cap1=True); 
        for _ in range(150):
            x, y = rnd.uniform(-1.48, 1.48), rnd.uniform(-.44, .44); s = rnd.choice([(.022, .012), (.012, .022), (.05, .036), (.03, .03)])
            loft(bm, rect(*s, x, y), [(0, .001, .051), (0, .001, .057 + rnd.random() * .005)], 1, cap1=True, mi=rnd.choice([0, 0, 1]))
        loft(bm, rect(.09, .075, -1.1, .46), [(0, .006, .051), (0, .006, .080), (.003, .004, .083)], 2, cap1=True, mi=1)
        for x, y, k in sw: loft(bm, rect(.026, .018, x, y - .045), [(0, .002, .051), (0, .002, .058)], 1, cap1=True, mi=2)
    ledm = mat("LED", (.9, .85, .7), .4); add_led(ledm, 5)
    part("Bilesenler", "pcb", chips, [blk, steel, ledm])
    # bobin katmani: manyetik kaldirma
    part("Bobin tasiyici", "bobin", lambda bm: loft(bm, rect(W - .02, D - .02), [(0, .04, .024), (0, .04, .030), (.004, .04, .032)], 6, cap0=True, cap1=True), [blk])
    for i in range(5):
        x = (i - 2) * .6
        for j in range(9):
            rr = .085 + j * .016
            bpy.ops.mesh.primitive_torus_add(major_radius=rr, minor_radius=.0072, major_segments=64, minor_segments=8, location=(x, 0, .040)); o = bpy.context.object
            for c in list(o.users_collection): c.objects.unlink(o)
            col("Klavye").objects.link(o); o.parent = L["bobin"]; o.name = f"Bobin_{i}_{j}"; o.data.materials.append(copper); o.data.shade_smooth()
        lathe(f"Miknatis_{i}", [(0, .030), (.060, .030), (.060, .046), (.056, .050), (0, .050)], steel, 40, "Klavye", (x, 0, 0), L["bobin"])
    # tuslar
    caps = []
    for k in ks:
        o = obj("TUS_" + (k["lab"] or "Bosluk") + f"_{k['r']}", keycap(k, M, font), "Klavye", (k["x"], k["y"], .182), parent=L["tus"]); k["o"] = o; caps.append(k)
    kn = lathe("Dugme", [(0, .0), (.066, 0), (.066, .004), (.074, .010), (.074, .098), (.070, .104), (.060, .106), (.057, .103), (0, .103)], brass, 144, "Klavye", (7.5 * U, 2 * U, .186), L["tus"], 30,
               mod=lambda i, r, z: (-.0028 if (i // 2) % 2 else 0) if r > .073 else 0)
    return root, L, caps, kn
