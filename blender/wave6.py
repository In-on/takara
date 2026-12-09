# 第6弾：記念コイン（金貨：王冠・羅針・双剣／銀貨：一角獣・宝箱・肉球）
# treasures.py から wave5.py の後に exec される。コインは XY 面に作り（表＝+Z）、hero で表を正面（-Y）へ向ける。
# 本体：多段の縁・星の帯・粒の輪・彫刻の地（ギョーシェ）・磨いたなめらかな側面。中央のモチーフはシンプルな立体。

for k, v in {'coin_gold': ((1, .7, .25), 1, .18), 'coin_gold_field': ((.9, .6, .2), 1, .32), 'coin_gold_side': ((1, .72, .28), 1, .1),
             'coin_silver': ((.85, .87, .9), 1, .18), 'coin_silver_field': ((.72, .74, .78), 1, .32), 'coin_silver_side': ((.88, .9, .93), 1, .1),
             'coin_gold_relief': ((1, .75, .3), 1, .45), 'coin_silver_relief': ((.9, .92, .95), 1, .45)}.items():
    M[k] = get_mat(k, *v)
UVKEEP |= {'coin_gold', 'coin_gold_field', 'coin_silver', 'coin_silver_field', 'coin_gold_relief', 'coin_silver_relief'}

ZS = 1.45                      # 厚みの倍率（しっかりした厚み）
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

def faceM(s):
    """面の上（ローカル z＝0 が地の表面）→ コイン座標。裏面は Y 軸まわりに 180° 回し、裏から見ても同じ向きに読める"""
    T = Matrix.Translation((0, 0, ZF))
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
        cadd(A, lathe(prof, 128), mat)
        cadd(A, lathe([(r, -zz) for r, zz in reversed(prof)], 128), mat)
    for s in (1, -1):
        Mx = faceM(s)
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
    mc = 'coin_' + metal
    for s in (1, -1):
        Mx = faceM(s)
        for k in range(n):
            if k in skip: continue
            a = TAU * k / n + math.pi / 2
            star4(A, Mx, (r * math.cos(a), r * math.sin(a)), .03 + .008 * (k % 2), .02, mc)

def finish_coin(A):
    return hero(A.finish(), math.pi / 2, 0)

# ---------------- 金貨：王冠 ----------------
def coin_crown():
    A = Acc('coin_crown'); coin_body(A, 'gold'); mc = 'coin_gold_relief'
    for s in (1, -1):
        Mx = faceM(s)
        laurel(A, Mx, mc, 250, 145, side=-1); laurel(A, Mx, mc, 250, 145, side=1)
        P = lambda x, y, zz=0: Mx @ Matrix.Translation((x, y, zz))
        cadd(A, plate([(-.33, -.27), (.33, -.27), (.33, -.215), (-.33, -.215)], .02, .012, P(0, 0, .02)), mc)     # 台座の縁
        cadd(A, plate([(-.3, -.215), (.3, -.215), (.3, -.1), (-.3, -.1)], .03, .014, P(0, 0, .03)), mc)          # 帯
        crown = catmull([(-.29, -.1), (-.36, .17), (-.17, .0), (0, .27), (.17, .0), (.36, .17), (.29, -.1)], 3, closed=True)
        cadd(A, plate(crown, .03, .016, P(0, 0, .035)), mc)
        cadd(A, beads([P(x, y) @ Vector((0, 0, .05)) for x, y in ((-.36, .19), (0, .3), (.36, .19))], .035, 14, 10), mc)
        for x in (-.17, 0, .17):
            cadd(A, xf(ell((0, 0, 0), .028 if x else .036, .028, .018, 16, 10), P(x, -.157, .06)), mc)
        star4(A, Mx, (0, -.42), .045, .028, mc); star4(A, Mx, (0, .43), .035, .022, mc)
    return finish_coin(A)

# ---------------- 金貨：羅針 ----------------
def coin_compass():
    A = Acc('coin_compass'); coin_body(A, 'gold'); mc = 'coin_gold_relief'
    for s in (1, -1):
        Mx = faceM(s)
        cadd(A, tube([Mx @ Vector((.42 * math.cos(TAU * i / 128), .42 * math.sin(TAU * i / 128), .01)) for i in range(96)], .014, cyclic=True, bres=2), mc)
        cadd(A, tube([Mx @ Vector((.36 * math.cos(TAU * i / 128), .36 * math.sin(TAU * i / 128), .006)) for i in range(96)], .008, cyclic=True, bres=2), mc)
        cadd(A, beads([Mx @ Vector((.52 * math.cos(TAU * i / 48), .52 * math.sin(TAU * i / 48), .004)) for i in range(48)], .01, 6, 4), mc)
        rose = star_mesh([.56, .32, .56, .32, .56, .32, .56, .32], .13, .12, math.pi / 2)        # 八方位：長い4本と短い4本
        cadd(A, xf(rose, Mx @ Matrix.Translation((0, 0, .004))), mc)
        rose2 = star_mesh([.34] * 4, .1, .08, math.pi / 4)                                    # 斜めの短い針を重ねて厚く
        cadd(A, xf(rose2, Mx @ Matrix.Translation((0, 0, .006))), mc)
        cadd(A, beads([Mx @ Vector((0, 0, .12))], .03, 14, 10), mc)
    return finish_coin(A)

