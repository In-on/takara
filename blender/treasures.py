# Blender 5.x: 宝物（王冠・聖杯・魔法ランプ・魔導書・クリスタル・望遠鏡・砂時計・ダイヤモンド）を生成して GLB に書き出す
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
    'pearl': ((.9, .88, .92), 0, .3), 'amethyst': ((.35, .2, .7), 0, .1), 'gold_satin': ((1, .72, .3), 1, .35),
    'leather': ((.35, .18, .1), 0, .6), 'paper': ((.9, .84, .7), 0, .8), 'glass': ((.9, .95, 1), 0, 0), 'sand': ((.85, .72, .5), 0, .9),
    'crystal': ((.5, .4, 1), 0, 0), 'crystal_core': ((.6, .3, 1), 0, .4), 'lens': ((.1, .2, .8), 0, 0), 'diamond': ((.3, .5, 1), 0, 0)}.items()}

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

# ====================== 追加のお宝：共通ヘルパー ======================
def box(x0, x1, y0, y1, z0, z1, smooth=False):
    V = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    F = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    return clean(mk(V, F, smooth), recalc=True)

def rrect(w, h, r, n=5):
    out = []
    for cx, cy, a0 in ((w - r, h - r, 0), (-w + r, h - r, math.pi / 2), (-w + r, -h + r, math.pi), (w - r, -h + r, 1.5 * math.pi)):
        for k in range(n + 1):
            a = a0 + (math.pi / 2) * k / n; out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return out

def poly_solid(rings, tip=None, base_cap=True, smooth=False):
    """同じ点数のリング列を側面でつなぎ、先端（点）と底のふたを付ける"""
    V = []; F = []; n = len(rings[0])
    for rg in rings:
        V += [tuple(p) for p in rg]
    for i in range(len(rings) - 1):
        for k in range(n):
            a, b = i * n + k, i * n + (k + 1) % n
            F.append((a, b, b + n, a + n))
    if tip is not None:
        t = len(V); V.append(tuple(tip)); last = (len(rings) - 1) * n
        for k in range(n):
            F.append((last + k, last + (k + 1) % n, t))
    if base_cap:
        F.append(tuple(reversed(range(n))))
    return clean(mk(V, F, smooth), recalc=True)

def xtal(base, axis, r, L, tipL, n=6, rot=0.0, taper=.9):
    """六角柱の結晶（先端はとがる）"""
    Mx = frame(base, axis); ring = lambda rr, z: [Mx @ Vector((rr * math.cos(TAU * k / n + rot), rr * math.sin(TAU * k / n + rot), z)) for k in range(n)]
    return poly_solid([ring(r * taper, 0), ring(r, L * .35), ring(r * .97, L)], Mx @ Vector((0, 0, L + tipL)))

def blade(base, direction, L, w, t, bend=None):
    """菱形断面の金のとげ（炎のように反らせる）"""
    d = Vector(direction).normalized(); side = d.cross(Z)
    if side.length < 1e-4:
        side = Vector((1, 0, 0))
    side.normalize(); nrm = side.cross(d).normalized(); bend = bend or Vector((0, 0, 0))
    rings = []
    for f in (0, .45, .8):
        c = Vector(base) + d * L * f + bend * (f * f); s = 1 - .75 * f
        rings.append([c + side * w * s, c + nrm * t * s, c - side * w * s, c - nrm * t * s])
    return poly_solid(rings, Vector(base) + d * L + bend)

def lathe_rev(prof, segs, mod=None):
    return lathe(list(reversed(prof)), segs, mod)

