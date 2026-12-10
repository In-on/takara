# 第8弾：10本の剣（参考画像の正面・側面どおり）。treasures.py から wave7.py の後に exec される。
# 制作ルール（10本共通）
#  - XY 面に作る：刃先は +Y、表は +Z。鍔の中心を y=0 に置いて作り、最後に握りの中心を原点へ動かす
#  - 名前は sword_<属性>。パーツはマテリアルごとに 1 メッシュ（sword_<属性>_<素材>）
#  - 刃は 10 角の断面（刃先 → 刃の面取り → 中央の稜線／平地）。刃先はとがり、側面にも厚みがある
#  - 鍔・柄頭の宝石は表裏両面のカット石を金具の枠で囲む。握りは交差して巻いた革の凹凸を形で作る
#  - 刃・宝石・金具・握りは素材ごとに分け、ゲーム側で高品質な素材に差し替える

for k, v in {'sw_steel': ((.9, .93, 1), 1, .12), 'sw_steel_edge': ((1, 1, 1), 1, .06),
             'sw_ice': ((.4, .7, 1), 0, .05), 'sw_ice_edge': ((.8, .93, 1), 0, .05),
             'sw_shadow': ((.23, .19, .31), .9, .28), 'sw_shadow_edge': ((.72, .69, .82), 1, .2), 'sw_glow': ((.7, .3, 1), 0, .3),
             'sw_flame': ((.8, .07, .05), 0, .15), 'sw_flame_edge': ((1, .55, .1), 0, .15),
             'sw_leaf_blade': ((.3, .75, .2), 0, .05), 'sw_leaf_edge': ((.7, .95, .5), 0, .05), 'sw_leaf': ((.4, .77, .2), 0, .35),
             'sw_feather': ((.98, .95, .9), 0, .5), 'sw_iron': ((.29, .29, .32), .9, .35), 'sw_iron_edge': ((.8, .8, .82), 1, .22),
             'sw_fuller': ((.15, .35, 1), .3, .2), 'sw_dark': ((.23, .2, .28), .95, .22),
             'emerald_big': ((.05, .6, .15), 0, 0), 'amethyst_big': ((.5, .15, .9), 0, 0), 'sapphire_light': ((.3, .6, 1), 0, 0),
             'grip_dark': ((.18, .15, .22), 0, .55), 'grip_red': ((.6, .12, .08), 0, .5), 'grip_olive': ((.45, .4, .22), 0, .6),
             'grip_white': ((.9, .89, .86), 0, .45), 'grip_purple': ((.24, .16, .36), 0, .5), 'grip_ice': ((.2, .4, .9), 0, .3)}.items():
    M[k] = get_mat(k, *v)

RY = Matrix.Rotation(-math.pi / 2, 4, 'X')        # lathe の軸（Z）を剣の軸（Y）へ
FRAME_P = [(-.026, -.06), (.03, -.064), (.036, -.035), (.036, .035), (.03, .064), (-.026, .06)]

def split_mesh(ob, pred):
    """面を pred で 2 つのメッシュに分ける（同じ形・同じ法線のまま、素材だけ分けるため）"""
    me2 = ob.data.copy(); ob2 = link(bpy.data.objects.new('s', me2))
    for o, keep in ((ob2, True), (ob, False)):
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if bool(pred(f)) != keep], context='FACES')
        bm.to_mesh(o.data); bm.free()
    return ob2, ob

def blade(A, prof, tip, mat, edge_mat=None, be=.62, bt=.6, flat=0.0):
    """刃：prof は下から (y, 半幅, 中央の半厚み[, 平地の割合, 面取り位置])。断面は 10 角で、刃先は鋭く中央に稜線。
    edge_mat を渡すと刃先の面取り帯だけ別の素材にする"""
    rings = []
    for it in prof:
        y, w, t = it[:3]; fl = it[3] if len(it) > 3 else flat; b_ = it[4] if len(it) > 4 else be
        f = max(fl * w, .0015)
        S = [(w, 0), (w * b_, t * bt), (f, t), (-f, t), (-w * b_, t * bt), (-w, 0), (-w * b_, -t * bt), (-f, -t), (f, -t), (w * b_, -t * bt)]
        rings.append([(x, y, z) for x, z in S])
    n = 10; V = [v for r in rings for v in r]; F = []
    for k in range(len(rings) - 1):
        for i in range(n):
            a, b = k * n + i, k * n + (i + 1) % n; F.append((a, b, b + n, a + n))
    ti = len(V); V.append((0, tip, 0)); last = (len(rings) - 1) * n
    for i in range(n):
        F.append((last + i, last + (i + 1) % n, ti))
    F.append(tuple(range(n - 1, -1, -1)))
    ob = clean(mk(V, F, False), recalc=True)
    if edge_mat:
        e, c = split_mesh(ob, lambda f: len(f.verts) <= 4 and any(abs(v.co.z) < 1e-6 and abs(v.co.x) > 1e-4 for v in f.verts))
        A.add(e, edge_mat); A.add(c, mat)
    else:
        A.add(ob, mat)

def both(A, ob_fn, mat, z):
    """表と裏に同じ飾りを置く（ob_fn() は +Z 向きの部品を返す）"""
    for s in (1, -1):
        A.add(xf(ob_fn(), Matrix.Rotation(0 if s > 0 else math.pi, 4, 'Y') @ Matrix.Translation((0, 0, z))), mat)

