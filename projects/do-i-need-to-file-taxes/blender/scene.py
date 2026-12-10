"""3D version of the IRS tax Short, built and animated entirely in code for Blender 4.0 (Eevee).
Stick-figure look from the repo's stick-figure skill: big white head with a face, black stick limbs, thick ink
outlines, bright saturated world. One hub set (the IRS receipt machine) plus small sets along X for each beat.
Run: blender -b -P scene.py -- [render START END | still T1,T2,...]"""
import bpy, bmesh, math, sys, os, json
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
FONT = os.path.join(HERE, "Anton.ttf")
WORDS = json.load(open(os.path.join(PROJ, "words.json")))
END = WORDS["duration"]
FPS = 30
def F(t): return int(round(t * FPS)) + 1
DT = 1 / FPS    # keys closer than one frame overwrite each other

# ------------------------------------------------------------------ scene setup
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.engine = "BLENDER_EEVEE"
S.render.resolution_x, S.render.resolution_y = 1080, 1920
S.render.resolution_percentage = int(os.environ.get("PCT", "100"))
S.render.fps = FPS
S.frame_start, S.frame_end = 1, F(END)
S.eevee.taa_render_samples = int(os.environ.get("SAMPLES", "24"))
S.eevee.use_gtao = True; S.eevee.gtao_distance = 1.2
S.eevee.use_bloom = True; S.eevee.bloom_intensity = .04; S.eevee.bloom_threshold = 1.2
S.eevee.use_soft_shadows = True; S.eevee.shadow_cube_size = "1024"; S.eevee.shadow_cascade_size = "2048"
S.view_settings.view_transform = "Standard"; S.view_settings.look = "None"
S.render.image_settings.file_format = "PNG"
W = bpy.data.worlds.new("W"); S.world = W; W.use_nodes = True
W.node_tree.nodes["Background"].inputs[0].default_value = (0.42, 0.72, 0.95, 1); W.node_tree.nodes["Background"].inputs[1].default_value = .9
FNT = bpy.data.fonts.load(FONT)

def hexc(h, a=1):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for x in c) + (a,)

MATS = {}
def mat(color, emit=0.0, rough=.55, name=None):
    key = name or f"{color}_{emit}_{rough}"
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new(key); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hexc(color); b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = hexc(color); b.inputs["Emission Strength"].default_value = emit
    MATS[key] = m; return m

INK = mat("#221C22", rough=.9, name="ink")
OUTL = bpy.data.materials.new("outline"); OUTL.use_nodes = True; OUTL.use_backface_culling = True
_ob = OUTL.node_tree.nodes["Principled BSDF"]; _ob.inputs["Base Color"].default_value = hexc("#221C22"); _ob.inputs["Roughness"].default_value = 1

def outline(o, w=.03):
    """Inverted-hull ink outline (the stick-figure look in 3D)."""
    if o.type not in ("MESH", "CURVE", "FONT"): return o
    o.data.materials.append(OUTL)
    m = o.modifiers.new("ol", "SOLIDIFY"); m.thickness = w; m.offset = 1; m.use_flip_normals = True
    m.material_offset = len(o.data.materials) - 1; m.use_rim = False
    return o

def link(o, parent=None):
    if o.name not in S.collection.objects: pass
    if parent: o.parent = parent
    return o

def new_obj(fn, **kw):
    fn(**kw); o = bpy.context.active_object; return o

def box(loc, size, m, bevel=.08, parent=None, ol=.03):
    o = new_obj(bpy.ops.mesh.primitive_cube_add, location=loc); o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel: b = o.modifiers.new("bv", "BEVEL"); b.width = bevel; b.segments = 4
    o.data.materials.append(m); o.parent = parent
    if ol: outline(o, ol)
    bpy.ops.object.shade_smooth(); return o

def cyl(loc, r, depth, m, rot=(0, 0, 0), parent=None, ol=.03, verts=32):
    o = new_obj(bpy.ops.mesh.primitive_cylinder_add, radius=r, depth=depth, location=loc, rotation=rot, vertices=verts)
    o.data.materials.append(m); o.parent = parent
    if ol: outline(o, ol)
    bpy.ops.object.shade_smooth(); return o

def sph(loc, r, m, parent=None, ol=.03, scale=(1, 1, 1)):
    o = new_obj(bpy.ops.mesh.primitive_uv_sphere_add, radius=r, location=loc, segments=32, ring_count=16)
    o.scale = scale; o.data.materials.append(m); o.parent = parent
    if ol: outline(o, ol)
    bpy.ops.object.shade_smooth(); return o

def txt(body, loc, size, m, extrude=.06, align="CENTER", rot=(math.pi / 2, 0, 0), parent=None, ol=.02):
    bpy.ops.object.text_add(location=loc, rotation=rot); o = bpy.context.active_object
    o.data.body = body; o.data.font = FNT; o.data.size = size; o.data.extrude = extrude
    o.data.align_x = align; o.data.align_y = "CENTER"; o.data.materials.append(m); o.parent = parent
    if ol: outline(o, ol)
    return o

def empty(loc=(0, 0, 0), parent=None, name="E"):
    o = bpy.data.objects.new(name, None); S.collection.objects.link(o); o.location = loc; o.parent = parent; return o

# ------------------------------------------------------------------ keyframe helpers
def k(o, path, t, val, interp="BEZIER"):
    setattr(o, path, val) if not isinstance(val, (tuple, list)) else setattr(o, path, val)
    o.keyframe_insert(path, frame=F(t))
    if o.animation_data and o.animation_data.action:
        for fc in o.animation_data.action.fcurves:
            if fc.data_path == path:
                for kp in fc.keyframe_points:
                    if int(kp.co[0]) == F(t): kp.interpolation = interp

