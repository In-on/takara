# 第6弾：記念コイン（金貨：王冠・羅針・双剣／銀貨：一角獣・宝箱・肉球）
# treasures.py から wave5.py の後に exec される。コインは XY 面に作り（表＝+Z）、hero で表を正面（-Y）へ向ける。
# 本体：多段の縁・星の帯・粒の輪・彫刻の地（ギョーシェ）・磨いたなめらかな側面。中央のモチーフはシンプルな立体。

for k, v in {'coin_gold': ((1, .7, .25), 1, .18), 'coin_gold_field': ((.9, .6, .2), 1, .32), 'coin_gold_side': ((1, .72, .28), 1, .1),
             'coin_silver': ((.85, .87, .9), 1, .18), 'coin_silver_field': ((.72, .74, .78), 1, .32), 'coin_silver_side': ((.88, .9, .93), 1, .1),
             'coin_gold_relief': ((1, .75, .3), 1, .45), 'coin_silver_relief': ((.9, .92, .95), 1, .45)}.items():
    M[k] = get_mat(k, *v)
UVKEEP |= {'coin_gold', 'coin_gold_field', 'coin_silver', 'coin_silver_field', 'coin_gold_relief', 'coin_silver_relief'}

ZS = .9                        # 厚みの倍率（薄めのコイン）
RZ = .6                        # 中央の模様・地の星の浮き出しの高さの倍率（薄いコインに合わせる）
ZF = .062 * ZS                 # 地（フィールド）の高さ

def planar_uv(ob):
    """コインの面に平行な UV（中心＝0.5）。細かな傷と彫刻の模様用"""
    me = ob.data; uv = me.uv_layers.new(name='UVMap')
    for poly in me.polygons:
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv = (co.x * .5 + .5, co.y * .5 + .5)
    return ob

def cadd(A, ob, mat):
    if mat in UVKEEP: planar_uv(ob)
    return A.add(ob, mat)

def xf(ob, Mx):
    ob.data.transform(Mx); ob.data.update(); return ob

def faceM(s, rz=None):
    """面の上（ローカル z＝0 が地の表面）→ コイン座標。裏面は Y 軸まわりに 180° 回し、裏から見ても同じ向きに読める。rz：浮き出しの高さの倍率"""
    T = Matrix.Translation((0, 0, ZF)) @ Matrix.Diagonal((1, 1, RZ if rz is None else rz, 1))
    return T if s > 0 else Matrix.Rotation(math.pi, 4, 'Y') @ T

def star_mesh(tips, valley, h, rot=0.0):
    """面取りした星（中心が尖った多角錐）。tips：各とげの長さの列"""
    n = len(tips); V = [(0, 0, h)]; F = []
    for i in range(n):
        a = rot + TAU * i / n; b = a + TAU / n / 2
        V.append((tips[i] * math.cos(a), tips[i] * math.sin(a), 0))
        V.append((valley * math.cos(b), valley * math.sin(b), 0))
    for i in range(n):
        t, vv, t2 = 1 + 2 * i, 2 + 2 * i, 1 + 2 * ((i + 1) % n)
        F += [(0, t, vv), (0, vv, t2)]
    return mk(V, F, False)

def star4(A, Mx, p, size, h, mat, rot=math.pi / 4):
    ob = star_mesh([size] * 4, size * .3, h, rot)
    cadd(A, xf(ob, Mx @ Matrix.Translation((p[0], p[1], 0))), mat)

def leaf_outline(l, w):
    return catmull([(0, -l / 2), (w * .55, -l * .15), (0, l / 2), (-w * .55, -l * .15)], 3, closed=True)

def laurel(A, Mx, mat, a0, a1, r=.5, n=7, side=1):
    """月桂樹の枝（弧に沿った茎と、交互に左右へ出る葉）。a0→a1 の向きへ伸びる"""
    q = lambda a, rr=r: Vector((side * rr * math.cos(math.radians(a)), rr * math.sin(math.radians(a)), 0))
    cadd(A, tube([Mx @ (q(a0 + (a1 - a0) * i / 32) + Vector((0, 0, .012))) for i in range(25)], .009, bres=1), mat)
    for i in range(n):
        a = a0 + (a1 - a0) * (i + .5) / n; t = q(a + (a1 - a0) * .01) - q(a); base = math.atan2(t.y, t.x) - math.pi / 2
        for io in (-1, 1):
            p = q(a, r + io * .042)
            Ml = Mx @ Matrix.Translation((p.x, p.y, .016)) @ Matrix.Rotation(base - io * side * .55, 4, 'Z')
            cadd(A, plate(leaf_outline(.085 - .02 * i / n, .036), .008, .005, Ml), mat)

