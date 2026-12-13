"""Cone snail short, every shot in Blender. Run:
  blender -b -P shots.py -- <shot> still <t> <png>      one frame (t = voiceover seconds)
  blender -b -P shots.py -- <shot> render <outdir>      the shot's frames
Shot windows come from the voiceover word timings (audio/vo.words.json)."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
from lib import *

R = math.radians
SKIN_TONE = (0.6, 0.4, 0.3)


# ---------- reusable sets ----------
def beach(elev=9, wet=True, waterline=True):
    reset()
    sky(elev=elev, rot=190, strength=0.35, haze=3.0)
    g = sand_ground(size=10, wet=wet, detail=0.02)
    # the sea: a wavy sheet starting a few metres behind, so the horizon sits in the bokeh
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 103.0, -0.03))
    sea = bpy.context.object
    sub = sea.modifiers.new('s', 'SUBSURF'); sub.subdivision_type = 'SIMPLE'; sub.levels = sub.render_levels = 6
    tx = bpy.data.textures.new('sw', 'CLOUDS'); tx.noise_scale = 1.5
    d = sea.modifiers.new('d', 'DISPLACE'); d.texture = tx; d.strength = 0.25
    assign(sea, mat_basic('sea', (0.02, 0.12, 0.14), rough=0.05, metal=0.0, ior=1.33))
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.5; sun.angle = R(1.5); sun.color = (1, 0.72, 0.45)
    so = link(bpy.data.objects.new('sun', sun)); so.rotation_euler = (R(90 - elev), 0, R(190 + 180))
    return g


def xray_set():
    reset()
    dark_world((0.002, 0.004, 0.01))
    s = bpy.context.scene
    s.cycles.samples = max(16, SAMPLES // 2)
    # faint grid floor for depth
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, -0.6))
    fl = bpy.context.object
    m = mat_basic('floor', (0.01, 0.012, 0.02), rough=0.25)
    assign(fl, m)
    return fl


# ---------- shots ----------
ARM_FWD = {'upperarm01.R': (48, 0, 0), 'lowerarm01.R': (6, 90, 0), 'wrist.R': (-8, 0, 0),
           'finger1-2.R': (8, 0, 0), 'finger2-2.R': (10, 0, 0), 'finger3-2.R': (12, 0, 0), 'finger4-2.R': (14, 0, 0), 'finger5-2.R': (16, 0, 0)}
FLINCH = {'wrist.R': (4, 0, 6), 'finger2-2.R': (30, 0, 0), 'finger3-2.R': (34, 0, 0), 'finger4-2.R': (36, 0, 0), 'finger5-2.R': (38, 0, 0)}


def my_hand(lift=None):
    """First person: a real body facing the sea, right arm out, palm up. Returns rig, palm centre, eye point."""
    h, rig = human(mat=mat_skin())
    dress(h)
    rig.rotation_euler = (0, 0, R(180))
    pose(rig, ARM_FWD)
    w = bone_world(rig, 'wrist.R'); f = bone_world(rig, 'finger3-1.R')
    palm = (w * 0.45 + f * 0.55) + Vector((0, 0, 0.018))
    eye = bone_world(rig, 'head') + Vector((0, 0.08, 0.1))
    h.parent = rig if h.parent is None else h.parent
    return h, rig, palm, eye



ARM_BONES = ['upperarm01.R', 'upperarm02.R', 'lowerarm01.R', 'lowerarm02.R', 'wrist.R'] + \
            ['metacarpal%d.R' % i for i in range(1, 5)]
FINGER_BONES = [['finger%d-%d.R' % (f, k) for k in (1, 2, 3)] for f in (1, 2, 3, 4, 5)]


def xray_human(arm_fwd=True, rot180=True):
    """The same real body as glass, with a glowing skeleton built from its rig. Returns rig, finger mats, a bone getter."""
    h, rig = human(mat=mat_xray((0.3, 0.75, 1.0), 0.9))
    dress(h, xray=True)
    if rot180:
        rig.rotation_euler = (0, 0, R(180))
    if arm_fwd:
        pose(rig, ARM_FWD)
    bpy.context.view_layer.update()
    bw = lambda b, tail=False: bone_world(rig, b, tail)
    am = mat_emit('bone', (0.78, 0.92, 1.0), 1.8)
    for b in ARM_BONES:
        r = 0.006 if b.startswith('meta') else 0.011
        cyl_between(bw(b), bw(b, True), r * 0.75, am)
    fmats = []
    for i, chain in enumerate(FINGER_BONES):
        m = mat_emit('fbone%d' % i, (0.78, 0.92, 1.0), 1.8); fmats.append(m)
        for b in chain:
            cyl_between(bw(b), bw(b, True), 0.0045, m)
    return h, rig, fmats, bw


def chest_parts(bw):
    """Ribs, spine, lungs and diaphragm placed from the real body's spine bones (body faces -y)."""
    lo, hi = bw('spine03'), bw('neck01')
    cx, cy = lo.x, lo.y - 0.05
    bm = mat_emit('rib', (0.78, 0.92, 1.0), 1.3)
    n = 10
    for i in range(n):
        z = hi.z - 0.07 - i * (hi.z - lo.z - 0.06) / n
        bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=0.05, location=(cx, cy, z), rotation=(R(-14), 0, 0))
        r = bpy.context.object; w = 0.11 + 0.025 * math.sin(math.pi * (i + 1) / (n + 1))
        r.scale = (w, 0.085, 0.09); assign(r, bm)
    for b in ('spine01', 'spine02', 'spine03', 'spine04', 'spine05', 'neck01'):
        cyl_between(bw(b), bw(b, True), 0.012, bm)
    lm = mat_basic('lung', (0.9, 0.35, 0.4), rough=0.4, sss=0.4, emit=(1, 0.3, 0.35), emit_str=0.5)
    lz = (hi.z + lo.z) / 2 + 0.01
    lungs = []
    for x in (-0.055, 0.055):
        l = ball((cx + x, cy, lz), 1.0, lm); l.scale = (0.05, 0.045, 0.1); lungs.append(l)
    dm = mat_emit('diaph', (0.9, 0.2, 0.2), 1.0)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(cx, cy, lz - 0.1), segments=48, ring_count=24)
    dia = bpy.context.object; dia.scale = (0.12, 0.08, 0.04); assign(dia, dm)
    return lungs, dm, Vector((cx, cy, lz))