def pop(o, t_on, t_off=None, s=1.0, over=1.18):
    """Scale pop in at t_on (0 -> overshoot -> s), optional shrink out at t_off."""
    k(o, "scale", min(0, t_on - .01), (0, 0, 0)); k(o, "scale", t_on, (0, 0, 0))
    k(o, "scale", t_on + .12, (s * over,) * 3); k(o, "scale", t_on + .22, (s,) * 3)
    if t_off is not None:
        k(o, "scale", t_off - .12, (s,) * 3); k(o, "scale", t_off, (0, 0, 0))

def slam(o, t, s=1.0):
    """Stamp: drops from big to size with a hard landing."""
    k(o, "scale", min(0, t - .01), (0, 0, 0)); k(o, "scale", t - DT, (0, 0, 0), "CONSTANT")
    k(o, "scale", t, (s * 2.2,) * 3); k(o, "scale", t + .12, (s * .94,) * 3); k(o, "scale", t + .2, (s,) * 3)

# ------------------------------------------------------------------ the stickman
WHITE = mat("#FFFFFF", rough=.4, name="headwhite")
POSE_KEYS = ("lsh", "lel", "rsh", "rel", "lhip", "lkn", "rhip", "rkn", "lean", "tilt", "turn")
POSES = dict(   # degrees; shoulder 0 = arm hanging, + = arm out to the side/up; elbow + = bend up
    idle=dict(lsh=8, lel=8, rsh=8, rel=8),
    shrug=dict(lsh=55, lel=95, rsh=55, rel=95, tilt=8),
    shock=dict(lsh=120, lel=40, rsh=120, rel=40, lean=-6),
    think=dict(lsh=10, lel=5, rsh=35, rel=140, tilt=-10),
    point=dict(lsh=8, lel=8, rsh=88, rel=0, turn=-20),
    cheer=dict(lsh=150, lel=10, rsh=150, rel=10, lhip=6, rhip=6),
    sad=dict(lsh=4, lel=4, rsh=4, rel=4, lean=10, tilt=14),
    worried=dict(lsh=30, lel=130, rsh=30, rel=130, lean=4),
    hold=dict(lsh=8, lel=8, rsh=40, rel=95),
    show=dict(lsh=8, lel=8, rsh=150, rel=20),
    laptop=dict(lsh=35, lel=70, rsh=35, rel=70),
    phone=dict(lsh=8, lel=8, rsh=30, rel=120, tilt=-12),
)
FACES = ("smile", "open", "sad", "flat")

def stickman(name, shirt=None, hat=None):
    root = empty(name=name)
    pel = empty((0, 0, .95), root, name + "_pel")
    torso = empty((0, 0, 0), pel, name + "_torso")
    cyl((0, 0, .32), .055, .64, INK, parent=torso, ol=0)
    if shirt: cyl((0, 0, .32), .16, .5, mat(shirt), parent=torso, ol=.025)
    head = empty((0, 0, .98), torso, name + "_head")
    sph((0, 0, 0), .34, WHITE, parent=head, ol=.035)
    for x in (-.11, .11): sph((x, -.31, .06), .05, INK, parent=head, ol=0, scale=(1, .6, 1.35))
    faces = {}
    def half_torus(z, keep_lower):
        o = new_obj(bpy.ops.mesh.primitive_torus_add, major_radius=.09, minor_radius=.018, location=(0, -.31, z), rotation=(math.pi / 2, 0, 0))
        bm = bmesh.new(); bm.from_mesh(o.data)            # local y is screen-up after the 90 deg turn
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if (v.co.y > .005 if keep_lower else v.co.y < -.005)], context="VERTS")
        bm.to_mesh(o.data); bm.free(); o.data.materials.append(INK); o.parent = head; return o
    faces["smile"] = half_torus(-.08, True)
    faces["open"] = sph((0, -.3, -.12), .075, INK, parent=head, ol=0, scale=(1, .5, 1.2))
    faces["sad"] = half_torus(-.2, False)
    faces["flat"] = cyl((0, -.32, -.12), .016, .16, INK, rot=(0, math.pi / 2, 0), parent=head, ol=0)
    if hat: cyl((0, 0, .3), .3, .14, mat(hat), parent=head); cyl((0, -.05, .24), .4, .03, mat(hat), parent=head)
    joints = {}
    def limb(key, side, z, l1, l2, arm):
        sh = empty((side * (.06 if arm else .09), 0, z), torso if arm else pel, f"{name}_{key}")
        cyl((0, 0, -l1 / 2), .045, l1, INK, parent=sh, ol=0)
        el = empty((0, 0, -l1), sh, f"{name}_{key}2")
        cyl((0, 0, -l2 / 2), .042, l2, INK, parent=el, ol=0)
        sph((0, 0, -l2), .075 if arm else .085, WHITE if arm else INK, parent=el, ol=.02 if arm else 0, scale=(1, 1, 1) if arm else (1, 1.8, .6))
        return sh, el
    joints["lsh"], joints["lel"] = limb("ls", -1, .6, .42, .4, True)
    joints["rsh"], joints["rel"] = limb("rs", 1, .6, .42, .4, True)
    joints["lhip"], joints["lkn"] = limb("lh", -1, 0, .48, .47, False)
    joints["rhip"], joints["rkn"] = limb("rh", 1, 0, .48, .47, False)
    # drop shadow blob
    sh = new_obj(bpy.ops.mesh.primitive_circle_add, radius=.45, fill_type="NGON", location=(0, 0, .005)); sh.data.materials.append(mat("#000000", rough=1, name="shadowblob")); sh.parent = root
    sh.scale = (1, .55, 1)
    return dict(root=root, pel=pel, torso=torso, head=head, faces=faces, j=joints)