def rh(cx, cy, w, hu, hd=None, k=6):
    """菱形の輪郭（上下の長さを変えられる）"""
    hd = hu if hd is None else hd
    return dense([(cx + w, cy), (cx, cy + hu), (cx - w, cy), (cx, cy - hd)], k)

def gem_set(A, outline, mat, z=.04, frame=.026, fmat='gold', cut=(.42, .2, .34), prof=None):
    both(A, lambda: facet_gem(outline, *cut), mat, z)
    A.add(sweep(offset(outline, frame), prof or FRAME_P, smooth=False), fmat)

def horn(A, pts, w0, t0, mat='gold', w1=0.0):
    """曲がった角・とげ（菱形断面で先がとがる）"""
    n = len(pts)
    A.add(facet_loft(pts, [w0 + (w1 - w0) * i / (n - 1) for i in range(n)], [t0 * (1 - .9 * i / (n - 1)) for i in range(n)]), mat)

def arc(p0, p1, bend, n=8):
    """p0 から p1 へ、bend だけふくらむ弧（2D）"""
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0; nn = Vector((-d.y, d.x))
    return [tuple(p0 + d * (i / n) + nn * bend * 4 * (i / n) * (1 - i / n)) for i in range(n + 1)]

def shard(A, p, d, L, w, mat, t=None):
    """結晶の破片：根元から少し太り、先がとがる菱形断面"""
    p = Vector(p); d = Vector(d).normalized(); t = w * .7 if t is None else t
    pts = [tuple(p + d * L * s) for s in (0, .35, .75, 1)]
    A.add(facet_loft(pts, [w * .7, w, w * .6, 0], [t * .7, t, t * .6, 0]), mat)

def grip(A, y0, y1, r, mat, wire=None, turns=3.0, segs=40):
    """握り：交差して巻いた革（2 方向の溝で菱形にふくらむ）。wire を渡すと溝に金の線を巻く"""
    L = y0 - y1; N = 70
    prof = [(.0005, y0)] + [(r, y0 - L * i / N) for i in range(N + 1)] + [(.0005, y1)]
    def mod(th, j, rr, z):
        if rr < r * .5: return rr, z
        u = (y0 - z) / L * turns * TAU
        g = 0.0
        for sgn in (1, -1):
            a = (u + sgn * th) % TAU; a = min(a, TAU - a)
            g = max(g, math.exp(-(a / .32) ** 2))
        fib = .012 * math.sin(u * 9 + th * 3) * math.sin(th * 23)          # 革の細かなしわ
        edge = min(1.0, (y0 - z) / .02, (z - y1) / .02)
        return rr * (1 - (.1 * g - fib) * max(0.0, edge)), z
    A.add(xf(lathe(prof[::-1], segs, mod=mod), RY), mat)
    if wire:
        for sgn in (1, -1):
            for ph in (0, math.pi):
                P = [(r * .9 * math.cos(-sgn * (ph + t * turns * TAU)), y0 - .01 - t * (L - .02), r * .9 * math.sin(-sgn * (ph + t * turns * TAU)))
                     for t in [i / 80 for i in range(81)]]
                A.add(tube(P, .0055, bres=1), wire)

def collar(A, y, r, mat='gold', h=.034, sgn=1):
    """握りの上下の段のある金の輪（sgn=1 で上が太い）"""
    prof = [(r * .5, y + sgn * h), (r * 1.18, y + sgn * h * .92), (r * 1.38, y + sgn * h * .4), (r * 1.36, y - sgn * h * .25),
            (r * 1.15, y - sgn * h * .75), (r * .5, y - sgn * h * .8)]
    A.add(xf(lathe(prof if sgn > 0 else prof[::-1], 36, closed=True), RY), mat)

def pommel(A, y0, gem, mat='gold', w=.07, side=True, spike=.07):
    """柄頭：段のある受け、菱形の宝石を枠で囲み、左右に小さなとげ、下へとがる"""
    collar(A, y0, .066, mat, .03, -1)
    c = y0 - .12
    o = rh(0, c, w, .1, .11)
    gem_set(A, o, gem, .035, .024, mat, prof=[(-.024, -.056), (.028, -.06), (.034, -.032), (.034, .032), (.028, .06), (-.024, .056)])
    if side:
        for sx in (1, -1):
            horn(A, [(sx * (w + .02), c), (sx * (w + .06), c + .02), (sx * (w + .1), c + .05)], .026, .026, mat)
            horn(A, [(sx * .05, c + .09), (sx * .075, c + .11), (sx * .1, c + .15)], .018, .02, mat)
    horn(A, [(0, c - .12), (0, c - .12 - spike * .5), (0, c - .12 - spike)], .04, .04, mat)

def finish_sword(A, gy0, gy1):
    """握りの中心を原点へ動かし、刃先を上・表を正面へ向ける"""
    root = A.finish(); cy = (gy0 + gy1) / 2
    for c in root.children:
        c.data.transform(Matrix.Translation((0, -cy, 0)))
    return hero(root, math.pi / 2, 0)

