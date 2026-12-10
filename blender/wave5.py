# 第5弾：冬の宝物（氷の雪の結晶・聖夜の贈り物・金の鐘・雪のケープ）
# treasures.py から wave4.py の後に exec される（ell, boolop, strip などは wave4/ここで定義）。各宝物は正面が -Y。
import random

for k, v in {'ice': ((.55, .7, 1), 0, .05), 'ice_core': ((.85, .93, 1), 0, .1), 'gift_paper': ((.1, .45, .2), 0, .4),
             'ribbon': ((.8, .05, .08), 0, .3), 'holly': ((.05, .35, .1), 0, .3), 'berry': ((.8, .03, .05), 0, .15), 'berry_tip': ((.08, .05, .03), 0, .6),
             'cape_cloth': ((.1, .2, .7), 0, .7), 'cape_lining': ((.05, .1, .4), 0, .8), 'fur': ((1, 1, 1), 0, 1)}.items():
    M[k] = get_mat(k, *v)
UVKEEP |= {'gift_paper', 'ribbon', 'cape_cloth', 'fur', 'ice'}

def facet_bar(a, b, w, t, k0=.22, k1=.78):
    """a→b の細長い結晶（断面はひし形、両端は尖る）。雪の結晶の面（XZ）に置き、厚みは Y。面はフラット"""
    a, b = Vector(a), Vector(b); d = b - a; L = d.length; d.normalize()
    Y = Vector((0, 1, 0)); s = d.cross(Y).normalized()
    V = [a, b]
    for k in (k0, k1):
        c = a + d * L * k
        V += [c + s * w, c + Y * t, c - s * w, c - Y * t]
    F = []
    for i in range(4):
        j = (i + 1) % 4
        F += [(0, 2 + j, 2 + i), (2 + i, 2 + j, 6 + j, 6 + i), (1, 6 + i, 6 + j)]
    return clean(mk(V, F, False), True)

def strip(path, wdir, w, cyclic=False, uscale=2.0):
    """path に沿った平たい帯。wdir は幅方向（ベクトル、または t, p を受ける関数）。UV：u＝長さ、v＝横（0..1）"""
    pts = list(path) + ([path[0]] if cyclic else [])
    L = [0.0]
    for i in range(1, len(pts)): L.append(L[-1] + (pts[i] - pts[i - 1]).length)
    V = []; UV = []; F = []
    for i, p in enumerate(pts):
        wd = wdir(i / (len(pts) - 1), p) if callable(wdir) else wdir
        ww = w(i / (len(pts) - 1)) if callable(w) else w
        V += [p - wd * ww, p + wd * ww]; UV += [(L[i] * uscale, 0), (L[i] * uscale, 1)]
    for i in range(len(pts) - 1):
        F.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    return mk_uv(V, F, UV, True, False)

def holly_leaf(L=.3, W=.11, n=4):
    """ぎざぎざのヒイラギの葉の輪郭（x：長さ方向 0..L、y：幅）"""
    out = []
    for side in (1, -1):
        rng = range(2 * n + 1) if side > 0 else range(2 * n, -1, -1)
        for k in rng:
            t = k / (2 * n); x = t * L; w = W * math.sin(math.pi * t) ** .7
            if k % 2 == 1: w *= 1.25          # とげ
            else: w *= .78
            out.append((x, side * w))
    return out

def holly_leaf_mesh(L, W, n=4, droop=.1, wave=.3, seed=0):
    """本物のヒイラギの葉：卵形で、縁はとげの間が内側へえぐれ、とげは交互に上下へ波打つ。中央の筋で浅く折れ、先は垂れる。
    ローカル座標：y＝長さ（0..L）、x＝幅、z＝表の向き"""
    NT, NS = 44, 12; V = []; UV = []; F = []
    ph = (seed * .37) % 1.0
    def m(t):                                             # 縁までの半幅
        base = W * math.sin(math.pi * min(1.0, t) ** .8) ** .75
        f = (n * t + ph * .3) % 1.0
        fade = min(1.0, t / .22)
        return base * (1 - .26 * fade * math.sin(math.pi * f) ** .5)
    def z(x, t, side):
        mm = max(m(t), 1e-5); sn = abs(x) / mm
        fold = .3 * (math.sqrt(x * x + .00015) - .0122)   # 中央の筋で浅いV字に折れる
        wv = wave * mm * sn * sn * math.sin(math.pi * (n * t + ph * .3) + side * math.pi / 2) * min(1.0, t / .25)
        return fold + wv - droop * L * t * t
    for i in range(NT + 1):
        t = i / NT; mm = m(t)
        for j in range(NS + 1):
            s_ = -1 + 2 * j / NS; x = s_ * mm
            V.append(Vector((x, t * L, z(x, t, 1 if s_ > 0 else -1)))); UV.append((t, (s_ + 1) / 2))
    for i in range(NT):
        for j in range(NS):
            a_ = i * (NS + 1) + j; F.append((a_, a_ + 1, a_ + NS + 2, a_ + NS + 1))
    ob = solidify(mk_uv(V, F, UV, True, False), .007 * L / .3, 0, False)
    # 中央の筋（浮き出た葉脈）と、付け根の短い葉柄
    rib = [Vector((0, -.07 * L, z(0, 0, 1) - .006))] + [Vector((0, t * L, z(0, t, 1) + .0035 * L / .3)) for t in [k / 20 * .9 for k in range(21)]]
    radii = [1.0] + [1.0 - .75 * k / 20 for k in range(21)]
    vein = tube(rib, .0075 * L / .3, radii=radii, bres=2)
    return ob, vein