def coin_body(A, metal):
    """コイン本体（両面）：多段の縁、星の帯、粒の輪、彫刻の地、磨いた側面"""
    mc, mf, ms = 'coin_' + metal, 'coin_' + metal + '_field', 'coin_' + metal + '_side'
    z = lambda pts: [(r, zz * ZS) for r, zz in pts]
    side = z([(1.003, 0), (.998, .09), (.985, .11)])                                  # 側面：なめらかな面（溝なし）
    rim = z([(.985, .11), (.968, .124), (.945, .127), (.925, .117), (.915, .097), (.80, .097), (.79, .107),
             (.768, .106), (.76, .087), (.70, .087), (.69, .098), (.672, .095), (.665, .072)])
    field = z([(.665, .072), (.6, .066), (.3, .063), (.0005, .062)])
    for prof, mat in ((side, ms), (rim, mc), (field, mf)):
        cadd(A, lathe(prof, 180), mat)
        cadd(A, lathe([(r, -zz) for r, zz in reversed(prof)], 180), mat)
    for s in (1, -1):
        Mx = faceM(s, 1)
        def on(z_):                                       # 縁の高さ（地からの相対）へ
            return Mx @ Matrix.Translation((0, 0, (z_ - .062) * ZS))
        # 外の帯の大きな星（8つ）と、その間の打ち出しの粒
        for k in range(8):
            a = TAU * k / 8 + math.pi / 2
            star4(A, on(.097), (.858 * math.cos(a), .858 * math.sin(a)), .062 if k % 2 == 0 else .046, .04, mc)
            for j in range(1, 4):
                b = a + TAU / 8 * j / 4
                cadd(A, beads([on(.097) @ Vector((.858 * math.cos(b), .858 * math.sin(b), 0))], .011, 6, 4), mc)
        # 粒の輪
        cadd(A, beads([on(.087) @ Vector((.73 * math.cos(TAU * i / 84), .73 * math.sin(TAU * i / 84), .004)) for i in range(84)], .0115, 6, 4), mc)
        # 外周の縁の細い刻み線（縁取りの段を強調）
        cadd(A, tube([on(.122) @ Vector((.946 * math.cos(TAU * i / 112), .946 * math.sin(TAU * i / 112), .006)) for i in range(112)], .006, cyclic=True, bres=2), mc)

def field_stars(A, metal, n=10, r=.58, skip=()):
    mc = 'coin_' + metal + '_relief'
    for s in (1, -1):
        Mx = faceM(s)
        for k in range(n):
            if k in skip: continue
            a = TAU * k / n + math.pi / 2
            star4(A, Mx, (r * math.cos(a), r * math.sin(a)), .058 + .014 * (k % 2), .045, mc, rot=0.0)

def finish_coin(A):
    return hero(A.finish(), math.pi / 2, 0)

# ================= 中央のモチーフ（参考画像を座標で測って再現。座標は画像のコイン半径＝1 の単位） =================
def KM(Mx, K, off=(0, 0)):
    """参考画像の座標 → 地の上の座標（xy だけ K 倍）"""
    return Mx @ Matrix.Translation((off[0], off[1], 0)) @ Matrix.Diagonal((K, K, 1, 1))

def gem(A, M4, p, up, side, down, h, mat, rot=0.0, z=0.0):
    """面取りした菱形の鋲（上・横・下のとがり）"""
    V = [(0, 0, h), (side, 0, 0), (0, up, 0), (-side, 0, 0), (0, -down, 0)]     # 菱形の四角すい（4面の面取り）
    ob = mk(V, [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1)], False)
    cadd(A, xf(ob, M4 @ Matrix.Translation((p[0], p[1], z)) @ Matrix.Rotation(rot, 4, 'Z')), mat)

def qbez(p0, p1, p2, n=8):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in [k / n for k in range(n + 1)]]

def leafy(A, M4, pts, n, L, W, mat, z=.012, top=True, sz=None):
    """月桂樹の枝：茎（pts に沿う）と、左右交互に斜め上へ出る尖った葉"""
    P = catmull(pts, 8)
    cadd(A, tube([M4 @ Vector((q.x, q.y, z)) for q in P], .011, bres=1), mat)
    m = len(P)
    for i in range(n):
        t = (i + .6) / (n + .3); j = min(m - 2, int(t * (m - 1))); q = P[j]; tg = (P[j + 1] - P[j]).normalized()
        ang = math.atan2(tg.y, tg.x)
        for io in (-1, 1):
            a = ang + io * .42; f = (sz[i] if sz else 1.0)
            c = Vector((q.x, q.y)) + Vector((math.cos(a), math.sin(a))) * (L * f * .5)
            Ml = M4 @ Matrix.Translation((c.x, c.y, z + .004)) @ Matrix.Rotation(a - math.pi / 2, 4, 'Z')
            cadd(A, plate(leaf_outline(L * f, W * f), .01, .008, Ml), mat)
    if top:
        q = P[-1]; tg = (P[-1] - P[-2]).normalized(); a = math.atan2(tg.y, tg.x)
        c = Vector((q.x, q.y)) + Vector((math.cos(a), math.sin(a))) * L * .45
        cadd(A, plate(leaf_outline(L, W), .01, .008, M4 @ Matrix.Translation((c.x, c.y, z + .004)) @ Matrix.Rotation(a - math.pi / 2, 4, 'Z')), mat)

