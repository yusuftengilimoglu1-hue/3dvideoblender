from lib import *
from shots_a import curve01, quat_track
import os


# 5 ------------------------------------------------ dilimleme
def shot5():
    F, warm = 150, 45
    T = F + warm + 4
    reset(F)
    world((.9, .8, .65), (.16, .10, .06), .5)
    factory(wall=(.30, .12, .03), floor=(.16, .10, .07), accent=(.05, .45, .6), y=11, z0=-5, seed=9)
    area((-3.5, -5, 4), (0, 0, 0), 2.2, 650, (1, .96, .9))
    area((4.5, -1, 2), (0, 0, 0), 1.6, 500, (1, .8, .55), 4)
    area((-3, 5, 2), (0, 0, 0), 2, 700, (.7, .85, 1), 4)
    st, red = steel(), plain('red', (.75, .05, .03), .3, Coat_Weight=.6)
    zb = 1.0
    fr = np.arange(0, F + 2)
    # disk
    def disc(B, bm):
        B.ops.create_cone(bm, cap_ends=True, segments=128, radius1=2.15, radius2=2.15, depth=.035)
    dk = bpy.data.objects.new('disk', None); link(dk); dk.location = (1.25, .15, zb)
    ds = steel('disksteel', .16, (.75, .77, .8))
    q = obj('d', bm_mesh('d', disc), ds); q.parent = dk
    for i in range(6):
        a = i * math.pi / 3
        s = box('slot', (1.35, .1, .042), (1.25 * math.cos(a), 1.25 * math.sin(a), 0), plain('slot', (.02, .02, .025), .4), 0, (0, 0, a + .35)); s.parent = dk
        s = box('edge', (1.35, .03, .05), (1.25 * math.cos(a) - .07 * math.sin(a), 1.25 * math.sin(a) + .07 * math.cos(a), .012), ds, .008, (0, 0, a + .35)); s.parent = dk
    h = cyl('hub', .36, .22, (0, 0, .1), red, bevel=.04); h.parent = dk
    for i in range(6):
        b = cyl('b', .045, .06, (.24 * math.cos(i * 1.047), .24 * math.sin(i * 1.047), .23), ds, seg=6); b.parent = dk
    bake_curves(dk, 'rotation_euler', fr, np.stack([0 * fr, 0 * fr, fr / 30 * 2 * math.pi * 2.6], 1))
    cyl('shaft', .16, 8, (1.25, .15, zb + 4.2), st)
    # saydam besleme borusu
    ac = film_mat('acr', (.85, .95, 1), .03)
    t = cyl('tube', .60, 7, (0, 0, zb + 3.62), ac, caps=False)
    for z in (zb + .22, zb + 2.6):
        r = obj('ring', bm_mesh('ring', lambda B, bm: B.ops.create_cone(bm, cap_ends=False, segments=64, radius1=.68, radius2=.68, depth=.22), True), red, (0, 0, z))
        m = r.modifiers.new('s', 'SOLIDIFY'); m.thickness = .09
    box('arm', (.18, 5, .18), (-.0, 3.2, zb + 2.6), red, .03)
    box('post', (.6, .5, 14), (.3, 3.6, 0), red, .06)
    # patatesler (uzun eksen dikey)
    sp = .82; pm = potato_mat(); L = 1.22; th = .062
    cut = box('cutter', (6, 6, 6), (0, 0, zb - 3.0), None, 0); cut.hide_render = True; cut.hide_viewport = False; cut.display_type = 'WIRE'
    for k in range(6):
        p = obj('p', potato_mesh(60 + k), pm, scale=1.05)
        z0 = zb + .3 + k * L - warm / 30 * sp
        bake_curves(p, 'location', fr, np.stack([0 * fr, 0 * fr, z0 + 0 - fr / 30 * sp + L / 2 - 0 * fr], 1))
        p.rotation_euler = (0, math.pi / 2, k * 1.3)
        prop(p, 'peel', 1.02); prop(p, 'wet', .7)
        b = p.modifiers.new('b', 'BOOLEAN'); b.operation, b.object, b.solver = 'DIFFERENCE', cut, 'EXACT'
    # bant + dilim fizigi
    zz = -2.35
    belt(zz, 3.0, y=.1, speed=1.5, frames=F, mat=plain('blue', (.02, .20, .42), .45), cleat=.9)
    rb_world(24, 20, T)
    ft = np.arange(0, T + 2); phys = []
    pb = box('pb', (90, 3.0, .3), (-20, .1, zz - .15), None, 0); rb(pb, 'PASSIVE', 'BOX', fric=1, anim=True); phys.append(pb)
    bake_curves(pb, 'location', ft, np.stack([-20 + ft / 30 * 1.5, 0 * ft + .1, 0 * ft + zz - .15], 1))
    for sg in (-1, 1):
        w = box('pw', (60, .3, 3), (0, .1 + sg * 1.65, zz), None, 0); rb(w, 'PASSIVE', 'BOX', fric=.3); phys.append(w)
    w = box('pt', (6, 6, .2), (0, 0, zb + .12), None, 0); rb(w, 'PASSIVE', 'BOX'); phys.append(w)
    cm = chip_mat(); base = [chip_mesh(200 + i, curl=False, th=.045, rings=7, seg=40) for i in range(6)]
    rng = np.random.default_rng(6); S = []
    per = th / sp * 30
    n = int((T - 4) / per)
    for i in range(n):
        f0 = 4 + i * per
        # hangi patatesin neresinden kesildi
        s_ = ((f0 - 0) / 30 * sp - .3 + .0) % L
        u = (s_ / L - .5) * 2
        if abs(u) > .93:
            continue
        R = .47 * math.sqrt(1 - (u / 1.02) ** 2) / .36
        c = obj('sl', base[i % 6], cm, scale=(R, R, 1)); c.rotation_mode = 'XYZ'
        r = rb(c, mass=.05, fric=.5, rest=.05, margin=.004, damp=(.35, .35))
        k = int(round(f0)); hold = 4
        a = rng.uniform(0, 6.28)
        c.location = (0, 0, -60 - i); c.keyframe_insert('location', frame=k - hold - 1)
        c.rotation_euler = (0, 0, a); c.keyframe_insert('rotation_euler', frame=k - hold - 1)
        c.location = (0, 0, zb - .03); c.keyframe_insert('location', frame=k - hold)
        c.keyframe_insert('rotation_euler', frame=k - hold)
        c.location = (rng.uniform(-.10, .02), rng.uniform(-.16, -.02), zb - .27); c.keyframe_insert('location', frame=k)
        c.rotation_euler = (rng.uniform(.05, .5), rng.uniform(-.35, .2), a); c.keyframe_insert('rotation_euler', frame=k)
        r.kinematic = True; r.keyframe_insert('kinematic', frame=k); r.kinematic = False; r.keyframe_insert('kinematic', frame=k + 1)
        from bpy_extras import anim_utils
        S.append(c)
    # anahtarlar dogrusal olsun
    for c in S:
        for ly in c.animation_data.action.layers:
            for strip in ly.strips:
                for cb in strip.channelbags:
                    for fc in cb.fcurves:
                        for kp in fc.keyframe_points:
                            kp.interpolation = 'CONSTANT' if ('kinematic' in fc.data_path) else 'LINEAR'
    # bake: eski anahtarlari temizleyip yaz
    sc = bpy.context.scene; start = warm
    rec = {c: ([], []) for c in S}
    sc.rigidbody_world.point_cache.frame_end = T + 2
    for f in range(1, start + F + 2):
        sc.frame_set(f)
        if f >= start - 1:
            for c in S:
                l, q, _ = c.matrix_world.decompose(); Lq, Q = rec[c]
                if Q and Q[-1].dot(q) < 0: q.negate()
                Lq.append(l.copy()); Q.append(q.copy())
    bpy.ops.rigidbody.world_remove()
    fo = np.arange(len(rec[S[0]][0]))
    for c in S:
        c.animation_data_clear(); c.rotation_mode = 'QUATERNION'
        bake_curves(c, 'location', fo, np.array([list(x) for x in rec[c][0]])); bake_curves(c, 'rotation_quaternion', fo, np.array([list(x) for x in rec[c][1]]))
    for o in phys:
        bpy.data.objects.remove(o)
    sc.frame_start, sc.frame_end = 1, F; sc.frame_set(1)
    dr = ball('drop', glass_mat('dropm', (1, .97, .88)), 2); N = 700
    a = rng.uniform(0, 6.28, N)
    particles('juice', np.stack([.45 * np.cos(a), .45 * np.sin(a), np.full(N, zb - .02)], 1), np.stack([rng.uniform(.5, 3.4, N) * np.cos(a + 1), rng.uniform(.5, 3.4, N) * np.sin(a + 1), rng.uniform(-1.2, .8, N)], 1),
              rng.uniform(0, 1, N), rng.uniform(.25, .6, N), rng.uniform(.006, .02, N), dr)
    camera([(1, (-1.7, -7.4, 1.9), (.15, 0, .15)), (75, (-.6, -6.3, 1.7), (.1, 0, .2)), (F, (1.6, -6.4, .9), (.35, 0, -.25))], 40, 2.8)


