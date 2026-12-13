"""Shared Blender helpers for the cone snail short: render setup, sky, materials, props, camera moves.
Time is in seconds of the voiceover; F(t) turns it into the global frame number."""
import bpy, math, random, os
from mathutils import Vector

FPS = 30
W, H = int(os.environ.get('RW', 720)), int(os.environ.get('RH', 1280))
SAMPLES = int(os.environ.get('SAMPLES', 32))


def F(t):
    return int(round(t * FPS))


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.device = 'CPU'
    s.cycles.samples = SAMPLES
    s.cycles.use_denoising = True
    s.cycles.denoiser = 'OPENIMAGEDENOISE'
    s.cycles.max_bounces = 4
    s.cycles.diffuse_bounces = 2
    s.cycles.glossy_bounces = 2
    s.cycles.transmission_bounces = 4
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = 0.05
    s.cycles.use_fast_gi = True
    s.render.use_persistent_data = True
    s.cycles.transparent_max_bounces = 8
    s.cycles.caustics_reflective = s.cycles.caustics_refractive = False
    s.render.resolution_x, s.render.resolution_y = W, H
    s.render.fps = FPS
    s.render.image_settings.file_format = 'PNG'
    s.view_settings.view_transform = 'AgX'
    s.view_settings.look = 'AgX - Medium High Contrast'
    s.render.use_motion_blur = True
    s.render.motion_blur_shutter = 0.4
    s.world = bpy.data.worlds.new('W')
    s.world.use_nodes = True
    return s