# ---------------- 金貨：双剣 ----------------
def sword(A, Mx, mc):
    blade = [(-.034, -.02), (.034, -.02), (.034, .4), (0, .5), (-.034, .4)]
    cadd(A, plate(blade, .02, .014, Mx @ Matrix.Translation((0, 0, .028))), mc)
    cadd(A, plate([(-.008, -.01), (.008, -.01), (.008, .41), (0, .47), (-.008, .41)], .006, .004, Mx @ Matrix.Translation((0, 0, .04))), mc)   # 鎬（しのぎ）
    guard = catmull([(-.13, -.065), (-.14, -.035), (.14, -.035), (.13, -.065), (0, -.06)], 3, closed=True)
    cadd(A, plate(guard, .02, .01, Mx @ Matrix.Translation((0, 0, .03))), mc)
    cadd(A, plate([(-.022, -.21), (.022, -.21), (.022, -.06), (-.022, -.06)], .016, .01, Mx @ Matrix.Translation((0, 0, .026))), mc)
    for k in range(4):                                   # 柄の巻き
        cadd(A, plate([(-.026, -.2 + k * .036), (.026, -.188 + k * .036), (.026, -.178 + k * .036), (-.026, -.19 + k * .036)], .006, .004, Mx @ Matrix.Translation((0, 0, .045))), mc)
    cadd(A, beads([Mx @ Vector((0, -.24, .035))], .04, 14, 10), mc)

def coin_swords():
    A = Acc('coin_swords'); coin_body(A, 'gold'); mc = 'coin_gold_relief'
    for s in (1, -1):
        Mx = faceM(s)
        laurel(A, Mx, mc, 245, 150, side=-1, r=.52); laurel(A, Mx, mc, 245, 150, side=1, r=.52)
        for k, ang in enumerate((-.72, .72)):
            sword(A, Mx @ Matrix.Translation((0, -.02, .02 * k)) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Translation((0, -.12, 0)), mc)
        star4(A, Mx, (0, .52), .04, .025, mc); star4(A, Mx, (0, -.5), .04, .025, mc)
    return finish_coin(A)

# ---------------- 銀貨：一角獣 ----------------
def coin_unicorn():
    A = Acc('coin_unicorn'); coin_body(A, 'silver'); field_stars(A, 'silver', 12, .58, skip=(0,)); mc = 'coin_silver_relief'
    head = catmull([(.4, -.55), (.05, -.55), (.0, -.35), (-.05, -.18), (-.18, -.12), (-.38, -.06), (-.5, -.04), (-.56, .02),
                    (-.57, .1), (-.52, .16), (-.3, .27), (-.12, .38), (-.02, .46), (.03, .56), (.1, .66), (.12, .53), (.2, .48),
                    (.32, .32), (.42, .05), (.45, -.25)], 4, closed=True)
    mane = [catmull([(.12, .55), (.24, .5), (.34, .32), (.28, .34), (.18, .45)], 3, closed=True),
            catmull([(.3, .36), (.42, .2), (.46, -.05), (.4, .04), (.33, .22)], 3, closed=True),
            catmull([(.42, .0), (.47, -.28), (.42, -.5), (.39, -.3), (.39, -.1)], 3, closed=True)]
    for s in (1, -1):
        Mx = faceM(s) @ Matrix.Translation((.02, -.02, 0))
        cadd(A, plate(head, .04, .03, Mx @ Matrix.Translation((0, 0, .04))), mc)
        for m_ in mane:
            cadd(A, plate(m_, .016, .014, Mx @ Matrix.Translation((0, 0, .115))), mc)
        cadd(A, tube([Mx @ Vector((x, y, .113)) for x, y in ((-.555, .035), (-.5, .03), (-.44, .045))], .008, bres=2), mc)   # 口
        # 角：根元から斜め上へ、ねじれの溝をもつ円すい
        base, tip = Vector((-.07, .44)), Vector((-.3, .84)); dv = (tip - base); L = dv.length; ang = math.atan2(dv.y, dv.x) - math.pi / 2
        horn = lathe([(.0005, 0), (.045, 0)] + [(.045 * (1 - t / 12) * (1 + .12 * (t % 2)), L * t / 12) for t in range(1, 12)] + [(.0005, L)], 48)
        cadd(A, xf(horn, Mx @ Matrix.Translation((base.x, base.y, .11)) @ Matrix.Scale(.5, 4, (0, 0, 1)) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Rotation(-math.pi / 2, 4, 'X')), mc)
        cadd(A, xf(ell((0, 0, 0), .038, .026, .022, 16, 10), Mx @ Matrix.Translation((-.13, .28, .125))), mc)      # 目
        cadd(A, xf(ell((0, 0, 0), .025, .016, .01, 12, 8), Mx @ Matrix.Translation((-.5, .1, .115))), mc)         # 鼻
    return finish_coin(A)