def pose(man, t, name, face="smile", blend=.25):
    """Keyframe a pose (arms in the X-Z plane facing the camera) and a face at time t."""
    p = dict(POSES["idle"]); p.update(POSES[name]); r = math.radians
    j = man["j"]
    for key, sgn in (("lsh", -1), ("rsh", 1)):
        k(j[key], "rotation_euler", t, (0, sgn * r(p.get(key, 0)) * -1 * -1, 0))
    for key, sgn in (("lel", -1), ("rel", 1)):
        k(j[key], "rotation_euler", t, (0, sgn * r(p.get(key, 0)), 0))
    for key, sgn in (("lhip", -1), ("rhip", 1)):
        k(j[key], "rotation_euler", t, (0, sgn * r(p.get(key, 0)), 0))
    k(man["torso"], "rotation_euler", t, (r(p.get("lean", 0)), 0, r(p.get("turn", 0))))
    k(man["head"], "rotation_euler", t, (0, r(p.get("tilt", 0)), 0))
    for f, o in man["faces"].items():
        k(o, "scale", t, (1, 1, 1) if f == face else (0, 0, 0), "CONSTANT")

def place(man, t, loc, rot_z=0):
    k(man["root"], "location", t, loc, "CONSTANT"); k(man["root"], "rotation_euler", t, (0, 0, rot_z), "CONSTANT")

def bob(man, t0, t1):
    """Idle life: a small breathing bob every 0.6 s so nobody is ever frozen."""
    t = t0
    while t < t1:
        k(man["pel"], "location", t, (0, 0, .95)); k(man["pel"], "location", t + .3, (0, 0, .975)); t += .6

# ------------------------------------------------------------------ hub set: the IRS receipt machine (x = 0)
FLOOR = mat("#F6E7CF", rough=.8, name="floor")
bpy.ops.mesh.primitive_plane_add(size=1200, location=(135, 0, 0)); bpy.context.active_object.data.materials.append(FLOOR)
WALL = mat("#8FD0F2", rough=.9, name="wall")
bpy.ops.mesh.primitive_plane_add(size=1200, location=(135, 4.6, 0), rotation=(math.pi / 2, 0, 0)); bpy.context.active_object.data.materials.append(WALL)

NAVY, GOLD, RED, GREEN, BLUE, PAPER = mat("#2E3F7F"), mat("#F2C14E", rough=.3), mat("#E5484D"), mat("#2FBF71"), mat("#3B6FD8"), mat("#FBF8F1", rough=.7)
MACH = empty((0, 2, 0), name="machine")
box((0, 0, 3.6), (6.2, 3, 5.2), NAVY, .35, MACH, ol=.05)
box((0, -1.55, 5.1), (4.6, .2, 1.4), mat("#22306A"), .1, MACH)
txt("IRS", (0, -1.72, 5.1), 1.25, GOLD, .12, parent=MACH)
LAMPS = [sph((x, -1.4, 6.35), .28, mat("#FF4D4D", emit=4, name="lamp"), MACH) for x in (-2.4, 2.4)]
box((0, -1.6, 3.55), (4.2, .3, .38), mat("#0B0E18"), .08, MACH)            # paper slot
txt("YOUR 2026", (0, -1.66, 4.05), .32, mat("#FFFFFF", emit=.6, name="slotlbl"), .02, parent=MACH, ol=0)
# receipt: a tall paper sheet from the slot down to the floor, then a curled pile
REC_W, REC_TOP = 3.6, 3.45
rec = box((0, .32 - 1.6 + 2, REC_TOP / 2 + .02), (REC_W, .04, REC_TOP), PAPER, .01, None, ol=.02)
rec.location = (0, .3, REC_TOP / 2)
PILE = [cyl((dx, -.2 - abs(dx) * .3, .14), .2 + i * .03, 3.4, PAPER, rot=(0, math.pi / 2, 0), ol=.02) for i, dx in enumerate((0, .15, -.1))]
for i, pc in enumerate(PILE): pc.scale = (1, 1, .6); pc.location.y = -.1 - i * .35