def sky(elev=25, rot=200, strength=1.0, haze=1.5):
    nt = bpy.context.scene.world.node_tree
    bg = nt.nodes['Background']
    sk = nt.nodes.new('ShaderNodeTexSky')
    sk.sky_type = 'NISHITA'
    sk.sun_elevation = math.radians(elev)
    sk.sun_rotation = math.radians(rot)
    sk.air_density = 1.0
    sk.dust_density = haze
    sk.sun_disc = False
    nt.links.new(sk.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = strength
    return bg


def dark_world(col=(0.005, 0.008, 0.015), strength=1.0):
    bg = bpy.context.scene.world.node_tree.nodes['Background']
    bg.inputs[0].default_value = (*col, 1)
    bg.inputs[1].default_value = strength
    return bg


# ---------------- materials ----------------
def _mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    return m, nt, nt.nodes['Principled BSDF']


def mat_basic(name, col, rough=0.5, metal=0.0, emit=None, emit_str=0.0, alpha=1.0, trans=0.0, ior=1.45, sss=0.0):
    m, nt, p = _mat(name)
    p.inputs['Base Color'].default_value = (*col, 1)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    p.inputs['IOR'].default_value = ior
    p.inputs['Transmission Weight'].default_value = trans
    p.inputs['Subsurface Weight'].default_value = sss
    if emit:
        p.inputs['Emission Color'].default_value = (*emit, 1)
        p.inputs['Emission Strength'].default_value = emit_str
    if alpha < 1:
        p.inputs['Alpha'].default_value = alpha
    return m


def mat_emit(name, col, strength=5.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    e = nt.nodes.new('ShaderNodeEmission')
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    e.inputs[0].default_value = (*col, 1)
    e.inputs[1].default_value = strength
    nt.links.new(e.outputs[0], o.inputs[0])
    return m


def mat_sand(wet=0.0):
    m, nt, p = _mat('sand')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    n1 = nt.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 900; n1.inputs['Detail'].default_value = 4
    n2 = nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 6; n2.inputs['Detail'].default_value = 3
    nt.links.new(tc.outputs['Object'], n1.inputs['Vector']); nt.links.new(tc.outputs['Object'], n2.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (0.36, 0.24, 0.13, 1) if wet else (0.62, 0.46, 0.28, 1)
    ramp.color_ramp.elements[1].color = (0.52, 0.38, 0.22, 1) if wet else (0.82, 0.66, 0.44, 1)
    mix = nt.nodes.new('ShaderNodeMath'); mix.operation = 'MULTIPLY_ADD'
    nt.links.new(n1.outputs['Fac'], mix.inputs[0]); mix.inputs[1].default_value = 0.6
    nt.links.new(n2.outputs['Fac'], mix.inputs[2])
    nt.links.new(mix.outputs[0], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 0.35 if wet else 0.9
    if wet:
        p.inputs['Coat Weight'].default_value = 0.6
        p.inputs['Coat Roughness'].default_value = 0.08
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.35
    nt.links.new(n1.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs[0], p.inputs['Normal'])
    return m


def mat_shell():
    """Conus geographus look: a dense brown net over cream, with pale tent-shaped gaps and two dark bands."""
    m, nt, p = _mat('shell')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    def vor(scale, lo, hi, feat='DISTANCE_TO_EDGE'):
        v = nt.nodes.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = scale; v.feature = feat
        nt.links.new(tc.outputs['Object'], v.inputs['Vector'])
        r = nt.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value = lo; r.inputs[2].default_value = hi
        nt.links.new(v.outputs['Distance'], r.inputs[0])
        return r.outputs[0]
    fine = vor(9, 0.0, 0.12)                 # net lines: 0 on the line
    tents = vor(3.2, 0.18, 0.32, 'F1')       # 1 inside the big pale tents
    brown = (0.36, 0.15, 0.05, 1); cream = (0.93, 0.85, 0.7, 1); dark = (0.07, 0.025, 0.01, 1)
    m1 = nt.nodes.new('ShaderNodeMix'); m1.data_type = 'RGBA'
    nt.links.new(tents, m1.inputs[0]); m1.inputs[6].default_value = cream; m1.inputs[7].default_value = brown
    m2 = nt.nodes.new('ShaderNodeMix'); m2.data_type = 'RGBA'
    nt.links.new(fine, m2.inputs[0]); m2.inputs[6].default_value = dark
    nt.links.new(m1.outputs[2], m2.inputs[7])
    # two darker bands around the body
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sep.inputs[0])
    sn = nt.nodes.new('ShaderNodeMath'); sn.operation = 'SINE'
    m7 = nt.nodes.new('ShaderNodeMath'); m7.operation = 'MULTIPLY'; m7.inputs[1].default_value = 6
    nt.links.new(sep.outputs['Z'], m7.inputs[0]); nt.links.new(m7.outputs[0], sn.inputs[0])
    bandr = nt.nodes.new('ShaderNodeMapRange'); bandr.inputs[1].default_value = 0.4; bandr.inputs[2].default_value = 1.0
    bandr.inputs[3].default_value = 0.0; bandr.inputs[4].default_value = 0.55
    nt.links.new(sn.outputs[0], bandr.inputs[0])
    m3 = nt.nodes.new('ShaderNodeMix'); m3.data_type = 'RGBA'; m3.blend_type = 'MULTIPLY'
    nt.links.new(bandr.outputs[0], m3.inputs[0]); nt.links.new(m2.outputs[2], m3.inputs[6])
    m3.inputs[7].default_value = (0.35, 0.2, 0.12, 1)
    nt.links.new(m3.outputs[2], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 0.18
    p.inputs['Coat Weight'].default_value = 0.6
    p.inputs['Coat Roughness'].default_value = 0.06
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.05
    nt.links.new(fine, bump.inputs['Height'])
    nt.links.new(bump.outputs[0], p.inputs['Normal'])
    return m


def mat_skin(tone=(0.55, 0.33, 0.22)):
    m, nt, p = _mat('skin')
    p.inputs['Base Color'].default_value = (*tone, 1)
    p.inputs['Roughness'].default_value = 0.45
    p.inputs['Subsurface Weight'].default_value = 0.35
    p.inputs['Subsurface Radius'].default_value = (1.0, 0.35, 0.2)
    p.inputs['Subsurface Scale'].default_value = 0.01
    p.inputs['Specular IOR Level'].default_value = 0.45
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 400
    b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = 0.08
    nt.links.new(n.outputs['Fac'], b.inputs['Height']); nt.links.new(b.outputs[0], p.inputs['Normal'])
    return m


def mat_xray(col=(0.25, 0.7, 1.0), strength=1.2):
    """Glass-like hologram skin: fresnel rim glow over transparency."""
    m = bpy.data.materials.new('xray'); m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = 0.35
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = strength
    t = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lw.outputs['Facing'], mx.inputs[0])
    nt.links.new(t.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], o.inputs[0])
    m.blend_method = 'BLEND'
    return m


def set_emit_keys(mat, keys, socket=1):
    """keys: [(t, strength)] on an emission material's strength (or a Principled emission)."""
    nt = mat.node_tree
    node = next((n for n in nt.nodes if n.type == 'EMISSION'), None)
    if node is None:
        node = nt.nodes['Principled BSDF']; socket = 'Emission Strength'
    for t, v in keys:
        node.inputs[socket].default_value = v
        node.inputs[socket].keyframe_insert('default_value', frame=F(t))


def set_color_keys(mat, keys):
    nt = mat.node_tree
    node = next((n for n in nt.nodes if n.type == 'EMISSION'), None)
    sock = node.inputs[0] if node else nt.nodes['Principled BSDF'].inputs['Base Color']
    for t, c in keys:
        sock.default_value = (*c, 1)
        sock.keyframe_insert('default_value', frame=F(t))


# ---------------- objects ----------------
def link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


def assign(o, m):
    o.data.materials.clear(); o.data.materials.append(m)
    return o


def smooth(o):
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def sand_ground(size=6, wet=False, detail=0.03, ripple=True):
    bpy.ops.mesh.primitive_plane_add(size=size)
    g = bpy.context.object
    g.name = 'sand'
    sub = g.modifiers.new('sub', 'SUBSURF'); sub.subdivision_type = 'SIMPLE'; sub.levels = sub.render_levels = 7
    tex = bpy.data.textures.new('sandn', 'CLOUDS'); tex.noise_scale = 0.35; tex.noise_depth = 3
    d = g.modifiers.new('disp', 'DISPLACE'); d.texture = tex; d.strength = detail; d.texture_coords = 'GLOBAL'
    if ripple:
        tw = bpy.data.textures.new('rip', 'WOOD'); tw.wood_type = 'BANDNOISE'; tw.noise_basis_2 = 'SIN'
        tw.turbulence = 3; tw.noise_scale = 0.12
        d2 = g.modifiers.new('rip', 'DISPLACE'); d2.texture = tw; d2.strength = detail * 0.5; d2.texture_coords = 'GLOBAL'
    assign(g, mat_sand(wet)); smooth(g)
    return g


def water_sheet(z=0.004, size=8, col=(0.6, 0.85, 0.85)):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, z))
    w = bpy.context.object
    sub = w.modifiers.new('sub', 'SUBSURF'); sub.subdivision_type = 'SIMPLE'; sub.levels = sub.render_levels = 6
    tex = bpy.data.textures.new('wav', 'CLOUDS'); tex.noise_scale = 0.25
    d = w.modifiers.new('d', 'DISPLACE'); d.texture = tex; d.strength = 0.006
    m = mat_basic('water', col, rough=0.02, trans=1.0, ior=1.33)
    assign(w, m); smooth(w)
    return w


