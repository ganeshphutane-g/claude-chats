"""THIMBLE — Blender rebuild (Cycles). Builds the character, the workbench world, lights, camera and the
proof-shot animation (6 s, 24 fps, lip-synced to the ElevenLabs VO), then saves thimble_proof.blend.
Run:  python build.py            (uses the `bpy` module)
Coordinates: Blender Z-up. Thimble stands at the origin facing -Y (toward camera). The ruler runs along +Y."""
import bpy, bmesh, math, json, os, random
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
WORDS = json.load(open(os.path.join(HERE, '..', 'thimble-3d', 'reel', 'audio', 'words.json')))
FPS, VO_OFF, END = 24, 0.6, 144
random.seed(7)
V = Vector
BRAND = dict(human=(0.78, 0.10, 0.03), ai=(0.05, 0.55, 1.0), felt=(0.66, 0.53, 0.36), felt2=(0.55, 0.40, 0.24),
             body=(0.035, 0.075, 0.27), kraft=(0.45, 0.26, 0.11), ruler=(0.72, 0.52, 0.25), night=(0.004, 0.006, 0.02))

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = END

# ------------------------------------------------------------------ helpers
def fcurves_of(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    try:
        from bpy_extras import anim_utils
        cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
        return list(cb.fcurves) if cb else []
    except Exception:
        return list(getattr(ad.action, 'fcurves', []))
def link(o, parent=None):
    if o.name not in sc.collection.objects: sc.collection.objects.link(o)
    if parent: o.parent = parent
    return o

def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); e.location = loc; e.empty_display_size = 0.05
    return link(e, parent)

def mesh_obj(name, bm, mat=None, parent=None, smooth=True, subsurf=0):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    if mat: me.materials.append(mat)
    if subsurf:
        m = o.modifiers.new('sub', 'SUBSURF'); m.levels = subsurf; m.render_levels = subsurf
    return link(o, parent)

def sphere(name, r, loc=(0, 0, 0), scale=(1, 1, 1), mat=None, parent=None, seg=32, ring=20, subsurf=1, rot=None):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=r)
    o = mesh_obj(name, bm, mat, parent, subsurf=subsurf); o.location = loc; o.scale = scale
    if rot: o.rotation_euler = rot
    return o

def cyl(name, r, depth, loc=(0, 0, 0), mat=None, parent=None, seg=40, bevel=0.0, rot=None):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=depth)
    o = mesh_obj(name, bm, mat, parent, smooth=True); o.location = loc
    if bevel:
        b = o.modifiers.new('bev', 'BEVEL'); b.width = bevel; b.segments = 3; b.limit_method = 'ANGLE'
        o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
    if rot: o.rotation_euler = rot
    return o

def basis_from_normal(n, up=V((0, 0, 1))):
    n = n.normalized(); x = up.cross(n)
    if x.length < 1e-4: x = V((1, 0, 0))
    x.normalize(); y = n.cross(x).normalized()
    return Matrix((x, y, n)).transposed()   # columns: x, y(up), z(normal)

def capsules(name, items, mat, parent=None):
    """items: (center, direction, length, radius) -> one mesh of stitched thread segments."""
    bm = bmesh.new()
    for c, d, length, r in items:
        d = V(d).normalized(); M = basis_from_normal(d).to_4x4()
        S = Matrix.Diagonal((r, r, length / 2 + r, 1))
        bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=6, radius=1, matrix=Matrix.Translation(V(c)) @ M @ S)
    return mesh_obj(name, bm, mat, parent)

def stitch_line(name, pts, mat, parent=None, seg=0.026, gap=0.9, r=0.0045, lift=None):
    """Running stitches along a polyline (pts are Vectors)."""
    # resample by arc length
    L = [0]
    for i in range(1, len(pts)): L.append(L[-1] + (pts[i] - pts[i - 1]).length)
    total = L[-1]; n = max(2, int(total / (seg * (1 + gap))))
    items = []
    for k in range(n):
        t = (k + 0.5) / n * total
        i = next(j for j in range(1, len(L)) if L[j] >= t)
        a = (t - L[i - 1]) / max(1e-6, L[i] - L[i - 1]); p = pts[i - 1].lerp(pts[i], a); d = pts[i] - pts[i - 1]
        if lift: p = p + lift(p)
        items.append((p, d, seg, r))
    return capsules(name, items, mat, parent)

# ------------------------------------------------------------------ materials
def nodes(mat):
    mat.use_nodes = True; nt = mat.node_tree; return nt, nt.nodes, nt.links