def s01_pinch():
    """0-2.96 Your own palm holds the pretty shell; a tiny pinch at 0.72."""
    beach(waterline=False)
    h, rig, palm, eye = my_hand()
    sh = cone_shell(scale=0.034, loc=palm + Vector((0, 0, 0.02)), rot=(R(8), R(90), R(70)))
    sh.parent = rig; sh.matrix_parent_inverse = rig.matrix_world.inverted()
    pose(rig, ARM_FWD, 0.0); pose(rig, ARM_FWD, 0.72)
    pose(rig, {**ARM_FWD, **FLINCH}, 0.84); pose(rig, ARM_FWD, 1.25)
    key_loc(rig, [(0.0, (0, 0, -0.04)), (1.4, (0, 0, 0.0)), (2.96, (0, 0, 0.01))])
    cam, tgt = camera(lens=45, fstop=2.4, focus_obj=sh)
    e = eye
    move(cam, tgt, [(0.0, (e.x - 0.05, e.y - 0.05, e.z), palm + Vector((0, 0.02, -0.03))),
                    (2.96, (e.x - 0.12, e.y + 0.12, e.z - 0.12), palm + Vector((0, 0.02, -0.01)))])
    shake(cam, 0.72, 1.1, amp=0.004)
    return 0.0, 2.96


def s02_hours():
    """2.96-5.92 Red venom lines creep from the palm toward the elbow; daylight fades on 'breathing'."""
    beach(waterline=False)
    h, rig, palm, eye = my_hand()
    rig.location = (0, 0, 0.01)
    sh = cone_shell(scale=0.034, loc=palm + Vector((0, 0, 0.02)), rot=(R(8), R(90), R(70)))
    el = bone_world(rig, 'lowerarm01.R'); w = bone_world(rig, 'wrist.R')
    vm = mat_emit('vein', (1.0, 0.04, 0.02), 0.0)
    set_emit_keys(vm, [(2.96, 1.5), (4.88, 4.0), (5.92, 5.0)])
    up = Vector((0, 0, 0.017))
    for i, off in enumerate((-0.012, 0.0, 0.012)):
        side = Vector((off, 0, 0))
        pts = [palm + side * 0.5 + Vector((0, 0, 0.002)), w + side + Vector((0, 0, 0.021)), w * 0.5 + el * 0.5 + side * 1.4 + Vector((0, 0, 0.03)), el + side * 1.6 + Vector((0, 0, 0.036))]
        c = curve([tuple(p) for p in pts], bevel=0.0014, mat=vm)
        grow(c, 2.96 + 0.15 * i, 5.6)
    sun = bpy.data.objects['sun'].data
    sun.energy = 3.5; sun.keyframe_insert('energy', frame=F(2.96))
    sun.energy = 0.9; sun.keyframe_insert('energy', frame=F(5.6))
    cam, tgt = camera(lens=40, fstop=4.0, focus_obj=sh)
    mid = w * 0.6 + el * 0.4
    move(cam, tgt, [(2.96, (mid.x - 0.3, mid.y - 0.25, mid.z + 0.35), mid), (5.92, (mid.x - 0.22, mid.y - 0.2, mid.z + 0.26), mid)])
    return 2.96, 5.92


def s03_whatdo():
    """5.92-7.28 The shell lies on the sand by the sea. What do you do?"""
    beach()
    sh = cone_shell(scale=0.045, loc=(0, 0, 0.018), rot=(0, R(90), R(25)))
    cam, tgt = camera(lens=45, fstop=2.0, focus_obj=sh)
    move(cam, tgt, [(5.92, (0.12, -0.42, 0.07), (0, 0.15, 0.03)), (7.28, (0.08, -0.3, 0.06), (0, 0.15, 0.03))])
    return 5.92, 7.28


