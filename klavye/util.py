import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix, Euler, noise
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, "assets"); B = os.path.join(HERE, "build")
COL = {}

def col(name):
    if name not in COL:
        c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c); COL[name] = c
    return COL[name]

def obj(name, data, c="Sahne", loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, data); col(c).objects.link(o); o.location = loc; o.rotation_euler = rot
    if parent: o.parent = parent
    return o

def empty(name, c="Sahne", loc=(0, 0, 0), parent=None):
    o = obj(name, None, c, loc, parent=parent); o.empty_display_size = .2; return o

def smooth(me, angle=35):
    me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(angle)); return me

def img(path, data=False):
    im = bpy.data.images.load(path, check_existing=True)
    if data: im.colorspace_settings.name = "Non-Color"
    return im

def uvlayer(bm): return bm.loops.layers.uv.get("UVMap") or bm.loops.layers.uv.new("UVMap")

class NT:
    """Kisa yazim icin dugum yardimcisi."""
    def __init__(s, tree): s.t = tree
    def n(s, typ, **kw):
        nd = s.t.nodes.new(typ)
        for k, v in kw.items(): setattr(nd, k, v)
        return nd
    def l(s, a, b): s.t.links.new(a, b)
    def put(s, sock, v):
        if hasattr(v, "is_output") or hasattr(v, "links"): s.l(v, sock)
        else: sock.default_value = v
    def m(s, op, a, b=None, c=None, clamp=False):
        nd = s.n("ShaderNodeMath", operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b, c)):
            if v is not None: s.put(nd.inputs[i], v)
        return nd.outputs[0]
    def mix(s, fac, a, b, blend="MIX"):
        nd = s.n("ShaderNodeMix", data_type="RGBA", blend_type=blend)
        s.put(nd.inputs[0], fac); s.put(nd.inputs[6], a); s.put(nd.inputs[7], b); return nd.outputs[2]
    def smoothstep(s, v, lo, hi, a=0., b=1.):
        nd = s.n("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
        for i, x in enumerate((v, lo, hi, a, b)): s.put(nd.inputs[i], x)
        return nd.outputs[0]

def rgb(r, g, b): return (r, g, b, 1)

def mat(name, base=(.8, .8, .8), rough=.5, metal=0., emit=None, estr=0., bump=0., bscale=200., **inp):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = NT(m.node_tree); p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = rgb(*base); p.inputs["Roughness"].default_value = rough; p.inputs["Metallic"].default_value = metal
    if emit: p.inputs["Emission Color"].default_value = rgb(*emit); p.inputs["Emission Strength"].default_value = estr
    for k, v in inp.items(): p.inputs[k.replace("_", " ")].default_value = v
    if bump:
        tc = t.n("ShaderNodeTexCoord"); nz = t.n("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = bscale; nz.inputs["Detail"].default_value = 3
        bp = t.n("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .002
        t.l(tc.outputs["Object"], nz.inputs["Vector"]); t.l(nz.outputs[0], bp.inputs["Height"]); t.l(bp.outputs[0], p.inputs["Normal"])
    return m

def texmat(name, tex, tile, grain="U", tint=(1, 1, 1), sat=1., val=1., rough=(0., 1.), nstr=1., coat=0., var=.0):
    """Poly Haven dokusu. tile: bir doku karesinin desimetre boyu."""
    m = bpy.data.materials.new(name); m.use_nodes = True; t = NT(m.node_tree); p = m.node_tree.nodes["Principled BSDF"]
    d = os.path.join(A, "tex", tex); uv = t.n("ShaderNodeUVMap", uv_map="UVMap")
    def im(f, data):
        nd = t.n("ShaderNodeTexImage", image=img(os.path.join(d, f + ".jpg"), data)); t.l(uv.outputs[0], nd.inputs[0]); return nd.outputs[0]
    hs = t.n("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = sat; hs.inputs["Value"].default_value = val
    t.l(im("diff", False), hs.inputs["Color"]); c = t.mix(1., hs.outputs[0], rgb(*tint), "MULTIPLY")
    if var:
        oi = t.n("ShaderNodeObjectInfo"); v = t.smoothstep(oi.outputs["Random"], 0, 1, 1 - var, 1 + var)
        h2 = t.n("ShaderNodeHueSaturation"); t.l(c, h2.inputs["Color"]); t.l(v, h2.inputs["Value"]); c = h2.outputs[0]
    t.l(c, p.inputs["Base Color"])
    r = t.n("ShaderNodeMapRange"); t.l(im("rough", True), r.inputs[0]); r.inputs[3].default_value, r.inputs[4].default_value = rough; t.l(r.outputs[0], p.inputs["Roughness"])
    nm = t.n("ShaderNodeNormalMap", uv_map="UVMap"); nm.inputs["Strength"].default_value = nstr; t.l(im("nor", True), nm.inputs["Color"]); t.l(nm.outputs[0], p.inputs["Normal"])
    p.inputs["Coat Weight"].default_value = coat; p.inputs["Coat Roughness"].default_value = .18
    m["tile"] = tile; m["grain"] = grain; m["disp"] = os.path.join(d, "disp.jpg"); return m

def box_uv(bm, m, dims, seed=0, along=None):
    rnd = random.Random(seed); off = (rnd.random() * 7, rnd.random() * 7); tile = m.get("tile", 10); g = m.get("grain", "U")
    L = along if along is not None else max(range(3), key=lambda i: dims[i]); uv = uvlayer(bm)
    for f in bm.faces:
        k = max(range(3), key=lambda i: abs(f.normal[i])); ax = [i for i in range(3) if i != k]
        a = L if L in ax else ax[0]; b = [i for i in ax if i != a][0]
        for l in f.loops:
            co = l.vert.co; u, v = co[a] / tile + off[0], co[b] / tile + off[1]
            l[uv].uv = (u, v) if g == "U" else (v, u)

def box(name, dims, loc=(0, 0, 0), rot=(0, 0, 0), m=None, bevel=.05, c="Oda", seed=None, segs=2, parent=None, along=None, cuts=0, wob=0.):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=dims, verts=bm.verts)
    if cuts: 
        L = max(range(3), key=lambda i: dims[i])
        bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs((e.verts[0].co - e.verts[1].co)[L]) > .9 * dims[L]], cuts=cuts, use_grid_fill=True)
        for v in bm.verts:
            q = noise.noise_vector(v.co * .35 + Vector((sum(map(ord, name)) % 97, 0, 0))); q[L] = 0; v.co += q * wob
    if bevel: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .8], offset=bevel, segments=segs, profile=.6, affect="EDGES", clamp_overlap=True)
    bm.normal_update()
    seed = seed if seed is not None else sum(map(ord, name)) * 31 + len(bpy.data.meshes)
    if m: box_uv(bm, m, dims, seed, along)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); smooth(me, 40)
    if m: me.materials.append(m)
    return obj(name, me, c, loc, rot, parent)