# 6 ------------------------------------------------ kizartma
def shot6():
    F = 210
    reset(F, exposure=-.4)
    world((1, .7, .4), (.12, .05, .02), .45)
    factory(wall=(.16, .05, .03), floor=(.12, .07, .05), accent=(1, .4, .03), y=12, seed=12, lamp=(1, .75, .45))
    area((-3, 4.5, 4.5), (0, 0, 0), 2.6, 620, (1, .8, .5))
    area((4, -3, 6), (0, 0, 0), 3, 330, (1, .92, .8))
    area((-6, -3, 3), (0, 0, 0), 2, 500, (1, .7, .4), 4)
    st = steel(); fr = np.arange(0, F + 2); W = 4.6
    for sg in (-1, 1):
        box('side', (34, .14, 1.5), (-6, sg * (W / 2 + .07), -.2), st, .03)
        tube('lip', [(-22, sg * (W / 2 + .07), .58), (11, sg * (W / 2 + .07), .58)], .1, st)
    box('bottom', (34, W, .1), (-6, 0, -.9), plain('bot', (.95, .55, .10), .3, .6), 0)
    nx, ny = 380, 90
    v = [(-17 + 26 * i / (nx - 1), -W / 2 + W * j / (ny - 1), 0) for j in range(ny) for i in range(nx)]
    f = [[j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i] for j in range(ny - 1) for i in range(nx - 1)]
    oil = NT('oil'); oil.set(Base_Color=(1, .60, .10), Roughness=.02, IOR=1.4, Transmission_Weight=.85)
    o = obj('oil', mesh_from('oil', v, f), oil.m)
    for k, (sz, stg, vx, vz) in enumerate(((.5, .10, .4, 1.6), (.16, .06, -.3, 2.8), (.07, .02, .2, 4))):
        tx = bpy.data.textures.new(f'w{k}', 'CLOUDS'); tx.noise_scale, tx.noise_depth = sz, 2
        e = link(bpy.data.objects.new(f'we{k}', None)); bake_curves(e, 'location', fr, np.stack([fr / 30 * vx, 0 * fr, fr / 30 * vz], 1))
        d = o.modifiers.new('d', 'DISPLACE'); d.texture, d.strength, d.mid_level, d.texture_coords, d.texture_coords_object = tx, stg, .5, 'OBJECT', e
    # cipsler
    rnd = random.Random(2); pts = []; tries = 0
    while tries < 9000:
        tries += 1
        c = (rnd.uniform(-11, 6.5), rnd.uniform(-W / 2 + .4, W / 2 - .4))
        if all((c[0] - q[0]) ** 2 + (c[1] - q[1]) ** 2 > .66 ** 2 for q in pts): pts.append(c)
    cm = chip_mat(); sp = .5
    rng = np.random.default_rng(3)
    bub = ball('bub', film_mat('bubm', (1, .80, .36), .16), 2)
    var = []
    for k in range(5):
        n = 85; a = rng.uniform(0, 6.28, n); r = np.clip(rng.normal(.35, .07, n), .1, .6)
        var.append((np.stack([r * np.cos(a), r * np.sin(a), rng.uniform(-.01, .03, n)], 1), n))
    protos = []
    for k, (p0, n) in enumerate(var):
        b = particles(f'bub{k}', p0, np.stack([p0[:, 0] * .25, p0[:, 1] * .25, 0 * p0[:, 0]], 1), rng.uniform(0, 1, n), rng.uniform(.18, .55, n), rng.uniform(.012, .05, n), bub, g=0, grow=True, seed=k)
        protos.append(b)
    for i, (x, y) in enumerate(pts):
        c = obj(f'c{i}', chip_mesh(300 + i, key=True, R=.35, rings=10, seg=40), cm)
        ph = rnd.uniform(0, 6)
        px = x + fr / 30 * sp
        bob = .06 + .035 * np.sin(fr * .33 + ph) + .015 * np.sin(fr * .9 + ph * 2)
        pos = np.stack([px + .03 * np.sin(fr * .2 + ph), y + .04 * np.sin(fr * .17 + ph), bob], 1)
        quat_track(c, fr, np.stack([.13 * np.sin(fr * .29 + ph), .13 * np.cos(fr * .25 + ph), ph + fr * rnd.uniform(-.012, .012)], 1))
        d = rnd.uniform(-10, 10) - (x + 1) * 3
        g = curve01(fr, 45 + d, 155 + d)
        prop(c, 'fry', g, fr); bake_curves(c.data.shape_keys, 'key_blocks["Curl"].value', fr, g * .8); pos[:, 2] += g * .07; bake_curves(c, 'location', fr, pos)
        src = protos[i % 5]
        b = src if i < 5 else link(src.copy())
        if i >= 5: b.animation_data_clear()
        bake_curves(b, 'location', fr, pos * [1, 1, .4])
        b.rotation_euler[2] = ph
    N = 1500
    particles('free', np.stack([rng.uniform(-7, 5, N), rng.uniform(-W / 2, W / 2, N), rng.uniform(0, .02, N)], 1), np.tile([sp, 0, 0], (N, 1)), rng.uniform(0, 1, N), rng.uniform(.2, .6, N), rng.uniform(.01, .04, N), bub, g=0, grow=True)
    dr = ball('od', glass_mat('odm', (1, .75, .25), 1.4), 1); N = 700; vz = rng.uniform(.8, 2.6, N)
    particles('spit', np.stack([rng.uniform(-6, 4, N), rng.uniform(-2, 2, N), np.full(N, .05)], 1), np.stack([rng.uniform(-.5, .9, N), rng.uniform(-.5, .5, N), vz], 1), rng.uniform(0, 1, N), 2 * vz / 9.8, rng.uniform(.005, .015, N), dr)
    camera([(1, (4.9, -2.3, 2.5), (.1, .1, .0), 4.9), (100, (3.7, -1.5, 1.55), (-.3, .1, .05), 3.6), (F, (3.3, .2, 1.9), (-.6, .1, 0), 3.6)], 42, 2.4)