# ====================== 魔導書 ======================
def book():
    A = Acc('book'); W, H, T = .78, 1.0, .26; FR = -math.pi / 2
    # ページ（薄い紙束を重ねて小口の縞を出す）
    NP = 14; y0, y1 = -T + .05, T - .05
    for i in range(NP):
        a = y0 + (y1 - y0) * i / NP; b = a + (y1 - y0) / NP - .005
        jit = .012 * math.sin(i * 2.3)
        A.add(box(-W + .05, W - .045 + jit, a, b, .045 + abs(jit) * .5, 2 * H - .045 - abs(jit) * .5), 'paper')
    # 表紙・裏表紙（角の丸い革板）
    cov = rrect(W, H, .05)
    A.add(plate(cov, .022, .012, stand(Vector((0, -(T - .022), H)), FR)), 'leather')
    A.add(plate(cov, .022, .012, stand(Vector((0, T - .022, H)), -FR)), 'leather')
    # 背表紙（丸みのある革）と金の背バンド
    sp_o = [(-W + .03 - (T + .015) * .75 * math.sin(math.pi * k / 24), (T + .015) * math.cos(math.pi * k / 24)) for k in range(25)]
    sp_i = [(-W + .03 - (T - .035) * .75 * math.sin(math.pi * k / 24), (T - .035) * math.cos(math.pi * k / 24)) for k in range(25)]
    A.add(plate(sp_o + list(reversed(sp_i)), H - .012, .012, Matrix.Translation(Vector((0, 0, H)))), 'leather')
    for z in (.2, .62, 1.38, 1.8):
        arc = [Vector((-W + .03 - (T + .03) * .75 * math.sin(math.pi * k / 24), (T + .03) * math.cos(math.pi * k / 24), z)) for k in range(25)]
        A.add(tube(arc, .03, bres=2), 'gold')
        A.add(tube([p + Vector((0, 0, .055)) for p in arc[2:-2]], .01, bres=1), 'gold')
        A.add(tube([p - Vector((0, 0, .055)) for p in arc[2:-2]], .01, bres=1), 'gold')
    ys = -(T + .012)
    for face, sy in ((FR, 1), (-FR, -1)):
        Mf = lambda x, z, off=0.0, sy=sy: Vector((x, (ys - off) * sy, z))
        # 金の二重枠
        A.add(tube([Mf(x, H + z, .008) for x, z in rrect(W - .1, H - .1, .04)], .015, cyclic=True, bres=1), 'gold')
        A.add(tube([Mf(x, H + z, .006) for x, z in rrect(W - .155, H - .155, .03)], .007, cyclic=True, bres=1), 'gold')
        # 四隅の金具（端を包む）とリベット
        corner = [(0, 0), (.3, 0), (.3, .055), (.13, .09), (.09, .13), (.055, .3), (0, .3)]
        for sx in (1, -1):
            for sz in (1, -1):
                pts = [(sy * (sx * (W + .012) - sx * x), sz * (H + .012) - sz * z) for x, z in corner]
                A.add(plate(pts, .01, .006, stand(Vector((0, (ys - .004) * sy, H)), face)), 'gold_satin')
                A.add(beads([Mf(sx * (W - .07), H + sz * (H - .07), .02), Mf(sx * (W - .2), H + sz * (H - .035), .016), Mf(sx * (W - .035), H + sz * (H - .2), .016)], .016), 'gold')
        # 中央の星形の金具
        star = []
        for i in range(160):
            a = TAU * i / 160
            r = .15 + .5 * abs(math.cos(2 * a)) ** 9 + .2 * abs(math.sin(2 * a)) ** 14 + .025 * math.cos(16 * a)
            star.append((r * math.cos(a) * .82, r * math.sin(a)))
        Ms = stand(Vector((0, (ys - .006) * sy, H)), face)
        A.add(plate(star, .012, .008, Ms), 'gold_satin')
        A.add(plate([(x * .55, z * .55) for x, z in star], .008, .006, Ms @ Matrix.Translation((0, 0, .018))), 'gold')
        # 唐草
        for qx in (1, -1):
            for qz in (1, -1):
                spi = c_spiral(qx * .2, qz * .24, .085, math.atan2(-qz, -qx), 1.15, 22, qx * qz)
                A.add(tube([Mf(x, H + z, .016) for x, z in spi], .011, bres=1), 'gold')
                spi2 = c_spiral(qx * (W - .27), qz * (H - .27), .06, math.atan2(qz, qx), 1.2, 20, -qx * qz)
                A.add(tube([Mf(x, H + z, .012) for x, z in spi2], .009, bres=1), 'gold')
        if sy > 0:
            p = Mf(0, H, .04); jewel(A, p, Vector((0, -1, 0)), .16, .2, 'sapphire', prongs=8)
            A.add(tube([Mf(.205 * math.cos(TAU * i / 48), H + .25 * math.sin(TAU * i / 48), .035) for i in range(48)], .016, cyclic=True, bres=1), 'gold')
            A.add(beads([Mf(.25 * math.cos(TAU * i / 12), H + .3 * math.sin(TAU * i / 12), .035) for i in range(12)], .016), 'gold')
        else:
            A.add(beads([Mf(0, H, .06)], .07), 'gold_satin')
            A.add(beads([Mf(.11 * math.cos(TAU * i / 8), H + .11 * math.sin(TAU * i / 8), .04) for i in range(8)], .02), 'gold')
    # 留め金（小口側の2本のベルト）
    for zc in (.5, 1.5):
        A.add(box(W - .03, W + .05, -T - .03, T + .03, zc - .075, zc + .075, smooth=False), 'gold')
        for sy in (1, -1):
            A.add(plate(rrect(.17, .075, .02), .012, .006, stand(Vector((W - .14, sy * (T + .02), zc)), FR if sy > 0 else -FR)), 'gold_satin')
            A.add(beads([Vector((W - .25, sy * (T + .04), zc)), Vector((W - .06, sy * (T + .04), zc))], .02), 'gold')
    # しおりのリボン
    rib = [(-.035, .06), (.035, .06), (.035, -.16), (0, -.12), (-.035, -.16)]
    A.add(plate(rib, .006, .003, stand(Vector((-.3, 0, 0)), FR)), 'velvet')
    return A.finish()