def cone_shell(scale=1.0, loc=(0, 0, 0), rot=(0, 0, 0)):
    """Lathed cone: long body tapering to a point, a crowned shoulder and a low stepped spire."""
    prof = [(0.0, -1.0), (0.05, -0.97), (0.14, -0.8), (0.24, -0.5), (0.33, -0.15), (0.4, 0.15),
            (0.44, 0.32), (0.43, 0.38), (0.35, 0.42), (0.28, 0.47), (0.2, 0.52), (0.12, 0.57), (0.05, 0.62), (0.0, 0.64)]
    steps = 64
    verts, faces = [], []
    for i in range(steps):
        a = 2 * math.pi * i / steps
        crown = 1 + 0.035 * math.cos(a * 11)  # knobs on the shoulder
        for j, (r, z) in enumerate(prof):
            rr = r * (crown if 5 <= j <= 7 else 1)
            # slight spiral flattening for the aperture side
            rr *= 1 - 0.05 * max(0, math.cos(a)) * (1 if j < 7 else 0)
            verts.append((rr * math.cos(a), rr * math.sin(a), z))
    n = len(prof)
    for i in range(steps):
        for j in range(n - 1):
            a0, a1 = i * n + j, ((i + 1) % steps) * n + j
            faces.append((a0, a1, a1 + 1, a0 + 1))
    me = bpy.data.meshes.new('shell'); me.from_pydata(verts, [], faces); me.update()
    o = link(bpy.data.objects.new('shell', me))
    o.scale = (scale,) * 3; o.location = loc; o.rotation_euler = rot
    o.modifiers.new('sub', 'SUBSURF').levels = 2
    o.modifiers['sub'].render_levels = 2
    assign(o, mat_shell()); smooth(o)
    # dark aperture slit down one side
    bpy.ops.mesh.primitive_cube_add(size=1)
    ap = bpy.context.object
    ap.scale = (0.02, 0.05, 0.62); ap.location = (0.37, 0, -0.32)
    ap.rotation_euler = (0, -0.28, 0)
    ap.modifiers.new('b', 'BEVEL').width = 0.01
    assign(ap, mat_basic('ap', (0.04, 0.02, 0.02), rough=0.6))
    ap.parent = o
    return o