def felt(name, rgb, rgb2=None, bump=0.35, sheen=1.0, sss=0.08):
    m = bpy.data.materials.new(name); nt, N, Lk = nodes(m); P = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord')
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 38; nz.inputs['Detail'].default_value = 6
    Lk.new(tc.outputs['Object'], nz.inputs['Vector'])
    ramp = N.new('ShaderNodeValToRGB'); c2 = rgb2 or tuple(x * 0.78 for x in rgb)
    ramp.color_ramp.elements[0].color = (*c2, 1); ramp.color_ramp.elements[1].color = (*rgb, 1)
    ramp.color_ramp.elements[0].position = 0.35; ramp.color_ramp.elements[1].position = 0.7
    Lk.new(nz.outputs['Fac'], ramp.inputs['Fac']); Lk.new(ramp.outputs['Color'], P.inputs['Base Color'])
    fib = N.new('ShaderNodeTexNoise'); fib.inputs['Scale'].default_value = 420; fib.inputs['Detail'].default_value = 10; fib.inputs['Roughness'].default_value = 0.7
    if 'Distortion' in fib.inputs: fib.inputs['Distortion'].default_value = 2.5
    Lk.new(tc.outputs['Object'], fib.inputs['Vector'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 0.002
    Lk.new(fib.outputs['Fac'], bp.inputs['Height']); Lk.new(bp.outputs['Normal'], P.inputs['Normal'])
    P.inputs['Roughness'].default_value = 0.95; P.inputs['Sheen Weight'].default_value = sheen
    P.inputs['Sheen Roughness'].default_value = 0.45; P.inputs['Sheen Tint'].default_value = (1, 0.95, 0.88, 1)
    P.inputs['Subsurface Weight'].default_value = sss; P.inputs['Subsurface Radius'].default_value = (0.02, 0.012, 0.008)
    P.inputs['Subsurface Scale'].default_value = 0.2
    m['rgb'] = rgb
    return m

def simple(name, rgb, rough=0.5, metal=0.0, coat=0.0, emit=None, es=0.0, alpha=1.0):
    m = bpy.data.materials.new(name); nt, N, Lk = nodes(m); P = N['Principled BSDF']
    P.inputs['Base Color'].default_value = (*rgb, 1); P.inputs['Roughness'].default_value = rough
    P.inputs['Metallic'].default_value = metal; P.inputs['Coat Weight'].default_value = coat
    if emit: P.inputs['Emission Color'].default_value = (*emit, 1); P.inputs['Emission Strength'].default_value = es
    return m

def thread_mat(name, rgb, emit=0.0):
    m = bpy.data.materials.new(name); nt, N, Lk = nodes(m); P = N['Principled BSDF']
    P.inputs['Base Color'].default_value = (*rgb, 1); P.inputs['Roughness'].default_value = 0.8
    P.inputs['Sheen Weight'].default_value = 0.6
    tc = N.new('ShaderNodeTexCoord'); w = N.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'; w.bands_direction = 'DIAGONAL'
    w.inputs['Scale'].default_value = 160; w.inputs['Distortion'].default_value = 1.5
    Lk.new(tc.outputs['Object'], w.inputs['Vector'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.6; bp.inputs['Distance'].default_value = 0.001
    Lk.new(w.outputs['Fac'], bp.inputs['Height']); Lk.new(bp.outputs['Normal'], P.inputs['Normal'])
    if emit: P.inputs['Emission Color'].default_value = (*rgb, 1); P.inputs['Emission Strength'].default_value = emit
    return m

M_FELT = felt('felt_oat', BRAND['felt']); M_FELT2 = felt('felt_ear', BRAND['felt2'])
M_BODY = felt('felt_indigo', BRAND['body'], bump=0.4)
M_RED = felt('felt_red', BRAND['human'], bump=0.3)
M_TAN = felt('felt_tan', (0.55, 0.36, 0.2))
M_MUST = felt('felt_mustard', (0.62, 0.42, 0.06))
M_DARKT = thread_mat('thread_dark', (0.03, 0.018, 0.01))
M_REDT = thread_mat('thread_red', BRAND['human'])
M_CREAMT = thread_mat('thread_cream', (0.75, 0.66, 0.5))
M_HORN = simple('horn', (0.012, 0.008, 0.006), rough=0.18, coat=1.0)
M_HOLE = simple('hole', (0.0, 0.0, 0.0), rough=1)
M_STEEL = simple('steel', (0.85, 0.87, 0.9), rough=0.18, metal=1.0)
M_BTN = simple('button_cream', (0.78, 0.7, 0.55), rough=0.3, coat=0.6)
M_MOUTH = simple('mouth', (0.025, 0.006, 0.004), rough=0.9)

# AI lens: procedural iris (radial streaks + rings), driven by Power / Pupil values (keyframed)
def ai_lens_mat():
    m = bpy.data.materials.new('ai_lens'); nt, N, Lk = nodes(m); P = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); Lk.new(tc.outputs['Object'], sep.inputs[0])
    vl = N.new('ShaderNodeVectorMath'); vl.operation = 'LENGTH'; Lk.new(tc.outputs['Object'], vl.inputs[0])
    nrm = N.new('ShaderNodeMath'); nrm.operation = 'DIVIDE'; nrm.inputs[1].default_value = 0.056; Lk.new(vl.outputs['Value'], nrm.inputs[0])  # 0 centre .. 1 rim
    pup = N.new('ShaderNodeValue'); pup.name = 'Pupil'; pup.outputs[0].default_value = 0.34
    # iris radial coordinate relative to pupil
    sub = N.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; Lk.new(nrm.outputs[0], sub.inputs[0]); Lk.new(pup.outputs[0], sub.inputs[1])
    ang = N.new('ShaderNodeMath'); ang.operation = 'ARCTAN2'; Lk.new(sep.outputs['Y'], ang.inputs[0]); Lk.new(sep.outputs['X'], ang.inputs[1])
    streak_n = N.new('ShaderNodeTexNoise'); streak_n.inputs['Scale'].default_value = 9; streak_n.inputs['Detail'].default_value = 4
    cmb = N.new('ShaderNodeCombineXYZ'); mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 4.0
    Lk.new(ang.outputs[0], mul.inputs[0]); Lk.new(mul.outputs[0], cmb.inputs['X']); Lk.new(nrm.outputs[0], cmb.inputs['Y'])
    Lk.new(cmb.outputs[0], streak_n.inputs['Vector'])
    rings = N.new('ShaderNodeMath'); rings.operation = 'SINE'; rmul = N.new('ShaderNodeMath'); rmul.operation = 'MULTIPLY'; rmul.inputs[1].default_value = 60
    Lk.new(nrm.outputs[0], rmul.inputs[0]); Lk.new(rmul.outputs[0], rings.inputs[0])
    ramp = N.new('ShaderNodeValToRGB'); E = ramp.color_ramp.elements
    E[0].position = 0.0; E[0].color = (0.0, 0.004, 0.008, 1); E[1].position = 0.03; E[1].color = (0.02, 0.25, 0.5, 1)
    e2 = E.new(0.35); e2.color = (0.05, 0.6, 1.0, 1); e3 = E.new(0.6); e3.color = (0.35, 0.85, 1.0, 1); e4 = E.new(0.66); e4.color = (0.01, 0.05, 0.09, 1)
    Lk.new(sub.outputs[0], ramp.inputs['Fac'])
    # modulate with streaks and rings
    mix1 = N.new('ShaderNodeMix'); mix1.data_type = 'RGBA'; mix1.blend_type = 'MULTIPLY'; mix1.inputs['Factor'].default_value = 0.55
    Lk.new(ramp.outputs['Color'], mix1.inputs['A']); Lk.new(streak_n.outputs['Color'], mix1.inputs['B'])
    rr = N.new('ShaderNodeMapRange'); rr.inputs['From Min'].default_value = -1; rr.inputs['To Min'].default_value = 0.75; Lk.new(rings.outputs[0], rr.inputs['Value'])
    mix2 = N.new('ShaderNodeMix'); mix2.data_type = 'RGBA'; mix2.blend_type = 'MULTIPLY'; mix2.inputs['Factor'].default_value = 1.0
    Lk.new(mix1.outputs['Result'], mix2.inputs['A']); Lk.new(rr.outputs['Result'], mix2.inputs['B'])
    power = N.new('ShaderNodeValue'); power.name = 'Power'; power.outputs[0].default_value = 1.0
    pw = N.new('ShaderNodeMath'); pw.operation = 'MULTIPLY'; pw.inputs[1].default_value = 2.6; Lk.new(power.outputs[0], pw.inputs[0])
    Lk.new(mix2.outputs['Result'], P.inputs['Emission Color']); Lk.new(pw.outputs[0], P.inputs['Emission Strength'])
    P.inputs['Base Color'].default_value = (0.005, 0.02, 0.03, 1); P.inputs['Roughness'].default_value = 0.05; P.inputs['Coat Weight'].default_value = 1.0
    return m
M_LENS = ai_lens_mat()
M_GLASS = bpy.data.materials.new('glass'); _, GN, GL = nodes(M_GLASS); gp = GN['Principled BSDF']
gp.inputs['Base Color'].default_value = (0.9, 0.97, 1, 1); gp.inputs['Roughness'].default_value = 0.02; gp.inputs['Transmission Weight'].default_value = 1.0; gp.inputs['IOR'].default_value = 1.45

# ------------------------------------------------------------------ THIMBLE
TH = empty('THIMBLE')
HR, HSY, HSZ = 0.36, 0.97, 0.96
def head_point(x, zr, out=0.0):
    """Point on the (ellipsoidal) head surface in head-local coords (front = -Y) + its normal."""
    sx, sy, sz = HR, HR * HSY, HR * HSZ
    q = max(0.0, 1 - (x / sx) ** 2 - (zr / sz) ** 2); y = -sy * math.sqrt(q)
    n = V((x / sx ** 2, y / sy ** 2, zr / sz ** 2)).normalized()
    return V((x, y, zr)) + n * out, n

# legs + shoes
for s in (-1, 1):
    sphere(f'leg{s}', 1, (s * 0.09, 0, 0.2), (0.072, 0.072, 0.15), M_FELT, TH)
    shoe = sphere(f'shoe{s}', 1, (s * 0.095, -0.04, 0.05), (0.1, 0.15, 0.058), M_RED, TH)
    stitch_line(f'toe{s}', [V((s * 0.095 - 0.065, -0.155, 0.08)), V((s * 0.095, -0.18, 0.095)), V((s * 0.095 + 0.065, -0.155, 0.08))], M_CREAMT, TH, seg=0.02, r=0.004)
# knee patch
kp = bpy.data.objects.new('kneepatch', bpy.data.meshes.new('kp')); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bm.to_mesh(kp.data); bm.free()
kp.scale = (0.085, 0.014, 0.085); kp.location = (-0.09, -0.068, 0.22); kp.data.materials.append(M_MUST); link(kp, TH)
bv = kp.modifiers.new('b', 'BEVEL'); bv.width = 0.25; bv.segments = 3
stitch_line('kneestitch', [V((-0.13, -0.077, 0.18)), V((-0.05, -0.077, 0.18)), V((-0.05, -0.077, 0.26)), V((-0.13, -0.077, 0.26)), V((-0.13, -0.077, 0.18))], M_DARKT, TH, seg=0.014, r=0.003)

# torso (breathing pivot at hips)
TORSO = empty('TORSO_PIV', (0, 0, 0.3), TH)
torso = sphere('torso', 1, (0, 0, 0.2), (0.27, 0.25, 0.31), M_BODY, TORSO, seg=48, ring=32)
d = torso.modifiers.new('lump', 'DISPLACE'); tx = bpy.data.textures.new('lumps', 'CLOUDS'); tx.noise_scale = 0.18; d.texture = tx; d.strength = 0.012; d.texture_coords = 'OBJECT'
zt = lambda z: 0.25 * math.sqrt(max(0.01, 1 - ((z - 0.2) / 0.31) ** 2))
for i, z in enumerate((0.33, 0.22, 0.11)):
    b = cyl(f'btn{i}', 0.024, 0.012, (0, -zt(z) - 0.004, z), M_BTN, TORSO, rot=(math.pi / 2 - 0.12, 0, 0), bevel=0.003)
    for dx in (-0.007, 0.007):
        for dz in (-0.007, 0.007):
            cyl(f'bh{i}{dx}{dz}', 0.0035, 0.02, (dx, -zt(z) - 0.008, z + dz), M_HOLE, TORSO, seg=8, rot=(math.pi / 2, 0, 0))
stitch_line('placket', [V((0, -zt(z) - 0.002, z)) for z in (0.42, 0.36, 0.28, 0.18, 0.06)], M_CREAMT, TORSO, seg=0.02, r=0.004)
stitch_line('hem', [V((math.cos(a) * 0.205, math.sin(a) * 0.19, 0.03)) for a in [i / 48 * 2 * math.pi for i in range(49)]], M_CREAMT, TORSO, seg=0.024, r=0.0045)

# arms (shoulder pivots)
ARMS = []
for s in (-1, 1):
    sh = empty(f'ARM{s}', (s * 0.255, 0, 0.34), TORSO)
    sphere(f'arm{s}', 1, (0, 0, -0.14), (0.052, 0.052, 0.17), M_FELT, sh)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.056, minor_radius=0.013, location=(0, 0, 0))
    c = bpy.context.object; c.name = f'cuff{s}'; c.parent = sh; c.location = (0, 0, -0.215)
    c.data.materials.append(M_RED); [setattr(p, 'use_smooth', True) for p in c.data.polygons]
    sphere(f'hand{s}', 1, (0, -0.01, -0.34), (0.068, 0.056, 0.078), M_FELT, sh)
    sphere(f'thumb{s}', 0.026, (-s * 0.06, -0.025, -0.315), (1, 1, 1), M_FELT, sh)
    stitch_line(f'fing{s}', [V((-0.014, -0.06, -0.37)), V((-0.014, -0.06, -0.39))], M_DARKT, sh, seg=0.02, r=0.003)
    stitch_line(f'fing2{s}', [V((0.016, -0.06, -0.37)), V((0.016, -0.06, -0.39))], M_DARKT, sh, seg=0.02, r=0.003)
    sh.rotation_euler = (0, s * -0.07, 0)
    ARMS.append(sh)

# head (neck pivot) -> head centre
NECK = empty('NECK', (0, 0, 0.42), TORSO)          # world z 0.72
HEAD = empty('HEAD', (0, 0, 0.21), NECK)            # head centre world z 0.93
head = sphere('head', HR, (0, 0, 0), (1, HSY, HSZ), M_FELT, HEAD, seg=64, ring=48, subsurf=2)
d = head.modifiers.new('lump', 'DISPLACE'); tx2 = bpy.data.textures.new('hlumps', 'CLOUDS'); tx2.noise_scale = 0.12; d.texture = tx2; d.strength = 0.008; d.texture_coords = 'OBJECT'
for s in (-1, 1):
    sphere(f'ear{s}', 1, (s * 0.352, 0.02, -0.01), (0.032, 0.063, 0.07), M_FELT2, HEAD)
for s in (-1, 1):
    p, n = head_point(s * 0.215, -0.1, 0.002); c = cyl(f'cheek{s}', 0.05, 0.006, p, M_RED, HEAD, seg=32)
    c.rotation_euler = basis_from_normal(n).to_euler()
p, n = head_point(0, -0.035, -0.01); sphere('nose', 1, p, (0.05, 0.055, 0.043), M_TAN, HEAD)

# eyes: viewer-left (-X) = sewn horn button (human), viewer-right (+X) = glowing lens (AI)
LIDS, EYES = {}, {}
for s in (-1, 1):
    p, n = head_point(s * 0.135, 0.035, 0.0)
    E = empty(f'EYE{s}', p, HEAD); E.rotation_euler = basis_from_normal(n).to_euler(); EYES[s] = E
    if s < 0:
        cyl('button', 0.072, 0.024, (0, 0, 0.008), M_HORN, E, seg=56, bevel=0.006)
        for dx, dy in ((-0.02, -0.02), (0.02, -0.02), (-0.02, 0.02), (0.02, 0.02)):
            cyl(f'bhole{dx}{dy}', 0.0058, 0.03, (dx, dy, 0.01), M_HOLE, E, seg=10)
        capsules('buttonX', [((0, 0, 0.022), (1, 1, 0.0), 0.085, 0.0042), ((0, 0, 0.022), (1, -1, 0.0), 0.085, 0.0042)], M_REDT, E)
    else:
        cyl('bezel', 0.074, 0.03, (0, 0, 0.004), M_STEEL, E, seg=64, bevel=0.004)
        bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=64, radius=0.056)
        lens = mesh_obj('lens', bm, M_LENS, E); lens.location = (0, 0, 0.0195)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.059, minor_radius=0.005, location=(0, 0, 0))
        ring = bpy.context.object; ring.name = 'lensring'; ring.parent = E; ring.location = (0, 0, 0.02); ring.data.materials.append(M_STEEL)
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=0.1)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < 0.084], context='VERTS')
        dome = mesh_obj('dome', bm, M_GLASS, E); dome.location = (0, 0, 0.02 - 0.084 + 0.0)
        EYES['lens'] = lens
    # eyelid: upper hemisphere shell around the eye, rotating about eye-local X (0 = half, +90 = closed)
    LP = empty(f'LIDPIV{s}', (0, 0, 0), E)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=24, radius=0.086)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < -0.0005], context='VERTS')
    lid = mesh_obj(f'lid{s}', bm, M_FELT, LP, subsurf=1)
    sol = lid.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.008
    LIDS[s] = LP
    # stitched brow (3 dashes) on a pivot so it can lift
    BP = empty(f'BROW{s}', (0, 0, 0), HEAD); LIDS[f'brow{s}'] = BP
    pts = []
    for k in range(9):
        x = s * 0.135 + (k / 8 - 0.5) * 0.12; zr = 0.035 + 0.108 + (0.012 * (k / 8 - 0.5) * s * -1) - 0.02 * ((k / 8 - 0.5) ** 2)
        pts.append(head_point(x, zr, 0.004)[0])
    stitch_line(f'brow{s}', pts, M_DARKT, BP, seg=0.026, gap=0.45, r=0.0048)