# ---- the three choices standing on the sand ----
CHOICES = [('RUN', 0.62), ('SUCK IT OUT', 0.41), ('STAY STILL', 0.2)]


def choices_set():
    beach()
    objs = []
    for i, (word, z) in enumerate(CHOICES):
        m = mat_basic('ch%d' % i, (0.95, 0.95, 0.95), rough=0.25, emit=(1, 0.95, 0.85), emit_str=0.0)
        t = text3d(word, size=0.085, extrude=0.016, mat=m, loc=(0, 0, z))
        objs.append((t, m))
    return objs


def pop(o, t0, dur=0.25):
    key_scale(o, [(t0 - 0.01, 0.001), (t0 + dur, 1.08), (t0 + dur + 0.12, 1.0)])


def red(m, t0):
    set_color_keys(m, [(t0 - 0.05, (0.95, 0.95, 0.95)), (t0 + 0.15, (0.9, 0.05, 0.03))])
    nt = m.node_tree.nodes['Principled BSDF']
    for t, c, v in [(t0 - 0.05, (1, 0.95, 0.85), 0.3), (t0 + 0.15, (1, 0.05, 0.02), 2.5)]:
        nt.inputs['Emission Color'].default_value = (*c, 1); nt.inputs['Emission Color'].keyframe_insert('default_value', frame=F(t))
        nt.inputs['Emission Strength'].default_value = v; nt.inputs['Emission Strength'].keyframe_insert('default_value', frame=F(t))


def fall(o, t0, dur=0.35):
    key_rot(o, [(t0, (R(90), 0, 0)), (t0 + dur, (R(-4), 0, R(8)))])


def s04_choices():
    """7.28-12.08 RUN / SUCK IT OUT / STAY STILL pop up on their words."""
    objs = choices_set()
    for (t, m), t0 in zip(objs, (7.28, 8.56, 9.84)):
        pop(t, t0)
        set_emit_keys(m, [(t0, 1.2), (t0 + 0.6, 0.3)])
    cam, tgt = camera(lens=50, fstop=4.0, focus_obj=objs[1][0])
    move(cam, tgt, [(7.28, (0.25, -2.4, 0.75), (0, 0, 0.58)), (9.0, (0.1, -2.3, 0.6), (0, 0, 0.45)), (12.08, (-0.15, -2.2, 0.5), (0, 0, 0.4))])
    return 7.28, 12.08


def s05_wrong():
    """12.08-13.84 Most people pick wrong: RUN turns red as the camera pushes in."""
    objs = choices_set()
    red(objs[0][1], 13.04)
    cam, tgt = camera(lens=50, fstop=2.8, focus_obj=objs[0][0])
    move(cam, tgt, [(12.08, (-0.15, -2.2, 0.5), (0, 0, 0.42)), (13.84, (0.0, -1.7, 0.66), (0, 0, 0.6))])
    shake(cam, 13.04, 13.4, amp=0.01)
    return 12.08, 13.84


def xray_hand(scale=0.5, loc=(0, 0, 0), rot=(0, 0, 0), bone_cols=None):
    h, _, _ = hand(loc=loc, rot=rot, scale=scale, mat=mat_xray((0.3, 0.75, 1.0), 1.0), curl=0.25)
    groups = bones_for_hand(h, None)
    mats = []
    for i, g in enumerate(groups):
        m = mat_emit('bone%d' % i, (0.75, 0.9, 1.0), 2.0)
        mats.append(m)
        for o in g:
            assign(o, m)
    am = mat_emit('arm_bone', (0.75, 0.9, 1.0), 1.6)
    for x in (-0.04, 0.04):
        cyl_between((x, -0.53, 0), (x * 0.8, -0.08, 0), 0.022, am, h)
    return h, mats


def s06_running():
    """13.84-16.32 Running: venom races up the arm with every heartbeat."""
    xray_set()
    h, rig, _, bw = xray_human()
    path = [bw('finger3-1.R'), bw('wrist.R'), bw('lowerarm02.R'), bw('lowerarm01.R'), bw('upperarm02.R'), bw('upperarm01.R')]
    path = [p + Vector((0, 0, 0.012)) for p in path]
    vm = mat_emit('vein', (1, 0.05, 0.02), 4.0)
    v = curve([tuple(p) for p in path], bevel=0.003, mat=vm)
    grow(v, 13.84, 14.6)
    pm = mat_emit('venom', (1, 0.15, 0.05), 25.0)
    for k in range(9):
        b = ball(path[0], 0.006, pm)
        t0 = 14.1 + k * 0.24
        keys = [(t0 + j * 0.08, tuple(p)) for j, p in enumerate(path)]
        key_loc(b, [(t0 - 0.01, tuple(path[0]))] + keys, 'LINEAR')
        key_vis(b, t0, keys[-1][0] + 0.02)
    heart = point_light(bw('spine05') + Vector((0.03, 0.06, 0)), 0, (1, 0.1, 0.05), 0.1)
    for k in range(7):
        t = 13.9 + k * 0.38
        for dt, e in ((0, 1), (0.06, 25), (0.2, 1)):
            heart.data.energy = e; heart.data.keyframe_insert('energy', frame=F(t + dt))
    mid = (bw('wrist.R') + bw('upperarm01.R')) / 2
    cam, tgt = camera(lens=35, fstop=0)
    move(cam, tgt, [(13.84, mid + Vector((0.55, 0.15, 0.35)), mid + Vector((0, 0.05, 0))), (16.32, mid + Vector((0.45, -0.05, 0.3)), mid)])
    shake(cam, 14.3, 16.2, amp=0.004)
    return 13.84, 16.32

