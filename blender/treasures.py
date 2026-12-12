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
    'crystal': ((.5, .4, 1), 0, 0), 'crystal_core': ((.6, .3, 1), 0, .4), 'lens': ((.1, .2, .8), 0, 0), 'diamond': ((.3, .5, 1), 0, 0),
    'silver': ((.85, .86, .9), 1, .2), 'silver_engr': ((.8, .82, .86), 1, .3), 'silver_satin': ((.85, .86, .9), 1, .35),
    'bronze_engr': ((.7, .45, .25), 1, .35), 'bronze_satin': ((.75, .5, .3), 1, .4), 'blade': ((.8, .78, 1), 1, .15), 'blade_dark': ((.4, .4, .5), 1, .3),
    'enamel': ((.2, .4, .8), 0, .3), 'iron': ((.1, .08, .07), .6, .6), 'gem_white': ((1, 1, 1), 0, 0), 'ruby_big': ((.8, .05, .1), 0, 0),
    'sapphire_big': ((.05, .15, .8), 0, 0),
    'gold_field': ((1, .72, .3), 1, .3), 'silver_field': ((.85, .86, .9), 1, .3), 'bronze_field': ((.75, .5, .3), 1, .35),
    'gold_relief': ((1, .72, .3), 1, .15), 'silver_relief': ((.85, .86, .9), 1, .15), 'bronze_relief': ((.75, .5, .3), 1, .2)}.items()}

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

