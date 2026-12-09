# 第7弾：騎士の装備と宝飾品（星の盾・水晶の剣・翼のペンダント・ハートのペンダント・紅玉の指輪）
# treasures.py から wave6.py の後に exec される。XY 面に作り（表＝+Z、上＝+Y）、hero で表を正面（-Y）へ向ける。

for k, v in {'shield_blue': ((.06, .16, .62), 0, .3), 'strap_leather': ((.35, .17, .08), 0, .6),
             'crystal_blade': ((.8, .88, 1), 0, .05), 'grip_blue': ((.08, .2, .7), 0, .35)}.items():
    M[k] = get_mat(k, *v)

def V2(p):
    return Vector((p[0], p[1]))

def outward(P):
    """閉じた輪郭（反時計回り）の各点の外向き法線"""
    n = len(P); out = []
    for i in range(n):
        t = V2(P[(i + 1) % n]) - V2(P[i - 1])
        out.append(Vector((t.y, -t.x)).normalized())
    return out

def offset(P, d):
    N = outward(P)
    return [(p[0] + nn.x * d, p[1] + nn.y * d) for p, nn in zip(P, N)]

def sweep(P, prof, zf=lambda x, y: 0.0, smooth=True):
    """閉じた輪郭 P に沿って、断面 prof（(外向きのずれ, 高さ) の閉じた列）を掃引した枠"""
    N = outward(P); n = len(P); m = len(prof); V = []; F = []
    for p, nn in zip(P, N):
        for d, z in prof:
            x, y = p[0] + nn.x * d, p[1] + nn.y * d
            V.append((x, y, zf(p[0], p[1]) + z))
    for i in range(n):
        for j in range(m):
            a = i * m + j; b = i * m + (j + 1) % m; c = ((i + 1) % n) * m + (j + 1) % m; d_ = ((i + 1) % n) * m + j
            F.append((a, b, c, d_))
    return clean(mk(V, F, smooth), recalc=True)

def facet_gem(outline, crown=.35, pav=.75, table=.58):
    """任意の輪郭からカットした宝石（テーブルは +Z）。輪郭の大きさに合わせて冠と底の高さを決める"""
    n = len(outline); xs = [p[0] for p in outline]; ys = [p[1] for p in outline]
    s = min(max(xs) - min(xs), max(ys) - min(ys)) / 2; cx = sum(xs) / n; cy = sum(ys) / n
    def ring(sc, z, half=False):
        out = []
        for k in range(n):
            p = outline[k]
            if half:
                q = outline[(k + 1) % n]; p = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
            out.append((cx + (p[0] - cx) * sc, cy + (p[1] - cy) * sc, z))
        return out
    R = [ring(table, crown * s), ring(.84, crown * s * .55, True), ring(1, 0), ring(1, -.04 * s), ring(.5, -pav * s * .55, True)]
    V = []; idx = []
    for rg in R:
        idx.append(list(range(len(V), len(V) + n))); V += rg
    cul = len(V); V.append((cx, cy, -pav * s))
    F = [tuple(idx[0])]
    def zig(A_, B_):
        for k in range(n):
            F.append((A_[k], A_[(k + 1) % n], B_[k])); F.append((B_[k], A_[(k + 1) % n], B_[(k + 1) % n]))
    zig(idx[0], idx[1]); zig(idx[2], idx[1])
    for k in range(n):
        F.append((idx[2][k], idx[2][(k + 1) % n], idx[3][(k + 1) % n], idx[3][k]))
    zig(idx[3], idx[4])
    for k in range(n):
        F.append((idx[4][k], idx[4][(k + 1) % n], cul))
    return clean(mk(V, F, smooth=False), recalc=True)

def spike(p, d, L, w, h=None):
    """面取りした四角すいのとげ（p から d の向きへ L 伸びる）。p は 3D"""
    p = Vector(p); d = Vector(d).normalized(); h = w if h is None else h
    u = d.cross(Vector((0, 0, 1)));
    if u.length < 1e-4: u = Vector((1, 0, 0))
    u.normalize(); z = u.cross(d).normalized()
    V = [tuple(p + u * w / 2), tuple(p + z * h / 2), tuple(p - u * w / 2), tuple(p - z * h / 2), tuple(p + d * L)]
    return clean(mk(V, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)], False), recalc=True)