# 7 ------------------------------------------------ baharat tamburu
def shot7():
    F, warm = 150, 75
    reset(F)
    world((1, .6, .5), (.18, .04, .04), .5)
    factory(wall=(.28, .04, .05), floor=(.15, .07, .07), accent=(1, .7, .05), y=13, z0=-4.5, seed=15)
    R, D = 2.0, 3.2
    st = steel('drum', .32); fr = np.arange(0, F + 2); om = 1.75
    def drum(B, bm):
        n = 96; rows = []
        for y in (-D / 2, D / 2):
            rows.append([bm.verts.new((R * math.cos(2 * math.pi * i / n), y, R * math.sin(2 * math.pi * i / n))) for i in range(n)])
        for i in range(n):
            bm.faces.new((rows[0][i], rows[0][(i + 1) % n], rows[1][(i + 1) % n], rows[1][i]))
        c = bm.verts.new((0, D / 2, 0))
        for i in range(n): bm.faces.new((rows[1][i], rows[1][(i + 1) % n], c))
        for k in range(6):  # kanatlar
            a = k * math.pi / 3; e = .06; vs = []
            for y in (-D / 2, D / 2):
                for rr, s in ((R + .01, -e), (R - .42, -e * .6), (R - .42, e * .6), (R + .01, e)):
                    vs.append(bm.verts.new((rr * math.cos(a) - s * math.sin(a), y, rr * math.sin(a) + s * math.cos(a))))
            for q in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (0, 1, 2, 3), (4, 5, 6, 7)): bm.faces.new([vs[t] for t in q])
        bmesh = B; bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    dm = bm_mesh('drum', drum); dm.shade_smooth(); dm.set_sharp_from_angle(angle=.6)
    tilt = math.radians(-9)
    d = obj('drum', dm, st); d.rotation_mode = 'YXZ'
    def rr(ft): return np.stack([0 * ft + 0, ft / 30 * om, 0 * ft], 1)
    rim = obj('rim', bm_mesh('rim', lambda B, bm: B.ops.create_cone(bm, cap_ends=False, segments=96, radius1=R + .02, radius2=R + .02, depth=.35), True), plain('yel', (1, .62, .02), .3, Coat_Weight=.6), (0, -D / 2, 0), (math.pi / 2, 0, 0))
    m = rim.modifiers.new('s', 'SOLIDIFY'); m.thickness, m.offset = .16, 1
    marks = []
    for k in range(12):
        a = k * math.pi / 6
        b = cyl('bolt', .06, .08, ((R + .1) * math.cos(a), -D / 2 - .2, (R + .1) * math.sin(a)), st, (math.pi / 2, 0, 0), 6); b.parent = d; marks.append(b)
    for sg in (-1, 1):
        cyl('wheel', .38, .5, (sg * 1.35, -D / 2 + .3, -2.05), plain('rub', (.03, .03, .03), .5), (math.pi / 2, 0, 0), bevel=.05)
    box('base', (4.6, 3, .5), (0, 0, -2.75), plain('basem', (.12, .12, .14), .4), .06)
    # serpme borusu
    tube('spr', [(0, -1.7, 1.15), (0, 1.0, 1.15)], .1, plain('brass', (.9, .55, .2), .25, 1.0)); tube('spr2', [(0, -1.7, 1.15), (0, -2.3, 1.3), (0, -2.6, 4.5)], .1, bpy.data.materials['brass'], True)
    for y in (-1.3, -.7, -.1, .5): cyl('nz', .03, .18, (0, y, 1.0), bpy.data.materials['brass'], r2=.08)
    area((-2.6, -5.5, 3.2), (0, 0, -.4), 2.2, 520, (1, .96, .9)); area((3.4, -4.5, 1), (0, 0, -.6), 1.6, 330, (1, .8, .6)); area((0, .9, 1.5), (0, 0, -1), 1.2, 130, (1, .85, .6))
    # sim
    T = F + warm + 4; ft = np.arange(0, T + 2)
    rb_world(30, 20, T)
    pd = obj('pd', dm); rb(pd, 'PASSIVE', 'MESH', fric=.9, anim=True, margin=.01); bake_curves(pd, 'rotation_euler', ft, rr(ft))
    pf = box('pf', (6, .3, 6), (0, -D / 2 - .16, 0), None, 0); rb(pf, 'PASSIVE', 'BOX', fric=.1)
    cm = chip_mat('chipS', 1); ms = [chip_mesh(500 + i, R=.40, rings=9, seg=40) for i in range(12)]; rnd = random.Random(1); C = []
    for i in range(150):
        a, r = rnd.uniform(0, 6.28), rnd.uniform(0, 1.2)
        c = obj('c', ms[i % 12], cm, (r * math.cos(a), rnd.uniform(-1.2, 1.2), r * math.sin(a) - .2), [rnd.uniform(0, 6) for _ in range(3)], rnd.uniform(.85, 1.05))
        prop(c, 'fry', rnd.uniform(.88, 1)); s0 = rnd.uniform(0, 25); prop(c, 'spice', curve01(fr, 20 + s0, 95 + s0), fr)
        rb(c, mass=.05, fric=.55, rest=.08, margin=.004, damp=(.12, .2)); C.append(c)
    rb_bake(C, F, start=warm)
    bpy.data.objects.remove(pd); bpy.data.objects.remove(pf)
    bake_curves(d, 'rotation_euler', fr, rr(fr + warm - 1))
    salt = hidden(obj('salt', bm_mesh('salt', lambda B, bm: B.ops.create_cube(bm, size=1.6)), plain('saltm', (1, .98, .94), .25))); pap = hidden(obj('pap', bm_mesh('pap', lambda B, bm: B.ops.create_icosphere(bm, subdivisions=1, radius=1)), plain('papm', (.75, .10, .015), .6)))
    rng = np.random.default_rng(7)
    for nm, src, N, sz in (('s', salt, 3200, (.006, .014)), ('p', pap, 3000, (.005, .013))):
        particles(nm, np.stack([rng.normal(0, .05, N), rng.choice((-1.3, -.7, -.1, .5), N) + rng.normal(0, .06, N), np.full(N, .92)], 1), np.stack([rng.normal(0, .55, N), rng.normal(0, .4, N), rng.uniform(-1.8, -.4, N)], 1), rng.uniform(0, 1, N), rng.uniform(.45, .68, N), rng.uniform(*sz, N), src, g=7, spin=9)
    camera([(1, (-.9, -8.6, .9), (0, 0, -.25), 7.6), (F, (.5, -6.3, .25), (0, 0, -.45), 5.4)], 42, 2.6)