# mouth: dark felt opening with shape keys, shrink-wrapped onto the head; stitched upper lip
MP, MN = head_point(0, -0.152, 0.0)
MOUTH = empty('MOUTHPIV', MP, HEAD); MOUTH.rotation_euler = basis_from_normal(MN).to_euler()
def mouth_shape(w, h, rnd=1.0):
    pts = []
    for i in range(40):
        a = i / 40 * 2 * math.pi; x = math.cos(a) * w; y = math.sin(a)
        y = (y * h if y < 0 else y * min(h, 0.006)) - (0 if y >= 0 else 0)
        pts.append((x, y - 0.002, 0.004))
    return pts
bm = bmesh.new(); vs = [bm.verts.new(c) for c in mouth_shape(0.072, 0.004)]; bm.faces.new(vs)
mouth = mesh_obj('mouth', bm, M_MOUTH, MOUTH, smooth=True)
mouth.shape_key_add(name='Basis')
for nm, (w, h) in dict(A=(0.058, 0.05), E=(0.072, 0.026), O=(0.036, 0.042), C=(0.064, 0.02), F=(0.066, 0.01)).items():
    k = mouth.shape_key_add(name=nm)
    for i, c in enumerate(mouth_shape(w, h)): k.data[i].co = c
sw = mouth.modifiers.new('wrap', 'SHRINKWRAP'); sw.target = head; sw.wrap_method = 'NEAREST_SURFACEPOINT'; sw.wrap_mode = 'ABOVE_SURFACE'; sw.offset = 0.0035
lip = [head_point(x, -0.152 + 0.004 - 1.2 * x * x, 0.005)[0] for x in [i / 10 * 0.16 - 0.08 for i in range(11)]]
stitch_line('lipstitch', lip, M_DARKT, HEAD, seg=0.024, gap=0.35, r=0.0055)
for x in (-0.082, 0.082):
    p, n = head_point(x, -0.152 - 0.004, 0.005); capsules(f'corner{x}', [(p, (0, 0, 1), 0.03, 0.0045)], M_DARKT, HEAD)