def mirror_x(pts):
    return [(-x, y) for x, y in reversed(pts)]

# ---------------- 金貨：王冠 ----------------
def coin_crown():
    A = Acc('coin_crown'); coin_body(A, 'gold'); mc = 'coin_gold_relief'
    # 王冠の輪郭（左半分を作り、左右対称に）：外へ開いた左右の柱、谷の小さなとげ、中央の高い柱
    half = [(-.40, -.02), (-.42, .08), (-.45, .18), (-.505, .225), (-.475, .335), (-.365, .262), (-.378, .2), (-.36, .14),
            (-.31, .065), (-.25, .045), (-.215, .16), (-.18, .05), (-.12, .07), (-.075, .14), (-.052, .25), (-.045, .33),
            (-.105, .405), (0, .575)]                                           # 左右の柱と中央の柱（先は矢じり形）
    outline = half + mirror_x(half)[1:]
    for s in (1, -1):
        Mx = faceM(s); K = .86; P = KM(Mx, K, (0, .02))
        cadd(A, plate(outline, .03, .016, P @ Matrix.Translation((0, 0, .035))), mc)
        gem(A, P, (0, .455), .1, .068, .1, .05, mc, z=.078)                           # 中央の穂先
        gem(A, P, (-.44, .275), .055, .045, .05, .04, mc, rot=.3, z=.078)                # 左右の穂先（外へ傾く）
        gem(A, P, (.44, .275), .055, .045, .05, .04, mc, rot=-.3, z=.078)
        cadd(A, plate([(-.43, -.155), (.43, -.155), (.44, -.01), (-.44, -.01)], .028, .016, P @ Matrix.Translation((0, 0, .045))), mc)   # 帯
        for x in (-.32, -.16, 0, .16, .32):                                          # 帯の菱形の鋲
            gem(A, P, (x, -.082), .07, .05, .07, .05, mc, z=.094)
        top = qbez((-.45, -.18), (0, -.2), (.45, -.18), 12); bot = qbez((.43, -.27), (0, -.335), (-.43, -.27), 12)
        ring = catmull(top + [(.47, -.225)] + bot + [(-.47, -.225)], 2, closed=True)    # 下の輪（手前へ丸く張り出す）
        cadd(A, plate(ring, .035, .02, P @ Matrix.Translation((0, 0, .05))), mc)
        cadd(A, tube([P @ Vector((x, y - .012, .1)) for x, y in top[1:-1]], .009, bres=1), mc)
        # 月桂樹：下の中央から左右へ、縁に沿って上まで
        br = [(-.06, -.63), (-.3, -.56), (-.5, -.4), (-.61, -.15), (-.61, .12), (-.53, .37), (-.4, .54)]
        sz = [1.0] * 11
        leafy(A, P, br, 11, .16, .058, mc, sz=sz)
        leafy(A, P, [(-x, y) for x, y in br], 11, .16, .058, mc, sz=sz)
        gem(A, P, (0, .63), .08, .055, .08, .06, mc)                                 # 上の菱形
        gem(A, P, (0, -.5), .08, .05, .05, .05, mc)                                   # 下の小さな飾り
        cadd(A, beads([P @ Vector((x, -.545, .012)) for x in (-.04, .04)], .016, 8, 6), mc)
    return finish_coin(A)