def gridbox(name, dims, loc, m, step=.16, strength=.35, c="Oda", rough=0.):
    """Yuzeyi kare kare bolunmus, yukseklik haritasiyla kabartilmis tas blok."""
    bm = bmesh.new(); X, Y, Z = [d / 2 for d in dims]; tile = m["tile"]; uvl = uvlayer(bm); o = [dims[0] * .37, dims[2] * .21]
    faces = [((-X, -Y), (X, -Y)), ((X, -Y), (X, Y)), ((-X, Y), (-X, -Y))]; run = 0; cache = {}
    def V(x, y, z):
        k = (round(x, 4), round(y, 4), round(z, 4))
        if k not in cache: cache[k] = bm.verts.new((x, y, z))
        return cache[k]
    for (ax, ay), (bx, by) in faces:
        W = math.hypot(bx - ax, by - ay); nu = max(2, int(W / step)); nv = max(2, int(2 * Z / step)); 
        st = run if (ax, ay) != (-X, Y) else -W
        P = lambda i, j: (ax + (bx - ax) * i / nu, ay + (by - ay) * i / nu, -Z + 2 * Z * j / nv)
        for i in range(nu):
            for j in range(nv):
                q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; f = bm.faces.new([V(*P(*k)) for k in q])
                for l, (a, b) in zip(f.loops, q): l[uvl].uv = ((st + W * a / nu + loc[0] - X) / tile, (P(a, b)[2] + loc[2]) / tile)
        run += W
    nu, nv = max(2, int(2 * X / step)), max(2, int(2 * Y / step))
    for z, s in ((Z, 1), (-Z, -1)):
        for i in range(nu):
            for j in range(nv):
                q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)][::s]
                f = bm.faces.new([V(-X + 2 * X * a / nu, -Y + 2 * Y * b / nv, z) for a, b in q])
                for l, (a, b) in zip(f.loops, q): l[uvl].uv = ((2 * X * a / nu) / tile, (2 * Y * b / nv) / tile + .3)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.shade_smooth(); me.materials.append(m); ob = obj(name, me, c, loc)
    if strength:
        t = bpy.data.textures.new(name, "IMAGE"); t.image = img(m["disp"], True); t.extension = "REPEAT"
        d = ob.modifiers.new("kabartma", "DISPLACE"); d.texture = t; d.texture_coords = "UV"; d.strength = strength; d.mid_level = .5
    return ob