FINGERS = [(-0.14, 0.37, 0.05, 0.36), (-0.047, 0.4, 0.053, 0.42), (0.047, 0.395, 0.052, 0.4), (0.135, 0.36, 0.046, 0.31)]


def hand(loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0, mat=None, curl=0.35, name='hand'):
    """Skin-modifier hand, palm up. Units: 1 = about 20 cm. Returns the object and its finger-tip points."""
    verts, edges, radius = [], [], []

    def add(p, r):
        verts.append(p); radius.append(r); return len(verts) - 1
    w0 = add((0, -0.55, 0), 0.13)        # forearm
    w1 = add((0, -0.05, 0), 0.115)       # wrist
    edges.append((w0, w1))
    palm = add((0, 0.2, 0.0), 0.15)
    edges.append((w1, palm))
    fingers = FINGERS
    tips = []
    for fx, fy, r, ln in fingers:
        base = add((fx, fy, 0.0), r)
        edges.append((palm, base))
        prev, ang, y, z = base, 0, fy, 0.0
        for k in range(3):
            ang += curl * (0.6 + 0.3 * k)
            seg = ln * (0.42 - 0.08 * k)
            y += seg * math.cos(ang); z += seg * math.sin(ang)
            v = add((fx * (1 + 0.08 * (k + 1)), y, z), r * (0.92 - 0.1 * k))
            edges.append((prev, v)); prev = v
        tips.append(prev)
    # thumb
    tb = add((-0.15, 0.05, 0.02), 0.062); edges.append((palm, tb))
    t1 = add((-0.27, 0.2, 0.05), 0.05); edges.append((tb, t1))
    t2 = add((-0.34, 0.33, 0.09), 0.044); edges.append((t1, t2))
    t3 = add((-0.38, 0.43, 0.12), 0.038); edges.append((t2, t3))
    me = bpy.data.meshes.new(name); me.from_pydata(verts, edges, []); me.update()
    o = link(bpy.data.objects.new(name, me))
    sk = o.modifiers.new('skin', 'SKIN')
    for i, r in enumerate(radius):
        sv = me.skin_vertices[0].data[i]
        sv.radius = (r * (1.25 if i == palm else 1), r * (0.42 if i == palm else 0.85))
    me.skin_vertices[0].data[w0].use_root = True
    sd = o.modifiers.new('sub', 'SUBSURF'); sd.levels = sd.render_levels = 3
    o.location = loc; o.rotation_euler = rot; o.scale = (scale,) * 3
    assign(o, mat or mat_skin()); smooth(o)
    return o, [verts[t] for t in tips], tips