# ====================== 参考画像から起こす剣（正面の輪郭・部位と側面の厚み） ======================
# blender/ref/gen.py が参考画像を色で 刃・金・宝石・握り に分け、正面の輪郭と側面の幅から各部位の厚みを決めたメッシュを書く
import numpy as _np
M['sw_steel_blue'] = get_mat('sw_steel_blue', (.45, .6, 1), .6, .12)
M['sw_gold'] = get_mat('sw_gold', (1, .78, .3), 1, .15)
M['sw_sapphire'] = get_mat('sw_sapphire', (.05, .2, .8), 0, 0)
M['sw_hone'] = get_mat('sw_hone', (1, 1, 1), 1, .05)
M['sw_red_steel'] = get_mat('sw_red_steel', (.6, .04, .05), 1, .1)
M['sw_grip_red'] = get_mat('sw_grip_red', (.55, .05, .05), 0, .5)
M['sw_black_steel'] = get_mat('sw_black_steel', (.03, .03, .04), 1, .1)
M['sw_grip_black'] = get_mat('sw_grip_black', (.03, .03, .03), 0, .5)
M['sw_glass'] = get_mat('sw_glass', (.92, .95, 1), 0, .02)
M['sw_grip_blue'] = get_mat('sw_grip_blue', (.15, .4, 1), 0, .35)

def honed_blade(A, prof, tip, m_hone, m_bevel, m_core, h=.9, ht=.14, be=.45, bt=.7, plain=0):
    """本物の刃の断面：刃先の細い研ぎ面（鋭い）→ 広い面取り → 中央の稜線の面。面ごとに素材を分ける"""
    rings = []
    for y, w, t in prof:
        f = .0015
        top = [(w, 0), (w * h, t * ht), (w * be, t * bt), (f, t), (-f, t), (-w * be, t * bt), (-w * h, t * ht)]
        S_ = top + [(-w, 0)] + [(x, -z) for x, z in top[::-1][:-1]][::-1][::-1]
        S_ = top + [(-w, 0), (-w * h, -t * ht), (-w * be, -t * bt), (-f, -t), (f, -t), (w * be, -t * bt), (w * h, -t * ht)]
        rings.append([(x, y, z) for x, z in S_])
    n = 14; cls = {0: 0, 6: 0, 7: 0, 13: 0, 1: 1, 5: 1, 8: 1, 12: 1}
    V = [v for r in rings for v in r]; F = {0: [], 1: [], 2: []}
    for k in range(len(rings) - 1):
        for i in range(n):
            a, b = k * n + i, k * n + (i + 1) % n; c = cls.get(i, 2)
            F[1 if (c == 2 and k < plain) else c].append((a, b, b + n, a + n))   # 付け根の延長部分は中央も鋼（赤い筋の長さは元のまま）
    ti = len(V); V.append((0, tip, 0)); last = (len(rings) - 1) * n
    for i in range(n):
        F[cls.get(i, 2)].append((last + i, last + (i + 1) % n, ti))
    F[1 if plain else 2].append(tuple(range(n - 1, -1, -1)))
    for c, m in ((0, m_hone), (1, m_bevel), (2, m_core)):
        ob = clean(mk(V, F[c], True), recalc=True)
        ob.data.set_sharp_from_angle(angle=math.radians(14))   # 長さ方向はなめらか、面の境目は鋭く
        A.add(ob, m)

def roof_plate(A, P, F, t, D, S, cx, r0, m_body, m_hone, h=.9, ht=.14, be=.45, bt=.7):
    """輪郭どおりの立体：縁は薄く鋭く、内側へ向かって刃と同じ角度で厚くなる（刃の肩用）。縁の細い帯は研いだ刃先の素材"""
    P = _np.asarray(P, float); F = _np.asarray(F, int)
    from collections import Counter
    ec = Counter(tuple(sorted((f[i], f[(i + 1) % 4]))) for f in F for i in range(4))
    bedges = [e for e, c in ec.items() if c == 1]
    bv = _np.unique(_np.array(bedges).ravel())
    XY = _np.c_[(P[:, 1] - cx) * S, -(P[:, 0] - r0) * S]
    w = D                                                  # D：つながる所の刃の半幅
    ytop = XY[:, 1].max()
    side = bv[XY[bv, 1] < ytop - .25 * w]                   # 刃へつながる上の縁は「縁」に数えない
    d = _np.sqrt(((XY[:, None, :] - XY[None, side, :]) ** 2).sum(-1)).min(1)
    # 以前と同じ立体感：縁から急に立ち上がる厚み
    Hold = t * (.06 + .94 * _np.minimum(1, d / (w * .55)) ** .9)
    # 刃へつながる所だけ、刃の断面の高さへなめらかに合わせる（段差なし）
    de = w - _np.abs(XY[:, 0])
    Hbl = t * _np.interp(de, [0, w * (1 - h), w * (1 - be), w], [0.02, ht, bt, 1.0], left=.02)
    sb = _np.clip(1 - (ytop - XY[:, 1]) / (w * .6), 0, 1) ** 1.5
    H = _np.minimum(Hold, (1 - sb) * Hold + sb * Hbl)
    n = len(P)
    V = [(x, y, h) for (x, y), h in zip(XY, H)] + [(x, y, -h) for (x, y), h in zip(XY, H)]
    body, edge = [], []
    for f in F:
        a, b, c, e = f
        q1 = (a, e, c, b); q2 = (a + n, b + n, c + n, e + n)
        (edge if d[f].max() < D * (1 - h) * 1.05 else body).extend([q1, q2])
    # 縁の側面（ごく細い）
    adj = {}
    for f in F:
        for i in range(4):
            adj.setdefault(tuple(sorted((f[i], f[(i + 1) % 4]))), (f[i], f[(i + 1) % 4]))
    for e in bedges:
        u, w = adj[e]; edge.append((u, u + n, w + n, w))
    for faces, m in ((body, m_body), (edge, m_hone)):
        if faces:
            ob = clean(mk(V, faces, True), recalc=True); ob.data.set_sharp_from_angle(angle=math.radians(35)); A.add(ob, m)