# side seam with red cross-stitches (viewer's right)
seam = []
for k in range(26):
    lat = -0.85 + k * 0.08; phi = 1.08
    seam.append(V((math.cos(lat) * math.sin(phi), -math.cos(lat) * math.cos(phi) * HSY, math.sin(lat) * HSZ)) * (HR * 1.01))
stitch_line('seam', seam, M_REDT, HEAD, seg=0.032, r=0.0055)
xs = []
for k in range(1, 25, 2):
    p = seam[k]; t = (seam[k + 1] - seam[k - 1]).normalized(); nrm = p.normalized(); side = t.cross(nrm).normalized()
    xs.append((p * 1.006, side + t * 0.3, 0.05, 0.0042)); xs.append((p * 1.006, side - t * 0.3, 0.05, 0.0042))
capsules('seamX', xs, M_REDT, HEAD)

# yarn hair: three-ply loops (each loop = 3 helically wound strands)
def ply_curve(name, ctrl, rgb, rad=0.0062, turns_per_m=55, emit=0.0):
    mat = thread_mat(name + '_m', rgb, emit)
    for k in range(3):
        cd = bpy.data.curves.new(f'{name}_{k}', 'CURVE'); cd.dimensions = '3D'; cd.bevel_depth = rad; cd.bevel_resolution = 3
        sp = cd.splines.new('POLY'); pts = []
        # sample a catmull-rom through ctrl
        P = [ctrl[0]] + ctrl + [ctrl[-1]]; samples = []
        for i in range(1, len(P) - 2):
            for j in range(12):
                t = j / 12; p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
                samples.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
        samples.append(ctrl[-1])
        L = 0; prev = samples[0]
        for i, q in enumerate(samples):
            L += (q - prev).length; prev = q
            tg = (samples[min(i + 1, len(samples) - 1)] - samples[max(i - 1, 0)]).normalized()
            nrm = tg.cross(V((0.3, 0.5, 0.8))).normalized(); bn = tg.cross(nrm)
            ph = L * turns_per_m * 2 * math.pi + k * 2.094
            pts.append(q + nrm * math.cos(ph) * rad * 0.9 + bn * math.sin(ph) * rad * 0.9)
        sp.points.add(len(pts) - 1)
        for i, q in enumerate(pts): sp.points[i].co = (*q, 1)
        o = bpy.data.objects.new(f'{name}_{k}', cd); cd.materials.append(mat); link(o, HEAD)
cols = [BRAND['human'], BRAND['human'], BRAND['human'], (0.72, 0.6, 0.4), (0.62, 0.42, 0.06)]
for i in range(42):
    th, ph = random.random() * 2 * math.pi, random.random() * 0.66
    dr = V((math.sin(ph) * math.cos(th), math.sin(ph) * math.sin(th), math.cos(ph)))
    base = V((dr.x * HR * 0.94, dr.y * HR * HSY * 0.94, dr.z * HR * HSZ * 0.94)); tang = V((-math.sin(th), math.cos(th), 0)); lh = 0.07 + random.random() * 0.1
    ctrl = [base, base + dr * lh * 0.5, base + dr * lh + tang * (0.08 + random.random() * 0.07), base + dr * lh * 0.6 + tang * (0.16 + random.random() * 0.08), base + dr * (lh * 0.25 + 0.01) + tang * 0.1]
    ply_curve(f'yarn{i}', ctrl, cols[i % len(cols)])
ply_curve('yarn_ai', [V((-0.05, 0.05, 0.33)), V((-0.1, 0.08, 0.44)), V((-0.17, 0.04, 0.46)), V((-0.18, -0.02, 0.4))], BRAND['ai'], emit=3.0)