def bones_for_hand(parent, mat):
    """Simple metacarpal/phalanx bones inside the x-ray hand, returned per finger for colour keys."""
    groups = []
    for fx, fy, _, ln in FINGERS:
        objs = []
        segs = [((fx * 0.6, 0.02, 0), (fx, fy - 0.03, 0))]
        y, z, ang = fy, 0.0, 0
        for k in range(3):
            ang += 0.35 * (0.6 + 0.3 * k)
            seg = ln * (0.42 - 0.08 * k)
            ny, nz = y + seg * math.cos(ang), z + seg * math.sin(ang)
            segs.append(((fx, y + 0.01, z), (fx, ny - 0.01, nz))); y, z = ny, nz
        for a, b in segs:
            objs.append(cyl_between(a, b, 0.018, mat, parent))
        groups.append(objs)
    return groups


def cyl_between(a, b, r, mat, parent=None):
    a, b = Vector(a), Vector(b)
    d = b - a
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, vertices=16, location=(a + b) / 2)
    c = bpy.context.object
    c.rotation_mode = 'QUATERNION'
    c.rotation_quaternion = d.to_track_quat('Z', 'Y')
    c.modifiers.new('b', 'BEVEL').width = r * 0.4
    assign(c, mat); smooth(c)
    if parent:
        c.parent = parent
    return c


def text3d(body, size=0.3, extrude=0.04, mat=None, loc=(0, 0, 0), rot=(math.radians(90), 0, 0)):
    bpy.ops.object.text_add(location=loc, rotation=rot)
    t = bpy.context.object
    t.data.body = body
    t.data.size = size
    t.data.extrude = extrude
    t.data.bevel_depth = extrude * 0.25
    t.data.align_x = 'CENTER'; t.data.align_y = 'CENTER'
    fp = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    if os.path.exists(fp):
        t.data.font = bpy.data.fonts.load(fp)
    if mat:
        assign(t, mat)
    return t


def area_light(loc, look, energy=300, size=1.0, col=(1, 1, 1)):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = energy; l.size = size; l.color = col
    o = link(bpy.data.objects.new('a', l)); o.location = loc
    aim(o, look)
    return o


def point_light(loc, energy=50, col=(1, 1, 1), radius=0.05):
    l = bpy.data.lights.new('p', 'POINT'); l.energy = energy; l.color = col; l.shadow_soft_size = radius
    o = link(bpy.data.objects.new('p', l)); o.location = loc
    return o


def aim(o, look):
    d = Vector(look) - o.location
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


# ---------------- camera ----------------
def camera(lens=50, fstop=2.8, focus_obj=None, sensor=36):
    c = bpy.data.cameras.new('cam'); c.lens = lens; c.sensor_width = sensor
    o = link(bpy.data.objects.new('cam', c))
    bpy.context.scene.camera = o
    if fstop:
        c.dof.use_dof = True; c.dof.aperture_fstop = fstop
        if focus_obj:
            c.dof.focus_object = focus_obj
    tgt = link(bpy.data.objects.new('tgt', None))
    con = o.constraints.new('TRACK_TO'); con.target = tgt; con.track_axis = 'TRACK_NEGATIVE_Z'; con.up_axis = 'UP_Y'
    o['tgt'] = tgt.name
    return o, tgt


def move(cam, tgt, keys, ease='BEZIER'):
    """keys: [(t, cam_loc, look_at)]"""
    for t, loc, look in keys:
        cam.location = loc; cam.keyframe_insert('location', frame=F(t))
        tgt.location = look; tgt.keyframe_insert('location', frame=F(t))
    for ob in (cam, tgt):
        for fc in ob.animation_data.action.fcurves:
            for k in fc.keyframe_points:
                k.interpolation = ease


def key_loc(o, keys, interp='BEZIER'):
    for t, loc in keys:
        o.location = loc; o.keyframe_insert('location', frame=F(t))
    _interp(o, interp)


def key_scale(o, keys, interp='BEZIER'):
    for t, s in keys:
        o.scale = s if isinstance(s, tuple) else (s,) * 3; o.keyframe_insert('scale', frame=F(t))
    _interp(o, interp)


def key_rot(o, keys, interp='BEZIER'):
    for t, r in keys:
        o.rotation_euler = r; o.keyframe_insert('rotation_euler', frame=F(t))
    _interp(o, interp)