def gold_plate(P, F, t, bev, S, cx, r0):
    """平らな輪郭メッシュ（行・列）を厚さ 2t の板に。縁は面取り"""
    V = [((c - cx) * S, -(r - r0) * S, 0) for r, c in P]
    ob = mk(V, F.tolist(), False)
    bm = bmesh.new(); bm.from_mesh(ob.data)
    for f in bm.faces:
        if f.normal.z < 0: f.normal_flip()
    for v in bm.verts: v.co.z = -t * S
    ex = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
    for v in [e for e in ex['geom'] if isinstance(e, bmesh.types.BMVert)]: v.co.z = t * S
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    rim = [e for e in bm.edges if len(e.link_faces) == 2 and e.link_faces[0].normal.angle(e.link_faces[1].normal) > 1.0]
    bmesh.ops.bevel(bm, geom=rim + list({v for e in rim for v in e.verts}), offset=bev * t * S, segments=1, profile=.5, affect='EDGES', clamp_overlap=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data); bm.free(); set_smooth(ob.data, False)
    return ob

def _signed(g):
    x = g[:, 1]; y = -g[:, 0]
    return float((x * _np.roll(y, -1) - _np.roll(x, -1) * y).sum())

def ref_sword(name, npz, mats, grip_mat, wire='gold', turns=2.4, S=.00144, blade_t=.8, guard_down=160, blade_len=1.0, yaw=0.0, lean=0.0):
    D = _np.load(os.path.join(HERE, 'ref', npz), allow_pickle=True); cx = float(D['cx'])
    g0, g1, gr = [float(x) for x in D['grip5']]; r0 = (g0 + g1) / 2       # 握りの中心を原点に
    A = Acc(name)
    # 刃：行ごとの半幅と側面の厚みでロフト（刃先の面取り＝白、中の面＝青）
    B = D['blade']; prof = []
    fl = D['flare']; fr = float(fl[3]) if len(fl) else 1e9
    for r, w, t in B[::-1]:
        if r > fr + 8: continue                            # 肩より下は板で作る
        if w * S < .012: break
        prof.append((-(r - r0) * S, w * S, max(.012, blade_t * t * S)))
    tip = -(float(D['tip']) - r0) * S
    if len(prof) > 12:                                     # 幅と厚みをなめらかな曲線に当てはめる（光がでこぼこに映らないように）
        Y = _np.array([p[0] for p in prof]); Wv = _np.array([p[1] for p in prof]); Tv = _np.array([p[2] for p in prof])
        ytip = Y.max(); u = (Y - Y.min()) / (ytip - Y.min())
        body = u < .8                                      # 刃先の手前までは低次の多項式、刃先はまっすぐ細まる
        cw = _np.polyfit(u[body], Wv[body], 3); ct = _np.polyfit(u, Tv, 2)
        w80 = float(_np.polyval(cw, .8))
        n = 40; uu = _np.linspace(0, .8, n)
        prof = [(float(Y.min() + x * (ytip - Y.min())), float(_np.polyval(cw, x)), float(_np.polyval(ct, x))) for x in uu]
        # 0.8 から先：幅は刃先の手前の行（実測）へ直線で、厚みも細く
        ut = u[~body]
        if len(ut):
            wl = _np.linspace(w80, float(_np.interp(ut.max(), u, Wv)), 6)
            for x, w in zip(_np.linspace(.8, ut.max(), 6)[1:], wl[1:]):
                prof.append((float(Y.min() + x * (ytip - Y.min())), float(w), float(_np.polyval(ct, x))))
    if blade_len != 1.0:                                   # 刃（肩より上）だけを長く伸ばす
        yb = -(fr - r0) * S
        prof = [(yb + (y - yb) * blade_len if y > yb else y, w, t) for y, w, t in prof]
        tip = yb + (tip - yb) * blade_len
    if len(fl):                                            # 刃を付け根の下まで同じ幅で伸ばす（赤い筋が途切れない）
        fl_w, fl_t = prof[0][1], prof[0][2]
        ybot = -(float(_np.asarray(fl[0])[:, 0].max()) - r0) * S
        prof = [(ybot, fl_w, fl_t)] + prof
    honed_blade(A, prof, tip, mats.get('hone', mats['blade']), mats['blade'], mats['blade_blue'], plain=1 if len(fl) else 0)
    if len(fl):                                            # 刃の肩：刃と同じ断面の折れ線で、輪郭どおりに
        roof_plate(A, fl[0], fl[1], fl_t, fl_w, S, cx, r0, mats['blade'], mats.get('hone', mats['blade']))
    # 金：一体の立体（側面の厚み・面取り・彫り）
    V = D['gold_V']; P = _np.c_[(V[:, 1] - cx) * S, -(V[:, 0] - r0) * S, V[:, 2] * S]
    og = mk(P.tolist(), D['gold_F'].tolist(), True); clean(og, recalc=True)
    dm = og.modifiers.new('d', 'DECIMATE'); dm.ratio = .4            # 面数を減らす（形は保つ）
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(og.evaluated_get(dg))
    og.modifiers.clear(); og.data = me
    og.data.set_sharp_from_angle(angle=math.radians(40))
    A.add(og, mats['gold'])
    # 宝石：参考画像の輪郭からカットした石（表裏）。金の台の上に座る
    for g in D['gems']:
        g = _np.asarray(g, float)
        if _signed(g) < 0: g = g[::-1]
        o = [((c - cx) * S, -(r - r0) * S) for r, c, _ in g]
        both(A, lambda o=o: facet_gem(o, .8, .3, .4), mats['gem'], float(g[0, 2]) * S)
    y0 = -(g0 - r0) * S + .012; y1 = -(g1 - r0) * S - .012
    grip(A, y0, y1, gr * S, grip_mat, wire=wire, turns=turns)
    collar(A, y0 - (y0 - y1) * .16, gr * S * .78, mats['gold'], .012)
    root = A.finish()
    # 最初の向き：刃の軸まわりに少し回し（yaw）、画面の中で斜めに倒す（lean）
    root.matrix_basis = Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Rotation(lean, 4, 'Z') @ Matrix.Rotation(yaw, 4, 'Y')
    return root