# felt fuzz: short stray fibres generated directly as hair curves (area-weighted on the evaluated surface)
import numpy as np
def make_fuzz(o, count, length, mat, root_r=0.0005, seed=1):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); oe = o.evaluated_get(dg); me = oe.to_mesh(); me.calc_loop_triangles()
    nv = len(me.vertices); co = np.zeros(nv * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    vn = np.zeros(nv * 3, np.float32); me.vertex_normals.foreach_get('vector', vn); vn = vn.reshape(-1, 3)
    tri = np.zeros(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', tri); tri = tri.reshape(-1, 3)
    oe.to_mesh_clear()
    M = np.array(o.matrix_world); R = M[:3, :3]; Nm = np.linalg.inv(R).T
    cw = co @ R.T + M[:3, 3]; nw = vn @ Nm.T; nw /= np.linalg.norm(nw, axis=1, keepdims=True)
    A, B, C = cw[tri[:, 0]], cw[tri[:, 1]], cw[tri[:, 2]]; area = 0.5 * np.linalg.norm(np.cross(B - A, C - A), axis=1)
    rng = np.random.default_rng(seed); ti = rng.choice(len(tri), size=count, p=area / area.sum())
    u, v = rng.random(count), rng.random(count); flip = u + v > 1; u[flip], v[flip] = 1 - u[flip], 1 - v[flip]; w = 1 - u - v
    P = A[ti] * w[:, None] + B[ti] * u[:, None] + C[ti] * v[:, None]
    Nn = nw[tri[ti, 0]] * w[:, None] + nw[tri[ti, 1]] * u[:, None] + nw[tri[ti, 2]] * v[:, None]; Nn /= np.linalg.norm(Nn, axis=1, keepdims=True)
    rnd = rng.normal(size=(count, 3)); rnd -= (rnd * Nn).sum(1, keepdims=True) * Nn; rnd /= np.linalg.norm(rnd, axis=1, keepdims=True) + 1e-9
    L = length * (0.4 + 0.9 * rng.random(count))[:, None]
    d1 = Nn * 0.75 + rnd * 0.65; d1 /= np.linalg.norm(d1, axis=1, keepdims=True)
    d2 = Nn * 0.35 + rnd * 0.9 + rng.normal(size=(count, 3)) * 0.25; d2 /= np.linalg.norm(d2, axis=1, keepdims=True)
    p0 = P - Nn * 0.0008; p1 = P + d1 * L * 0.5; p2 = p1 + d2 * L * 0.5
    pts = np.stack([p0, p1, p2], 1).reshape(-1, 3).astype(np.float32)
    hc = bpy.data.hair_curves.new(o.name + '_fuzz'); hc.add_curves([3] * count)
    hc.attributes['position'].data.foreach_set('vector', pts.ravel())
    rad = hc.attributes.get('radius') or hc.attributes.new('radius', 'FLOAT', 'POINT')
    rad.data.foreach_set('value', np.tile(np.array([root_r, root_r * 0.6, root_r * 0.12], np.float32), count))
    hc.materials.append(mat)
    c = bpy.data.objects.new(o.name + '_fuzz', hc); link(c)
    c.parent = o; c.matrix_parent_inverse = o.matrix_world.inverted()
    return c
make_fuzz(head, 45000, 0.006, M_FELT, seed=1); make_fuzz(torso, 30000, 0.007, M_BODY, seed=2)
for nm in ('lid-1', 'lid1'): make_fuzz(bpy.data.objects[nm], 2500, 0.004, M_FELT, seed=hash(nm) % 1000)
for nm in ('arm-1', 'arm1', 'leg-1', 'leg1'): make_fuzz(bpy.data.objects[nm], 5000, 0.005, M_FELT, seed=hash(nm) % 1000)

# ------------------------------------------------------------------ WORLD (workbench at night)
def img(name, w, h, fn):
    import numpy as np
    a = fn(np.zeros((h, w, 4), dtype=np.float32), np)
    im = bpy.data.images.new(name, w, h, alpha=True); im.pixels.foreach_set(a.ravel()); im.pack(); return im

def tex_mat(name, image, rgb_scale=1.0, rough=0.6, coat=0.0, bump=0.0, extra=None, mapping=(1, 1)):
    m = bpy.data.materials.new(name); nt, N, Lk = nodes(m); P = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (*mapping, 1)
    Lk.new(tc.outputs['UV'], mp.inputs['Vector']); it = N.new('ShaderNodeTexImage'); it.image = image; Lk.new(mp.outputs[0], it.inputs[0])
    Lk.new(it.outputs['Color'], P.inputs['Base Color']); P.inputs['Roughness'].default_value = rough; P.inputs['Coat Weight'].default_value = coat
    if extra: extra(N, Lk, P, it, tc)
    return m

# cutting mat (dark teal-black with grid)
def mat_fn(a, np):
    h, w = a.shape[:2]; a[..., :3] = (0.018, 0.03, 0.032); a[..., 3] = 1
    for k in range(0, w, w // 10): a[:, k:k + 3, :3] = (0.22, 0.27, 0.27)
    for k in range(0, h, h // 10): a[k:k + 3, :, :3] = (0.22, 0.27, 0.27)
    for k in range(0, w, w // 50): a[:, k:k + 1, :3] = np.maximum(a[:, k:k + 1, :3], 0.08)
    return a
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 18, -0.125)); mat = bpy.context.object; mat.name = 'cuttingmat'; mat.scale = (60, 90, 1)
def mat_extra(N, Lk, P, it, tc):
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 900; bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.08
    Lk.new(nz.outputs['Fac'], bp.inputs['Height']); Lk.new(bp.outputs['Normal'], P.inputs['Normal'])
mat.data.materials.append(tex_mat('mat_m', img('matgrid', 1024, 1024, mat_fn), rough=0.75, extra=mat_extra, mapping=(30, 45)))

# boxwood ruler: 1.6 wide, top at z=0, ticks texture + 3D numerals
def ruler_fn(a, np):
    h, w = a.shape[:2]; a[..., :3] = (0.62, 0.44, 0.2); a[..., 3] = 1
    yy = np.arange(h)[:, None]; grain = 0.06 * np.sin(yy * 0.9 + 3 * np.sin(np.arange(w)[None, :] * 0.02)) ; a[..., :3] *= (1 + grain)[..., None]
    for i in range(0, 100):
        y = int(i / 100 * h); L = 0.45 if i % 10 == 0 else (0.3 if i % 5 == 0 else 0.18)
        a[y:y + 3, :int(L * w), :3] = (0.05, 0.03, 0.015)
    return a
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 7, -0.06)); ruler = bpy.context.object; ruler.name = 'ruler'; ruler.scale = (1.6, 30, 0.12)
bpy.ops.object.transform_apply(scale=True)
# UV: project top so the tick texture repeats every 1 unit of length
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.cube_project(cube_size=1.0); bpy.ops.object.mode_set(mode='OBJECT')
rim = ruler.modifiers.new('bev', 'BEVEL'); rim.width = 0.01; rim.segments = 2
def ruler_extra(N, Lk, P, it, tc):
    wv = N.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 3; wv.inputs['Distortion'].default_value = 6; wv.inputs['Detail'].default_value = 3
    Lk.new(tc.outputs['Object'], wv.inputs['Vector']); bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.05
    Lk.new(wv.outputs['Fac'], bp.inputs['Height']); Lk.new(bp.outputs['Normal'], P.inputs['Normal'])
ruler.data.materials.append(tex_mat('ruler_m', img('ruler', 256, 2048, ruler_fn), rough=0.55, coat=0.12, extra=ruler_extra, mapping=(1, 0.1)))
M_INK = simple('ink', (0.03, 0.02, 0.01), rough=0.6)
for k, yv in enumerate(range(-4, 22, 2)):
    cu = bpy.data.curves.new(f'num{k}', 'FONT'); cu.body = str((yv + 4) * 5); cu.size = 0.18; cu.align_x = 'CENTER'; cu.extrude = 0.0006
    o = bpy.data.objects.new(f'num{k}', cu); o.location = (0.28, yv, 0.0008); o.rotation_euler = (0, 0, math.pi / 2); cu.materials.append(M_INK); link(o)

# spool (AI): giant, glowing wound thread
SP = empty('SPOOL', (-2.7, 15, -0.12)); SP.scale = (1.5, 1.5, 1.5)
def wound_mat():
    m = bpy.data.materials.new('wound'); nt, N, Lk = nodes(m); P = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); wv = N.new('ShaderNodeTexWave'); wv.bands_direction = 'Z'; wv.inputs['Scale'].default_value = 140; wv.inputs['Distortion'].default_value = 0.4
    Lk.new(tc.outputs['Object'], wv.inputs['Vector'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 6; Lk.new(tc.outputs['Object'], nz.inputs['Vector'])
    ramp = N.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color = (0.0, 0.05, 0.4, 1); ramp.color_ramp.elements[1].color = (0.01, 0.32, 1.0, 1)
    mxw = N.new('ShaderNodeMath'); mxw.operation = 'MULTIPLY_ADD'; mxw.inputs[1].default_value = 0.5; Lk.new(wv.outputs['Fac'], mxw.inputs[0]); Lk.new(nz.outputs['Fac'], mxw.inputs[2])
    Lk.new(mxw.outputs[0], ramp.inputs['Fac']); Lk.new(ramp.outputs['Color'], P.inputs['Base Color']); Lk.new(ramp.outputs['Color'], P.inputs['Emission Color'])
    P.inputs['Emission Strength'].default_value = 0.22; P.inputs['Sheen Weight'].default_value = 1; P.inputs['Roughness'].default_value = 0.45
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 1.0; Lk.new(wv.outputs['Fac'], bp.inputs['Height']); Lk.new(bp.outputs['Normal'], P.inputs['Normal'])
    return m
cyl('barrel', 1.0, 5.2, (0, 0, 2.8), wound_mat(), SP, seg=96)
M_WOOD = simple('spoolwood', (0.42, 0.24, 0.1), rough=0.5, coat=0.3)
for zf in (0.16, 5.44): cyl(f'flange{zf}', 1.45, 0.32, (0, 0, zf), M_WOOD, SP, seg=96, bevel=0.04)

# needle (human): giant steel needle, point down, eye at top
NE = empty('NEEDLE', (2.9, 15, -0.5)); NE.rotation_euler = (0, 0.06, 0)
cyl('shaft', 0.1, 13.6, (0, 0, 7.2), M_STEEL, NE, seg=32)
bpy.ops.mesh.primitive_cone_add(radius1=0.1, radius2=0, depth=0.8, location=(0, 0, 0.0)); tip = bpy.context.object; tip.parent = NE; tip.rotation_euler = (math.pi, 0, 0); tip.data.materials.append(M_STEEL)
bpy.ops.mesh.primitive_torus_add(major_radius=0.17, minor_radius=0.05, location=(0, 0, 13.4)); eye_t = bpy.context.object; eye_t.parent = NE; eye_t.scale = (0.6, 1, 1.6); eye_t.rotation_euler = (math.pi / 2, 0, 0); eye_t.data.materials.append(M_STEEL)

# threads
def tube(name, pts, rad, mat):
    cd = bpy.data.curves.new(name, 'CURVE'); cd.dimensions = '3D'; cd.bevel_depth = rad; cd.bevel_resolution = 4
    sp = cd.splines.new('NURBS'); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
    sp.use_endpoint_u = True; sp.order_u = 4; sp.resolution_u = 24
    o = bpy.data.objects.new(name, cd); cd.materials.append(mat); return link(o)
M_BLUE = thread_mat('blue_thread', BRAND['ai'], emit=6.0)
tube('bluethread', [(-1.8, 14.6, 1.4), (-1.6, 13, 0.3), (-1.5, 10, 0.02), (-1.2, 6.5, 0.02), (-0.8, 3.6, 0.04), (-0.4, 1.8, 0.05), (-0.13, 0.55, 0.6), (0, 0.33, 0.97)], 0.03, M_BLUE)
tube('redthread', [(2.92, 15, 12.9), (2.5, 14.6, 9), (2.6, 12.5, 4.5), (2.2, 9.5, 1.2), (1.7, 6, 0.045), (1.1, 3, 0.045), (0.55, 1.3, 0.045), (0.3, 0.55, 0.045)], 0.036, thread_mat('red_thread_big', (0.9, 0.05, 0.015), emit=0.15))

# cardboard city: corrugated boxes with lit windows
def win_fn(a, np):
    h, w = a.shape[:2]; a[..., :3] = 0; a[..., 3] = 1; rng = np.random.default_rng(3)
    for i in range(8):
        for j in range(16):
            if rng.random() < 0.55:
                c = (1.0, 0.75 + 0.15 * rng.random(), 0.42) if rng.random() > 0.15 else (0.6, 0.8, 1.0)
                a[j * h // 16 + 6: (j + 1) * h // 16 - 6, i * w // 8 + 6:(i + 1) * w // 8 - 6, :3] = c
    return a
WIN = img('windows', 256, 512, win_fn)
def box_mat(seed):
    m = bpy.data.materials.new(f'card{seed}'); nt, N, Lk = nodes(m); P = N['Principled BSDF']
    P.inputs['Base Color'].default_value = (*BRAND['kraft'], 1); P.inputs['Roughness'].default_value = 0.9
    tc = N.new('ShaderNodeTexCoord'); wv = N.new('ShaderNodeTexWave'); wv.bands_direction = 'X'; wv.inputs['Scale'].default_value = 60
    Lk.new(tc.outputs['Object'], wv.inputs['Vector']); bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.15
    Lk.new(wv.outputs['Fac'], bp.inputs['Height']); Lk.new(bp.outputs['Normal'], P.inputs['Normal'])
    it = N.new('ShaderNodeTexImage'); it.image = WIN; mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 1)
    Lk.new(tc.outputs['UV'], mp.inputs[0]); Lk.new(mp.outputs[0], it.inputs[0])
    Lk.new(it.outputs['Color'], P.inputs['Emission Color']); P.inputs['Emission Strength'].default_value = 2.2
    return m
for side in (-1, 1):
    for i in range(14):
        w, dpt, h = 1.4 + random.random() * 1.2, 1.4 + random.random() * 1.2, 2.5 + random.random() * 5.5
        x = side * (3.6 + random.random() * 2.2) ; y = 4 + i * 2.6 + random.random()
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, h / 2 - 0.12)); b = bpy.context.object; b.scale = (w, dpt, h)
        bpy.ops.object.transform_apply(scale=True)
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.cube_project(cube_size=h * 1.2); bpy.ops.object.mode_set(mode='OBJECT')
        b.data.materials.append(box_mat(i * 2 + side))