# ---------------- 金貨：羅針 ----------------
def coin_compass():
    A = Acc('coin_compass'); coin_body(A, 'gold'); mc = 'coin_gold_relief'
    for s in (1, -1):
        Mx = faceM(s); K = .87; P = KM(Mx, K)
        ring = [(.445, 0), (.448, .014), (.458, .022), (.487, .022), (.497, .014), (.5, 0)]   # 浮き出た輪（帯）
        cadd(A, xf(lathe([(r * K, z) for r, z in ring], 128), Mx), mc)
        cadd(A, xf(lathe([(r * K, z) for r, z in [(.425, 0), (.428, .008), (.432, 0)]], 128), Mx), mc)
        cadd(A, xf(star_mesh([.57] * 4, .1, .11, math.pi / 4), P @ Matrix.Translation((0, 0, .004))), mc)   # 斜めの4本（短い）
        cadd(A, xf(star_mesh([.75] * 4, .115, .17, math.pi / 2), P @ Matrix.Translation((0, 0, .006))), mc)  # 東西南北の4本（長い）
        for ang in (25, 52, 128, 155, 205, 232, 308, 335, 70, 110, 250, 290):          # 地に散らした小さな星
            r = .66 if ang % 90 not in (70, 20) else .66
            a = math.radians(ang); star4(A, P, (r * math.cos(a), r * math.sin(a)), .075, .04, mc)
    return finish_coin(A)

# ---------------- 金貨：双剣 ----------------
def blade_mesh(L, tl, hw, h):
    """鎬（しのぎ）のある剣身：中央の稜線で左右の面に分かれ、先端はとがる"""
    V = [(-hw, 0, 0), (0, 0, h), (hw, 0, 0), (-hw, L, 0), (0, L, h), (hw, L, 0), (0, L + tl, 0)]
    F = [(0, 1, 4, 3), (1, 2, 5, 4), (3, 4, 6), (4, 5, 6), (0, 2, 1)]
    return mk(V, F, False)

def sword(A, M4, mc, z):
    cadd(A, xf(blade_mesh(.86, .2, .075, .06), M4 @ Matrix.Translation((0, .03, z))), mc)
    cadd(A, plate([(-.19, -.035), (.19, -.035), (.19, .035), (-.19, .035)], .03, .014, M4 @ Matrix.Translation((0, 0, z + .03))), mc)   # 鍔
    cadd(A, plate([(-.034, -.3), (.034, -.3), (.034, -.03), (-.034, -.03)], .022, .012, M4 @ Matrix.Translation((0, 0, z + .022))), mc)  # 柄
    for k in range(3):
        cadd(A, tube([M4 @ Vector((x, -.09 - k * .07 + x * .3, z + .045)) for x in (-.036, .036)], .008, bres=1), mc)
    cadd(A, xf(ell((0, 0, 0), .058, .068, .04, 20, 10), M4 @ Matrix.Translation((0, -.355, z + .03))), mc)    # 柄頭

def coin_swords():
    A = Acc('coin_swords'); coin_body(A, 'gold'); mc = 'coin_gold_relief'
    th = math.atan2(.69, .73)
    for s in (1, -1):
        Mx = faceM(s); K = .87; P = KM(Mx, K)
        sword(A, P @ Matrix.Translation((-.25, -.26, 0)) @ Matrix.Rotation(-th, 4, 'Z'), mc, 0.0)     # 右上へ向かう剣（下）
        sword(A, P @ Matrix.Translation((.26, -.27, 0)) @ Matrix.Rotation(th, 4, 'Z'), mc, .055)       # 左上へ向かう剣（上に重なる）
        br = [(-.42, -.44), (-.54, -.3), (-.61, -.08), (-.61, .14), (-.55, .33), (-.5, .42)]
        leafy(A, P, br, 7, .17, .062, mc)
        leafy(A, P, [(-x, y) for x, y in br], 7, .17, .062, mc)
        gem(A, P, (0, .6), .09, .06, .09, .06, mc); gem(A, P, (0, -.6), .09, .06, .09, .06, mc)
    return finish_coin(A)