# paket modeli -------------------------------------
def bag_mesh(name, seed=0, keys=True, w=1.62, h=2.27, D=.44):
    nu, nv = 72, 104; V, O, B_, uv = [], [], [], []
    off = seed * 3.7
    for side in (-1, 1):
        for j in range(nv + 1):
            v = j / nv * 2 - 1
            for i in range(nu + 1):
                u = i / nu * 2 - 1
                e = max(0, 1 - (abs(v) / .90) ** 3.2)
                dp = D * max(0, 1 - abs(u) ** 2.4) ** .62 * e ** .62
                band = math.exp(-((abs(v) - .82) / .13) ** 2) + .25 * math.exp(-((abs(u) - .85) / .12) ** 2)
                wr = (.030 * math.sin(u * 19 + 3 * noise.noise((u * 2 + off, v, side))) + .04 * noise.noise((u * 4 + off, v * 2.2, side * 3))) * band * (1 - abs(u) ** 6)
                sq = 1 - .085 * e * (1 - .3 * abs(u))
                x, z = u * w / 2 * sq, v * h / 2 * (1 - .035 * (1 - u * u) * 0 - .02 * e)
                seal = abs(v) > .90
                y = side * (.006 + (dp + wr if not seal else 0)) + (.012 * math.sin(abs(v) * 420) * 0 if seal else 0)
                V.append((x, y, z))
                # acik ust
                k = curve_s(v, -.55, .95); ell = math.sqrt(max(0, 1 - u * u)) * .46
                ox = math.sin(u * math.pi / 2) * w / 2 * .80; dep = dp * .72 * (1 - k) + ell * k
                yo = side * (.006 + dep) + side * .025 * noise.noise((u * 3 + off, v * 3, side)) * (1 - u ** 4)
                O.append((x * (1 - k) + ox * k, yo, z))
                uv.append(((u if side < 0 else -u) * .5 + .5, v * .5 + .5))
    N = (nu + 1) * (nv + 1); F = []
    for s in (0, 1):
        for j in range(nv):
            for i in range(nu):
                a = s * N + j * (nu + 1) + i; q = [a, a + 1, a + nu + 2, a + nu + 1]; F.append(q if s == 0 else q[::-1])
    for j in range(nv):
        for i, r in ((0, 0), (nu, 1)):
            a, b = j * (nu + 1) + i, (j + 1) * (nu + 1) + i; q = [a, b, N + b, N + a]; F.append(q if r == 0 else q[::-1])
    me = mesh_from(name, V, F)
    l = me.uv_layers.new(name='UV'); co = np.empty(len(me.loops) * 2, np.float32); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi)
    l.data.foreach_set('uv', np.array(uv, np.float32)[vi].ravel())
    if keys:
        o = bpy.data.objects.new('t', me); o.shape_key_add(name='Basis'); o.shape_key_add(name='Open').data.foreach_set('co', np.array(O, np.float32).ravel()); bpy.data.objects.remove(o)
    return me