def drape(obs, under, n, margin=.006, reach=.18, it=14):
    """葉を下の面（リボン・箱）の上へそっと乗せる：n の向きに上から光線を当て、面より下に入った所を持ち上げる。
    持ち上げ量はメッシュの上でなめらかに広げ、折れ目を作らない"""
    from mathutils.bvhtree import BVHTree
    V = []; P = []
    for o in under:
        b = len(V); V += [v.co.copy() for v in o.data.vertices]; P += [[b + i for i in pl.vertices] for pl in o.data.polygons]
    if not P: return
    T = BVHTree.FromPolygons(V, P)
    for ob in obs:
        vs = ob.data.vertices; L = [0.0] * len(vs)
        for i, v in enumerate(vs):
            o_ = v.co + n * reach; h, _, _, dist = T.ray_cast(o_, -n, reach + .05)
            if h is not None:
                need = (h - v.co).dot(n) + margin
                if need > 0: L[i] = need
        nb = [[] for _ in vs]
        for e in ob.data.edges:
            a, b = e.vertices; nb[a].append(b); nb[b].append(a)
        L0 = L[:]
        for _ in range(it):
            L = [max(L0[i], sum(L[j] for j in nb[i]) / len(nb[i])) if nb[i] else L0[i] for i in range(len(L))]
        for i, v in enumerate(vs): v.co = v.co + n * L[i]

def holly_cluster(A, c, up, fw, n_leaf=3, n_berry=3, sc=1.0, lean=0.0, droop=.1, sink=0.0, lsc=1.0, under=None):
    """ヒイラギの葉と赤い実。葉の付け根は実の下に集め（結び目に差し込む）、lean で葉先を結び目の面へ寄せる"""
    up = Vector(up).normalized(); fw = Vector(fw).normalized(); sd = up.cross(fw).normalized()
    angs = [(-38, 0), (38, 1), (178, 2)] if n_leaf == 3 else [(-32, 0), (32, 1)]
    for a, k in angs:
        a = math.radians(a)
        d = (sd * math.cos(a) + up * math.sin(a) * .55 + fw * lean).normalized()
        nrm = (fw - d * fw.dot(d)).normalized()
        nrm = Matrix.Rotation((.18, -.22, .12)[k], 3, d) @ nrm           # 葉ごとに少しねじる（自然な向き）
        L = (.31, .29, .27)[k] * sc
        Mx = frame(c - d * .02 * sc - fw * sink * sc, nrm, d)
        ob, vein = holly_leaf_mesh(L * lsc, .125 * sc * lsc, 4, droop, .32, k)
        for o in (ob, vein):
            for v in o.data.vertices: v.co = Mx @ v.co
        if under: drape([ob, vein], under, fw)                        # リボンや箱を貫かず、上に乗せる
        for o in (ob, vein): A.add(o, 'holly')
    # 実：大きさに少し差をつけ、互いに寄せて、先に黒い萼（がく）の点
    sz = (.046, .042, .04)
    pts = []
    for k in range(n_berry):
        an = TAU * k / n_berry + .4
        pts.append((c + fw * (sz[k] * .8 - sink * .5) * sc + (sd * math.cos(an) + up * math.sin(an)) * .043 * sc, sz[k] * sc))
    for q, r in pts:
        A.add(beads([q], r, 20, 14), 'berry')

