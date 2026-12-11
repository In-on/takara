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
def nd_g1(x, sg):
    """1次元のガウスぼかし（端は端の値で埋める）"""
    k = int(3 * sg); g = _np.exp(-_np.arange(-k, k + 1) ** 2 / (2 * sg * sg)); g /= g.sum()
    return _np.convolve(_np.pad(x, k, mode='edge'), g, 'valid')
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

def _smooth_ring(S_, it=2):
    """輪の高さを隣どうしでならす（刃先の点 z=0 はそのまま）"""
    Z = [z for _, z in S_]; n = len(Z)
    for _ in range(it):
        Z = [Z[i] if Z[i] == 0 else (Z[i - 1] if Z[i - 1] != 0 else Z[i]) * .25 + Z[i] * .5 + (Z[(i + 1) % n] if Z[(i + 1) % n] != 0 else Z[i]) * .25 for i in range(n)]
    return [(x, z) for (x, _), z in zip(S_, Z)]

def _core_ramp(S_, W_, core, SUB, D):
    """赤い筋のふちの横の銀の点を、距離 D の中で筋のふちの高さへなめらかに寄せる（W_ も同じだけ弱める）"""
    edges = [2 * SUB, 5 * SUB, 9 * SUB, 12 * SUB]
    out = list(S_); W2 = list(W_) if len(W_) == len(S_) else [0] * len(S_)
    for p_, (x, z) in enumerate(S_):
        if z == 0 or core(p_): continue
        e = [q for q in edges if (S_[q][0] > 0) == (x > 0) and (S_[q][1] > 0) == (z > 0)]
        if not e: continue
        ex, ez = S_[e[0]]
        u = min(1.0, max(0.0, (abs(x) - abs(ex)) / D)); b = 1 - u * u * (3 - 2 * u)
        out[p_] = (x, z + (ez - z) * b); W2[p_] *= (1 - b)
    return out, W2