# ---------------- 銀貨：一角獣 ----------------
def coin_unicorn():
    A = Acc('coin_unicorn'); coin_body(A, 'silver'); field_stars(A, 'silver', 12, .58, skip=(0, 1, 8)); mc = 'coin_silver_relief'
    head = [(-.44, -.07), (-.41, .02), (-.33, .12), (-.25, .2), (-.19, .29), (-.15, .34), (-.08, .38), (.02, .37), (.12, .37),
            (.24, .3), (.33, .14), (.37, -.04), (.33, -.22), (.23, -.38), (.09, -.5), (-.05, -.57), (-.175, -.61),
            (-.12, -.5), (-.08, -.38), (-.05, -.27), (-.07, -.2), (-.16, -.225), (-.25, -.25), (-.33, -.215), (-.41, -.18), (-.455, -.13)]
    def strand(p0, p1, p2, W):
        """根元が太く、先がとがって外へ流れるたてがみの房"""
        C = qbez(p0, p1, p2, 14); up = []; lo = []
        for i in range(len(C)):
            a_, b_ = Vector(C[max(i - 1, 0)]), Vector(C[min(i + 1, len(C) - 1)]); t_ = (b_ - a_).normalized(); n_ = Vector((-t_.y, t_.x))
            u = i / (len(C) - 1); w_ = W * (1 - u) ** .8 * (.7 + .3 * math.sin(math.pi * min(1, u * 1.6)))
            up.append(tuple(Vector(C[i]) + n_ * w_)); lo.append(tuple(Vector(C[i]) - n_ * w_ * .7))
        return up + lo[::-1][1:-1], C
    STR = [((-.02, .34), (.12, .52), (.3, .5), .075), ((.08, .32), (.27, .46), (.42, .36), .08), ((.17, .26), (.37, .33), (.5, .19), .08),
           ((.24, .14), (.44, .17), (.54, .0), .08), ((.28, .0), (.47, -.02), (.53, -.19), .075), ((.27, -.14), (.45, -.2), (.48, -.37), .072),
           ((.21, -.28), (.38, -.37), (.39, -.53), .068), ((.11, -.4), (.26, -.51), (.22, -.64), .06),
           ((-.13, .34), (-.1, .45), (.0, .49), .05)]
    locks = [strand(*st_)[0] for st_ in STR]
    cheek = [(-.2, -.2), (-.05, -.2), (.06, -.06), (.07, .08), (-.01, .14), (-.1, .09), (-.18, -.04)]
    for s in (1, -1):
        Mx = faceM(s); K = .86; P = KM(Mx, K, (.02, .02))
        cadd(A, plate(catmull(head, 3, closed=True), .035, .032, P @ Matrix.Translation((0, 0, .04))), mc)
        for k, lk in enumerate(locks):
            zk = .082 + .007 * (len(locks) - k)
            cadd(A, plate(lk, .016, .014, P @ Matrix.Translation((0, 0, zk))), mc)
            C = strand(*STR[k])[1]
            cadd(A, tube([P @ Vector((x, y, zk + .032)) for x, y in C[2:-4]], .0055, bres=1), mc)
        cadd(A, tube([P @ Vector((x, y, .108)) for x, y in catmull([(-.2, -.215), (-.06, -.19), (.03, -.1), (.06, .02), (.02, .12)], 6)], .013, bres=2), mc)   # 頬からあごの線
        ear = catmull([(-.04, .34), (-.02, .48), (.02, .6), (.05, .5), (.09, .36)], 4, closed=True)
        cadd(A, plate(ear, .025, .02, P @ Matrix.Translation((0, 0, .07))), mc)
        cadd(A, plate(catmull([(-.01, .38), (.015, .52), (.045, .39)], 4, closed=True), .008, .006, P @ Matrix.Translation((0, 0, .1))), mc)
        # 角：ねじれの段がある円すい（額から左上へ）
        base, tip = Vector((-.16, .33)), Vector((-.4, .68)); dv = tip - base; L = dv.length; ang = math.atan2(dv.y, dv.x) - math.pi / 2
        HM = P @ Matrix.Translation((base.x, base.y, .1)) @ Matrix.Scale(.55, 4, (0, 0, 1)) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Rotation(-math.pi / 2, 4, 'X')
        horn = lathe([(.0005, 0), (.062, 0)] + [(.062 * (1 - t / 16) ** .9, L * t / 16) for t in range(1, 16)] + [(.0005, L)], 40)
        cadd(A, xf(horn, HM), mc)
        hx = [Vector(((.062 * (1 - t) ** .9 + .004) * math.cos(t * 5.5 * TAU), L * t, (.062 * (1 - t) ** .9 + .004) * math.sin(t * 5.5 * TAU))) for t in [i / 160 for i in range(4, 150)]]
        cadd(A, tube([HM @ v for v in hx], .009, radii=[1 - .7 * i / len(hx) for i in range(len(hx))], bres=1), mc)   # らせんの溝
        # 目（アーモンド形のふちと瞳）、眉の段、鼻の穴、口、頬の線
        eye = [(-.2, .14), (-.15, .175), (-.1, .17), (-.13, .145), (-.17, .13)]
        cadd(A, plate(catmull(eye, 4, closed=True), .006, .006, P @ Matrix.Translation((0, 0, .112))), mc)
        cadd(A, tube([P @ Vector((x, y, .124)) for x, y in catmull(eye, 4, closed=True)], .009, cyclic=True, bres=1), mc)
        cadd(A, xf(ell((0, 0, 0), .028, .02, .012, 12, 8), P @ Matrix.Translation((-.145, .155, .118))), 'coin_silver_field')   # 瞳（暗い色）
        cadd(A, tube([P @ Vector((x, y, .115)) for x, y in catmull([(-.24, .17), (-.16, .225), (-.07, .2)], 6)], .013, bres=2), mc)
        cadd(A, tube([P @ Vector((-.385 + .025 * math.cos(TAU * i / 12), -.1 + .016 * math.sin(TAU * i / 12), .112)) for i in range(12)], .008, cyclic=True, bres=1), mc)
        cadd(A, xf(ell((0, 0, 0), .02, .012, .008, 10, 6), P @ Matrix.Translation((-.385, -.1, .108))), 'coin_silver_field')   # 鼻の穴
        cadd(A, tube([P @ Vector((x, y, .112)) for x, y in catmull([(-.45, -.16), (-.39, -.15), (-.32, -.175)], 4)], .009, bres=1), mc)
        cadd(A, tube([P @ Vector((x, y, .108)) for x, y in catmull([(.2, -.12), (.12, -.3), (-.02, -.44), (-.12, -.53)], 6)], .009, bres=1), mc)
    return finish_coin(A)