def band(path, wdir, w, cup=.12, cyclic=False, uscale=2.0, notch=False, NC=7):
    """布のリボン帯：横断面はゆるく反った弧（cup）。UV：u＝長さ、v＝横。notch=True で先端をV字に切る"""
    pts = list(path) + ([path[0]] if cyclic else [])
    n = len(pts); L = [0.0]
    for i in range(1, n): L.append(L[-1] + (pts[i] - pts[i - 1]).length)
    V = []; UV = []; F = []
    for i, p in enumerate(pts):
        t = i / (n - 1)
        tg = (pts[min(n - 1, i + 1)] - pts[max(0, i - 1)]).normalized()
        wd = wdir(t, p, tg) if callable(wdir) else Vector(wdir)
        wd = (wd - tg * wd.dot(tg)).normalized(); nr = tg.cross(wd)
        ww = w(t) if callable(w) else w
        for c in range(NC):
            s = -1 + 2 * c / (NC - 1)
            q = p + wd * ww * s + nr * cup * ww * (1 - s * s)
            if notch and i == n - 1: q = q + tg * ww * .85 * abs(s)
            V.append(q); UV.append((L[i] * uscale, (s + 1) / 2))
    for i in range(n - 1):
        for c in range(NC - 1):
            a = i * NC + c; F.append((a, a + NC, a + NC + 1, a + 1))
    return mk_uv(V, F, UV, True, False)