def s07_suck():
    """16.32-18.0 Sucking does nothing: SUCK IT OUT topples into the sand."""
    objs = choices_set()
    red(objs[0][1], 16.2); fall(objs[0][0], 16.25, 0.01)
    objs[0][0].location.z = 0.03
    set_color_keys(objs[1][1], [(16.9, (0.95, 0.95, 0.95)), (17.2, (0.25, 0.25, 0.25))])
    key_loc(objs[1][0], [(16.95, (0, 0, 0.41)), (17.35, (0, -0.25, 0.03))])
    fall(objs[1][0], 16.95, 0.4)
    cam, tgt = camera(lens=45, fstop=3.5, focus_obj=objs[1][0])
    move(cam, tgt, [(16.32, (-0.3, -2.0, 0.6), (0, 0, 0.35)), (18.0, (-0.2, -1.8, 0.45), (0, 0, 0.25))])
    shake(cam, 17.35, 17.6, amp=0.008)
    return 16.32, 18.0


def s08_third():
    """18.0-20.88 And the third one? A question mark rises over STAY STILL. Hold that thought."""
    objs = choices_set()
    for i in (0, 1):
        t, m = objs[i]
        t.rotation_euler = (R(-4), 0, R(8 - 14 * i)); t.location = (0.15 * (1 - 2 * i), -0.2 - 0.1 * i, 0.03)
        set_color_keys(m, [(18.0, (0.25, 0.25, 0.25))])
    set_emit_keys(objs[2][1], [(18.2, 0.2), (18.5, 1.5), (19.4, 1.5), (20.6, 0.2)])
    qm = mat_basic('q', (1, 0.8, 0.2), rough=0.2, emit=(1, 0.7, 0.1), emit_str=2.0)
    q = text3d('?', size=0.28, extrude=0.04, mat=qm, loc=(0, 0, 0.5))
    key_loc(q, [(18.72, (0, 0, 0.32)), (19.3, (0, 0, 0.5))])
    pop(q, 18.72, 0.3)
    key_rot(q, [(18.72, (R(90), 0, R(-25))), (20.88, (R(90), 0, R(25)))])
    cam, tgt = camera(lens=50, fstop=2.8, focus_obj=objs[2][0])
    move(cam, tgt, [(18.0, (0.5, -1.9, 0.3), (0, 0, 0.3)), (20.88, (-0.45, -1.7, 0.45), (0, 0, 0.35))])
    return 18.0, 20.88


def reef_set():
    reset()
    dark_world((0.004, 0.03, 0.04), 1.0)
    g = sand_ground(size=6, wet=True, detail=0.02)
    sp = bpy.data.lights.new('spot', 'SPOT'); sp.energy = 60; sp.spot_size = R(70); sp.color = (0.7, 0.95, 1.0); sp.shadow_soft_size = 0.3
    so = link(bpy.data.objects.new('spot', sp)); so.location = (0.2, -0.2, 0.8); aim(so, (0, 0, 0))
    rim = area_light((-0.4, 0.5, 0.25), (0, 0, 0.03), energy=25, size=0.6, col=(0.3, 0.8, 1.0))
    return g


def siphon(parent_loc, mat):
    pts = [(0, 0, 0), (0, 0.01, 0.02), (0.005, 0.02, 0.04), (0.012, 0.03, 0.055)]
    c = curve([(parent_loc[0] + x, parent_loc[1] + y, parent_loc[2] + z) for x, y, z in pts], bevel=0.0045, mat=mat)
    return c


def s09_geographer():
    """20.88-23.32 Hero shot: a geographer cone snail, siphon up, in dark water."""
    reef_set()
    sh = cone_shell(scale=0.06, loc=(0, 0, 0.026), rot=(0, R(90), R(-30)))
    smat = mat_basic('siph', (0.55, 0.25, 0.12), rough=0.4, sss=0.3)
    tip = sh.matrix_world @ Vector((0, 0, -0.95))
    si = siphon((tip.x, tip.y, tip.z), smat)
    key_rot(si, [(20.88, (0, 0, 0)), (22.1, (R(4), R(-3), R(3))), (23.32, (0, R(3), 0))])
    cam, tgt = camera(lens=70, fstop=2.0, focus_obj=sh)
    move(cam, tgt, [(20.88, (-0.2, -0.42, 0.1), (0, 0, 0.025)), (23.32, (0.15, -0.4, 0.08), (0, 0, 0.025))], 'BEZIER')
    return 20.88, 23.32