LINES = [
    (0.32, "PAYCHECK", "$11,200", "#1B1B22"), (0.74, "SIDE GIGS", "$2,400", "#1B1B22"), (1.22, "APP SALES", "$2,300", "#1B1B22"),
    (1.46, "TOTAL INCOME", "$15,900", "#1B1B22"),
    (6.86, "[X] SINGLE", "", "#1B1B22"), (7.34, "[X] UNDER 65", "", "#1B1B22"), (9.14, "[X] UNDER $16,100", "", "#1B1B22"),
    (13.7, "EMPLOYER >> IRS", "W-2", "#3B6FD8"), (14.46, "BANK >> IRS", "1099", "#3B6FD8"), (15.2, "APPS >> IRS", "1099-K", "#3B6FD8"),
    (18.5, "SIDE HUSTLE", "$400", "#E5484D"), (25.44, "TAX OWED", "$0.00", "#2FBF71"), (26.46, "BUT YOU LOSE:", "", "#E5484D"),
    (27.62, "WITHHELD TAX", "REFUND", "#E5484D"), (30.62, "EARNED INCOME CREDIT", "CASH", "#E5484D"),
    (35.32, "PROOF OF INCOME", "NONE", "#E5484D"), (44.52, "TRANSCRIPT", "", "#3B6FD8"),
    (45.96, "FORM W-2", "FOUND", "#3B6FD8"), (46.86, "FORM 1099", "FOUND", "#3B6FD8"),
]
LH, Y_REC = .4, .26
times = [l[0] for l in LINES]
for i, (t, lab, val, col) in enumerate(LINES):
    m = mat(col, rough=.6)
    row = empty((0, Y_REC, 0), name=f"row{i}")
    a = txt(lab, (-REC_W / 2 + .2, 0, 0), .27, m, .01, "LEFT", parent=row, ol=0)
    if val: txt(val, (REC_W / 2 - .2, 0, 0), .27, m, .01, "RIGHT", parent=row, ol=0)
    # each later print pushes this row down one line; rows below the floor shrink away
    later = [x for x in times if x > t]
    zs = REC_TOP - .28
    k(row, "scale", 0, (0, 0, 0), "CONSTANT"); k(row, "scale", t - DT, (0, 0, 0), "CONSTANT"); k(row, "scale", t, (1, 1, 1), "CONSTANT")
    k(row, "location", 0, (0, Y_REC, zs + .3)); k(row, "location", t - DT, (0, Y_REC, zs + .3)); k(row, "location", t + .18, (0, Y_REC, zs))
    for n, lt in enumerate(later, 1):
        z = zs - n * LH
        k(row, "location", lt, (0, Y_REC, z + LH)); k(row, "location", lt + .18, (0, Y_REC, z))
        if z < .35: k(row, "scale", lt + .1, (1, 1, 1)); k(row, "scale", lt + .18, (0, 0, 0)); break

SAM = stickman("sam")

# ------------------------------------------------------------------ beat sets along X
SETS = {}
def set_at(i): return Vector((i * 30, 0, 0))

# set 1: rule check (x=30): money stack under a laser line at $16,100
b = set_at(1)
stack = empty(b + Vector((.85, 0, 0)), name="stack")
BILL = mat("#7BC67E", rough=.6, name="bill")
for i in range(14):
    o = box((0, 0, .09 + i * .16), (1.4, .7, .14), BILL, .03, stack, ol=.02)
    pop(o, 8.58 + i * .07, None)
laser = cyl(b + Vector((.85, 0, 2.45)), .035, 2.6, mat("#FF3B3B", emit=6, name="laser"), rot=(0, math.pi / 2, 0), ol=0)
pop(laser, 9.14, None)
lt_ = txt("$16,100", b + Vector((.85, -.3, 2.85)), .38, mat("#FF3B3B", emit=1.2, name="lasertxt"), .04); pop(lt_, 9.3)
cnt = txt("$0", b + Vector((.85, -.5, -.0 + .02)), .3, GREEN, .03); cnt.rotation_euler = (math.pi / 2, 0, 0); cnt.location.z = .35
st1 = txt("DON'T HAVE TO FILE*", b + Vector((0, -1.2, 3.45)), .32, GREEN, .08); st1.rotation_euler = (math.pi / 2, 0, -.06); slam(st1, 10.92)

# set 2: the trap (x=60): three sources fire paper slips into a mini IRS box
b = set_at(2)
ast = txt("*", b + Vector((0, -1, 3.2)), 3.0, RED, .4); ast.rotation_euler = (math.pi / 2, 0, 0); slam(ast, 13.04)
k(ast, "scale", 13.5, (1, 1, 1)); k(ast, "scale", 13.65, (0, 0, 0))
mini = box(b + Vector((0, 3, 2.6)), (2.6, 1.6, 1.6), NAVY, .2); mtx = txt("IRS", b + Vector((0, 2.15, 2.6)), .7, GOLD, .06)
for o in (mini, mtx): pop(o, 13.55)
SRC = []
for i, (t, lab, form, x) in enumerate(((13.7, "EMPLOYER", "W-2", -2.2), (14.46, "BANK", "1099", 0), (15.2, "PAYMENT APPS", "1099-K", 2.2))):
    pad = box(b + Vector((x, -.5, .35)), (1.9, 1.1, .7), mat("#FFFFFF"), .12); lb = txt(lab, b + Vector((x, -1.08, .38)), .22 if len(lab) > 6 else .28, INK, .02, ol=0)
    for o in (pad, lb): pop(o, t)
    slip = box(b + Vector((x, -.5, 1.0)), (.9, .05, .6), PAPER, .02); ft = txt(form, Vector((0, -.05, 0)), .26, BLUE, .01, parent=slip, ol=0)
    ft.location = (0, -.04, 0)
    pop(slip, t + .1)
    k(slip, "location", t + .35, b + Vector((x, -.5, 1.0))); k(slip, "location", 15.96 + i * .15, b + Vector((0, 2.2, 2.6)))
    k(slip, "rotation_euler", t + .35, (0, 0, 0)); k(slip, "rotation_euler", 15.96 + i * .15, (0, math.radians(360 * (1 if i % 2 else -1)), 0))
    k(slip, "scale", 15.96 + i * .15, (1, 1, 1)); k(slip, "scale", 16.1 + i * .15, (0, 0, 0))