def curve_s(x, a, b):
    t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)


def bag_mat():
    import label
    p = os.path.abspath('build/label.png'); label.make(p)
    t = NT('bag'); im = t.n('ShaderNodeTexImage'); im.image = bpy.data.images.load(p); t.l(t.coord('UV'), im.inputs[0])
    bf = t.n('ShaderNodeNewGeometry').outputs['Backfacing']
    t.set(Base_Color=t.mix(bf, im.outputs[0], (.75, .76, .78)), Metallic=t.math('ADD', .18, t.math('MULTIPLY', bf, .7)), Roughness=.27, Coat_Weight=.5, Coat_Roughness=.12)
    mp = t.n('ShaderNodeSeparateXYZ'); t.l(t.coord('UV'), mp.inputs[0]); v = mp.outputs[1]
    edge = t.math('GREATER_THAN', t.math('ABSOLUTE', t.math('SUBTRACT', v, .5)), .452)
    rid = t.math('MULTIPLY', t.math('SINE', t.math('MULTIPLY', v, 900)), edge)
    n = t.noise(3.2, 3, .5, dist=.6)
    t.bump(t.math('ADD', t.math('MULTIPLY', rid, .12), n), .35, .05)
    return t.m


# 8 ------------------------------------------------ paketleme
def shot8():
    F = 180
    reset(F)
    world((.8, .75, 1), (.10, .06, .2), .5)
    factory(wall=(.10, .05, .26), floor=(.10, .08, .16), accent=(1, .62, .03), y=11, z0=-4.2, seed=18)
    area((-3.5, -5.5, 4), (0, 0, 0), 2.4, 640, (1, .97, .93)); area((4.5, -4, 2), (0, 0, 0), 1.6, 420, (1, .85, .65), 4); area((-2, 5, 3), (0, 0, 0), 2, 600, (.75, .75, 1), 4)
    st = steel(); fr = np.arange(0, F + 2); yel = plain('yel', (1, .58, .02), .3, Coat_Weight=.6)
    P = 2.7
    def step(f): return curve01(f, 0, 22) + curve01(f, 88, 112)
    zb = -1.45; tr = step(fr) * P
    parts = belt(zb, 1.9, mat=plain('bl', (.03, .035, .05), .4), cleat=.9)
    for p in parts: bake_curves(p, 'location', fr, np.stack([p.location.x + tr, 0 * fr + p.location.y, 0 * fr + p.location.z], 1))
    bm_ = bag_mat(); cz = zb + 2.27 / 2 + .02
    # istasyonlar: dolum x=0, kaynak x=P. paketler x = k*P + tr - P
    fill = (24, 82); seal = (118, 150)
    for k in range(-4, 4):
        me = bag_mesh(f'bag{k}', k + 9); o = obj(f'bag{k}', me, bm_)
        x = k * P + tr - P
        op = np.ones(len(fr))
        if k == 2: op[:] = 0
        elif k > 2: op[:] = 0
        elif k == 1: op = 1 - curve01(fr, 30, 44)          # ilk durakta kaynatilan
        elif k == 0: op = np.where(fr < 112, 1, 1 - curve01(fr, 122, 136))
        puff = 1 - .55 * op + (.10 * np.exp(-((fr - (52 if k == 1 else 146)) / 5.0) ** 2) if k in (0, 1) else 0)
        bake_curves(me.shape_keys, 'key_blocks["Open"].value', fr, op)
        bake_curves(o, 'location', fr, np.stack([x, 0 * fr, 0 * fr + cz], 1))
        bake_curves(o, 'scale', fr, np.stack([0 * fr + 1, .55 + .45 * puff + .12 * op, 0 * fr + 1], 1))
        lag = np.gradient(tr) * 1.0; quat_track(o, fr, np.stack([0 * fr, -.35 * np.gradient(np.gradient(tr)) * 6, 0 * fr + .0], 1))
    # huni
    def fun(B, bm):
        prof = [(1.5, 3.8), (1.5, 3.2), (.42, 1.95), (.42, 1.5)]; n = 64; rows = []
        for r, z in prof: rows.append([bm.verts.new((r * math.cos(6.28318 * i / n), r * .8 * math.sin(6.28318 * i / n), z)) for i in range(n)])
        for a in range(3):
            for i in range(n): bm.faces.new((rows[a][i], rows[a][(i + 1) % n], rows[a + 1][(i + 1) % n], rows[a + 1][i]))
    h = obj('huni', bm_mesh('huni', fun, True), st); m = h.modifiers.new('s', 'SOLIDIFY'); m.thickness = .05
    for z in (1.95, 3.2):
        rr = 0.46 if z < 2.5 else 1.54
        c = cyl('band', rr, .14, (0, 0, z), yel, caps=False); c.scale[1] = .82; q = c.modifiers.new('s', 'SOLIDIFY'); q.thickness = .06
    # cene
    jz = cz + 2.27 / 2 - .10
    for kk, sg in enumerate((-1, 1)):
        j = box('jaw', (1.95, .32, .3), (P, 0, jz), yel, .04); b = box('jawi', (1.8, .06, .2), (0, -sg * .17, 0), st, .01); b.parent = j
        rods = [tube('rod', [(qx, 0, 0), (qx, 3.2, 0)], .06, st) for qx in ((-.93, .93) if sg < 0 else (-.5, .5))]
        for r_ in rods: r_.parent = j
        op = 1 - (curve01(fr, 32, 44) - curve01(fr, 58, 70)) - (curve01(fr, 122, 136) - curve01(fr, 150, 162))
        bake_curves(j, 'location', fr, np.stack([0 * fr + P, sg * (.19 + .75 * op), jz + 1.0 * curve01(op, .35, 1)], 1))
    for sg in (-1, 1): box('post', (.35, .35, 9), (P + sg * 1.35, 1.9, 0), plain('dark', (.08, .08, .1), .4), .05)
    box('head', (3.4, .6, .7), (P, 1.9, 2.4), yel, .08)
    # dolum: cipsler ve aciktaki paketin icindeki yigin
    cm = chip_mat('chipS', 1); ms = [chip_mesh(600 + i, R=.27, rings=8, seg=36) for i in range(8)]; rng = np.random.default_rng(5)
    def fall(n, f0, f1):
        for i in range(n):
            t0 = rng.uniform(f0, f1); z0 = 1.85; c = obj('c', ms[i % 8], cm); prop(c, 'fry', rng.uniform(.88, 1)); prop(c, 'spice', .8)
            a, r = rng.uniform(0, 6.28), rng.uniform(0, .2); x0, y0 = r * math.cos(a), r * math.sin(a) * .8
            t = (fr - t0) / 30; z = np.where(t < 0, z0 + -1.6 * t * 1.0, z0 - 1.6 * t - 4.2 * t * t); z = np.minimum(z, 3.7)
            rest = -.75 + 1.15 * (t0 - f0) / (f1 - f0) + rng.uniform(-.1, .1)
            land = z < rest; z = np.maximum(z, rest)
            xx = x0 + rng.uniform(-.3, .3) * np.clip(t, 0, .7) + np.where(fr > 88, tr - P, 0)
            bake_curves(c, 'location', fr, np.stack([np.where(z >= 3.6, 0, xx), y0 + rng.uniform(-.12, .12) * np.clip(t, 0, .7), z], 1))
            cut_ = int(fr[np.argmax(z < .30)]); w = rng.uniform(-6, 6, 3); tl = np.where(land, 0, 1); th = np.cumsum(tl) / 30
            quat_track(c, fr, rng.uniform(0, 6, 3) + th[:, None] * w)
            hide = cut_
            c.hide_render = False; c.keyframe_insert('hide_render', frame=1); c.hide_render = True; c.keyframe_insert('hide_render', frame=int(hide))
    fall(95, fill[0], fill[1])
    for i in range(26):  # onceki paketin agzinda gorunen cipsler
        a, r = rng.uniform(0, 6.28), math.sqrt(rng.uniform(0, 1)) * .42; c = obj('c', ms[i % 8], cm); prop(c, 'fry', .95); prop(c, 'spice', .8)
        c.rotation_euler = rng.uniform(0, 6, 3); bake_curves(c, 'location', fr, np.stack([r * math.cos(a) * 1.2 - 0 * P + tr, 0 * fr + r * math.sin(a) * .22, 0 * fr + cz + rng.uniform(.25, .5)], 1))
        c.hide_render = False; c.keyframe_insert('hide_render', frame=1); c.hide_render = True; c.keyframe_insert('hide_render', frame=46)
    camera([(1, (-.6, -7.0, 2.1), (.1, 0, .35), 6.6), (70, (-.2, -5.9, 2.5), (.15, 0, .2), 5.8), (90, (0, -5.9, 2.4), (.3, 0, .15), 5.8), (122, (P - .5, -5.9, 1.5), (P, 0, -.05), 5.5), (F, (P + .7, -6.3, .6), (P, 0, -.25), 5.9)], 40, 2.8)


