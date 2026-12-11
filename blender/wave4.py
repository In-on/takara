# 第4弾の宝物：海賊帽子・青花の壺・宝の地図・銀の延べ棒・虹色の巻貝・緑のポーション
# treasures.py から exec される（ヘルパー・M・Acc などを共有）。各宝物は正面が -Y。
# 図鑑で最初に見える向き（参考画像の2枚目の角度）は、ルートの回転で付ける（Z で向きを変えてから X で手前へ傾ける）。

for k, v in {'hat_leather': ((.08, .06, .05), 0, .55), 'bone': ((.92, .9, .82), 0, .45), 'feather': ((.75, .03, .05), 0, .6),
             'porcelain': ((.95, .96, 1), 0, .1), 'parchment': ((.8, .65, .4), 0, .85), 'ingot': ((.75, .76, .8), 1, .3),
             'shell': ((.75, .5, .35), 0, .4), 'nacre': ((1, .7, .65), 0, .1), 'potion': ((.1, .9, .3), 0, .1),
             'potion_spark': ((.6, 1, .6), 0, .2), 'cork': ((.7, .5, .3), 0, .9), 'rope': ((.6, .45, .25), 0, .8),
             'tag': ((.75, .6, .4), 0, .85), 'parchment_back': ((.75, .6, .38), 0, .9), 'bottle_glass': ((.9, 1, .95), 0, 0), 'ingot_dark': ((.3, .3, .32), 1, .6)}.items():
    M[k] = get_mat(k, *v)
UVKEEP = {'hat_leather', 'feather', 'porcelain', 'parchment', 'parchment_back', 'shell', 'nacre', 'cork', 'tag', 'ingot'}

def mk_uv(V, F, UV, smooth=True, merge_seam=True):
    ob = mk(V, F, smooth); me = ob.data; uvl = me.uv_layers.new(name='UVMap')
    for poly in me.polygons:
        for li in poly.loop_indices:
            uvl.data[li].uv = UV[me.loops[li].vertex_index]
    return clean(ob) if merge_seam else ob

def grid_uv(P, cu=False, flip=False, smooth=True, uscale=1.0, vscale=1.0):
    """P[i][j] の格子をメッシュに（UV は i,j の割合）。cu=True で i 方向を一周つなぐ（UV 用に継ぎ目は複製）"""
    nu = len(P); nv = len(P[0]); rows = P + ([P[0]] if cu else []); n2 = len(rows)
    V = [p for row in rows for p in row]
    UV = [((i / (n2 - 1)) * uscale, (j / (nv - 1)) * vscale) for i in range(n2) for j in range(nv)]
    F = []
    for i in range(n2 - 1):
        for j in range(nv - 1):
            a, b, c, d = i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1
            F.append((a, d, c, b) if flip else (a, b, c, d))
    return mk_uv(V, F, UV, smooth)

def lathe_uv(prof, segs=96, mod=None, vscale=1.0, vz=None):
    """UV 付きの回転体（u：周方向、v：輪郭に沿った長さ）"""
    L = [0.0]
    for (r1, z1), (r2, z2) in zip(prof, prof[1:]):
        L.append(L[-1] + math.hypot(r2 - r1, z2 - z1))
    P = []
    for i in range(segs):
        th = TAU * i / segs; c, s = math.cos(th), math.sin(th); row = []
        for j, (r, z) in enumerate(prof):
            if mod:
                r, z = mod(th, j, r, z)
            row.append(Vector((r * c, r * s, z)))
        P.append(row)
    ob = grid_uv(P, cu=True, smooth=True)
    uvl = ob.data.uv_layers[0]
    for poly in ob.data.polygons:  # v を輪郭の長さの割合に置き換え
        for li in poly.loop_indices:
            u, v = uvl.data[li].uv; j = round(v * (len(prof) - 1)); uvl.data[li].uv = (u, prof[j][1] / vz if vz else L[j] / L[-1] * vscale)
    return ob

def solidify(ob, t, offset=-1.0, even=True):
    m = ob.modifiers.new('s', 'SOLIDIFY'); m.thickness = t; m.offset = offset; m.use_even_offset = even
    return to_mesh(ob)

def hero(root, tilt, yaw):
    root.rotation_mode = 'ZYX'; root.rotation_euler = (tilt, 0, yaw)
    return root

# ====================== 海賊帽子 ======================
def ell(c, rx, ry, rz, seg=40, ring=24):
    """楕円体のメッシュ"""
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=1)
    for v in bm.verts:
        v.co = Vector((c[0] + v.co.x * rx, c[1] + v.co.y * ry, c[2] + v.co.z * rz))
    me = bpy.data.meshes.new('e'); bm.to_mesh(me); bm.free(); set_smooth(me, True)
    return link(bpy.data.objects.new('e', me))

def boolop(ob, tool, op='DIFFERENCE'):
    bo = ob.modifiers.new('bool', 'BOOLEAN'); bo.operation = op; bo.object = tool; bo.solver = 'EXACT'
    ob = to_mesh(ob); d = tool.data; bpy.data.objects.remove(tool)
    if d.users == 0: bpy.data.meshes.remove(d)
    return ob