def tube(name, pts, radii, m, seg=24, c="Oda", rough=0., rfreq=.6, tile=None, closed_ends=True, loc=(0, 0, 0), parent=None):
    pts = [Vector(p) for p in pts]; bm = bmesh.new(); uvl = uvlayer(bm); tile = tile or m.get("tile", 10); rings = []; L = 0; Ls = []
    up = Vector((0, 0, 1)); prevn = None
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        n = (prevn - d * prevn.dot(d)).normalized() if prevn else d.orthogonal().normalized()
        prevn = n; b = d.cross(n); r = radii[i] if hasattr(radii, "__len__") else radii
        if i: L += (p - pts[i - 1]).length
        Ls.append(L); ring = []
        for k in range(seg):
            a = 2 * math.pi * k / seg; q = n * math.cos(a) + b * math.sin(a); rr = r
            if rough: rr *= 1 + rough * (noise.noise(q * 1.7 + p * rfreq * .25) + .5 * noise.noise(q * 4 + p * rfreq))
            ring.append(bm.verts.new(p + q * rr))
        rings.append(ring)
    avg = (sum(radii) / len(radii)) if hasattr(radii, "__len__") else radii; nw = max(1, round(2 * math.pi * avg / tile))
    for i in range(len(rings) - 1):
        for k in range(seg):
            f = bm.faces.new([rings[i][k], rings[i][(k + 1) % seg], rings[i + 1][(k + 1) % seg], rings[i + 1][k]])
            for l, (u, v) in zip(f.loops, [(k, i), (k + 1, i), (k + 1, i + 1), (k, i + 1)]): l[uvl].uv = (u / seg * nw, Ls[v] / tile)
    if closed_ends:
        for r in (rings[0][::-1], rings[-1]):
            f = bm.faces.new(r)
            for l in f.loops: l[uvl].uv = (l.vert.co.x / tile, l.vert.co.y / tile)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); smooth(me, 60); me.materials.append(m); return obj(name, me, c, loc, parent=parent)

def round_poly(pts, inset, r, seg=5):
    """Eksene paralel cokgeni (saat yonu tersi) iceri kaydirip koselerini yuvarlar."""
    out = []; n = len(pts); P = [Vector(p) for p in pts]
    for i in range(n):
        d1 = (P[i] - P[i - 1]).normalized(); d2 = (P[(i + 1) % n] - P[i]).normalized()
        n1 = Vector((-d1.y, d1.x)); n2 = Vector((-d2.y, d2.x)); q = P[i] + (n1 + n2) * inset; c = q - d1 * r + d2 * r
        for k in range(seg + 1):
            a = math.pi / 2 * k / seg; out.append(c + (-d2 * math.cos(a) + d1 * math.sin(a)) * r)
    return out

def rect(w, d, cx=0, cy=0): return [(cx - w / 2, cy - d / 2), (cx + w / 2, cy - d / 2), (cx + w / 2, cy + d / 2), (cx - w / 2, cy + d / 2)]

def loft(bm, poly, prof, seg=5, close=False, cap0=False, cap1=False, mi=0, zf=None, flip=False):
    """prof: (iceri, yaricap, z) kesitleri."""
    R = [[bm.verts.new((v.x, v.y, z if zf is None else zf(v.x, v.y, z))) for v in round_poly(poly, ins, r, seg)] for ins, r, z in prof]
    n = len(R[0]); F = []
    for a, b in zip(R, R[1:] + ([R[0]] if close else [])):
        for k in range(n): F.append(bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k])))
    if cap0: F.append(bm.faces.new(R[0][::-1]))
    if cap1: F.append(bm.faces.new(R[-1]))
    for f in F:
        f.material_index = mi
        if flip: f.normal_flip()
    return R

def lathe(name, prof, m, seg=48, c="Dekor", loc=(0, 0, 0), parent=None, angle=40, mod=None):
    bm = bmesh.new(); R = []
    for r, z in prof:
        if r < 1e-6: R.append([bm.verts.new((0, 0, z))]); continue
        R.append([bm.verts.new(((r + (mod(k, r, z) if mod else 0)) * math.cos(2 * math.pi * k / seg), (r + (mod(k, r, z) if mod else 0)) * math.sin(2 * math.pi * k / seg), z)) for k in range(seg)])
    for a, b in zip(R, R[1:]):
        for k in range(seg):
            j = (k + 1) % seg
            if len(a) == 1: bm.faces.new((a[0], b[j], b[k]))
            elif len(b) == 1: bm.faces.new((a[k], a[j], b[0]))
            else: bm.faces.new((a[k], a[j], b[j], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); smooth(me, angle); me.materials.append(m); return obj(name, me, c, loc, parent=parent)

def bake_keys(o, path, frames, fn, idx=None):
    """fn(f) -> deger/vektor; kare kare dogrusal anahtar."""
    v0 = fn(frames[0]); n = len(v0) if hasattr(v0, "__len__") else 1; vals = [fn(f) for f in frames]
    if n == 1: vals = [(v,) if not hasattr(v, "__len__") else v for v in vals]
    for k in range(n):
        setattr_idx = k if hasattr(v0, "__len__") else -1
        o.keyframe_insert(path, index=setattr_idx, frame=frames[0]) if setattr_idx >= 0 else o.keyframe_insert(path, frame=frames[0])
    fcs = {fc.array_index: fc for fc in fcurves(o) if fc.data_path == path}
    for k in range(n):
        kp = fcs[k].keyframe_points; kp.clear(); kp.add(len(frames)); flat = []
        for f, v in zip(frames, vals): flat += [f, v[k]]
        kp.foreach_set("co", flat); kp.foreach_set("interpolation", [1] * len(frames)); fcs[k].update()

def fcurves(o):
    act = o.animation_data.action; out = []
    for lay in act.layers:
        for st in lay.strips:
            for cb in st.channelbags:
                if cb.slot == o.animation_data.action_slot: out += list(cb.fcurves)
    return out