# paper mountains on the horizon
M_MTN = simple('mtn', (0.02, 0.03, 0.07), rough=1)
for i in range(26):
    r = 7 + random.random() * 9; h = 8 + random.random() * 16
    bpy.ops.mesh.primitive_cone_add(vertices=5, radius1=r, depth=h, location=(-170 + i * 14, 120 + random.random() * 20, h / 2 - 0.5))
    bpy.context.object.rotation_euler.z = random.random() * 3; bpy.context.object.data.materials.append(M_MTN)

# clutter: pins with glass heads, sewn buttons, felt scraps
M_PINH = [simple(f'pinhead{k}', c, rough=0.05, coat=1) for k, c in enumerate([(0.8, 0.05, 0.05), (0.9, 0.7, 0.1), (0.1, 0.4, 0.9)])]
for i in range(7):
    x = random.choice((-1, 1)) * (1.4 + random.random() * 1.4); y = 2.5 + random.random() * 9
    pe = empty(f'pin{i}', (x, y, -0.12)); pe.rotation_euler = (random.random() * 0.4 - 0.2, random.random() * 0.4 - 0.2, 0)
    cyl(f'pinshaft{i}', 0.018, 2.2, (0, 0, 1.0), M_STEEL, pe, seg=12); sphere(f'pinhead{i}', 0.09, (0, 0, 2.1), (1, 1, 1), M_PINH[i % 3], pe, seg=24, ring=16)