# ---------------- 銀貨：宝箱 ----------------
def coin_chest():
    A = Acc('coin_chest'); coin_body(A, 'silver'); field_stars(A, 'silver', 12, .6, skip=(1, 11)); mc = 'coin_silver_relief'
    w, d = .8, .5; R = d / 2; RY = R * 1.15; yb, yt = -.3, .1                 # 箱の幅・奥行き・底と上端（立体で作り、斜めに向けて浅く押しつぶす）
    def box(sx, sy, sz, c, bev=.012):
        return plate([(-sx / 2, -sy / 2), (sx / 2, -sy / 2), (sx / 2, sy / 2), (-sx / 2, sy / 2)], sz / 2, bev, Matrix.Translation(c))
    lid_o = [(R, yt)] + [(R * math.cos(math.pi * i / 20), yt + .03 + R * .85 * math.sin(math.pi * i / 20)) for i in range(21)] + [(-R, yt)]
    Ry = Matrix.Rotation(math.pi / 2, 4, 'Y')
    for s in (1, -1):
        Mx = faceM(s); K = .9; fl = .14; a = math.radians(-13)
        RT = Matrix.Rotation(.2, 4, 'X') @ Matrix.Rotation(a, 4, 'Y')            # 少し上から見下ろす向き（ふたの上面が見える）
        zoff = -min((RT @ Vector((x, y, z))).z for x in (-w / 2 - .05, w / 2 + .05) for y in (yb - .03, yt + .06 + RY) for z in (-d / 2 - .05, d / 2 + .05)) * fl - .012
        CT = KM(Mx, K, (-.05, .0)) @ Matrix.Translation((0, 0, zoff)) @ Matrix.Diagonal((1, 1, fl, 1)) @ RT
        parts = [box(w, yt - yb, d, (0, (yt + yb) / 2, 0), .01)]
        for x, z in ((-w / 2, d / 2), (w / 2, d / 2), (w / 2, -d / 2)):     # 角の金具（縦）
            parts.append(box(.07, yt - yb, .07, (x, (yt + yb) / 2, z)))
        parts.append(box(w + .06, .065, d + .06, (0, yt - .01, 0)))         # 上の帯
        parts.append(box(w + .08, .07, d + .08, (0, yb + .04, 0)))          # 底の帯（台座）
        for x in (-w / 2, w / 2):                                           # 四隅の足
            for z in (-d / 2, d / 2):
                parts.append(box(.1, .07, .1, (x, yb - .02, z)))
        for o in parts:
            cadd(A, xf(o, CT), mc)
        for y in (-.17, -.04):                                               # 板の継ぎ目（前と横）
            cadd(A, tube([CT @ Vector((x, y, d / 2 + .004)) for x in (-w / 2 + .04, w / 2 - .04)], .009, bres=1), mc)
            cadd(A, tube([CT @ Vector((w / 2 + .004, y, z)) for z in (d / 2 - .04, -d / 2 + .04)], .009, bres=1), mc)
        def lid_mesh(x0, x1, rr, ry):                                        # かまぼこ形（両端はふさぐ）
            n = 24; V = []; F = []
            for x in (x0, x1):
                V.append((x, yt - .01, 0))
                for i in range(n + 1):
                    th = math.pi * i / n; V.append((x, yt - .01 + .04 + ry * math.sin(th), rr * math.cos(th)))
            m = n + 2
            for i in range(n):
                F.append((1 + i, 2 + i, m + 2 + i, m + 1 + i))
                F.append((0, 2 + i, 1 + i)); F.append((m, m + 1 + i, m + 2 + i))
            F.append((1, m + 1, m, 0)); F.append((0, m, m + n + 1, n + 1))
            ob = mk(V, F, True); clean(ob, True); return ob
        cadd(A, xf(lid_mesh(-w / 2, w / 2, R + .015, RY), CT), mc)
        for x in (-w / 2 + .03, w / 2 - .03):                                # ふたの両端の帯
            cadd(A, xf(lid_mesh(x - .035, x + .035, R + .035, RY + .02), CT), mc)
        for t in (.2, .4, .6, .8):                                           # ふたの板の継ぎ目
            ang = math.pi * t; y = yt + .03 + (RY + .006) * math.sin(ang); z = (R + .021) * math.cos(ang)
            cadd(A, tube([CT @ Vector((x, y, z)) for x in (-w / 2 + .07, w / 2 - .07)], .012, bres=1), mc)
        lock = catmull([(-.085, -.12), (.085, -.12), (.095, .06), (.065, .1), (-.065, .1), (-.095, .06)], 3, closed=True)
        key = [(-.012, -.045), (-.02, -.09), (.02, -.09), (.012, -.045)] + [(.022 * math.cos(a_), .0 + .022 * math.sin(a_)) for a_ in [-1.0 + i * (math.pi + 2.0) / 14 for i in range(15)]]
        cadd(A, plate(lock, .03, .012, CT @ Matrix.Translation((0, yt - .06, d / 2 + .045))), mc)   # 錠前（ふたと箱の合わせ目）
        cadd(A, plate(key, .006, .004, CT @ Matrix.Translation((0, yt - .06, d / 2 + .09))), 'coin_silver_field')   # 鍵穴（暗い色）
    return finish_coin(A)