def bow(A, c, up, fw, span=.6, w=.09, tail=None, sc=1.0, yaw=0.0, small=False, rise=.1, tail_fixed=False, avoid=None, dep=.09, tail_flat=False, tail_frame=None, w0=None, pinch=0.0, mirror=False):
    """布リボンの蝶結び。輪は本物のリボンのように、結び目から手前の層で外へ出て、外の端で折り返し、奥の層で戻る。
    手前の層は少し上、奥の層は少し下にずらして上下に重なって見え、真ん中（結び目）は帯を絞って潰す。
    中央は小さく巻いた結び目、そこから左右斜め下へ幅広の端がV字に切れて垂れる。avoid：頂点を他の物から押し出す関数"""
    up = Vector(up).normalized(); fw = Vector(fw).normalized(); sd = up.cross(fw).normalized()
    sd0, fw0 = sd.copy(), fw.copy()
    R = Matrix.Rotation(yaw, 3, up); sd, fw = R @ sd, R @ fw
    T = .008 * sc
    P = lambda x, z, y=0.0: c + (sd * x + up * z - fw * y) * sc
    def put(ob, soft=False):
        ob = solidify(ob, T, 0, even=False)
        if avoid:
            vs = ob.data.vertices
            if not soft:
                for v in vs: v.co = avoid(v.co)
            else:
                # 当たった所だけを押すとくぼみ・折れ線ができるので、輪全体を結び目から外へ向かってなめらかに持ち上げる（形は崩さない）
                co = [v.co.copy() for v in vs]
                def tt(q): return min(max((abs((q - c).dot(sd)) / sc - .04) / (span - .04), 0.0), 1.0)
                def g(q):                                         # 結び目 0 → 輪の外端 1 のなめらかな重み
                    t = tt(q); return t * t * (3 - 2 * t)
                f = 0.0
                for _ in range(4):                                # 持ち上げた後もふたに当たらなくなるまで量を増やす
                    hit = 0.0
                    for q in co:
                        if tt(q) < .35: continue                  # 結び目の際は下の一括処理で（ここで持ち上げ量を決めると輪全体が浮く）
                        q2 = q + Vector((0, 0, f * g(q))); dz = avoid(q2).z - q2.z
                        if dz > 1e-6: hit = max(hit, dz / g(q))
                    if hit <= 0: break
                    f += hit
                for v, q in zip(vs, co): v.co = avoid(q + Vector((0, 0, f * g(q))))
        A.add(ob, 'ribbon')
    def mirrored(ob):
        """結び目を通る左右の面で鏡に映した複製（面の向きも裏返す）"""
        me = ob.data.copy()
        for v in me.vertices:
            v.co = v.co - sd * (2 * (v.co - c).dot(sd))
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.reverse_faces(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
        return link(bpy.data.objects.new('m', me))
    for sg in ((-1,) if mirror else (1, -1)):
        if w0 is not None:
            # 箱の上の蝶結び：上の層・下の層を結び目から外へ平行にのばし、外端を半円の曲線1本でつなぐ（折れ・段差・くぼみなし）
            Df, Db = dep * .62, .03                               # 手前（上）の層・奥（下）の層の離れ量
            r = (Df + Db) / 2; xe = span - r; yc = (Db - Df) / 2
            path = []; uu = []
            def lay(t, sgn):                                      # t：結び目0→外端1、外端で x 方向に平行（接線が曲線と一致）
                b_ = math.sin(t * math.pi / 2)
                y = (-Df if sgn > 0 else Db) * b_ - .02 * t
                return .04 + (xe - .04) * t, rise * (1 - (1 - t) ** 2), y
            NA, NB = 70, 40
            for k in range(NA):                                   # 上の層（外へ）
                t = k / NA; x, z, y = lay(t, 1); path.append(P(sg * x, z, y)); uu.append(t)
            for k in range(NB + 1):                               # 外端の半円
                ph = math.pi * k / NB
                path.append(P(sg * (xe + r * math.sin(ph)), rise, yc - .02 - r * math.cos(ph))); uu.append(1.0)
            for k in range(NA - 1, -1, -1):                       # 下の層（結び目へ戻る）
                t = k / NA; x, z, y = lay(t, -1); path.append(P(sg * x, z, y)); uu.append(t)
            M = len(path) - 1
            def ww(t):
                u = uu[min(M, max(0, round(t * M)))]
                return w0 + (w - w0) * u ** .55                   # 結び目の高さと同じ幅から広げる
        else:
            N = 80; path = []
            for k in range(N + 1):
                th = TAU * k / N; u = (1 - math.cos(th)) / 2      # 0：結び目 → 1：外の折り返し
                s = math.sin(th) * u ** .5                        # ＋：手前の層、－：奥の層
                x = .04 + (span - .04) * u
                y = -dep * s + .04 * u                            # 手前の層は前へ、奥の層は後ろへ
                z = rise * u ** 1.3 + .1 * s                      # 手前の層は上、奥の層は下にずれて重なる
                path.append(P(sg * x, z, y))
            def ww(t):
                u = (1 - math.cos(TAU * t)) / 2
                return w * (.22 + .78 * u ** .5)                  # 結び目で絞る
        def wd(t, p, tg):
            return up - tg * up.dot(tg)                           # 帯の幅はほぼ上下（正面を向いた面）
        ob = band(path, wd, ww, cup=.1, uscale=1.4, NC=9)
        if pinch:
            # 輪の外端の真ん中だけを内側へ寄せる（上下の角は残り、Σのように少しくびれる）
            for v in ob.data.vertices:
                q = v.co - c; x = q.dot(sd); ax = abs(x) / sc
                f = min(max((ax - span * .55) / (span * .45), 0.0), 1.0); f = f * f * (3 - 2 * f)
                if f <= 0: continue
                vd = min(max((q.dot(up) - rise * sc) / (w * sc * .5), -1.0), 1.0)
                v.co = v.co - sd * (math.copysign(1, x) * pinch * sc * f * (1 - vd * vd) ** 1.5)
        if mirror:
            ob2 = mirrored(ob); put(ob, soft=w0 is not None); put(ob2, soft=w0 is not None)
        else:
            put(ob, soft=w0 is not None)
    # 結び目：左右の軸のまわりに帯を巻く（小さく、ふっくら）
    kp = [c + (up * math.cos(TAU * k / 32) * .07 - fw * math.sin(TAU * k / 32) * .06) * sc for k in range(32)]
    put(band(kp, sd, w * sc * .55, cup=.3, cyclic=True, uscale=1.4))
    if tail:
        if tail_fixed:                         # 端は箱の向きに合わせて置く（結びの向きとは別）
            sd, fw = sd0, fw0
        if tail_frame:                         # 端だけ別の向き（sd, up, fw）で置く
            sd, up, fw = (Vector(v).normalized() for v in tail_frame)
        for sg in ((-1,) if mirror else (1, -1)):
            path = catmull([P(sg * .03, -.04, -.02)] + [P(sg * x, z, y) for x, z, y in tail], 12)
            def wd(t, p, tg, sg=sg):
                if tail_flat:                  # 箱のふたに寝かせてぴったり沿わせる（幅は水平）
                    return tg.cross(up).normalized()
                base = tg.cross(fw).normalized()
                tw = .55 * math.sin(t * math.pi * 1.2) * sg
                return base * math.cos(tw) + fw * math.sin(tw)
            tb = band(path, wd, lambda t: w * sc * (.6 + .25 * t), cup=.15, uscale=1.4, notch=True, NC=9)
            if mirror:
                tb2 = mirrored(tb); put(tb); put(tb2)
            else:
                put(tb)

def shard(a, b, w, t, k0=.2, k1=.8, e=.008):
    """平たい氷の結晶片：両端が尖った六角の板で、中央に稜線（上下）。縁にも少し厚み。面はフラット"""
    a, b = Vector(a), Vector(b); d = b - a; L = d.length; d.normalize()
    Y = Vector((0, 1, 0)); s = d.cross(Y).normalized()
    V = [a, b]
    for k in (k0, k1):
        c = a + d * L * k
        V += [c - s * w + Y * e, c - s * w - Y * e, c + s * w + Y * e, c + s * w - Y * e]
    for k in (k0, k1):
        c = a + d * L * k
        V += [c + Y * t, c - Y * t]
    # 添字：L0t2 L0b3 R0t4 R0b5 / L1t6 L1b7 R1t8 R1b9 / T0 10 B0 11 T1 12 B1 13
    F = [(0, 2, 10), (0, 10, 4), (2, 6, 12, 10), (10, 12, 8, 4), (6, 1, 12), (12, 1, 8),
         (0, 11, 3), (0, 5, 11), (3, 11, 13, 7), (11, 5, 9, 13), (7, 13, 1), (13, 9, 1),
         (0, 3, 2), (2, 3, 7, 6), (6, 7, 1), (0, 4, 5), (4, 8, 9, 5), (8, 1, 9)]
    return clean(mk(V, F, False), True)

def snowflake():
    """参考画像の雪の結晶：六方の幅広い氷の刃。中心は12角の星、腕の根元に小さな枝、中ほどに大きな羽のような枝、
    先は3枚の結晶が冠のように開く。どの片も稜線と面の立ったカットガラスのような板"""
    A = Acc('snowflake'); parts = []
    P = lambda r, a: Vector((r * math.cos(a), 0, r * math.sin(a)))
    for k in range(6):
        a = math.pi / 2 + k * math.pi / 3
        parts.append(shard(P(.12, a), P(.9, a), .13, .08, .12, .86))
        for sg in (1, -1):
            ang = lambda deg: a + sg * math.radians(deg)
            b0 = P(.26, a); parts.append(shard(b0, b0 + P(.2, ang(62)), .065, .05, .3, .62))
            b0 = P(.42, a); parts.append(shard(b0, b0 + P(.4, ang(50)), .15, .085, .3, .6))
            b0 = P(.76, a); parts.append(shard(b0, b0 + P(.36, ang(33)), .135, .08, .35, .58))
        parts.append(shard(P(.7, a), P(1.26, a), .17, .095, .4, .6))
    # 中心：12角の星（中央が盛り上がるカット）と、腕の間をつなぐ小さな板
    for k in range(6):
        a = math.pi / 2 + math.pi / 6 + k * math.pi / 3
        parts.append(shard(P(.05, a), P(.3, a), .07, .05, .35, .6))
    star = []
    for k in range(12):
        r = .26 if k % 2 == 0 else .16; star.append(P(r, math.pi / 2 + k * math.pi / 6))
    V = [Vector((0, -.11, 0)), Vector((0, .11, 0))]
    for p in star: V += [p + Vector((0, .014, 0)), p - Vector((0, .014, 0))]
    F = []
    for i in range(12):
        j = (i + 1) % 12; ti, bi, tj, bj = 2 + 2 * i, 3 + 2 * i, 2 + 2 * j, 3 + 2 * j
        F += [(1, ti, tj), (0, bj, bi), (ti, bi, bj, tj)]
    parts.append(clean(mk(V, F, False), True))
    A.add(box_uv(merge(parts), 2.2), 'ice')
    A.add(beads([Vector((0, -.1, 0))], .035, 16, 10), 'ice_core')
    return hero(A.finish(), .12, 0)

# ====================== 聖夜の贈り物 ======================
def gift_box():
    """緑の包み紙（金の雪の結晶と星）、ふたは少し大きい。赤いサテンのリボン（金の縁線）を十字にかけ、上に大きな蝶結びとヒイラギ"""
    A = Acc('gift_box')
    def rbox(x, y, z0, z1, bev):
        ob = box(-x, x, -y, y, z0, z1)
        b = ob.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 3; b.limit_method = 'NONE'
        ob = to_mesh(ob); set_smooth(ob.data, True)
        try: ob.data.set_sharp_from_angle(angle=math.radians(40))
        except Exception as e: print('sharp', e)
        return box_uv(ob, .95)
    A.add(rbox(.5, .5, 0, .66, .03), 'gift_paper')
    A.add(rbox(.535, .535, .6, .86, .025), 'gift_paper')
    # 十字のリボン（箱の外形に沿って一周）
    e = .008
    half = [(0, -e), (.5 + e, -e), (.5 + e, .6 - e), (.535 + e, .6 - e), (.535 + e, .86 + e), (0, .86 + e)]
    loop = half + [(-r, z) for r, z in reversed(half[1:-1])]
    for k, (ax, wv) in enumerate(((Vector((1, 0, 0)), Vector((0, 1, 0))), (Vector((0, 1, 0)), Vector((1, 0, 0))))):
        oo = .004 * k
        path = [ax * (r + (oo if r > 0 else -oo if r < 0 else 0)) + Z * (z + (oo if z > .5 else -oo)) for r, z in loop]
        A.add(solidify(strip(path, wv, .1, cyclic=True, uscale=1.2), .01, 0), 'ribbon')
    # 蝶結び（少し斜め）と、手前へ垂れる端
    c = Vector((0, 0, .935))                     # 結び目の下側がふたのリボンに付く高さ
    def avoid(p, m=.006):
        for hx, z0, z1 in ((.535 + .02, .6, .86 + .02), (.5 + .02, 0, .66)):
            H = hx + m; top = z1 + m
            if abs(p.x) < H and abs(p.y) < H and z0 - m < p.z < top:
                d = {'x': H - abs(p.x), 'y': H - abs(p.y), 'z': top - p.z}; k = min(d, key=d.get)
                p = p.copy()
                if k == 'x': p.x = math.copysign(H, p.x)
                elif k == 'y': p.y = math.copysign(H, p.y)
                else: p.z = top
        return p
    # 蝶結び全体を後ろへ60°倒し、結び目とヒイラギが上を向くようにする（向きは正面のカメラ側へ .55 回す）
    fh = Vector((math.sin(.55), -math.cos(.55), 0)); tilt = math.radians(60)
    bfw = (fh * math.cos(tilt) + Z * math.sin(tilt)).normalized(); bup = (-fh * math.sin(tilt) + Z * math.cos(tilt)).normalized()
    bow(A, c, bup, bfw, span=.5, w=.13, sc=1.0, yaw=0, rise=.12, avoid=avoid, w0=.068, dep=.16,
        tail_flat=True, tail_frame=(Vector((1, 0, 0)), Z, Vector((0, -1, 0))),
        tail=[(.09, -.043, -.12), (.17, -.043, -.24), (.23, -.043, -.34)])      # 端は短く、ふたの上に寝かせる
    # ヒイラギは結び目の上に、葉と実が上を向くように寝かせて置く
    holly_cluster(A, c + bfw * .062, bup, bfw, 3, 3, 1.0, lean=-.16, droop=.16, sink=.012, lsc=1.0,
                  under=A.parts.get('ribbon', []) + A.parts.get('gift_paper', []))   # 結び目の上に沿わせ、浮かせない
    return hero(A.finish(), .32, -.55)

# ====================== 聖夜の金の鐘 ======================
def bell():
    """磨かれた金の鐘：肩の丸い頭、裾へ大きく広がり厚い縁。帯の段、中に吊った舌（下からのぞく）。上に赤いリボンの蝶結びとヒイラギ"""
    A = Acc('bell')
    out = [(.0005, 1.2), (.14, 1.19), (.26, 1.15), (.33, 1.07), (.36, .95), (.37, .82), (.4, .66), (.46, .5), (.54, .35), (.61, .22), (.66, .13),
           (.7, .07), (.72, .03), (.71, -.005), (.67, -.02)]
    inn = [(.62, -.005), (.61, .06), (.56, .18), (.49, .33), (.43, .48), (.37, .65), (.33, .82), (.31, .96), (.25, 1.08), (.0005, 1.12)]
    prof = [tuple(p)[:2] for p in catmull([Vector(p) for p in out], 4)] + [tuple(p)[:2] for p in catmull([Vector(p) for p in inn], 4)]
    A.add(lathe(prof, 128), 'gold')
    for z, r, rr in ((.92, .365, .016), (.86, .37, .01), (.2, .628, .014), (.12, .672, .016)):
        A.add(lathe(loop(r, z, rr, 12), 96, closed=True), 'gold')
    # 頭の吊り輪
    A.add(lathe([(.0005, 1.19), (.09, 1.19), (.1, 1.23), (.07, 1.27), (.0005, 1.28)], 48), 'gold')
    A.add(tube([Vector((.11 * math.cos(TAU * i / 40), 0, 1.38 + .11 * math.sin(TAU * i / 40))) for i in range(40)], .035, cyclic=True, bres=3), 'gold')
    # 舌（棒と、どんぐり形の玉）
    A.add(tube([Vector((0, 0, 1.08)), Vector((0, 0, .16))], .03, bres=2), 'gold')     # 舌の棒は少し短く
    A.add(lathe([(.0005, .18), (.06, .16), (.115, .08), (.13, 0), (.115, -.08), (.07, -.14), (.03, -.17), (.0005, -.18)], 40), 'gold')
    # リボンの蝶結び（大きく左右へ）と、鐘の両脇へ垂れる端
    c = Vector((0, -.12, 1.38))
    po = catmull([Vector((r, 0, z)) for r, z in out], 6)
    def bell_r(z):
        best = None
        for a, b in zip(po, po[1:]):
            if min(a.z, b.z) <= z <= max(a.z, b.z) and abs(b.z - a.z) > 1e-6:
                r = a.x + (b.x - a.x) * (z - a.z) / (b.z - a.z); best = r if best is None else max(best, r)
        return best
    def avoid(p, m=.03):
        if -.03 < p.z < 1.3:
            rb = bell_r(p.z)
            if rb is not None:
                r = math.hypot(p.x, p.y)
                if r < rb + m:
                    p = p.copy(); k = (rb + m) / max(r, 1e-5); p.x *= k; p.y *= k
                    if r < 1e-5: p.y = -(rb + m)
        return p
    bow(A, c, Z, Vector((0, -1, 0)), span=.6, w=.19, sc=1.05, yaw=0, rise=.14, avoid=avoid, w0=.1, dep=.2, pinch=.03, mirror=True,   # 左側を右へ鏡写しにして左右対称。輪はプレゼントと同じ作り、外端の真ん中を少しくびれさせる
        tail=[(.12, -.1, -.03), (.26, -.26, -.06), (.42, -.44, -.08), (.53, -.59, -.06)])   # 元の長さより少し短く
    holly_cluster(A, c + Vector((0, -.1, .05)), Z, Vector((0, -1, .3)), 3, 2, .95, lsc=1.2)
    return hero(A.finish(), -.28, 0)             # 少し下から見上げる向き：鐘の中が少しのぞく

# ====================== 雪の女王のケープ ======================
def fuzz(ob, amt, seed=0):
    """毛皮：頂点を法線方向へなめらかに押し出し、ふっくらした毛の塊の起伏にする（とげにしない）"""
    rnd = random.Random(seed); me = ob.data
    for v in me.vertices:
        n = v.normal.copy(); c = v.co
        k = .2 * rnd.random() + .8 * (.5 + .5 * math.sin(c.x * 11 + c.y * 9 + c.z * 13) * math.sin(c.x * 7 - c.z * 9 + c.y * 5))
        v.co = c + n * amt * k
    return ob

def snow_cape():
    """青いビロードのケープ（白い雪の結晶模様）。肩は丸く裾へ広がり、ゆるいひだ。前は裾ほど開く。
    前端から裾まで一続きの丸い毛皮、ショール状の毛皮の襟。背中に寝かせたフード。襟元に蒼玉のブローチ、金の紐の先に毛皮の玉2つ"""
    A = Acc('snow_cape'); FRONT = -math.pi / 2; ZT = 1.3
    prof = catmull([Vector((.96, 0, 0)), Vector((.86, 0, .36)), Vector((.72, 0, .72)), Vector((.6, 0, .98)), Vector((.48, 0, 1.15)), Vector((.33, 0, 1.26)), Vector((.27, 0, ZT))], 8)
    def rad(z):
        for a, b in zip(prof, prof[1:]):
            if a.z <= z <= b.z:
                t = (z - a.z) / max(1e-6, b.z - a.z); return a.x + (b.x - a.x) * t
        return prof[-1].x if z > prof[-1].z else prof[0].x
    def opening(z): return .035 + .5 * (1 - z / ZT) ** 2.2
    def Sp(phi, z, inset=0.0):
        th = FRONT + phi; lo = (1 - z / ZT)
        fold = .045 * math.sin(7 * phi + .6) * lo ** 1.2 + .012 * math.sin(13 * phi + 1.3) * lo
        r = rad(z) * (1 + fold) - inset
        zz = z - .05 * lo * (.5 - .5 * math.cos(phi))
        return Vector((r * math.cos(th), r * math.sin(th), zz))
    ZB = 1.1                                                    # ブローチ（襟の前の合わせ目）の高さ
    def colz(phi): return ZT + .02 - (ZT + .02 - ZB) * ((1 + math.cos(phi)) / 2) ** 1.6
    NA, NZ = 180, 48
    def S(i, j, inset=0.0):
        o0 = opening(ZB); phi = o0 + (TAU - 2 * o0) * i / (NA - 1)
        z = (colz(phi) - .03) * j / (NZ - 1); o = opening(z)
        phi = o + (TAU - 2 * o) * i / (NA - 1)
        return Sp(phi, z, inset)
    A.add(grid_uv([[S(i, j) for j in range(NZ)] for i in range(NA)], uscale=4.2, vscale=1.25), 'cape_cloth')
    A.add(grid_uv([[S(i, j, .02) for j in range(NZ)] for i in range(NA)], flip=True), 'cape_lining')
    # 毛皮の縁：左の前端 → 裾 → 右の前端を一続きに。角は丸める
    jt = NZ - 3
    raw = [S(NA - 1, j, .01) for j in range(jt, 0, -1)] + [S(i, 0, .01) + Vector((0, 0, .03)) for i in range(NA - 1, -1, -1)] + [S(0, j, .01) for j in range(1, jt + 1)]
    c1, c2 = S(NA - 1, 0), S(0, 0)
    pts = [p for p in raw if (p - c1).length > .2 and (p - c2).length > .2]
    pts = resample(pts, .03)
    pts = catmull(pts[::2], 3)
    A.add(fuzz(tube(pts, .1, bres=8), .02, 1), 'fur')
    # ショール状の襟：首の後ろは高く太く、前へ回りながら胸元のブローチへ下がって細くなり、両端はブローチの裏で合わさる
    col = []; rr = []
    for k in range(161):
        phi = .1 + (TAU - .2) * k / 160; f = ((1 + math.cos(phi)) / 2) ** 1.6
        z = colz(phi) + .01; r = rad(z) * .97 + .045
        col.append(Vector((r * math.cos(FRONT + phi), r * math.sin(FRONT + phi), z))); rr.append(1 - .45 * f)
    ob = tube(col, .13, radii=rr, bres=8)
    A.add(fuzz(ob, .015, 4), 'fur')
    # 首の内側：暗い裏地で穴をふさぐ（襟の内側に見える部分）
    inner = [[Vector(((rad(colz(TAU * a / 64)) * .8 - .02 * b) * math.cos(FRONT + TAU * a / 64), (rad(colz(TAU * a / 64)) * .8 - .02 * b) * math.sin(FRONT + TAU * a / 64), colz(TAU * a / 64) - .08 - .12 * b)) for b in range(3)] for a in range(65)]
    A.add(grid_uv(inner), 'cape_lining')
    # フード：背中に寝かせた布。下はゆるく尖ったU字、背中の面に沿ってわずかにふくらむ
    NU, NV = 44, 26; zt = 1.2; D = .62
    rows = []
    for i in range(NU):
        d = -D + 2 * D * i / (NU - 1); zb = .66 + .42 * (abs(d) / D) ** 1.7
        row = []
        for j in range(NV):
            u = j / (NV - 1); z = zb + (zt - zb) * u
            bul = .05 * math.sin(math.pi * min(1, u * 1.25)) * (1 - (d / D) ** 2) ** .6 + .018
            row.append(Sp(math.pi + d, z, -bul))
        rows.append(row)
    A.add(solidify(grid_uv(rows, uscale=1.6, vscale=.9), .012, 1, even=False), 'cape_cloth')
    edge = catmull([rows[i][0] for i in range(0, NU, 2)], 3)
    A.add(tube(edge, .013, bres=2), 'cape_cloth')
    # ブローチ（金の星形台に蒼玉）。襟の前端の上に重ねる
    zb_ = ZB; bp = Vector((0, -(rad(zb_) + .14), zb_ + .01)); n = Vector((0, -1, .25)).normalized()
    Mb = frame(bp, n)
    star = [(.12 * (1 if k % 2 == 0 else .7) * math.cos(TAU * k / 16 + math.pi / 8), .12 * (1 if k % 2 == 0 else .7) * math.sin(TAU * k / 16 + math.pi / 8)) for k in range(16)]
    A.add(plate(star, .025, .01, Mb), 'gold')
    A.add(tube([Mb @ Vector((.085 * math.cos(TAU * k / 32), .085 * math.sin(TAU * k / 32), .028)) for k in range(32)], .01, cyclic=True, bres=1), 'gold')
    A.add(beads([Mb @ Vector((.115 * math.cos(TAU * k / 8 + math.pi / 8), .115 * math.sin(TAU * k / 8 + math.pi / 8), .02)) for k in range(8)], .012, 8, 6), 'gold')
    jewel(A, bp + n * .028, n, .075, .075, 'sapphire', prongs=4)
    # 金の紐：ブローチから胸の前（毛皮の外側）を通って下へ。先に金の留め具と毛皮の玉
    for sg in (1, -1):
        cps = []
        for k in range(9):
            z = zb_ - .05 - .24 * k / 8
            y = -(rad(z) * math.cos(opening(z)) + .1 + .045)
            cps.append(Vector((sg * (.025 + .05 * k / 8), min(y, bp.y + .02), z)))
        cord = catmull(cps, 4)
        A.add(tube(cord, .01, bres=2), 'gold')
        e = cord[-1]
        A.add(beads([e + Vector((0, 0, -.012))], .02, 12, 8), 'gold')
        A.add(fuzz(beads([e + Vector((sg * .01, -.01, -.1))], .085, 32, 22), .015, 6 + sg), 'fur')
    return hero(A.finish(), .12, 0)

# 雪の結晶とケープはゲームから外した（関数は残してある）
WAVE5 = {'gift_box': gift_box, 'bell': bell}