# set 3: $400 side hustle (x=90)
b = set_at(3)
lap = box(b + Vector((-.55, -.55, 1.2)), (.8, .5, .06), mat("#C9D2E8"), .02)
scr = box(b + Vector((-.55, -.32, 1.48)), (.8, .05, .55), mat("#5B8DEF", emit=.8, name="screen"), .02)
c400 = txt("$0", b + Vector((.9, -.3, 2.7)), .9, GOLD, .15)
st3 = txt("MUST FILE", b + Vector((.3, -1.4, 3.4)), .5, RED, .1); st3.rotation_euler = (math.pi / 2, 0, .08); slam(st3, 20.84)

# set 4: mailbox (x=120)
b = set_at(4)
post = cyl(b + Vector((1.2, .2, .8)), .08, 1.6, mat("#7A5233"))
mbox = box(b + Vector((1.2, .2, 1.85)), (1.0, 1.4, .7), mat("#4A6FA5"), .3)
flag = empty(b + Vector((1.75, .2, 1.85)), name="flag"); box((0, 0, .3), (.06, .06, .6), RED, .01, flag); box((0, 0, .55), (.06, .3, .22), RED, .01, flag)
k(flag, "rotation_euler", 24.25, (math.radians(-90), 0, 0)); k(flag, "rotation_euler", 24.45, (0, 0, 0))
env = box(b + Vector((5, -1, 2.4)), (.9, .05, .55), PAPER, .02); et = txt("IRS NOTICE", (0, -.05, 0), .14, RED, .005, parent=env, ol=0); et.location = (0, -.04, -.05)
k(env, "location", 22.74, b + Vector((5, -1, 2.6))); k(env, "location", 23.35, b + Vector((1.2, -.6, 1.95)))
k(env, "rotation_euler", 22.74, (0, .6, .5)); k(env, "rotation_euler", 23.35, (0, 0, 0))
k(env, "location", 23.6, b + Vector((1.2, -.6, 1.95))); k(env, "location", 23.85, b + Vector((1.2, .2, 1.95)))

# set 5: owe zero / paycheck refund (x=150)
b = set_at(5)
zero = txt("$0", b + Vector((.8, -.4, 2.6)), 1.4, GREEN, .2); pop(zero, 25.44, 27.15)
cost = txt("COSTS YOU", b + Vector((.4, -.9, 1.2)), .48, RED, .08); slam(cost, 26.34); k(cost, "scale", 27.0, (1, 1, 1)); k(cost, "scale", 27.15, (0, 0, 0))
chk = box(b + Vector((.8, -.2, 1.9)), (1.8, .05, .9), mat("#DDEFD9"), .05); ct = txt("PAYCHECK", (0, -.05, 0), .26, mat("#2E5A33"), .01, parent=chk, ol=0); ct.location = (-.25, -.04, .22)
pop(chk, 27.2)
k(chk, "scale", 27.62, (1, 1, 1)); k(chk, "scale", 27.9, (.72, 1, 1))     # the tax bite: the paycheck shrinks
coin_m = GOLD
def coin(loc, r=.32):
    o = cyl(loc, r, .08, coin_m, rot=(math.pi / 2, 0, 0)); t = txt("$", (0, 0, 0), r * 1.2, mat("#B8860B"), .02, parent=o, ol=0)
    t.rotation_euler = (0, 0, 0); t.location = (0, 0, .05); return o
c1 = coin(b + Vector((1.6, -.3, 1.9)))
pop(c1, 27.7); k(c1, "location", 28.82, b + Vector((1.6, -.3, 1.9))); k(c1, "location", 29.7, b + Vector((-.6, -.8, 1.3)))
k(c1, "rotation_euler", 28.82, (math.pi / 2, 0, 0)); k(c1, "rotation_euler", 29.7, (math.pi / 2, 0, math.pi * 4))
st5 = txt("FILE = GET IT BACK", b + Vector((.2, -1.2, 3.25)), .3, GREEN, .07); st5.rotation_euler = (math.pi / 2, 0, -.05); slam(st5, 29.1)

# set 6: EITC jar (x=180)
b = set_at(6)
GLASS = bpy.data.materials.new("glass"); GLASS.use_nodes = True; GLASS.blend_method = "BLEND"
gb = GLASS.node_tree.nodes["Principled BSDF"]; gb.inputs["Base Color"].default_value = hexc("#CFEFFF"); gb.inputs["Alpha"].default_value = .35; gb.inputs["Roughness"].default_value = .05
jar = cyl(b + Vector((1.3, 0, 1.0)), .75, 2.0, GLASS, ol=.02)
gold = cyl(b + Vector((1.3, 0, .1)), .7, .2, GOLD, ol=0)
k(gold, "scale", 31.9, (1, 1, .1)); k(gold, "location", 31.9, b + Vector((1.3, 0, .1)))
k(gold, "scale", 33.0, (1, 1, 7)); k(gold, "location", 33.0, b + Vector((1.3, 0, .75)))
for i in range(10):
    c = coin(b + Vector((1.3 + (i % 3 - 1) * .35, 0, 5)), .2); t0 = 31.96 + i * .1
    k(c, "location", t0, b + Vector((1.3 + (i % 3 - 1) * .35, 0, 5))); k(c, "location", t0 + .5, b + Vector((1.3 + (i % 3 - 1) * .3, 0, .9)))
    k(c, "rotation_euler", t0, (math.pi / 2, 0, 0)); k(c, "rotation_euler", t0 + .5, (math.pi / 2, i, 6))
    k(c, "scale", t0 + .5, (1, 1, 1)); k(c, "scale", t0 + .55, (0, 0, 0))