# ====================== 1. 水晶の剣 ======================
def sword_crystal():
    return ref_sword('sword_crystal', 's1.npz', {'blade': 'sw_glass', 'hone': 'sw_hone', 'blade_blue': 'sw_red_steel', 'gold': 'sw_gold', 'gem': 'sw_sapphire'},
                     'sw_grip_red', wire='sw_gold', blade_len=1.55, yaw=-.4, lean=-.7)

def line_inlay(A, pts, w, t, z, mat):
    """刃の平地に沿う細い筋（表裏）"""
    both(A, lambda: facet_loft(pts, [w] * (len(pts) - 1) + [0], [t] * (len(pts) - 1) + [0]), mat, z)

def leaf(A, base, ang, L, W, mat='sw_leaf', z=.0, curl=.15):
    """葉：先がとがり、ゆるく反る。厚みと面取りのある板に、中央の葉脈"""
    a = math.radians(ang); d = Vector((math.cos(a), math.sin(a))); nrm = Vector((-d.y, d.x)); b = Vector(base)
    up, lo, mid = [], [], []
    for i in range(13):
        t = i / 12; c = b + d * L * t + nrm * L * curl * t * t
        w = W * math.sin(math.pi * min(t * 1.08, 1)) ** .75
        up.append(tuple(c + nrm * w * .5)); lo.append(tuple(c - nrm * w * .5)); mid.append((c.x, c.y, z + .014))
    A.add(plate(lo + up[::-1][1:-1], .008, .006, Matrix.Translation((0, 0, z))), mat)
    A.add(tube(mid[:11], .005, bres=1), mat)

def feather_wing(A, sx, base, angs, mat='sw_feather'):
    """羽根を重ねた翼（外へ広がり先が上へ反る）"""
    for k, (ang, L, W, bend) in enumerate(angs):
        o, C = curved_feather(L, W, bend); R2 = Matrix.Rotation(math.radians(ang), 2)
        b = Vector(base) + Vector((0, -k * .03))
        o = [tuple(b + R2 @ Vector(q)) for q in o]; C = [b + R2 @ c for c in C]
        if sx < 0:
            o = [(-x, y) for x, y in o][::-1]; C = [Vector((-c.x, c.y)) for c in C]
        z = .03 - k * .018
        A.add(plate(o, .02, .01, Matrix.Translation((0, 0, z))), mat)
        A.add(tube([(c.x, c.y, z + .024) for c in C[1:12]], .006, bres=1), mat)

# ====================== 2. 氷晶の剣 ======================
def sword_ice():
    A = Acc('sword_ice')
    blade(A, [(.02, .125, .05), (.17, .115, .05), (.2, .165, .05), (.36, .14, .05), (.39, .19, .05), (.6, .165, .05), (.63, .205, .05),
              (.88, .18, .049), (.91, .2, .048), (1.1, .16, .046), (1.2, .13, .042)], 1.5, 'sw_ice', 'sw_ice_edge', be=.42, bt=.62)
    gem_set(A, rh(0, -.02, .095, .14, .16), 'sapphire_light', .045, .028, 'sw_ice_edge')
    shard(A, (0, .12), (0, 1), .14, .05, 'sw_ice_edge')
    shard(A, (0, -.17), (0, -1), .12, .05, 'sw_ice_edge')
    for sx in (1, -1):
        for d, L, w in (((1, .02), .4, .085), ((1, .7), .3, .075), ((1, -.6), .27, .07), ((.35, 1), .22, .06), ((.4, -1), .2, .06)):
            shard(A, (sx * .1, -.02), (sx * d[0], d[1]), L, w, 'sw_ice')
        for d, L, w in (((1, .1), .18, .06), ((.5, 1), .16, .05), ((.5, -1), .15, .05), ((1, .9), .12, .04), ((1, -.8), .12, .04)):
            shard(A, (sx * .4, -.01), (sx * d[0], d[1]), L, w, 'sw_ice_edge')
    collar(A, -.16, .07, 'sw_ice_edge')
    grip(A, -.19, -.57, .068, 'grip_ice', turns=3)
    pommel(A, -.6, 'sapphire_light', 'sw_ice_edge')
    return finish_sword(A, -.19, -.57)