for i in range(6):
    x = random.choice((-1, 1)) * (1.3 + random.random() * 1.6); y = 1.5 + random.random() * 10
    b = cyl(f'bigbtn{i}', 0.35, 0.08, (x, y, -0.08), simple(f'bigbtn_m{i}', random.choice([(0.8, 0.75, 0.65), (0.1, 0.35, 0.5), (0.7, 0.5, 0.1)]), rough=0.3, coat=0.8), None, seg=48, bevel=0.02)
    for dx, dy in ((-0.08, -0.08), (0.08, -0.08), (-0.08, 0.08), (0.08, 0.08)): cyl(f'bbh{i}{dx}{dy}', 0.03, 0.1, (x + dx, y + dy, -0.08), M_HOLE, None, seg=10)
bpy.ops.mesh.primitive_plane_add(size=1, location=(-2.1, 1.2, -0.118)); fs = bpy.context.object; fs.scale = (1.2, 0.9, 1); fs.rotation_euler.z = 0.5; fs.data.materials.append(M_BODY)
fs.modifiers.new('sol', 'SOLIDIFY').thickness = 0.02

# ------------------------------------------------------------------ LIGHTS
L = V((9, 15.5, 11.5)); AIM = V((0, 0, 0.6))
lamp = bpy.data.lights.new('key', 'SPOT'); lamp.energy = 60000; lamp.color = (1.0, 0.72, 0.42); lamp.spot_size = 0.78; lamp.spot_blend = 0.75; lamp.shadow_soft_size = 0.5
ko = bpy.data.objects.new('key', lamp); ko.location = L; ko.rotation_euler = (AIM - L).to_track_quat('-Z', 'Y').to_euler(); link(ko)
sphere('bulb', 0.7, L, (1, 1, 1), simple('bulb_m', (1, 0.85, 0.6), emit=(1, 0.8, 0.55), es=40), None)
shade = bpy.data.objects.new('shade', bpy.data.meshes.new('shade')); bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=False, segments=48, radius1=2.4, radius2=0.5, depth=2.2); bm.to_mesh(shade.data); bm.free()
shade.location = L - (AIM - L).normalized() * 0.4; shade.rotation_euler = (AIM - L).to_track_quat('-Z', 'Y').to_euler(); shade.data.materials.append(simple('shade_m', (0.02, 0.02, 0.025), rough=0.4, metal=0.8)); link(shade)
sol = shade.modifiers.new('s', 'SOLIDIFY'); sol.thickness = 0.05
rim_l = bpy.data.lights.new('rim', 'AREA'); rim_l.energy = 120; rim_l.color = (0.25, 0.65, 1.0); rim_l.size = 1.5
ro = bpy.data.objects.new('rim', rim_l); ro.location = (-2.2, 2.4, 1.6); ro.rotation_euler = (V((0, 0, 1.0)) - ro.location).to_track_quat('-Z', 'Y').to_euler(); link(ro)
fkey = bpy.data.lights.new('frontkey', 'AREA'); fkey.energy = 220; fkey.color = (1.0, 0.78, 0.55); fkey.size = 1.2
fk = bpy.data.objects.new('frontkey', fkey); fk.location = (-2.2, -3.2, 2.6); fk.rotation_euler = (V((0, 0, 0.95)) - fk.location).to_track_quat('-Z', 'Y').to_euler(); link(fk)
fill = bpy.data.lights.new('fill', 'AREA'); fill.energy = 60; fill.color = (1.0, 0.82, 0.62); fill.size = 3
fo = bpy.data.objects.new('fill', fill); fo.location = (-4, -6, 3); fo.rotation_euler = (V((0, 0, 0.9)) - fo.location).to_track_quat('-Z', 'Y').to_euler(); link(fo)
eyel = bpy.data.lights.new('eyeglow', 'POINT'); eyel.energy = 0.6; eyel.color = (0.2, 0.7, 1.0); eyel.shadow_soft_size = 0.03
eo = bpy.data.objects.new('eyeglow', eyel); link(eo, EYES[1]); eo.location = (0, 0, 0.09)

# lamp beam: camera-visible-only soft emission cone (cheap fake volumetric)
bm = bmesh.new(); ln = (AIM - L).length; bmesh.ops.create_cone(bm, cap_ends=False, segments=64, radius1=0.4, radius2=math.tan(0.36) * ln, depth=ln)
beam = mesh_obj('beam', bm, None, None); beam.location = (L + AIM) / 2; beam.rotation_euler = (AIM - L).to_track_quat('-Z', 'Y').to_euler()
bmat = bpy.data.materials.new('beam'); nt, N, Lk = nodes(bmat); N.remove(N['Principled BSDF']); out = N['Material Output']
lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5; em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (1, 0.7, 0.4, 1)
pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.0; inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
Lk.new(lw.outputs['Facing'], inv.inputs[1]); Lk.new(inv.outputs[0], pw.inputs[0]); st = N.new('ShaderNodeMath'); st.operation = 'MULTIPLY'; st.inputs[1].default_value = 0.05; Lk.new(pw.outputs[0], st.inputs[0])
Lk.new(st.outputs[0], em.inputs['Strength'])
tr = N.new('ShaderNodeBsdfTransparent'); add = N.new('ShaderNodeAddShader'); Lk.new(em.outputs[0], add.inputs[0]); Lk.new(tr.outputs[0], add.inputs[1])
lp = N.new('ShaderNodeLightPath'); mx = N.new('ShaderNodeMixShader'); Lk.new(lp.outputs['Is Camera Ray'], mx.inputs['Fac']); Lk.new(tr.outputs[0], mx.inputs[1]); Lk.new(add.outputs[0], mx.inputs[2])
Lk.new(mx.outputs[0], out.inputs['Surface']); beam.data.materials.append(bmat)
beam.visible_shadow = False

# dust motes drifting in the beam
M_DUST = simple('dust', (1, 0.85, 0.6), emit=(1, 0.8, 0.55), es=2.5)
for i in range(60):
    p = V((random.uniform(-2.2, 2.2), random.uniform(-2.5, 6), random.uniform(0.1, 3.2)))
    o = sphere(f'dust{i}', 0.0018 + random.random() * 0.0025, p, (1, 1, 1), M_DUST, None, seg=8, ring=6, subsurf=0)
    o.visible_shadow = False
    o.keyframe_insert('location', frame=1)
    for fc in fcurves_of(o):
        mod = fc.modifiers.new('NOISE'); mod.scale = 70 + random.random() * 40; mod.strength = 0.12; mod.phase = random.random() * 100