def plate_h(outlines, depth, bevel, M4):
    """穴あきの板（2つ目以降の輪郭が穴になる）"""
    cu = bpy.data.curves.new('p', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'
    cu.extrude = depth; cu.bevel_depth = bevel; cu.bevel_resolution = 2
    for outline in outlines:
        sp = cu.splines.new('POLY'); sp.points.add(len(outline) - 1)
        for k, p in enumerate(outline):
            sp.points[k].co = (p[0], p[1], 0, 1)
        sp.use_cyclic_u = True
    ob = link(bpy.data.objects.new('p', cu)); ob.matrix_world = M4
    return to_mesh(ob)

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
    Rv, Zc, Hv, A0, NP = 1.07, .68, .72, -.55, 56  # 赤いベルベットを大きめに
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
    LIFT = .28  # アーチをベルベットから浮かせる高さ（肩で大きく離れ、頂点でベルベットに戻る）
    a_s = math.asin((BT - .02 - Zc) / Hv); TOPZ = Zc + Hv + .065
    for k in range(NA):
        th = FRONT + k * TAU / NA; dv = d(th); tv = Vector((-math.sin(th), math.cos(th), 0))
        ctrl = []
        for i in range(15):
            t = i / 14; a = a_s + (math.pi / 2 - a_s) * t
            r, z = vprof(a); fade = max(0.0, math.cos(max(0.0, a))) ** .6; r *= 1 + .03 * fade
            e = 1e-3; r2, z2 = vprof(a + e); n = Vector((z2 - z, -(r2 - r))).normalized()
            dip = math.cos(min(1.0, max(0.0, (t - .62) / .38)) * math.pi / 2) ** .7
            off = .065 + LIFT * math.sin(t * math.pi / 2) ** 1.2 * dip
            wide = .16 * math.sin(math.pi * min(1.0, t / .8)) ** .7  # 外側へ大きく開く
            ctrl.append((r + n.x * off + wide, z + n.y * off))
        ctrl[0] = (1.035, BT - .01); ctrl[-1] = (0.0, TOPZ)
        path = catmull([dv * r + Vector((0, 0, z)) for r, z in ctrl], 10)
        ob = tube(path, .058, bres=4)                         # アーチ：厚みは元のまま、横幅だけ広げる（アーチは dv・Z の面内にあるので tv 方向だけ伸ばす）
        for v in ob.data.vertices: v.co = v.co + tv * (v.co.dot(tv) * .55)
        A.add(ob, 'gold_satin')
        for sgn in (-1, 1):
            A.add(tube([p + tv * (.1 * sgn) * min(1.0, p.xy.length * 3) for p in path[:-3]], .02, bres=2), 'gold')
        studs = resample(path, .18)[1:-1]  # 粒は大きめ・数は半分
        out = [p + Vector((p.x, p.y, (p.z - .55) * .8)).normalized() * .074 for p in studs]
        A.add(beads(out[0::2][1 if k == 0 else 0:], .036, 14, 10), 'pearl')   # 正面は宝石の台に被る一番下の真珠を省く
        A.add(beads(out[1::2], .038, 14, 10), 'amethyst')
    # --- 帯の上の飾り（小さな百合紋の連なり） ---
    fl = catmull([(-.12, 0), (.12, 0), (.13, .035), (.17, .07), (.2, .13), (.18, .19), (.13, .2), (.1, .16), (.11, .12), (.08, .1),
                  (.05, .12), (.055, .2), (.04, .27), (0, .34), (-.04, .27), (-.055, .2), (-.05, .12),
                  (-.08, .1), (-.11, .12), (-.1, .16), (-.13, .2), (-.18, .19), (-.2, .13), (-.17, .07), (-.13, .035)], 4, closed=True)
    for k in range(16):
        if k in (0, 15):
            continue  # 正面の大きな飾りの後ろは省く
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
    # --- 四方の大きな宝石（正面は大きく持ち上げた台座に大粒の蒼玉、側面と後ろは紅玉） ---
    star = catmull([(0, -.27), (.05, -.15), (.1, -.1), (.18, -.06), (.22, 0), (.18, .06), (.1, .1), (.05, .15), (0, .29),
                    (-.05, .15), (-.1, .1), (-.18, .06), (-.22, 0), (-.18, -.06), (-.1, -.1), (-.05, -.15)], 6, closed=True)
    for k in range(4):
        th = FRONT + k * math.pi / 2; big = k == 0; sc = 1.36 if big else .8
        Mf = stand(d(th) * (1.095 if big else 1.075) + Vector((0, 0, .315 if big else .24)), th, sc)   # 正面の大きな宝石と金のふちは少し下げる（.365 → .315）
        # 正面は下げた分（.05）だけ下のとがりを短くして、帯の下へのはみ出しを前と同じにする
        DB = .05 / sc if big else 0.0
        st = [(x, y + DB * max(0.0, (-y - .15) / .12)) for x, y in star]
        A.add(plate(st, .024, .012, Mf), 'gold_satin')
        A.add(plate([(x * .62, y * .62) for x, y in st], .012, .008, Mf @ Matrix.Translation((0, 0, .03))), 'gold')
        A.add(beads([Mf @ Vector((x, y, .035)) for x, y in ((0, -.25 + DB), (0, .27), (-.2, 0), (.2, 0))], .02), 'gold')
        w, h = (.15, .235) if big else (.08, .125)
        jewel(A, Mf @ Vector((0, 0, .04)), d(th), h, w, 'sapphire_big' if big else 'ruby', lift=.03 if big else .022, prongs=0, bezel=False, cut=6, rot=math.pi / 2)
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
    stem = [(.16, .38), (.12, .41), (.11, .44), (.135, .46), (.11, .48), (.1, .52), (.12, .55), (.17, .58), (.21, .62), (.222, .65), (.21, .68),
            (.17, .72), (.12, .75), (.1, .78), (.11, .82), (.13, .84), (.11, .86), (.095, .9), (.105, .97)]
    A.add(lathe(stem, 160, mod=lambda th, j, r, z: (r * (1 + (.07 * math.cos(6 * (th - FRONT)) if 7 <= j <= 11 else 0)), z)), 'gold_engr')
    for k in range(6):
        th = FRONT + TAU / 12 + k * TAU / 6
        jewel(A, d(th) * .2 + Vector((0, 0, .65)), d(th), .028, .034, 'sapphire', prongs=4)
    A.add(lathe(loop(.135, .46, .014, 10), 96, closed=True), 'gold')
    A.add(lathe(loop(.13, .84, .014, 10), 96, closed=True), 'gold')
    # 台座（全体を小さめに：半径×0.78）
    A0 = A
    class Small:
        def add(self, ob, m):
            ob.data.transform(Matrix.Diagonal((.78, .78, 1, 1)) @ ob.matrix_world); ob.matrix_world = Matrix.Identity(4); A0.add(ob, m)
    A = Small()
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
    return A0.finish()

# ====================== 魔法ランプ ======================
def lamp():
    A = Acc('lamp'); FRONT = -math.pi / 2; SX = 1.15; zc, rx, rz = .86, .62, .37
    # 胴体＋細長い注ぎ口を一体化（ボクセルリメッシュで滑らかに接合）
    prof = [(max(.0005, rx * math.sin(math.pi - math.pi * i / 48)), zc + rz * math.cos(math.pi - math.pi * i / 48)) for i in range(49)]
    body = lathe(prof, 128); body.data.transform(Matrix.Diagonal((SX, 1, 1, 1)))
    # 注ぎ口：つなぎ目は太く、下の線は反りながらゆるく上がり、上の線は先だけ少し反る。先は真っ直ぐな管。先端は斜めに切った切り口に穴が開く
    TA = math.radians(25); td = Vector((math.cos(TA), 0, math.sin(TA)))     # 先の真っ直ぐな部分の向き
    t0 = Vector((1.45, 0, 1.2))                                               # 真っ直ぐな部分の始まり
    sp_ctrl = [(.3, 0, .87), (.55, 0, .915), (.8, 0, .97), (1.0, 0, 1.03), (1.2, 0, 1.1), (1.35, 0, 1.16)]
    sp_ctrl += [tuple(t0 + td * (.12 * k)) for k in range(5)]
    spath = catmull(sp_ctrl, 14); nn = len(spath)
    rtab = [(.3, .25), (.55, .255), (.8, .19), (1.0, .14), (1.2, .095), (1.35, .075), (1.45, .07)]
    def srad(x):
        if x <= rtab[0][0]:
            return rtab[0][1]
        for (x0, r0), (x1, r1) in zip(rtab, rtab[1:]):
            if x <= x1:
                return r0 + (r1 - r0) * (x - x0) / (x1 - x0)
        return rtab[-1][1]
    spout = tube(spath, 1.0, [srad(p.x) for p in spath], bres=6)
    neck = lathe([(.0005, 1.05), (.33, 1.05), (.33, 1.2), (.0005, 1.2)], 96)
    blob = merge([body, spout, neck])
    m = blob.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .011
    try:
        m.use_smooth_shade = True
    except Exception:
        pass
    s = blob.modifiers.new('s', 'SMOOTH'); s.factor = .6; s.iterations = 8
    dm = blob.modifiers.new('d', 'DECIMATE'); dm.ratio = .45
    blob = to_mesh(blob, True)
    # 先端を斜めに切り落とす（切り口は上向き、下の縁が前へ出る）
    tu = Vector((-td.z, 0, td.x)); cc = t0 + td * .26
    cn = (td * math.cos(math.radians(40)) + tu * math.sin(math.radians(40))).normalized()
    ca = tu.cross(cn).normalized() if abs(cn.y) < .9 else Vector((1, 0, 0)); cb = cn.cross(ca)
    cutter = box(-.6, .6, -.6, .6, 0, 1.2); cutter.data.transform(Matrix.Translation(cc) @ Matrix((ca, cb, cn)).transposed().to_4x4())
    blob = boolop(blob, cutter)
    # 切り口から管の中へ穴をあける
    hole = tube([cc + td * .2, cc - td * .3], .052, bres=4)
    blob = boolop(blob, hole)
    set_smooth(blob.data, True)
    A.add(blob, 'gold_engr')
    # 穴の奥は暗く（すすけた内側）。切り口より少し奥で止める
    liner = tube([cc + td * .2, cc - td * .3], .051, bres=4)
    cut2 = box(-.6, .6, -.6, .6, 0, 1.2); cut2.data.transform(Matrix.Translation(cc - cn * .03) @ Matrix((ca, cb, cn)).transposed().to_4x4())
    A.add(boolop(liner, cut2), 'iron')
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
    A.add(tube(hp, 1.0, [.062 + .01 * math.sin(math.pi * i / (hn - 1)) ** 2 for i in range(hn)], bres=4), 'gold')   # 中ほどがややふくらむ太い取っ手
    thumb = [Vector((x, 0, z)) for x, z in c_spiral(-1.0, 1.56, .085, -math.pi / 2 - .3, 1.3, 26, 1)]
    A.add(tube([Vector((-.95, 0, 1.4))] + thumb, 1.0, [.042 - .018 * k / 26 for k in range(27)], bres=3), 'gold')
    A.add(beads([thumb[-1]], .028, 12, 8), 'gold')
    curl = [Vector((x, 0, z)) for x, z in c_spiral(-1.51, .86, .085, 0.3, 1.3, 26, -1)]
    A.add(tube([Vector((-1.36, 0, .97))] + curl, 1.0, [.042 - .018 * k / 26 for k in range(27)], bres=3), 'gold')
    A.add(beads([curl[-1]], .028, 12, 8), 'gold')
    A.add(beads([Vector((-1.41, 0, 1.2)) + Vector((0, s * .06, 0)) for s in (-1, 1)], .024), 'gold')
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
def nxtal(base, axis, r, L, tipL, n=6, seed=0, taper=.88):
    """自然な結晶：面ごとに幅がふぞろいな柱で、先は面ごとに高さの違う斜めの面でとがる（頂点も少し中心からずれる）"""
    import random
    rnd = random.Random(seed); Mx = frame(base, axis)
    ang = [TAU * k / n + rnd.uniform(-.18, .18) for k in range(n)]
    rad = [rnd.uniform(.78, 1.15) for _ in range(n)]
    def ring(sc, z, j=0.0):
        return [Mx @ Vector((r * sc * rad[k] * math.cos(ang[k]), r * sc * rad[k] * math.sin(ang[k]), z + (rnd.uniform(-j, j) if j else 0))) for k in range(n)]
    tipz = [L + rnd.uniform(-.25, .12) * tipL for _ in range(n)]          # 柱の終わりの高さを面ごとにずらす
    top = [Mx @ Vector((r * .96 * rad[k] * math.cos(ang[k]), r * .96 * rad[k] * math.sin(ang[k]), tipz[k])) for k in range(n)]
    off = Vector((rnd.uniform(-.18, .18) * r, rnd.uniform(-.18, .18) * r, 0))
    apex = Mx @ (off + Vector((0, 0, L + tipL)))
    return poly_solid([ring(taper, 0), ring(.98, L * .4), top], apex)

def crystal():
    """星晶のクリスタル：中央に太く短い青紫の結晶、まわりに短い結晶（紫・青・桃色）。
    結晶は面ごとに幅や先の角度がふぞろいな自然な形。土台は前の金の台座のまま"""
    A = Acc('crystal')
    Zb = .26
    A.add(nxtal(Vector((0, 0, Zb)), Z, .38, .82, .46, n=6, seed=3), 'xtal_blue')
    A.add(nxtal(Vector((0, 0, Zb + .1)), Z, .17, .62, .28, n=6, seed=8), 'crystal_core')          # 内側から淡く光る芯
    spec = [  # 角度, 根元の距離, 傾き, 長さ, 先, 太さ, 面の数, 色
        (.15, .32, .5, .42, .2, .15, 6, 'xtal_violet'), (.95, .34, .7, .28, .14, .12, 5, 'xtal_pink'),
        (1.75, .32, .45, .48, .22, .16, 6, 'xtal_violet'), (2.5, .35, .75, .26, .13, .11, 6, 'xtal_blue2'),
        (3.25, .31, .55, .38, .18, .14, 5, 'xtal_violet'), (4.0, .34, .72, .27, .13, .115, 6, 'xtal_pink'),
        (4.75, .32, .48, .45, .21, .15, 6, 'xtal_violet'), (5.5, .35, .78, .24, .12, .11, 5, 'xtal_blue2'),
        (.55, .44, 1.05, .16, .09, .075, 6, 'xtal_pink'), (2.1, .45, 1.1, .15, .08, .07, 6, 'xtal_violet'),
        (3.65, .44, 1.05, .17, .09, .075, 6, 'xtal_blue2'), (5.1, .45, 1.1, .14, .08, .07, 6, 'xtal_violet')]
    for i, (a, rr, tilt, L, tl, r, n, mat) in enumerate(spec):
        dv = Vector((math.cos(a), math.sin(a), 0)); axis = (Z + dv * tilt).normalized()
        A.add(nxtal(Vector((0, 0, Zb)) + dv * rr, axis, r, L, tl, n=n, seed=20 + i), mat)
    # 金の台座（前のまま）
    A.add(lathe([(.0005, 0), (.88, 0), (.92, .025), (.92, .1), (.88, .13), (.8, .14), (.8, .2), (.72, .24), (.62, .27), (.0005, .28)], 128), 'gold')
    A.add(lathe(loop(.81, .17, .018, 10), 128, closed=True), 'gold')
    A.add(beads([Vector((math.cos(TAU * k / 44) * .925, math.sin(TAU * k / 44) * .925, .062)) for k in range(44)], .014), 'gold')
    for k in range(12):
        a = TAU * k / 12
        A.add(plate(rrect(.075, .05, .012), .02, .008, stand(Vector((math.cos(a) * .93, math.sin(a) * .93, .065)), a)), 'gold_satin')
    A.add(lathe([(.62, .26), (.66, .3), (.64, .36), (.56, .4), (.46, .41)], 112), 'gold_engr')
    A.add(beads([Vector((math.cos(TAU * k / 32) * .655, math.sin(TAU * k / 32) * .655, .315)) for k in range(32)], .012), 'gold')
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

# ====================== 第3弾：コイン・装身具・鍵 ======================
import random

def flat(ob, z0, s):
    ob.data.transform(Matrix.Translation((0, 0, z0)) @ Matrix.Diagonal((1, 1, s, 1)) @ Matrix.Translation((0, 0, -z0)))
    return ob

def blob(c, rx, ry, rz, rot=0.0, z0=0.0):
    b = beads([Vector((0, 0, 0))], 1.0, 24, 14)
    b.data.transform(Matrix.Translation((c[0], c[1], z0)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Diagonal((rx, ry, rz, 1)))
    return b

def ftube(pts, r, z0, radii=None, sq=.55):
    """浮き彫り用の平たいチューブ（コインの面に沿う）"""
    ob = tube([Vector((x, y, z0)) for x, y in pts], r, radii, bres=2)
    return flat(ob, z0, sq)

def ridge_point(ang, r0, r, w, h, z0):
    d = Vector((math.cos(ang), math.sin(ang), 0)); pp = Vector((-d.y, d.x, 0))
    C = d * r0 + Vector((0, 0, z0 + h)); L = d * r0 + pp * w + Vector((0, 0, z0)); R = d * r0 - pp * w + Vector((0, 0, z0)); T = d * r + Vector((0, 0, z0))
    return clean(mk([L, T, C, R], [(0, 1, 2), (1, 3, 2), (0, 3, 1)], smooth=False), recalc=True)

def coin(name, metal, emblem, seed):
    A = Acc(name); TH = .075; rnd = random.Random(seed)
    body, satin, relief = metal + '_field', metal + '_relief', metal + '_relief'
    prof = [(.0005, TH - .012), (.78, TH - .012), (.8, TH - .004), (.835, TH + .028), (.965, TH + .03), (.995, TH + .012), (1.0, 0),
            (.995, -TH - .012), (.965, -TH - .03), (.835, -TH - .028), (.8, -TH + .004), (.78, -TH + .012), (.0005, -TH + .012)]
    A.add(lathe(prof, 160, mod=lambda th, j, r, z: (r * (1 + .012 * math.sin(5 * th + seed) + .007 * math.sin(11 * th + 2 * seed)), z)), body)
    for sz in (1, -1):
        zf = sz * (TH - .012)
        A.add(beads([Vector((.775 * math.cos(TAU * k / 72), .775 * math.sin(TAU * k / 72), zf)) for k in range(72)], .011), satin)
        A.add(tube([Vector((.585 * math.cos(TAU * k / 96), .585 * math.sin(TAU * k / 96), zf + sz * .004)) for k in range(96)], .011, cyclic=True, bres=1), satin)
        # 古代文字の帯
        for g in range(24):
            a = TAU * (g + .5) / 24; dvec = Vector((math.cos(a), math.sin(a), 0)); tv = Vector((-dvec.y, dvec.x, 0)); c = dvec * .68
            if g % 6 == 0:
                A.add(blob(c, .022, .022, .018, z0=zf), satin); continue
            for _ in range(rnd.randint(2, 3)):
                u0, v0, u1, v1 = [rnd.uniform(-.03, .03) for _ in range(4)]
                pts = [c + tv * u0 + dvec * v0, c + tv * u1 + dvec * v1]
                A.add(flat(tube([p + Vector((0, 0, zf)) for p in pts], .008, bres=1), zf, .6), satin)
    zf = TH - .012
    class Big:  # 浮き彫りを大きく・高く
        def add(self, ob, m):
            ob.data.transform(Matrix.Translation((0, 0, zf)) @ Matrix.Diagonal((1.12, 1.12, 1.9, 1)) @ Matrix.Translation((0, 0, -zf))); A.add(ob, m)
    emblem(Big(), relief, zf)
    # 裏面：八芒星の紋
    zb = -(TH - .012)
    for k in range(8):
        ob = ridge_point(TAU * k / 8, 0, .4 if k % 2 == 0 else .26, .06, .05, 0)
        ob.data.transform(Matrix.Translation((0, 0, zb)) @ Matrix.Diagonal((1, 1, -1, 1))); A.add(ob, relief)
    A.add(blob((0, 0), .05, .05, .03, z0=zb), relief)
    root = A.finish(); root.rotation_euler = (math.pi / 2, 0, 0)
    return root

def em_compass(A, m, z0):
    for k in range(8):
        big = k % 2 == 0
        A.add(ridge_point(TAU * k / 8 + math.pi / 2, 0, .53 if big else .34, .09 if big else .065, .085 if big else .06, z0), m)
    A.add(tube([Vector((.3 * math.cos(TAU * k / 64), .3 * math.sin(TAU * k / 64), z0 + .006)) for k in range(64)], .012, cyclic=True, bres=1), m)
    A.add(blob((0, 0), .055, .055, .1, z0=z0), m)
    for k in range(16):
        a = TAU * (k + .5) / 16
        A.add(blob((math.cos(a) * .47, math.sin(a) * .47), .014, .014, .012, z0=z0), m)

def em_sun(A, m, z0):
    for k in range(12):
        a = TAU * k / 12 + math.pi / 2
        A.add(ridge_point(a, .17, .55 if k % 2 == 0 else .46, .05, .05, z0), m)
        b = a + TAU / 24; pts = []
        for i in range(12):
            t = i / 11; rr = .2 + .3 * t
            pts.append((math.cos(b) * rr + math.cos(b + math.pi / 2) * .025 * math.sin(t * 9), math.sin(b) * rr + math.sin(b + math.pi / 2) * .025 * math.sin(t * 9)))
        A.add(ftube(pts, .02, z0, [1 - .7 * i / 11 for i in range(12)]), m)
    A.add(lathe([(.0005, z0 + .1), (.08, z0 + .095), (.15, z0 + .07), (.2, z0 + .03), (.215, z0)], 64), m)
    hz = z0 + .085
    for sx in (-1, 1):
        A.add(blob((sx * .065, .045), .03, .016, .02, z0=hz), m)
        A.add(blob((sx * .1, -.03), .025, .022, .012, z0=hz - .02), m)
        A.add(flat(tube([Vector((sx * .1, .085, hz + .01)), Vector((sx * .04, .09, hz + .015))], .008, bres=1), hz, .6), m)
    A.add(flat(tube([Vector((0, .04, hz + .02)), Vector((0, -.04, hz + .028))], .016, bres=1), hz, .7), m)
    A.add(flat(tube([Vector((.06 * math.cos(a), -.08 + .025 * math.sin(a), hz)) for a in [math.pi + .5 + i * .22 for i in range(10)]], .011, bres=1), hz, .7), m)

def em_ship(A, m, z0):
    hull = [(-.5, .02), (-.4, -.17), (.33, -.17), (.48, -.03), (.56, .06), (.4, .0), (-.38, .0), (-.55, .1)]
    A.add(plate([(q.x, q.y) for q in catmull([Vector(v) for v in hull], 3, closed=True)], .018, .018, Matrix.Translation((0, 0, z0 + .018))), m)
    for y in (-.06, -.11):
        A.add(ftube([(-.42, y), (.0, y - .01), (.4, y + .01)], .008, z0 + .04), m)
    for mx, top in ((-.22, .5), (.03, .6), (.27, .45)):
        A.add(ftube([(mx, 0), (mx, top)], .011, z0 + .03), m)
        for y0, y1, wd in ((.07, top * .44, .095), (top * .52, top * .86, .075)):
            ym = (y0 + y1) / 2
            sail = [(mx - wd, y0), (mx, y0 + .025), (mx + wd, y0), (mx + wd * 1.15, ym), (mx + wd, y1), (mx, y1 + .02), (mx - wd, y1), (mx - wd * .85, ym)]
            ob = plate([(q.x, q.y) for q in catmull([Vector(v) for v in sail], 3, closed=True)], .01, .01, Matrix.Translation((0, 0, z0 + .03)))
            A.add(ob, m)
            A.add(ftube([(mx - wd * 1.1, y1 + .01), (mx + wd * 1.1, y1 + .01)], .008, z0 + .03), m)
        A.add(plate([(mx, top), (mx + .09, top - .025), (mx, top - .05)], .006, .004, Matrix.Translation((0, 0, z0 + .02))), m)
    A.add(ftube([(.45, .04), (.62, .16)], .009, z0 + .03), m)
    for j, y in enumerate((-.24, -.31, -.38)):
        pts = [(x, y + .025 * math.sin(x * 14 + j)) for x in [-.5 + i * .05 for i in range(21)]]
        A.add(ftube(pts, .012, z0), m)

def em_lion(A, m, z0):
    A.add(flat(blob((.0, -.02), .13, .24, .1, -.35, z0), z0, 1), m)
    A.add(blob((.07, .13), .12, .12, .09, z0=z0), m)
    A.add(blob((.08, .27), .17, .16, .08, z0=z0), m)
    for k in range(14):
        a = TAU * k / 14
        A.add(blob((.08 + .15 * math.cos(a), .27 + .14 * math.sin(a)), .045, .045, .06, z0=z0), m)
    A.add(blob((.15, .28), .09, .085, .12, z0=z0), m)
    A.add(blob((.23, .25), .055, .045, .1, z0=z0), m)
    for leg in ([(-.03, -.2), (-.07, -.33), (-.03, -.44), (.07, -.46)], [(.05, -.17), (.13, -.29), (.11, -.41), (.19, -.45)],
                [(.12, .07), (.24, .05), (.32, .13), (.38, .11)], [(.12, .15), (.23, .23), (.31, .33), (.37, .3)]):
        A.add(ftube(leg, .045, z0, [1, 1, .85, .75]), m)
    tail = [(-.09, -.22), (-.25, -.3), (-.34, -.18), (-.3, -.02), (-.35, .1), (-.3, .18)]
    A.add(ftube([(q.x, q.y) for q in catmull([Vector(v) for v in tail], 4)], .018, z0), m)
    A.add(blob((-.3, .2), .04, .05, .05, z0=z0), m)
    crown = [(-.08, 0), (.08, 0), (.09, .07), (.05, .035), (.03, .09), (0, .05), (-.03, .09), (-.05, .035), (-.09, .07)]
    A.add(plate(crown, .01, .01, Matrix.Translation((.11, .4, z0 + .1))), m)

def em_horse(A, m, z0):
    A.add(blob((-.02, -.02), .25, .12, .1, .45, z0), m)
    A.add(blob((.13, .1), .11, .11, .09, z0=z0), m)
    A.add(ftube([(.12, .1), (.19, .24), (.24, .33)], .075, z0, [1, .85, .75]), m)
    A.add(blob((.3, .34), .11, .055, .08, -.6, z0), m)
    A.add(blob((.36, .27), .04, .035, .06, z0=z0), m)
    A.add(ftube([(.24, .4), (.25, .47)], .016, z0, [1, .4]), m)
    A.add(ftube([(.06, .18), (.11, .3), (.17, .41), (.22, .44)], .028, z0), m)
    for leg in ([(.17, .03), (.28, .0), (.31, .1)], [(.13, .0), (.24, -.09), (.31, -.05)],
                [(-.15, -.1), (-.18, -.25), (-.13, -.42)], [(-.06, -.1), (-.02, -.26), (-.07, -.42)]):
        A.add(ftube(leg, .036, z0, [1, .9, .8]), m)
    A.add(ftube([(q.x, q.y) for q in catmull([Vector(v) for v in [(-.24, .06), (-.34, .02), (-.4, -.1), (-.36, -.24)]], 4)], .032, z0), m)

def em_dragon(A, m, z0):
    path = [(.24, .28), (.08, .2), (-.12, .24), (-.27, .1), (-.18, -.06), (.06, -.04), (.24, -.16), (.18, -.33), (-.06, -.38), (-.26, -.3)]
    P = catmull([Vector(v) for v in path], 6); n = len(P)
    A.add(ftube([(q.x, q.y) for q in P], .075, z0, [max(.15, 1 - .9 * i / (n - 1)) for i in range(n)], .6), m)
    A.add(beads([Vector((q.x, q.y + .06 * (1 - i / n), z0 + .03)) for i, q in enumerate(P[::4])], .016), m)
    A.add(blob((.31, .3), .11, .065, .09, .3, z0), m)
    A.add(blob((.38, .25), .06, .03, .06, -.3, z0), m)
    for h in ([(.27, .35), (.2, .44), (.24, .5)], [(.32, .36), (.33, .46), (.38, .5)]):
        A.add(ftube(h, .016, z0, [1, .6, .3]), m)
    wing = [(-.05, .28), (-.02, .5), (-.1, .44), (-.14, .54), (-.2, .43), (-.27, .48), (-.28, .32)]
    A.add(plate([(q.x, q.y) for q in catmull([Vector(v) for v in wing], 3, closed=True)], .012, .012, Matrix.Translation((0, 0, z0 + .02))), m)
    for leg in ([(.02, .2), (.05, .08), (.12, .06)], [(.1, -.06), (.16, -.2), (.25, -.22)], [(-.2, -.02), (-.3, -.14), (-.24, -.2)]):
        A.add(ftube(leg, .026, z0), m)

# ---------- 指輪 ----------
def ring_item():
    A = Acc('ring')
    sec = [(.8, -.14), (.86, -.17), (.93, -.15), (.96, -.08), (.965, .0), (.96, .08), (.93, .15), (.86, .17), (.8, .14), (.79, 0)]
    def wid(th, j, r, z):
        k = 1 + .55 * max(0.0, math.sin(th)) ** 3
        return r + .04 * max(0.0, math.sin(th)) ** 4, z * k
    band = lathe([(q.x, q.y) for q in catmull([Vector(v) for v in sec], 3, closed=True)], 160, mod=wid, closed=True)
    band.data.transform(Matrix.Rotation(math.pi / 2, 4, 'X')); A.add(band, 'gold_engr')
    for sx in (-1, 1):
        for a in (.62, .48):
            p = Vector((sx * math.cos(a) * .99, 0, math.sin(a) * .99))
            jewel(A, p, p.normalized(), .03, .03, 'gem_white', prongs=4)
    A.add(lathe([(.0005, .9), (.14, .9), (.2, .96), (.27, 1.04), (.3, 1.1), (.29, 1.14), (.25, 1.15), (.0005, 1.15)], 96), 'gold')
    A.add(beads([Vector((.29 * math.cos(TAU * k / 28), .24 * math.sin(TAU * k / 28), 1.1)) for k in range(28)], .014), 'gold')
    g = gem_mesh(.32, .26, 16); g.data.transform(Matrix.Translation((0, 0, 1.2))); A.add(g, 'ruby_big')
    for k in range(4):
        a = TAU * k / 4 + math.pi / 4; c, s = math.cos(a), math.sin(a)
        A.add(tube([Vector((c * .26, s * .21, 1.0)), Vector((c * .33, s * .27, 1.15)), Vector((c * .3, s * .24, 1.27)), Vector((c * .24, s * .19, 1.3))], .022, bres=2), 'gold')
    root = A.finish(); root.rotation_euler = (.75, 0, .5)
    return root

# ---------- 首飾り ----------
def pear_gem(w, h, n=24):
    s = min(w, h); ch = .3 * s; pv = .8 * s
    def ring(sc, z, off):
        out = []
        for k in range(n):
            t = TAU * (k + off) / n
            x = w * math.sin(t) * ((1 - math.cos(t)) / 2) ** .55; y = -h * math.cos(t) * .9 + h * .1
            out.append((x * sc, y * sc, z))
        return out
    R = [ring(.6, ch, 0), ring(.85, ch * .5, .5), ring(1, 0, 0), ring(.5, -pv * .55, .5)]
    V = []; idx = []
    for rg in R:
        idx.append(list(range(len(V), len(V) + n))); V += rg
    cul = len(V); V.append((0, h * .05, -pv)); F = [tuple(idx[0])]
    def zig(A_, B_):
        for k in range(n):
            F.append((A_[k], A_[(k + 1) % n], B_[k])); F.append((B_[k], A_[(k + 1) % n], B_[(k + 1) % n]))
    zig(idx[0], idx[1]); zig(idx[2], idx[1]); zig(idx[2], idx[3])
    for k in range(n):
        F.append((idx[3][k], idx[3][(k + 1) % n], cul))
    return clean(mk(V, F, smooth=False), recalc=True)

def necklace():
    A = Acc('necklace')
    loopP = []
    for i in range(400):
        a = -math.pi / 2 + TAU * i / 400
        loopP.append(Vector((.95 * math.cos(a), 0, .55 + .72 * math.sin(a))))
    links = resample(loopP + [loopP[0]], .1)
    for i, p in enumerate(links[:-1]):
        if abs(p.x) < .1 and p.z < 0:
            continue
        q = links[i + 1]; tg = (q - p).normalized(); c = (p + q) / 2
        up = Vector((0, 1, 0)) if i % 2 == 0 else tg.cross(Vector((0, 1, 0))).normalized()
        side = tg.cross(up).normalized()
        pts = [c + tg * .062 * math.cos(TAU * k / 20) + up * .036 * math.sin(TAU * k / 20) for k in range(20)]
        A.add(tube(pts, .013, cyclic=True, bres=1), 'gold')
    # ペンダント
    top = Vector((0, 0, -.2))
    A.add(tube([top + Vector((.05 * math.cos(TAU * k / 20), 0, .05 * math.sin(TAU * k / 20))) for k in range(20)], .016, cyclic=True, bres=1), 'gold')
    jewel(A, Vector((0, -.02, -.33)), Vector((0, -1, 0)), .04, .055, 'sapphire', prongs=0)
    A.add(plate([(q.x, q.y) for q in catmull([Vector(v) for v in [(0, .07), (.06, 0), (0, -.07), (-.06, 0)]], 3, closed=True)], .012, .008, stand(Vector((0, 0, -.33)), -math.pi / 2)), 'gold_satin')
    PC = Vector((0, 0, -.72)); FR = -math.pi / 2
    frame_o = []
    for k in range(48):
        t = TAU * k / 48; x = .3 * math.sin(t) * ((1 - math.cos(t)) / 2) ** .55; y = .38 * math.cos(t) * .9 + .38 * .1 * -1
        frame_o.append((x, y))
    A.add(plate([(x * 1.18, y * 1.13) for x, y in frame_o], .03, .015, stand(PC + Vector((0, .02, 0)), FR)), 'gold_engr')
    A.add(tube([PC + Vector((x * 1.08, -.045, y * 1.05)) for x, y in frame_o], .014, cyclic=True, bres=1), 'gold')
    A.add(beads([PC + Vector((x * 1.2, -.035, y * 1.15)) for x, y in frame_o[::4]], .014), 'gold')
    g = pear_gem(.27, .34); g.data.transform(frame(PC + Vector((0, -.06, 0)), Vector((0, -1, 0))) @ Matrix.Rotation(math.pi, 4, 'Z')); A.add(g, 'sapphire_big')
    jewel(A, PC + Vector((0, -.04, -.47)), Vector((0, -1, 0)), .03, .03, 'gem_white', prongs=0)
    A.add(tube([Vector((0, 0, -.24)), Vector((0, 0, -.3))], .02, bres=1), 'gold')
    return A.finish()

# ---------- 短剣 ----------
def dagger():
    A = Acc('dagger')
    def sec(z, w, t):
        return [Vector((w, 0, z)), Vector((w * .35, t, z)), Vector((0, t * 1.15, z)), Vector((-w * .35, t, z)), Vector((-w, 0, z)), Vector((-w * .35, -t, z)), Vector((0, -t * 1.15, z)), Vector((w * .35, -t, z))]
    A.add(poly_solid([sec(1.72, .2, .04), sec(1.3, .195, .042), sec(.8, .17, .04), sec(.4, .12, .033)], Vector((0, 0, 0))), 'blade')
    for sy in (1, -1):
        A.add(tube([Vector((0, sy * .05, z)) for z in (1.66, .5)], .012, bres=1), 'blade_dark')
    guard = [(-.55, -.03), (-.5, -.07), (-.18, -.05), (-.08, -.11), (0, -.14), (.08, -.11), (.18, -.05), (.5, -.07), (.55, -.03), (.58, .06), (.52, .1),
             (.5, .05), (.18, .06), (.08, .12), (0, .14), (-.08, .12), (-.18, .06), (-.5, .05), (-.52, .1), (-.58, .06)]
    A.add(plate([(q.x, q.y) for q in catmull([Vector(v) for v in guard], 3, closed=True)], .06, .025, stand(Vector((0, 0, 1.8)), -math.pi / 2)), 'gold_engr')
    for sy in (1, -1):
        jewel(A, Vector((0, sy * .085, 1.8)), Vector((0, sy, 0)), .055, .055, 'amethyst', prongs=6)
        for sx in (-1, 1):
            jewel(A, Vector((sx * .5, sy * .085, 1.82)), Vector((0, sy, 0)), .025, .025, 'gem_white', prongs=0)
            A.add(beads([Vector((sx * .3, sy * .08, 1.8))], .02), 'gold')
    A.add(lathe([(.0005, 1.86), (.09, 1.86), (.075, 1.9), (.068, 2.0), (.07, 2.2), (.075, 2.36), (.09, 2.4), (.0005, 2.4)], 64), 'enamel')
    A.add(tube([Vector((.074 * math.cos(a), .074 * math.sin(a), 1.92 + .42 * a / (TAU * 6))) for a in [TAU * 6 * i / 300 for i in range(301)]], .008, bres=1), 'silver')
    for z in (1.88, 2.38):
        A.add(lathe(loop(.085, z, .02, 10), 64, closed=True), 'gold')
    A.add(lathe([(.0005, 2.4), (.08, 2.41), (.11, 2.45), (.12, 2.5), (.1, 2.56), (.06, 2.6), (.0005, 2.61)], 64), 'gold_satin')
    for sy in (1, -1):
        jewel(A, Vector((0, sy * .12, 2.5)), Vector((0, sy, 0)), .045, .045, 'sapphire', prongs=0)
    root = A.finish(); root.rotation_euler = (0, -.75, 0)
    return root

# ---------- 鍵 ----------
def key_item(name, metal, bow):
    """太く重厚なアンティークの鍵：段付きの軸（中ほどは溝彫り＋ねじり紐）、大きな歯（段の切り欠き・透かし穴・縁取り・鋲）、
    飾りの多い持ち手（宝石・唐草）。図鑑では少し斜めから見せる"""
    A = Acc(name); satin = metal if metal == 'gold' else 'silver'
    shaft = [(.0005, -.05), (.05, -.05), (.085, -.02), (.09, .02), (.075, .06), (.065, .09), (.062, .5), (.08, .52), (.097, .56), (.08, .6), (.064, .62),
             (.064, 1.12), (.082, 1.15), (.102, 1.2), (.082, 1.25), (.07, 1.27), (.092, 1.32), (.112, 1.38), (.092, 1.44), (.072, 1.48), (.078, 1.53), (.104, 1.57), (.085, 1.61), (.05, 1.64)]
    def flute(th, j, r, z):
        k = max(0.0, min(1.0, (z - .66) / .04, (1.08 - z) / .04))
        return r * (1 + .09 * k * math.cos(8 * th)), z
    A.add(lathe(shaft, 64, flute), satin)
    # ねじり紐（2本のらせん）を溝彫りの上下に
    for z0 in (.64, 1.1):
        for ph in (0, math.pi):
            pts = []
            for i in range(90):
                an = TAU * i / 90; tw = an * 9 + ph
                pts.append(Vector(((.07 + .011 * math.cos(tw)) * math.cos(an), (.07 + .011 * math.cos(tw)) * math.sin(an), z0 + .011 * math.sin(tw))))
            A.add(tube(pts, .011, cyclic=True, bres=1), metal)
    A.add(beads([Vector((.1 * math.cos(TAU * k / 12), .1 * math.sin(TAU * k / 12), 1.38)) for k in range(12)], .016), metal)
    A.add(beads([Vector((.088 * math.cos(TAU * k / 10), .088 * math.sin(TAU * k / 10), .56)) for k in range(10)], .014), metal)
    # 先端の歯：上下2枚に分かれた細身の歯。段の切り欠き・丸い透かし穴・縁取り・鋲（前の形）
    XY = stand(Vector((0, 0, 0)), -math.pi / 2); T = .016; F = T + .009
    for z0, z1 in ((.08, .2), (.3, .42)):
        h = z1 - z0
        tooth = [(.03, z0), (.27, z0), (.29, z0 + .02), (.32, z0 + .02), (.32, z0 + .32 * h), (.275, z0 + .32 * h), (.275, z0 + .52 * h),
                 (.32, z0 + .52 * h), (.32, z1 - .02), (.29, z1 - .02), (.27, z1), (.21, z1), (.21, z1 - .2 * h), (.165, z1 - .2 * h),
                 (.165, z1), (.03, z1)]
        hc = (.11, z0 + .45 * h)
        hole = [(hc[0] + .02 * math.cos(TAU * k / 20), hc[1] + .02 * math.sin(TAU * k / 20)) for k in range(20)]
        A.add(plate_h([tooth, hole], T, .006, XY), satin)
        for sy in (-1, 1):
            rim = [(.055, z0 + .014), (.245, z0 + .014), (.245, z1 - .014), (.055, z1 - .014)]
            A.add(tube([Vector((x, sy * F, z)) for x, z in rim], .004, cyclic=True, bres=1), metal)
            A.add(tube([Vector((hc[0] + .031 * math.cos(TAU * k / 24), sy * F, hc[1] + .031 * math.sin(TAU * k / 24))) for k in range(24)],
                       .004, cyclic=True, bres=1), metal)
            A.add(beads([Vector((x, sy * (F + .002), z)) for x, z in ((.22, z0 + .032), (.22, z1 - .032))], .009), metal)
    A.add(beads([Vector((0, 0, -.06))], .06, 16, 12), metal)
    bow(A, satin, Vector((0, 0, 1.98)))
    return hero(A.finish(), .08, -.5)

def F2(c, x, z, y=0.0):
    return c + Vector((x, y, z))

def xz_spiral(c, cx, cz, r0, a0, turns, d, r, m, A):
    """持ち手の面（XZ）に置く唐草の渦巻き"""
    sp = c_spiral(cx, cz, r0, a0, turns, 26, d)
    A.add(tube([c + Vector((x, 0, z)) for x, z in sp], r, radii=[1 - .55 * k / 25 for k in range(26)], bres=2), m)

def bow_quatrefoil(gem, spikes=False):
    def f(A, m, c):
        for k in range(4):
            a = math.pi / 2 * k; o = Vector((math.cos(a) * .22, 0, math.sin(a) * .22))
            A.add(tube([c + o + Vector((.17 * math.cos(TAU * i / 48), 0, .17 * math.sin(TAU * i / 48))) for i in range(48)], .046, cyclic=True, bres=3), m)
            A.add(tube([c + o + Vector((.17 * math.cos(TAU * i / 48), -.04, .17 * math.sin(TAU * i / 48))) for i in range(48)], .01, cyclic=True, bres=1), m)
            A.add(tube([c + o + Vector((.17 * math.cos(TAU * i / 48), .04, .17 * math.sin(TAU * i / 48))) for i in range(48)], .01, cyclic=True, bres=1), m)
            A.add(beads([c + o * 1.98], .036, 14, 10), m)
            A.add(beads([c + o * 2.18], .02), m)
            # 葉の間の唐草
            b = math.pi / 4 + math.pi / 2 * k
            xz_spiral(A=A, c=c, cx=math.cos(b) * .2, cz=math.sin(b) * .2, r0=.06, a0=b + math.pi, turns=1.1, d=1, r=.014, m=m)
        A.add(tube([c + Vector((.13 * math.cos(TAU * i / 40), 0, .13 * math.sin(TAU * i / 40))) for i in range(40)], .03, cyclic=True, bres=2), m)
        A.add(beads([c + Vector((.13 * math.cos(TAU * i / 16), -.03, .13 * math.sin(TAU * i / 16))) for i in range(16)], .012), m)
        jewel(A, c + Vector((0, -.03, 0)), Vector((0, -1, 0)), .095, .115, gem, prongs=6)
        jewel(A, c + Vector((0, .03, 0)), Vector((0, 1, 0)), .095, .115, gem, prongs=0)
        if spikes:
            for k in range(4):
                a = math.pi / 4 + math.pi / 2 * k; dv = Vector((math.cos(a), 0, math.sin(a)))
                A.add(blade(c + dv * .3, dv, .17, .04, .02), m)
    return f

def bow_helm(A, m, c):
    """舵輪：太い外輪と内輪、8本のスポーク（7本は外へ握りが伸びる）、中心に紅玉"""
    R = .3
    A.add(tube([c + Vector((R * math.cos(TAU * i / 64), 0, R * math.sin(TAU * i / 64))) for i in range(64)], .055, cyclic=True, bres=3), m)
    for sy in (-1, 1):
        A.add(tube([c + Vector((R * math.cos(TAU * i / 64), sy * .05, R * math.sin(TAU * i / 64))) for i in range(64)], .012, cyclic=True, bres=1), m)
    A.add(tube([c + Vector((.2 * math.cos(TAU * i / 48), 0, .2 * math.sin(TAU * i / 48))) for i in range(48)], .022, cyclic=True, bres=2), m)
    A.add(beads([c + Vector((R * math.cos(TAU * (i + .5) / 16), -.055, R * math.sin(TAU * (i + .5) / 16))) for i in range(16)], .016), m)
    for k in range(8):
        a = TAU * k / 8; dv = Vector((math.cos(a), 0, math.sin(a)))
        A.add(tube([c + dv * .08, c + dv * .3], .026, bres=2), m)
        if k == 6:
            continue
        # 握り：くびれのある挽き物
        for t, rr in ((.37, .03), (.42, .045), (.48, .035), (.53, .05)):
            A.add(beads([c + dv * t], rr, 14, 10), m)
    A.add(beads([c], .11, 20, 14), m)
    jewel(A, c + Vector((0, -.09, 0)), Vector((0, -1, 0)), .065, .065, 'ruby', prongs=6)
    jewel(A, c + Vector((0, .09, 0)), Vector((0, 1, 0)), .065, .065, 'ruby', prongs=0)

def bow_rhombus(A, m, c):
    """菱形：太い外枠と細い内枠、角に玉、内側に唐草、頂に尖り飾り、中心に蒼玉"""
    sq = lambda s: [c + Vector((s * math.cos(TAU * i / 4 + math.pi / 2), 0, s * math.sin(TAU * i / 4 + math.pi / 2))) for i in range(4)]
    A.add(tube(sq(.36), .048, cyclic=True, bres=2), m)
    for sy in (-1, 1):
        A.add(tube([p + Vector((0, sy * .045, 0)) for p in sq(.36)], .011, cyclic=True, bres=1), m)
    A.add(tube(sq(.25), .022, cyclic=True, bres=1), m)
    for i, p in enumerate(sq(.36)):
        A.add(beads([p + (p - c).normalized() * .03], .05, 16, 12), m)
        A.add(tube([c + (p - c) * .25, p], .018, bres=1), m)
        a = TAU * i / 4 + math.pi / 2 + math.pi / 4
        for d in (1, -1):
            xz_spiral(A=A, c=c, cx=math.cos(a) * .17 + d * math.cos(a + math.pi / 2) * .04, cz=math.sin(a) * .17 + d * math.sin(a + math.pi / 2) * .04, r0=.045, a0=a, turns=1, d=d, r=.011, m=m)
    A.add(blade(c + Vector((0, 0, .42)), Z, .16, .045, .022), m)
    A.add(tube(sq(.12), .014, cyclic=True, bres=1), m)
    jewel(A, c + Vector((0, -.03, 0)), Vector((0, -1, 0)), .09, .09, 'sapphire', prongs=4)
    jewel(A, c + Vector((0, .03, 0)), Vector((0, 1, 0)), .09, .09, 'sapphire', prongs=0)

# ---------- 錠前 ----------
def padlock():
    A = Acc('padlock'); FR = -math.pi / 2
    shape = [(-.6, .95), (.6, .95), (.68, .82), (.66, .3), (.6, .05), (.4, -.12), (0, -.18), (-.4, -.12), (-.6, .05), (-.66, .3), (-.68, .82)]
    OL = [(q.x, q.y) for q in catmull([Vector(v) for v in shape], 6, closed=True)]
    A.add(plate(OL, .22, .07, stand(Vector((0, 0, 0)), FR)), 'gold_engr')
    yf = -.29
    A.add(tube([Vector((x * .9, yf - .005, z * .9 + .03)) for x, z in OL], .018, cyclic=True, bres=1), 'gold')
    for sy in (1, -1):
        A.add(beads([Vector((x * .95, yf * sy, z * .95 + .02)) for x, z in OL[::6]], .018), 'gold')
    kh = [(.12 * math.cos(math.radians(a)), .42 + .12 * math.sin(math.radians(a))) for a in range(-60, 241, 10)] + [(-.1, .04), (.1, .04)]
    A.add(plate(kh, .01, .004, stand(Vector((0, yf - .006, 0)), FR)), 'iron')
    A.add(tube([Vector((x * 1.22, yf - .012, (z - .3) * 1.12 + .3)) for x, z in kh], .016, cyclic=True, bres=1), 'gold')
    dmd = [(0, .14), (.1, 0), (0, -.14), (-.1, 0)]
    A.add(plate(dmd, .015, .01, stand(Vector((0, yf - .01, .78)), FR)), 'gold_satin')
    jewel(A, Vector((0, yf - .03, .78)), Vector((0, -1, 0)), .075, .1, 'ruby_big', prongs=4, cut=6, rot=math.pi / 2)
    for sx in (-1, 1):
        sp = c_spiral(sx * .36, .55, .1, 0 if sx > 0 else math.pi, 1.3, 24, sx)
        A.add(tube([Vector((x, yf - .006, z)) for x, z in sp], .012, bres=1), 'gold')
        sp = c_spiral(sx * .3, .12, .08, math.pi / 2, 1.2, 22, -sx)
        A.add(tube([Vector((x, yf - .006, z)) for x, z in sp], .011, bres=1), 'gold')
    U = [Vector((-.4, 0, .95)), Vector((-.4, 0, 1.4))] + [Vector((-.4 * math.cos(math.pi * i / 24), 0, 1.4 + .4 * math.sin(math.pi * i / 24))) for i in range(1, 24)] + [Vector((.4, 0, 1.4)), Vector((.4, 0, .95))]
    A.add(tube(U, .085, bres=4), 'gold')
    return A.finish()

def coins():
    return [coin('coin_ship', 'bronze', em_ship, 1), coin('coin_lion', 'gold', em_lion, 2), coin('coin_horse', 'silver', em_horse, 3),
            coin('coin_compass', 'gold', em_compass, 4), coin('coin_sun', 'bronze', em_sun, 5), coin('coin_dragon', 'bronze', em_dragon, 6)]

def wave3():
    return [key_item('key_gold', 'gold', bow_quatrefoil('sapphire', True)), key_item('key_silver', 'silver', bow_quatrefoil('ruby', True)),
            key_item('key_helm', 'gold', bow_helm), key_item('key_rhombus', 'silver', bow_rhombus)]

# 第4弾（海賊帽子・青花の壺・宝の地図・銀の延べ棒・巻貝・ポーション）は wave4.py に分けて書く
import os
HERE = os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('-P') + 1]))
exec(open(os.path.join(HERE, 'wave4.py'), encoding='utf-8').read())
# 第5弾（冬の宝物：雪の結晶・贈り物・金の鐘・雪のケープ）は wave5.py
exec(open(os.path.join(HERE, 'wave5.py'), encoding='utf-8').read())
# 第6弾（記念コイン：金貨3種・銀貨3種）は wave6.py
exec(open(os.path.join(HERE, 'wave6.py'), encoding='utf-8').read())
# 第7弾（騎士の装備と宝飾品）は wave7.py
exec(open(os.path.join(HERE, 'wave7.py'), encoding='utf-8').read())
exec(open(os.path.join(HERE, 'swords.py'), encoding='utf-8').read())
# 第9弾（金の台座の縁起物：招き猫・だるま）は wave9.py
exec(open(os.path.join(HERE, 'wave9.py'), encoding='utf-8').read())
# 第10弾（ハズレ枠のガラクタ：おもちゃ）は wave10.py。junk.gltf.json に分ける（ONLY で名前を挙げたときだけ作る）
exec(open(os.path.join(HERE, 'wave10.py'), encoding='utf-8').read())
# ONLY=名前,名前 … で一部だけ作る（確認用）
BUILD = {'crown': crown, 'chalice': chalice, 'lamp': lamp, 'book': book, 'crystal': crystal, 'telescope': telescope,
         'hourglass': hourglass, 'diamond': diamond, 'wave3': wave3, **WAVE4, **WAVE5, **WAVE6, **WAVE7, **WAVE8, **WAVE9, **WAVE10}