def pirate_hat():
    """海賊船長の三角帽：横に大きく張り出した3つの角、正面は高く立ち上がった板。
    縁は金の玉縁・ねじり紐・金の帯と鋲。正面に立体のドクロと交差した骨、後ろへ大きく広がる赤い羽根"""
    A = Acc('pirate_hat'); CR = .5
    # --- 山（クラウン）：正面の板の後ろから頭がのぞく。上面は前後にくぼむ ---
    import random as _r
    hr = _r.Random(31)
    WV = [(Vector((hr.uniform(-1, 1), hr.uniform(-1, 1), hr.uniform(-1, 1))).normalized() * hr.uniform(2.2, 5.5), hr.uniform(0, 6), hr.uniform(.5, 1)) for _ in range(9)]
    DN = [(Vector((hr.uniform(-1.3, 1.3), hr.uniform(-.8, 1.0), hr.uniform(.3, .9))), hr.uniform(.12, .26), hr.uniform(.012, .03)) for _ in range(10)]
    def lumpy(p, amp):
        """使い込んだ革のうねりと押されたへこみ（なめらかな3次元のゆらぎ。左右対称）"""
        p = Vector((abs(p.x), p.y, p.z))
        w = sum(a * math.sin(k.dot(p) + ph) for k, ph, a in WV) / 4.5
        d = sum(dep * math.exp(-((p - c).length / rr) ** 2) for c, rr, dep in DN)
        return amp * w - d
    def cmod(th, j, r, z):
        th = th if math.cos(th) >= 0 else math.pi - th          # 左右対称：左半分は右半分の鏡写し
        th = math.atan2(math.sin(th), math.cos(th))
        k = 1 + .02 * math.sin(3 * th + z * 5) + .01 * math.sin(11 * th + 1.3) * min(1, z / .2)
        k += .035 * math.sin(2 * th + 1.1) * math.sin(z * 4.5) + .02 * math.sin(5 * th + 2.3 + z * 3) * min(1, z / .3)
        k -= .08 * math.exp(-((th - 2.2) / .35) ** 2) * math.exp(-((z - .55) / .18) ** 2)      # 横の大きなへこみ
        k -= .06 * math.exp(-((th + .9) / .3) ** 2) * math.exp(-((z - .75) / .12) ** 2)       # 後ろ上のつぶれ
        k += .018 * math.sin(9 * th + 4 * z + .7) * min(1, z / .3) + .01 * math.sin(17 * th - 6 * z)   # 布のしわ
        dz = -.07 * math.cos(th) ** 2 * max(0.0, (z - .6) / .3) - .09 * max(0.0, (z - .7) / .26) * (.5 + .5 * math.sin(3 * th + .8)) - .05 * math.exp(-((th - 1.2) / .5) ** 2) * max(0.0, (z - .75) / .2)
        return r * k * (1 + .06 * math.sin(th) ** 2), z + dz
    crown = [(CR + .005, -.06), (CR + .01, .12), (CR * .99, .34), (CR * .955, .54), (CR * .88, .7), (CR * .74, .83), (CR * .52, .91), (CR * .26, .95), (.0005, .96)]
    A.add(solidify(lathe_uv(crown, 128, cmod), .02), 'hat_leather')
    A.add(lathe([(.0005, -.045), (CR * .985, -.045), (CR * .99, .03)], 96), 'velvet')
    # --- つばの縁（上から見ると三角形）：左右前方と後ろが尖る。正面の板がいちばん高い ---
    cor = [Vector((-1.36, -.28, .5)), Vector((1.36, -.28, .5)), Vector((0, 1.0, .44))]      # 左右の端は少し上がる
    mid = [Vector((0, -.74, .98)), Vector((.68, .46, .74)), Vector((-.68, .46, .74))]
    NE = 200; R = []
    TEARS = [(140, 5, .1), (330, 7, .13), (470, 4, .08), (560, 6, .11)]     # つばの縁の破れ（位置・幅・深さ）
    for (a, b), m in zip(((0, 1), (1, 2), (2, 0)), mid):
        P0, P2 = cor[a], cor[b]; Q = m * 2 - (P0 + P2) / 2
        for k in range(NE):
            t = k / NE
            # 角のすぐ脇は縁が少し反り上がる
            if (a, b) == (0, 1):
                hill = lambda x: .5 * math.exp(-(abs(x - .5) / .22) ** 3)          # 頂上はなだらか、外へ行くほど急に下がる
                pk = Z * (hill(t) - hill(0.0))                       # 丸くゆるやかな大きな山（角では0）   # 真ん中の大きな山。左右の角へゆるやかに下がる
                u_ = (min(t, 1 - t) - .14) / .035
                pk += Vector((0, .045 * u_ * math.exp(-u_ * u_) * 1.6, 0))                                     # 端の少し手前に前後の小さな波（左右対称）
            else:
                pk = Vector()
            R.append(P0 * (1 - t) ** 2 + Q * 2 * t * (1 - t) + P2 * t * t + Z * .05 * (math.exp(-t * 18) + math.exp(-(1 - t) * 18)) + pk)
    NR = len(R)
    def S(i, s):
        """つばの断面：山の付け根 → 平らに張り出す → 丸く折れて縁へ立ち上がる"""
        r = R[i % NR]; th = math.atan2(r.y, r.x)
        b = Vector((CR * math.cos(th), CR * math.sin(th), 0)); rp = Vector((r.x, r.y, 0))
        k1 = b + (rp - b) * .4; k2 = rp + Z * (r.z * .5)
        ii = i % NR; ic = min(ii, (NE - ii) % NR)                              # ic：左右で同じになる番号
        u = 1 - s
        p = b * u ** 3 + k1 * 3 * u * u * s + k2 * 3 * u * s * s + r * s ** 3
        g = s ** 1.3                                           # 付け根は動かさず、外ほど大きくうねる
        if ii < NE:                                            # 正面の板は前へふくらませる（横から見て平たくならないように）
            tf = ii / NE; wf = math.exp(-((tf - .5) / .24) ** 2)
            p = p + Vector((0, -1, 0)) * wf * (.13 * math.sin(math.pi * s) ** 1.2 + .05 * s)
        return p + Vector((math.tanh(p.x / .06) * lumpy(p * 1.0, .06) * .8, lumpy(p * 1.1 + Vector((0, 1, 0)), .06) * .8, lumpy(p + Vector((0, 2, 1)), .1) * 1.4)) * g   # 左右の向きは鏡写し
    NS = 24
    P = [[S(i, j / (NS - 1)) for j in range(NS)] for i in range(NR)]
    A.add(solidify(grid_uv(P, cu=True, uscale=7, vscale=1), .032, 0, False), 'hat_leather')
    def N(i, s):
        du = S(i + 1, s) - S(i - 1, s); ds = S(i, min(s + .02, 1)) - S(i, max(s - .02, 0))
        return du.cross(ds).normalized()
    SG = -1 if N(NE // 2, .7).y > 0 else 1   # 外側（正面の板の表）を向く符号
    def NO(i, s): return N(i, s) * SG
    def TS(i, s): return (S(i, min(s + .02, 1)) - S(i, max(s - .02, 0))).normalized()
    # --- 金の縁飾り ---
    band = [[S(i, s) + NO(i, s) * .019 for s in (.95, .965, .983, 1.0)] for i in range(NR)]
    A.add(solidify(grid_uv(band, cu=True), .008, 0, False), 'gold_satin')
    band_in = [[S(i, s) - NO(i, s) * .019 for s in (1.0, .983, .965)] for i in range(NR)]
    A.add(solidify(grid_uv(band_in, cu=True), .008, 0, False), 'gold_satin')
    A.add(tube([S(i, 1) + TS(i, 1) * .004 for i in range(NR)], .015, cyclic=True, bres=3), 'gold')
    # ねじり紐（2本のらせん）
    for ph0 in (0, math.pi):
        pts = []
        for i in range(NR):
            ph = ph0 + TAU * i / 5; c = S(i, .935) + NO(i, .935) * .022
            pts.append(c + NO(i, .935) * .006 * math.cos(ph) + TS(i, .935) * .007 * math.sin(ph))
        A.add(tube(pts, .0058, cyclic=True, bres=1), 'gold')
    # つばの裏（平らな部分の下面）は赤い裏地
    lin = [[S(i, s) + NO(i, s) * .019 for s in [k / 10 * .32 for k in range(11)]] for i in range(NR)]
    A.add(grid_uv(lin, cu=True), 'velvet')
    # 角の先の金の玉飾り
    for i in (0, NE, 2 * NE):
        A.add(beads([S(i, 1) + TS(i, 1) * .03], .05, 16, 12), 'gold')
        A.add(beads([S(i, 1) + TS(i, 1) * .085], .026, 12, 8), 'gold')
    # つばの縫い目もいったん外した（山の付け根の縫い目だけ残す）
    seam = [Vector((math.cos(TAU * i / 150), math.sin(TAU * i / 150), 0)) * (CR * 1.004) + Z * .12 for i in range(150)]
    A.add(merge([tube([seam[i], seam[i] + (seam[(i + 1) % 150] - seam[i]) * .55], .005, bres=1) for i in range(150)]), 'rope')
    # --- 正面のドクロ：縦長の丸い頭骨、ほお骨、細いあごと歯、大きく暗い目のくぼみ。後ろで細い骨が交差する ---
    i0, s0 = NE // 2, .72
    print('SKULL AT', S(i0, s0), NO(i0, s0))
    Ms = frame(S(i0, s0) + NO(i0, s0) * .012, NO(i0, s0), TS(i0, s0)) @ Matrix.Scale(1.25, 4)
    sk = ell((0, .045, 0), .112, .125, .078)                                   # 頭骨（縦長）
    sk = boolop(sk, ell((0, -.045, .004), .092, .06, .066), 'UNION')          # ほお骨・上あご
    sk = boolop(sk, ell((0, -.112, -.004), .062, .036, .052), 'UNION')        # 下あご
    for x in (-.045, .045):
        sk = boolop(sk, ell((x, .002, .07), .041, .047, .048, 24, 14))       # 目のくぼみ
    sk = boolop(sk, plate([(0, -.048), (.017, -.082), (-.017, -.082)], .2, 0, Matrix.Translation((0, 0, -.02))))   # 鼻
    for x in (-.036, -.018, 0, .018, .036):
        sk = boolop(sk, plate(rrect(.003, .02, .0012, 2), .2, 0, Matrix.Translation((x, -.112, -.02))))       # 歯のすき間
    sk = boolop(sk, plate(rrect(.056, .0028, .0012, 2), .2, 0, Matrix.Translation((0, -.098, -.02))))        # 上下の歯の境
    def flat_back(o, zmin=-.004):
        """裏側は帽子の面で平らに切る（つばを突き抜けないように）"""
        for v in o.data.vertices:
            if v.co.z < zmin: v.co.z = zmin
        return o
    Mf = Ms @ Matrix.Translation((0, .015, 0)) @ Matrix.Scale(1.2, 4)              # 顔は骨より一回り大きく
    flat_back(sk, -.003); sk.data.transform(Mf); A.add(sk, 'bone')
    dk = [ell((x, .002, .026), .039, .045, .03, 16, 10) for x in (-.045, .045)] + [ell((0, -.068, .03), .016, .02, .03, 12, 8)]
    for o in dk: o.data.transform(Mf)
    A.add(merge(dk), 'hat_leather')                                            # 目と鼻の奥は暗く
    # 交差した骨：ドクロのあごの後ろで交差。細い軸と、両端は2つ玉の骨頭
    for sg in (1, -1):
        a = math.radians(32) * sg; dv = Vector((math.cos(a), math.sin(a), 0)); side = Vector((-dv.y, dv.x, 0)); c0 = Vector((0, -.12, .0))
        e1 = c0 + dv * .26 + Vector((0, 0, .035)); e2 = c0 - dv * .26 + Vector((0, 0, .035))      # 端は面から浮かせて見えるように
        mid_ = [c0 + dv * .26 * (1 - 2 * t) + Vector((0, 0, .035 * (1 - 2 * t) ** 2)) for t in (0, .15, .5, .85, 1)]
        bn = flat_back(tube(mid_, .02, radii=[1.25, .95, .8, .95, 1.25], bres=3)); bn.data.transform(Ms); A.add(bn, 'bone')
        for e in (e1, e2):
            out = e + (e - c0).normalized() * .012
            kb = ell((0, 0, 0), .05, .028, .028, 32, 16)             # 骨頭：前と同じ2つ玉の大きさで、間のくぼみを埋めた1つの形（継ぎ目なし）
            for v in kb.data.vertices:
                d_ = v.co.normalized(); lo, hi = 0.0, .08
                for _ in range(30):
                    m_ = (lo + hi) / 2; q = d_ * m_
                    if (Vector((q.x - max(-.022, min(.022, q.x)), q.y, q.z))).length < .028: lo = m_
                    else: hi = m_
                v.co = d_ * lo
            od = -1 if e is e1 else 1                                # 骨の外側（先端）の向き
            for v in kb.data.vertices:
                yo = v.co.y * od
                if yo > 0: v.co.y -= od * .016 * math.exp(-(v.co.x / .016) ** 2) * (yo / .028) ** 1.5   # 先端の真ん中だけくぼませる
            kb.data.transform(Matrix.Translation(out) @ Matrix.Rotation(math.atan2(side.y, side.x), 4, 'Z'))
            flat_back(kb); kb.data.transform(Ms); A.add(kb, 'bone')
    # --- 赤い羽根（ふわふわの羽根飾り：細い羽枝が左右に何本も垂れる。後ろ上へ大きく広がる） ---
    import random
    def plume(ctrl, W, seed=0):
        rnd = random.Random(seed)
        sp = catmull(ctrl, 8); sp = resample(sp, sum((b - a).length for a, b in zip(sp, sp[1:])) / 70)
        n = len(sp); rows = []; ribs = []; RV = []; RF = []; RUV = []
        for i, p in enumerate(sp):
            t = i / (n - 1); tg = (sp[min(i + 1, n - 1)] - sp[max(i - 1, 0)]).normalized()
            side = tg.cross(Z); side = side.normalized() if side.length > 1e-4 else Vector((1, 0, 0)); up = side.cross(tg).normalized()
            env = math.sin(math.pi * min(1.0, .06 + t * .98)) ** .6
            rows.append([p + side * u * W * .45 * env - up * u * u * W * .12 * env for u in (-1, -.5, 0, .5, 1)])
            for sd in (-1, 1):
                for layer in range(3):
                    if t < .04: continue
                    a = math.radians(rnd.uniform(25, 50)); L = W * env * rnd.uniform(.75, 1.15) * (1 - .15 * layer)
                    d = (side * sd * math.cos(a) + tg * math.sin(a)).normalized()
                    lift = up * rnd.uniform(-.25, .25) + up * (.25 - .2 * layer)
                    base = len(RV)
                    for j in range(7):
                        q = j / 6
                        c = p + d * L * q + lift * L * q - up * L * .55 * q * q + tg * L * .25 * q * q
                        wv = .011 * (1 - .8 * q)
                        RV += [c - tg * wv, c + tg * wv]; RUV += [(.5 + sd * .5 * q, t), (.5 + sd * .5 * q, t + .01)]
                    for j in range(6):
                        k = base + 2 * j; RF.append((k, k + 2, k + 3, k + 1))
        A.add(grid_uv(rows), 'feather')
        A.add(mk_uv(RV, RF, RUV, True, False), 'feather')
        A.add(tube(sp[:-2], .011, radii=[1 - .75 * k / n for k in range(n - 2)], bres=2), 'feather')
    er = lambda th: Vector((math.cos(th), math.sin(th), 0))
    b = er(math.radians(35)) * (CR * .92) + Z * .66
    plume([b, b + Vector((0, .04, .28)), b + Vector((.06, .16, .6)), b + Vector((.18, .4, .84)), b + Vector((.36, .7, .9)), b + Vector((.56, .94, .74))], .26, 1)
    b = er(math.radians(22)) * (CR * .94) + Z * .62
    plume([b, b + Vector((.06, .04, .24)), b + Vector((.22, .12, .5)), b + Vector((.46, .3, .66)), b + Vector((.72, .52, .6)), b + Vector((.9, .66, .4))], .22, 7)
    # 羽根の根元の金のロゼット（中央にルビー）
    rc = er(math.radians(30)) * (CR * 1.0) + Z * .62; rn = er(math.radians(30))
    Mr = frame(rc, rn)
    A.add(beads([Mr @ Vector((.055 * math.cos(TAU * k / 12), .055 * math.sin(TAU * k / 12), 0)) for k in range(12)], .018, 10, 7), 'gold')
    A.add(beads([Mr @ Vector((0, 0, .005))], .05, 18, 12), 'gold')
    A.add(beads([Mr @ Vector((0, 0, .035))], .03, 16, 10), 'ruby')
    return hero(A.finish(), .2, -.42)

# ====================== 青花の壺 ======================
def vase():
    """白磁の壺：広がった口・くびれた首・張った肩・卵形の胴・高台。藍の模様はテクスチャ（v＝高さ/2.05）"""
    A = Acc('vase'); H = 2.05
    outer = [(.0005, .035), (.33, .035), (.37, .012), (.42, 0), (.455, .025), (.452, .075), (.43, .12), (.44, .17), (.5, .24), (.58, .34),
             (.665, .48), (.725, .65), (.76, .84), (.765, 1.0), (.745, 1.16), (.69, 1.3), (.6, 1.43), (.48, 1.54), (.37, 1.62), (.305, 1.7),
             (.285, 1.78), (.29, 1.86), (.315, 1.93), (.35, 1.985), (.375, 2.02), (.372, 2.045), (.352, H), (.33, 2.045), (.3, 2.0),
             (.262, 1.9), (.25, 1.78), (.27, 1.66), (.0005, 1.6)]
    prof = [tuple(p) for p in catmull([Vector(p) for p in outer], 4)]
    A.add(lathe_uv([(max(.0005, r * (.9 if z < 1.7 else .97)), z) for r, z, *_ in prof], 160, vz=H), 'porcelain')
    return hero(A.finish(), .06, 0)

# ====================== 宝の地図 ======================
def treasure_map():
    """羊皮紙1枚：左右の端が巻物のように内側へ巻き込む。折り目・しわ・波打つ縁・すり切れた輪郭。
    表（parchment：地図の絵）と裏（parchment_back：無地の古紙）は別の面、厚みは縁の帯で閉じる"""
    import random
    rnd = random.Random(4); A = Acc('treasure_map')
    HW, HD = .95, .66                   # 平らな部分の半幅・半奥行き
    R0, R1, TURNS = .15, .05, 2.2      # 巻きの外半径→芯の半径、巻き数
    nf, ns, nv = 84, 52, 44
    # 中心線（x 方向）：左の巻き → 平ら → 右の巻き。u は 0..1（表の UV と同じ）
    def spiral(t, side):
        a = t * TURNS * TAU; r = R0 + (R1 - R0) * t
        # 端 x=±HW から上へ巻き上がって内側（中心側）へ倒れ込む
        cx = side * HW; cz = R0
        return Vector((cx + side * r * math.sin(a), 0, cz - r * math.cos(a)))
    path = [spiral(1 - i / ns, -1) for i in range(ns)] +            [Vector((-HW + 2 * HW * i / nf, 0, 0)) for i in range(nf + 1)] +            [spiral(i / ns, 1) for i in range(1, ns + 1)]
    # 弧長で u を振る（地図の絵が平らな面にちょうど載るように、表 UV は平らな部分 0.02..0.98）
    L = [0.0]
    for i in range(1, len(path)): L.append(L[-1] + (path[i] - path[i - 1]).length)
    fl0, fl1 = L[ns], L[ns + nf]
    def uofs(l): return .02 + .96 * (l - fl0) / (fl1 - fl0)
    # しわ：低周波の波 + 鋭い折り目（縦2本・横1本）+ 細かな揺らぎ
    waves = [(rnd.uniform(2, 7), rnd.uniform(2, 7), rnd.uniform(0, 6), rnd.uniform(0, 6), rnd.uniform(.004, .012)) for _ in range(9)]
    def wrinkle(x, y):
        h = sum(a * math.sin(fx * x + px) * math.sin(fy * y + py) for fx, fy, px, py, a in waves)
        for fxp in (-HW / 3, HW / 3):
            h += .018 * math.exp(-((x - fxp) / .02) ** 2) * (1 if fxp < 0 else -1) * .8
        h += -.014 * math.exp(-(y / .02) ** 2)
        h += .006 * math.sin(31 * x + 2 * y) * math.sin(23 * y - x)
        return h
    # 縁のすり切れ：奥・手前の縁が不規則に欠ける
    ef = [(rnd.uniform(5, 40), rnd.uniform(0, 6), rnd.uniform(.006, .028)) for _ in range(12)]
    notch = [(rnd.uniform(0, 4.5), rnd.choice((-1, 1)), rnd.uniform(.015, .05), rnd.uniform(.012, .04)) for _ in range(34)]
    # 大きく破れた所（深く、細かいギザギザつき）
    notch += [(l0, sd, dep, wd) for l0, sd, dep, wd in ((1.3, 1, .13, .07), (2.9, -1, .1, .05), (3.6, 1, .08, .04), (.9, -1, .07, .035))]
    def edge(l, side):
        e = HD - sum(a * (1 + math.sin(f * l + p + side * 1.7)) for f, p, a in ef) * .5
        for l0, sd, dep, wd in notch:   # すり切れて欠けた切り込み
            if sd == side: e -= dep * math.exp(-((l - l0) / wd) ** 2)
        return e - .006 * abs(math.sin(57 * l + side)) - .004 * abs(math.sin(131 * l + 2 * side))
    def nrm_at(i):
        a = path[max(0, i - 1)]; b = path[min(len(path) - 1, i + 1)]
        t = (b - a).normalized(); return Vector((-t.z, 0, t.x))   # 表側の法線（平らな部分で +Z）
    TH = .012
    front, back, UV = [], [], []
    for i, c in enumerate(path):
        n = nrm_at(i); flat = ns <= i <= ns + nf
        y0, y1 = -edge(L[i], -1), edge(L[i], 1); rowf, rowb = [], []
        for j in range(nv):
            y = y0 + (y1 - y0) * j / (nv - 1)
            w = wrinkle(c.x, y) * (1 if flat else .35)
            # 平らな部分も奥・手前の縁が少し反り上がる
            lift = .03 * (abs(y) / HD) ** 4 if flat else 0
            p = c + Vector((0, y, 0)) + n * (w + lift)
            rowf.append(p + n * TH * .5); rowb.append(p - n * TH * .5)
            UV.append((uofs(L[i]), .5 + y / (2 * HD) * .96))
        front.append(rowf); back.append(rowb)
    nu = len(path)
    def faces(flip):
        F = []
        for i in range(nu - 1):
            for j in range(nv - 1):
                a, b, c, d = i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1
                F.append((a, d, c, b) if flip else (a, b, c, d))
        return F
    A.add(mk_uv([p for r in front for p in r], faces(False), UV, merge_seam=False), 'parchment')
    A.add(mk_uv([p for r in back for p in r], faces(True), [(1 - u * .9, v) for u, v in UV], merge_seam=False), 'parchment_back')
    # 紙の厚み（周囲の帯）
    ring = [(i, 0) for i in range(nu)] + [(nu - 1, j) for j in range(nv)] + [(i, nv - 1) for i in range(nu - 1, -1, -1)] + [(0, j) for j in range(nv - 1, -1, -1)]
    V = []; F = []
    for k, (i, j) in enumerate(ring):
        V += [front[i][j], back[i][j]]
    for k in range(len(ring) - 1):
        a = 2 * k; F.append((a, a + 2, a + 3, a + 1))
    A.add(mk(V, F, True), 'parchment_back')
    return hero(A.finish(), .6, 0)

# ====================== 銀の延べ棒 ======================
def box_uv(ob, sc=1.0):
    """面の向きで投影する箱 UV（傷のテクスチャ用）"""
    me = ob.data; uvl = me.uv_layers.new(name='UVMap') if not me.uv_layers else me.uv_layers[0]
    for poly in me.polygons:
        n = poly.normal; ax = max(range(3), key=lambda k: abs(n[k]))
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            u = (v.y, v.z) if ax == 0 else (v.x, v.z) if ax == 1 else (v.x, v.y)
            uvl.data[li].uv = (u[0] * sc + ax * .37, u[1] * sc + ax * .61)
    return ob

def silver_ingot():
    """台形の延べ棒：角はすり減って丸く、面は少し波打ち、打ち傷のへこみ。上面に交差したツルハシと金槌の刻印（ブーリアンで彫り込み）"""
    import random
    rnd = random.Random(9); A = Acc('silver_ingot')
    BW, BD, TW, TD, H = 1.0, .52, .84, .38, .36        # 底の半幅・半奥行き、上面の半幅・半奥行き、高さ
    V = [(-BW, -BD, 0), (BW, -BD, 0), (BW, BD, 0), (-BW, BD, 0), (-TW, -TD, H), (TW, -TD, H), (TW, TD, H), (-TW, TD, H)]
    F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    ob = mk(V, F, False)
    b = ob.modifiers.new('b', 'BEVEL'); b.width = .075; b.segments = 6; b.limit_method = 'NONE'
    ob = to_mesh(ob)
    sd = ob.modifiers.new('s', 'SUBSURF'); sd.subdivision_type = 'SIMPLE'; sd.levels = 3; sd.render_levels = 3
    ob = to_mesh(ob)
    # すり減り：角ほど大きく崩れる低周波の凸凹 + 打ち傷のへこみ
    dents = [(Vector((rnd.uniform(-BW, BW), rnd.uniform(-BD, BD), rnd.uniform(0, H))), rnd.uniform(.03, .08), rnd.uniform(.006, .016)) for _ in range(26)]
    ph = [rnd.uniform(0, 6) for _ in range(6)]
    for v in ob.data.vertices:
        p = v.co; c = Vector((0, 0, H / 2)); d = (p - c)
        n = Vector((d.x / BW, d.y / BD * .5, (d.z / (H / 2)) * .5)).normalized()
        w = .006 * math.sin(7 * p.x + ph[0]) * math.sin(9 * p.y + ph[1]) + .004 * math.sin(13 * p.z + 5 * p.x + ph[2]) + .003 * math.sin(23 * p.x + 17 * p.y + ph[3])
        for q, r, dep in dents:
            k = (p - q).length / r
            if k < 1: w -= dep * (1 - k * k) ** 2
        # 角の丸み（すり減り）を不均一に
        edge = max(abs(d.x) / BW, abs(d.z - 0) / (H / 2) * .4)
        w -= .01 * max(0.0, edge - .9) * (1 + math.sin(11 * p.y + 3 * p.x + ph[4]))
        v.co = p + n * w
    # 上面の刻印
    Z0 = H - .004
    def rot(pts, a, ox, oy):
        ca, sa = math.cos(a), math.sin(a)
        return [(ox + x * ca - y * sa, oy + x * sa + y * ca) for x, y in pts]
    def rect(x0, x1, y0, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    def worn(P, amp, seed, step=.007):
        """長年こすれた刻印：角が丸まり、輪郭が少し揺れ、ところどころ欠ける"""
        rr = random.Random(seed); n = len(P); D = []
        for i in range(n):
            a, b = Vector(P[i]), Vector(P[(i + 1) % n]); m = max(1, int((b - a).length / step))
            D += [a.lerp(b, j / m) for j in range(m)]
        D = [(D[i - 1] + D[i] * 2 + D[(i + 1) % len(D)]) / 4 for i in range(len(D))]     # 角を丸める
        ph = rr.uniform(0, 6); chips = [(rr.randrange(len(D)), rr.randint(2, 5)) for _ in range(4)]
        out = []
        for i in range(len(D)):
            t_ = (D[(i + 1) % len(D)] - D[i - 1]).normalized(); nn = Vector((t_.y, -t_.x))
            w = amp * (math.sin(i * .45 + ph) * .6 + rr.uniform(-.4, .4))
            for c, L in chips:
                if 0 <= (i - c) % len(D) < L: w += amp * 1.6
            out.append(tuple(D[i] + nn * w))
        return out
    def fade(ob, a, k):
        """刻印の深さにむらをつける：片側ほど浅く（彫り込み用の板を少し傾ける）"""
        ob.data.transform(Matrix.Translation((0, 0, Z0)) @ Matrix.Rotation(k, 4, Vector((-math.sin(a), math.cos(a), 0))) @ Matrix.Translation((0, 0, -Z0)))
        return ob
    cut = []
    Mz = Matrix.Translation((0, 0, Z0))
    # 柄（2本が交差）
    AG = math.radians(30)
    for a in (AG, -AG):
        cut.append(fade(plate(worn(rot(rect(-.34, .34, -.024, .024), a, 0, 0), .004, int(a * 10) + 5), .03, 0, Mz), a, .02))
    # ツルハシの頭（三日月形）：柄の右上端
    a = AG; hx, hy = .31 * math.cos(a), .31 * math.sin(a)
    pick = []
    for i in range(25):
        t = -1 + 2 * i / 24; pick.append((t * .17, .034 - .07 * t * t))
    for i in range(24, -1, -1):
        t = -1 + 2 * i / 24; pick.append((t * .17 * .93, -.03 - .05 * t * t))
    cut.append(fade(plate(worn(rot(pick, a + math.pi / 2, hx, hy), .004, 8), .03, 0, Mz), a, -.022))
    # 金槌の頭：もう一本の柄の左上端
    a = math.pi - AG; hx, hy = .31 * math.cos(a), .31 * math.sin(a)
    cut.append(fade(plate(worn(rot(rect(-.13, .13, -.055, .055), a + math.pi / 2, hx, hy), .005, 9), .03, 0, Mz), a, .022))
    # 刻印のまわりの四角い枠（彫り込み線）
    W2, D2 = TW - .12, TD - .09
    outer = rect(-W2, W2, -D2, D2); inner = rect(-W2 + .022, W2 - .022, -D2 + .022, D2 - .022)
    cut.append(plate_h([outer, inner[::-1]], .03, 0, Mz))
    for tool in cut:
        n0 = len(ob.data.polygons)
        bo = ob.modifiers.new('bool', 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.object = tool; bo.solver = 'EXACT'
        ob2 = to_mesh(ob)
        print('INGOT CUT', n0, '->', len(ob2.data.polygons))
        ob = ob2; bpy.data.objects.remove(tool)
    set_smooth(ob.data, True)
    try: ob.data.set_sharp_from_angle(angle=math.radians(35))
    except Exception as e: print('sharp', e)
    ob = box_uv(ob, .9)
    # 彫り込みの底と壁（上面より下で、枠の内側）は黒ずんだ別素材に
    def groove(f):
        c = f.calc_center_median()
        return H - .04 < c.z < H - .007 and abs(c.x) < W2 + .01 and abs(c.y) < D2 + .01
    dk = ob.copy(); dk.data = ob.data.copy(); link(dk)
    for o, keep in ((ob, False), (dk, True)):
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if groove(f) != keep], context='FACES')
        bm.to_mesh(o.data); bm.free()
    A.add(ob, 'ingot'); A.add(dk, 'ingot_dark')
    return hero(A.finish(), .32, -.5)

# ====================== 虹色の巻貝 ======================
def conch():
    """対数らせんの管：殻頂から体層へ指数的に太くなる。肩に一周9本のとげ、らせん状の細い畝、成長線。
    最後の体層は外唇が大きく広がり、殻の内側（真珠層）は別素材の面。下側は水管溝へ細く伸びる"""
    A = Acc('conch'); k = .085; TM = 25.0; nt, nf = 260, 60
    FS = .62                                         # 肩（とげが並ぶ位置）の断面角
    SP = [TM - j * TAU / 9 for j in range(40)]        # とげの位置（θ）
    def frame_at(th, inner=False):
        g = math.exp(k * (th - TM)); er_ = Vector((math.cos(th), math.sin(th), 0))
        c = er_ * (.55 * g) + Vector((0, 0, 1.0 - 1.5 * g))     # 殻頂を長く
        rs = .5 * g; fl = 0.0
        s_ = (th - (TM - .9)) / .9
        if s_ > 0: fl = s_ * s_
        return g, er_, c, rs, fl
    def pt(th, f, inner=False):
        g, er_, c, rs, fl = frame_at(th)
        sf, cf = math.sin(f), math.cos(f)
        el = 1.0 + (.5 if sf < 0 else .1) * abs(sf) ** 1.5       # 下は水管溝へ少し長く
        rr = rs * (1 + .16 * fl * max(0.0, cf + .2))                # 外唇は少しだけ張り出す
        d = (er_ * cf + Vector((0, 0, sf * el))) * rr
        n = (er_ * cf * el + Vector((0, 0, sf))).normalized()
        if not inner:
            sp = sum(math.exp(-((th - t0) / .085) ** 2) for t0 in SP if abs(th - t0) < .4)
            spike = .85 * sp * math.exp(-((f - FS) / .19) ** 2) * (1 - .6 * fl)
            knob = .18 * sp * math.exp(-((f + .25) / .25) ** 2) * (1 - fl)
            cord = .025 * math.sin(f * 22) + .02 * math.sin(th * 55) * (.5 + .5 * math.sin(th * 3.1))
            return c + d + n * rs * (spike + knob + cord)
        return c + d * .86 - n * rs * .02
    th0 = TM - 3.6
    def grid(inner, t_start):
        P = []; UV = []
        for i in range(nt + 1):
            th = t_start + (TM - t_start) * (1 - (1 - i / nt) ** 1.5)   # 太い体層ほど細かく（とげが崩れないよう）
            row = []
            for j in range(nf):
                f = -math.pi + TAU * j / nf
                row.append(pt(th, f, inner)); UV.append((i / nt * 4, j / nf))
            P.append(row)
        return P, UV
    def faces(nu, nv, flip, closed=True):
        F = []
        for i in range(nu - 1):
            for j in range(nv):
                j2 = (j + 1) % nv
                a, b, c_, d = i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j2, i * nv + j2
                F.append((a, d, c_, b) if flip else (a, b, c_, d))
        return F
    Po, UVo = grid(False, .6)
    # 殻頂は小さく閉じる
    ob = mk_uv([p for r in Po for p in r], faces(nt + 1, nf, False), UVo, merge_seam=False)
    A.add(ob, 'shell')
    Pi, UVi = grid(True, th0)
    A.add(mk_uv([p for r in Pi for p in r], faces(nt + 1, nf, True), UVi, merge_seam=False), 'nacre')
    # 唇（外と内をつなぐ帯）
    V = []; F = []
    for j in range(nf):
        V += [Po[-1][j], Pi[-1][j]]
    for j in range(nf):
        a = 2 * j; b = 2 * ((j + 1) % nf); F.append((a, b, b + 1, a + 1))
    A.add(mk_uv(V, F, [(0, 0)] * len(V), merge_seam=False), 'nacre')
    # 殻頂の先端キャップ
    tip = pt(.6, 0); c0 = frame_at(.6)[2] + Vector((0, 0, .02))
    A.add(mk([c0] + Po[0], [(0, j + 2 if j + 1 < nf else 1, j + 1) for j in range(nf)], True), 'shell')
    root = A.finish()
    # 殻口が正面（-Y）を向くように：最後の接線方向を -Y へ、軸を少し傾けて横向きに
    tg = Vector((-math.sin(TM), math.cos(TM), 0))
    yaw = math.atan2(-1, 0) - math.atan2(tg.y, tg.x)
    for ch in root.children:
        ch.data.transform(Matrix.Rotation(yaw + .75, 4, 'Z'))
        ch.data.transform(Matrix.Rotation(-1.15, 4, 'Y'))
        ch.data.transform(Matrix.Scale(-1, 4, Vector((1, 0, 0))))   # 参考画像と同じ向き（殻口が左、殻頂が右）に鏡像
        ch.data.flip_normals()
        ch.data.transform(Matrix.Rotation(.4, 4, 'Y'))       # 殻頂を右へ寝かせる
        import os
        ch.data.transform(Matrix.Rotation(float(os.environ.get('CONCH_RX', '0')), 4, 'X'))
    return hero(root, .12, 0)

# ====================== 翠の秘薬 ======================
def potion():
    """参考画像の瓶：たまねぎ形にふくらんだ胴を縦の平らな面（10 面）で面取りし、下へすぼまって厚い台に乗る。
    短い首と、張り出した厚い口。中に光る緑の液体と光の粒。大きなコルク栓、首に巻いた麻ひも、右に吊るした古い札"""
    import random
    rnd = random.Random(12); A = Acc('potion')
    NF = 10
    def sqf(th, z):
        """断面の形：胴は 10 面の多角形（面の中心が正面）、首へ向かって丸くなる"""
        w = min(1.0, max(0.0, (1.24 - z) / .1))
        a = (th - math.pi / 2) % (TAU / NF) - math.pi / NF
        return 1 + w * (math.cos(math.pi / NF) / math.cos(a) - 1)
    def bmod(th, j, r, z): return r * sqf(th, z), z
    outer = [(.0005, 0.0), (.46, 0.0), (.53, .02), (.56, .07), (.55, .13), (.54, .16), (.57, .22), (.62, .33), (.665, .45), (.70, .60), (.712, .76),
             (.695, .90), (.64, 1.02), (.53, 1.12), (.38, 1.20), (.25, 1.25), (.225, 1.29), (.225, 1.40), (.27, 1.415), (.36, 1.43), (.39, 1.47),
             (.39, 1.53), (.36, 1.565), (.24, 1.578), (.19, 1.565)]
    inner = [(.172, 1.55), (.172, 1.42), (.172, 1.29), (.20, 1.22), (.33, 1.15), (.49, 1.07), (.60, .97), (.655, .86), (.665, .74), (.652, .60),
             (.62, .46), (.575, .34), (.53, .24), (.50, .17), (.45, .14), (.35, .13), (.0005, .13)]
    prof = [tuple(p)[:2] for p in catmull([Vector(p) for p in outer], 3)] + [tuple(p)[:2] for p in catmull([Vector(p) for p in inner], 3)]
    A.add(lathe(prof, 160, bmod), 'bottle_glass')
    # 液体（内面より少し内側、肩の上まで。液面は平ら）
    liq = [(.0005, .145), (.40, .145), (.47, .17), (.51, .24), (.555, .34), (.60, .46), (.632, .60), (.645, .74), (.635, .86), (.58, .97), (.0005, .97)]
    lp = [tuple(p)[:2] for p in catmull([Vector(p) for p in liq[:-1]], 3)] + [liq[-1]]
    A.add(lathe(lp, 160, bmod), 'potion')
    def liq_r(z):
        for (r0, z0), (r1, z1) in zip(liq[1:-2], liq[2:-1]):
            if z0 <= z <= z1: return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
        return .4
    # 光の粒（液の中に散らばる）
    sp = []
    while len(sp) < 110:
        p = Vector((rnd.uniform(-.65, .65), rnd.uniform(-.65, .65), rnd.uniform(.18, .64)))   # 液は半分より少し上まで（ゲームで液面を決める）なので、粒もその下だけ
        th = math.atan2(p.y, p.x)
        if p.xy.length < liq_r(p.z) * .88 * sqf(th, p.z):
            bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rnd.uniform(.004, .011) * (2 if rnd.random() < .12 else 1))
            bmesh.ops.translate(bm, verts=bm.verts, vec=p)
            me = bpy.data.meshes.new('s'); bm.to_mesh(me); bm.free(); sp.append(link(bpy.data.objects.new('s', me)))
    A.add(merge(sp), 'potion_spark')
    # コルク（首の中に差し込み、上は口より太い）
    def cmod(th, j, r, z): return r * (1 + .012 * math.sin(7 * th + z * 9)), z
    A.add(lathe_uv([(.0005, 1.40), (.162, 1.40), (.168, 1.56), (.25, 1.575), (.264, 1.61), (.27, 1.79), (.258, 1.82), (.22, 1.832), (.0005, 1.835)], 72, cmod), 'cork')
    # 首に巻いた麻ひも（2本撚り×4周）と結び目
    ROPE_R = .25                               # 首（半径 .225）より外に巻く
    for strand in range(2):
        P = []
        for i in range(420):
            t = i / 419; a = t * TAU * 4; z = 1.275 + .11 * t + .012 * math.sin(a * .5)
            tw = a * 5 + strand * math.pi
            P.append(Vector((math.cos(a) * (ROPE_R + .01 * math.cos(tw)), math.sin(a) * (ROPE_R + .01 * math.cos(tw)), z + .01 * math.sin(tw))))
        A.add(tube(P, .0135, bres=2), 'rope')
    az = math.radians(-20); dr = Vector((math.cos(az), math.sin(az), 0))
    knot = dr * (ROPE_R + .03) + Vector((0, 0, 1.33))
    A.add(beads([knot, knot + Vector((0, 0, .03)) + dr * .01], .03, 12, 8), 'rope')
    # 札：右手前に大きく吊るす。角を落とした長方形、上に金属の輪の穴
    fw = Vector((1, 0, 0)); up = Z                  # 札は瓶の右の側面に平行に沿わせる
    side = up.cross(fw).normalized()
    tilt = Matrix.Rotation(.16, 3, fw); sx, sz = tilt @ side, tilt @ up
    Wt, Ht = .19, .27
    c0 = Vector((.80, -.04, .66))
    hole = c0 + sz * (Ht * .74)
    # 結び目から札の穴へ垂れるひも（2本）
    for o, sag in ((-1, 0.0), (1, .028)):                      # 2本は結び目と札の穴でだけ寄り、途中は自然に離れて少し垂れ方も違う
        dh = Vector((hole.x, hole.y, 0)).normalized()          # 肩の上をなぞって外側へ下り、札の穴へ（瓶の中を通らない）
        q = lambda r, z: dh * r + Vector((0, 0, z))
        pts = [knot, q(.40, 1.25), q(.60, 1.12), q(.74, .99), q(.80, .9), hole + fw * .012]
        spread = [.008, .03, .045, .05, .038, .006]
        drop = [0, .3, .7, 1, .7, 0]
        A.add(tube(catmull([p + sx * (o * w) - Vector((0, 0, sag * d)) + dh * (sag * d * .4) for p, w, d in zip(pts, spread, drop)], 8), .008, bres=1), 'rope')
    nu, nv = 10, 14; P = []
    for i in range(nu + 1):
        row = []
        for j in range(nv + 1):
            u = -1 + 2 * i / nu; v = -1 + 2 * j / nv
            bend = -.012 * (1 - u * u) + .006 * v + .006 * math.sin(5 * u + 3 * v)
            cut = .3 * max(0.0, v - .7) / .3          # 上の角を斜めに落とす
            row.append(c0 + sx * (u * Wt * (1 - cut)) + sz * (v * Ht) + fw * bend)
        P.append(row)
    A.add(solidify(grid_uv(P, flip=True), .007, 0), 'tag')
    ring = [hole + (sx * math.cos(t) + sz * math.sin(t)) * .03 - fw * .004 for t in [TAU * i / 24 for i in range(24)]]
    A.add(tube(ring, .008, cyclic=True, bres=1), 'gold')
    return hero(A.finish(), .12, 0)

WAVE4 = {'pirate_hat': pirate_hat, 'vase': vase, 'treasure_map': treasure_map, 'silver_ingot': silver_ingot, 'conch': conch, 'potion': potion}
