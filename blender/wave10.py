# 第10弾：ハズレ枠のガラクタ（やわらかいビニールのおもちゃ）。図鑑には載せず、交換画面で数だけ見る
# 参考画像：blender/ref/junk_ref.jpg（クマ・ウサギ・車・アヒルの正面・横・後ろ）
# 寸法は参考画像を測った値：1 = 200 ピクセル。x は左右、z は高さ（底が 0）、-Y が正面

for _k, _c, _r in (('toy_brown', (.62, .25, .07), .62), ('toy_tan', (.92, .68, .42), .62), ('toy_red', (.85, .03, .03), .5),
                   ('toy_black', (.01, .01, .01), .15), ('toy_line', (.12, .04, .02), .5),
                   ('toy_white', (.93, .89, .88), .6), ('toy_pink', (.9, .35, .4), .6), ('toy_rose', (.85, .12, .2), .5),
                   ('toy_glass', (.08, .4, .9), .1), ('toy_grey', (.3, .3, .32), .5), ('toy_tire', (.03, .03, .035), .7),
                   ('toy_orange', (1, .2, .02), .45), ('toy_tail', (.6, .02, .02), .15), ('toy_red_dark', (.45, .01, .01), .5),
                   ('toy_yellow', (1, .62, .03), .5), ('toy_lamp', (.95, .95, .93), .15)):
    M[_k] = get_mat(_k, _c, 0, _r)


def mb10(elems, res=.022):
    """mball と同じ（BALL・ELL・CAP）に、角の丸い箱 ('CUBE', 中心, 半分の大きさ (x, y, z), 角の丸み) を足したもの"""
    mb = bpy.data.metaballs.new('mb'); mb.resolution = res; mb.render_resolution = res; mb.threshold = .6
    K = 1 / .575
    for e in elems:
        if e[0] == 'CUBE':                  # 見た目の大きさ ＝ size ＋ 0.575 × radius（測った値）
            h, f = e[2], e[3]
            el = mb.elements.new(type='CUBE'); el.co = e[1]; el.radius = f * K
            el.size_x, el.size_y, el.size_z = h[0] - f, h[1] - f, h[2] - f
        elif e[0] == 'BALL':
            el = mb.elements.new(type='BALL'); el.co = e[1]; el.radius = e[2] * K
        elif e[0] == 'ELL':
            el = mb.elements.new(type='ELLIPSOID'); el.co = e[1]; sz = e[2]; r = max(sz)
            el.radius = r * K; el.size_x, el.size_y, el.size_z = sz[0] / r, sz[1] / r, sz[2] / r
        else:
            p0, p1, r = Vector(e[1]), Vector(e[2]), e[3]; d = p1 - p0
            el = mb.elements.new(type='CAPSULE'); el.co = (p0 + p1) / 2; el.radius = r * K
            el.size_x = d.length / 2; el.rotation = Vector((1, 0, 0)).rotation_difference(d.normalized())
            el.use_negative = e[0] == 'NCAP'        # NCAP：その形をえぐる（タイヤのところ）
        el.stiffness = 2
    ob = link(bpy.data.objects.new('mb', mb))
    o2 = to_mesh(ob, smooth=True)
    bpy.data.metaballs.remove(mb)
    return o2