# 9 ------------------------------------------------ final
def shot9():
    F = 222
    reset(F)
    area((1.2, -8.5, 4.2), (0, -3, 2.2), 2.0, 210, (1, .88, .7))
    world((.35, .65, 1), (.03, .16, .5), .55)
    v = []
    prof = [(-14, 0), (3.5, 0), (5.5, .3), (7, 1.5), (7.8, 4), (8, 20)]
    for y, z in prof: v += [(-24, y, z), (24, y, z)]
    o = obj('cyc', mesh_from('cyc', v, [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(5)]), plain('cyc', (.012, .15, .48), .5)); s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = 4
    area((-4, -5, 6), (0, 0, 1), 3, 560, (1, .96, .9)); area((5, -2, 4), (0, 0, 1), 2, 420, (1, .88, .7), 5); area((0, 4.5, 6), (0, 0, 1.5), 3, 500, (1, .85, .6)); area((-6, -1, 1.5), (0, 0, 1), 1.2, 350, (1, 1, 1), 5)
    fr = np.arange(0, F + 2); hb = 24
    me = bag_mesh('hero', 2); b = obj('hero', me, bag_mat()); S = 1.25; hz = 2.27 / 2 * S
    fall = np.clip((fr - 0) / 14, 0, 1); z = hz + 4.5 * (1 - fall ** 2)
    sq = np.where(fr > 14, .13 * np.exp(-(fr - 14) / 5) * np.cos((fr - 14) * .75), 0)
    pre = .09 * curve01(fr, 30, 41) * (fr < 42) ; kick = np.where(fr >= 42, np.exp(-(fr - 42) / 7) * np.cos((fr - 42) * .7) * .1, 0)
    zs = 1 - sq - pre + kick
    bake_curves(b, 'location', fr, np.stack([0 * fr, 0 * fr, z - hz + hz * zs], 1))
    bake_curves(b, 'scale', fr, np.stack([S * (1 + sq * .5 + pre * .5), S * (1 + sq + pre * 2), S * zs], 1))
    quat_track(b, fr, np.stack([0 * fr - .02, .12 * (1 - fall) + .02 * np.sin(fr * 2.4) * (fr > 30) * (fr < 42), .16 * np.sin((fr - 14) * .018) + .10], 1))
    op = np.where(fr < 41, 0, 1 - np.exp(-(fr - 41) / 1.6)); bake_curves(me.shape_keys, 'key_blocks["Open"].value', fr, op * .95)
    cm = chip_mat('chipS', 1); ms = [chip_mesh(700 + i, R=.40, rings=13, seg=52) for i in range(14)]; rng = np.random.default_rng(11)
    top = 2.27 * S - .25; gz = 3.0
    for i in range(100):
        c = obj('c', ms[i % 14], cm); prop(c, 'fry', rng.uniform(.9, 1)); prop(c, 'spice', .7); c.scale = (rng.uniform(.85, 1.1),) * 3
        t0 = 41.5 + rng.exponential(7); a = rng.uniform(0, 6.28); h = rng.uniform(.25, 1.0); vz = rng.uniform(2.6, 5.3)
        vx, vy = h * math.cos(a) * 1.7, h * math.sin(a) * 1.35 - .3
        late = i >= 74  # sonradan suzulen cipsler
        if late: t0 = 108 + (i - 74) * 3.6; vz = 0.0; vx, vy = rng.uniform(-1.3, 1.3), rng.uniform(-.9, 1.1)
        t = np.clip((fr - t0) / 30, 0, None); tz = top + (3.4 if late else 0); zz = tz + vz * t - .5 * gz * t * t; rest = .10 + rng.uniform(0, .05)
        T = (vz + math.sqrt(vz * vz + 2 * gz * (tz - rest))) / gz
        tt = np.minimum(t, T); zz = np.where(t >= T, rest, zz)
        x, y = vx * tt * 1.15, vy * tt * 1.15 
        # paketin icinden gecmesin
        far = math.hypot(vx, vy) * T * 1.15
        if far < 1.35: x, y = x * 1.35 / max(far, .2), y * 1.35 / max(far, .2)
        bake_curves(c, 'location', fr, np.stack([x, y, np.where(fr < t0, (9 if late else top - .9), zz)], 1))
        w = rng.uniform(-3.2, 3.2, 3); r0 = rng.uniform(0, 6, 3); e = r0 + tt[:, None] * w
        fl = curve01(t, T - .25, T + .02)[:, None]; e = e * (1 - fl) + np.array([.15 * math.sin(i), .15 * math.cos(i * 2), e[-1, 2]]) * fl
        quat_track(c, fr, e)
        c.hide_render = True; c.keyframe_insert('hide_render', frame=1); c.hide_render = False; c.keyframe_insert('hide_render', frame=41)
    # zemindeki yigin (paket dusmeden once de var)
    for i in range(30):
        a = i / 30 * 6.28 + rng.uniform(-.1, .1); r = rng.uniform(1.35, 2.5)
        c = obj('g', ms[i % 14], cm, (r * math.cos(a), r * math.sin(a) * .8 - .1, .1), (rng.uniform(-.2, .2), rng.uniform(-.2, .2), rng.uniform(0, 6)), rng.uniform(.8, 1.05)); prop(c, 'fry', .95); prop(c, 'spice', .7)
        jmp = np.where(fr > 14, np.clip(.28 * np.sin(np.clip((fr - 14) / 11, 0, 1) * math.pi), 0, None), 0) * rng.uniform(.3, 1.1); bake_curves(c, 'location', fr, np.stack([0 * fr + c.location.x, 0 * fr + c.location.y, .1 + jmp], 1))
    # one gelen tek cips
    c = obj('star', chip_mesh(801, R=.46, rings=18, seg=80), cm); prop(c, 'fry', .97); prop(c, 'spice', .7)
    g = curve01(fr, 60, 128); p = np.stack([0 * fr + .25 * np.sin(g * 3.1), -g * 4.3, top - .6 + 1.9 * np.sin(np.clip(g, 0, 1) * 2.2) * 1.0 - .75 * g + .05 * np.sin(fr * .09)], 1); bake_curves(c, 'location', fr, p)
    quat_track(c, fr, np.stack([1.15 + 0 * fr - (1 - g) * 5 + .12 * np.sin(fr * .05), .25 * np.sin(fr * .06), (1 - g) * 4 + np.clip(fr - 118, 0, None) * .035], 1))
    c.hide_render = True; c.keyframe_insert('hide_render', frame=1); c.hide_render = False; c.keyframe_insert('hide_render', frame=60)
    camera([(1, (0, -8.6, 1.5), (0, 0, 1.6)), (40, (0, -8.0, 1.6), (0, 0, 1.6)), (56, (0, -9.0, 1.9), (0, 0, 2.0)), (130, (0, -8.8, 2.1), (0, 0, 2.0), 5.6), (F, (.25, -8.2, 2.1), (0, 0, 2.05), 4.95)], 42, 2.6)