def s10_harpoon():
    """23.32-26.72 The proboscis reaches out and fires a hollow harpoon into the skin, in slow motion."""
    reset()
    dark_world((0.01, 0.02, 0.025))
    bpy.ops.mesh.primitive_plane_add(size=0.6, location=(0, 0, 0), rotation=(R(90), 0, 0))
    skin = bpy.context.object
    sub = skin.modifiers.new('s', 'SUBSURF'); sub.subdivision_type = 'SIMPLE'; sub.levels = sub.render_levels = 6
    tx = bpy.data.textures.new('pores', 'VORONOI'); tx.noise_scale = 0.004
    d = skin.modifiers.new('d', 'DISPLACE'); d.texture = tx; d.strength = -0.0015
    assign(skin, mat_skin((0.62, 0.34, 0.22))); smooth(skin)
    sh = cone_shell(scale=0.05, loc=(0.0, -0.135, -0.01), rot=(R(90), 0, R(15)))
    tip = Vector((0.0, -0.085, -0.01))
    base = link(bpy.data.objects.new('prob', None)); base.location = tip
    pm = mat_basic('prob', (0.75, 0.35, 0.3), rough=0.35, sss=0.4)
    pc = cyl_between((0, 0, 0), (0, 0.06, 0), 0.0035, pm, base)
    key_scale(base, [(23.32, (1, 0.05, 1)), (24.3, (1, 1.0, 1))])
    hm = mat_basic('harp', (0.9, 0.92, 0.95), rough=0.1, trans=0.6, ior=1.5)
    bpy.ops.mesh.primitive_cone_add(radius1=0.0016, radius2=0.0, depth=0.016, vertices=12)
    hp = bpy.context.object; assign(hp, hm); smooth(hp)
    hp.rotation_euler = (R(-90), 0, 0)
    key_loc(hp, [(24.6, (0, -0.02, -0.01)), (24.96, (0, -0.02, -0.01)), (25.5, (0, 0.002, -0.01)), (26.72, (0, 0.003, -0.01))])
    key_vis(hp, 24.6)
    ripple((0, -0.004, -0.01), (R(90), 0, 0), 25.45, dur=0.7, r1=0.03, strength=2.0)
    cam, tgt = camera(lens=60, fstop=1.6, focus_obj=hp)
    move(cam, tgt, [(23.32, (0.16, -0.12, 0.05), (0, -0.07, -0.01)), (24.9, (0.11, -0.07, 0.03), (0, -0.03, -0.01)), (26.72, (0.08, -0.05, 0.025), (0, -0.01, -0.01))])
    shake(cam, 25.45, 25.9, amp=0.002)
    area_light((0.2, -0.3, 0.3), (0, -0.05, 0), energy=1.2, size=0.4, col=(1, 0.95, 0.9))
    area_light((-0.2, -0.1, -0.1), (0, -0.05, 0), energy=0.5, size=0.3, col=(0.4, 0.8, 1.0))
    return 23.32, 26.72


def s11_toxins():
    """26.72-28.64 Inside the skin: venom spreads from the harpoon tip and the pain nerve goes dark."""
    reset()
    dark_world((0.004, 0.006, 0.01))
    layers = [((0.95, 0.72, 0.6), 0.012, 0.0), ((0.85, 0.45, 0.42), 0.05, -0.031), ((0.95, 0.8, 0.35), 0.07, -0.091), ((0.55, 0.06, 0.06), 0.1, -0.176)]
    for col, th, z in layers:
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.2, z))
        b = bpy.context.object; b.scale = (0.4, 0.4, th)
        b.modifiers.new('bv', 'BEVEL').width = 0.003
        assign(b, mat_basic('l', col, rough=0.55, sss=0.25))
    hm = mat_basic('harp', (0.9, 0.92, 0.95), rough=0.1, trans=0.6, ior=1.5)
    cyl_between((-0.03, -0.004, 0.03), (0.0, -0.004, -0.045), 0.0025, hm)
    nm = mat_emit('nerve', (1.0, 0.85, 0.3), 6.0)
    curve([(-0.2, -0.004, -0.04), (-0.05, -0.004, -0.05), (0.05, -0.004, -0.042), (0.2, -0.004, -0.05)], bevel=0.003, mat=nm)
    set_emit_keys(nm, [(26.72, 6.0), (27.6, 6.0), (28.1, 0.15)])
    vm = mat_emit('venom', (0.6, 0.1, 1.0), 8.0)
    random.seed(4)
    for k in range(40):
        d = Vector((random.uniform(-1, 1), 0, random.uniform(-0.6, 0.5))).normalized()
        b = ball((0, -0.005, -0.045), 0.0025 + random.random() * 0.002, vm)
        t0 = 26.72 + random.random() * 0.5
        key_loc(b, [(t0, (0, -0.005, -0.045)), (28.64, tuple(Vector((0, -0.005, -0.045)) + d * random.uniform(0.03, 0.1)))])
        key_vis(b, t0)
    cam, tgt = camera(lens=40, fstop=0)
    # looking at the cut face of the slab
    move(cam, tgt, [(26.72, (0.05, -0.55, 0.02), (0, 0, -0.06)), (28.64, (-0.03, -0.42, 0.0), (0, 0, -0.06))])
    area_light((0.3, -0.5, 0.4), (0, 0, -0.05), energy=3, size=0.5)
    # hide the camera-side face edge: the slabs extend past y=-0.2, so the camera sees the front face as the cut
    return 26.72, 28.64