def proj_patch(S, corners, d, off=.006, thick=.008, n=8, K=10, NA=64):
    """角の丸い四角（4 隅 P00・P10・P01・P11 は体の外の点）を、向き d で体の表面へ写した薄い板（窓など）"""
    P00, P10, P01, P11 = [Vector(c) for c in corners]; d = Vector(d).normalized()
    def at(a, b):
        u, v = (a + 1) / 2, (b + 1) / 2
        q = (1 - u) * (1 - v) * P00 + u * (1 - v) * P10 + (1 - u) * v * P01 + u * v * P11
        p, nn = S.ray(q - d * 1.0, d, off)
        return p if p is not None else q
    V = [at(0, 0)]; F = []
    for k in range(1, K + 1):
        t = k / K
        for i in range(NA):
            th = TAU * i / NA; c, s_ = math.cos(th), math.sin(th)
            a = t * math.copysign(abs(c) ** (2 / n), c); b = t * math.copysign(abs(s_) ** (2 / n), s_)
            V.append(at(a, b))
    for i in range(NA):
        F.append((0, 1 + i, 1 + (i + 1) % NA))
    for k in range(K - 1):
        o0, o1 = 1 + k * NA, 1 + (k + 1) * NA
        for i in range(NA):
            F.append((o0 + i, o1 + i, o1 + (i + 1) % NA, o0 + (i + 1) % NA))
    ob = mk(V, F, True)
    if (V[1 + (K - 1) * NA] - V[0]).cross(V[1 + (K - 1) * NA + NA // 4] - V[0]).dot(d) > 0:
        ob.data.flip_normals()
    sm = ob.modifiers.new('s', 'SOLIDIFY'); sm.thickness = thick; sm.offset = -1
    return to_mesh(ob, smooth=True)


def _dome(A, S, x, z, r, h, mat, d=Vector((0, 1, 0)), y0=-3.0, sink=.3):
    """表面の (x, z) に、表面へ向けた低い丸いドーム（ライト・ボタンなど）"""
    p, n = S.front(x, z, 0.0, d, y0)
    if p is None:
        return
    b0 = -h * sink                                  # 底（表面より少し沈める）
    dome = [(r * math.cos(t), b0 + h * math.sin(t)) for t in [math.pi / 2 * i / 12 for i in range(12)]]
    ob = lathe([(.0005, b0)] + dome + [(.0005, b0 + h)], 48)
    ob.data.transform(frame(p, n))
    A.add(ob, mat)


def _ground(root):
    """いちばん低い点を高さ 0 に"""
    bpy.context.view_layer.update()
    lo = min((o.matrix_world @ Vector(v)).z for o in root.children_recursive if o.type == 'MESH' for v in o.bound_box)
    root.location.z = -lo
    return root


def _soft(A, ob, mat):
    """パーツを加え、その表面の当たり判定を返す"""
    A.add(ob, mat)
    return Surf(ob)


def _on(S, x, z, dims, mat, A, sink=.4, y0=-3.0, d=Vector((0, 1, 0))):
    """表面の (x, z) の位置に、表面へ向けた平たい楕円体を貼る。dims = (横, 厚み, 縦)。sink は厚みの何割を沈めるか"""
    p, n = S.front(x, z, 0.0, d, y0)
    if p is None:
        return None
    e = ell((0, 0, 0), dims[0], dims[2], dims[1], 40, 20)          # z 方向が厚み
    e.data.transform(frame(p - n * dims[1] * sink, n))
    A.add(e, mat)
    return p, n


def junk_bear():
    """クマのぬいぐるみ（参考画像の左上）：茶色の体、明るい口元・耳の内側・足の裏、黒い目と鼻、赤い蝶ネクタイ、丸いしっぽ"""
    A = Acc('junk_bear')
    # 頭と体は別に作り、首のところで分かれて見えるようにする
    head = mball([
        ('ELL', (0, -.02, 1.15), (.49, .42, .39)),                          # 頭
        ('BALL', (-.21, -.12, 1.0), .25), ('BALL', (.21, -.12, 1.0), .25),  # ほお（頭の下をふっくら）
        ('ELL', (-.4, .03, 1.45), (.17, .09, .17)), ('ELL', (.4, .03, 1.45), (.17, .09, .17)),   # 耳
    ])
    SH = _soft(A, head, 'toy_brown')
    body = mball([
        ('ELL', (0, .05, .42), (.38, .33, .36)),                            # 胴
        ('ELL', (0, -.02, .62), (.3, .27, .17)),                            # 胸
        ('ELL', (0, -.1, .34), (.3, .22, .26)),                             # おなか
        ('CAP', (-.3, -.04, .68), (-.5, -.14, .4), .12), ('BALL', (-.51, -.15, .38), .135),   # 腕（肩から外へ下がる）
        ('CAP', (.3, -.04, .68), (.5, -.14, .4), .12), ('BALL', (.51, -.15, .38), .135),
        ('CAP', (-.2, -.02, .18), (-.32, -.36, .2), .16), ('ELL', (-.34, -.4, .22), (.19, .17, .2)),   # 足（前へ投げ出す）
        ('CAP', (.2, -.02, .18), (.32, -.36, .2), .16), ('ELL', (.34, -.4, .22), (.19, .17, .2)),
        ('BALL', (0, .35, .24), .11),                                       # しっぽ
    ])
    SB = _soft(A, body, 'toy_brown')
    # 口元（明るい色の丸いふくらみ。横から見て前へ突き出す）
    mz = mball([('ELL', (0, -.37, .95), (.24, .17, .135))])
    SM = _soft(A, mz, 'toy_tan')
    # 耳の内側・足の裏（明るい色の平たい楕円。ふちは体に埋める）
    for sx in (-1, 1):
        _on(SH, sx * .41, 1.44, (.1, .03, .105), 'toy_tan', A, .45)
        _on(SB, sx * .345, .235, (.15, .05, .17), 'toy_tan', A, .65)
    # 目（つやのある黒）・鼻
    for sx in (-1, 1):
        _on(SH, sx * .22, 1.1, (.068, .035, .074), 'toy_black', A, .3)
    _on(SM, 0, 1.0, (.075, .045, .052), 'toy_black', A, .35)
    # 口：鼻から下へ短い線、そこから左右へ「ω」の笑い口
    A.add(curve_on(SM, [(0, .975 - .045 * i / 6) for i in range(7)], .002, .009), 'toy_line')
    for sx in (-1, 1):
        A.add(curve_on(SM, [(sx * .06 * (1 - math.cos(math.pi * t)), .93 - .03 * math.sin(math.pi * t) + .012 * t)
                            for t in [i / 12 for i in range(13)]], .002, .009), 'toy_line')
    # 赤い蝶ネクタイ：あごの下
    p, n = SB.front(0, .64, .0)
    _bow(A, p + Vector((0, -.03, 0)))
    return _ground(hero(A.finish(), 0, 0))


def _bow(A, c, k=1.0, mat='toy_red'):
    """蝶ネクタイ：真ん中の結び目から、外へいくほど縦に広がる左右の羽（k は大きさの倍率）"""
    E = [('ELL', tuple(c), (.06 * k, .05 * k, .065 * k))]
    for sx in (-1, 1):
        E += [('ELL', tuple(c + Vector((sx * .09 * k, .01 * k, 0))), (.07 * k, .04 * k, .085 * k)),
              ('ELL', tuple(c + Vector((sx * .175 * k, .02 * k, 0))), (.08 * k, .045 * k, .15 * k))]
    A.add(mball(E, res=.012), mat)


def junk_rabbit():
    """ウサギのぬいぐるみ（参考画像の右上）：白い体、ピンクの耳の内側と鼻、黒い目、ピンクの蝶ネクタイ、丸いしっぽ"""
    A = Acc('junk_rabbit')
    head = mball([
        ('ELL', (0, .02, 1.06), (.44, .41, .35)),                            # 頭（上が少し細い。後ろへ少し深い）
        ('BALL', (-.2, -.1, .93), .24), ('BALL', (.2, -.1, .93), .24),      # ほお
        ('ELL', (0, -.27, .92), (.15, .12, .1)),                             # 鼻先（横から見て少し前へ出る）
    ])
    SH = _soft(A, head, 'toy_white')
    # 耳：長い楕円。外へ少し開いて傾き、少し後ろへ倒す。前の面にピンクの内側
    for sx in (-1, 1):
        # 参考画像の耳の向き：正面から見て外へ約 26° 開き（V の字）、ピンクの面はほぼ前を向く。横から見て少し後ろへ倒れる
        Me = (Matrix.Translation((sx * .3, .03, 1.47)) @ Matrix.Rotation(sx * .2, 4, 'Z') @ Matrix.Rotation(sx * .45, 4, 'Y')
              @ Matrix.Rotation(.1, 4, 'X'))
        ear = ell((0, 0, 0), .15, .085, .31, 40, 28); ear.data.transform(Me); A.add(ear, 'toy_white')
        inn = ell((0, 0, 0), .085, .03, .22, 32, 24); inn.data.transform(Me @ Matrix.Translation((0, -.062, .03))); A.add(inn, 'toy_pink')
    body = mball([
        ('ELL', (0, .03, .4), (.36, .33, .36)),                              # 胴
        ('ELL', (0, -.02, .6), (.28, .25, .16)),                             # 胸
        ('ELL', (0, -.08, .33), (.28, .22, .25)),                            # おなか
        ('CAP', (-.28, -.05, .62), (-.42, -.14, .36), .11), ('BALL', (-.43, -.15, .34), .12),   # 腕
        ('CAP', (.28, -.05, .62), (.42, -.14, .36), .11), ('BALL', (.43, -.15, .34), .12),
        ('CAP', (-.18, -.02, .17), (-.3, -.24, .18), .15), ('ELL', (-.31, -.27, .19), (.17, .15, .18)),   # 足
        ('CAP', (.18, -.02, .17), (.3, -.24, .18), .15), ('ELL', (.31, -.27, .19), (.17, .15, .18)),
        ('ELL', (0, .1, .76), (.24, .2, .2)),                               # 背中の上：頭の後ろから首のくぼみなしでつなぐ
        ('ELL', (0, .18, .34), (.33, .26, .3)),                              # 背中の下：おしりが後ろへ丸く張り出す
        ('ELL', (0, .45, .22), (.12, .1, .13)),                              # しっぽ（丸いふわふわ）
    ])
    SB = _soft(A, body, 'toy_white')
    for sx in (-1, 1):
        _on(SH, sx * .2, 1.0, (.058, .033, .064), 'toy_black', A, .3)      # 目
    _on(SH, 0, .915, (.042, .028, .032), 'toy_rose', A, .3)                # 鼻
    A.add(curve_on(SH, [(0, .89 - .03 * i / 6) for i in range(7)], .002, .007), 'toy_line')
    for sx in (-1, 1):
        A.add(curve_on(SH, [(sx * .045 * (1 - math.cos(math.pi * t)), .86 - .022 * math.sin(math.pi * t) + .01 * t)
                            for t in [i / 12 for i in range(13)]], .002, .007), 'toy_line')
    p, n = SB.front(0, .6, .0)
    _bow(A, p + Vector((0, -.03, 0)), .92, 'toy_rose')
    return _ground(hero(A.finish(), 0, 0))


def junk_car():
    """赤いおもちゃの車（参考画像の左下）：丸い箱の車体（底はまっすぐ、下のふちは細い灰色）、青い窓、白い前のライト、黒いタイヤ（バンパーはユーザーの指示で外した）"""
    A = Acc('junk_car')
    WX, WY, WZ, WR = .49, .44, .21, .21            # タイヤの位置（左右・前後・高さ）と半径
    E = [
        ('CUBE', (0, .05, .43), (.57, .64, .25), .2),                        # 車体
        ('CUBE', (0, -.45, .38), (.56, .27, .2), .19),                       # 前（ボンネットは前へ低くなる）
        ('CUBE', (0, .5, .42), (.56, .22, .24), .19),                        # 後ろ
        ('CUBE', (0, .08, .77), (.44, .37, .1), .1),                         # 屋根：下から上へすぼまる3段
        ('CUBE', (0, .09, .88), (.38, .3, .09), .09),
        ('CUBE', (0, .1, .98), (.31, .23, .07), .07),
    ]
    for sx in (-1, 1):                                                       # タイヤの上のふくらみ
        for sy in (-1, 1):
            E.append(('ELL', (sx * .42, sy * WY, .47), (.17, .27, .19)))
    # タイヤのところだけ、外側からえぐる（車体の下の線はまっすぐのまま）
    body = mb10(E + [('NCAP', (sx * .32, sy * WY, WZ), (sx * .9, sy * WY, WZ), WR + .05) for sx in (-1, 1) for sy in (-1, 1)], res=.016)
    # 車体の底はまっすぐ（タイヤの間で下がらないよう、ZB より下を平らにそろえる）
    ZB, BAND = .25, .09
    for v in body.data.vertices:
        if v.co.z < ZB:
            v.co.z = ZB
    body.data.update()
    SB = Surf(body)
    # 下側のふちだけ、ネズミ色で細く塗る（底から BAND の高さまでの面を灰色の別パーツに分ける）
    import bmesh
    bm = bmesh.new(); bm.from_mesh(body.data)          # 境目がギザギザにならないよう、先に水平にまっすぐ切っておく
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, ZB + BAND), plane_no=(0, 0, 1))
    bm.to_mesh(body.data); bm.free()
    low = body.copy(); low.data = body.data.copy(); link(low)
    for ob, keep_low in ((body, False), (low, True)):
        bm = bmesh.new(); bm.from_mesh(ob.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if (f.calc_center_median().z < ZB + BAND) != keep_low], context='FACES')
        bm.to_mesh(ob.data); bm.free()
    A.add(body, 'toy_red'); A.add(low, 'toy_grey')
    # 窓：前・後ろ・左右に2枚ずつ（表面に沿った青い板）
    A.add(proj_patch(SB, [(-.33, -2, .8), (.33, -2, .8), (-.24, -2, .98), (.24, -2, .98)], (0, 1, 0)), 'toy_glass')
    A.add(proj_patch(SB, [(.32, 2, .8), (-.32, 2, .8), (.24, 2, .98), (-.24, 2, .98)], (0, -1, 0)), 'toy_glass')
    for sx in (-1, 1):
        for y0, y1, t0, t1 in ((-.2, .05, -.07, .05), (.12, .36, .12, .27)):
            q = [(sx * 2, y0, .8), (sx * 2, y1, .8), (sx * 2, t0, 1.0), (sx * 2, t1, 1.0)]
            if sx > 0:
                q = [q[1], q[0], q[3], q[2]]
            A.add(proj_patch(SB, q, (-sx, 0, 0)), 'toy_glass')
        # ドアのすき間の線と取っ手
        A.add(tube([SB.ray((sx * 2, .08, z), (-sx, 0, 0), .002)[0] for z in [.3 + .42 * i / 10 for i in range(11)]], .006), 'toy_red_dark')
        p, n = SB.ray((sx * 2, .2, .62), (-sx, 0, 0), 0)
        h = lathe([(.0005, 0), (.035, 0), (.04, .01), (.035, .02), (.0005, .02)], 24)
        h.data.transform(frame(p, n) @ Matrix.Diagonal((1.6, .7, 1, 1))); A.add(h, 'toy_red_dark')
    # 前：白いライト・オレンジのランプ・ナンバーの枠
    for sx in (-1, 1):
        _dome(A, SB, sx * .39, .44, .1, .04, 'toy_lamp')
        _dome(A, SB, sx * .43, .29, .035, .02, 'toy_orange')
        _dome(A, SB, sx * .42, .45, .095, .05, 'toy_tail', d=Vector((0, -1, 0)), y0=3.0)   # 後ろ：赤いランプ
        _dome(A, SB, sx * .43, .29, .035, .02, 'toy_orange', d=Vector((0, -1, 0)), y0=3.0)
    for y0, d in ((-3.0, Vector((0, 1, 0))), (3.0, Vector((0, -1, 0)))):
        rr = [(-.16, .29), (.16, .29), (.16, .41), (-.16, .41), (-.16, .29)]
        pts = []
        for (x0, z0), (x1, z1) in zip(rr, rr[1:]):
            pts += [SB.front(x0 + (x1 - x0) * i / 8, z0 + (z1 - z0) * i / 8, .002, d, y0)[0] for i in range(8)]
        A.add(tube(pts, .007, cyclic=True), 'toy_red_dark')
    # タイヤ（角の丸い太い輪）と灰色のホイール
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = Vector((sx * WX, sy * WY, WZ))
            hw = .085
            prof = [(.06, -hw)] + [(WR - .05 + .05 * math.cos(t), -(hw - .05) - .05 * math.sin(t)) for t in [math.pi / 2 * (1 - i / 8) for i in range(9)]]
            prof += [(WR - .05 + .05 * math.cos(t), (hw - .05) + .05 * math.sin(t)) for t in [math.pi / 2 * i / 8 for i in range(9)]] + [(.06, hw)]
            t = lathe(prof, 64, closed=True)
            t.data.transform(Matrix.Translation(c) @ Matrix.Rotation(math.pi / 2, 4, 'Y')); A.add(t, 'toy_tire')
            hub = lathe([(.0005, hw + .012), (.09, hw + .01), (.115, hw - .005), (.115, hw - .03), (.0005, hw - .03)], 48)
            hub.data.transform(Matrix.Translation(c) @ Matrix.Rotation(sx * math.pi / 2, 4, 'Y')); A.add(hub, 'toy_grey')
    return _ground(hero(A.finish(), 0, 0))