# world
w = bpy.data.worlds.new('night'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (*BRAND['night'], 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.0

# ------------------------------------------------------------------ CAMERA
cam_d = bpy.data.cameras.new('cam'); cam_d.sensor_fit = 'VERTICAL'; cam_d.sensor_height = 24; cam_d.clip_start = 0.02; cam_d.clip_end = 400
CAM = bpy.data.objects.new('CAM', cam_d); link(CAM); sc.camera = CAM
TGT = empty('CAM_TGT', (0, 0, 1))
tc = CAM.constraints.new('TRACK_TO'); tc.target = TGT; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
cam_d.dof.use_dof = True; cam_d.dof.focus_object = TGT

# ------------------------------------------------------------------ ANIMATION (proof shot)
def f_of(t): return 1 + round(t * FPS)
def key(obj, path, frame, value, idx=None):
    if idx is None: setattr(obj, path, value) if not isinstance(value, (tuple, list)) else setattr(obj, path, value)
    obj.keyframe_insert(path, frame=frame)

# world positions of the AI eye (for the opening macro) — evaluate hierarchy once
bpy.context.view_layer.update()
eyeW = EYES[1].matrix_world.translation.copy(); eyeN = (EYES[1].matrix_world.to_3x3() @ V((0, 0, 1))).normalized()
camkeys = [  # frame, cam pos, target, lens, fstop
    (1,   eyeW + eyeN * 0.62 + V((0, 0, 0.02)), eyeW + V((-0.03, 0, 0)), 40, 2.8),
    (30,  eyeW + eyeN * 0.50 + V((0, 0, 0.02)), eyeW + V((-0.03, 0, 0)), 40, 2.8),
    (58,  V((0.7, -2.0, 1.0)), V((0.05, 0, 0.98)), 40, 2.8),
    (86,  V((0.0, -3.3, 0.74)), V((0.0, 0, 0.78)), 35, 4.0),
    (144, V((0.16, -2.35, 0.92)), V((0.03, 0, 0.98)), 35, 3.2),
]
for f, p, t, lens, fs in camkeys:
    CAM.location = p; CAM.keyframe_insert('location', frame=f)
    TGT.location = t; TGT.keyframe_insert('location', frame=f)
    cam_d.lens = lens; cam_d.keyframe_insert('lens', frame=f)
    cam_d.dof.aperture_fstop = fs; cam_d.dof.keyframe_insert('aperture_fstop', frame=f)

# AI eye power-on with flicker, pupil dilation, iris rotation
pn = M_LENS.node_tree.nodes['Power'].outputs[0]; pu = M_LENS.node_tree.nodes['Pupil'].outputs[0]
for f, v in [(1, 0.0), (8, 0.0), (9, 0.35), (10, 0.02), (12, 0.6), (13, 0.1), (15, 0.9), (17, 0.4), (22, 1.4), (30, 1.0), (128, 1.0), (133, 1.8), (140, 1.0)]:
    pn.default_value = v; pn.keyframe_insert('default_value', frame=f)
for f, v in [(1, 0.6), (14, 0.6), (30, 0.3), (128, 0.32), (133, 0.18), (144, 0.28)]:
    pu.default_value = v; pu.keyframe_insert('default_value', frame=f)
for f, v in [(1, 0.6), (20, 0.0), (144, -0.6)]:
    EYES['lens'].rotation_euler = (0, 0, v); EYES['lens'].keyframe_insert('rotation_euler', frame=f)
for f, v in [(1, 0.0), (8, 0.0), (12, 0.4), (22, 1.0), (128, 1.0), (133, 1.8), (140, 1.0)]:
    eyel.energy = v * 0.6; eyel.keyframe_insert('energy', frame=f)

# eyelids: deadpan rest = +12deg (heavy lids). AI lid snaps open at power-on; both blink once; human lid stays lazy.
def lid(s, f, deg):
    LIDS[s].rotation_euler = (math.radians(deg), 0, 0); LIDS[s].keyframe_insert('rotation_euler', frame=f)
for f, d in [(1, -6), (9, -6), (12, -34), (16, -22), (40, -14), (88, -12), (91, 90), (94, 90), (98, -12), (126, -12), (130, -36), (136, -30), (144, -18)]: lid(1, f, d)
for f, d in [(1, 18), (88, 18), (91, 90), (94, 90), (98, 18), (144, 18)]: lid(-1, f, d)
# brows: AI-side brow lifts on "new eye"
for f, z in [(1, 0), (124, 0), (130, 0.018), (144, 0.012)]:
    B = LIDS['brow1']; B.location = (0, 0, z); B.keyframe_insert('location', frame=f)

# head performance: settle, nods on stressed words, tilt + turn toward camera on "new eye"
def head(f, rx=0, ry=0, rz=0):
    NECK.rotation_euler = (math.radians(rx), math.radians(ry), math.radians(rz)); NECK.keyframe_insert('rotation_euler', frame=f)
for f, r in [(1, (0, 0, 0)), (30, (0, 0, 0)), (40, (2, 0, 1.5)), (52, (-3.5, 2, 0)), (60, (1.5, -2, 1)), (70, (4.5, 1, 2)), (78, (-1, 0, 2.5)), (90, (0, -1, 2)),
                  (104, (0, -1, 2)), (116, (2.5, 3, -1)), (128, (-4, 6, -5)), (136, (-2, 5, -4)), (144, (-1.5, 4, -3.5))]:
    head(f, *r)
# breathing (torso scale) and idle arm sway
for i, f in enumerate(range(1, END + 1, 18)):
    s = 1.0 + (0.012 if i % 2 else 0.0)
    TORSO.scale = (1 + (s - 1) * 0.6, 1 + (s - 1) * 0.6, s); TORSO.keyframe_insert('scale', frame=f)
for s, A in ((-1, ARMS[0]), (1, ARMS[1])):
    for i, f in enumerate(range(1, END + 1, 24)):
        A.rotation_euler = (math.radians(3 * math.sin(i * 1.3 + s)), math.radians(s * -4 - 1.5 * math.sin(i * 0.9)), 0); A.keyframe_insert('rotation_euler', frame=f)

# lip sync: letters -> viseme sequence per word, spread across the word's duration (VO offset applied)
def visemes(word):
    w = ''.join(c for c in word.lower() if c.isalpha())
    if len(w) > 2 and w.endswith('e') and w[-2] not in 'aeiou': w = w[:-1]
    seq = []
    for c in w:
        v = 'M' if c in 'mbp' else 'F' if c in 'fv' else 'O' if c in 'ouw' else 'A' if c == 'a' else 'E' if c in 'eiy' else 'C'
        if not seq or seq[-1] != v: seq.append(v)
    return seq or ['C']
SK = mouth.data.shape_keys.key_blocks
W = {'A': dict(A=1), 'E': dict(E=1), 'O': dict(O=1), 'C': dict(C=0.8), 'F': dict(F=1), 'M': dict()}
def set_mouth(f, weights):
    for nm in ('A', 'E', 'O', 'C', 'F'):
        SK[nm].value = weights.get(nm, 0.0); SK[nm].keyframe_insert('value', frame=f)
set_mouth(1, {})
last_f = 1
for txt, s, e in WORDS:
    t0, t1 = s + VO_OFF, e + VO_OFF
    if t0 * FPS > END + 2: break
    seq = visemes(txt); n = len(seq)
    fs0 = max(last_f + 1, int(round(t0 * FPS)))
    if fs0 - last_f > 4: set_mouth(fs0 - 1, {})
    for i, v in enumerate(seq):
        f = int(round((t0 + (t1 - t0) * (i + 0.3) / n) * FPS))
        if f <= last_f: continue
        wts = {k: x * (0.85 if v != 'M' else 0) for k, x in W[v].items()}
        set_mouth(f, wts); last_f = f
    fe = int(round((t1 + 0.04) * FPS))
    if fe > last_f: set_mouth(fe, {}); last_f = fe

# ------------------------------------------------------------------ RENDER SETTINGS
r = sc.render; r.engine = 'CYCLES'; cy = sc.cycles
cy.device = 'CPU'; cy.samples = 32; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.03
cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transmission_bounces = 4; cy.transparent_max_bounces = 8
cy.caustics_reflective = False; cy.caustics_refractive = False; cy.sample_clamp_indirect = 4.0
r.use_persistent_data = True; sc.cycles_curves.shape = 'RIBBONS'; r.use_motion_blur = True; r.motion_blur_shutter = 0.5
r.resolution_x, r.resolution_y, r.resolution_percentage = 720, 1280, 100
r.image_settings.file_format = 'PNG'; r.image_settings.color_depth = '8'
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception: pass
sc.view_settings.exposure = 0.0
r.film_transparent = False
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'thimble_proof.blend'))
print('saved', len(bpy.data.objects), 'objects')