tc = txt("TAX CREDIT", b + Vector((1.1, -.8, 2.45)), .34, INK, .04, ol=0); pop(tc, 30.62)
st6 = txt("ONLY IF YOU FILE", b + Vector((.1, -1.3, 3.25)), .32, RED, .08); st6.rotation_euler = (math.pi / 2, 0, .06); slam(st6, 32.64)

# set 7: apartment / car loan (x=210)
b = set_at(7)
LANDLORD = stickman("land", shirt="#2F3E5C", hat="#22223B")
place(LANDLORD, 0, b + Vector((1.55, 0, 0)), math.radians(-25))
house = box(b + Vector((-.2, 3, 1.2)), (2, 1.6, 2.4), mat("#F28C5A"), .1); roof = cyl(b + Vector((-.2, 3, 2.8)), 1.5, 2, mat("#C0392B"), rot=(math.pi / 2, 0, 0), verts=3)
car = box(b + Vector((-2.8, 2.5, .55)), (2.2, 1.1, .7), mat("#3FA7A0"), .25)
for o in (house, roof): pop(o, 33.86)
pop(car, 34.62)
proof = txt("PROOF?", b + Vector((1.3, -.3, 3.0)), .5, INK, .06, ol=0); pop(proof, 34.9, 36.0)
doc = box(b + Vector((0, 0, 0)), (.55, .04, .75), PAPER, .02); dt = txt("1040", (0, 0, 0), .2, BLUE, .01, parent=doc, ol=0); dt.location = (0, -.04, .1)
st7 = txt("APPROVED", b + Vector((0, -1.4, 3.3)), .5, GREEN, .1); st7.rotation_euler = (math.pi / 2, 0, -.07); slam(st7, 36.06)

# set 8: three years later (x=240)
b = set_at(8)
cal = box(b + Vector((1.3, .3, 2.0)), (1.6, .2, 1.5), PAPER, .1); bar = box(b + Vector((1.3, .2, 2.65)), (1.6, .25, .35), RED, .06)
yrs = []
for i, y in enumerate((2026, 2027, 2028, 2029)):
    o = txt(str(y), b + Vector((1.3, .1, 1.85)), .55, INK, .04, ol=0)
    t_on = 37.16 + i * .22
    k(o, "scale", 0, (0, 0, 0), "CONSTANT")
    if i == 0: k(o, "scale", 36.9, (1, 1, 1), "CONSTANT")
    else: k(o, "scale", t_on, (1, 1, 1), "CONSTANT")
    if i < 3: k(o, "scale", 37.16 + (i + 1) * .22, (0, 0, 0), "CONSTANT")
c8 = coin(b + Vector((-.2, -.6, 2.3)), .4)
pop(c8, 36.9); k(c8, "location", 38.58, b + Vector((-.2, -.6, 2.3))); k(c8, "location", 39.2, b + Vector((-.2, -.6, 1.0)))
k(c8, "scale", 38.58, (1, 1, 1)); k(c8, "scale", 39.2, (0, 0, 0))
DUST = mat("#9A9A9A", name="dust")
for i in range(16):
    d = sph(b + Vector((-.2, -.6, 2.3)), .05, DUST, ol=0); a = i * 2.39
    k(d, "scale", 38.57, (0, 0, 0), "CONSTANT"); k(d, "scale", 38.58, (1, 1, 1)); k(d, "scale", 39.3, (0, 0, 0))
    k(d, "location", 38.58, b + Vector((-.2, -.6, 2.3))); k(d, "location", 39.3, b + Vector((-.2 + 1.2 * math.cos(a), -.6 - .5 * math.sin(a), 2.3 + 1.2 * math.sin(a) - .6)))
gone = txt("GONE", b + Vector((-.2, -1, 3.2)), .6, RED, .08); pop(gone, 38.58)

# set 9: phone, transcript, the check (x=270)
b = set_at(9)
ph = box(b + Vector((0, -.3, 2.6)), (1.9, .14, 3.5), mat("#14182B"), .2, ol=.04)
screen = box(b + Vector((0, -.38, 2.6)), (1.7, .02, 3.2), mat("#FFFFFF", emit=.35, name="phscr"), .06, ol=0)
hdr = box(b + Vector((0, -.4, 3.95)), (1.7, .02, .42), mat("#3B6FD8", emit=.4, name="phhdr"), .03, ol=0)
ht = txt("IRS ONLINE ACCOUNT", b + Vector((0, -.43, 3.95)), .13, mat("#FFFFFF", emit=1, name="wtxt"), .005, ol=0)
for o in (ph, screen, hdr, ht): pop(o, 41.58)
rows = [("WAGE & INCOME", "", 44.52, "#3B6FD8"), ("TRANSCRIPT", "", 44.92, "#3B6FD8"), ("FORM W-2", "FOUND", 45.96, "#2FBF71"), ("FORM 1099", "FOUND", 46.86, "#2FBF71")]
for i, (l, v, t, c) in enumerate(rows):
    r = empty(b + Vector((0, -.42, 3.4 - i * .42)), name=f"ph{i}")
    txt(l, (-.75, 0, 0), .2, mat(c), .005, "LEFT", parent=r, ol=0)
    if v: txt(v, (.75, 0, 0), .2, mat(c), .005, "RIGHT", parent=r, ol=0)
    pop(r, t)