# ====================== 3. 宵闇の剣 ======================
def sword_shadow():
    A = Acc('sword_shadow')
    blade(A, [(.03, .1, .046), (.2, .1, .046), (.36, .135, .046), (.56, .18, .046), (.8, .208, .045), (1.0, .214, .044), (1.12, .2, .042), (1.22, .15, .04)], 1.52,
          'sw_shadow', 'sw_shadow_edge', be=.5, bt=.62, flat=.16)
    line_inlay(A, [(0, .08), (0, .4), (0, .8), (0, 1.22)], .013, .008, .046, 'sw_glow')
    for y in (.45, .9):
        both(A, lambda y=y: rhomb((0, y, 0), .028, .05, .012), 'sw_glow', .046)
    gem_set(A, rh(0, -.02, .1, .15, .17), 'amethyst_big', .045, .028, 'sw_dark')
    horn(A, [(0, .15), (0, .2), (0, .26)], .04, .045, 'sw_dark')
    horn(A, [(0, -.21), (0, -.25), (0, -.3)], .035, .04, 'sw_dark')
    for sx in (1, -1):
        horn(A, arc((sx * .1, 0), (sx * .44, -.24), sx * -.13, 10), .12, .075, 'sw_dark')       # 大きく下へ反る鎌の腕
        horn(A, arc((sx * .14, -.08), (sx * .22, -.22), sx * .03, 6), .035, .04, 'sw_dark')
        horn(A, arc((sx * .12, .05), (sx * .2, .17), sx * -.02, 5), .03, .036, 'sw_dark')
        horn(A, arc((sx * .3, -.05), (sx * .33, .06), sx * -.01, 4), .026, .03, 'sw_dark')
    collar(A, -.17, .07, 'sw_dark')
    grip(A, -.2, -.57, .066, 'grip_dark', wire='sw_shadow_edge', turns=3)
    pommel(A, -.6, 'amethyst_big', 'sw_dark')
    return finish_sword(A, -.2, -.57)

# ====================== 4. 紅蓮の剣 ======================
def sword_flame():
    A = Acc('sword_flame')
    prof = []
    for i in range(56):
        y = .03 + i * .02
        u = ((y - .08) / .2) % 1.0
        lick = (u / .8) ** 1.6 if u < .8 else (1 - u) / .2          # ゆっくりふくらみ、上で鋭く切れる炎
        w = .145 + .05 * lick * min(1, (y - .03) / .15)
        w *= 1 - max(0, (y - 1.05) / .2) * .35
        prof.append((y, w, .046, .04))
    blade(A, prof, 1.55, 'sw_flame', 'sw_flame_edge', be=.48, bt=.62)
    gem_set(A, rh(0, -.02, .095, .14, .16), 'ruby_big', .045, .028)
    horn(A, [(0, .15), (0, .2), (0, .25)], .04, .045)
    horn(A, [(0, -.2), (0, -.25), (0, -.3)], .035, .04)
    for sx in (1, -1):
        horn(A, arc((sx * .1, -.03), (sx * .42, .16), sx * .14, 10), .11, .07)               # 上へ反る三日月の角
        horn(A, arc((sx * .14, -.08), (sx * .3, -.2), sx * .05, 6), .04, .045)
        horn(A, arc((sx * .25, -.05), (sx * .27, -.16), sx * .02, 4), .025, .03)
        horn(A, arc((sx * .12, .04), (sx * .19, .16), sx * -.02, 5), .03, .036)
    collar(A, -.16, .07)
    grip(A, -.19, -.57, .068, 'grip_red', turns=3)
    pommel(A, -.6, 'ruby_big')
    return finish_sword(A, -.19, -.57)

# ====================== 5. 天翼の剣 ======================
def sword_angel():
    A = Acc('sword_angel')
    blade(A, [(.02, .2, .046), (.1, .19, .046), (.2, .16, .045), (.5, .152, .044), (.95, .146, .042), (1.2, .14, .04)], 1.48,
          'sw_steel', 'sw_steel_edge', be=.62, bt=.6, flat=.32)
    fl = [(.026, .55), (.026, 1.12), (0, 1.2), (-.026, 1.12), (-.026, .55), (0, .5)]
    both(A, lambda: plate(fl, .006, .003, Matrix.Identity(4)), 'sw_fuller', .046)
    both(A, lambda: tube([(x, y, 0) for x, y in fl + fl[:1]], .007, bres=1), 'gold', .05)
    both(A, lambda: rhomb((0, 1.26, 0), .022, .04, .01), 'gold', .046)
    for sx in (1, -1):
        A.add(facet_loft([(sx * .18, .0), (sx * .14, .12), (sx * .09, .26), (sx * .04, .4), (0, .52)], [.04, .036, .03, .024, 0], [.06, .058, .056, .054, .05]), 'gold')
    blue = dense([(.07, .05), (.055, .18), (.03, .3), (0, .4), (-.03, .3), (-.055, .18), (-.07, .05), (0, .03)], 3)
    both(A, lambda: xf(facet_gem(blue, .22, .02, .4), Matrix.Diagonal((1, 1, .8, 1))), 'sapphire_big', .046)
    gem_set(A, rh(0, -.02, .095, .14, .16), 'sapphire_big', .045, .028)
    horn(A, [(0, -.2), (0, -.25), (0, -.3)], .035, .04)
    for sx in (1, -1):
        A.add(facet_loft([(sx * .1, -.03), (sx * .2, -.04), (sx * .27, -.05)], [.06, .05, 0], [.055, .05, 0]), 'gold')
        horn(A, arc((sx * .14, -.08), (sx * .2, -.2), sx * .02, 5), .028, .034)
        feather_wing(A, sx, (.12, .02), [(20, .34, .13, .3), (2, .37, .13, .26), (-16, .34, .12, .22), (-34, .27, .1, .18)])
    collar(A, -.16, .07)
    grip(A, -.19, -.57, .068, 'grip_blue', wire='gold', turns=3)
    pommel(A, -.6, 'sapphire_big')
    return finish_sword(A, -.19, -.57)