def rhomb(c, w, h, t, tb=None):
    """菱形の両面ピラミッド（宝石や金の菱形飾り）"""
    c = Vector(c); tb = t if tb is None else tb
    V = [tuple(c + Vector((w, 0, 0))), tuple(c + Vector((0, h, 0))), tuple(c + Vector((-w, 0, 0))), tuple(c + Vector((0, -h, 0))),
         tuple(c + Vector((0, 0, t))), tuple(c + Vector((0, 0, -tb)))]
    return clean(mk(V, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)], False), recalc=True)

def solid_star(tips, valley, h, rot=0.0, hb=.03):
    """底のある星（上は中心がとがった多角錐、下は浅い錐）。閉じているので法線がそろう"""
    n = len(tips); V = [(0, 0, h), (0, 0, -hb)]; F = []
    for i in range(n):
        a = rot + TAU * i / n; b = a + TAU / n / 2
        V.append((tips[i] * math.cos(a), tips[i] * math.sin(a), 0))
        V.append((valley * math.cos(b), valley * math.sin(b), 0))
    m = 2 * n
    for j in range(m):
        a_, b_ = 2 + j, 2 + (j + 1) % m
        F += [(0, a_, b_), (1, b_, a_)]
    return clean(mk(V, F, False), recalc=True)

def drape_z(ob, f):
    for v in ob.data.vertices:
        v.co.z += f(v.co.x, v.co.y)
    ob.data.update(); return ob

def chain(A, pts, link=.075, wid=.045, r=.011, mat='gold'):
    """楕円の輪を交互に90°ひねってつないだ鎖（pts に沿う）"""
    P = resample(catmull(pts, 12), link * .78)
    for i in range(len(P) - 1):
        a, b = Vector(P[i]), Vector(P[i + 1]); c = (a + b) / 2; d = (b - a).normalized()
        side = d.cross(Vector((0, 0, 1))).normalized()
        nrm = Vector((0, 0, 1)) if i % 2 == 0 else side
        w2 = nrm.cross(d).normalized()
        ring = [c + d * (link / 2 * math.cos(TAU * k / 14)) + w2 * (wid / 2 * math.sin(TAU * k / 14)) for k in range(14)]
        A.add(tube(ring, r, cyclic=True, bres=1), mat)
    return P