def s12_fingers():
    """28.64-32.16 Fingers stop answering, one by one."""
    xray_set()
    h, rig, fmats, bw = xray_human()
    tw = [(29.1, 0), (29.2, 6), (29.3, 0)]
    for t, a in tw:
        pose(rig, {**ARM_FWD, 'wrist.R': (-8 + a, 0, 0)}, t)
    for i, m in enumerate(fmats[::-1]):
        t = 29.92 + 0.2 * i
        set_color_keys(m, [(t, (0.78, 0.92, 1.0)), (t + 0.25, (0.25, 0.25, 0.28))])
        set_emit_keys(m, [(t, 1.8), (t + 0.25, 0.4)])
    c = bw('metacarpal3.R')
    cam, tgt = camera(lens=40, fstop=0)
    move(cam, tgt, [(28.64, c + Vector((0.08, -0.12, 0.42)), c + Vector((0, 0.04, 0))), (32.16, c + Vector((0.04, -0.06, 0.3)), c + Vector((0, 0.05, 0)))])
    return 28.64, 32.16

def torso(t_stop=35.36, t_red=32.4, breaths=None):
    body = ball((0, 0, 0.0), 1.0, mat_xray((0.3, 0.75, 1.0), 0.8)); body.scale = (0.24, 0.15, 0.38)
    bm = mat_emit('rib', (0.75, 0.9, 1.0), 1.4)
    for i in range(9):
        z = 0.26 - i * 0.045
        bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=0.04, location=(0, 0, z), rotation=(R(-12), 0, 0))
        r = bpy.context.object; r.scale = (0.2 - 0.004 * abs(i - 4), 0.13, 0.12); assign(r, bm)
    for i in range(14):
        cyl_between((0, 0.11, 0.33 - i * 0.05), (0, 0.11, 0.3 - i * 0.05), 0.014, bm)
    lm = mat_basic('lung', (0.9, 0.35, 0.4), rough=0.4, sss=0.4, emit=(1, 0.3, 0.35), emit_str=0.4)
    lungs = []
    for x in (-0.085, 0.085):
        l = ball((x, 0.0, 0.08), 1.0, lm); l.scale = (0.075, 0.07, 0.15); lungs.append(l)
    dm = mat_emit('diaph', (0.9, 0.2, 0.2), 1.0)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(0, 0, -0.1), segments=48, ring_count=24)
    dia = bpy.context.object; dia.scale = (0.19, 0.12, 0.07); assign(dia, dm)
    return lungs, dm


def breathe(lungs, t0, t1, period, amp=0.15, base=(0.075, 0.07, 0.15)):
    t = t0
    while t < t1:
        for l in lungs:
            key_scale(l, [(t, base), (t + period / 2, (base[0] * (1 + amp), base[1] * (1 + amp), base[2] * (1 + amp * 0.6)))])
        t += period
    for l in lungs:
        key_scale(l, [(t, base)])


def s13_diaphragm():
    """32.16-36.0 The diaphragm is next: it flashes red, breathing slows and stops."""
    xray_set()
    h, rig, _, bw = xray_human(arm_fwd=False, rot180=False)
    lungs, dm, c = chest_parts(bw)
    base = (0.05, 0.045, 0.1)
    breathe(lungs, 32.16, 34.6, 0.8, 0.12, base)
    for l in lungs:
        key_scale(l, [(35.36, base)])
    set_color_keys(dm, [(32.3, (0.9, 0.2, 0.2)), (32.45, (1, 0.02, 0.01))])
    set_emit_keys(dm, [(32.3, 1.0), (32.45, 8.0), (32.9, 3.0), (33.3, 7.0), (33.8, 3.0), (34.3, 6.0), (35.36, 4.0)])
    cam, tgt = camera(lens=40, fstop=0)
    move(cam, tgt, [(32.16, c + Vector((0.35, -0.9, 0.15)), c), (34.0, c + Vector((0.2, -0.65, 0.0)), c + Vector((0, 0, -0.06))), (36.0, c + Vector((0.12, -0.5, -0.04)), c + Vector((0, 0, -0.09)))])
    return 32.16, 36.0

