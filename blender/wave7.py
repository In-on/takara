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
    ctr = len(V); V.append((cx, cy, crown * s)); F = [(idx[0][k], idx[0][(k + 1) % n], ctr) for k in range(n)]   # テーブルは中心から扇形に（へこんだ輪郭でも崩れない）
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

def solid_star(tips, valley, h, rot=0.0, hb=.03, recalc=True):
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
    return clean(mk(V, F, False), recalc=recalc)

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
    """参考画像の盾：上の角が張った幅広の盾形、厚い金の縁と鋲、角・脇・下の先に四角すいの金の飾り、
    上の中央に菱形の宝石、青い面の中央に稜線のある八方の金の星。裏は革の持ち手2本"""
    A = Acc('shield_star')
    ctrl = [(0, -.66), (.17, -.55), (.32, -.4), (.43, -.21), (.5, .02), (.53, .3), (.55, .55), (.3, .6), (0, .66),
            (-.3, .6), (-.55, .55), (-.53, .3), (-.5, .02), (-.43, -.21), (-.32, -.4), (-.17, -.55)]
    P = catmull(ctrl, 8, closed=True)
    zf = lambda x, y: .15 - .3 * x * x - .05 * y * y          # 表面のふくらみ
    zb = lambda x, y: zf(x, y) - .07
    Q = offset(P, -.11)                                       # 青い面の輪郭（縁の内側）
    K = 14; c = (0, .02); n = len(Q); V = []; F = []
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
    # 金の縁：幅広で面取りした帯、内側に細い段
    R = offset(P, -.05)
    prof = [(-.08, -.1), (.055, -.1), (.065, -.04), (.062, .04), (.045, .085), (.0, .095), (-.05, .085), (-.08, .045)]
    A.add(sweep(R, prof, zf), 'gold')
    A.add(tube([(x, y, zf(x, y) + .035) for x, y in offset(P, -.125)], .011, cyclic=True, bres=1), 'gold')
    m = len(R)                                                # 縁の小さな鋲
    A.add(beads([(R[i][0], R[i][1], zf(*R[i]) + .09) for i in range(0, m, m // 26)], .017, 10, 7), 'gold')
    # 四角すいの金の飾り：上の左右の角（大）、両脇（小）、下の先（大）。縁の上に乗り、外へ少し張り出す
    def stud(x, y, ox, oy, size, L):
        o = Vector((ox, oy, 0)).normalized(); p = Vector((x, y, zf(x, y) + .06))
        A.add(spike(p - o * size * .25, o * .55 + Vector((0, 0, .85)), L, size, size), 'gold')
        A.add(spike(p, o, L * .9, size * .95, size * .7), 'gold')
    for sx in (1, -1):
        stud(sx * .53, .55, sx * 1, .75, .24, .19)
        stud(sx * .515, .12, sx * 1, 0, .16, .13)
        stud(sx * .38, -.31, sx * 1, -.8, .12, .1)
    stud(0, -.64, 0, -1, .24, .19)
    # 上の中央：金の菱形の台に、縁から上へ突き出す菱形の蒼玉
    A.add(rhomb((0, .68, zf(0, .68) + .05), .16, .19, .09, .06), 'gold')
    A.add(rhomb((0, .68, zf(0, .68) + .11), .115, .14, .08, .02), 'sapphire_big')
    # 中央の金の星（八方：上下と左右が長く、斜めは短い。各光条に稜線）
    st = solid_star([.44, .19, .37, .19, .46, .19, .37, .19], .14, .09, math.pi / 2)   # 光条は太めにして面に光が当たるように
    A.add(drape_z(xf(st, Matrix.Translation((0, .1, .0))), zf), 'gold')
    # 裏：革の持ち手2本と鋲、中央の金の菱形
    for x in (-.2, .2):
        st_ = plate([(x - .045, -.3), (x + .045, -.3), (x + .045, .32), (x - .045, .32)], .012, .006, Matrix())
        A.add(drape_z(st_, lambda X, Y: zb(X, Y) - .018), 'strap_leather')
        lp = [(x, .28, zb(x, .28) - .02), (x, .18, zb(x, .18) - .12), (x, -.16, zb(x, -.16) - .12), (x, -.26, zb(x, -.26) - .02)]
        A.add(tube(catmull(lp, 8), .032, bres=1), 'strap_leather')
        A.add(beads([(x, y, zb(x, y) - .035) for y in (.29, -.27)], .03, 10, 7), 'gold')
    A.add(rhomb((0, .02, zb(0, .02) - .01), .11, .16, .02, .04), 'gold')
    return hero(A.finish(), math.pi / 2, 0)

def facet_loft(P, W, T):
    """2D の道すじ P に沿って、菱形断面（幅 W・厚み T、表裏に稜線）の金の棒。最後の幅を 0 にすると先がとがる"""
    P = [Vector((p[0], p[1], 0)) for p in P]; n = len(P); V = []; F = []
    for i in range(n):
        d = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); nn = Vector((-d.y, d.x, 0))
        V += [tuple(P[i] + nn * W[i]), tuple(P[i] + Vector((0, 0, T[i]))), tuple(P[i] - nn * W[i]), tuple(P[i] - Vector((0, 0, T[i])))]
    for i in range(n - 1):
        for j in range(4):
            a, b = i * 4 + j, i * 4 + (j + 1) % 4
            F.append((a, b, b + 4, a + 4))
    F.append((3, 2, 1, 0)); F.append((4 * n - 4, 4 * n - 3, 4 * n - 2, 4 * n - 1))
    return clean(mk(V, F, False), recalc=True)

def dense(pts, k=6):
    out = []
    for i in range(len(pts)):
        a, b = V2(pts[i]), V2(pts[(i + 1) % len(pts)])
        out += [tuple(a.lerp(b, j / k)) for j in range(k)]
    return out

FRAME_PROF = [(-.03, -.05), (.026, -.056), (.04, -.02), (.04, .02), (.026, .056), (-.03, .05)]

def set_gem(A, outline, z, gem_mat='sapphire_big', frame=.022):
    """表と裏に宝石をはめ、まわりを面取りした金の枠で囲む"""
    for s in (1, -1):
        g = facet_gem(outline, .38, .25, .52)
        A.add(xf(g, Matrix.Rotation(0 if s > 0 else math.pi, 4, 'Y') @ Matrix.Translation((0, 0, z))), gem_mat)
    A.add(sweep(offset(outline, frame), FRAME_PROF), 'gold')

def gold_facet(A, outline, z, h=.5):
    """輪郭に沿って面取りした金の山（表裏）"""
    for s in (1, -1):
        g = facet_gem(outline, .3, .02, .42)
        A.add(xf(g, Matrix.Rotation(0 if s > 0 else math.pi, 4, 'Y') @ Matrix.Translation((0, 0, z)) @ Matrix.Diagonal((1, 1, h, 1))), 'gold')

# ====================== 水晶の剣 ======================
def crystal_sword():
    """参考画像の剣：幅のある水晶の刃、根元を金の縁で包み中に青、鍔の中央に菱形の蒼玉、腕の先は矢じり、
    青い握りに金の交差線、柄頭にも菱形の蒼玉"""
    A = Acc('crystal_sword')
    # 刃：8角の断面（中央に稜線）、根元が広く、先の 1/4 でとがる
    rings = []
    for y, w in ((-.02, .13), (.4, .126), (.85, .12), (1.14, .115)):
        t = .05
        rings.append([(-w, y, 0), (-w * .55, y, t * .8), (0, y, t), (w * .55, y, t * .8), (w, y, 0), (w * .55, y, -t * .8), (0, y, -t), (-w * .55, y, -t * .8)])
    V = [v for rg in rings for v in rg]; F = []
    for k in range(len(rings) - 1):
        for i in range(8):
            a, b = k * 8 + i, k * 8 + (i + 1) % 8; F.append((a, b, b + 8, a + 8))
    tip = len(V); V.append((0, 1.46, 0)); last = (len(rings) - 1) * 8
    for i in range(8):
        F.append((last + i, last + (i + 1) % 8, tip))
    F.append(tuple(range(7, -1, -1)))
    A.add(clean(mk(V, F, False), recalc=True), 'crystal_blade')
    # 刃の根元：両側の刃を金の縁で包み（上でとがる）、内側に先のとがった細長い蒼玉（表裏）
    for sx in (1, -1):
        edge = [(sx * .25, -.03), (sx * .2, .06), (sx * .165, .18), (sx * .15, .32), (sx * .135, .48)]
        A.add(facet_loft(edge, [.08, .06, .05, .038, 0], [.075, .07, .066, .06, .052]), 'gold')
    blue = [(.1, .02), (.095, .14), (.075, .26), (.04, .35), (0, .4), (-.04, .35), (-.075, .26), (-.095, .14), (-.1, .02), (0, .0)]
    blue = dense(blue, 3)
    for s in (1, -1):
        g = facet_gem(blue, .22, .02, .4)
        A.add(xf(g, Matrix.Rotation(0 if s > 0 else math.pi, 4, 'Y') @ Matrix.Translation((0, 0, .046)) @ Matrix.Diagonal((1, 1, .8, 1))), 'sapphire_big')
    A.add(tube([(x, y, .062) for x, y in blue[:-3]], .008, bres=1), 'gold')
    A.add(tube([(x, y, -.062) for x, y in blue[:-3]], .008, bres=1), 'gold')
    # 鍔の中央：先のとがった菱形の蒼玉を、厚い金の枠で囲む
    rh = dense([(.09, -.04), (0, .13), (-.09, -.04), (0, -.21)], 6)
    for s in (1, -1):
        g = facet_gem(rh, .42, .2, .34)
        A.add(xf(g, Matrix.Rotation(0 if s > 0 else math.pi, 4, 'Y') @ Matrix.Translation((0, 0, .04))), 'sapphire_big')
    A.add(sweep(offset(rh, .026), [(-.028, -.068), (.034, -.072), (.04, -.04), (.04, .04), (.034, .072), (-.028, .068)], smooth=False), 'gold')
    for p, d in (((0, .18), (0, 1)), ((0, -.26), (0, -1))):
        A.add(facet_loft([p, (p[0] + d[0] * .04, p[1] + d[1] * .04), (p[0] + d[0] * .08, p[1] + d[1] * .08)], [.035, .022, 0], [.04, .03, 0]), 'gold')
    # 腕：稜線のある金の棒、先は大きな矢じり（上下にも小さなとげ）、根元の上に反る角、下に小さなとげ
    for sx in (1, -1):
        A.add(facet_loft([(sx * .1, -.04), (sx * .22, -.045), (sx * .33, -.045), (sx * .38, -.04)], [.07, .055, .045, .04], [.06, .055, .05, .045]), 'gold')
        A.add(facet_loft([(sx * .36, -.04), (sx * .43, -.04), (sx * .5, -.04), (sx * .6, -.04)], [.03, .1, .065, 0], [.04, .055, .04, 0]), 'gold')
        A.add(facet_loft([(sx * .42, -.0), (sx * .44, .06), (sx * .45, .11)], [.025, .016, 0], [.028, .018, 0]), 'gold')
        A.add(facet_loft([(sx * .42, -.08), (sx * .44, -.14), (sx * .45, -.19)], [.025, .016, 0], [.028, .018, 0]), 'gold')
        A.add(facet_loft([(sx * .2, -.005), (sx * .24, .06), (sx * .25, .12)], [.028, .018, 0], [.032, .022, 0]), 'gold')
        A.add(facet_loft([(sx * .19, -.08), (sx * .21, -.14), (sx * .2, -.2)], [.024, .015, 0], [.028, .018, 0]), 'gold')
    # 柄：青い握りに金の線を交差させて巻く、上下に段のある金の輪
    RY = Matrix.Rotation(-math.pi / 2, 4, 'X')
    A.add(xf(lathe([(.0005, -.2), (.055, -.2), (.06, -.39), (.055, -.58), (.0005, -.58)], 36), RY), 'grip_blue')
    for ph in (0, math.pi):
        for d in (1, -1):
            A.add(tube([(.061 * math.cos(ph + d * t * 5.4), -.22 - t * .34, .061 * math.sin(ph + d * t * 5.4)) for t in [i / 48 for i in range(49)]], .012, bres=1), 'gold')
    for y0, sgn in ((-.2, 1), (-.58, -1)):
        prof = [(.03, y0 + sgn * .035), (.07, y0 + sgn * .032), (.082, y0 + sgn * .014), (.08, y0 - sgn * .008), (.066, y0 - sgn * .024), (.03, y0 - sgn * .026)]
        A.add(xf(lathe(prof if sgn > 0 else prof[::-1], 36, closed=True), RY), 'gold')
    # 柄頭：金の受けに菱形の蒼玉、左右に小さなとげ、下へとがる
    ph_ = dense([(.065, -.71), (0, -.615), (-.065, -.71), (0, -.82)], 6)
    for s in (1, -1):
        g = facet_gem(ph_, .42, .2, .34)
        A.add(xf(g, Matrix.Rotation(0 if s > 0 else math.pi, 4, 'Y') @ Matrix.Translation((0, 0, .035))), 'sapphire_big')
    A.add(sweep(offset(ph_, .024), [(-.026, -.06), (.03, -.064), (.036, -.035), (.036, .035), (.03, .064), (-.026, .06)], smooth=False), 'gold')
    for sx in (1, -1):
        A.add(facet_loft([(sx * .09, -.71), (sx * .13, -.69), (sx * .17, -.66)], [.026, .016, 0], [.028, .018, 0]), 'gold')
        A.add(facet_loft([(sx * .07, -.62), (sx * .09, -.6), (sx * .12, -.56)], [.02, .013, 0], [.022, .014, 0]), 'gold')
    A.add(facet_loft([(0, -.82), (0, -.87), (0, -.93)], [.04, .025, 0], [.04, .025, 0]), 'gold')
    root = hero(A.finish(), math.pi / 2, 0)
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
    # きれいなハート：左右の丸いふくらみ（円弧）と、下のとがりへ向かうなだらかな曲線。金のふちも同じ形を一回り大きく
    def heart(lr, lc, tip):
        right = []
        for k in range(25):                                # 右のふくらみ：切れ込み → 頂上 → 右外側
            a = math.radians(146 - 161 * k / 24); right.append(lc + Vector((math.cos(a), math.sin(a))) * lr)
        e = right[-1]; tg = Vector((math.sin(math.radians(-15)), -math.cos(math.radians(-15))))
        for k in range(1, 15):                             # 右外側 → 下のとがり（2次ベジェ）
            t = k / 14; c = e + tg * lr * 1.37
            right.append(e * (1 - t) ** 2 + c * 2 * (1 - t) * t + tip * t * t)
        h = [(p.x, p.y) for p in right] + [(-p.x, p.y) for p in reversed(right[:-1])]
        return h[::-1] if sum(h[i][0] * h[(i + 1) % len(h)][1] - h[(i + 1) % len(h)][0] * h[i][1] for i in range(len(h))) < 0 else h
    ho = heart(.06, Vector((.054, .026)), Vector((0, -.13)))
    A.add(xf(facet_gem(ho, .3, .6, .5), Matrix.Translation((0, 0, .025))), 'ruby_big')
    fo = heart(.077, Vector((.054, .024)), Vector((0, -.158)))   # 切れ込みもとがりも残る、一回り大きなハート
    # 金のふち：参考画像のように幅を広くし、表は内側へ下がる面取り
    A.add(sweep(fo, [(-.024, -.026), (.026, -.03), (.034, 0), (.026, .03), (.004, .04), (-.024, .026)]), 'gold')
    gold_back(A, heart(.092, Vector((.054, .024)), Vector((0, -.182))), -.026)
    # 参考画像の金の飾り：ふちから外へ伸びる炎のようなとげ（左右 4 本ずつ）。上の冠はユーザーの指示で付けない（上は前のまま）
    def flame(b0, d, L, w, h, bend):
        """炎の形のとげ：根元は太く先へ細る。断面は面取りした菱形（なめらかに光る）。bend で先が少し外へ反る"""
        nrm = Vector((-d.y, d.x)); V = []; F = []; N = 10
        sec = [(1, 0), (.55, .5), (0, 1), (-.55, .5), (-1, 0), (-.55, -.5), (0, -1), (.55, -.5)]
        for i in range(N + 1):
            t = i / N; c = b0 + d * (L * t) + nrm * (bend * L * t * t); k = (1 - t) ** .85
            for sx_, sz_ in sec:
                q = c + nrm * (sx_ * w / 2 * k); V.append((q.x, q.y, .004 + sz_ * h / 2 * k))
        tipv = b0 + d * L + nrm * (bend * L); ti = len(V); V.append((tipv.x, tipv.y, .004))
        m = len(sec)
        for i in range(N):
            for j in range(m):
                a_, b_ = i * m + j, i * m + (j + 1) % m; F.append((a_, b_, b_ + m, a_ + m))
        F.append(tuple(range(m - 1, -1, -1)))
        return clean(mk(V, F, True), recalc=True)
    T = .034                                                        # とげの厚み
    spikes = [((.088, .078), (.104, .142), .05, 1.0, -.12),        # 上の大きなとげ（先が外へ反る）
              ((.118, .052), (.159, .085), .036, .85, .1),         # 横（少し上向き）
              ((.120, .004), (.156, .008), .032, .8, .1),          # 横の下
              ((.100, -.046), (.133, -.058), .024, .7, .1)]        # いちばん下の小さなとげ（下のとがりの先の飾りはなくした）
    K = 1.3                                                         # 金のふち（外径）の大きさに合わせて広げる
    for (bx, by), (tx, ty), w, hk, bend in spikes:
        for sx in ((1,) if bx == 0 else (1, -1)):
            base = Vector((sx * bx, by)) * K; tip = Vector((sx * tx, ty)) * K; d = (tip - base).normalized()
            b0 = base - d * .01                                     # 根元はふちの中に少し埋める
            A.add(flame(b0, d, (tip - b0).length, w * 2.4, T * hk, bend * sx), 'gold')
    bail(A, .165)
    necklace_loop(A, .205)
    return hero(A.finish(), math.pi / 2, 0)

# ====================== 紅玉の指輪 ======================
def octo(hw, hh, c):
    """角を落とした長方形（エメラルドカットの輪郭、反時計回り）"""
    return [(hw, -hh + c), (hw, hh - c), (hw - c, hh), (-hw + c, hh), (-hw, hh - c), (-hw, -hh + c), (-hw + c, -hh), (hw - c, -hh)]

def emerald_cut(hw, hh, c, crown, pav):
    """段々にカットしたエメラルド（ステップカット）。テーブルは +Z、ガードルは z=0"""
    rings = [(.66, crown), (.8, crown * .72), (.91, crown * .38), (1.0, 0.0), (1.0, -.012),
             (.84, -pav * .3), (.64, -pav * .58), (.42, -pav * .8), (.2, -pav * .94)]
    V = []; F = []
    for sc, z in rings:
        V += [(x * sc, y * sc, z) for x, y in octo(hw, hh, c)]
    n = 8
    for j in range(len(rings) - 1):
        for i in range(n):
            F.append((j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n))
    top = len(V); V.append((0, 0, crown)); bot = len(V); V.append((0, 0, -pav))
    F += [(i, (i + 1) % n, top) for i in range(n)]
    last = (len(rings) - 1) * n
    F += [(last + (i + 1) % n, last + i, bot) for i in range(n)]
    return clean(mk(V, F, smooth=False), recalc=True)

def closed_poly(P, step):
    return resample(list(P) + [P[0]], step)[:-1]

def ruby_ring():
    """翠玉の指輪（参考画像の4方向デザイン）：
    大きなエメラルドカットの翠玉を4本の金の爪で留め、まわりに粒金（ミル打ち）の縁。台座の側面は金の唐草と小さな菱形の翠玉。
    肩には左右とも渦を巻く金の彫刻と、側面に菱形の翠玉。腕は中央に溝のある二本線で、溝に金のつる草。内側の縁にも粒金"""
    A = Acc('ruby_ring')
    def kk(th): return max(0.0, math.sin(th)) ** 3, max(0.0, math.sin(th)) ** 6
    def mod(th, j, r, z):                                       # 上（宝石側）ほど幅広く厚く
        k, kt = kk(th)
        r = .37 + (r - .37) * (.72 + .28 * kt); z = z * (.78 + .22 * kt)
        return (r + (r - .4) * .8 * k if r > .4 else r), z * (1 + .9 * k)
    # 腕：外側の中央に溝が通る二本線
    prof = [(.37, -.11), (.43, -.125), (.462, -.1), (.472, -.062), (.466, -.03), (.452, -.014), (.447, 0), (.452, .014), (.466, .03),
            (.472, .062), (.462, .1), (.43, .125), (.37, .11), (.366, .06), (.366, -.06)]
    A.add(lathe(prof, 200, mod=mod, closed=True), 'gold')
    def band_pt(th, r, z):
        r2, z2 = mod(th, 0, r, z); return Vector((r2 * math.cos(th), r2 * math.sin(th), z2))
    # 溝の金のつる草（宝石の下は台座で隠れるので通さない）と、つるの節の粒
    for a0, a1 in ((math.radians(118), math.radians(422)),):
        N = 260; P = []; B = []
        for i in range(N + 1):
            th = a0 + (a1 - a0) * i / N
            P.append(band_pt(th, .449, .011 * math.sin(i / N * 34 * math.pi)))
            if i % 8 == 4: B.append(band_pt(th, .452, .016 * (1 if (i // 8) % 2 else -1)))
        A.add(tube(P, .0055, bres=1), 'gold')
        A.add(beads(B, .008, 8, 6), 'gold')
    # 内側：両方の縁に粒金、中に細い彫りの線
    for zs in (-1, 1):
        A.add(beads([band_pt(TAU * i / 84, .372, zs * .088) for i in range(84)], .0065, 8, 6), 'gold')
        A.add(tube([band_pt(TAU * i / 160, .367, zs * .05) for i in range(160)], .0035, cyclic=True, bres=1), 'gold_satin')
    # 主石：エメラルドカット
    HW, HH, C = .27, .25, .075
    Y0 = .62
    up = Matrix.Translation((0, Y0, 0)) @ Matrix.Rotation(-math.pi / 2, 4, 'X')
    A.add(xf(emerald_cut(HW, HH, C, .1, .2), up), 'ring_emerald')
    O = octo(HW, HH, C)
    # 宝石を受ける金の台座（お椀）：宝石の裏を隠し、下で腕につながる
    rings = [(1.05, -.004), (1.05, -.045), (.98, -.09), (.86, -.125), (.66, -.15), (.4, -.16)]
    V = []
    for sc, z in rings: V += [(x * sc, y * sc, z) for x, y in O]
    F = [(j * 8 + i, (j + 1) * 8 + i, (j + 1) * 8 + (i + 1) % 8, j * 8 + (i + 1) % 8) for j in range(len(rings) - 1) for i in range(8)]
    V.append((0, 0, -.165)); last = (len(rings) - 1) * 8
    F += [(last + (i + 1) % 8, last + i, len(V) - 1) for i in range(8)]
    A.add(xf(clean(mk(V, F, smooth=False), recalc=True), up), 'gold')
    # 宝石のふち：細い金の枠と、粒金（ミル打ち）
    A.add(xf(sweep(O, [(-.012, -.006), (.026, -.006), (.03, .012), (.012, .02), (-.012, .012)], smooth=False), up), 'gold')
    A.add(xf(beads([(x, y, .021) for x, y in closed_poly(offset(O, .02), .026)], .0085, 8, 6), up), 'gold')
    # 台座の下の段：二本の金の帯
    for sc, z, r in ((1.0, -.07, .011), (.8, -.145, .01)):
        A.add(xf(tube([(x * sc, y * sc, z) for x, y in closed_poly(O, .02)], r, cyclic=True, bres=1), up), 'gold')
    # 4 本の爪：角に沿って立ち上がり、宝石のふちに小さく折れて留める（V 字の二股）。下には小さな金の葉飾り
    for cx, cy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        cvec = Vector((cx * (HW - C * .5), cy * (HH - C * .5), 0)); dvec = Vector((cx, cy, 0)).normalized()
        side = Vector((-dvec.y, dvec.x, 0))
        for w in (-1, 1):
            o = side * w * .016
            P = [cvec + dvec * .03 + o + Vector((0, 0, -.1)), cvec + dvec * .034 + o + Vector((0, 0, -.02)),
                 cvec + dvec * .026 + o * .8 + Vector((0, 0, .03)), cvec + dvec * .004 + o * .5 + Vector((0, 0, .052)), cvec - dvec * .018 + o * .3 + Vector((0, 0, .056))]
            P = catmull(P, 5)
            A.add(xf(tube(P, .0115, radii=[1.0 - .45 * (i / (len(P) - 1)) ** 2 for i in range(len(P))], bres=2), up), 'gold')
        A.add(xf(beads([cvec - dvec * .016 + Vector((0, 0, .058))], .011, 10, 8), up), 'gold')
        A.add(xf(spike(cvec + dvec * .045 + Vector((0, 0, -.07)), dvec + Vector((0, 0, -.5)), .045, .036, .022), up), 'gold')
    # 台座の側面（指の通る向きの表と裏）：菱形の小さな翠玉を金の菱形枠で
    for sy in (-1, 1):
        cpos = Vector((0, sy * (HH * 1.02 + .012), -.09))
        Rm = Matrix.Translation(cpos) @ Matrix.Rotation(sy * math.pi / 2, 4, 'X')        # 菱形の +Z を外（±y）へ
        A.add(xf(xf(rhomb((0, 0, 0), .075, .058, .018, .01), Rm), up), 'gold')
        A.add(xf(xf(rhomb((0, 0, .012), .05, .038, .03, .005), Rm), up), 'ring_emerald')
        for d in ((1, 0), (-1, 0)):
            A.add(xf(xf(spike((d[0] * .07, 0, 0), (d[0], 0, .15), .05, .03, .02), Rm), up), 'gold')
        # 菱形の左右に渦巻く唐草
        for sx in (-1, 1):
            sp = c_spiral(sx * .15, -.02, .045, math.pi if sx > 0 else 0, 1.1, 24, -sx)
            stem = [(sx * .075, .0)] + sp
            P = [Rm @ Vector((x, y, .012)) for x, y in stem]
            A.add(xf(tube(P, .011, radii=[1.0 - .5 * i / (len(P) - 1) for i in range(len(P))], bres=1), up), 'gold')
    # 肩：両面に渦を巻く金の彫刻
    def side_z(th): return mod(th, 0, .43, .125)[1] + .006
    for side in (1, -1):                                   # 右肩と左肩
        for sz in (1, -1):                                 # 腕の表と裏の面
            ths = [math.radians(90 + side * d) for d in (24, 33, 42, 50, 56)]
            P = [band_pt(t, .43 + .015 * math.sin(i * 1.3), 0) for i, t in enumerate(ths)]
            P = [Vector((p.x, p.y, sz * side_z(t))) for p, t in zip(P, ths)]
            # 先で内へ巻く
            end = P[-1]; tdir = (P[-1] - P[-2]).normalized(); nrm = Vector((-tdir.y, tdir.x, 0)) * side
            curl = []
            for i in range(1, 16):
                a_ = i / 15 * 1.5 * TAU; rr = .045 * (1 - .75 * i / 15)
                curl.append(end + tdir * (math.sin(a_) * rr) + nrm * ((1 - math.cos(a_)) * rr))
            path = catmull(P, 5) + curl
            A.add(tube(path, .014, radii=[1.0 - .55 * i / (len(path) - 1) for i in range(len(path))], bres=2), 'gold')
            # 内側の小さな葉の巻き
            t2 = math.radians(90 + side * 30); base = band_pt(t2, .41, 0); base.z = sz * side_z(t2)
            leaf = [base + Vector((side * .02 * math.cos(a_ * 1.2), -.035 * math.sin(a_ * .9) - .01, 0)) * (1 - a_ / 6) for a_ in [i * .4 for i in range(14)]]
            for q in leaf: q.z = sz * side_z(t2)
            A.add(tube(leaf, .009, radii=[1.0 - .6 * i / 13 for i in range(14)], bres=1), 'gold')
    # 肩の外側：菱形の翠玉を、上下左右がとがった金の枠で
    for side in (1, -1):
        th = math.radians(90 + side * 52)
        rad = Vector((math.cos(th), math.sin(th), 0)); tan = Vector((-math.sin(th), math.cos(th), 0)); zz = Vector((0, 0, 1))
        c0 = band_pt(th, .472, 0) + rad * .004
        Rm = Matrix((tuple(tan) + (0,), tuple(zz) + (0,), tuple(rad) + (0,), (0, 0, 0, 1))).transposed()
        Rm = Matrix.Translation(c0) @ Matrix(((tan.x, zz.x, rad.x, 0), (tan.y, zz.y, rad.y, 0), (tan.z, zz.z, rad.z, 0), (0, 0, 0, 1)))
        A.add(xf(rhomb((0, 0, 0), .07, .062, .018, .03), Rm), 'gold')
        A.add(xf(rhomb((0, 0, .014), .046, .04, .026, .004), Rm), 'ring_emerald')
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            A.add(xf(spike((d[0] * .066, d[1] * .058, .0), (d[0], d[1], .2), .035, .025, .018), Rm), 'gold')
    root = A.finish()
    return hero(root, math.pi / 2 + .5, 0)

# 翼のペンダントはゲームから外した（関数は残してある）
M['snow'] = get_mat('snow', (.95, .97, 1), 0, .9)
M['ring_emerald'] = get_mat('ring_emerald', (.05, .7, .25), 0, .02)
for _k, _c in (('xtal_blue', (.3, .35, 1)), ('xtal_violet', (.55, .3, 1)), ('xtal_pink', (.95, .45, .9)), ('xtal_blue2', (.35, .5, 1))):
    M[_k] = get_mat(_k, _c, 0, 0)
M['xtal_gem'] = get_mat('xtal_gem', (.5, .15, .9), 0, 0)


def snowball():
    """雪玉：ただの球ではなく、手で丸めた雪のように表面がでこぼこ（大きなかたまり＋細かな粒）"""
    from mathutils import noise
    A = Acc('snowball'); R = .6
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=7, radius=1)
    for v in bm.verts:
        d = v.co.normalized(); q = d * 1.6
        lump = noise.noise(q * 1.1 + Vector((3.1, 7.2, 1.3))) * .028                 # 手で押し固めた大きなかたまり
        mid = noise.ridged_multi_fractal(q * 2.0 + Vector((9, 2, 5)), 1.0, 2.0, 2, 0.0, 1.0) * .03   # 押しつぶした面と縁
        fine = noise.noise(q * 7 + Vector((1, 4, 8))) * .004                     # 雪の細かな粒
        flat = -.03 * max(0.0, -d.z - .8) / .2                                   # 置いたところは少し平ら
        v.co = Vector((0, 0, R)) + d * R * (1 + lump - mid + fine + flat)
    me = bpy.data.meshes.new('sb'); bm.to_mesh(me); bm.free(); set_smooth(me, True)
    A.add(link(bpy.data.objects.new('sb', me)), 'snow')
    return hero(A.finish(), 0, 0)

WAVE7 = {'shield_star': shield_star, 'crystal_sword': crystal_sword,
         'heart_pendant': heart_pendant, 'ruby_ring': ruby_ring, 'snowball': snowball}