# ====================== 星の騎士の盾 ======================
def shield_star():
    A = Acc('shield_star')
    ctrl = [(0, -.84), (.3, -.56), (.47, -.2), (.53, .18), (.53, .55), (.26, .58), (0, .63), (-.26, .58), (-.53, .55), (-.53, .18), (-.47, -.2), (-.3, -.56)]
    P = catmull(ctrl, 8, closed=True)
    zf = lambda x, y: .16 - .32 * x * x - .06 * y * y          # 表面のふくらみ
    zb = lambda x, y: zf(x, y) - .07
    Q = offset(P, -.1)                                        # 青い面の輪郭（縁の内側）
    # 青い面：中心から輪郭へ同心の輪で分けた曲面（表と裏）
    K = 14; c = (0, -.02); n = len(Q); V = []; F = []
    for side in (0, 1):
        base = len(V); V.append((c[0], c[1], (zf if side == 0 else zb)(*c)))
        for k in range(1, K + 1):
            r = k / K
            for (x, y) in Q:
                px, py = c[0] + (x - c[0]) * r, c[1] + (y - c[1]) * r
                V.append((px, py, (zf if side == 0 else zb)(px, py)))
        ring0 = lambda k, i: base + 1 + (k - 1) * n + i % n
        for i in range(n):
            F.append((base, ring0(1, i), ring0(1, i + 1)) if side == 0 else (base, ring0(1, i + 1), ring0(1, i)))
        for k in range(1, K):
            for i in range(n):
                q = (ring0(k, i), ring0(k + 1, i), ring0(k + 1, i + 1), ring0(k, i + 1))
                F.append(q if side == 0 else q[::-1])
    A.add(clean(mk(V, F, True), recalc=False), 'shield_blue')
    # 金の縁（厚い枠、表は丸みのある段つき）
    R = offset(P, -.035)
    prof = [(-.075, -.1), (.05, -.1), (.06, -.04), (.058, .04), (.04, .085), (.0, .095), (-.045, .085), (-.075, .045)]
    A.add(sweep(R, prof, zf), 'gold')
    A.add(tube([(x, y, zf(x, y) + .06) for x, y in offset(P, -.0)], .012, cyclic=True, bres=1), 'gold')
    # 縁の鋲
    m = len(R)
    A.add(beads([(R[i][0], R[i][1], zf(*R[i]) + .085) for i in range(0, m, m // 22)], .024, 10, 7), 'gold')
    # 縁のとげ（角・左右・下）
    for (x, y, dx, dy, L) in ((-.53, .56, -1, .8, .13), (.53, .56, 1, .8, .13), (-.54, .16, -1, .05, .12), (.54, .16, 1, .05, .12),
                              (-.4, -.4, -1, -.55, .11), (.4, -.4, 1, -.55, .11), (0, -.84, 0, -1, .13)):
        A.add(spike((x, y, zf(x, y) + .01), (dx, dy, 0), L * 1.35, .13, .12), 'gold')
    # 上の宝石（金の菱形の台に紅玉）
    A.add(rhomb((0, .66, zf(0, .66) + .03), .1, .13, .06, .05), 'gold')
    A.add(rhomb((0, .66, zf(0, .66) + .075), .065, .085, .055, .02), 'ruby_big')
    # 中央の金の星（八方：上下が長い）
    st = solid_star([.5, .26, .42, .26, .5, .26, .42, .26], .16, .09, math.pi / 2)
    A.add(drape_z(xf(st, Matrix.Translation((0, -.04, .0))), zf), 'gold')
    # 裏：革の持ち手2本と鋲、中央の金の菱形
    for x in (-.17, .17):
        st_ = plate([(x - .04, -.36), (x + .04, -.36), (x + .04, .34), (x - .04, .34)], .012, .006, Matrix())
        A.add(drape_z(st_, lambda X, Y: zb(X, Y) - .018), 'strap_leather')
        lp = [(x, .3, zb(x, .3) - .02), (x, .2, zb(x, .2) - .13), (x, -.2, zb(x, -.2) - .13), (x, -.3, zb(x, -.3) - .02)]
        A.add(tube(catmull(lp, 8), .03, bres=1), 'strap_leather')
        A.add(beads([(x, y, zb(x, y) - .035) for y in (.31, -.31)], .028, 10, 7), 'gold')
    A.add(rhomb((0, -.02, zb(0, -.02) - .01), .07, .09, .015, .04), 'gold')
    return hero(A.finish(), math.pi / 2, 0)

# ====================== 水晶の剣 ======================
def crystal_sword():
    A = Acc('crystal_sword')
    # 剣身：稜線と面取りのある水晶（8角の断面、先へ細くなりとがる）
    rings = []
    for y, w in ((.02, .115), (.45, .11), (.95, .1), (1.32, .09)):
        t = .04
        rings.append([(-w, y, 0), (-w * .55, y, t * .8), (0, y, t), (w * .55, y, t * .8), (w, y, 0), (w * .55, y, -t * .8), (0, y, -t), (-w * .55, y, -t * .8)])
    V = [v for rg in rings for v in rg]; F = []
    for k in range(len(rings) - 1):
        for i in range(8):
            a, b = k * 8 + i, k * 8 + (i + 1) % 8; F.append((a, b, b + 8, a + 8))
    tip = len(V); V.append((0, 1.62, 0)); last = (len(rings) - 1) * 8
    for i in range(8):
        F.append((last + i, last + (i + 1) % 8, tip))
    F.append(tuple(range(7, -1, -1)))
    A.add(clean(mk(V, F, False), recalc=True), 'crystal_blade')
    # 剣身の根元の金の飾り（矢じり形、表裏を包む）と青い石
    A.add(plate([(-.105, .0), (.105, .0), (.07, .16), (0, .3), (-.07, .16)], .042, .008, Matrix()), 'gold')
    for s in (1, -1):
        A.add(rhomb((0, .13, s * .05), .035, .05, .025 * s if s > 0 else .005, .005 if s > 0 else .025), 'sapphire_big')
    # 鍔：中央の菱形と青い宝石、左右の腕と矢じりの先、下向きの小さなとげ
    A.add(rhomb((0, -.03, 0), .11, .12, .055), 'gold')
    for s in (1, -1):
        A.add(rhomb((0, -.03, s * .045), .055, .065, .03 if s > 0 else .006, .006 if s > 0 else .03), 'sapphire_big')
    for sx in (1, -1):
        arm = [(sx * .08, -.07), (sx * .26, -.05), (sx * .3, -.02), (sx * .26, .01), (sx * .08, .02)]
        A.add(plate(arm if sx > 0 else arm[::-1], .03, .012, Matrix()), 'gold')
        A.add(spike((sx * .29, -.02, 0), (sx, -.15, 0), .12, .07, .06), 'gold')
        A.add(spike((sx * .12, -.06, 0), (sx * .3, -1, 0), .09, .045, .04), 'gold')
        A.add(spike((sx * .12, .015, 0), (sx * .5, 1, 0), .07, .04, .035), 'gold')
    # 柄：青い握りに金の線を交差させて巻く、上下に金の輪
    RY = Matrix.Rotation(-math.pi / 2, 4, 'X')
    A.add(xf(lathe([(.0005, -.12), (.046, -.12), (.05, -.3), (.046, -.48), (.0005, -.48)], 32), RY), 'grip_blue')
    for ph in (0, math.pi):
        for d in (1, -1):
            A.add(tube([(.052 * math.cos(ph + d * t * 5.2), -.12 - t * .36, .052 * math.sin(ph + d * t * 5.2)) for t in [i / 40 for i in range(41)]], .007, bres=1), 'gold')
    for y in (-.11, -.49):
        A.add(xf(lathe([(.04, y - .02), (.064, y - .015), (.066, y), (.064, y + .015), (.04, y + .02)], 32, closed=True), RY), 'gold')
    # 柄頭：菱形の金に青い石、下へとがる
    A.add(rhomb((0, -.6, 0), .075, .1, .05), 'gold')
    A.add(spike((0, -.68, 0), (0, -1, 0), .07, .05, .05), 'gold')
    for s in (1, -1):
        A.add(rhomb((0, -.6, s * .04), .035, .05, .025 if s > 0 else .005, .005 if s > 0 else .025), 'sapphire_big')
    root = hero(A.finish(), math.pi / 2, 0)
    root.rotation_euler[2] = .62                                # 切っ先が左上、柄が右下へ斜めに傾く（面の中で回す）
    return root

def necklace_loop(A, y0, W=.6, H=.72, D=.75, n=120):
    """ペンダントの金具から左右へ上がり、首の後ろ（奥）を回って戻る、切れ目のない鎖"""
    P = []
    for k in range(n + 1):
        a = TAU * k / n; u = (1 - math.cos(a)) / 2
        P.append((W * math.sin(a) * (1 - .25 * u), y0 + H * u ** .6, -D * u))
    link = .085; Q = resample(P, link * .78)
    if (Q[-1] - Vector(P[-1])).length > link * .3: Q.append(Vector(P[-1]))
    for i in range(len(Q) - 1):
        a, b = Vector(Q[i]), Vector(Q[i + 1]); c = (a + b) / 2; d = (b - a).normalized()
        side = d.cross(Vector((0, 0, 1)))
        side = side.normalized() if side.length > 1e-3 else Vector((1, 0, 0))
        nrm = side.cross(d).normalized() if i % 2 == 0 else side
        w2 = nrm.cross(d).normalized()
        ring = [c + d * (link * .62 * math.cos(TAU * k / 14)) + w2 * (.026 * math.sin(TAU * k / 14)) for k in range(14)]
        A.add(tube(ring, .012, cyclic=True, bres=1), 'gold')

def gold_back(A, outline, z, h=.5):
    """裏の金：輪郭に沿って面取りした、ゆるい山形（宝石形を金で裏返したもの）"""
    g = facet_gem(outline, .3, .02, .45)
    A.add(xf(g, Matrix.Translation((0, 0, z)) @ Matrix.Rotation(math.pi, 4, 'Y') @ Matrix.Diagonal((1, 1, h, 1))), 'gold')

def bail(A, y):
    A.add(tube([(.055 * math.sin(TAU * k / 20), y + .055 * math.cos(TAU * k / 20), 0) for k in range(20)], .016, cyclic=True, bres=1), 'gold')

def curved_feather(L, W, bend):
    """根元から外へ伸び、先が上へ反る羽根（先はとがる）"""
    N = 14; C = []; T = []
    for i in range(N + 1):
        t = i / N; C.append(Vector((L * t, L * bend * t * t))); 
    for i in range(N + 1):
        a = C[min(i + 1, N)] - C[max(i - 1, 0)]; T.append(Vector((-a.y, a.x)).normalized())
    up = []; lo = []
    for i in range(N + 1):
        t = i / N; w = W * (math.sin(math.pi * min(1, t * 1.15)) ** .55 if t < .87 else (1 - t) / .13 * .45) * (1.15 - .35 * t) + .012
        up.append(C[i] + T[i] * w * .5); lo.append(C[i] - T[i] * w * .35)
    return [tuple(p) for p in lo] + [tuple(p) for p in up[::-1]], C

# ====================== 翼のペンダント ======================
def wing_pendant():
    A = Acc('wing_pendant')
    gem_o = []
    for k in range(40):
        t = TAU * k / 40; c_ = math.cos(t)
        y = .2 * c_ if c_ > 0 else .28 * c_
        gem_o.append((-.135 * math.sin(t) * abs(math.sin(t)) ** .45, y + .01))
    A.add(xf(facet_gem(gem_o, .3, .6, .55), Matrix.Translation((0, 0, .035))), 'sapphire_big')
    fo = offset(gem_o, .03)
    A.add(sweep(fo, [(-.045, -.04), (.03, -.05), (.04, 0), (.03, .045), (-.01, .06), (-.045, .04)]), 'gold')
    A.add(spike((0, -.3, 0), (0, -1, 0), .1, .07, .05), 'gold')
    A.add(spike((0, .23, 0), (0, 1, 0), .06, .07, .05), 'gold')
    gold_back(A, offset(gem_o, .045), -.04)
    # 翼：先が上へ反る羽根を4枚、下の短い羽根を手前に重ねる
    for sx in (1, -1):
        for k, (ang, L, W, bend) in enumerate(((-28, .24, .12, .22), (-10, .31, .13, .26), (8, .37, .14, .28), (26, .41, .14, .3))):
            a = math.radians(ang); R2 = Matrix.Rotation(a, 2)
            o, C = curved_feather(L, W, bend)
            base = Vector((.11, .02 + k * .035))
            o = [tuple(base + R2 @ Vector(p)) for p in o]; C = [base + R2 @ c for c in C]
            if sx < 0:
                o = [(-x, y) for x, y in o][::-1]; C = [Vector((-c.x, c.y)) for c in C]
            z = .02 - k * .014
            A.add(plate(o, .022, .012, Matrix.Translation((0, 0, z - .011))), 'gold')
            A.add(tube([(c.x, c.y, z + .02) for c in C[1:12]], .006, bres=1), 'gold')
    # 上の金具：小さな蒼玉の菱形と輪
    A.add(rhomb((0, .32, 0), .05, .065, .035), 'gold')
    A.add(rhomb((0, .32, .03), .028, .04, .02, .002), 'sapphire_big')
    bail(A, .43)
    necklace_loop(A, .47)
    return hero(A.finish(), math.pi / 2, 0)

# ====================== ハートのペンダント ======================
def heart_pendant():
    A = Acc('heart_pendant')
    ho = []
    for k in range(48):
        t = TAU * k / 48
        ho.append((.0105 * 16 * math.sin(t) ** 3, .0105 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))))
    ho = ho[::-1] if sum(ho[i][0] * ho[(i + 1) % 48][1] - ho[(i + 1) % 48][0] * ho[i][1] for i in range(48)) < 0 else ho
    A.add(xf(facet_gem(ho, .3, .6, .5), Matrix.Translation((0, 0, .03))), 'ruby_big')
    fo = offset(ho, .03)
    A.add(sweep(fo, [(-.045, -.04), (.03, -.05), (.04, 0), (.03, .045), (-.01, .06), (-.045, .04)]), 'gold')
    gold_back(A, offset(ho, .045), -.04)
    # 炎のようなとげ：上の山から外へ反り、横にも小さく
    for ang, L, lift in ((150, .15, .5), (128, .18, .6), (105, .12, .5), (75, .12, .5), (52, .18, .6), (30, .15, .5),
                         (180, .12, .3), (0, .12, .3), (207, .1, .2), (-27, .1, .2), (-90, .13, 0)):
        a = math.radians(ang); d = Vector((math.cos(a), math.sin(a)))
        best = max(fo, key=lambda p: V2(p).dot(d))
        A.add(spike((best[0] - d.x * .02, best[1] - d.y * .02, 0), (d.x, d.y + lift, 0), L, .085, .06), 'gold')
    # 上の小さな冠（3本のとげ）と金具
    A.add(rhomb((0, .13, .01), .055, .06, .045), 'gold')
    for sx, L in ((-1, .07), (0, .1), (1, .07)):
        A.add(spike((sx * .035, .15, .0), (sx * .45, 1, 0), L, .04, .035), 'gold')
    bail(A, .3)
    necklace_loop(A, .34)
    return hero(A.finish(), math.pi / 2, 0)

# ====================== 紅玉の指輪 ======================
def ruby_ring():
    A = Acc('ruby_ring')
    def mod(th, j, r, z):                                       # 上（宝石側）ほど幅広く厚く
        k = max(0.0, math.sin(th)) ** 3
        return (r + (r - .4) * .8 * k if r > .4 else r), z * (1 + .9 * k)
    prof = [(.37, -.11), (.43, -.125), (.465, -.1), (.475, -.05), (.47, -.03), (.478, 0), (.47, .03), (.475, .05), (.465, .1), (.43, .125), (.37, .11)]
    A.add(lathe(prof, 160, mod=mod, closed=True), 'gold')
    # 宝石：角の丸い四角のクッションカット（テーブルは上）
    co = []
    for k in range(40):
        t = TAU * k / 40; c_, s_ = math.cos(t), math.sin(t)
        co.append((.24 * (abs(c_) ** .55) * (1 if c_ >= 0 else -1), .24 * (abs(s_) ** .55) * (1 if s_ >= 0 else -1)))
    up = Matrix.Translation((0, .62, 0)) @ Matrix.Rotation(-math.pi / 2, 4, 'X')
    A.add(xf(facet_gem(co, .42, .7, .55), up @ Matrix.Translation((0, 0, .04))), 'ruby_big')
    A.add(xf(sweep(offset(co, .025), [(-.03, -.12), (.03, -.13), (.045, -.04), (.035, .03), (.0, .05), (-.03, .03)]), up), 'gold')
    # 4本の爪と、宝石を囲むとげ・肩の葉飾り
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2; d = Vector((math.cos(a), math.sin(a)))
        A.add(xf(spike((d.x * .25, d.y * .25, -.03), (d.x * .45, d.y * .45, 1), .14, .075, .06), up), 'gold')
    for sx in (1, -1):
        for ang, L in ((20, .2), (45, .24), (70, .18)):
            a = math.radians(ang)
            p = Vector((sx * .22, .5 - .1 * (ang / 70), 0))
            d = Vector((sx * math.cos(a) * .6, math.sin(a), 0))
            A.add(spike(p + Vector((0, 0, .07)), d, L * 1.2, .12, .08), 'gold')
            A.add(spike(p + Vector((0, 0, -.07)), d, L * 1.2, .12, .08), 'gold')
        for th in (.6, .9):                                       # 肩に沿う葉
            p = Vector((sx * .5 * math.cos(math.pi / 2 - th), .5 * math.sin(math.pi / 2 - th), 0))
            d = Vector((sx * math.cos(math.pi / 2 - th), math.sin(math.pi / 2 - th), 0))
            for zz in (.1, -.1):
                A.add(spike(p + Vector((0, 0, zz)), d + Vector((0, .6, 0)), .14, .09, .05), 'gold')
    root = A.finish()
    return hero(root, math.pi / 2 + .5, 0)

WAVE7 = {'shield_star': shield_star, 'crystal_sword': crystal_sword, 'wing_pendant': wing_pendant,
         'heart_pendant': heart_pendant, 'ruby_ring': ruby_ring}
