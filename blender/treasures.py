# Blender 5.x: 宝物（王冠・聖杯・魔法ランプ）を生成して GLB に書き出す
# 実行: blender -b --factory-startup -P treasures.py -- out.glb
import bpy, bmesh, math, sys
from mathutils import Vector, Matrix

OUT = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
SC = bpy.context.scene
TAU = math.tau
Z = Vector((0, 0, 1))

# ---------- マテリアル（ゲーム側で名前ごとに高品質マテリアルへ差し替え） ----------
def get_mat(name, col, metal, rough):
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    if nt:
        b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if b is None:
            b = nt.nodes.new('ShaderNodeBsdfPrincipled')
            out = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None) or nt.nodes.new('ShaderNodeOutputMaterial')
            nt.links.new(b.outputs[0], out.inputs[0])
        b.inputs['Base Color'].default_value = (*col, 1)
        b.inputs['Metallic'].default_value = metal
        b.inputs['Roughness'].default_value = rough
    m.diffuse_color = (*col, 1)
    return m

M = {k: get_mat(k, *v) for k, v in {
    'gold': ((1, .72, .3), 1, .15), 'gold_engr': ((1, .7, .28), 1, .3), 'gold_in': ((.9, .6, .25), 1, .3),
    'velvet': ((.35, 0, .03), 0, .9), 'ruby': ((.7, 0, .05), 0, 0), 'sapphire': ((0, .05, .6), 0, 0),
    'pearl': ((.9, .88, .92), 0, .3), 'amethyst': ((.35, .2, .7), 0, .1), 'gold_satin': ((1, .72, .3), 1, .35)}.items()}

# ---------- 基本ヘルパー ----------
def link(ob):
    SC.collection.objects.link(ob)
    return ob

def set_smooth(me, s):
    me.polygons.foreach_set('use_smooth', [s] * len(me.polygons))

def mk(V, F, smooth=True):
    me = bpy.data.meshes.new('m')
    me.from_pydata([tuple(v) for v in V], [], [tuple(f) for f in F])
    me.update()
    set_smooth(me, smooth)
    return link(bpy.data.objects.new('m', me))

def clean(ob, recalc=False):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    if recalc:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data); bm.free()
    return ob

def to_mesh(ob, smooth=None):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    me.transform(ob.matrix_world)
    old = ob.data
    bpy.data.objects.remove(ob)
    try:
        if isinstance(old, bpy.types.Curve):
            bpy.data.curves.remove(old)
        elif isinstance(old, bpy.types.Mesh) and old.users == 0:
            bpy.data.meshes.remove(old)
    except Exception:
        pass
    if smooth is not None:
        set_smooth(me, smooth)
    return link(bpy.data.objects.new('m', me))

def merge(objs):
    bm = bmesh.new()
    for o in objs:
        me = o.data.copy(); me.transform(o.matrix_world); bm.from_mesh(me); bpy.data.meshes.remove(me)
        d = o.data; bpy.data.objects.remove(o)
        if d.users == 0:
            bpy.data.meshes.remove(d)
    me = bpy.data.meshes.new('merged'); bm.to_mesh(me); bm.free()
    return link(bpy.data.objects.new('merged', me))

DECI = {'gold_satin': .4, 'gold': .5, 'gold_engr': .5, 'gold_in': .4, 'velvet': .6}
class Acc:
    """マテリアルごとにパーツを集め、最後に1メッシュへ結合する"""
    def __init__(s, name):
        s.name = name; s.parts = {}
    def add(s, ob, mat):
        s.parts.setdefault(mat, []).append(ob); return ob
    def finish(s):
        root = link(bpy.data.objects.new(s.name, None))
        for mat, obs in s.parts.items():
            ob = merge(obs)
            ob.name = s.name + '_' + mat; ob.data.name = ob.name
            ob.data.materials.append(M[mat])
            if mat in DECI:
                dm = ob.modifiers.new('d', 'DECIMATE'); dm.ratio = DECI[mat]
                ob = to_mesh(ob); ob.name = s.name + '_' + mat; ob.data.name = ob.name
                if not ob.data.materials: ob.data.materials.append(M[mat])
            ob.parent = root
        return root

# ---------- 形状ジェネレーター ----------
def lathe(prof, segs=160, mod=None, closed=False, smooth=True):
    n = len(prof); V = []; F = []
    for i in range(segs):
        th = TAU * i / segs; c, s = math.cos(th), math.sin(th)
        for j, (r, z) in enumerate(prof):
            if mod:
                r, z = mod(th, j, r, z)
            V.append((r * c, r * s, z))
    m = n if closed else n - 1
    for i in range(segs):
        i2 = (i + 1) % segs
        for j in range(m):
            j2 = (j + 1) % n
            F.append((i * n + j, i2 * n + j, i2 * n + j2, i * n + j2))
    return clean(mk(V, F, smooth))

def loop(cx, cz, rr, n=14):
    """lathe 用の閉じた小円プロファイル"""
    return [(cx + rr * math.cos(TAU * k / n), cz + rr * math.sin(TAU * k / n)) for k in range(n)]