# ====================== 星晶のクリスタル ======================
def crystal():
    A = Acc('crystal')
    A.add(xtal(Vector((0, 0, .2)), Z, .34, 1.35, .55, rot=.3), 'crystal')
    # 中に見える光る芯（ガラス越しに透けて見える）
    A.add(xtal(Vector((0, 0, .45)), Z, .13, .95, .3, rot=.8), 'crystal_core')
    A.add(xtal(Vector((.06, -.04, .6)), (Z + Vector((.25, -.1, 0))).normalized(), .06, .5, .15, rot=.2), 'crystal_core')
    spec = [(0, .2, .2, .7, .26, .2), (1, .24, .3, .62, .22, .25), (2, .18, .17, .55, .2, .28), (3, .22, .26, .8, .28, .22),
            (4, .2, .15, .5, .18, .3), (5, .24, .28, .66, .24, .26), (6, .19, .22, .58, .2, .24), (7, .21, .18, .72, .24, .2)]
    for k, rr, tilt, L, tl, r in spec:
        a = TAU * k / 8 + .2
        dv = Vector((math.cos(a), math.sin(a), 0)); axis = (Z + dv * (tilt + .25)).normalized()
        A.add(xtal(Vector((0, 0, .22)) + dv * rr, axis, r * .7, L, tl * .6, rot=a), 'crystal')
        A.add(xtal(Vector((0, 0, .26)) + dv * rr + axis * .06, axis, r * .26, L * .7, tl * .3, rot=a + .5), 'crystal_core')
    # 金の台座
    A.add(lathe([(.0005, 0), (.88, 0), (.92, .025), (.92, .1), (.88, .13), (.8, .14), (.8, .2), (.72, .24), (.62, .27), (.0005, .28)], 128), 'gold')
    A.add(lathe(loop(.81, .17, .018, 10), 128, closed=True), 'gold')
    A.add(beads([Vector((math.cos(TAU * k / 44) * .925, math.sin(TAU * k / 44) * .925, .062)) for k in range(44)], .014), 'gold')
    for k in range(12):
        a = TAU * k / 12
        A.add(plate(rrect(.075, .05, .012), .02, .008, stand(Vector((math.cos(a) * .93, math.sin(a) * .93, .065)), a)), 'gold_satin')
    A.add(lathe([(.62, .26), (.66, .3), (.64, .36), (.56, .4), (.46, .41)], 112), 'gold_engr')
    A.add(beads([Vector((math.cos(TAU * k / 32) * .655, math.sin(TAU * k / 32) * .655, .315)) for k in range(32)], .012), 'gold')
    # 炎のように立ち上がる金のとげ（外側と内側の2列）
    for k in range(14):
        a = TAU * k / 14; dv = Vector((math.cos(a), math.sin(a), 0)); L = .62 if k % 2 else .48
        A.add(blade(Vector((0, 0, .3)) + dv * .62, (Z * 1.0 + dv * .75), L, .07, .03, dv * .1), 'gold')
    for k in range(10):
        a = TAU * (k + .5) / 10; dv = Vector((math.cos(a), math.sin(a), 0)); L = .85 if k % 2 else .7
        A.add(blade(Vector((0, 0, .34)) + dv * .48, (Z * 1.0 + dv * .38), L, .075, .03, dv * .08), 'gold')
    return A.finish()

