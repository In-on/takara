# 第9弾：金の台座に乗った縁起物（招き猫・だるま）。台座は星晶のクリスタルの金の台座と同じ
from mathutils.bvhtree import BVHTree

# 素材（ゲームでは index.html の MAT に差し替わる。単体のアセットとして書き出したときもそれらしく見える PBR 値）
for _k, _c, _m, _r in (('gold_lucky', (1, .76, .33), 1, .2), ('gold_letter', (1, .78, .36), 1, .3), ('lacquer_red', (.72, .02, .04), 0, .12),
                       ('ink', (.01, .01, .01), 0, .2), ('whisker', (.45, .07, .04), 0, .45), ('daruma_face', (1, 1, 1), 0, .3)):
    M[_k] = get_mat(_k, _c, _m, _r)
def _finish_mats():
    import os as _os
    for _k in ('lacquer_red', 'ink', 'daruma_face', 'ruby'):
        b = next((n for n in M[_k].node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        for nm in ('Coat Weight', 'Clearcoat'):
            if b and nm in b.inputs:
                b.inputs[nm].default_value = 1.0; break
    b = next((n for n in M['ruby'].node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    for nm in ('Transmission Weight', 'Transmission'):
        if b and nm in b.inputs:
            b.inputs[nm].default_value = .6; break
    # だるまの顔の絵（blender/tex/daruma_face.png）を素材に貼る
    nt = M['daruma_face'].node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    img = bpy.data.images.load(_os.path.join(HERE, 'tex', 'daruma_face.png'), check_existing=True)
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img; nt.links.new(tx.outputs['Color'], b.inputs['Base Color'])
_finish_mats()
NOBASE = os.environ.get('NOBASE') == '1'      # 単体アセット用：台座なしで、底を原点に置く
UVKEEP |= {'daruma_face'}
FONT_JP = 'C:/Windows/Fonts/yumindb.ttf'
BZ = .28          # 台座のくぼみの上面（ここに置く）


def crystal_base(A, engr_top=False):
    """星晶のクリスタルの金の台座（クリスタルと同じ形）。NOBASE=1 のときは作らない。
    engr_top：真ん中のつるつるの面も、まわりと同じ彫りのあるざらざらの金にする（だるま）"""
    if NOBASE:
        return
    if engr_top:   # 外側の段はつるつる。彫りの輪の内側（だるまのまわり）だけ彫りのあるざらざら
        A.add(lathe([(.0005, 0), (.88, 0), (.92, .025), (.92, .1), (.88, .13), (.8, .14), (.8, .2), (.72, .24), (.62, .27), (.0005, .27)], 128), 'gold')
        A.add(lathe([(.62, .27), (.0005, .28)], 128), 'gold_engr')      # 外側の段はつるつるのまま。輪の内側（だるまのまわり）だけざらざら
    else:
        A.add(lathe([(.0005, 0), (.88, 0), (.92, .025), (.92, .1), (.88, .13), (.8, .14), (.8, .2), (.72, .24), (.62, .27), (.0005, .28)], 128), 'gold')
    A.add(lathe(loop(.81, .17, .018, 10), 128, closed=True), 'gold')
    A.add(beads([Vector((math.cos(TAU * k / 44) * .925, math.sin(TAU * k / 44) * .925, .062)) for k in range(44)], .014), 'gold')
    for k in range(12):
        a = TAU * k / 12
        A.add(plate(rrect(.075, .05, .012), .02, .008, stand(Vector((math.cos(a) * .93, math.sin(a) * .93, .065)), a)), 'gold_satin')
    A.add(lathe([(.62, .26), (.66, .3), (.64, .36), (.56, .4), (.46, .41)], 112), 'gold_engr')
    A.add(beads([Vector((math.cos(TAU * k / 32) * .655, math.sin(TAU * k / 32) * .655, .315)) for k in range(32)], .012), 'gold')


def mball(elems, res=.022):
    """メタボールで、ふっくらとなめらかにつながった体を作る。
    elems：('BALL', 中心, 半径) / ('ELL', 中心, (半径x, y, z)) / ('CAP', 始点, 終点, 半径)。半径は単独のときの見た目の大きさ"""
    mb = bpy.data.metaballs.new('mb'); mb.resolution = res; mb.render_resolution = res; mb.threshold = .6
    K = 1 / .575
    for e in elems:
        if e[0] == 'BALL':
            el = mb.elements.new(type='BALL'); el.co = e[1]; el.radius = e[2] * K
        elif e[0] == 'ELL':
            el = mb.elements.new(type='ELLIPSOID'); el.co = e[1]; s = e[2]; r = max(s)
            el.radius = r * K; el.size_x, el.size_y, el.size_z = s[0] / r, s[1] / r, s[2] / r
        else:
            p0, p1, r = Vector(e[1]), Vector(e[2]), e[3]; d = p1 - p0
            el = mb.elements.new(type='CAPSULE'); el.co = (p0 + p1) / 2; el.radius = r * K
            el.size_x = d.length / 2; el.rotation = Vector((1, 0, 0)).rotation_difference(d.normalized())
        el.stiffness = 2
    ob = link(bpy.data.objects.new('mb', mb))
    o2 = to_mesh(ob, smooth=True)
    bpy.data.metaballs.remove(mb)
    return o2


class Surf:
    """体の表面に飾りを沿わせるための当たり判定"""
    def __init__(s, ob):
        bm = bmesh.new(); bm.from_mesh(ob.data); bm.transform(ob.matrix_world)
        s.t = BVHTree.FromBMesh(bm); bm.free()

    def front(s, x, z, off=0.0, d=Vector((0, 1, 0)), y0=-3.0):
        """正面（-Y）から +Y へ当てた表面の点（off だけ外へ）と法線"""
        o = Vector((x, y0, z)) if d.y else Vector((x, 0, z))
        hit = s.t.ray_cast(o, d)
        if hit[0] is None:
            return None, None
        return hit[0] + hit[1] * off, hit[1]

    def ray(s, o, d, off=0.0):
        hit = s.t.ray_cast(Vector(o), Vector(d).normalized())
        if hit[0] is None:
            return None, None
        return hit[0] + hit[1] * off, hit[1]

    def ring(s, cz, cy, off, n=96, tilt=0.0):
        """水平（少し前下がり）の輪：中心から外へ当てた表面の点"""
        P = []
        for k in range(n):
            a = TAU * k / n; d = Vector((math.cos(a), math.sin(a), -tilt * math.sin(a)))
            # 外から中心へ向けて当てる
            o = Vector((0, cy, cz)) + d * 3
            p, nn = s.ray(o, -d, off)
            if p is not None:
                P.append(p)
        return P


def curve_on(S, pts2, off, r, radii=None):
    """正面から見た (x, z) の線を、体の表面に沿った管にする"""
    P = []
    for x, z in pts2:
        p, n = S.front(x, z, off)
        if p is not None:
            P.append(p)
    return tube(P, r, radii=radii, bres=2) if len(P) > 1 else None


def jp_text(ch, size, depth, font=None, bold=.028):
    """日本語の文字を立体にする（XZ 平面に立てて、手前 -Y 向き。中心は原点）"""
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = ch
    try:
        cu.font = bpy.data.fonts.load(font or FONT_JP, check_existing=True)
    except Exception:
        pass
    cu.size = size; cu.extrude = depth; cu.bevel_depth = depth * .25; cu.bevel_resolution = 1; cu.offset = size * bold
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    ob = link(bpy.data.objects.new('t', cu))
    ob = to_mesh(ob, smooth=False)
    ob.data.transform(Matrix.Rotation(math.pi / 2, 4, 'X'))       # XY → XZ（手前が -Y）
    return ob


def mini_crown(A, c, s, front=Vector((0, -1, 0)), tilt=0.0):
    """縁起物の頭に乗せる小さな王冠：金の帯・5 本の山（先に金の玉）・正面の大きな紅玉・帯の小さな紅玉"""
    T = Matrix.Translation(c) @ Matrix.Rotation(tilt, 4, 'X') @ Matrix.Scale(s, 4)
    def put(ob, mat):
        ob.data.transform(T); A.add(ob, mat)
    put(lathe([(.42, 0), (.44, .03), (.44, .2), (.42, .23), (.39, .23), (.39, 0)], 96, closed=True), 'gold')
    put(lathe([(.0005, .02), (.39, .02), (.39, .05), (.0005, .05)], 64, closed=True), 'gold_in')
    put(lathe(loop(.445, .03, .022, 8), 96, closed=True), 'gold')
    put(lathe(loop(.445, .2, .022, 8), 96, closed=True), 'gold')
    NP = 5
    for k in range(NP):
        a = -math.pi / 2 + TAU * k / NP; d = Vector((math.cos(a), math.sin(a), 0))
        big = k == 0
        h = .34 if big else .28
        tri = [(-.2, 0), (-.13, .06), (-.05, h * .62), (0, h), (.05, h * .62), (.13, .06), (.2, 0)]
        ob = plate([Vector((x, y, 0)) for x, y in tri], .035, .012, stand(d * .405 + Vector((0, 0, .2)), a))
        put(ob, 'gold')
        put(beads([d * .43 + Vector((0, 0, .2 + h + .04))], .055 if big else .048, 16, 12), 'gold')
    # 山と山の間の小さな玉
    for k in range(NP):
        a = -math.pi / 2 + TAU * (k + .5) / NP; d = Vector((math.cos(a), math.sin(a), 0))
        put(beads([d * .43 + Vector((0, 0, .27))], .03, 12, 8), 'gold')
    # 正面の大きな紅玉（金の台つき）と、ほかの帯の小さな紅玉
    for k in range(NP):
        a = -math.pi / 2 + TAU * k / NP; d = Vector((math.cos(a), math.sin(a), 0))
        big = k == 0; r = .075 if big else .045
        Mg = frame(d * .45 + Vector((0, 0, .115)), d)
        rim = lathe(loop(r + .012, 0, .013, 8), 48, closed=True); rim.data.transform(Mg); put(rim, 'gold')
        g = lathe([(.0005, -.01), (r, -.01), (r * 1.02, .015), (r * .7, .045), (.0005, .055)], 32); g.data.transform(Mg); put(g, 'ruby')


def maneki_neko():
    """金の招き猫（参考画像の4方向）：右手（向かって左）を上げ、左手で「招福」の小判を持つ。
    閉じた笑い目・赤い鼻・赤い首輪に金の鈴、頭に小さな王冠。星晶のクリスタルの金の台座に座る"""
    A = Acc('maneki_neko')
    crystal_base(A)
    z0 = BZ - .02
    TOR = [  # 胴（下ぶくれで、上は首へすぼまる）・おなか
        ('ELL', (0, .05, z0 + .5), (.57, .49, .53)),
        ('ELL', (0, -.14, z0 + .43), (.44, .36, .38)),
        ('ELL', (0, 0, z0 + .86), (.38, .34, .2)),
    ]
    E = TOR + [  # 腰・前足・上げた手・持つ手・しっぽ
        ('BALL', (-.4, .1, z0 + .3), .33), ('BALL', (.4, .1, z0 + .3), .33),
    ] + [  # 上げた腕：肩から手首まで同じ太さのまっすぐな腕（曲線に沿って小さな玉を密に並べる）
        ('BALL', tuple((1 - t) ** 2 * P0 + 2 * (1 - t) * t * P1 + t * t * P2 for P0, P1, P2 in
                       zip((-.49, -.1, z0 + .94), (-.585, -.195, z0 + 1.15), (-.68, -.29, z0 + 1.36))), .138)
        for t in [i / 28 for i in range(29)]
    ] + [
        ('ELL', (-.718, -.328, z0 + 1.444), (.25, .18, .19)),   # 手：腕の先の中心に、少し横長の丸
        ('CAP', (.48, -.12, z0 + .86), (.38, -.5, z0 + .84), .13),
        ('ELL', (.34, -.62, z0 + .84), (.15, .12, .12)),
        ('CAP', (-.06, .5, z0 + .1), (-.2, .56, z0 + .2), .1), ('BALL', (-.22, .52, z0 + .32), .12),
    ]
    HD = [  # 頭（丸く大きい）とほお。胴とは別の形にして、首のところではっきり分ける
        ('ELL', (0, -.04, z0 + 1.5), (.68, .54, .52)),
        ('BALL', (-.33, -.22, z0 + 1.34), .27), ('BALL', (.33, -.22, z0 + 1.34), .27),
        ('ELL', (0, .12, z0 + 1.12), (.5, .4, .26)),   # 後ろ頭から首輪まで、なめらかな曲線でつなぐ
        ('ELL', (-.09, -.465, z0 + 1.395), (.135, .1, .1)), ('ELL', (.09, -.465, z0 + 1.395), (.135, .1, .1)),  # 鼻の下の丸い口元のふくらみ（左右2つ）
    ]
    body = mball(E); A.add(body, 'gold_lucky')
    SB = Surf(body)
    for dx in (-.075, 0, .075):                     # 上げた手の指の筋（前へ丸めた指の境）
        A.add(curve_on(SB, [(-.718 + dx, z0 + 1.31 + .1 * i / 6) for i in range(7)], .0, .009), 'gold_engr')
    head = mball(HD); A.add(head, 'gold_lucky')
    S = Surf(head)
    # 首輪の位置：腕を除いた胴と頭をつないだ形で、首のいちばん細い高さを探す
    nk = mball(TOR + HD); SN = Surf(nk); bpy.data.objects.remove(nk, do_unlink=True)
    def ring_r(z):
        P = SN.ring(z, -.02, 0, 48)
        return sum(math.hypot(q.x, q.y + .02) for q in P) / max(1, len(P))
    zn = min([z0 + .9 + .01 * i for i in range(20)], key=ring_r)
    # 耳：前がくぼんだ三角の耳（金）と、くぼみいっぱいの赤（ふちは金）
    def ear_sec(u, a, W=.27, D=.22, H=.5):
        # 先を丸める：直線のすぼまりと、先の円（半径 rt）の小さいほう
        hz = H * (1 - u); rt = .07
        cap = math.sqrt(max(0.0, 2 * rt * hz - hz * hz)) if hz < rt else 9.0
        w = min(W * (1 - .88 * u) ** .8, cap) + .006
        d = min(D * (1 - .88 * u) ** .8, cap * .8) + .006; sa = math.sin(a)
        y = d * sa if sa >= 0 else -d * (.1 + .55 * math.cos(a) ** 2) * (-sa) ** .35
        return Vector((w * math.cos(a), y, -.08 + H * u))
    NU, NA = 24, 48
    for sx in (-1, 1):
        M4 = Matrix.Translation((sx * .4, -.02, z0 + 1.86)) @ Matrix.Rotation(sx * .36, 4, 'Y')
        V = [M4 @ ear_sec(j / NU * .985, TAU * i / NA) for j in range(NU + 1) for i in range(NA)]
        F = [(j * NA + i, j * NA + (i + 1) % NA, (j + 1) * NA + (i + 1) % NA, (j + 1) * NA + i) for j in range(NU) for i in range(NA)]
        V += [M4 @ Vector((0, 0, -.08)), M4 @ Vector((0, 0, .5 * .985 + .012 - .08))]
        F += [(len(V) - 2, (i + 1) % NA, i) for i in range(NA)] + [(NU * NA + i, NU * NA + (i + 1) % NA, len(V) - 1) for i in range(NA)]
        A.add(mk(V, F, True), 'gold_lucky')
        # 内側の赤：前のくぼみに沿わせる（左右と先は金のふちを残す）
        nu, na = 16, 20; Vr = []; Fr = []
        for j in range(nu + 1):
            t = j / nu; u = .2 + .64 * t
            wu = ear_sec(u, 0).x                                   # その高さの耳の半幅
            for i in range(na + 1):
                x = (i / na * 2 - 1) * .84 * ear_sec(.2, 0).x * (1 - t) # まっすぐな辺の三角（先が上）
                a = -math.acos(max(-1.0, min(1.0, x / wu)))
                Vr.append(M4 @ (ear_sec(u, a) + Vector((0, -.006, 0))))
        for j in range(nu):
            for i in range(na):
                q = j * (na + 1) + i; Fr.append((q, q + na + 1, q + na + 2, q + 1))
        inn = mk(Vr, Fr, True); sm = inn.modifiers.new('s', 'SOLIDIFY'); sm.thickness = .01; sm.offset = 0
        A.add(to_mesh(inn, smooth=True), 'lacquer_red')
    # 顔：閉じた笑い目（∩）・鼻・口（ω）・ひげ
    for sx in (-1, 1):
        ex = sx * .27
        arc = [(ex + .1 * math.cos(t), z0 + 1.56 + .065 * math.sin(t)) for t in [math.pi * i / 10 for i in range(11)]]
        A.add(curve_on(S, arc, .012, .017), 'ink')
    p, n = S.front(0, z0 + 1.45, .0)
    nose = lathe([(.0005, -.02), (.045, -.01), (.04, .02), (.0005, .03)], 24)
    nose.data.transform(frame(p, n) @ Matrix.Diagonal((1.25, .85, 1, 1)))
    A.add(nose, 'lacquer_red')
    for sx in (-1, 1):
        mth = [(sx * .15 * math.sin(t / 2), z0 + 1.41 - .075 * math.sin(t)) for t in [math.pi * i / 10 for i in range(11)]]
        A.add(curve_on(S, mth, .006, .009), 'whisker')
        for dz, sl in ((.035, .1), (0, 0), (-.035, -.1)):          # 外へ向かって扇のように開く
            w = [(sx * (.3 + .26 * i / 8), z0 + 1.44 + dz + sl * i / 8) for i in range(9)]
            A.add(curve_on(S, w, .004, .005), 'whisker')
    # 首輪（赤）と金の鈴
    col = SN.ring(zn, -.02, .03, tilt=.06)       # 首だけ（腕は当たり判定に入れない）
    cz = sum((q.z for q in col), 0) / len(col)
    band = tube(col, .05, cyclic=True, bres=3)
    band.data.transform(Matrix.Translation((0, 0, cz)) @ Matrix.Diagonal((1, 1, 1.25, 1)) @ Matrix.Translation((0, 0, -cz)))
    A.add(band, 'lacquer_red')
    p, n = SN.front(0, zn - .1, .05)
    bell = lathe([(.0005, -.12), (.05, -.114), (.1, -.066), (.12, 0), (.1, .066), (.05, .108), (.0005, .12)], 48)
    bell.data.transform(Matrix.Translation(p + Vector((0, -.05, 0)))); A.add(bell, 'gold')
    A.add(tube([p + Vector((x, -.16, -.035)) for x in (-.06, .06)], .012), 'ink')
    # 背中の赤いリボン（首輪の後ろに結ぶ）：左右の輪・結び目・垂れ
    kb = max(col, key=lambda q: q.y) + Vector((0, .05, 0))
    def flat(ob):
        ob.data.transform(Matrix.Translation(kb) @ Matrix.Diagonal((1, .5, 1, 1)) @ Matrix.Translation(-kb)); return ob
    for sx in (-1, 1):
        # 輪：ふくらんだ帯（太い管を平たくつぶす）。外へ向かって広がる
        lp = [kb + Vector((sx * .11 * (1 - math.cos(a)), .01 * math.sin(a), .06 * math.sin(a) + .03 * (1 - math.cos(a))))
              for a in [TAU * i / 40 for i in range(40)]]
        A.add(flat(tube(lp, .055, cyclic=True, bres=4)), 'lacquer_red')
        tl = [kb + Vector((sx * (.04 + .08 * t), .02, -.04 - .22 * t)) for t in [i / 8 for i in range(9)]]
        A.add(flat(tube(tl, .05, radii=[1 - .2 * i / 8 for i in range(9)], bres=3)), 'lacquer_red')
    kn = lathe([(.0005, -.07), (.06, -.055), (.075, 0), (.06, .055), (.0005, .07)], 32)
    kn.data.transform(Matrix.Translation(kb + Vector((0, .02, 0))) @ Matrix.Rotation(math.pi / 2, 4, 'X')); A.add(kn, 'lacquer_red')
    # 小判（招福）：持つ手の下、体の前に縦向き
    kc = Vector((.2, -.66, z0 + .5))
    ko = [Vector((.27 * math.cos(TAU * k / 64), .4 * math.sin(TAU * k / 64), 0)) for k in range(64)]
    KR = Matrix.Rotation(-.08, 4, 'X') @ Matrix.Rotation(.42, 4, 'Y')          # 少し後ろへ倒し、右へ傾ける
    Mk = Matrix.Translation(kc) @ KR @ Matrix.Rotation(math.pi / 2, 4, 'X')
    A.add(plate(ko, .05, .02, Mk @ Matrix.Translation((0, 0, -.025))), 'gold_lucky')
    rim = [Vector((.245 * math.cos(TAU * k / 64), .372 * math.sin(TAU * k / 64), 0)) for k in range(64)]
    A.add(tube([Mk @ (v + Vector((0, 0, .03))) for v in rim], .009, cyclic=True), 'gold_engr')
    for i, ch in enumerate('招福'):
        t = jp_text(ch, .38, .016)
        t.data.transform(Matrix.Translation(kc) @ KR @ Matrix.Translation((0, -.036, .18 - i * .36)))
        A.add(t, 'ink')
    # 頭の王冠
    top = S.ray((0, -.02, 3), (0, 0, -1))[0]
    mini_crown(A, top + Vector((0, 0, -.05)), .55, tilt=-.08)
    root = hero(A.finish(), 0, 0)
    if NOBASE:                               # いちばん低い点（足）を原点の高さに
        bpy.context.view_layer.update()
        lo = min((o.matrix_world @ Vector(v)).z for o in root.children_recursive if o.type == 'MESH' for v in o.bound_box)
        root.location.z = -lo
    return root


class Egg:
    """だるまの卵形の胴（回転体）。表面の点・法線を (角度, 高さ) から求める"""
    def __init__(s, prof, z0):
        P = [(q.x, q.y) for q in catmull([Vector(v) for v in prof], 8)]
        s.P = P; s.z0 = z0; s.H = P[-1][1]

    def r(s, z):
        z = min(max(z, 0.0), s.H)
        for (r1, z1), (r2, z2) in zip(s.P, s.P[1:]):
            if z1 <= z <= z2:
                t = (z - z1) / (z2 - z1) if z2 > z1 else 0
                return r1 + (r2 - r1) * t
        return s.P[-1][0]

    def pt(s, th, z, off=0.0):
        e = .004; r = s.r(z); dr = (s.r(z + e) - s.r(z - e)) / (2 * e)
        n = Vector((math.cos(th), math.sin(th), -dr)).normalized()
        return Vector((r * math.cos(th), r * math.sin(th), z + s.z0)) + n * off


def egg_patch(E, f, nu, nv, off, thick=.007, uv=False):
    """胴の表面に貼る、厚みのある模様（f(u, v) -> (角度, 高さ)、u, v は 0..1）"""
    V = []; F = []; UV = []
    for j in range(nv + 1):
        for i in range(nu + 1):
            q = f(i / nu, j / nv); V.append(E.pt(q[0], q[1], off)); UV.append(q[2:] if len(q) > 2 else (i / nu, j / nv))
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i; F.append((a, a + 1, a + nu + 2, a + nu + 1))
    ob = mk(V, F, True)
    if uv:
        me = ob.data; lay = me.uv_layers.new(name='UVMap')
        for poly in me.polygons:
            for li in poly.loop_indices:
                u, v = UV[me.loops[li].vertex_index]; lay.data[li].uv = (u, 1 - v)
    if thick:
        sm = ob.modifiers.new('s', 'SOLIDIFY'); sm.thickness = thick; sm.offset = 1
        ob = to_mesh(ob, smooth=True)
    return ob


# 黄金のだるま：参考画像（blender/ref/engimono_ref.png、1,774×887。下の段がだるま）の正面のだるまの寸法
DAR_S = .0046          # 絵の 1 ピクセルの長さ
DAR_CX = 408.5         # 正面のだるまの中心の列
DAR_YB = 864           # 胴の底の行（この下に赤い台輪、底は 875 行）
DAR_K = .855           # 奥行き／横幅（横から見た絵の幅の比）
# 胴の輪郭（半径, 底からの高さ）：正面の絵の切り抜きから測った（王冠に隠れた頭のてっぺんは丸く延ばした）
DAR_PROF = [(.0005, 0), (.3, 0), (.355, .012), (.395, .04), (.4048, .0644), (.4835, .1104), (.5387, .1564), (.5824, .2024),
            (.6196, .2484), (.6509, .2944), (.6762, .3404), (.6983, .3864), (.7171, .4324), (.7309, .4784), (.7424, .5244),
            (.7498, .5704), (.7558, .6164), (.7567, .6624), (.7544, .7084), (.7498, .7544), (.7424, .8004), (.7328, .8464),
            (.7213, .8924), (.7075, .9384), (.6918, .9844), (.6725, 1.0304), (.6523, 1.0764), (.6279, 1.1224), (.5998, 1.1684),
            (.5672, 1.2144), (.529, 1.2604), (.4812, 1.3064), (.4181, 1.3524), (.3669, 1.3846), (.3217, 1.4122), (.2692, 1.4398),
            (.2158, 1.4628), (.1609, 1.4812), (.1017, 1.495), (.0005, 1.5042)]


DAR_CROWN_R = .275


def dar_round_top(prof, zt=1.0304, n=24):
    """頭のてっぺん：高さ zt から上を、そこで胴の線になめらかにつながる球（中心は軸の上）にする"""
    lo = [q for q in prof if q[1] < zt - 1e-6]
    hi = [q for q in prof if q[1] >= zt - 1e-6]
    (r0, z0), (r1, z1) = hi[0], hi[1]
    k = -(r1 - lo[-1][0]) / (z1 - lo[-1][1])          # 胴の線の傾き（上へ 1 進むと内へ k）
    zc = z0 - k * r0; Rc = math.hypot(r0, z0 - zc)
    a0 = math.atan2(z0 - zc, r0)
    cap = [(max(.0005, Rc * math.cos(a0 + (math.pi / 2 - a0) * i / n)), zc + Rc * math.sin(a0 + (math.pi / 2 - a0) * i / n)) for i in range(n + 1)]
    return lo + cap


def dar_crown(A, zb):
    """だるまの王冠（参考画像）。zb：帯の下の高さ"""
    R, hb = DAR_CROWN_R, .1
    O = Vector((0, 0, zb))
    def put(ob, mat):
        ob.data.transform(Matrix.Translation(O)); A.add(ob, mat)
    put(lathe([(R - .018, 0), (R + .004, 0), (R + .01, .016), (R + .01, hb - .014), (R + .016, hb), (R - .018, hb)], 112, closed=True), 'gold_lucky')
    put(lathe([(.0005, .085), (R - .016, .085), (R - .016, .1), (.0005, .1)], 64, closed=True), 'gold_in')   # 頭の丸みより上に内側の底
    put(lathe(loop(R + .012, .012, .013, 8), 112, closed=True), 'gold_lucky')          # 帯の下と上のふち
    put(lathe(loop(R + .016, hb, .015, 8), 112, closed=True), 'gold_lucky')
    NP = 5
    def peak_h(k):
        return .2 if k == 0 else .17
    def top(ph):                                   # 帯の上のぎざぎざ（山の先が高く、谷は帯の上のふち）
        u = ((ph + math.pi / 2) / (TAU / NP)) % 1.0; k = int(round((ph + math.pi / 2) / (TAU / NP))) % NP
        t = abs(u - .5) * 2                        # 山の先で 1、谷で 0
        return hb + peak_h(k) * t ** 1.25
    def rad(z):                                    # 上へ少し外へ開く
        return R + .004 + .05 * max(0.0, z - hb)
    N, M = 300, 10; V = []; F = []
    for i in range(N):
        ph = TAU * i / N; tz = top(ph); c, sn = math.cos(ph), math.sin(ph)
        for j in range(M + 1):
            z = hb - .02 + (tz - hb + .02) * j / M; r = rad(z)
            V.append((c * r, sn * r, z)); V.append((c * (r - .02), sn * (r - .02), z))
    W = 2 * (M + 1)
    for i in range(N):
        i2 = (i + 1) % N
        for j in range(M):
            o0, o1 = i * W + 2 * j, i2 * W + 2 * j
            F.append((o0, o1, o1 + 2, o0 + 2)); F.append((o0 + 1, o0 + 3, o1 + 3, o1 + 1))
        t0, t1 = i * W + 2 * M, i2 * W + 2 * M
        F.append((t0, t0 + 1, t1 + 1, t1))
    put(mk(V, F, True), 'gold_lucky')
    # 山のふちの盛り上がった金の線と、山の先の金の玉
    P = []
    for i in range(N):
        ph = TAU * i / N; tz = top(ph); r = rad(tz) - .006
        P.append(O + Vector((math.cos(ph) * r, math.sin(ph) * r, tz)))
    put_raw = A.add
    ob = tube(P, .011, cyclic=True, bres=3); put_raw(ob, 'gold_lucky')
    for k in range(NP):
        ph = -math.pi / 2 + TAU * k / NP; tz = hb + peak_h(k); r = rad(tz)
        ob = beads([O + Vector((math.cos(ph) * r, math.sin(ph) * r, tz + .03))], .042 if k == 0 else .034, 18, 12); put_raw(ob, 'gold_lucky')
    # 正面の大きな紅玉（金の台つき）、横の山の根元の紅玉、その間の小さな銀の玉
    def gem(a, z, r, mat, rim=True):
        d = Vector((math.cos(a), math.sin(a), 0)); Mg = frame(O + d * (R + .012) + Vector((0, 0, z)), d)
        if rim:
            ob = lathe(loop(r + .01, 0, .011, 8), 48, closed=True); ob.data.transform(Mg); A.add(ob, 'gold_lucky')
        g = lathe([(.0005, -.01), (r, -.01), (r * 1.02, r * .3), (r * .72, r * .75), (.0005, r * .9)], 32)
        g.data.transform(Mg @ Matrix.Diagonal((1, 1.15, 1, 1))); A.add(g, mat)
    gem(-math.pi / 2, hb * .62, .05, 'ruby')
    for sg in (-1, 1):
        gem(-math.pi / 2 + sg * TAU / NP, hb * .6, .03, 'ruby')
        gem(-math.pi / 2 + sg * TAU / NP / 2, hb * .5, .018, 'silver', rim=False)
        gem(math.pi / 2 + sg * TAU / NP / 2, hb * .5, .018, 'silver', rim=False)


def daruma():
    """金のだるま（参考画像の4方向）：参考画像の正面の切り抜きの形そのままの胴（奥行きは横から見た絵の比）。
    顔は参考画像の顔をそのまま貼り、金のふちで囲む。顔の下は赤地に金の筋と「福」、横と後ろは赤い花びら、
    下に赤い台輪、頭に王冠。星晶のクリスタルの金の台座に乗る"""
    A = Acc('daruma')
    crystal_base(A, engr_top=True)
    s, CX, YB, K = DAR_S, DAR_CX, DAR_YB, DAR_K
    LIFT = 0.0 if NOBASE else .11                   # 台座の輪（ふち .41）の上に台輪が見えるよう持ち上げる（下は隠れた赤い軸）
    z0 = BZ + LIFT + (875 - YB) * s
    E = Egg(dar_round_top(DAR_PROF), z0)
    SY = Matrix.Diagonal((1, K, 1, 1))              # 奥行きをつぶして、横から見た絵の幅に合わせる
    def put(ob, mat):
        if ob is not None:
            ob.data.transform(SY); A.add(ob, mat)
    FR = -math.pi / 2; D = math.radians
    def zr(py):                                     # 絵の行 → 胴の高さ
        return (YB - py) * s
    def ang(px, z):                                 # 絵の列（正面から見た位置）→ 胴の角度
        return FR + math.asin(max(-.999, min(.999, (px - CX) * s / E.r(z))))
    def smooth(t):
        t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
    # 胴（金）と、底の赤い台輪
    put(lathe([(r, z + z0) for r, z in E.P[::2] + ([E.P[-1]] if len(E.P) % 2 == 0 else [])], 128), 'gold_lucky')
    put(lathe([(.0005, BZ)] + ([(.33, BZ), (.33, BZ + LIFT)] if LIFT else []) + [(.352, BZ + LIFT), (.366, BZ + LIFT + .01), (.378, z0 - .012), (.386, z0 + .002), (.37, z0 + .012),
               (.3, z0 + .016), (.0005, z0 + .016)], 96), 'lacquer_red')
    # 顔：参考画像の顔の白地の輪郭（blender/ref/dar_seg.py の FACE_R と同じ。列・行ごとに測った形）。
    #  上の真ん中は下へくぼみ、下の真ん中は上へ上がり、横の線は上へいくほど内側へすぼまる。絵をそのまま貼る
    FCX = 411
    FACE_R = [(0, 608), (12, 607), (24, 604), (36, 601), (50, 599), (64, 598), (78, 599), (88, 602), (96, 606), (104, 612),
              (110, 619), (114, 626), (116, 634), (118, 645), (121, 657), (123, 668), (124, 680), (124, 690), (122, 699),
              (118, 705), (111, 709), (104, 712), (96, 715), (86, 717), (74, 718), (62, 717), (48, 714), (32, 712), (16, 710), (0, 710)]
    ring = [(FCX + dx, y) for dx, y in FACE_R] + [(FCX - dx, y) for dx, y in FACE_R[::-1][1:-1]]
    def cr(pts, n):                                  # 閉じた折れ線をなめらかな曲線にして細かく分ける
        out = []; m = len(pts)
        for i in range(m):
            p0, p1, p2, p3 = (Vector(pts[(i + k) % m]) for k in (-1, 0, 1, 2))
            for j in range(n):
                t = j / n
                out.append(.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
        return out
    FP = cr(ring, 8)
    FCY = sum(p.y for p in FP) / len(FP)
    def offset(P, d):                                # 輪郭を外へ d ピクセル広げる
        m = len(P); out = []
        for i in range(m):
            t = P[(i + 1) % m] - P[i - 1]; nrm = Vector((t.y, -t.x)).normalized()
            if (P[i] - Vector((FCX, FCY))).dot(nrm) < 0:
                nrm = -nrm
            out.append(P[i] + nrm * d)
        return out
    FPA = [math.atan2(p.y - FCY, p.x - FCX) for p in FP]; FPR = [(p - Vector((FCX, FCY))).length for p in FP]
    def rb(th):                                      # 中心から見た角度 th の向きの、顔の輪郭までの距離
        best = None
        for i in range(len(FP)):
            j = (i + 1) % len(FP); a0, a1 = FPA[i], FPA[j]
            da = (a1 - a0 + math.pi) % TAU - math.pi; dt = (th - a0 + math.pi) % TAU - math.pi
            if da != 0 and 0 <= dt / da <= 1:
                return FPR[i] + (FPR[j] - FPR[i]) * dt / da
        return FPR[0]
    TX0, TY0, TX1, TY1 = 277, 587, 545, 726         # 貼る絵（daruma_face.jpg）を切り抜いた範囲
    def facexy(u, v):
        X, Y = u * 2 - 1, v * 2 - 1
        rho = max(abs(X), abs(Y))
        if rho < 1e-9:
            px, py = FCX, FCY
        else:
            th = math.atan2(Y, X); r = rho * rb(th); px, py = FCX + r * math.cos(th), FCY + r * math.sin(th)
        z = zr(py)
        return ang(px, z), z, (px - TX0) / (TX1 - TX0), (py - TY0) / (TY1 - TY0)
    put(egg_patch(E, facexy, 96, 64, .004, thick=.004, uv=True), 'daruma_face')
    # 顔の金のふち（色分けと同じ幅 10 ピクセル。ふっくら盛り上がった太い縁）
    P = []
    for q in offset(FP, 4.5):
        z = zr(q.y); P.append(E.pt(ang(q.x, z), z, .006))
    put(tube(P, .023, cyclic=True, bres=4), 'gold_lucky')
    # 顔の下の赤地（正面の前かけ）：上は顔の金のふちに沿い、顔の横では目の高さまで上がり、外へなめらかに下がる
    RIM_OUT = 10
    FO = offset(FP, RIM_OUT); FOX = [q.x for q in FO]
    def rim_bottom(px):
        if px <= min(FOX) or px >= max(FOX):
            return None
        ys = [q.y for q in FO if abs(q.x - px) < 2.5]
        return max(ys) if ys else None
    # 横から後ろ：参考画像の横の姿のように、赤い花びらと金の花びらが交互に並ぶ（上の縁は花びらの丸い頭）
    #  参考画像の横の姿の色分け（blender/ref/dar_seg.py）で、花びらの角度・幅・頭の高さを測った（横の絵は約 4° 前へ回っている）
    REDP = [(68, 9.5, 690), (99, 10, 718), (133, 10, 714), (165, 9.5, 710)]     # 赤い花びら（角度・半幅・頭の行）
    GOLDP = [(83, 9, 728), (116, 9.5, 726), (150, 9.5, 722), (180, 9.5, 720)]       # 金の花びら（赤の間。後ろの真ん中も金）
    def cap_row(a):                                  # その角度の赤地の上の縁（行）。花びらの丸い頭をつないだ形
        a = abs(a); best = None
        for c, w, yt in REDP:                        # 赤い花びらの頭だけ（金の花びらの上には赤い線を出さない）
            for cc in (c, 360 - c):
                x = (a - cc) / w
                if abs(x) <= 1:
                    zt = zr(yt); rr = D(w) * E.r(zt)
                    y = YB - (zt - rr * (1 - math.sqrt(max(0.0, 1 - x * x)))) / s
                    best = y if best is None else min(best, y)
        return best if best is not None else 860
    AP = 180                                         # 赤地は前から後ろまで一周
    def under_rim(a):                                # 顔の金のふちの下端（その角度で、ふちがなければ None）
        top = 700.0; rb = None
        for _ in range(4):
            px = CX + E.r(zr(top)) / s * math.sin(D(abs(a))); rb = rim_bottom(px)
            if rb is None:
                return None
            top = rb
        return rb
    A_EDGE = 0.0
    while under_rim(A_EDGE + .25) is not None:      # 顔のふちが終わる角度と、そこでのふちの下端の高さ
        A_EDGE += .25
    Y_EDGE = under_rim(A_EDGE)
    SIDE_TOP = 676                                   # 顔の横の赤い花びらの頭の高さ（行）：顔の黒いひげの高さ
    FIN = offset(FP, 3)                              # 顔の外（金のふちの下）まで赤を寄せる境目
    def in_face(px, py):
        c = False; m = len(FIN)
        for i in range(m):
            a_, b_ = FIN[i], FIN[i - 1]
            if (a_.y > py) != (b_.y > py) and px < a_.x + (py - a_.y) * (b_.x - a_.x) / (b_.y - a_.y):
                c = not c
        return c
    def below_face(a, row):                          # その角度で、行 row から下へ見て、顔にかからない最初の行
        while row < 860:
            px = CX + E.r(zr(row)) / s * math.sin(D(abs(a)))
            if not in_face(px, row):
                return row
            row += 1
        return row
    def apron(u, v):
        a = (u * 2 - 1) * AP; th = FR + D(a)
        a1 = REDP[0][0] + REDP[0][1]; a0 = A_EDGE - 5   # 顔の横の赤い花びら：左の端は金のふちの下にもぐらせる（すき間を出さない）
        c0 = (a0 + a1) / 2; w0 = (a1 - a0) / 2
        cand = []
        if abs(a) <= A_EDGE:                         # 顔の下：顔（金のふちの下）まですき間なく赤
            cand.append(below_face(a, 690))
        if a0 < abs(a) < a1:                         # 顔の横：ほかの花びらと同じ半円の頭
            x = (abs(a) - c0) / w0; zt = zr(SIDE_TOP); rr = D(w0) * E.r(zt)
            cand.append(YB - (zt - rr * (1 - math.sqrt(max(0.0, 1 - x * x)))) / s)
        if cand:
            top = min(cand)
        else:
            top = cap_row(a)
        return th, zr(top + (862 - top) * v)
    put(egg_patch(E, apron, 720, 40, .003, thick=.003), 'lacquer_red')
    # 前かけの上の金の筋（上が丸く、下へ少し細くなる）
    def petal(c, w, ytop, ybot, taper):
        def f(u, v):
            x = u * 2 - 1; zt = zr(ytop); rr = D(w) * E.r(zt)
            top = zt - rr * (1 - math.sqrt(max(0.0, 1 - x * x)))
            wv = 1 - (1 - taper) * v
            return FR + D(c) + D(w) * x * wv, top + (zr(ybot) - top) * v
        return f
    for sg in (-1, 1):
        put(egg_patch(E, petal(sg * 33, 5, 738, 850, .55), 14, 30, .0085, thick=.004), 'gold_lucky')
        put(egg_patch(E, petal(sg * 54, 6, 728, 850, .55), 14, 30, .0085, thick=.004), 'gold_lucky')
        for c, w, yt in GOLDP[:-1]:                  # 横から後ろの金の花びら（赤い花びらの間。下へ細くなる）
            put(egg_patch(E, petal(sg * c, w, yt, 860, .85), 16, 30, .0085, thick=.004), 'gold_lucky')
    c, w, yt = GOLDP[-1]
    put(egg_patch(E, petal(c, w, yt, 860, .85), 16, 30, .0085, thick=.004), 'gold_lucky')
    # 「福」：参考画像と同じ位置・大きさの金の文字（教科書体の太字）
    t = jp_text('福', .5, .02, font='C:/Windows/Fonts/UDDigiKyokashoN-B.ttc', bold=0)   # 太らせず、字の形がわかる太さ
    me = t.data
    xs = [v.co.x for v in me.vertices]; zs = [v.co.z for v in me.vertices]
    sc = 90 / ((max(zs) - min(zs)) / s); mx, mz = (max(xs) + min(xs)) / 2, (max(zs) + min(zs)) / 2
    for vtx in me.vertices:
        x, y, z = vtx.co
        px = 413 + (x - mx) / s * sc; py = 785 - (z - mz) / s * sc; zz = zr(py)
        vtx.co = E.pt(ang(px, zz), zz, .012 - y)
    put(t, 'gold_letter')
    # 頭の王冠（参考画像の王冠：太い金の帯・幅の広い 5 つの山と先の金の玉・正面の大きな紅玉・帯の小さな宝石）
    zc = E.H
    while E.r(zc) < DAR_CROWN_R - .006 and zc > 0:   # 帯の下のふちが頭の丸みにぴったり乗る高さ
        zc -= .001
    dar_crown(A, z0 + zc)
    root = hero(A.finish(), 0, 0)
    if NOBASE:
        root.location.z = -BZ                # 底の台輪（平らで自立する）を原点に
    return root


WAVE9 = {'maneki_neko': maneki_neko, 'daruma': daruma}