def catmull(P, n=10, closed=False):
    P = [Vector(p) for p in P]; out = []; m = len(P)
    for i in range(m if closed else m - 1):
        p1 = P[i]; p2 = P[(i + 1) % m]
        p0 = P[(i - 1) % m] if (closed or i > 0) else p1 * 2 - p2
        p3 = P[(i + 2) % m] if (closed or i + 2 < m) else p2 * 2 - p1
        for k in range(n):
            t = k / n; t2 = t * t; t3 = t2 * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    if not closed:
        out.append(P[-1])
    return out

def resample(P, step):
    P = [Vector(p) for p in P]; out = [P[0]]; acc = 0.0
    for a, b in zip(P, P[1:]):
        seg = (b - a).length; d = step - acc
        while d <= seg:
            out.append(a.lerp(b, d / seg)); d += step
        acc = (acc + seg) % step
    return out

def tube(P, r, radii=None, cyclic=False, bres=2, caps=True):
    cu = bpy.data.curves.new('c', 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = r; cu.bevel_resolution = bres; cu.use_fill_caps = caps
    sp = cu.splines.new('POLY'); sp.points.add(len(P) - 1)
    for k, p in enumerate(P):
        sp.points[k].co = (p[0], p[1], p[2], 1)
        if radii:
            sp.points[k].radius = radii[k]
    sp.use_cyclic_u = cyclic
    return to_mesh(link(bpy.data.objects.new('c', cu)), True)

def plate(outline, depth, bevel, M4):
    cu = bpy.data.curves.new('p', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'
    cu.extrude = depth; cu.bevel_depth = bevel; cu.bevel_resolution = 2
    sp = cu.splines.new('POLY'); sp.points.add(len(outline) - 1)
    for k, p in enumerate(outline):
        sp.points[k].co = (p[0], p[1], 0, 1)
    sp.use_cyclic_u = True
    ob = link(bpy.data.objects.new('p', cu)); ob.matrix_world = M4
    return to_mesh(ob)

def beads(pts, r, seg=10, ring=7):
    bm = bmesh.new()
    for p in pts:
        g = bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=r)
        bmesh.ops.translate(bm, verts=g['verts'], vec=Vector(p))
    me = bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free(); set_smooth(me, True)
    return link(bpy.data.objects.new('b', me))

def frame(p, n, up=Z):
    n = Vector(n).normalized(); x = Vector(up).cross(n)
    if x.length < 1e-4:
        x = Vector((1, 0, 0)).cross(n)
    x.normalize(); y = n.cross(x)
    m = Matrix((x, y, n)).transposed().to_4x4(); m.translation = Vector(p)
    return m

def stand(p, ang, s=1.0):
    """XY平面の板を、外向き(角度ang)に立てる行列"""
    return Matrix.Translation(Vector(p)) @ Matrix.Rotation(ang + math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Scale(s, 4)

def gem_mesh(w, h, n=16):
    """オーバル・ブリリアントカット（テーブルは +Z）"""
    s = min(w, h); ch = .36 * s; pv = .95 * s
    def ring(sc, z, off):
        return [(w * sc * math.cos(TAU * (k + off) / n), h * sc * math.sin(TAU * (k + off) / n), z) for k in range(n)]
    R = [ring(.56, ch, 0), ring(.84, ch * .5, .5), ring(1, 0, 0), ring(1, -.05 * s, 0), ring(.52, -pv * .55, .5)]
    V = []; idx = []
    for rg in R:
        idx.append(list(range(len(V), len(V) + n))); V += rg
    cul = len(V); V.append((0, 0, -pv))
    F = [tuple(idx[0])]
    def zig(A, B):
        for k in range(n):
            F.append((A[k], A[(k + 1) % n], B[k])); F.append((B[k], A[(k + 1) % n], B[(k + 1) % n]))
    zig(idx[0], idx[1]); zig(idx[2], idx[1])
    for k in range(n):
        F.append((idx[2][k], idx[2][(k + 1) % n], idx[3][(k + 1) % n], idx[3][k]))
    zig(idx[3], idx[4])
    for k in range(n):
        F.append((idx[4][k], idx[4][(k + 1) % n], cul))
    return clean(mk(V, F, smooth=False), recalc=True)

BEZEL = [(0.9, -0.3), (1.1, -0.32), (1.2, -0.1), (1.19, 0.08), (1.1, 0.2), (0.96, 0.23)]
def jewel(A, p, n, w, h, mat, up=Z, lift=None, prongs=6, bezel=True, cut=16, rot=0.0):
    s = min(w, h); lift = .22 * s if lift is None else lift
    Mx = frame(Vector(p) + Vector(n).normalized() * lift, n, up)
    g = gem_mesh(w, h, cut)
    if rot:
        g.data.transform(Matrix.Rotation(rot, 4, 'Z'))
    g.matrix_world = Mx; A.add(g, mat)
    if bezel:
        b = lathe(BEZEL, 48, closed=True)
        b.data.transform(Matrix.Diagonal((w, h, s, 1))); b.matrix_world = Mx; A.add(b, 'gold')
    if prongs:
        pts = [Mx @ Vector((1.08 * w * math.cos(TAU * k / prongs + .3), 1.08 * h * math.sin(TAU * k / prongs + .3), .2 * s)) for k in range(prongs)]
        A.add(beads(pts, .17 * s, 10, 7), 'gold')

def s_scroll(cs, cz, w, h, turns=1.25, npt=24):
    """S字の唐草（左右の渦巻き）。(s,z) の2D点列"""
    r0 = min(w / 4, h / 2) * .92; Lx = cs - w / 4; left = []
    for k in range(npt):
        t = 1 - k / (npt - 1); a = -math.pi / 2 + t * turns * TAU; rad = r0 * (1 - .78 * t)
        left.append((Lx + rad * math.cos(a), cz + rad * math.sin(a)))
    right = [(2 * cs - x, 2 * cz - y) for (x, y) in reversed(left)]
    pts = left + right
    radii = [.45 + .55 * max(0.0, math.sin(math.pi * k / (len(pts) - 1))) ** .5 for k in range(len(pts))]
    return pts, radii

def c_spiral(cx, cy, r0, a0, turns, npt=20, d=1):
    out = []
    for k in range(npt):
        t = k / (npt - 1); a = a0 + d * t * turns * TAU; rad = r0 * (1 - .8 * t)
        out.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    return out

def surf_tube(surf, pts2, off, r, radii=None, cyclic=False):
    P = []
    for (s, z) in pts2:
        p, n = surf(s, z); P.append(p + n * off)
    return tube(P, r, radii, cyclic, bres=1)

# ====================== 王冠 ======================
def crown():
    """参考画像の王冠：高い金の帯＋大きく膨らんだ赤いベルベットのドーム＋8本のアーチ＋支柱と十字架"""
    A = Acc('crown'); R = 1.0; FRONT = -math.pi / 2; NA = 8; BT = .42
    d = lambda a: Vector((math.cos(a), math.sin(a), 0))
    # --- 金の帯（高さを確保し、上下に縁と粒の列） ---
    A.add(lathe([(R, .07), (R + .014, .2), (R, .33)], 192), 'gold_engr')
    A.add(lathe([(.955, 0), (.955, BT)], 128), 'gold_in')
    A.add(lathe([(.955, 0), (1.03, 0), (1.05, .015), (1.058, .038), (1.047, .06), (1.012, .075), (.955, .075)], 192, closed=True), 'gold')
    A.add(lathe([(.955, .325), (1.012, .325), (1.047, .34), (1.058, .365), (1.05, .39), (1.03, BT), (.955, BT)], 192, closed=True), 'gold')
    A.add(beads([d(TAU * k / 120) * 1.062 + Vector((0, 0, .038)) for k in range(120)], .0125), 'gold')
    A.add(beads([d(TAU * k / 120) * 1.062 + Vector((0, 0, .365)) for k in range(120)], .0125), 'gold')
    # 帯の小さな宝石（赤い菱形と青い粒）と唐草
    surf = lambda s, z: (d(s / R) * (R + .01) + Vector((0, 0, z)), d(s / R))
    for k in range(24):
        if k % 6 == 0:
            continue
        th = FRONT + k * TAU / 24
        if k % 2:
            jewel(A, d(th) * (R + .012) + Vector((0, 0, .2)), d(th), .032, .05, 'ruby', prongs=0, bezel=True, cut=4, rot=math.pi / 4 * 0)
        else:
            jewel(A, d(th) * (R + .012) + Vector((0, 0, .2)), d(th), .022, .022, 'sapphire', prongs=4)
        for zz, sg in ((.13, 1), (.27, -1)):
            c = (th + TAU / 48) * R
            pts = c_spiral(c, zz, .03, 0 if sg > 0 else math.pi, 1.1, 16, sg)
            A.add(surf_tube(surf, pts, .004, .006), 'gold')
    # --- 赤いベルベット：帯の内側から立ち上がり、外へ大きく膨らんで頭頂へ丸く集まる ---
    Rv, Zc, Hv, A0, NP = 1.0, .66, .6, -.55, 56
    def vprof(a):
        return Rv * max(.0005, math.cos(a)) ** .8, Zc + Hv * math.sin(a)
    aa = [A0 + (math.pi / 2 - A0) * i / (NP - 1) for i in range(NP)]
    def vmod(th, j, r, z):
        a = aa[j]; puff = abs(math.sin(NA / 2 * (th - FRONT))) ** 1.4
        fade = max(0.0, math.cos(max(0.0, a))) ** .6
        crease = .014 * math.sin(3 * NA * (th - FRONT) + 2 * math.sin(5 * th)) * fade * puff
        k = 1 + (-.12 + .13 * puff + crease) * fade
        return r * k, z + .06 * puff * fade * max(0.0, math.sin(min(1.0, (a - A0) / (math.pi / 2 - A0)) * math.pi))
    A.add(lathe([vprof(a) for a in aa], 256, mod=vmod), 'velvet')
    A.add(lathe(loop(.915, .08, .06, 16), 192, closed=True,
                mod=lambda th, j, r, z: (r + .01 * math.sin(28 * th) * (r - .855) / .06, z)), 'velvet')
    # --- 8本のアーチ（ベルベットの谷に沿って頭頂で交わる） ---
    LIFT = .24  # アーチをベルベットから浮かせる高さ（肩で大きく離れ、頂点でベルベットに戻る）
    a_s = math.asin((BT - .02 - Zc) / Hv); TOPZ = Zc + Hv + .065
    for k in range(NA):
        th = FRONT + k * TAU / NA; dv = d(th); tv = Vector((-math.sin(th), math.cos(th), 0))
        ctrl = []
        for i in range(15):
            t = i / 14; a = a_s + (math.pi / 2 - a_s) * t
            r, z = vprof(a); fade = max(0.0, math.cos(max(0.0, a))) ** .6; r *= 1 + .03 * fade
            e = 1e-3; r2, z2 = vprof(a + e); n = Vector((z2 - z, -(r2 - r))).normalized()
            dip = math.cos(min(1.0, max(0.0, (t - .55) / .45)) * math.pi / 2) ** .8
            off = .065 + LIFT * math.sin(t * math.pi / 2) ** 1.6 * dip
            ctrl.append((r + n.x * off, z + n.y * off))
        ctrl[0] = (1.035, BT - .01); ctrl[-1] = (0.0, TOPZ)
        path = catmull([dv * r + Vector((0, 0, z)) for r, z in ctrl], 10)
        A.add(tube(path, .058, bres=4), 'gold_satin')
        for sgn in (-1, 1):
            A.add(tube([p + tv * (.07 * sgn) * min(1.0, p.xy.length * 3) for p in path[:-3]], .02, bres=2), 'gold')
        studs = resample(path, .09)[1:-2]
        out = [p + Vector((p.x, p.y, (p.z - .55) * .8)).normalized() * .064 for p in studs]
        A.add(beads(out[0::2], .024, 12, 8), 'pearl')
        A.add(beads(out[1::2], .026, 12, 8), 'amethyst')
    # --- 帯の上の飾り（小さな百合紋の連なり） ---
    fl = catmull([(-.12, 0), (.12, 0), (.13, .035), (.17, .07), (.2, .13), (.18, .19), (.13, .2), (.1, .16), (.11, .12), (.08, .1),
                  (.05, .12), (.055, .2), (.04, .27), (0, .34), (-.04, .27), (-.055, .2), (-.05, .12),
                  (-.08, .1), (-.11, .12), (-.1, .16), (-.13, .2), (-.18, .19), (-.2, .13), (-.17, .07), (-.13, .035)], 4, closed=True)
    for k in range(16):
        th = FRONT + (k + .5) * TAU / 16
        Mx = stand(d(th) * 1.035 + Vector((0, 0, BT - .01)), th, .55)
        A.add(plate(fl, .02, .012, Mx), 'gold_satin')
        if k % 2 == 0:
            jewel(A, Mx @ Vector((0, .17, .03)), d(th), .018, .026, 'ruby', lift=.003, prongs=0)
        A.add(beads([Mx @ Vector((0, .355, 0))], .014), 'gold')
    for k in range(1, NA, 2):
        th = FRONT + k * TAU / NA
        Mx = stand(d(th) * 1.05 + Vector((0, 0, BT - .03)), th, .72)
        A.add(plate(fl, .022, .012, Mx), 'gold_satin')
        jewel(A, Mx @ Vector((0, .16, .03)), d(th), .026, .036, 'ruby', lift=.003, prongs=4)
    # --- 四方の大きな紅玉（正面がいちばん大きい、細長い六角カット） ---
    star = catmull([(0, -.27), (.05, -.15), (.1, -.1), (.18, -.06), (.22, 0), (.18, .06), (.1, .1), (.05, .15), (0, .29),
                    (-.05, .15), (-.1, .1), (-.18, .06), (-.22, 0), (-.18, -.06), (-.1, -.1), (-.05, -.15)], 6, closed=True)
    for k in range(4):
        th = FRONT + k * math.pi / 2; big = k == 0; sc = 1.0 if big else .8
        Mf = stand(d(th) * 1.075 + Vector((0, 0, .24)), th, sc)
        A.add(plate(star, .024, .012, Mf), 'gold_satin')
        A.add(plate([(x * .62, y * .62) for x, y in star], .012, .008, Mf @ Matrix.Translation((0, 0, .03))), 'gold')
        A.add(beads([Mf @ Vector((x, y, .035)) for x, y in ((0, -.25), (0, .27), (-.2, 0), (.2, 0))], .02), 'gold')
        w, h = (.105, .165) if big else (.08, .125)
        jewel(A, Mf @ Vector((0, 0, .04)), d(th), h, w, 'ruby', lift=.022, prongs=0, bezel=False, cut=6, rot=math.pi / 2)
    # --- 頂点：交点の宝珠・宝石付きの支柱・十字架 ---
    A.add(lathe([(max(.0005, .09 * math.sin(math.pi * i / 20)), TOPZ - .09 * math.cos(math.pi * i / 20)) for i in range(21)], 64), 'gold_engr')
    z0 = TOPZ + .08
    A.add(lathe([(.0005, z0), (.07, z0), (.052, z0 + .03), (.058, z0 + .06), (.078, z0 + .09), (.062, z0 + .12), (.046, z0 + .15), (.062, z0 + .18), (.07, z0 + .2), (.0005, z0 + .205)], 64), 'gold_engr')
    for k in range(4):
        th = FRONT + k * math.pi / 2
        jewel(A, d(th) * .075 + Vector((0, 0, z0 + .09)), d(th), .022, .03, 'sapphire' if k % 2 else 'ruby', lift=.003, prongs=0)
    cross = [(-.025, .025), (-.06, .14), (.06, .14), (.025, .025), (.14, .06), (.14, -.06), (.025, -.025), (.065, -.17), (-.065, -.17), (-.025, -.025), (-.14, -.06), (-.14, .06)]
    Mc = stand(Vector((0, 0, z0 + .205 + .17)), FRONT, 1.0)
    A.add(plate(cross, .03, .012, Mc), 'gold_satin')
    for sgn in (1, -1):
        jewel(A, Mc @ Vector((0, 0, .04 * sgn)), d(FRONT) * sgn, .03, .03, 'ruby', lift=.002, prongs=4)
    A.add(beads([Mc @ Vector(p) for p in ((0, .16, 0), (.16, 0, 0), (-.16, 0, 0))], .024), 'gold')
    return A.finish()

# ====================== 聖杯 ======================
def interp(prof, z):
    for (r1, z1), (r2, z2) in zip(prof, prof[1:]):
        if z1 <= z <= z2:
            t = (z - z1) / (z2 - z1); return r1 + (r2 - r1) * t, (r2 - r1) / (z2 - z1)
    return prof[-1][0], 0

def framed_gem(A, p, n, W, H, mat, up=Z, lift=.006):
    """縦長の六角カット宝石＋尖った金の台座（参考画像のサファイア）"""
    n = Vector(n).normalized(); Mx = frame(Vector(p) + n * lift, n, up)
    ol = catmull([(0, H), (W * .78, H * .5), (W, 0), (W * .78, -H * .5), (0, -H), (-W * .78, -H * .5), (-W, 0), (-W * .78, H * .5)], 5, closed=True)
    A.add(plate([(q.x, q.y) for q in ol], .014, .008, Mx), 'gold_satin')
    A.add(tube([Mx @ Vector((q.x * .9, q.y * .9, .02)) for q in ol], .008, cyclic=True, bres=1), 'gold')
    A.add(beads([Mx @ Vector((0, H * 1.04, .012)), Mx @ Vector((0, -H * 1.04, .012))], .016), 'gold')
    jewel(A, Mx @ Vector((0, 0, .014)), n, H * .72, W * .66, mat, up=up, lift=.016, prongs=0, bezel=False, cut=6, rot=math.pi / 2)

def chalice():
    A = Acc('chalice'); FRONT = -math.pi / 2
    d = lambda a: Vector((math.cos(a), math.sin(a), 0))
    CUP = [(.34, 1.13), (.46, 1.16), (.57, 1.22), (.65, 1.31), (.70, 1.43), (.725, 1.58), (.74, 1.74), (.75, 1.86)]
    A.add(lathe([(p.x, p.y) for p in catmull([Vector((r, z)) for r, z in CUP], 6)], 144), 'gold_engr')
    A.add(lathe([(.745, 1.84), (.775, 1.86), (.8, 1.9), (.808, 1.94), (.792, 1.975), (.762, 1.992), (.726, 1.986), (.705, 1.96), (.7, 1.9), (.704, 1.84)], 144, closed=True), 'gold')
    A.add(lathe([(.706, 1.88), (.69, 1.7), (.67, 1.5), (.6, 1.33), (.48, 1.22), (.3, 1.17), (.0005, 1.15)], 160), 'gold_in')
    A.add(lathe(loop(.752, 1.8, .016, 12), 144, closed=True), 'gold')
    A.add(lathe(loop(.69, 1.36, .02, 12), 144, closed=True), 'gold')
    A.add(beads([d(TAU * k / 96) * .715 + Vector((0, 0, 1.36)) for k in range(96)], .0105), 'gold')
    A.add(beads([d(TAU * k / 100) * .773 + Vector((0, 0, 1.775)) for k in range(100)], .0085), 'gold')
    Rref = .73
    def surf(s, z):
        r, dr = interp(CUP, z); th = s / Rref
        return d(th) * r + Vector((0, 0, z)), (d(th) - Vector((0, 0, dr))).normalized()
    for k in range(6):
        th = FRONT + k * TAU / 6; s0 = th * Rref
        p, n = surf(s0, 1.585)
        jewel(A, p, n, .072, .102, 'sapphire', prongs=8)
        ring = [(s0 + .125 * math.cos(TAU * i / 40), 1.585 + .16 * math.sin(TAU * i / 40)) for i in range(40)]
        A.add(surf_tube(surf, ring, .008, .011, cyclic=True), 'gold')
        A.add(beads([surf(s0 + x, z)[0] + surf(s0 + x, z)[1] * .014 for x, z in ((0, 1.765), (0, 1.405), (.14, 1.585), (-.14, 1.585))], .016), 'gold')
        for sgn in (1, -1):
            top = c_spiral(s0 + .045 * sgn, 1.72, .05, math.pi if sgn > 0 else 0, 1.1, 18, -sgn)
            A.add(surf_tube(surf, top, .008, .007), 'gold')
            bot = [(x, 2 * 1.585 - y) for x, y in top]
            A.add(surf_tube(surf, bot, .008, .007), 'gold')
        sm = s0 + Rref * TAU / 12
        p, n = surf(sm, 1.585)
        jewel(A, p, n, .03, .03, 'sapphire', prongs=4)
        for sgn in (1, -1):
            pts, rad = s_scroll(sm + .135 * sgn, 1.585, .17, .075)
            if sgn < 0:
                pts = [(2 * (sm - .135) - x, y) for x, y in pts]
            A.add(surf_tube(surf, pts, .008, .008, rad), 'gold')
        for z in (1.475, 1.695):
            p, n = surf(sm, z); A.add(beads([p + n * .012], .014), 'gold')
    # がく（ゴドロン装飾）
    cal = [(.1, .96), (.16, .99), (.24, 1.04), (.31, 1.09), (.36, 1.14), (.37, 1.17), (.33, 1.19)]
    A.add(lathe(cal, 144, mod=lambda th, j, r, z: (r * (1 + .1 * (abs(math.cos(6 * (th - FRONT))) ** .6 - .4) * math.sin(j / 6 * math.pi)), z)), 'gold')
    # 柄と節（ノブ）
    stem = [(.2, .38), (.12, .41), (.11, .44), (.135, .46), (.11, .48), (.1, .52), (.12, .55), (.17, .58), (.21, .62), (.222, .65), (.21, .68),
            (.17, .72), (.12, .75), (.1, .78), (.11, .82), (.13, .84), (.11, .86), (.095, .9), (.105, .97)]
    A.add(lathe(stem, 160, mod=lambda th, j, r, z: (r * (1 + (.07 * math.cos(6 * (th - FRONT)) if 7 <= j <= 11 else 0)), z)), 'gold_engr')
    for k in range(6):
        th = FRONT + TAU / 12 + k * TAU / 6
        jewel(A, d(th) * .2 + Vector((0, 0, .65)), d(th), .028, .034, 'sapphire', prongs=4)
    A.add(lathe(loop(.135, .46, .014, 10), 96, closed=True), 'gold')
    A.add(lathe(loop(.13, .84, .014, 10), 96, closed=True), 'gold')
    # 台座
    FOOT = [(.2, .38), (.27, .33), (.36, .26), (.46, .2), (.56, .15), (.64, .12)]
    A.add(lathe(FOOT, 192), 'gold_engr')
    A.add(lathe([(.0005, 0), (.72, 0), (.737, .02), (.733, .05), (.712, .07), (.69, .09), (.665, .112), (.63, .13)], 144), 'gold')
    A.add(lathe(loop(.64, .125, .016, 12), 144, closed=True), 'gold')
    A.add(beads([d(TAU * k / 80) * .728 + Vector((0, 0, .06)) for k in range(80)], .011), 'gold')
    def zf(r):
        for (r1, z1), (r2, z2) in zip(FOOT, FOOT[1:]):
            if r1 <= r <= r2:
                return z1 + (z2 - z1) * (r - r1) / (r2 - r1)
        return FOOT[-1][1]
    for k in range(6):
        th = FRONT + k * TAU / 6
        p = d(th) * .48 + Vector((0, 0, zf(.48))); n = (d(th) + Vector((0, 0, 1.8))).normalized()
        jewel(A, p, n, .045, .06, 'sapphire', up=d(th) * -1 + Vector((0, 0, .001)), prongs=6)
        mid = th + TAU / 12
        A.add(beads([d(mid) * .5 + Vector((0, 0, zf(.5) + .012))], .018), 'gold')
        for sgn in (1, -1):
            arc = []
            for i in range(19):
                t = i / 18; a = th + sgn * (.13 + .27 * t); rr = .47 + .05 * math.sin(t * math.pi * 2)
                arc.append(d(a) * rr + Vector((0, 0, zf(rr) + .01)))
            A.add(tube(arc, .007, [.6 + .4 * math.sin(math.pi * i / 18) for i in range(19)], bres=1), 'gold')
    return A.finish()

# ====================== 魔法ランプ ======================
def lamp():
    A = Acc('lamp'); FRONT = -math.pi / 2; SX = 1.15; zc, rx, rz = .86, .62, .37
    # 胴体＋細長い注ぎ口を一体化（ボクセルリメッシュで滑らかに接合）
    prof = [(max(.0005, rx * math.sin(math.pi - math.pi * i / 48)), zc + rz * math.cos(math.pi - math.pi * i / 48)) for i in range(49)]
    body = lathe(prof, 128); body.data.transform(Matrix.Diagonal((SX, 1, 1, 1)))
    sp_ctrl = [(.45, 0, .8), (.78, 0, .82), (1.04, 0, .87), (1.25, 0, .96), (1.4, 0, 1.1), (1.5, 0, 1.27), (1.58, 0, 1.42), (1.67, 0, 1.53), (1.77, 0, 1.59)]
    spath = catmull(sp_ctrl, 14); nn = len(spath)
    def srad(t):
        flare = max(0.0, (t - .86) / .14) ** 2
        return .25 * (1 - t) ** 1.6 + .038 + .018 * flare
    spout = tube(spath, 1.0, [srad(i / (nn - 1)) for i in range(nn)], bres=6)
    neck = lathe([(.0005, 1.05), (.33, 1.05), (.33, 1.2), (.0005, 1.2)], 96)
    blob = merge([body, spout, neck])
    m = blob.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .011
    try:
        m.use_smooth_shade = True
    except Exception:
        pass
    s = blob.modifiers.new('s', 'SMOOTH'); s.factor = .6; s.iterations = 8
    dm = blob.modifiers.new('d', 'DECIMATE'); dm.ratio = .45
    A.add(to_mesh(blob, True), 'gold_engr')
    # 注ぎ口の先端（開いた口）
    tip = Vector(sp_ctrl[-1]); tg = (Vector(sp_ctrl[-1]) - Vector(sp_ctrl[-2])).normalized()
    Mt = frame(tip, tg, Vector((0, 1, 0)))
    A.add(tube([Mt @ Vector((.062 * math.cos(TAU * i / 40), .062 * math.sin(TAU * i / 40), 0)) for i in range(40)], .014, cyclic=True), 'gold')
    A.add(beads([Mt @ Vector((0, 0, -.025))], .048), 'gold_in')
    for t in (.55, .8):
        i = int(t * (nn - 1)); p = spath[i]; tgv = (spath[i + 1] - spath[i - 1]).normalized(); Mr = frame(p, tgv, Vector((0, 1, 0)))
        rr = srad(t) + .006
        A.add(tube([Mr @ Vector((rr * math.cos(TAU * j / 36), rr * math.sin(TAU * j / 36), 0)) for j in range(36)], .013, cyclic=True), 'gold')
    # 楕円体の表面
    def epos(th, z):
        cphi = max(-1, min(1, (z - zc) / rz)); r = rx * math.sqrt(1 - cphi * cphi)
        p = Vector((SX * r * math.cos(th), r * math.sin(th), z))
        n = Vector((p.x / (SX * rx) ** 2, p.y / rx ** 2, (z - zc) / rz ** 2)).normalized()
        return p, n
    esurf = lambda s, z: epos(s / rx, z)
    # 肩と腰の飾り帯
    for z, rr in ((1.06, .02), (1.0, .013), (.62, .016), (.57, .02)):
        A.add(tube([epos(TAU * i / 128, z)[0] + epos(TAU * i / 128, z)[1] * .008 for i in range(128)], rr, cyclic=True), 'gold')
    for i in range(18):
        th = FRONT + TAU * (i + .5) / 18
        if abs(math.cos(th)) > .7 or abs(math.sin(th)) > .93:
            continue
        p, n = epos(th, 1.03); jewel(A, p, n, .024, .03, 'sapphire', prongs=4)
    A.add(beads([epos(TAU * i / 72, .595)[0] + epos(TAU * i / 72, .595)[1] * .01 for i in range(72) if abs(math.cos(TAU * i / 72)) < .75], .01), 'gold')
    # 正面と背面：尖った台座の大きなサファイア＋唐草
    for th in (FRONT, FRONT + math.pi):
        s0 = th * rx
        p, n = esurf(s0, .81)
        framed_gem(A, p, n, .105, .17, 'sapphire', lift=.012)
        for sgn in (1, -1):
            pts, rad = s_scroll(s0 + .27 * sgn, .81, .22, .1)
            if sgn < 0:
                pts = [(2 * (s0 - .27) - x, y) for x, y in pts]
            A.add(surf_tube(esurf, pts, .009, .009, rad), 'gold')
            for zz, a0, dd in ((.93, 0 if sgn < 0 else math.pi, sgn), (.69, math.pi if sgn < 0 else 0, -sgn)):
                spi = c_spiral(s0 + .17 * sgn, zz, .045, a0, 1.2, 18, dd)
                A.add(surf_tube(esurf, spi, .008, .007), 'gold')
        A.add(beads([esurf(s0 + .43 * sgn, .81)[0] + esurf(s0 + .43 * sgn, .81)[1] * .012 for sgn in (1, -1)], .02), 'gold')
    # 首と玉ねぎ形の蓋・尖塔
    A.add(lathe([(.30, 1.12), (.35, 1.13), (.365, 1.16), (.355, 1.19), (.32, 1.2)], 128, closed=True), 'gold')
    lid = [(.345, 1.19), (.36, 1.21), (.355, 1.235), (.335, 1.25), (.345, 1.29), (.335, 1.34), (.3, 1.4), (.245, 1.45), (.185, 1.49), (.14, 1.51),
           (.13, 1.53), (.15, 1.55), (.145, 1.58), (.115, 1.61), (.09, 1.64), (.1, 1.67), (.085, 1.7), (.05, 1.73), (.04, 1.77), (.06, 1.81), (.05, 1.85),
           (.028, 1.9), (.012, 1.97), (.0005, 2.02)]
    A.add(lathe(lid, 160), 'gold_engr')
    A.add(beads([Vector((math.cos(TAU * k / 60) * .348, math.sin(TAU * k / 60) * .348, 1.29)) for k in range(60)], .0095), 'gold')
    A.add(lathe(loop(.148, 1.545, .014, 10), 96, closed=True), 'gold')
    for k in range(6):
        th = FRONT + k * TAU / 6; p = Vector((math.cos(th) * .3, math.sin(th) * .3, 1.395))
        n = Vector((math.cos(th), math.sin(th), .8)).normalized()
        jewel(A, p, n, .028, .036, 'sapphire', prongs=4)
    for k in range(4):
        th = FRONT + math.pi / 4 + k * math.pi / 2
        jewel(A, Vector((math.cos(th) * .108, math.sin(th) * .108, 1.615)), Vector((math.cos(th), math.sin(th), .5)), .016, .02, 'sapphire', prongs=0)
    # 取っ手：胴の上から大きく弧を描き、下で外へ巻く
    hctrl = [(-.6, 0, 1.02), (-.84, 0, 1.27), (-1.07, 0, 1.42), (-1.29, 0, 1.4), (-1.4, 0, 1.22), (-1.37, 0, 1.0), (-1.22, 0, .85), (-.98, 0, .74), (-.66, 0, .72)]
    hp = catmull(hctrl, 12); hn = len(hp)
    A.add(tube(hp, 1.0, [.056 - .016 * math.sin(math.pi * i / (hn - 1)) for i in range(hn)], bres=4), 'gold')
    thumb = [Vector((x, 0, z)) for x, z in c_spiral(-1.0, 1.55, .075, -math.pi / 2 - .3, 1.3, 26, 1)]
    A.add(tube([Vector((-.95, 0, 1.4))] + thumb, .021, bres=2), 'gold')
    curl = [Vector((x, 0, z)) for x, z in c_spiral(-1.5, .86, .075, 0.3, 1.3, 26, -1)]
    A.add(tube([Vector((-1.36, 0, .97))] + curl, .02, bres=2), 'gold')
    A.add(beads([Vector((-1.4, 0, 1.2)) + Vector((0, s * .05, 0)) for s in (-1, 1)], .018), 'gold')
    # 台座：くびれた柄とノブ、広がる裾
    foot = [(.0005, -.26), (.47, -.26), (.49, -.24), (.485, -.21), (.455, -.19), (.4, -.16), (.32, -.12), (.24, -.07), (.17, -.01), (.13, .05),
            (.11, .1), (.13, .14), (.165, .18), (.17, .21), (.14, .25), (.11, .29), (.105, .35), (.13, .42), (.18, .48), (.24, .53)]
    A.add(lathe(foot, 160, mod=lambda th, j, r, z: (r * (1 + (.08 * math.cos(6 * (th - FRONT)) if 12 <= j <= 14 else 0)), z)), 'gold_engr')
    A.add(beads([Vector((math.cos(TAU * k / 70) * .49, math.sin(TAU * k / 70) * .49, -.225)) for k in range(70)], .0105), 'gold')
    for z, r in ((.29, .118), (.1, .118), (.42, .135)):
        A.add(lathe(loop(r, z, .016, 10), 96, closed=True), 'gold')
    for k in range(6):
        th = FRONT + k * TAU / 6
        jewel(A, Vector((math.cos(th) * .185, math.sin(th) * .185, .195)), Vector((math.cos(th), math.sin(th), .1)), .022, .028, 'sapphire', prongs=4)
    for k in range(6):
        th = FRONT + k * TAU / 6
        p = Vector((math.cos(th) * .32, math.sin(th) * .32, -.12)); n = Vector((math.cos(th), math.sin(th), 1.6)).normalized()
        framed_gem(A, p, n, .045, .07, 'sapphire', up=Vector((-math.cos(th), -math.sin(th), .001)))
    return A.finish()

roots = [crown(), chalice(), lamp()]
keep = set()
for r in roots:
    keep.add(r.name); keep.update(c.name for c in r.children)
for o in list(bpy.data.objects):
    if o.name not in keep:
        bpy.data.objects.remove(o)
for r in roots:
    tris = sum(len(c.data.loop_triangles) if c.data.calc_loop_triangles() is None else 0 for c in r.children)
    print('MODEL', r.name, 'children', len(r.children), 'tris', tris)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_apply=True, export_yup=True, export_texcoords=False)
print('EXPORTED', OUT)
