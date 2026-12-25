from lib import *


def curve01(f, a, b):
    t = np.clip((np.asarray(f, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def quat_track(o, frames, eul):
    """Euler dizisini (x,y,z) dogrudan yaz."""
    o.rotation_mode = 'XYZ'
    bake_curves(o, 'rotation_euler', frames, eul)


# 1 ------------------------------------------------ kanca: patates -> cips
def shot1():
    F = 96
    reset(F)
    world((.35, .65, 1), (.03, .16, .5), .6)
    cyc = plain('cyc', (0.015, 0.16, 0.50), .55)
    v, f = [], []
    prof = [(-14, -2.6), (4, -2.6), (6.5, -2.1), (8, -.6), (8.6, 2), (8.8, 16)]
    for y, z in prof:
        v += [(-22, y, z), (22, y, z)]
    f = [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(len(prof) - 1)]
    o = obj('cyc', mesh_from('cyc', v, f), cyc)
    s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = 4
    area((-4, -5, 6), (0, 0, 0), 3.5, 900, (1, .93, .82))
    area((5, 1, 3), (0, 0, 0), 2, 650, (1, .8, .55), 5)
    area((-3, 5, 1), (0, 0, .5), 2.5, 500, (1, .7, .4))
    area((0, -6, -3), (0, 0, 0), 3, 420, (1, .82, .55))
    area((1.5, -7, 1), (0, 0, 0), 2.5, 160, (1, .88, .7))
    fr = np.arange(0, F + 2)
    cut = 24
    pm = potato_mat()
    p = obj('potato', potato_mesh(3), pm, scale=1.28)
    spin = np.stack([fr * 0.0 + (fr / cut) * 4 * math.pi, .25 * np.sin(fr * .15) * 0, 0 * fr], 1)
    ease = 1 - (1 - np.clip(fr / cut, 0, 1)) ** 2
    spin[:, 0] = -ease * 5 * math.pi
    quat_track(p, fr, spin)
    drop = (1 - curve01(fr, 0, 9)) * 2.6
    bake_curves(p, 'location', fr, np.stack([0 * fr, 0 * fr, drop], 1))
    prop(p, 'peel', curve01(fr, 6, cut - 1), fr)
    prop(p, 'mud', .25)
    p.hide_render = False
    p.keyframe_insert('hide_render', frame=1)
    p.hide_render = True
    p.keyframe_insert('hide_render', frame=cut)
    # kabuk parcalari
    fl = hidden(obj('flake', chip_mesh(91, R=1, th=.05, rings=4, seg=12), plain('flake', (.42, .23, .09), .7)))
    rng = np.random.default_rng(4)
    N = 150
    an = rng.uniform(0, 6.28, N)
    p0 = np.stack([rng.uniform(-.6, .6, N), .5 * np.cos(an), .5 * np.sin(an)], 1)
    v0 = np.stack([rng.uniform(-1.5, 1.5, N), 5 * np.cos(an + .9), 5 * np.sin(an + .9)], 1) * rng.uniform(.5, 1.3, (N, 1))
    particles('flakes', p0, v0, rng.uniform(7 / 30, 23 / 30, N), np.full(N, 1.3), rng.uniform(.03, .09, N), fl, g=6, loop=False, spin=14)
    # dilimler
    cm = chip_mat()
    n = 17
    xs = np.linspace(-.64, .64, n)
    for i, x in enumerate(xs):
        r0 = .50 * math.sqrt(max(1 - (x / .74) ** 2, .06)) / .36
        c = obj(f'c{i}', chip_mesh(100 + i, key=True), cm)
        d1 = curve01(fr, cut, cut + 14 + i * .3)
        burst = np.clip((fr - 54 - rng.uniform(0, 3)) / 30, 0, None)
        ang, rad = rng.uniform(0, 6.28), rng.uniform(1.0, 2.4)
        dirv = np.array([math.cos(ang) * rad * .75, -rng.uniform(1.0, 4.2), math.sin(ang) * rad * 1.25 + .3])
        px = x * (1 + 1.05 * d1) * (1 - .45 * d1)
        fan = d1 * (i - n / 2 + .5) / n
        pos = np.stack([px + 0 * fr, .25 * np.sin(fan * 5), fan * 3.1], 1)
        e = 1 - np.exp(-2.2 * burst)
        pos = pos + e[:, None] * dirv * 1.05 + np.stack([0 * fr, 0 * fr, -.35 * burst ** 2], 1)
        bake_curves(c, 'location', fr, pos)
        sp = rng.uniform(-3, 3, 3)
        base = np.stack([0 * fr, math.pi / 2 - .75 * d1, d1 * .35 + 0 * fr], 1)
        base[:, 0] = -(fr - cut) * .06 * (fr > cut) * (1 - .6 * d1)
        quat_track(c, fr, base + (e * 1.1 + burst * .45)[:, None] * sp)
        sc = r0 * (1 - d1) + 1.12 * d1
        bake_curves(c, 'scale', fr, np.stack([sc * (1 - .0 * d1)] * 3, 1) * np.array([1, 1, 1]))
        g = curve01(fr, 38 + abs(fan[-1]) * 8, 54 + abs(fan[-1]) * 8)
        prop(c, 'fry', g, fr)
        sk = c.data.shape_keys
        bake_curves(sk, 'key_blocks["Curl"].value', fr, g)
        c.hide_render = True
        c.keyframe_insert('hide_render', frame=1)
        c.hide_render = False
        c.keyframe_insert('hide_render', frame=cut)
    camera([(1, (0, -6.6, .5), (0, 0, .15)), (cut, (.3, -5.2, .35), (0, 0, 0)), (54, (-.4, -6.6, .4), (0, 0, 0)), (F, (0, -7.4, .2), (0, 0, .1), 6.4)], 48, 2.8)


# 2 ------------------------------------------------ hasat: patatesler banda
def shot2():
    F = 150
    s = reset(F)
    world((.22, .48, .95), (.75, .86, 1), 1.0)
    su = bpy.data.lights.new('sun', 'SUN'); su.energy, su.angle, su.color = 6.0, .03, (1, .88, .7)
    link(bpy.data.objects.new('sun', su)).rotation_euler = (math.radians(52), 0, math.radians(38))
    area((3, -6, 3), (0, 0, 0), 4, 150, (1, .9, .75))
    # tarla
    g = NT('soil'); n = g.noise(3, 8, .7)
    g.set(Base_Color=g.ramp(n, (.3, (.09, .045, .02)), (.7, (.26, .14, .065))), Roughness=.95); g.bump(n, .8, .1)
    v, f, nx, ny = [], [], 160, 120
    for j in range(ny):
        for i in range(nx):
            x, y = -48 + 60 * i / nx, -30 + 60 * j / ny
            v.append((x, y, -3.4 + .38 * math.sin(y * 2.4) + .15 * noise.noise((x, y, 0)) + max(0, (-x - 30)) * .12))
    f = [[j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i] for j in range(ny - 1) for i in range(nx - 1)]
    obj('field', mesh_from('field', v, f), g.m)
    leaf = NT('leaf'); leaf.set(Base_Color=leaf.mix(leaf.noise(2), (.05, .2, .02), (.16, .38, .05)), Roughness=.5, Subsurface_Weight=.2)
    rnd = random.Random(5)

    def plant(B, bm):
        for k in range(46):
            a, h, r = rnd.uniform(0, 6.28), rnd.uniform(.2, 1), rnd.uniform(.1, .62)
            m = Matrix.Translation((r * math.cos(a), r * math.sin(a), h * (1 - r * .5))) @ Euler((rnd.uniform(-.9, .9), rnd.uniform(-.9, .9), a)).to_matrix().to_4x4() @ Matrix.Diagonal((.24, .15, .02, 1))
            B.ops.create_icosphere(bm, subdivisions=2, radius=1, matrix=m)
    pls = [bm_mesh('plant', plant, True) for _ in range(4)]
    for j in range(-9, 10):
        y = (2 * math.pi * j + math.pi / 2) / 2.4
        for i in range(30):
            x = -7 - i * 1.15 + rnd.uniform(-.2, .2)
            if abs(y) < 1.8 and x > -13:
                continue
            obj('pl', pls[rnd.randrange(4)], leaf.m, (x, y + rnd.uniform(-.15, .15), -3.1 + max(0, (-x - 30)) * .12), (0, 0, rnd.uniform(0, 6)), rnd.uniform(.9, 1.5))
    for k in range(34):  # uzak agaclar
        obj('tree', pls[k % 4], leaf.m, (-47 + rnd.uniform(-2, 2), -28 + k * 1.7, -1.5), (0, 0, k), rnd.uniform(3, 6))
    # makine
    yel = plain('yel', (.95, .42, .02), .3, Coat_Weight=.6)
    st = steel('galv', .5, (.5, .5, .5))
    rub = plain('rub', (.035, .037, .04), .6)
    sp = 1.9
    warm = 62
    belt(0, 2.7, speed=sp, frames=F, mat=rub, cleat=1.1, railmat=yel, x0=0)
    chute = box('chute', (4.6, 2.5, .1), (-5.1, 0, 2.05), st, .02, (0, math.radians(33), 0))
    for sg in (-1, 1):
        box('cs', (4.8, .1, 1.1), (-5.1, sg * 1.3, 2.4), yel, .03, (0, math.radians(33), 0))
    # sim
    rb_world(16, 20, F + warm + 5)
    phys = []
    pb = box('pb', (90, 2.7, .3), (-20, 0, -.15), None, 0); rb(pb, 'PASSIVE', 'BOX', fric=1.0, anim=True)
    fr = np.arange(0, F + warm + 5)
    bake_curves(pb, 'location', fr, np.stack([-20 + fr / 30 * sp, 0 * fr, -.15 + 0 * fr], 1))
    phys.append(pb)
    for sg in (-1, 1):
        w = box('pw', (60, .3, 14), (0, sg * 1.45, 6.5), None, 0); rb(w, 'PASSIVE', 'BOX', fric=.2); phys.append(w)
    bw = box('pbk', (.3, 4, 30), (-7.3, 0, 14), None, 0); rb(bw, 'PASSIVE', 'BOX'); phys.append(bw)
    fw = box('pfr', (.3, 4, 26), (-4.6, 0, 17), None, 0); rb(fw, 'PASSIVE', 'BOX'); phys.append(fw)
    rb(chute, 'PASSIVE', 'BOX', fric=.25)
    pm = potato_mat()
    ms = [potato_mesh(i) for i in range(7)]
    P = []
    for k in range(230):
        q = obj('p', ms[k % 7], pm, (rnd.uniform(-6.6, -5.3), rnd.uniform(-.8, .8), 4.6 + k * .24), [rnd.uniform(0, 6) for _ in range(3)], rnd.uniform(.85, 1.15))
        prop(q, 'mud', rnd.uniform(.25, .62))
        rb(q, fric=.65, rest=.1, mass=1); P.append(q)
    rb_bake(P, F, start=warm)
    for o in phys:
        bpy.data.objects.remove(o)
    cr = ball('crumb', g.m, 1)
    rng = np.random.default_rng(2); N = 500
    particles('crumbs', np.stack([rng.uniform(-3.6, -2.6, N), rng.uniform(-1.1, 1.1, N), rng.uniform(.5, 1.3, N)], 1),
              np.stack([rng.uniform(.3, 2.6, N), rng.uniform(-.6, .6, N), rng.uniform(-.2, 1.6, N)], 1), rng.uniform(0, 1, N), rng.uniform(.35, .6, N), rng.uniform(.008, .035, N), cr, spin=6)
    camera([(1, (6.6, -2.6, 2.7), (-.4, .1, .55), 5.5), (F, (4.7, -1.7, 1.75), (-1.0, .05, .7), 4.6)], 40, 2.2)


# 3 ------------------------------------------------ yikama
def shot3():
    F = 150
    reset(F)
    world((.55, .75, .9), (.10, .2, .3), .5)
    factory(wall=(.03, .17, .27), floor=(.07, .12, .16), y=12, seed=3)
    area((-3, -3, 7), (0, 0, 0), 3, 700, (.92, .97, 1))
    area((-7, 3, 4), (0, 0, 0), 2, 900, (.7, .88, 1), 5)
    area((5, 4, 5), (0, 0, 0), 3, 500, (1, .85, .65))
    st = steel()
    W = 3.2
    for sg in (-1, 1):
        box('side', (30, .12, 1.9), (-6, sg * (W / 2 + .06), -.55), st, .03)
        tube('lip', [(-22, sg * (W / 2 + .06), .42), (9, sg * (W / 2 + .06), .42)], .09, st)
    box('bottom', (30, W, .1), (-6, 0, -1.5), plain('bot', (.12, .42, .52), .35), 0)
    # su
    nx, ny = 420, 90
    v = [(-16 + 22 * i / (nx - 1), -W / 2 + W * j / (ny - 1), 0) for j in range(ny) for i in range(nx)]
    f = [[j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i] for j in range(ny - 1) for i in range(nx - 1)]
    wt = NT('water')
    wt.set(Base_Color=(.25, .66, .8), Roughness=.03, IOR=1.3, Transmission_Weight=.62)
    wa = obj('water', mesh_from('water', v, f), wt.m)
    fr = np.arange(0, F + 2)
    for k, (sz, stg, vx, vz) in enumerate(((.55, .16, .9, .8), (.2, .07, -.4, 1.6), (.09, .025, .3, 2.2))):
        tx = bpy.data.textures.new(f'w{k}', 'CLOUDS'); tx.noise_scale, tx.noise_depth = sz, 2
        e = link(bpy.data.objects.new(f'we{k}', None))
        bake_curves(e, 'location', fr, np.stack([fr / 30 * vx, 0 * fr, fr / 30 * vz], 1))
        d = wa.modifiers.new('d', 'DISPLACE'); d.texture, d.strength, d.mid_level = tx, stg, .5
        d.texture_coords, d.texture_coords_object = 'OBJECT', e
    # patatesler: akintiyla kayar, jetlerin altinda temizlenir
    pm = potato_mat(); ms = [potato_mesh(20 + i) for i in range(7)]
    rnd = random.Random(8); sp = 1.35
    jx = (-1.2, .5)
    for i in range(15):
        for j in range(3):
            x0 = 4.6 - i * 1.17 + (j % 2) * .55 + rnd.uniform(-.08, .08)
            y0 = (j - 1) * .98 + rnd.uniform(-.08, .08)
            x = x0 + fr / 30 * sp - 2.4
            ph = rnd.uniform(0, 6)
            q = obj('p', ms[(i * 3 + j) % 7], pm, scale=rnd.uniform(.88, 1.05))
            hit = np.exp(-((x + .4) / 1.1) ** 2)
            z = .07 + .07 * np.sin(fr * .16 + ph) + hit * .05 * np.sin(fr * .9 + ph)
            bake_curves(q, 'location', fr, np.stack([x, y0 + .05 * np.sin(fr * .07 + ph), z], 1))
            w = rnd.uniform(.6, 1.3)
            quat_track(q, fr, np.stack([ph + x * w, .25 * np.sin(fr * .08 + ph), ph * .3 + .25 * np.sin(fr * .05 + ph)], 1))
            prop(q, 'mud', .8 * (1 - curve01(x, -1.7, .9)), fr)
            prop(q, 'wet', .9)
    # boru + nozullar + jetler
    br = plain('brass', (.9, .55, .2), .25, 1.0)
    dr = ball('drop', glass_mat('dropm', (.93, .98, 1), 1.33), 2)
    rng = np.random.default_rng(1)
    for x in jx:
        tube('man', [(x, -4, 3.0), (x, 4, 3.0)], .13, st)
        for y in (-1.05, -.35, .35, 1.05):
            cyl('noz', .06, .34, (x, y, 2.76), br, r2=.12)
            cyl('nut', .13, .12, (x, y, 2.9), br, seg=6)
    P0, V0, S = [], [], []
    for x in jx:
        for y in (-1.05, -.35, .35, 1.05):
            n = 420
            P0.append(np.tile([x, y, 2.6], (n, 1)) + rng.normal(0, .015, (n, 3)))
            a, r = rng.uniform(0, 6.28, n), np.sqrt(rng.uniform(0, 1, n)) * 1.15
            V0.append(np.stack([r * np.cos(a), r * np.sin(a), rng.uniform(-8, -6.6, n)], 1)); S.append(rng.uniform(.009, .026, n))
    P0, V0, S = map(np.concatenate, (P0, V0, S))
    N = len(P0)
    particles('jets', P0, V0, rng.uniform(0, .34, N), np.full(N, .325), S, dr, g=4)
    N = 1500  # sicrama
    cx = rng.choice(jx, N) + rng.normal(0, .3, N); cy = rng.choice((-1.05, -.35, .35, 1.05), N) + rng.normal(0, .22, N)
    a, r = rng.uniform(0, 6.28, N), rng.uniform(.2, 1.7, N)
    vz = rng.uniform(1.0, 3.9, N)
    particles('splash', np.stack([cx, cy, np.full(N, .12)], 1), np.stack([r * np.cos(a), r * np.sin(a), vz], 1), rng.uniform(0, 1, N), 2 * vz / 9.8 + .06, rng.uniform(.008, .034, N) , dr)
    N = 1600  # kopuk
    bub = ball('bub', plain('foam', (.95, .98, 1), .15, Transmission_Weight=.4), 2)
    particles('foam', np.stack([rng.uniform(-3, 4, N), rng.uniform(-1.5, 1.5, N), rng.uniform(.0, .06, N)], 1), np.stack([np.full(N, sp), 0 * rng.uniform(0, 1, N), 0 * rng.uniform(0, 1, N)], 1), rng.uniform(0, 2, N), rng.uniform(.6, 1.6, N), rng.uniform(.006, .02, N), bub, g=0)
    camera([(1, (5.4, -2.5, 2.5), (-.6, 0, .55), 5.4), (F, (4.1, -2.0, 1.55), (-.4, 0, .6), 4.3)], 42, 2.4)


# 4 ------------------------------------------------ soyma
def shot4():
    F = 135
    reset(F, exposure=-.3)
    world((.6, .85, .8), (.05, .16, .15), .5)
    factory(wall=(.02, .24, .21), floor=(.06, .13, .12), y=12, seed=6)
    area((-3, -3.5, 6), (0, 0, 0), 2.5, 700, (1, .97, .92))
    area((-6, 4, 3), (0, 0, 0), 2, 800, (.75, 1, .92), 4)
    area((5, 3, 5), (0, 0, 0), 2.5, 500, (1, .82, .6))
    st = steel(); fr = np.arange(0, F + 2)
    ab = NT('abr'); an = ab.noise(38, 3, .8)
    ab.set(Base_Color=ab.ramp(an, (.35, (.12, .125, .13)), (.7, (.42, .43, .44))), Roughness=.75, Metallic=.3); ab.bump(an, 1.0, .05)
    r, pitch, sp = .40, .98, 15.0
    ys = [(k - 2) * pitch for k in range(5)]
    for k, y in enumerate(ys):
        c = cyl('roller', r, 24, (-5, y, 0), ab.m, (0, math.pi / 2, 0), 48)
        c.rotation_mode = 'ZYX'
        bake_curves(c, 'rotation_euler', fr, np.stack([0 * fr, 0 * fr + math.pi / 2, fr / 30 * sp * .7], 1))
        hx = [(r * 1.0 * math.cos(q * .35 + k), r * 1.0 * math.sin(q * .35 + k), -12 + q * .09) for q in range(267)]
        sprl = tube('spiral', hx, .035, plain('orange2', (1, .35, .03), .4)); sprl.parent = c
        for x in (3.7,):
            cyl('cap', r * .92, .3, (7.1, y, 0), st, (0, math.pi / 2, 0), 48, .03)
    for sg in (-1, 1):
        box('side', (26, .12, 1.5), (-5, sg * (2 * pitch + .55), .0), plain('orange', (1, .33, .02), .3, Coat_Weight=.6), .03)
    pm = potato_mat(); ms = [potato_mesh(40 + i) for i in range(8)]
    rnd = random.Random(3)
    h = math.sqrt((r + .39) ** 2 - (pitch / 2) ** 2)
    pot = []
    for lane in range(4):
        y = (ys[lane] + ys[lane + 1]) / 2
        for i in range(9):
            x = 4.5 - i * 1.62 - (lane % 2) * .6 + rnd.uniform(-.1, .1) + fr / 30 * .32
            ph, wb = rnd.uniform(0, 6), rnd.uniform(.9, 1.1)
            q = obj('p', ms[(i * 3 + lane) % 8], pm, scale=rnd.uniform(.96, 1.05))
            an_ = ph - fr / 30 * sp * .62 * wb
            z = h + .022 * np.sin(2 * an_) + .012 * np.sin(fr * 1.3 + ph)
            bake_curves(q, 'location', fr, np.stack([x, y + .015 * np.sin(fr * .9 + ph), z], 1))
            quat_track(q, fr, np.stack([an_, .04 * np.sin(fr * .5 + ph), .05 * np.sin(fr * .31 + ph)], 1))
            d = rnd.uniform(0, 26)
            prop(q, 'peel', 1.02 * curve01(fr, 8 + d, 84 + d), fr); prop(q, 'mud', .05); prop(q, 'wet', .75)
            pot.append((x[0], y))
    fl = hidden(obj('flake', chip_mesh(91, R=1, th=.05, rings=4, seg=12), plain('flake', (.45, .25, .1), .6)))
    rng = np.random.default_rng(4); N = 1100
    pi = np.array(pot)[rng.integers(0, len(pot), N)]
    particles('flakes', np.stack([pi[:, 0] + rng.uniform(-.4, .9, N), pi[:, 1] + rng.uniform(-.3, .3, N), np.full(N, h + .25)], 1),
              np.stack([rng.uniform(-.8, .8, N), rng.uniform(-1.3, 1.3, N), rng.uniform(1.2, 3.8, N)], 1), rng.uniform(.1, 3.9, N), rng.uniform(.4, .75, N), rng.uniform(.02, .065, N), fl, loop=False, spin=14)
    dr = ball('drop', glass_mat('dropm', (.95, .99, 1)), 2); N = 900
    particles('mist', np.stack([rng.uniform(-4, 4, N), rng.uniform(-2, 2, N), np.full(N, h + .2)], 1),
              np.stack([rng.uniform(-.7, .7, N), rng.uniform(-1.2, 1.2, N), rng.uniform(1, 3.2, N)], 1), rng.uniform(0, 1, N), rng.uniform(.3, .6, N), rng.uniform(.006, .018, N), dr)
    camera([(1, (4.5, -2.7, 3.2), (.1, 0, .45), 4.9), (F, (3.3, -1.5, 2.2), (-.3, .1, .55), 3.9)], 42, 2.6)