# ====================== 6. 若葉の剣 ======================
def sword_leaf():
    A = Acc('sword_leaf')
    blade(A, [(.03, .13, .05), (.15, .122, .05), (.3, .15, .05), (.5, .198, .05), (.75, .215, .049), (.95, .2, .047), (1.1, .16, .044), (1.2, .12, .04)], 1.52,
          'sw_leaf_blade', 'sw_leaf_edge', be=.52, bt=.62)
    horn(A, [(0, .1), (0, .22), (0, .34)], .045, .055)
    gem_set(A, rh(0, -.02, .095, .14, .16), 'emerald_big', .045, .028)
    horn(A, [(0, -.2), (0, -.25), (0, -.3)], .035, .04)
    for sx in (1, -1):
        A.add(facet_loft([(sx * .1, -.03), (sx * .17, -.05), (sx * .22, -.05)], [.06, .05, 0], [.055, .05, 0]), 'gold')
        horn(A, arc((sx * .12, -.06), (sx * .24, -.2), sx * .05, 6), .036, .04)
        horn(A, arc((sx * .12, .02), (sx * .2, .13), sx * -.02, 5), .03, .036)
        for base, ang, L, W, z in (((.14, -.02), -20, .3, .14, .05), ((.13, .04), 35, .24, .12, .07), ((.1, .14), 70, .18, .09, .06),
                                   ((.14, -.06), -55, .2, .1, -.04)):
            a_ = ang if sx > 0 else 180 - ang
            leaf(A, (sx * base[0], base[1]), a_, L, W, z=z, curl=.12 * sx if ang > 0 else -.12 * sx)
    collar(A, -.16, .07)
    grip(A, -.19, -.57, .068, 'grip_olive', turns=3)
    pommel(A, -.6, 'emerald_big')
    return finish_sword(A, -.19, -.57)

# ====================== 7. 王家の剣 ======================
def sword_royal():
    A = Acc('sword_royal')
    blade(A, [(.02, .17, .046), (.12, .168, .046), (.3, .162, .045), (.8, .158, .044), (1.18, .152, .042)], 1.46,
          'sw_steel', 'sw_steel_edge', be=.66, bt=.6, flat=.4)
    fl = [(.048, .3), (.048, 1.14), (0, 1.24), (-.048, 1.14), (-.048, .3)]
    both(A, lambda: plate(fl, .006, .003, Matrix.Identity(4)), 'sw_fuller', .046)
    both(A, lambda: tube([(x, y, 0) for x, y in fl + fl[:1]], .009, bres=1), 'gold', .05)
    both(A, lambda: rhomb((0, .52, 0), .03, .08, .012), 'gold', .048)
    # 王冠：鍔の上に、宝石をはめた帯と 5 本の先（先に金の玉）
    cr = [(.17, .1), (.2, .3), (.13, .2), (.075, .31), (.035, .22), (0, .34), (-.035, .22), (-.075, .31), (-.13, .2), (-.2, .3), (-.17, .1)]
    A.add(plate(cr, .05, .012, Matrix.Identity(4)), 'gold')
    A.add(beads([(x, y + .02, 0) for x, y in ((.2, .3), (.075, .31), (0, .34), (-.075, .31), (-.2, .3))], .024, 12, 8), 'gold')
    for x, m in ((-.1, 'ruby_big'), (0, 'sapphire_big'), (.1, 'ruby_big')):
        both(A, lambda x=x: rhomb((x, .14, 0), .022, .026, .014), m, .058)
    A.add(xf(lathe([(.0005, .1), (.19, .1), (.2, .115), (.19, .13), (.0005, .13)], 4), Matrix.Diagonal((1, 1, .3, 1)) @ RY), 'gold')
    gem_set(A, rh(0, -.04, .1, .13, .16), 'sapphire_big', .045, .028)
    horn(A, [(0, -.22), (0, -.27), (0, -.32)], .035, .04)
    for sx in (1, -1):
        wing = [(sx * .1, .02), (sx * .28, .03), (sx * .46, .12), (sx * .38, -.02), (sx * .27, -.08), (sx * .12, -.1)]
        if sx < 0: wing = wing[::-1]
        A.add(plate(wing, .045, .014, Matrix.Identity(4)), 'gold')
        horn(A, arc((sx * .2, -.08), (sx * .25, -.2), sx * .02, 5), .028, .034)
    collar(A, -.17, .07)
    grip(A, -.2, -.57, .068, 'grip_blue', wire='gold', turns=2.5)
    collar(A, -.385, .046, h=.02)
    pommel(A, -.6, 'sapphire_big')
    return finish_sword(A, -.2, -.57)