# ---------------- 銀貨：宝箱 ----------------
def coin_chest():
    A = Acc('coin_chest'); coin_body(A, 'silver'); field_stars(A, 'silver', 12, .58); mc = 'coin_silver_relief'
    lid = [(-.3, .03)] + [(-.3 * math.cos(math.pi * i / 16), .12 + .15 * math.sin(math.pi * i / 16)) for i in range(17)] + [(.3, .03)]
    for s in (1, -1):
        Mx = faceM(s) @ Matrix.Translation((0, -.02, 0)); P = lambda x, y, zz: Mx @ Matrix.Translation((x, y, zz))
        cadd(A, plate([(-.3, -.3), (.3, -.3), (.3, .02), (-.3, .02)], .035, .014, P(0, 0, .035)), mc)       # 箱
        cadd(A, plate(lid, .04, .014, P(0, 0, .04)), mc)                                                     # ふた
        for y in (-.2, -.1):                                                                                  # 板の継ぎ目
            cadd(A, plate([(-.28, y - .006), (.28, y - .006), (.28, y + .006), (-.28, y + .006)], .004, .003, P(0, 0, .075)), mc)
        cadd(A, plate([(-.33, -.005), (.33, -.005), (.33, .05), (-.33, .05)], .02, .01, P(0, 0, .08)), mc)   # ふちの帯
        cadd(A, plate([(-.33, -.33), (.33, -.33), (.33, -.28), (-.33, -.28)], .02, .01, P(0, 0, .065)), mc) # 底の帯
        for x in (-.2, .2):                                                                                   # 縦の金具
            cadd(A, plate([(x - .03, -.3), (x + .03, -.3), (x + .03, .02), (x - .03, .02)], .012, .008, P(0, 0, .08)), mc)
            yt = lambda xx: .12 + .15 * math.sqrt(max(0.0, 1 - (xx / .3) ** 2)) - .012
            cadd(A, plate([(x - .03, .03), (x + .03, .03), (x + .03, yt(x + .03)), (x - .03, yt(x - .03))], .012, .008, P(0, 0, .085)), mc)
        lock = catmull([(-.06, -.13), (.06, -.13), (.065, .0), (.04, .06), (-.04, .06), (-.065, .0)], 3, closed=True)
        key = [(-.006, -.04), (-.006, -.085), (.006, -.085), (.006, -.04)] + [(.016 * math.cos(a), -.025 + .016 * math.sin(a)) for a in [-.4 + i * (math.pi + .8) / 14 for i in range(15)]]
        cadd(A, plate_h([lock, key], .016, .008, P(0, 0, .11)), mc)                                          # 錠前（鍵穴つき）
    return finish_coin(A)

# ---------------- 銀貨：肉球 ----------------
def coin_paw():
    A = Acc('coin_paw'); coin_body(A, 'silver'); field_stars(A, 'silver', 12, .58); mc = 'coin_silver_relief'
    for s in (1, -1):
        Mx = faceM(s) @ Matrix.Translation((0, -.03, 0))
        for (x, y, rx, ry) in ((0, -.13, .2, .15), (-.11, -.22, .12, .1), (.11, -.22, .12, .1)):   # 大きな肉球（ハート形の丸み）
            cadd(A, xf(ell((0, 0, 0), rx, ry, .085, 28, 14), Mx @ Matrix.Translation((x, y, 0))), mc)
        for (x, y, a) in ((-.3, .1, .45), (-.11, .27, .12), (.11, .27, -.12), (.3, .1, -.45)):      # 指の肉球
            cadd(A, xf(ell((0, 0, 0), .075, .1, .07, 24, 12), Mx @ Matrix.Translation((x, y, 0)) @ Matrix.Rotation(a, 4, 'Z')), mc)
    return finish_coin(A)

WAVE6 = {'coin_crown': coin_crown, 'coin_compass': coin_compass, 'coin_swords': coin_swords,
         'coin_unicorn': coin_unicorn, 'coin_chest': coin_chest, 'coin_paw': coin_paw}
