"""Cips videosu icin ortak Blender yardimcilari. 1 birim ~ 10 cm."""
import bpy, math, random
import numpy as np
from mathutils import Vector, Matrix, Euler, noise

FPS = 30
RES = (1440, 2560)


# ---------------------------------------------------------------- sahne
def reset(frames, look='Medium High Contrast', exposure=0.0, view='Khronos PBR Neutral'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import addon_utils
    addon_utils.enable('cycles', default_set=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.render.fps = FPS
    s.frame_start, s.frame_end = 1, frames
    s.render.resolution_x, s.render.resolution_y = RES
    s.render.use_motion_blur = True
    s.render.motion_blur_shutter = 0.45
    s.view_settings.view_transform = view
    try:
        s.view_settings.look = look
    except TypeError as e:
        print('look', e)
    s.view_settings.exposure = exposure
    c = s.cycles
    c.samples = 64
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.03
    c.use_denoising = True
    c.max_bounces = 8
    c.diffuse_bounces = 3
    c.glossy_bounces = 4
    c.transmission_bounces = 6
    c.transparent_max_bounces = 24
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect = 4.0
    c.blur_glossy = 1.0
    s.render.use_persistent_data = True
    return s


def link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


def obj(name, mesh, mat=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    o = link(bpy.data.objects.new(name, mesh))
    o.location, o.rotation_euler = loc, rot
    o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    if mat is not None and hasattr(mesh, 'materials') and not mesh.materials:
        mesh.materials.append(mat)
    return o


def world(top, bottom, strength=1.0):
    w = bpy.data.worlds.new('W')
    bpy.context.scene.world = w
    nt = w.node_tree
    n, l = nt.nodes, nt.links
    bg = n.get('Background') or n.new('ShaderNodeBackground')
    out = n.get('World Output') or n.new('ShaderNodeOutputWorld')
    l.new(bg.outputs[0], out.inputs[0])
    tc = n.new('ShaderNodeTexCoord')
    sep = n.new('ShaderNodeSeparateXYZ')
    r = n.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].position = 0.42
    r.color_ramp.elements[1].position = 0.75
    r.color_ramp.elements[0].color = (*bottom, 1)
    r.color_ramp.elements[1].color = (*top, 1)
    m = n.new('ShaderNodeMapRange')
    m.inputs['From Min'].default_value = -1
    l.new(tc.outputs['Generated'], sep.inputs[0])
    l.new(sep.outputs[2], m.inputs[0])
    l.new(m.outputs[0], r.inputs[0])
    l.new(r.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = strength


def area(loc, target, size, power, color=(1, 1, 1), size_y=None, cam=False):
    d = bpy.data.lights.new('A', 'AREA')
    d.energy, d.color, d.size = power, color, size
    if size_y:
        d.shape, d.size_y = 'RECTANGLE', size_y
    o = link(bpy.data.objects.new('A', d))
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    o.visible_camera = cam
    return o


def camera(keys, lens=45, fstop=2.8, shake=0.012, seed=3):
    """keys: [(kare, konum, hedef, netlik_uzakligi|None)] ; yumusak gecisli."""
    s = bpy.context.scene
    d = bpy.data.cameras.new('Cam')
    d.sensor_fit, d.sensor_height, d.lens = 'VERTICAL', 36, lens
    d.dof.use_dof = True
    d.dof.aperture_fstop = fstop
    cam = link(bpy.data.objects.new('Cam', d))
    s.camera = cam
    cam.rotation_mode = 'QUATERNION'
    fr = np.arange(s.frame_start - 1, s.frame_end + 2)
    kf = [k[0] for k in keys]
    from scipy.interpolate import PchipInterpolator as P

    def ip(vals):
        vals = np.array(vals, float)
        if len(kf) == 1:
            return np.repeat(vals[:1], len(fr), 0)
        f = P(kf, vals, axis=0)
        return f(np.clip(fr, kf[0], kf[-1]))
    pos, tgt = ip([k[1] for k in keys]), ip([k[2] for k in keys])
    foc = ip([[k[3] if len(k) > 3 and k[3] else (Vector(k[1]) - Vector(k[2])).length] for k in keys])[:, 0]
    loc, quat, prev = [], [], None
    for i, f in enumerate(fr):
        n1 = noise.noise_vector((f * 0.018, seed, 0)) * shake * 3
        p, t = Vector(pos[i]) + n1, Vector(tgt[i]) + noise.noise_vector((f * 0.02, seed, 9)) * shake * 2
        q = (t - p).to_track_quat('-Z', 'Y')
        if prev and prev.dot(q) < 0:
            q.negate()
        prev = q
        loc.append(p)
        quat.append(q)
    bake_curves(cam, 'location', fr, np.array(loc))
    bake_curves(cam, 'rotation_quaternion', fr, np.array([list(q) for q in quat]))
    bake_curves(d, 'dof.focus_distance', fr, foc[:, None], scalar=True)
    return cam


def bake_curves(idb, path, frames, vals, scalar=False):
    ad = idb.animation_data or idb.animation_data_create()
    if not ad.action:
        ad.action = bpy.data.actions.new(idb.name + '_act')
    vals = np.asarray(vals, float)
    if vals.ndim == 1:
        vals = vals[:, None]
        scalar = True
    for i in range(vals.shape[1]):
        fc = ad.action.fcurve_ensure_for_datablock(idb, path, index=0 if scalar else i)
        n0 = len(fc.keyframe_points)
        fc.keyframe_points.add(len(frames))
        co = np.empty((len(frames), 2), np.float32)
        co[:, 0], co[:, 1] = frames, vals[:, i]
        buf = np.empty((n0 + len(frames)) * 2, np.float32)
        fc.keyframe_points.foreach_get('co', buf)
        buf[n0 * 2:] = co.ravel()
        fc.keyframe_points.foreach_set('co', buf)
        fc.keyframe_points.foreach_set('interpolation', np.ones(n0 + len(frames), np.int32))
        fc.update()


def prop(o, name, value, frames=None):
    """Malzemenin okudugu nesne ozelligi (mud / peel / wet / fry)."""
    if frames is None:
        o[name] = float(value)
    else:
        o[name] = float(value[0])
        bake_curves(o, f'["{name}"]', frames, np.asarray(value, float))


# ---------------------------------------------------------------- malzeme
class NT:
    def __init__(self, name):
        self.m = bpy.data.materials.new(name)
        self.nt = self.m.node_tree
        self.b = self.nt.nodes['Principled BSDF']

    def n(self, t, **kw):
        nd = self.nt.nodes.new(t)
        for k, v in kw.items():
            setattr(nd, k, v)
        return nd

    def l(self, a, b):
        self.nt.links.new(a, b)

    def set(self, **kw):
        for k, v in kw.items():
            i = self.b.inputs[k.replace('_', ' ')]
            if hasattr(v, 'is_linked'):
                self.l(v, i)
            else:
                i.default_value = (*v, 1) if isinstance(v, tuple) and len(v) == 3 and i.type == 'RGBA' else v
        return self

    def noise(self, scale, detail=4, rough=0.55, coord=None, dist=0):
        t = self.n('ShaderNodeTexNoise')
        t.inputs['Scale'].default_value = scale
        t.inputs['Detail'].default_value = detail
        t.inputs['Roughness'].default_value = rough
        t.inputs['Distortion'].default_value = dist
        self.l(coord or self.coord(), t.inputs['Vector'])
        return t.outputs[0]

    def coord(self, kind='Object'):
        if not hasattr(self, '_tc'):
            self._tc = self.n('ShaderNodeTexCoord')
        return self._tc.outputs[kind]

    def ramp(self, fac, *stops):
        r = self.n('ShaderNodeValToRGB')
        e = r.color_ramp.elements
        while len(e) < len(stops):
            e.new(0.5)
        for el, (p, c) in zip(e, stops):
            el.position = p
            el.color = (*c, 1) if isinstance(c, tuple) else (c, c, c, 1)
        self.l(fac, r.inputs[0])
        return r.outputs[0]

    def mix(self, fac, a, b, mode='MIX'):
        m = self.n('ShaderNodeMix', data_type='RGBA', blend_type=mode)
        for v, i in ((fac, m.inputs[0]), (a, m.inputs[6]), (b, m.inputs[7])):
            if hasattr(v, 'is_linked'):
                self.l(v, i)
            else:
                i.default_value = (*v, 1) if isinstance(v, tuple) else v
        return m.outputs[2]

    def math(self, op, a, b=0.0, c=None, clamp=False):
        m = self.n('ShaderNodeMath', operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b) if c is None else (a, b, c)):
            if hasattr(v, 'is_linked'):
                self.l(v, m.inputs[i])
            else:
                m.inputs[i].default_value = v
        return m.outputs[0]

    def attr(self, name, kind='OBJECT'):
        return self.n('ShaderNodeAttribute', attribute_name=name, attribute_type=kind).outputs['Fac']

    def bump(self, h, strength=0.3, dist=0.02):
        b = self.n('ShaderNodeBump')
        b.inputs['Strength'].default_value = strength
        b.inputs['Distance'].default_value = dist
        self.l(h, b.inputs['Height'])
        self.l(b.outputs[0], self.b.inputs['Normal'])


def plain(name, color, rough=0.5, metal=0.0, **kw):
    t = NT(name)
    t.set(Base_Color=color, Roughness=rough, Metallic=metal)
    for k, v in kw.items():
        t.set(**{k: v})
    return t.m


def emit(name, color, strength):
    t = NT(name)
    t.set(Base_Color=(0, 0, 0), Emission_Color=color, Emission_Strength=strength)
    return t.m


def steel(name='steel', rough=0.28, color=(0.62, 0.64, 0.66), axis=0):
    t = NT(name)
    mp = t.n('ShaderNodeMapping')
    sc = [90, 90, 90]
    sc[axis] = 1.5
    mp.inputs['Scale'].default_value = sc
    t.l(t.coord(), mp.inputs[0])
    n = t.noise(1.0, 3, coord=mp.outputs[0])
    t.set(Base_Color=color, Metallic=1.0)
    t.set(Roughness=t.ramp(n, (0.3, rough * 0.8), (0.7, rough * 1.35)))
    t.bump(n, 0.04, 0.01)
    return t.m


def potato_mat():
    t = NT('potato')
    n1, n2 = t.noise(2.2, 5), t.noise(14, 6, 0.65)
    skin = t.ramp(n1, (0.3, (0.36, 0.19, 0.075)), (0.5, (0.52, 0.31, 0.13)), (0.72, (0.66, 0.44, 0.2)))
    skin = t.mix(t.ramp(n2, (0.35, 0.55), (0.6, 0.0)), skin, (0.24, 0.12, 0.05))
    vor = t.n('ShaderNodeTexVoronoi')
    vor.inputs['Scale'].default_value = 11
    t.l(t.coord(), vor.inputs['Vector'])
    spots = t.ramp(vor.outputs['Distance'], (0.05, 1.0), (0.14, 0.0))
    skin = t.mix(t.math('MULTIPLY', spots, 0.75), skin, (0.16, 0.08, 0.035))
    # camur
    mud, mn = t.attr('mud'), t.noise(3.1, 8, 0.7)
    mf = t.math('SUBTRACT', t.math('MULTIPLY', mud, 1.15), mn)
    mf = t.math('MULTIPLY', t.math('ADD', mf, 0.12), 7.0, clamp=True)
    skin = t.mix(mf, skin, t.ramp(n2, (0.3, (0.055, 0.028, 0.013)), (0.7, (0.15, 0.085, 0.045))))
    # soyulma
    flesh = t.mix(t.noise(3, 3), (0.86, 0.62, 0.21), (0.93, 0.75, 0.36))
    pn = t.noise(2.4, 5, 0.6)
    pf = t.math('SUBTRACT', t.math('MULTIPLY', t.attr('peel'), 1.3), pn)
    pf = t.math('MULTIPLY', t.math('ADD', pf, -0.1), 14.0, clamp=True)
    t.set(Base_Color=t.mix(pf, skin, flesh))
    wet = t.attr('wet')
    r = t.math('SUBTRACT', 0.72, t.math('MULTIPLY', wet, 0.45))
    t.set(Roughness=t.math('ADD', r, t.math('MULTIPLY', pf, -0.22), clamp=True))
    t.set(Coat_Weight=t.math('MULTIPLY', wet, 0.8), Coat_Roughness=0.08)
    t.set(Subsurface_Weight=t.math('MULTIPLY', pf, 0.25), Subsurface_Radius=(0.12, 0.08, 0.03), Subsurface_Scale=0.6)
    h = t.math('ADD', t.math('MULTIPLY', n2, t.math('SUBTRACT', 1.0, t.math('MULTIPLY', pf, 0.75))),
               t.math('MULTIPLY', mf, t.math('MULTIPLY', mn, 1.5)))
    t.bump(h, 0.55, 0.03)
    return t.m


def chip_mat(name='chip', seasoning=0.0):
    """fry: 0 cig dilim -> 1 altin cips (nesne ozelligi). 'rad' = kenara uzaklik."""
    t = NT(name)
    rad = t.attr('rad', 'GEOMETRY')
    oi = t.n('ShaderNodeObjectInfo')
    co = t.n('ShaderNodeVectorMath', operation='ADD')
    t.l(t.coord(), co.inputs[0])
    sc = t.n('ShaderNodeVectorMath', operation='SCALE')
    sc.inputs[0].default_value = (13, 7, 5)
    t.l(oi.outputs['Random'], sc.inputs['Scale'])
    t.l(sc.outputs[0], co.inputs[1])
    C = co.outputs[0]
    n1, n2 = t.noise(4.5, 5, coord=C), t.noise(26, 4, coord=C)
    fry = t.attr('fry')
    raw = t.mix(t.ramp(rad, (0.8, 0.0), (0.93, 1.0)), (0.88, 0.71, 0.33), (0.93, 0.8, 0.5))
    gold = t.ramp(n1, (0.3, (0.78, 0.36, 0.055)), (0.5, (0.9, 0.52, 0.1)), (0.72, (0.96, 0.67, 0.2)))
    edge = t.math('MULTIPLY', t.ramp(rad, (0.7, 0.0), (1.0, 1.0)), t.ramp(n1, (0.35, 1.0), (0.65, 0.25)))
    gold = t.mix(edge, gold, (0.46, 0.15, 0.022))
    gold = t.mix(t.ramp(n2, (0.62, 0.0), (0.75, 0.55)), gold, (0.62, 0.25, 0.04))
    col = t.mix(fry, raw, gold)
    if seasoning:
        sp = t.noise(60, 2, coord=C)
        col = t.mix(t.math('MULTIPLY', t.ramp(sp, (0.6, 0.0), (0.66, 1.0)), t.attr('spice')), col, (0.5, 0.07, 0.015))
    t.set(Base_Color=col)
    t.set(Roughness=t.math('ADD', 0.3, t.math('MULTIPLY', n2, 0.25)))
    t.set(Subsurface_Weight=0.3, Subsurface_Radius=(0.1, 0.055, 0.015), Subsurface_Scale=0.35)
    t.set(Coat_Weight=0.25, Coat_Roughness=0.2)
    v = t.n('ShaderNodeTexVoronoi', feature='SMOOTH_F1')
    v.inputs['Scale'].default_value = 9
    t.l(C, v.inputs['Vector'])
    bl = t.math('MULTIPLY', t.ramp(v.outputs['Distance'], (0.12, 1.0), (0.4, 0.0)), fry)
    t.bump(t.math('ADD', t.math('MULTIPLY', bl, 1.0), t.math('MULTIPLY', n2, 0.3)), 0.5, 0.03)
    return t.m


def glass_mat(name, color=(1, 1, 1), ior=1.33, rough=0.0):
    t = NT(name)
    t.set(Base_Color=color, Roughness=rough, IOR=ior, Transmission_Weight=1.0)
    return t.m


def film_mat(name, color, alpha, rough=0.04):
    """Isigi engellemeyen ucuz saydam malzeme (boru, kabarcik)."""
    t = NT(name)
    lw = t.n('ShaderNodeLayerWeight')
    lw.inputs[0].default_value = 0.35
    t.set(Base_Color=color, Roughness=rough, Alpha=t.math('ADD', alpha, t.math('MULTIPLY', t.math('POWER', lw.outputs['Facing'], 2.0), 0.55), clamp=True))
    return t.m


# ---------------------------------------------------------------- geometri
def mesh_from(name, v, f, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(x) for x in v], [], f)
    me.update()
    if smooth:
        me.shade_smooth()
    return me


def bm_mesh(name, fn, smooth=False):
    import bmesh
    bm = bmesh.new()
    fn(bmesh, bm)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        me.shade_smooth()
    return me


def box(name, size, loc, mat, bevel=0.03, rot=(0, 0, 0)):
    me = bm_mesh(name, lambda B, bm: B.ops.create_cube(bm, size=1))
    for v in me.vertices:
        v.co = Vector(v.co) * Vector(size)
    o = obj(name, me, mat, loc, rot)
    if bevel:
        b = o.modifiers.new('b', 'BEVEL')
        b.width, b.segments = bevel, 3
        me.shade_smooth()
        b.harden_normals = True
    return o


def cyl(name, r, h, loc, mat, rot=(0, 0, 0), seg=64, bevel=0.0, r2=None, caps=True):
    me = bm_mesh(name, lambda B, bm: B.ops.create_cone(bm, cap_ends=caps, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h))
    me.shade_smooth()
    o = obj(name, me, mat, loc, rot)
    if bevel:
        b = o.modifiers.new('b', 'BEVEL')
        b.width, b.segments = bevel, 3
        b.harden_normals = True
    else:
        me.set_sharp_from_angle(angle=0.7)
    return o


def tube(name, pts, r, mat, bez=False):
    c = bpy.data.curves.new(name, 'CURVE')
    c.dimensions, c.bevel_depth, c.bevel_resolution = '3D', r, 6
    s = c.splines.new('NURBS' if bez else 'POLY')
    s.points.add(len(pts) - 1)
    for p, q in zip(s.points, pts):
        p.co = (*q, 1)
    if bez:
        s.use_endpoint_u, s.order_u = True, 3
    c.use_fill_caps = True
    return obj(name, c, mat) if not c.materials.append(mat) else None


def potato_mesh(seed, sub=5):
    rnd = random.Random(seed)
    me = bm_mesh(f'potato{seed}', lambda B, bm: B.ops.create_icosphere(bm, subdivisions=sub, radius=1), True)
    ax = Vector((rnd.uniform(.50, .62), rnd.uniform(.37, .43), rnd.uniform(.34, .40)))
    off = Vector((seed * 7.3, seed * 3.1, seed * 1.7))
    eyes = [Vector([rnd.gauss(0, 1) for _ in range(3)]).normalized() for _ in range(7)]
    for v in me.vertices:
        d = v.co.normalized()
        k = 1 + 0.17 * noise.noise(d * 1.1 + off) + 0.05 * noise.noise(d * 3 + off) + 0.012 * noise.noise(d * 9 + off)
        for e in eyes:
            a = (d - e).length
            if a < 0.22:
                k -= 0.045 * (1 - (a / 0.22) ** 2) ** 2
        v.co = Vector((d.x * ax.x, d.y * ax.y, d.z * ax.z)) * k
    me.shade_smooth()
    return me


def chip_mesh(seed, curl=True, key=False, R=0.36, th=0.022, rings=13, seg=52):
    rnd = random.Random(seed)
    ex, off = rnd.uniform(0.84, 1.0), seed * 5.7
    a, b = rnd.uniform(0.35, 0.8) * rnd.choice((1, 1, -0.7)), rnd.uniform(0.1, 0.45)
    ang = rnd.uniform(0, math.pi)
    flat, curled, rad = [], [], []
    for side in (1, -1):
        for i in range(rings + 1):
            r = i / rings
            for j in range(seg):
                t = 2 * math.pi * j / seg
                R2 = R * (1 + 0.05 * noise.noise((math.cos(t) * 1.3 + off, math.sin(t) * 1.3, 0)))
                x, y = R2 * r * math.cos(t), R2 * ex * r * math.sin(t)
                tt = th * 0.5 * (1 if r < 0.97 else 0.55)
                flat.append((x, y, side * tt))
                u, w = (x * math.cos(ang) + y * math.sin(ang)) / R, (-x * math.sin(ang) + y * math.cos(ang)) / R
                z = R * (a * 0.55 * u * u - b * 0.6 * w * w)
                z += R * 0.16 * noise.noise((x * 5 + off, y * 5, 1)) * (0.3 + r) + R * 0.05 * noise.noise((x * 14 + off, y * 14, 4))
                sh = 1 - 0.10 * r * r
                curled.append((x * sh, y * sh, z + side * tt))
                rad.append(r)
    f, N = [], (rings + 1) * seg
    for s in (0, 1):
        for i in range(rings):
            for j in range(seg):
                q = [s * N + i * seg + j, s * N + (i + 1) * seg + j, s * N + (i + 1) * seg + (j + 1) % seg, s * N + i * seg + (j + 1) % seg]
                f.append(q if s == 0 else q[::-1])
    for j in range(seg):
        k, k2 = rings * seg + j, rings * seg + (j + 1) % seg
        f.append([k, N + k, N + k2, k2])
    me = mesh_from(f'chip{seed}', curled if curl and not key else flat, f)
    at = me.attributes.new('rad', 'FLOAT', 'POINT')
    at.data.foreach_set('value', rad)
    if key:
        o = bpy.data.objects.new('tmp', me)
        o.shape_key_add(name='Basis')
        k = o.shape_key_add(name='Curl')
        k.data.foreach_set('co', np.array(curled, np.float32).ravel())
        bpy.data.objects.remove(o)
    return me


# ---------------------------------------------------------------- fizik
def rb_world(sub=20, it=20, frames=400, g=None):
    s = bpy.context.scene
    bpy.ops.rigidbody.world_add()
    w = s.rigidbody_world
    w.collection = bpy.data.collections.new('RB')
    w.substeps_per_frame, w.solver_iterations = sub, it
    w.point_cache.frame_start, w.point_cache.frame_end = 1, frames
    if g:
        s.gravity = (0, 0, -g)


def rb(o, kind='ACTIVE', shape='CONVEX_HULL', mass=1.0, fric=0.6, rest=0.15, anim=False, margin=0.005, damp=(0.04, 0.1)):
    w = bpy.context.scene.rigidbody_world
    w.collection.objects.link(o)
    r = o.rigid_body
    r.type, r.collision_shape, r.mass = kind, shape, mass
    r.friction, r.restitution, r.kinematic = fric, rest, anim
    r.linear_damping, r.angular_damping = damp
    r.use_margin, r.collision_margin = True, margin
    if shape == 'MESH':
        r.mesh_source = 'BASE'
    return r


def rb_bake(objs, frames, start=1, stride=1.0):
    """Simulasyonu kos, sonucu dogrudan anahtar karelere yaz. start: videoda 1. kareye denk gelen sim karesi."""
    s = bpy.context.scene
    n = start + frames + 1
    s.rigidbody_world.point_cache.frame_end = n + 2
    rec = {o: ([], []) for o in objs}
    old = (s.frame_start, s.frame_end)
    for f in range(1, n + 1):
        s.frame_set(f)
        if f >= start - 1:
            for o in objs:
                l, q, _ = o.matrix_world.decompose()
                L, Q = rec[o]
                if Q and Q[-1].dot(q) < 0:
                    q.negate()
                L.append(l.copy())
                Q.append(q.copy())
    fr = np.arange(len(rec[objs[0]][0])) + (0 if start > 1 else 1)
    bpy.ops.rigidbody.world_remove()
    for o in objs:
        L, Q = rec[o]
        o.rotation_mode = 'QUATERNION'
        bake_curves(o, 'location', fr, np.array([list(x) for x in L]))
        bake_curves(o, 'rotation_quaternion', fr, np.array([list(x) for x in Q]))
    s.frame_start, s.frame_end = old
    s.frame_set(1)
    return rec, fr


# ---------------------------------------------------------------- parcaciklar (analitik, Geometry Nodes)
def particles(name, p0, v0, t0, life, size, inst, g=9.8, loop=True, spin=0.0, drag=0.0, seed=0, grow=False):
    """konum = p0 + v0*t + g*t^2/2 ; her nokta kendi omruyle dongude."""
    N = len(p0)
    rng = np.random.default_rng(seed)
    me = bpy.data.meshes.new(name)
    me.vertices.add(N)
    me.vertices.foreach_set('co', np.asarray(p0, np.float32).ravel())

    def at(nm, typ, val, key):
        a = me.attributes.new(nm, typ, 'POINT')
        a.data.foreach_set(key, np.asarray(val, np.float32).ravel())
    at('v0', 'FLOAT_VECTOR', v0, 'vector')
    at('t0', 'FLOAT', t0, 'value')
    at('life', 'FLOAT', life, 'value')
    at('sz', 'FLOAT', size, 'value')
    at('r0', 'FLOAT_VECTOR', rng.uniform(0, 6.28, (N, 3)), 'vector')
    at('w0', 'FLOAT_VECTOR', rng.uniform(-spin, spin, (N, 3)), 'vector')
    o = link(bpy.data.objects.new(name, me))
    ng = bpy.data.node_groups.new(name, 'GeometryNodeTree')
    ng.interface.new_socket('G', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('G', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    nn = ng.nodes.new

    def L(a, b):
        ng.links.new(a, b)
    I, Ou = nn('NodeGroupInput'), nn('NodeGroupOutput')

    def A(nm, t):
        a = nn('GeometryNodeInputNamedAttribute')
        a.data_type = t
        a.inputs[0].default_value = nm
        return a.outputs[0]

    def M(op, a, b=0.0, clamp=False):
        m = nn('ShaderNodeMath')
        m.operation, m.use_clamp = op, clamp
        for i, v in enumerate((a, b)):
            if hasattr(v, 'is_linked'):
                L(v, m.inputs[i])
            else:
                m.inputs[i].default_value = v
        return m.outputs[0]

    def V(op, a, b=None, s=None):
        m = nn('ShaderNodeVectorMath')
        m.operation = op
        L(a, m.inputs[0])
        if b is not None:
            L(b, m.inputs[1]) if hasattr(b, 'is_linked') else setattr(m.inputs[1], 'default_value', b)
        if s is not None:
            L(s, m.inputs['Scale']) if hasattr(s, 'is_linked') else setattr(m.inputs['Scale'], 'default_value', s)
        return m.outputs[0]
    st = nn('GeometryNodeInputSceneTime').outputs['Seconds']
    lf = A('life', 'FLOAT')
    age = M('SUBTRACT', st, A('t0', 'FLOAT'))
    if loop:
        age = M('FLOORED_MODULO', age, lf)
    cl = M('MAXIMUM', M('MINIMUM', age, lf), 0.0)
    eff = cl
    if drag:  # (1-exp(-k t))/k
        eff = M('DIVIDE', M('SUBTRACT', 1.0, M('EXPONENT', M('MULTIPLY', cl, -drag))), drag)
    off = V('SCALE', A('v0', 'FLOAT_VECTOR'), s=eff)
    cg = nn('ShaderNodeCombineXYZ')
    L(M('MULTIPLY', M('MULTIPLY', cl, cl), -0.5 * g), cg.inputs[2])
    sp = nn('GeometryNodeSetPosition')
    L(I.outputs[0], sp.inputs[0])
    L(V('ADD', off, cg.outputs[0]), sp.inputs['Offset'])
    a1 = M('MULTIPLY', M('SUBTRACT', age, 0.02), 25.0, True)
    a2 = M('MULTIPLY', M('SUBTRACT', M('SUBTRACT', lf, age), 0.02), 25.0, True)
    sc = M('MULTIPLY', M('MULTIPLY', a1, a2), A('sz', 'FLOAT'))
    if grow:
        sc = M('MULTIPLY', sc, M('POWER', M('DIVIDE', cl, lf), 0.5))
    rot = V('ADD', A('r0', 'FLOAT_VECTOR'), V('SCALE', A('w0', 'FLOAT_VECTOR'), s=cl))
    e2r = nn('FunctionNodeEulerToRotation')
    L(rot, e2r.inputs[0])
    m2p = nn('GeometryNodeMeshToPoints')
    L(sp.outputs[0], m2p.inputs[0])
    io = nn('GeometryNodeInstanceOnPoints')
    oi = nn('GeometryNodeObjectInfo')
    oi.inputs[0].default_value = inst
    oi.inputs['As Instance'].default_value = True
    L(m2p.outputs[0], io.inputs['Points'])
    L(oi.outputs['Geometry'], io.inputs['Instance'])
    L(e2r.outputs[0], io.inputs['Rotation'])
    L(sc, io.inputs['Scale'])
    L(io.outputs[0], Ou.inputs[0])
    o.modifiers.new('GN', 'NODES').node_group = ng
    return o


def hidden(o):
    """Yalnizca ornek kaynagi olan nesne."""
    o.location = (0, 0, -500)
    return o


def ball(name, mat, sub=2, r=1.0):
    return hidden(obj(name, bm_mesh(name, lambda B, bm: B.ops.create_icosphere(bm, subdivisions=sub, radius=r), True), mat))


# ---------------------------------------------------------------- ortam
def factory(wall=(0.05, 0.16, 0.24), floor=(0.10, 0.12, 0.14), accent=(1.0, 0.55, 0.05), y=13, z0=-3.2, lamp=(1, 0.93, 0.82), seed=1, strength=9):
    rnd = random.Random(seed)
    fl = NT('floor')
    n = fl.noise(0.6, 5)
    fl.set(Base_Color=floor, Roughness=fl.ramp(n, (0.35, 0.12), (0.7, 0.32)))
    box('floor', (70, 60, .2), (0, 10, z0 - .1), fl.m, 0)
    wm, st, ac = plain('wall', wall, 0.6), steel('bgsteel', 0.35), plain('accent', accent, 0.35, Coat_Weight=0.5)
    em, em2 = emit('lamp', lamp, strength), emit('win', (0.55, 0.8, 1.0), strength * 0.45)
    box('wall', (70, .3, 40), (0, y + 3, 10), wm, 0)
    for i in range(-5, 6):
        box('col', (.5, .5, 30), (i * 4.2 + 1.7, y + 2, 8), plain('c', tuple(c * 1.6 for c in wall), 0.5) if i == -5 else bpy.data.materials['c'], .05)
        box('win', (2.5, .1, 3.6), (i * 4.2 + 3.8, y + 2.8, 7.5), em2, 0)
    for k in range(4):
        zz = 3.6 + k * 0.75 + rnd.random() * .3
        tube('pipe', [(-30, y + 1.2, zz), (30, y + 1.2, zz)], rnd.choice((.13, .2, .28)), [st, ac][k % 2])
    for i in range(7):  # flu arka plan makineleri
        x = -13 + i * 4.3 + rnd.uniform(-.6, .6)
        h = rnd.uniform(2, 4.6)
        box('mach', (rnd.uniform(1.8, 3), 2, h), (x, y - .5, z0 + h / 2), rnd.choice((st, ac, wm)), .12)
        cyl('tank', rnd.uniform(.6, 1.0), h * .7, (x + .4, y - 1.4, z0 + h * .35), st)
        obj('led', bm_mesh('led', lambda B, bm: B.ops.create_icosphere(bm, subdivisions=2, radius=.09)), emit('ledm', rnd.choice(((0.1, 1, .3), (1, .3, .05), (.1, .6, 1))), 30), (x - .5, y - 1.7, z0 + h * .8))
    for i in range(-2, 3):
        for yy in (2, 8):
            box('lampbox', (2.6, .5, .15), (i * 4.4, yy, 9.5), em, 0)


def belt(z, width, y=0, length=26, x0=0, speed=0.0, frames=0, mat=None, cleat=0.0, gap=0.0, rails=True, railmat=None, start=1):
    """Gorunen konveyor; kaydirmali bant dokusu mesh kaydirilarak yapilir."""
    t = NT('belt')
    t.set(Base_Color=(0.03, 0.10, 0.16), Roughness=0.45)
    parts = []
    L2 = length + 40
    b = box('belt', (L2, width, .08), (x0, y, z - .04), mat or t.m, .01)
    parts.append(b)
    if cleat:
        for i in range(int(L2 / cleat)):
            c = box('cleat', (.05, width * .98, .05), (x0 - L2 / 2 + i * cleat, y, z + .015), mat or t.m, .015)
            parts.append(c)
    if speed:
        fr = np.arange(0, frames + 2)
        for p in parts:
            bake_curves(p, 'location', fr, np.stack([p.location.x + (fr - start) / FPS * speed, np.full(len(fr), p.location.y), np.full(len(fr), p.location.z)], 1))
    if rails:
        s = railmat or steel('rail', .25)
        for sgn in (-1, 1):
            box('rail', (length + 30, .1, .42), (x0, y + sgn * (width / 2 + .08), z + .02), s, .03)
            for i in range(-6, 7):
                cyl('bolt', .05, .03, (x0 + i * 1.6, y + sgn * (width / 2 + .14), z + .02), s, (math.pi / 2, 0, 0), 20, .01)
        for i in range(-3, 4):
            for sgn in (-1, 1):
                box('leg', (.18, .18, 8), (x0 + i * 4.5 + .7, y + sgn * width / 2, z - 4.2), s, .03)
        for i in range(-18, 19):
            cyl('roll', .12, width, (x0 + i * .8, y, z - .21), s, (math.pi / 2, 0, 0), 24)
    return parts