hl = box(b + Vector((0, -.41, 2.32)), (1.6, .01, .82), mat("#F2C14E", emit=1.5, name="hl"), .03, ol=0)
pop(hl, 48.44, 49.6)
q = txt("?", b + Vector((1.9, -.6, 3.2)), 1.4, mat("#FFFFFF"), .15, ol=.03); pop(q, 49.08, 50.65)
x_ = cyl(b + Vector((1.9, -.9, 3.3)), .07, 2.0, RED, rot=(0, math.radians(45), 0), ol=.02); pop(x_, 49.3, 50.65)
CHECK = empty(b + Vector((0, -1.0, 2.6)), name="check")
cyl((-.35, 0, -.25), .14, .9, GREEN, rot=(0, math.radians(45), 0), parent=CHECK, ol=.03)
cyl((.35, 0, .15), .14, 1.7, GREEN, rot=(0, math.radians(-35), 0), parent=CHECK, ol=.03)
slam(CHECK, 50.7, 1.2)

# ------------------------------------------------------------------ Sam's performance (set, pose, face) per beat
H0 = Vector((-2.6, -.8, 0))
BEATS = [   # (time, set index, offset, facing deg, pose, face)
    (0.0, 0, H0, 20, "shrug", "smile"), (2.4, 0, H0, 20, "shock", "open"), (4.16, 0, H0, 20, "idle", "flat"),
    (6.24, 1, Vector((-1.2, -.5, 0)), 15, "think", "flat"), (8.58, 1, Vector((-1.2, -.5, 0)), 15, "point", "smile"),
    (10.92, 1, Vector((-1.2, -.5, 0)), 15, "cheer", "smile"),
    (12.48, 2, Vector((-1.5, -2.6, 0)), 20, "idle", "flat"), (13.04, 2, Vector((-1.5, -2.6, 0)), 20, "shock", "open"),
    (13.7, 2, Vector((-1.5, -2.6, 0)), 20, "worried", "sad"),
    (17.8, 3, Vector((-.9, -.1, 0)), 10, "laptop", "smile"), (20.84, 3, Vector((-.9, -.1, 0)), 10, "worried", "open"),
    (22.06, 4, Vector((-1.3, -.6, 0)), 25, "idle", "flat"), (24.3, 4, Vector((-1.3, -.6, 0)), 25, "shock", "open"),
    (25.02, 5, Vector((-1.15, -.6, 0)), 20, "cheer", "smile"), (26.34, 5, Vector((-1.15, -.6, 0)), 20, "worried", "sad"),
    (27.2, 5, Vector((-1.15, -.6, 0)), 20, "sad", "sad"), (29.0, 5, Vector((-1.15, -.6, 0)), 20, "hold", "smile"),
    (30.3, 6, Vector((-1.1, -.5, 0)), 15, "think", "flat"), (31.96, 6, Vector((-1.1, -.5, 0)), 15, "cheer", "open"),
    (33.58, 7, Vector((-1.0, -.5, 0)), 25, "worried", "flat"), (35.22, 7, Vector((-1.0, -.5, 0)), 25, "show", "smile"),
    (36.9, 8, Vector((-1.8, -.5, 0)), 20, "sad", "sad"),
    (39.38, 0, H0, 20, "point", "flat"), (41.58, 9, Vector((-2.2, -.6, 0)), 30, "phone", "flat"),
    (49.08, 9, Vector((-2.2, -.6, 0)), 30, "shrug", "flat"), (50.7, 9, Vector((-2.2, -.6, 0)), 30, "cheer", "smile"),
]
for i, (t, si, off, rz, p, fc) in enumerate(BEATS):
    place(SAM, t, set_at(si) + off, math.radians(rz))
    pose(SAM, t, p, fc)
    nxt = BEATS[i + 1][0] if i + 1 < len(BEATS) else END
    if nxt - t > .7: pose(SAM, nxt - .25, p, fc)      # hold the pose, then move into the next
bob(SAM, 0, END)
bob(LANDLORD, 33, 37)
for t, p, fc in ((33.58, "think", "flat"), (34.9, "point", "flat"), (36.06, "cheer", "smile")): pose(LANDLORD, t, p, fc)
# the 1040 sits in Sam's raised hand during the proof beat
k(doc, "scale", 0, (0, 0, 0), "CONSTANT"); k(doc, "scale", 35.22, (1, 1, 1), "CONSTANT"); k(doc, "scale", 36.9, (0, 0, 0), "CONSTANT")
doc.location = set_at(7) + Vector((-.62, -.75, 2.95))
# laptop counter $0 -> $400 and the bills counter are text bodies driven per frame
def on_frame(scene, *_):
    t = (scene.frame_current - 1) / FPS
    u = min(1, max(0, (t - 18.5) / .9)); c400.data.body = f"${int(400 * (1 - (1 - u) ** 3))}"
    u = min(1, max(0, (t - 8.58) / 1.0)); cnt.data.body = f"${int(15900 * (1 - (1 - u) ** 3)):,}"
bpy.app.handlers.frame_change_pre.clear(); bpy.app.handlers.frame_change_pre.append(on_frame)
for i, l in enumerate(LAMPS):
    for t in range(0, int(END) + 1):
        k(l, "scale", t, (1, 1, 1)); k(l, "scale", t + .5, (.75, .75, .75))