only = [k for k in os.environ.get('ONLY', '').split(',') if k]
skip = [k for k in os.environ.get('SKIP', '').split(',') if k]   # SKIP=名前,… は作らない（モデルファイルを分けるため）
roots = []
for k, f in BUILD.items():
    if (only and k not in only) or k in skip:
        continue
    if not only and (k.startswith('sword_') or k.startswith('junk_')):     # 剣は swords.gltf.json に分ける（ONLY で名前を挙げたときだけ作る）
        continue
    r = f(); roots += r if isinstance(r, list) else [r]
keep = set()
for r in roots:
    keep.add(r.name); keep.update(c.name for c in r.children)
for o in list(bpy.data.objects):
    if o.name not in keep:
        bpy.data.objects.remove(o)
# テクスチャを使う素材だけ UV を残す
for r in roots:
    for c in r.children:
        if not (c.data.materials and c.data.materials[0].name in UVKEEP):
            while c.data.uv_layers:
                c.data.uv_layers.remove(c.data.uv_layers[0])
for r in roots:
    tris = sum(len(c.data.loop_triangles) if c.data.calc_loop_triangles() is None else 0 for c in r.children)
    print('MODEL', r.name, 'children', len(r.children), 'tris', tris)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_apply=True, export_yup=True, export_texcoords=True)
print('EXPORTED', OUT)
if os.environ.get('FBX'):                  # 単体アセット：Unity などへ読み込む FBX も書き出す（テクスチャ込み）
    bpy.ops.export_scene.fbx(filepath=os.environ['FBX'], path_mode='COPY', embed_textures=True, axis_forward='-Z', axis_up='Y',
                             apply_scale_options='FBX_SCALE_ALL', object_types={'EMPTY', 'MESH'}, use_mesh_modifiers=True)
    print('EXPORTED', os.environ['FBX'])