def junk_duck():
    """黄色いアヒルのおもちゃ（参考画像の右下）：丸い頭と胴、上へ反ったしっぽ、横の羽のふくらみ、オレンジのくちばし、黒い目"""
    A = Acc('junk_duck')
    head = mball([('ELL', (0, -.13, .8), (.39, .35, .31))])                # 頭（胴とは分けて、首にくびれ）
    SH = _soft(A, head, 'toy_yellow')
    body = mball([
        ('ELL', (0, .02, .28), (.52, .5, .29)),                              # 胴
        ('ELL', (0, -.15, .27), (.42, .3, .25)),                             # 胸
        ('ELL', (0, -.08, .5), (.3, .27, .13)),                              # 首の付け根
        ('ELL', (0, .3, .42), (.3, .2, .18)), ('ELL', (0, .43, .54), (.15, .1, .13)),           # 上へ反ったしっぽ
    ])
    SB = _soft(A, body, 'toy_yellow')
    for sx in (-1, 1):                                                       # 羽：胴の横に、ふちが見える少し浮いた形
        A.add(mball([('ELL', (sx * .44, .06, .32), (.11, .3, .18)), ('ELL', (sx * .43, .28, .38), (.09, .14, .12))]), 'toy_yellow')
    # くちばし：上と下に分かれ、横に広く、先が少し上へ反る
    A.add(mball([('ELL', (0, -.45, .675), (.21, .17, .065)), ('ELL', (0, -.55, .695), (.15, .08, .05))], res=.012), 'toy_orange')
    A.add(mball([('ELL', (0, -.43, .605), (.17, .14, .05))], res=.012), 'toy_orange')
    SB = SH
    for sx in (-1, 1):
        _on(SB, sx * .185, .78, (.052, .03, .066), 'toy_black', A, .3)
    return _ground(hero(A.finish(), 0, 0))


WAVE10 = {'junk_bear': junk_bear, 'junk_rabbit': junk_rabbit, 'junk_car': junk_car, 'junk_duck': junk_duck}