# ------------------------------------------------------------------ lights
sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 3.2; sun.angle = math.radians(8); sun.color = (1, .96, .9)
so = bpy.data.objects.new("sun", sun); S.collection.objects.link(so); so.rotation_euler = (math.radians(50), math.radians(-12), math.radians(-28))
fill = bpy.data.lights.new("fill", "AREA"); fill.energy = 1800; fill.size = 30; fill.color = (.85, .92, 1)
fo = bpy.data.objects.new("fill", fill); S.collection.objects.link(fo)
k(fo, "location", 0, (0, -16, 10), "CONSTANT"); fo.rotation_euler = (math.radians(60), 0, 0)
for i in range(10): k(fo, "location", [0, 6.24, 12.48, 17.8, 22.06, 25.02, 30.3, 33.58, 36.9, 41.58][i], set_at(i) + Vector((0, -16, 10)), "CONSTANT")
k(fo, "location", 39.38, Vector((0, -16, 10)), "CONSTANT"); k(fo, "location", 41.58, set_at(9) + Vector((0, -16, 10)), "CONSTANT")

# ------------------------------------------------------------------ camera: one move per beat, cuts between sets
cam_d = bpy.data.cameras.new("cam"); cam_d.lens = 32; cam_d.sensor_fit = "VERTICAL"; cam_d.sensor_height = 36
cam_d.dof.use_dof = True; cam_d.dof.aperture_fstop = 2.8
cam = bpy.data.objects.new("cam", cam_d); S.collection.objects.link(cam); S.camera = cam
tgt = empty(name="target"); con = cam.constraints.new("TRACK_TO"); con.target = tgt; con.track_axis = "TRACK_NEGATIVE_Z"; con.up_axis = "UP_Y"
cam_d.dof.focus_object = tgt
def shot(t0, t1, si, p0, p1, a0, a1, cut=True):
    """Camera from p0 to p1 looking from a0 to a1 (set-relative) between t0 and t1; a hard cut in at t0."""
    o = set_at(si); ip = "CONSTANT" if cut else "BEZIER"
    k(cam, "location", t0, o + Vector(p0)); k(tgt, "location", t0, o + Vector(a0))
    k(cam, "location", t1 - DT, o + Vector(p1), "CONSTANT"); k(tgt, "location", t1 - DT, o + Vector(a1), "CONSTANT")   # hold, then cut
    cam.location = o + Vector(p1); tgt.location = o + Vector(a1)
shot(0, 4.3, 0, (-1.2, -9.5, 2.2), (-.8, -8.2, 2.4), (-.9, 0, 2.1), (-.6, 0, 2.3))
shot(4.3, 6.24, 0, (-.8, -8.2, 2.4), (0, -17, 4.5), (-.6, 0, 2.3), (0, 0, 3.6), cut=False)
shot(6.24, 12.48, 1, (-.2, -8.0, 2.1), (.2, -6.8, 2.2), (0, 0, 1.6), (.1, 0, 1.8))
shot(12.48, 13.6, 2, (0, -7.5, 3.0), (0, -6.0, 3.0), (0, 0, 2.6), (0, 0, 2.8))
shot(13.6, 17.8, 2, (-.6, -9.8, 3.2), (.6, -9.0, 3.4), (0, 0, 1.6), (0, .5, 2.0), cut=False)
shot(17.8, 22.06, 3, (-.2, -6.8, 2.0), (.4, -5.6, 2.2), (.2, 0, 1.6), (.4, 0, 1.8))
shot(22.06, 25.02, 4, (-.4, -6.6, 1.8), (.3, -5.8, 2.0), (0, 0, 1.4), (.3, 0, 1.6))
shot(25.02, 27.2, 5, (0, -7.2, 2.2), (0, -6.4, 2.2), (0, 0, 1.8), (0, 0, 1.8))
shot(27.2, 30.3, 5, (-.6, -6.6, 2.1), (.4, -6.0, 2.2), (.2, 0, 1.8), (.3, 0, 1.9), cut=False)
shot(30.3, 33.58, 6, (-.3, -7.0, 2.2), (.4, -6.2, 2.0), (.1, 0, 1.8), (.3, 0, 1.6))
shot(33.58, 36.9, 7, (0, -8.0, 2.4), (0, -7.0, 2.3), (0, 0, 1.9), (0, 0, 1.9))
shot(36.9, 39.38, 8, (-.2, -6.8, 2.2), (.2, -6.0, 2.1), (0, 0, 1.8), (.2, 0, 1.8))
shot(39.38, 41.58, 0, (0, -17, 4.5), (0, -11, 3.6), (0, 0, 3.6), (0, 0, 2.8))
shot(41.58, 48.4, 9, (-.6, -8.4, 2.6), (0, -5.0, 2.7), (-.4, 0, 2.3), (0, 0, 2.6))
shot(48.4, 51.36, 9, (0, -5.0, 2.7), (.3, -5.6, 2.8), (0, 0, 2.6), (.2, 0, 2.7), cut=False)
cam.location = set_at(0) + Vector((-1.2, -9.5, 2.2))

# ------------------------------------------------------------------ run
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(HERE, "frames")
if argv and argv[0] == "still":
    os.makedirs(os.path.join(HERE, "stills"), exist_ok=True)
    for t in argv[1].split(","):
        S.frame_set(F(float(t))); S.render.filepath = os.path.join(HERE, "stills", f"s{float(t):05.2f}.png")
        bpy.ops.render.render(write_still=True)
elif argv and argv[0] == "render":
    S.frame_start, S.frame_end = int(argv[1]), int(argv[2])
    S.render.filepath = os.path.join(OUT, "f_"); S.render.use_overwrite = False; S.render.use_placeholder = True
    bpy.ops.render.render(animation=True)
elif argv and argv[0] == "save":
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "scene.blend"))