# ---------------- 銀貨：肉球 ----------------
def coin_paw():
    A = Acc('coin_paw'); coin_body(A, 'silver'); field_stars(A, 'silver', 12, .58); mc = 'coin_silver_relief'
    pad = catmull([(0, .06), (.12, .04), (.22, -.06), (.32, -.2), (.36, -.32), (.3, -.43), (.18, -.44), (.08, -.43), (0, -.45),
                   (-.08, -.43), (-.18, -.44), (-.3, -.43), (-.36, -.32), (-.32, -.2), (-.22, -.06), (-.12, .04)], 4, closed=True)
    def oval(rx, ry):
        return [(rx * math.cos(TAU * i / 40), ry * math.sin(TAU * i / 40)) for i in range(40)]
    for s in (1, -1):
        Mx = faceM(s); K = .88; P = KM(Mx, K, (0, .01))
        cadd(A, plate(pad, .03, .045, P @ Matrix.Translation((0, 0, .045))), mc)
        for x, y, rx, ry, rot in ((-.15, .35, .1, .14, .12), (.15, .35, .1, .14, -.12), (-.385, .1, .085, .125, .42), (.385, .1, .085, .125, -.42)):
            cadd(A, plate(oval(rx, ry), .025, .04, P @ Matrix.Translation((x, y, .04)) @ Matrix.Rotation(rot, 4, 'Z')), mc)
    return finish_coin(A)


# ---------------- 銀貨：海賊旗（ドクロと交差した骨） ----------------
def coin_skull():
    A = Acc('coin_unicorn'); coin_body(A, 'silver'); field_stars(A, 'silver', 12, .6, skip=(0,)); mc = 'coin_silver_relief'; dk = 'coin_silver_field'
    def oval(cx, cy, rx, ry, n=36, rot=0.0):
        return [(cx + rx * math.cos(TAU * i / n) * math.cos(rot) - ry * math.sin(TAU * i / n) * math.sin(rot),
                 cy + rx * math.cos(TAU * i / n) * math.sin(rot) + ry * math.sin(TAU * i / n) * math.cos(rot)) for i in range(n)]
    # 頭：丸い頭頂、少しすぼまる頬、四角いあご
    cran = [(.29 * math.cos(math.radians(a)), .12 + .3 * math.sin(math.radians(a))) for a in range(-30, 211, 8)]
    head = cran + [(-.22, -.07), (-.17, -.12), (-.16, -.25), (-.1, -.29), (.1, -.29), (.16, -.25), (.17, -.12), (.22, -.07)]
    for sd in (1, -1):
        Mx = faceM(sd); K = .9; P = KM(Mx, K, (0, .03))
        # 交差した骨（頭の後ろ）：太い軸と両端のふたこぶ
        for a0 in (math.radians(38), math.radians(142)):
            d = Vector((math.cos(a0), math.sin(a0))); n_ = Vector((-d.y, d.x)); c = Vector((0, -.1))
            e0, e1 = c - d * .5, c + d * .5
            cadd(A, tube([P @ Vector((q.x, q.y, .05)) for q in (e0 + d * .04, e1 - d * .04)], .045, bres=3), mc)
            for e in (e0, e1):
                cadd(A, beads([P @ Vector((q.x, q.y, .05)) for q in (e + n_ * .045, e - n_ * .045)], .058, 16, 12), mc)
        cadd(A, plate(head, .035, .04, P @ Matrix.Translation((0, 0, .07))), mc)
        # 目のくぼみ・鼻・歯（暗い色の象嵌）と、眉の段
        for x in (-.11, .11):
            cadd(A, plate(oval(x, .07, .078, .07, 36, -.25 * (1 if x > 0 else -1)), .006, .004, P @ Matrix.Translation((0, 0, .15))), dk)
            cadd(A, tube([P @ Vector((x + .09 * math.cos(t), .07 + .085 * math.sin(t), .152)) for t in [math.radians(a) for a in range(25, 160, 10)]], .012, bres=1), mc)
        cadd(A, plate([(0, -.025), (.035, -.1), (0, -.09), (-.035, -.1)], .006, .004, P @ Matrix.Translation((0, 0, .15))), dk)
        for x in (-.075, -.025, .025, .075):
            cadd(A, tube([P @ Vector((x, y, .153)) for y in (-.19, -.27)], .008, bres=1), dk)
        cadd(A, tube([P @ Vector((x, -.19, .153)) for x in (-.12, .12)], .008, bres=1), dk)
        # 頭頂のひびと、ほお骨の線
        cadd(A, tube([P @ Vector((x, y, .148)) for x, y in ((.05, .41), (.08, .33), (.06, .27), (.1, .22))], .007, bres=1), dk)
    return finish_coin(A)