# ====================== 真鍮の望遠鏡 ======================
def telescope():
    A = Acc('telescope'); R = Matrix.Rotation(math.pi / 2, 4, 'Y')
    def L(prof, mat, segs=96, closed=False):
        ob = lathe(prof, segs, closed=closed); ob.data.transform(R); A.add(ob, mat)
    L([(.0005, .03), (.2, .045), (.36, .07), (.435, .1), (.435, .12), (.0005, .12)], 'lens', 96)
    L([(.42, .1), (.445, .0), (.5, -.025), (.56, -.005), (.585, .05), (.575, .11), (.525, .15), (.535, .2), (.54, .3), (.505, .34), (.475, .37), (.48, .44), (.445, .48), (.41, .5)], 'gold', 128)
    L([(.428, .1), (.428, .5)], 'gold_in', 96)
    L([(.41, .5), (.405, 1.0), (.395, 1.5), (.385, 1.95)], 'leather', 112)
    L([(.38, 1.91), (.41, 1.92), (.435, 1.955), (.435, 2.02), (.41, 2.05), (.425, 2.09), (.425, 2.14), (.395, 2.17), (.36, 2.18), (.31, 2.2)], 'gold', 112)
    L([(.305, 2.19), (.305, 2.71)], 'gold_satin', 96)
    L([(.3, 2.69), (.34, 2.71), (.355, 2.75), (.355, 2.82), (.33, 2.85), (.25, 2.86)], 'gold', 96)
    L([(.245, 2.85), (.245, 3.24)], 'gold_satin', 96)
    L([(.24, 3.22), (.29, 3.24), (.3, 3.29), (.29, 3.35), (.245, 3.38), (.225, 3.44), (.175, 3.47), (.12, 3.47), (.0005, 3.465)], 'gold', 96)
    L([(.0005, 3.477), (.11, 3.473), (.11, 3.466), (.0005, 3.466)], 'lens', 48, closed=True)
    L(loop(.41, .52, .018, 10), 'gold', 96, closed=True)
    L(loop(.4, 1.25, .02, 10), 'gold', 96, closed=True)
    L(loop(.388, 1.9, .018, 10), 'gold', 96, closed=True)
    for z, r, n in ((.25, .545, 30), (1.99, .44, 26), (2.785, .36, 20), (3.295, .305, 16)):
        A.add(beads([R @ Vector((r * math.cos(TAU * k / n), r * math.sin(TAU * k / n), z)) for k in range(n)], .014), 'gold')
    # 吊り下げ金具
    A.add(box(1.17, 1.33, -.05, .05, -.46, -.39), 'gold')
    A.add(tube([Vector((1.25 + .075 * math.cos(TAU * i / 32), 0, -.53 + .075 * math.sin(TAU * i / 32))) for i in range(32)], .018, cyclic=True, bres=2), 'gold')
    root = A.finish(); root.rotation_euler = (0, 0, .6)  # 対物レンズを斜め前へ向ける
    return root