def key_vis(o, t_on, t_off=None):
    """Hide before t_on (and after t_off)."""
    for t, hide in [(t_on - 1 / FPS, True), (t_on, False)] + ([(t_off, True)] if t_off else []):
        o.hide_render = hide; o.keyframe_insert('hide_render', frame=F(t))


def _interp(o, interp):
    if o.animation_data and o.animation_data.action:
        for fc in o.animation_data.action.fcurves:
            for k in fc.keyframe_points:
                k.interpolation = interp


def shake(cam, t0, t1, amp=0.01, seed=1):
    random.seed(seed)
    base = cam.location.copy()
    n = max(2, F(t1) - F(t0))
    for i in range(n + 1):
        f = F(t0) + i
        k = 1 - i / n
        cam.delta_location = (random.uniform(-amp, amp) * k, random.uniform(-amp, amp) * k, random.uniform(-amp, amp) * k)
        cam.keyframe_insert('delta_location', frame=f)
    cam.delta_location = (0, 0, 0); cam.keyframe_insert('delta_location', frame=F(t1) + 1)


def render(t0, t1, out):
    s = bpy.context.scene
    s.frame_start, s.frame_end = F(t0), F(t1) - 1
    s.render.filepath = out + '/f_'
    bpy.ops.render.render(animation=True)


def still(t, path):
    s = bpy.context.scene
    s.frame_set(F(t))
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)


def curve(points, bevel=0.005, mat=None, name='crv'):
    """A tube along points; animate growth with grow(cu, t0, t1)."""
    cd = bpy.data.curves.new(name, 'CURVE'); cd.dimensions = '3D'
    sp = cd.splines.new('BEZIER'); sp.bezier_points.add(len(points) - 1)
    for bp, p in zip(sp.bezier_points, points):
        bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    cd.bevel_depth = bevel; cd.bevel_resolution = 4; cd.use_fill_caps = True
    o = link(bpy.data.objects.new(name, cd))
    if mat:
        cd.materials.append(mat)
    return o


def grow(o, t0, t1, a=0.0, b=1.0):
    cd = o.data
    cd.bevel_factor_end = a; cd.keyframe_insert('bevel_factor_end', frame=F(t0))
    cd.bevel_factor_end = b; cd.keyframe_insert('bevel_factor_end', frame=F(t1))


def ripple(loc, normal_rot, t0, dur=0.6, r1=0.15, col=(1, 0.05, 0.02), strength=12.0):
    """The red force ripple: an emissive ring that expands and fades."""
    bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=0.04, location=loc, rotation=normal_rot)
    o = bpy.context.object
    m = mat_emit('rip', col, 0.0); assign(o, m)
    key_scale(o, [(t0, 0.01), (t0 + dur, r1)], 'LINEAR')
    set_emit_keys(m, [(t0 - 0.04, 0.0), (t0, strength), (t0 + dur, 0.0)])
    key_vis(o, t0, t0 + dur + 0.05)
    return o


def ball(loc, r, mat, name='ball'):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=32, ring_count=16)
    o = bpy.context.object; o.name = name
    assign(o, mat); smooth(o)
    return o


def human(mat=None, subdiv=1):
    """A real-proportioned MakeHuman body (MPFB2) with the default rig. Returns (mesh, rig)."""
    import addon_utils
    addon_utils.enable('bl_ext.user_default.mpfb', default_set=True)
    from bl_ext.user_default.mpfb.services.humanservice import HumanService
    h = HumanService.create_human()
    rig = HumanService.add_builtin_rig(h, 'default')
    for o in list(bpy.data.objects):  # drop helper geometry (clothes/eye helpers) that MPFB may add
        if o not in (h, rig) and o.type == 'MESH' and o.parent in (h, rig) and 'helper' in o.name.lower():
            bpy.data.objects.remove(o)
    h.data.materials.clear(); h.data.materials.append(mat or mat_skin())
    if subdiv:
        sd = h.modifiers.new('sub', 'SUBSURF'); sd.levels = sd.render_levels = subdiv
    smooth(h)
    for pb in rig.pose.bones:
        pb.rotation_mode = 'XYZ'
    return h, rig