def s14_antivenom():
    """36.0-37.92 And there's no antivenom: an empty slot on a lit shelf."""
    reset()
    dark_world((0.003, 0.003, 0.004))
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -0.01)); sh = bpy.context.object
    sh.scale = (0.7, 0.18, 0.02); assign(sh, mat_basic('steel', (0.6, 0.62, 0.65), rough=0.25, metal=1.0))
    glass = mat_basic('glass', (0.95, 0.97, 1.0), rough=0.02, trans=1.0, ior=1.5)
    liq = mat_basic('liq', (0.2, 0.55, 0.9), rough=0.1, trans=0.7, emit=(0.2, 0.5, 1), emit_str=0.3)
    xs = [-0.24, -0.12, 0.0, 0.12, 0.24]
    for x in xs:
        if x == 0.0:
            continue
        bpy.ops.mesh.primitive_cylinder_add(radius=0.035, depth=0.14, location=(x, 0, 0.07), vertices=32)
        v = bpy.context.object; assign(v, glass); smooth(v)
        v.modifiers.new('b', 'BEVEL').width = 0.008
        bpy.ops.mesh.primitive_cylinder_add(radius=0.03, depth=0.09, location=(x, 0, 0.05), vertices=32)
        assign(bpy.context.object, liq)
    ring = mat_emit('slot', (1, 0.05, 0.02), 6.0)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.04, minor_radius=0.002, location=(0, 0, 0.002))
    assign(bpy.context.object, ring)
    set_emit_keys(ring, [(36.0, 1.0), (36.56, 9.0), (37.0, 3.0), (37.4, 8.0), (37.92, 3.0)])
    lab = text3d('ANTIVENOM', size=0.035, extrude=0.003, mat=mat_emit('lab', (1, 1, 1), 1.5), loc=(0, -0.095, 0.0), rot=(R(90), 0, 0))
    area_light((0, -0.2, 0.5), (0, 0, 0.05), energy=12, size=0.4, col=(1, 0.97, 0.95))
    red_l = point_light((0.3, 0.2, 0.3), 0, (1, 0.05, 0.02), 0.1)
    for t, e in [(36.0, 0), (36.56, 40), (37.0, 5), (37.4, 35), (37.92, 5)]:
        red_l.data.energy = e; red_l.data.keyframe_insert('energy', frame=F(t))
    cam, tgt = camera(lens=50, fstop=2.0)
    cam.data.dof.focus_distance = 0.45
    move(cam, tgt, [(36.0, (0.15, -0.8, 0.25), (0, 0, 0.05)), (37.92, (0.03, -0.6, 0.14), (0, 0, 0.04))])
    return 36.0, 37.92


def s15_half():
    """37.92-40.48 Lying still is only half the answer: STAY STILL with a half-lit bar."""
    beach()
    m = mat_basic('st', (0.95, 0.95, 0.95), rough=0.25, emit=(1, 0.95, 0.85), emit_str=0.6)
    t = text3d('STAY STILL', size=0.1, extrude=0.018, mat=m, loc=(0, 0, 0.32))
    on = mat_basic('on', (0.1, 0.9, 0.3), rough=0.3, emit=(0.1, 1, 0.3), emit_str=0.0)
    off = mat_basic('off', (0.15, 0.15, 0.15), rough=0.4)
    for x, mm in ((-0.16, on), (0.16, off)):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, 0, 0.16)); b = bpy.context.object
        b.scale = (0.3, 0.03, 0.05); b.modifiers.new('bv', 'BEVEL').width = 0.01; assign(b, mm)
    set_emit_keys(on, [(39.1, 0.0), (39.3, 4.0), (40.48, 3.0)])
    cam, tgt = camera(lens=50, fstop=4.0, focus_obj=t)
    move(cam, tgt, [(37.92, (0.3, -1.9, 0.4), (0, 0, 0.26)), (40.48, (0.05, -1.5, 0.3), (0, 0, 0.24))])
    return 37.92, 40.48


def s16_wrap():
    """40.48-41.92 Wrap the arm tight: a bandage winds up the forearm."""
    xray_set()
    h, rig, _, bw = xray_human()
    a, b = bw('wrist.R'), bw('lowerarm01.R')
    d = (b - a).normalized()
    bm = mat_basic('band', (0.92, 0.9, 0.86), rough=0.8, sss=0.1)
    n = 12
    for i in range(n):
        p = a + (b - a) * (0.05 + 0.85 * i / (n - 1))
        r = 0.026 + 0.012 * i / (n - 1)
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.006, location=p)
        o = bpy.context.object; o.rotation_mode = 'QUATERNION'
        q = d.to_track_quat('Z', 'Y'); q.rotate(__import__('mathutils').Euler((0, R(10), 0))); o.rotation_quaternion = q
        assign(o, bm)
        t0 = 40.6 + i * 0.09
        key_scale(o, [(t0 - 0.01, (0.001,) * 3), (t0 + 0.12, (1.08, 1.08, 1.4)), (t0 + 0.2, (1, 1, 1.3))])
    mid = (a + b) / 2
    area_light(mid + Vector((0.3, -0.3, 0.5)), mid, energy=20, size=0.5)
    cam, tgt = camera(lens=40, fstop=0)
    move(cam, tgt, [(40.48, mid + Vector((0.55, -0.2, 0.4)), mid), (41.92, mid + Vector((0.45, -0.3, 0.32)), mid)])
    return 40.48, 41.92

