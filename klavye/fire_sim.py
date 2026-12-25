"""Somine atesi: Mantaflow simulasyonu -> Cycles ile saydam PNG dizisi (klavye/build/fire/####.png)
kullanim: python fire_sim.py bake|render [res] [start end]"""
import bpy, sys, os, math, random, glob
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(HERE, "build")
if "--" in sys.argv: sys.argv = sys.argv[sys.argv.index("--"):]
mode = sys.argv[1]; RES = int(sys.argv[2]) if len(sys.argv) > 2 else 112
PRE = 40; END = 480 + PRE
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; S.frame_start = 1; S.frame_end = END; S.render.fps = 24
random.seed(4)
def link(o): S.collection.objects.link(o); return o
if mode == "bake":
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, .60)); dom = bpy.context.object
    dom.scale = (1.0, .5, 1.25); bpy.ops.object.transform_apply(location=False, scale=True)
    tex = bpy.data.textures.new("n", "CLOUDS"); tex.noise_scale = .12; tex.contrast = 2.4
    def flow(loc, rot, r, l, fuel, seed):
        bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=l, location=loc, rotation=rot, vertices=16); o = bpy.context.object
        m = o.modifiers.new("f", "FLUID"); m.fluid_type = "FLOW"; f = m.flow_settings
        f.flow_type = "FIRE"; f.flow_behavior = "INFLOW"; f.fuel_amount = fuel; f.surface_distance = .6
        f.use_initial_velocity = True; f.velocity_normal = .15
        f.use_texture = True; f.noise_texture = tex; f.texture_size = .35
        for k in range(0, END + 24, 24):          # kaynagin yanma deseni zamanla kayar
            f.texture_offset = seed + k * .035; f.keyframe_insert("texture_offset", frame=k)
            f.fuel_amount = fuel * random.uniform(.75, 1.2); f.keyframe_insert("fuel_amount", frame=k)
        return o
    h = math.pi / 2
    flow((-.10, .02, .06), (0, h, .15), .045, .40, 1.0, 0)
    flow((.12, -.03, .07), (0, h, -.25), .045, .36, .95, 7)
    flow((.0, .06, .12), (0, h, .5), .035, .28, .9, 13)
    dm = dom.modifiers.new("f", "FLUID"); dm.fluid_type = "DOMAIN"; d = dm.domain_settings
    d.domain_type = "GAS"; d.resolution_max = RES; d.use_adaptive_domain = False
    d.cache_directory = os.path.join(B, "fire_cache"); d.cache_type = "ALL"; d.cache_frame_start = 1; d.cache_frame_end = END
    d.cache_data_format = "OPENVDB"
    d.burning_rate = .85; d.flame_smoke = .15; d.flame_vorticity = .35; d.flame_ignition = 1.5; d.flame_max_temp = 2.6
    d.vorticity = .12; d.alpha = .6; d.beta = 1.0; d.use_dissolve_smoke = True; d.dissolve_speed = 12
    d.time_scale = .8; d.use_adaptive_timesteps = True; d.timesteps_max = 3; d.cfl_condition = 3
    for a in ("top", "bottom", "left", "right", "front", "back"): setattr(d, "use_collision_border_" + a, a == "bottom")
    with bpy.context.temp_override(object=dom, active_object=dom, scene=S): print(bpy.ops.fluid.bake_all())
    sys.exit()
# ---- render
h = math.pi / 2
mat = bpy.data.materials.new("fire"); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
N = nt.nodes.new; L = nt.links.new
out = N("ShaderNodeOutputMaterial"); em = N("ShaderNodeEmission"); at = N("ShaderNodeAttribute"); at.attribute_name = "flame"
ab = N("ShaderNodeVolumeAbsorption"); add = N("ShaderNodeAddShader")
cr = N("ShaderNodeValToRGB"); e = cr.color_ramp.elements
e[0].position = 0; e[0].color = (.9, .06, .004, 1); e[1].position = 1; e[1].color = (1, .62, .22, 1)
x = e.new(.25); x.color = (1, .16, .012, 1); x = e.new(.6); x.color = (1, .36, .06, 1)
mr = N("ShaderNodeMapRange"); mr.inputs[1].default_value = .04; mr.inputs[2].default_value = 1.0
pw = N("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 1.5
mu = N("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = 42
mb = N("ShaderNodeMath"); mb.operation = "MULTIPLY"; mb.inputs[1].default_value = 16
L(at.outputs["Fac"], cr.inputs[0]); L(at.outputs["Fac"], mr.inputs[0]); L(mr.outputs[0], pw.inputs[0]); L(pw.outputs[0], mu.inputs[0])
L(cr.outputs[0], em.inputs[0]); L(mu.outputs[0], em.inputs[1]); L(pw.outputs[0], mb.inputs[0]); L(mb.outputs[0], ab.inputs["Density"])
ab.inputs["Color"].default_value = (0, 0, 0, 1)
L(em.outputs[0], add.inputs[0]); L(ab.outputs[0], add.inputs[1]); L(add.outputs[0], out.inputs["Volume"])
VDB = sorted(glob.glob(os.path.join(B, "fire_cache", "data", "*.vdb")))
def load(f):
    for o in [o for o in S.objects if o.type == "VOLUME"]: v = o.data; bpy.data.objects.remove(o); bpy.data.volumes.remove(v)
    v = bpy.data.volumes.new("v"); v.filepath = VDB[f - 1]; v.materials.append(mat); o = link(bpy.data.objects.new("v", v)); return o
cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; cam.ortho_scale = 1.25; co = link(bpy.data.objects.new("c", cam))
co.location = (0, -3, .60); co.rotation_euler = (h, 0, 0); S.camera = co
r = S.render; r.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = 12; S.cycles.use_denoising = False
S.cycles.max_bounces = 0; S.cycles.volume_step_rate = 1.0
r.resolution_x = 512; r.resolution_y = 640; r.film_transparent = True; S.view_settings.view_transform = "Standard"
r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA"
a, z = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (1, 480)
os.makedirs(os.path.join(B, "fire"), exist_ok=True)
for f in range(a, z + 1):
    p = os.path.join(B, "fire", f"{f:04d}.png")
    if os.path.exists(p): continue
    load(f + PRE); r.filepath = p; bpy.ops.render.render(write_still=True)