def pose(rig, angles, t=None):
    """angles: {bone: (x, y, z) degrees}; with t, keyframe them at that time."""
    for b, (x, y, z) in angles.items():
        pb = rig.pose.bones[b]
        pb.rotation_euler = (math.radians(x), math.radians(y), math.radians(z))
        if t is not None:
            pb.keyframe_insert('rotation_euler', frame=F(t))


def bone_world(rig, b, tail=False):
    pb = rig.pose.bones[b]
    bpy.context.view_layer.update()
    return rig.matrix_world @ (pb.tail if tail else pb.head)


SHIRT = ['spine01', 'spine02', 'spine03', 'spine04', 'spine05', 'breast.L', 'breast.R', 'clavicle.L', 'clavicle.R',
         'shoulder01.L', 'shoulder01.R', 'upperarm01.L', 'upperarm01.R']
SHORTS = ['root', 'pelvis.L', 'pelvis.R', 'upperleg01.L', 'upperleg01.R']


def mat_cloth(col, name='cloth'):
    m, nt, p = _mat(name)
    p.inputs['Base Color'].default_value = (*col, 1)
    p.inputs['Roughness'].default_value = 0.85
    p.inputs['Sheen Weight'].default_value = 0.25
    p.inputs['Sheen Tint'].default_value = (1, 1, 1, 1)
    n = nt.nodes.new('ShaderNodeTexWave'); n.wave_type = 'BANDS'; n.inputs['Scale'].default_value = 900
    w = nt.nodes.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value = 25; w.inputs['Detail'].default_value = 3
    mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MULTIPLY_ADD'; mx.inputs[1].default_value = 0.3
    nt.links.new(n.outputs['Fac'], mx.inputs[0]); nt.links.new(w.outputs['Fac'], mx.inputs[2])
    b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = 0.25
    nt.links.new(mx.outputs[0], b.inputs['Height']); nt.links.new(b.outputs[0], p.inputs['Normal'])
    return m


def garment(h, groups, mat, push=0.006, name='garment', thresh=0.35):
    """Cut a garment out of the body itself (verts weighted to the given bones), push it out and give it thickness.
    It keeps the body's armature modifier, so it follows every pose."""
    import bmesh
    c = h.copy(); c.data = h.data.copy(); c.name = name
    bpy.context.scene.collection.objects.link(c)
    idx = {g.index for g in c.vertex_groups if g.name in groups}
    body = c.vertex_groups.get('body')
    keep = set()
    for v in c.data.vertices:
        ws = {g.group: g.weight for g in v.groups}
        if body is not None and ws.get(body.index, 0) <= 0:
            continue
        if sum(w for gi, w in ws.items() if gi in idx) >= thresh:
            keep.add(v.index)
    assert len(keep) > 200, 'garment selection empty: %s' % name
    bm = bmesh.new(); bm.from_mesh(c.data)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index not in keep], context='VERTS')
    bm.to_mesh(c.data); bm.free()
    for m in list(c.modifiers):
        if m.type == 'MASK':  # helper-geometry mask is not needed on the cut piece
            c.modifiers.remove(m)
    d = c.modifiers.new('push', 'DISPLACE'); d.strength = push; d.mid_level = 0
    tx = bpy.data.textures.new(name + 'w', 'CLOUDS'); tx.noise_scale = 0.08
    d2 = c.modifiers.new('wrinkle', 'DISPLACE'); d2.texture = tx; d2.strength = 0.004
    s = c.modifiers.new('thick', 'SOLIDIFY'); s.thickness = 0.003; s.offset = 1
    c.data.materials.clear(); c.data.materials.append(mat)
    return c


def dress(h, shirt_col=(0.04, 0.07, 0.14), shorts_col=(0.35, 0.3, 0.22), xray=False):
    if xray:
        sm = mat_xray((0.15, 0.4, 0.8), 0.7); pm = mat_xray((0.15, 0.4, 0.8), 0.7)
    else:
        sm = mat_cloth(shirt_col, 'shirt'); pm = mat_cloth(shorts_col, 'shorts')
    return garment(h, SHIRT, sm, name='shirt'), garment(h, SHORTS, pm, name='shorts', push=0.008)