def s17_hospital():
    """41.92-43.44 Carried to a hospital: on a stretcher, ceiling lights rush past."""
    reset()
    dark_world((0.01, 0.01, 0.012))
    wall = mat_basic('wall', (0.8, 0.82, 0.85), rough=0.6)
    for loc, sc in [((0, 10, 2.6), (2.4, 24, 0.05)), ((-1.2, 10, 1.3), (0.05, 24, 2.6)), ((1.2, 10, 1.3), (0.05, 24, 2.6)), ((0, 10, 0), (2.4, 24, 0.05))]:
        bpy.ops.mesh.primitive_cube_add(size=1, location=loc); b = bpy.context.object; b.scale = sc; assign(b, wall)
    lm = mat_emit('panel', (1, 0.98, 0.95), 18)
    for k in range(12):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, k * 1.8, 2.57)); b = bpy.context.object
        b.scale = (0.5, 1.0, 0.02); assign(b, lm)
    flash = point_light((0, 3, 1.8), 0, (1, 0.05, 0.05), 0.3)
    for i in range(6):
        t = 41.92 + i * 0.25
        flash.data.color = (1, 0.05, 0.05) if i % 2 == 0 else (0.1, 0.2, 1)
        flash.data.keyframe_insert('color', frame=F(t))
        for dt, e in ((0, 300), (0.12, 20)):
            flash.data.energy = e; flash.data.keyframe_insert('energy', frame=F(t + dt))
    cam, tgt = camera(lens=24, fstop=0)
    move(cam, tgt, [(41.92, (0, -1, 0.9), (0, 2.0, 2.4)), (43.44, (0, 6.5, 0.9), (0, 9.5, 2.4))], 'LINEAR')
    shake(cam, 41.92, 43.44, amp=0.02)
    return 41.92, 43.44


def s18_machine():
    """43.44-47.2 A machine breathes for you until the venom wears off."""
    xray_set()
    h, rig, _, bw = xray_human(arm_fwd=False, rot180=False)
    lungs, dm, c = chest_parts(bw)
    period = 1.25
    breathe(lungs, 43.44, 47.2, period, 0.14, (0.05, 0.045, 0.1))
    set_color_keys(dm, [(43.44, (1, 0.05, 0.02)), (45.6, (1, 0.05, 0.02)), (46.4, (0.3, 0.75, 1.0))])
    set_emit_keys(dm, [(43.44, 4.0), (46.4, 1.2)])
    rm = mat_basic('bell', (0.15, 0.6, 0.9), rough=0.3, emit=(0.2, 0.6, 1), emit_str=0.8)
    bl = c + Vector((0.4, 0.3, -0.35))
    bel = link(bpy.data.objects.new('bel', None)); bel.location = bl
    for i in range(8):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.07, minor_radius=0.012)
        r = bpy.context.object; assign(r, rm); r.parent = bel; r.location = (0, 0, i * 0.03)
    t = 43.44
    while t < 47.2:
        key_scale(bel, [(t, (1, 1, 1.0)), (t + period / 2, (1, 1, 0.55))])
        t += period
    gm = mat_basic('gl', (0.95, 0.97, 1.0), rough=0.05, trans=1.0)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.09, depth=0.3, location=bl + Vector((0, 0, 0.12))); assign(bpy.context.object, gm)
    mouth = bw('head') + Vector((0, -0.09, -0.02))
    curve([tuple(bl + Vector((0, 0, 0.28))), tuple(bl + Vector((-0.05, -0.1, 0.6))), tuple(mouth + Vector((0.12, -0.1, 0.05))), tuple(mouth)], bevel=0.01, mat=gm)
    text3d('VENT  12 / min', size=0.035, extrude=0.002, mat=mat_emit('scr', (0.2, 1, 0.4), 3.0), loc=bl + Vector((0, -0.1, 0.33)), rot=(R(90), 0, 0))
    cam, tgt = camera(lens=35, fstop=0)
    move(cam, tgt, [(43.44, c + Vector((-0.3, -1.1, 0.15)), c + Vector((0.1, 0, 0))), (47.2, c + Vector((0.05, -1.2, 0.1)), c + Vector((0.12, 0, -0.02)))])
    return 43.44, 47.2

def s19_end():
    """47.2-49.6 Back on the beach: the tide washes over the shell. Would you have run?"""
    beach(elev=5)
    sh = cone_shell(scale=0.045, loc=(0, 0, 0.018), rot=(0, R(90), R(-20)))
    w = water_sheet(z=0.012, size=3, col=(0.85, 0.95, 0.95))
    w.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value = 0.75
    w.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.08
    key_loc(w, [(47.2, (0, 3.2, 0.012)), (48.6, (0, 1.35, 0.012)), (49.6, (0, 1.5, 0.008))])
    cam, tgt = camera(lens=50, fstop=1.8, focus_obj=sh)
    move(cam, tgt, [(47.2, (-0.15, -0.4, 0.1), (0, 0.05, 0.02)), (49.6, (-0.07, -0.22, 0.07), (0, 0.03, 0.02))])
    return 47.2, 49.6


SHOTS = {k: v for k, v in globals().items() if k[:1] == 's' and k[1:3].isdigit()}

if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    t0, t1 = SHOTS[a[0]]()
    if a[1] == 'still':
        still(float(a[2]), a[3])
    else:
        os.makedirs(a[2], exist_ok=True)
        render(t0, t1, a[2])