def honed_blade(A, prof, tip, m_hone, m_bevel, m_core, h=.9, ht=.14, be=.45, bt=.7, sharp=14, one=None):
    """本物の刃の断面：刃先の細い研ぎ面（鋭い）→ 広い面取り → 中央の稜線の面。面ごとに素材を分ける"""
    # one=(zfun, core_start, yj, wj, tj, Lb)：根元の銀の板も同じ輪で作る（板の行の高さは zfun）。刃の付け根の断面は板の上の行と同じにし、Lb かけて本来の刃の断面へ
    SUB = 6 if one else 1
    rings = []; RW = []                                    # RW：点ごとの「盛り上がった線」の強さ（強いところは光る研ぎ面の素材にする）
    for y, w, t in prof:
        f = .0015
        top = [(w, 0), (w * h, t * ht), (w * be, t * bt), (f, t), (-f, t), (-w * be, t * bt), (-w * h, t * ht)]
        S_ = top + [(-w, 0)] + [(x, -z) for x, z in top[::-1][:-1]][::-1][::-1]
        S_ = top + [(-w, 0), (-w * h, -t * ht), (-w * be, -t * bt), (-f, -t), (f, -t), (w * be, -t * bt), (w * h, -t * ht)]
        W_ = []
        if one and len(rings) < one[1]:                    # 板の行：赤い筋は付け根の行と同じ幅・同じ高さのまま根元まで伸ばす
            wj_, tj_ = one[3], one[4]                      # 刃の付け根の断面をそのまま鍔まで：刃先の研ぎ面は同じ幅、広いところは面取りの面が外へ広がる
            k_w = min(1.0, w / wj_); bx = wj_ * be * k_w; hx = max(bx + 1e-4, w - wj_ * (1 - h) * k_w)
            top = [(w, 0), (hx, tj_ * ht), (bx, tj_ * bt), (f, tj_), (-f, tj_), (-bx, tj_ * bt), (-hx, tj_ * ht)]
            S_ = top + [(-w, 0), (-hx, -tj_ * ht), (-bx, -tj_ * bt), (-f, -tj_), (f, -tj_), (bx, -tj_ * bt), (hx, -tj_ * ht)]
        if one:
            zfun, cs, yj, wj, tj, Lb = one
            core = lambda p_: (p_ // SUB) in (2, 3, 4, 9, 10, 11) or p_ in (5 * SUB, 12 * SUB)   # 赤い筋の点
            S_ = [(S_[i][0] + (S_[(i + 1) % 14][0] - S_[i][0]) * j / SUB, S_[i][1] + (S_[(i + 1) % 14][1] - S_[i][1]) * j / SUB)
                  for i in range(14) for j in range(SUB)]
            sg = lambda z: 1 if z > 0 else -1
            if len(rings) < cs:                            # 板の行：最初の板と同じ盛り上がり（くぼみも盛り上がりもそのまま）
                W_ = [0] * len(S_)                         # 盛り上がりもくぼみも付けない（刃の面がそのまま鍔まで続く）
                k_ = zfun.sink(y); S_ = [(x, z * k_) for x, z in S_]           # 鍔の金に入るところは薄くして金の下へ（金が途切れないように）
            else:                                          # 刃の行：付け根は板のいちばん上の行と同じ断面、上へなめらかに本来の刃へ
                mix = 0                                    # 刃もくぼませない（板の上の行が付け根の断面と同じなので、そのままつながる）
                if mix > 0:
                    zj = _smooth_ring([(x, sg(z) * zfun(x / w * wj, yj) * t / tj if z != 0 else 0) for x, z in S_])
                    W_ = [0 if (z == 0 or core(p_)) else zfun.g(x / w * wj, yj) * mix for p_, (x, z) in enumerate(S_)]
                    zj = [S_[p_] if core(p_) else q for p_, q in enumerate(zj)]
                    zj, W_ = _core_ramp(zj, W_, core, SUB, w * .3)
                    S_ = [(x, z if (z == 0 or core(p_)) else z + (q - z) * mix) for p_, ((x, z), (_, q)) in enumerate(zip(S_, zj))]
        RW.append(W_ if len(W_) == len(S_) else [0] * len(S_))
        rings.append([(x, y, z) for x, z in S_])
    n = 14 * SUB; cls0 = {0: 0, 6: 0, 7: 0, 13: 0, 1: 1, 5: 1, 8: 1, 12: 1}
    cls = {i: cls0.get(i // SUB, 2) for i in range(n)}
    cs_ = one[1] if one else 0
    V = [v for r in rings for v in r]; F = {0: [], 1: [], 2: []}
    for k in range(len(rings) - 1):
        for i in range(n):
            c_ = cls.get(i, 2)
            if c_ == 1 and one and (RW[k][i] + RW[k][(i + 1) % n] + RW[k + 1][i] + RW[k + 1][(i + 1) % n]) / 4 > .45: c_ = 0   # 盛り上がった線は光る素材
            a, b = k * n + i, k * n + (i + 1) % n; F[c_].append((a, b, b + n, a + n))
    ti = len(V); V.append((0, tip, 0)); last = (len(rings) - 1) * n
    for i in range(n):
        F[cls.get(i, 2)].append((last + i, last + (i + 1) % n, ti))
    F[1].append(tuple(range(n - 1, -1, -1))) if cs_ else F[2].append(tuple(range(n - 1, -1, -1)))
    for c, m in ((0, m_hone), (1, m_bevel), (2, m_core)):
        ob = clean(mk(V, F[c], True), recalc=True)
        ob.data.set_sharp_from_angle(angle=math.radians(sharp))   # 長さ方向はなめらか、面の境目は鋭く（中央の稜線が途中から急に鋭くならないよう、剣によって角度を下げる）
        A.add(ob, m)

def roof_plate(A, P, F, t, D, S, cx, r0, m_body, m_hone, te=.06, hone=.22):
    """輪郭どおりの立体：縁は薄く鋭く、内側へ向かって刃と同じ角度で厚くなる（刃の肩用）。縁の細い帯は研いだ刃先の素材"""
    P = _np.asarray(P, float); F = _np.asarray(F, int)
    from collections import Counter
    ec = Counter(tuple(sorted((f[i], f[(i + 1) % 4]))) for f in F for i in range(4))
    bedges = [e for e, c in ec.items() if c == 1]
    bv = _np.unique(_np.array(bedges).ravel())
    XY = _np.c_[(P[:, 1] - cx) * S, -(P[:, 0] - r0) * S]
    d = _np.sqrt(((XY[:, None, :] - XY[None, bv, :]) ** 2).sum(-1)).min(1)
    H = t * (te + (1 - te) * _np.minimum(1, d / D) ** .9)
    n = len(P)
    V = [(x, y, h) for (x, y), h in zip(XY, H)] + [(x, y, -h) for (x, y), h in zip(XY, H)]
    body, edge = [], []
    for f in F:
        a, b, c, e = f
        q1 = (a, e, c, b); q2 = (a + n, b + n, c + n, e + n)
        (edge if d[f].max() < D * hone else body).extend([q1, q2])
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

def ref_sword(name, npz, mats, grip_mat, wire='gold', turns=2.4, S=.00144, blade_t=.8, guard_down=160, blade_len=1.0, yaw=0.0, lean=0.0, smooth='poly', blade_npz=None):
    D = _np.load(os.path.join(HERE, 'ref', npz), allow_pickle=True); cx = float(D['cx']); _capw = None
    g0, g1, gr = [float(x) for x in D['grip5']]; r0 = (g0 + g1) / 2       # 握りの中心を原点に
    A = Acc(name)
    # 刃：行ごとの半幅と側面の厚みでロフト（刃先の面取り＝白、中の面＝青）
    B = D['blade']; prof = []; tip_r = float(D['tip'])
    if blade_npz:                                          # 別の剣の刃の形を使う（鍔の始まりをそろえて置く）
        D2 = _np.load(os.path.join(HERE, 'ref', blade_npz), allow_pickle=True); off = float(D['be']) - float(D2['be'])
        B = _np.array(D2['blade'], float); B[:, 0] += off; tip_r = float(D2['tip']) + off
        last = B[-1].copy(); last[0] += 22 * 4; last[1] *= .55     # 付け根を鍔の中まで差し込む（浮かないように）。鍔の中で細くして、鍔の丸い穴からのぞかないように
        B = _np.vstack([B, last])
        be_ = float(D['be']); wcap = 112.0; wtop = float(B[:, 1].max())   # 鍔の上の真ん中（幅 ±128）に入るまでに刃をすぼめる（左右が鍔のすき間からはみ出ないように）
        def _capw(r):
            u = min(1.0, max(0.0, (r - (be_ - 100)) / 96)); u = u * u * (3 - 2 * u)   # 長い距離でなだらかに広げる（刃の最初が急に横へ広がらないように）
            return 1e9 if u <= 0 else wtop * (1 - u) + wcap * u
    fl = D['flare']; fr = float(fl[3]) if len(fl) else 1e9
    one = name == 'sword_crystal' and len(fl)              # 水晶の剣：根元の銀の板を別の部品にせず、刃と一つの形でつなげる
    sh = []
    for r, w, t in B[::-1]:
        if r > fr + 8:                                     # 肩より下は板で作る（一つにつなげる剣は、板の行として残す）
            if one: sh.append((-(r - r0) * S, w * S))
            continue
        if w * S < .012: break
        prof.append((-(r - r0) * S, w * S, max(.012, blade_t * t * S)))
    tip = -(tip_r - r0) * S
    if smooth == 'soft' and len(prof) > 12:                # 大きな形（くびれ・ふくらみ）は残し、細かい波は消す：幅は強めにならし、厚みはなめらかな曲線に（水晶の剣のようなきれいな面）
        Y = _np.array([p[0] for p in prof]); Tv = _np.array([p[2] for p in prof])
        Wv = nd_g1(nd_g1(_np.array([p[1] for p in prof]), 6), 4)
        u = (Y - Y.min()) / (Y.max() - Y.min()); ct = _np.polyfit(u, Tv, 2)
        prof = [(p[0], float(w), float(_np.polyval(ct, x))) for p, w, x in zip(prof, Wv, u)]
    elif smooth == 'gauss' and len(prof) > 12:             # 波打つ・ふくらむ刃は形を残してなめらかに
        Wv = nd_g1(_np.array([p[1] for p in prof]), 2.5); Tv = nd_g1(_np.array([p[2] for p in prof]), 4)
        prof = [(p[0], float(w), float(t)) for p, w, t in zip(prof, Wv, Tv)]
    elif len(prof) > 12:                                   # 幅と厚みをなめらかな曲線に当てはめる（光がでこぼこに映らないように）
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
    if _capw:                                              # なめらかにした後で、鍔の手前の幅をすぼめる
        prof = [(y, min(w, _capw(r0 - y / S) * S), t) for y, w, t in prof]
    stretch = None
    if blade_len != 1.0 and not len(fl):                   # 肩のない剣：鍔より上（刃と、刃の上の金の筋）を伸ばす
        yb = -(float(D['be']) - r0) * S
        stretch = lambda y: yb + (y - yb) * blade_len if y > yb else y
        prof = [(stretch(y), w, t) for y, w, t in prof]; tip = stretch(tip)
    elif blade_len != 1.0:                                 # 刃（肩より上）だけを長く伸ばす
        yb = -(fr - r0) * S
        prof = [(yb + (y - yb) * blade_len if y > yb else y, w, t) for y, w, t in prof]
        tip = yb + (tip - yb) * blade_len
    if one and len(prof) > 40:                             # 水晶の剣：切っ先（細まり始めから先端まで）は幅も厚みも一直線に細める（先端で折れて見えないように）
        yk, wk, tk = prof[39]
        prof = prof[:40] + [(yk + (tip - yk) * j / 8, wk * (1 - j / 8), tk * (1 - j / 8)) for j in range(1, 8)]
        y0, _, t0 = prof[0]; L_ = .35                      # 付け根の近くは厚みの変わり方をゆるやかに始める（根元の銀の部分とのつなぎ目で光が折れて線に見えないように）
        prof = [(y, w, t0 + (t - t0) * (lambda u: u * u * (3 - 2 * u))(min(1.0, (y - y0) / L_))) for y, w, t in prof]
    onep = None
    if one and sh:                                         # 板の高さは最初の板（roof_plate）と同じ決め方：輪郭からの距離で盛り上がる（刃につながる上の辺は縁にしない）
        Pf = _np.asarray(fl[0], float); Ff = _np.asarray(fl[1], int)
        from collections import Counter
        ec = Counter(tuple(sorted((f[i], f[(i + 1) % 4]))) for f in Ff for i in range(4))
        be_ = [e for e, c in ec.items() if c == 1]
        pts = []                                           # 縁の辺を細かく点に分ける（高さがでこぼこしないように）
        for a, b in be_:
            if Pf[a, 0] <= fr + 10 and Pf[b, 0] <= fr + 10: continue
            for u in _np.linspace(0, 1, 9)[:-1]: pts.append(Pf[a] * (1 - u) + Pf[b] * u)
        pts = _np.array(pts)
        BXY = _np.c_[(pts[:, 1] - cx) * S, -(pts[:, 0] - r0) * S]
        tj = prof[0][2]; wj = prof[0][1]; yj = prof[0][0]; tp = tj * 1.05; Dp = wj * .55
        def zfun(x, y):
            d = float(_np.sqrt(((BXY - (x, y)) ** 2).sum(1)).min())
            return tp * (.06 + .94 * min(1.0, d / Dp) ** .9) + tp * .16 * _gline(d)   # 平らになる境目に、くっきり盛り上がった線
        _gline = lambda d: math.exp(-((d - Dp) / (Dp * .16)) ** 2)
        def _sink(y):                                      # 刃は鍔の横に広い金（行 1016→1022）まで同じ厚みのまま、高くした金の下でもぐらせる（段差が見えない）
            r = r0 - y / S; u = min(1.0, max(0.0, (r - (fr + 160)) / 6)); return 1 - .9 * u * u * (3 - 2 * u)
        zfun.sink = _sink
        zfun.g = lambda x, y: _gline(float(_np.sqrt(((BXY - (x, y)) ** 2).sum(1)).min()))
        sh = [q for q in sh if q[0] < yj - 1e-4]
        if sh:                                             # 板のいちばん上の横幅を刃の付け根の横幅にぴったり合わせる（下へ向かってなめらかに元の輪郭へ）
            ytop = max(q[0] for q in sh); dw = wj - [q[1] for q in sh if q[0] == ytop][0]
            def _fade(y, L=.08):
                u = min(1.0, (ytop - y) / L); return 1 - u * u * (3 - 2 * u)
            sh = [(y, w + dw * _fade(y)) for y, w in sh]
        prof = [(y, w, tj) for y, w in sh] + prof
        onep = (zfun, len(sh), yj, wj, tj, .25)
    honed_blade(A, prof, tip, mats.get('hone', mats['blade']), mats['blade'], mats['blade_blue'], sharp=8 if name in ('sword_crystal', 'sword_shadow') else 14, one=onep)
    if len(fl) and not onep:                               # 刃の肩：輪郭どおりの板（縁は面取り）
        roof_plate(A, fl[0], fl[1], prof[0][2] * 1.05, prof[0][1] * .55, S, cx, r0, mats['blade'], mats.get('hone', mats['blade']))
    # 金：一体の立体（側面の厚み・面取り・彫り）
    for kV, kF, mk_ in (('gold_V', 'gold_F', 'gold'), ('acc_V', 'acc_F', 'acc')):
        if kV not in D.files or not len(D[kV]): continue
        V = D[kV]; FF = D[kF]
        if one and kV == 'gold_V':                         # 水晶の剣：刃の根元の小さな金の飾りは付けない（鍔より上にある、つながっていない部品）
            par = list(range(len(V)))
            def _f(a):
                while par[a] != a: par[a] = par[par[a]]; a = par[a]
                return a
            for fc in FF:
                for q in fc[1:]:
                    a_, b_ = _f(fc[0]), _f(q)
                    if a_ != b_: par[a_] = b_
            rt = _np.array([_f(i) for i in range(len(V))])
            drop = {c for c in set(rt.tolist()) if V[rt == c, 0].max() < fr + 140}
            FF = _np.array([fc for fc in FF if rt[fc[0]] not in drop])
        P = _np.c_[(V[:, 1] - cx) * S, -(V[:, 0] - r0) * S, V[:, 2] * S]
        if one and kV == 'gold_V':                         # 水晶の剣：宝石の上の金の枠と鍔の上の縁を、刃より少し高くして刃の端をおおう（彫りの凹凸はそのまま）
            _ss = lambda u: u * u * (3 - 2 * u)
            r_ = V[:, 0]; ax = _np.abs(P[:, 0]); az = _np.abs(P[:, 2])
            wr = _np.array([_ss(min(1.0, max(0.0, (r - (fr + 142)) / 8))) * (1 - _ss(min(1.0, max(0.0, (r - (fr + 180)) / 14)))) for r in r_])
            wx = _np.array([1 - _ss(min(1.0, max(0.0, (a - .19) / .07))) for a in ax])
            lift = (prof[0][2] + .008 - .028) * wr * wx * _np.minimum(1.0, az / .015)
            P[:, 2] = _np.sign(P[:, 2]) * (az + lift)
        if stretch: P[:, 1] = [stretch(y) for y in P[:, 1]]
        og = mk(P.tolist(), FF.tolist(), True); clean(og, recalc=True)
        dm = og.modifiers.new('d', 'DECIMATE'); dm.ratio = .4            # 面数を減らす（形は保つ）
        dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(og.evaluated_get(dg))
        og.modifiers.clear(); og.data = me
        og.data.set_sharp_from_angle(angle=math.radians(40))
        A.add(og, mats[mk_])
    # 宝石：参考画像の輪郭からカットした石（表裏）。金の台の上に座る
    for g in D['gems']:
        g = _np.asarray(g, float)
        if one and g[:, 0].max() < fr + 140: continue      # 水晶の剣：刃の根元の小さな宝石も付けない
        if _signed(g) < 0: g = g[::-1]
        o = [((c - cx) * S, (stretch or (lambda y: y))(-(r - r0) * S)) for r, c, _ in g]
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

# ====================== 2〜10：1本目と同じ作り（参考画像の正面・側面から起こし、刃の長さ・角度・刃の質も1本目に合わせる） ======================
for _n, _c, _m, _r in (
        ('sw_bl_ice', (.75, .88, 1), .8, .1), ('sw_bl_shadow', (.8, .76, .9), .8, .1), ('sw_bl_flame', (1, .7, .3), .8, .1),
        ('sw_bl_leaf', (.75, .95, .6), .8, .1), ('sw_bl_abyss', (.7, .7, .76), .8, .1), ('sw_bl_iron', (.85, .85, .87), .8, .1),
        ('sw_core_ice', (.15, .45, 1), .75, .08), ('sw_core_shadow', (.25, .12, .38), .75, .08), ('sw_core_flame', (.8, .06, .06), .75, .08),
        ('sw_core_blue', (.1, .3, .9), .75, .08), ('sw_core_leaf', (.2, .6, .1), .75, .08), ('sw_core_abyss', (.15, .13, .2), .75, .08),
        ('sw_core_light', (.6, .75, 1), .75, .08), ('sw_core_iron', (.2, .2, .23), .75, .08),
        ('sw_ice_edge', (.45, .75, 1), .1, .05), ('sw_dark', (.42, .38, .5), .6, .24), ('sw_feather', (.98, .96, .92), 0, .45),
        ('sw_leaf', (.42, .77, .23), 0, .32), ('grip_ice', (.16, .35, .85), 0, .5), ('grip_purple', (.23, .15, .34), 0, .5),
        ('grip_olive', (.43, .37, .19), 0, .5), ('grip_white', (.9, .88, .85), 0, .5), ('grip_red', (.56, .11, .08), 0, .5),
        ('sapphire_big', (.05, .2, .7), 0, 0), ('amethyst_big', (.3, .05, .55), 0, 0), ('ruby_big', (.6, .02, .06), 0, 0),
        ('emerald_big', (.03, .5, .12), 0, 0), ('sapphire_light', (.1, .4, .8), 0, 0)):
    if _n not in M: M[_n] = get_mat(_n, _c, _m, _r)

def _sw(name, k, bl, core, orn, gem, grip_m, wire, acc=None, smooth='poly', blade_npz=None):
    mats = {'blade': bl, 'hone': 'sw_hone', 'blade_blue': core, 'gold': orn, 'gem': gem, 'acc': acc or orn}
    return ref_sword(name, 's%d.npz' % k, mats, grip_m, wire=wire, blade_len=1.55, yaw=-.4, lean=-.7, smooth=smooth, blade_npz=blade_npz)

def sword_ice():    return _sw('sword_ice', 2, 'sw_bl_ice', 'sw_core_ice', 'sw_ice_edge', 'sapphire_big', 'grip_ice', 'sw_ice_edge', smooth='gauss')
def sword_shadow(): return _sw('sword_shadow', 3, 'sw_bl_shadow', 'sw_core_shadow', 'sw_dark', 'amethyst_big', 'grip_purple', 'sw_dark', smooth='soft', blade_npz='s8.npz')   # 刃の形は深淵の剣と同じ（表面は水晶の剣のようになめらかに）
def sword_flame():  return _sw('sword_flame', 4, 'sw_bl_flame', 'sw_core_flame', 'sw_gold', 'ruby_big', 'sw_grip_red', 'sw_gold', smooth='gauss')
def sword_angel():  return _sw('sword_angel', 5, 'sw_glass', 'sw_core_blue', 'sw_gold', 'sapphire_light', 'sw_grip_blue', 'sw_gold', acc='sw_feather')
def sword_leaf():   return _sw('sword_leaf', 6, 'sw_bl_leaf', 'sw_core_leaf', 'sw_gold', 'emerald_big', 'grip_olive', 'sw_gold', acc='sw_leaf', smooth='gauss')
def sword_royal():  return _sw('sword_royal', 7, 'sw_glass', 'sw_core_blue', 'sw_gold', 'sapphire_big', 'sw_grip_blue', 'sw_gold')
def sword_abyss():  return _sw('sword_abyss', 8, 'sw_bl_abyss', 'sw_core_abyss', 'sw_dark', 'amethyst_big', 'grip_purple', 'sw_dark', smooth='gauss')
def sword_light():  return _sw('sword_light', 9, 'sw_glass', 'sw_core_light', 'sw_gold', 'sapphire_light', 'grip_white', 'sw_gold', acc='sw_feather')
def sword_iron():   return _sw('sword_iron', 10, 'sw_bl_iron', 'sw_core_iron', 'sw_gold', 'ruby_big', 'grip_red', 'sw_gold')

WAVE8 = {'sword_crystal': sword_crystal, 'sword_ice': sword_ice, 'sword_shadow': sword_shadow, 'sword_flame': sword_flame,
         'sword_angel': sword_angel, 'sword_leaf': sword_leaf, 'sword_royal': sword_royal, 'sword_abyss': sword_abyss,
         'sword_light': sword_light, 'sword_iron': sword_iron}