# ====================== 時の砂時計 ======================
def hourglass():
    A = Acc('hourglass'); TOP = 2.6
    plate_p = [(.0005, 0), (.8, 0), (.83, .02), (.83, .075), (.8, .095), (.76, .105), (.76, .15), (.72, .18), (.0005, .18)]
    A.add(lathe(plate_p, 128), 'gold')
    A.add(lathe_rev([(r, TOP - z) for r, z in plate_p], 128), 'gold')
    for z in (.048, TOP - .048):
        A.add(beads([Vector((math.cos(TAU * k / 48) * .835, math.sin(TAU * k / 48) * .835, z)) for k in range(48)], .012), 'gold')
    for z in (.15, TOP - .15):
        A.add(lathe(loop(.74, z, .016, 10), 128, closed=True), 'gold')
    # ガラス（くびれた二つの球）
    gp = [(.36, .18), (.44, .26), (.49, .4), (.49, .56), (.44, .74), (.33, .92), (.2, 1.07), (.1, 1.18), (.058, 1.26), (.052, 1.3)]
    gp = gp + [(r, TOP - z) for r, z in reversed(gp[:-1])]
    GP = [(q.x, q.y) for q in catmull([Vector(v) for v in gp], 6)]
    A.add(lathe(GP, 96), 'glass')
    g = lambda z: interp(GP, z)[0]
    for z in (.2, TOP - .2):
        A.add(lathe(loop(.37, z, .02, 10), 96, closed=True), 'gold')
    # 砂（下に山、上はすり鉢状に残る）と落ちる砂の筋
    zs = [.19 + (.62 - .19) * i / 7 for i in range(8)]
    bot = [(.0005, .19)] + [(g(z) - .018, z) for z in zs] + [(.33, .7), (.2, .79), (.09, .85), (.0005, .87)]
    A.add(lathe(bot, 72), 'sand')
    zt = [1.36 + (1.62 - 1.36) * i / 6 for i in range(7)]
    top = [(.0005, 1.36)] + [(g(z) - .018, z) for z in zt] + [(.17, 1.585), (.08, 1.55), (.0005, 1.53)]
    A.add(lathe(top, 72), 'sand')
    A.add(tube([Vector((0, 0, 1.38)), Vector((0, 0, .87))], .009, bres=1), 'sand')
    # ろくろ挽きの柱（3本）と頭の飾り・脚
    post = [(.0005, .17), (.075, .18), (.085, .24), (.06, .3), (.07, .36), (.05, .46), (.062, .6), (.045, .8), (.04, 1.0), (.055, 1.18), (.075, 1.27),
            (.08, 1.3)]
    post = post + [(r, TOP - z) for r, z in reversed(post[:-1])]
    for k in range(3):
        a = math.pi / 2 + k * TAU / 3; off = Vector((math.cos(a) * .64, math.sin(a) * .64, 0))
        ob = lathe(post, 40); ob.data.transform(Matrix.Translation(off)); A.add(ob, 'gold')
        kn = lathe([(.0005, TOP), (.05, TOP), (.065, TOP + .04), (.045, TOP + .08), (.03, TOP + .11), (.0005, TOP + .13)], 32)
        kn.data.transform(Matrix.Translation(off)); A.add(kn, 'gold')
        ft = lathe([(.0005, -.08), (.06, -.07), (.075, -.03), (.06, 0), (.0005, .001)], 32)
        ft.data.transform(Matrix.Translation(off)); A.add(ft, 'gold')
    return A.finish()

# ====================== 蒼天のダイヤモンド ======================
def diamond():
    A = Acc('diamond')
    g = gem_mesh(1.0, 1.0, 16); A.add(g, 'diamond')
    return A.finish()

roots = [crown(), chalice(), lamp(), book(), crystal(), telescope(), hourglass(), diamond()]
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