# ====================== 8. 深淵の剣 ======================
def sword_abyss():
    A = Acc('sword_abyss')
    blade(A, [(.03, .095, .046), (.16, .098, .046), (.3, .125, .046), (.5, .172, .046), (.75, .202, .045), (1.0, .208, .044), (1.13, .19, .042)], 1.46,
          'sw_shadow', 'sw_shadow_edge', be=.5, bt=.62, flat=.18)
    crack = [(0, .1), (.012, .25), (-.01, .38), (.014, .52), (-.008, .66), (.01, .8), (-.006, .95), (0, 1.12)]
    line_inlay(A, crack, .011, .008, .046, 'sw_glow')
    for y, sx in ((.32, 1), (.6, -1), (.86, 1)):
        line_inlay(A, [(0, y), (sx * .035, y + .05), (sx * .05, y + .11)], .007, .006, .046, 'sw_glow')
    gem_set(A, rh(0, -.03, .115, .16, .18), 'amethyst_big', .05, .03, 'sw_dark')
    horn(A, [(0, -.23), (0, -.28), (0, -.33)], .035, .04, 'sw_dark')
    for sx in (1, -1):
        horn(A, arc((sx * .1, .02), (sx * .42, -.14), sx * .08, 10), .12, .075, 'sw_dark')        # 外へ広がり先が下がるこうもりの翼
        horn(A, arc((sx * .3, -.06), (sx * .34, -.22), sx * -.03, 5), .04, .04, 'sw_dark')
        horn(A, arc((sx * .2, -.08), (sx * .22, -.2), sx * -.02, 4), .03, .034, 'sw_dark')
        horn(A, arc((sx * .12, .06), (sx * .17, .18), sx * -.02, 5), .03, .036, 'sw_dark')
    collar(A, -.17, .07, 'sw_dark')
    grip(A, -.2, -.57, .066, 'grip_purple', turns=3)
    pommel(A, -.6, 'amethyst_big', 'sw_dark')
    return finish_sword(A, -.2, -.57)

# ====================== 9. 光輝の剣 ======================
def sword_light():
    A = Acc('sword_light')
    blade(A, [(.02, .16, .046), (.15, .168, .046), (.4, .175, .046), (.8, .17, .045), (1.08, .16, .043), (1.2, .13, .04)], 1.52,
          'sw_steel', 'sw_steel_edge', be=.5, bt=.6)
    both(A, lambda: facet_loft([(0, .02), (0, .08), (0, .22), (0, .45), (0, .84)], [.03, .09, .075, .045, 0], [.02, .04, .036, .028, 0]), 'gold', .04)
    gem_set(A, rh(0, -.02, .1, .14, .16), 'sapphire_light', .045, .03)
    for sx in (1, -1):
        A.add(facet_loft([(sx * .1, -.02), (sx * .25, -.02), (sx * .36, -.02), (sx * .47, -.02)], [.08, .055, .035, 0], [.06, .05, .04, 0]), 'gold')
        for d, L, w, z in (((.55, 1), .3, .06, -.03), ((.95, .55), .26, .05, -.04)):
            shard(A, (sx * .1, .0), (sx * d[0], d[1]), L, w, 'sw_feather')
    A.add(facet_loft([(0, -.18), (0, -.26), (0, -.34)], [.07, .045, 0], [.06, .045, 0]), 'gold')
    collar(A, -.16, .07)
    grip(A, -.19, -.57, .068, 'grip_white', turns=3)
    pommel(A, -.6, 'sapphire_light')
    return finish_sword(A, -.19, -.57)

# ====================== 10. 黒鉄の大剣 ======================
def sword_iron():
    A = Acc('sword_iron')
    blade(A, [(.03, .28, .056), (.1, .295, .056), (.5, .298, .056), (1.0, .298, .055), (1.24, .295, .054)], 1.46,
          'sw_iron', 'sw_iron_edge', be=.66, bt=.75, flat=.5)
    line_inlay(A, [(0, .1), (0, .5), (0, .9), (0, 1.06)], .035, .03, .056, 'gold')
    for y, h in ((.98, .12), (.62, .09), (.3, .08)):
        both(A, lambda y=y, h=h: facet_loft([(0, y - h), (0, y), (0, y + h)], [0, .085, 0], [.02, .045, .02]), 'gold', .054)
    both(A, lambda: rhomb((0, .98, 0), .026, .05, .02), 'ruby_big', .08)
    gem_set(A, rh(0, -.02, .095, .12, .14), 'ruby_big', .045, .028)
    horn(A, [(0, -.18), (0, -.24), (0, -.3)], .04, .045)
    for sx in (1, -1):
        A.add(facet_loft([(sx * .1, -.02), (sx * .22, -.02), (sx * .32, -.02)], [.06, .055, .055], [.06, .055, .055]), 'gold')
        cross = [(sx * .3, .05), (sx * .36, .05), (sx * .36, .02), (sx * .42, -.02), (sx * .36, -.06), (sx * .36, -.09), (sx * .3, -.09)]
        if sx < 0: cross = cross[::-1]
        A.add(plate(cross, .05, .012, Matrix.Identity(4)), 'gold')
        horn(A, [(sx * .33, .05), (sx * .33, .1), (sx * .33, .14)], .025, .03)
        horn(A, [(sx * .33, -.09), (sx * .33, -.14), (sx * .33, -.18)], .025, .03)
    collar(A, -.17, .074)
    grip(A, -.2, -.57, .072, 'grip_red', turns=3)
    pommel(A, -.6, 'ruby_big')
    return finish_sword(A, -.2, -.57)

WAVE8 = {'sword_crystal': sword_crystal, 'sword_ice': sword_ice, 'sword_shadow': sword_shadow, 'sword_flame': sword_flame,
         'sword_angel': sword_angel, 'sword_leaf': sword_leaf, 'sword_royal': sword_royal, 'sword_abyss': sword_abyss,
         'sword_light': sword_light, 'sword_iron': sword_iron}