# ---------------- 銀貨：錨（ロープが巻きつく） ----------------
def coin_anchor():
    A = Acc('coin_chest'); coin_body(A, 'silver'); field_stars(A, 'silver', 12, .6, skip=(0, 6)); mc = 'coin_silver_relief'
    for sd in (1, -1):
        Mx = faceM(sd); K = .92; P = KM(Mx, K, (0, 0))
        V3 = lambda x, y, z: P @ Vector((x, y, z))
        # 軸と上の輪
        cadd(A, plate([(-.04, -.42), (.04, -.42), (.035, .3), (-.035, .3)], .03, .02, P @ Matrix.Translation((0, 0, .05))), mc)
        cadd(A, tube([V3(.075 * math.sin(TAU * k / 32), .4 + .075 * math.cos(TAU * k / 32), .065) for k in range(32)], .026, cyclic=True, bres=2), mc)
        # 横木（両端に丸い玉）
        cadd(A, plate([(-.25, .2), (.25, .2), (.25, .26), (-.25, .26)], .03, .02, P @ Matrix.Translation((0, 0, .06))), mc)
        cadd(A, beads([V3(x, .23, .085) for x in (-.27, .27)], .042, 16, 12), mc)
        # 腕：下にふくらむ弧と、先の矢じり形の爪
        arc = [Vector((.38 * math.cos(math.radians(a)), -.06 + .38 * math.sin(math.radians(a)))) for a in range(200, 341, 5)]
        cadd(A, tube([V3(q.x, q.y, .07) for q in arc], .038, bres=3), mc)
        for q, nq in ((arc[0], arc[1]), (arc[-1], arc[-2])):
            d = (q - nq).normalized(); n_ = Vector((-d.y, d.x)); tip = q + d * .14
            fl = [tip, q + n_ * .075 - d * .02, q + d * .02, q - n_ * .075 - d * .02]
            cadd(A, plate([(v.x, v.y) for v in fl], .025, .015, P @ Matrix.Translation((0, 0, .06))), mc)
        cadd(A, plate([(0, -.52), (.06, -.42), (0, -.4), (-.06, -.42)], .025, .015, P @ Matrix.Translation((0, 0, .06))), mc)   # 下のとがり
        # ロープ：輪から軸に巻きつきながら下り、右の腕へ垂れる
        R = []
        for k in range(90):
            t = k / 89; y = .34 - .56 * t; ph = t * 4.5 * TAU
            R.append(Vector((.07 * math.sin(ph), y, .1 + .035 * math.cos(ph))))
        tail = [R[-1], Vector((.12, -.28, .1)), Vector((.2, -.22, .11)), Vector((.26, -.14, .1)), Vector((.3, -.04, .1))]
        path = R + catmull(tail, 6)[1:]
        cadd(A, tube([P @ v for v in path], .018, bres=2), mc)
    return finish_coin(A)

WAVE6 = {'coin_crown': coin_crown, 'coin_compass': coin_compass, 'coin_swords': coin_swords,
         'coin_unicorn': coin_skull, 'coin_chest': coin_anchor, 'coin_paw': coin_paw}
