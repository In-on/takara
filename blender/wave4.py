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

def solidify(ob, t, offset=-1.0):
    m = ob.modifiers.new('s', 'SOLIDIFY'); m.thickness = t; m.offset = offset; m.use_even_offset = True
    return to_mesh(ob)

def hero(root, tilt, yaw):
    root.rotation_mode = 'ZYX'; root.rotation_euler = (tilt, 0, yaw)
    return root

# ====================== 海賊帽子 ======================
def pirate_hat():
    """三角帽（トリコーン）：黒に近い焦げ茶の革、金の縁、正面にドクロと交差した骨、後ろに赤い羽根"""
    A = Acc('pirate_hat'); CR = .56; FRONT = -math.pi / 2
    er = lambda th: Vector((math.cos(th), math.sin(th), 0))
    # --- 山（クラウン）：丸く盛り上がり、上に浅いくぼみとしわ ---
    def cmod(th, j, r, z):
        k = 1 + .025 * math.sin(3 * th + z * 5) + .012 * math.sin(11 * th + 1.3) * min(1, z / .2)
        return r * k, z - .05 * max(0.0, math.cos(th - FRONT)) ** 2 * max(0.0, (z - .7) / .25) + .02 * math.sin(2 * th) * max(0.0, z - .55)
    crown = [(CR + .005, -.06), (CR + .01, .12), (CR * .995, .32), (CR * .965, .5), (CR * .9, .66), (CR * .76, .8), (CR * .54, .89), (CR * .27, .94), (.0005, .95)]
    A.add(solidify(lathe_uv(crown, 128, cmod), .02), 'hat_leather')
    # 帽子の中の赤い裏地
    A.add(lathe([(.0005, -.045), (CR * .985, -.045), (CR * .99, .03)], 96), 'velvet')
    # --- つば：3方向で上へ反り返り、角が3つ尖る ---
    C0 = FRONT + math.pi / 3  # 角は正面の左右と後ろ
    def corner(th):
        return max(0.0, math.cos(3 * (th - C0))) ** 9
    NT, NS = 240, 18
    def brim(th, s):
        """断面：短い平らな張り出し → 小さく曲がる → まっすぐ立ち上がる板（角では低く寝て長く突き出す）"""
        c = corner(th); l1 = .09; rb = .11; al = 1.42 - .72 * c; Lp = .52 + .3 * c
        l2 = rb * al; T = l1 + l2 + Lp; u = s * T
        if u < l1:
            ph = 0.0; d = u; h = 0.0
        elif u < l1 + l2:
            ph = (u - l1) / rb; d = l1 + rb * math.sin(ph); h = rb * (1 - math.cos(ph))
        else:
            ph = al; t = u - l1 - l2; d = l1 + rb * math.sin(al) + t * math.cos(al); h = rb * (1 - math.cos(al)) + t * math.sin(al)
        wav = .014 * math.sin(7 * th + 1) * s + .008 * math.sin(17 * th) * s * s
        return er(th) * (CR + d) + Z * (h + wav), ph
    P = [[brim(TAU * i / NT, j / (NS - 1))[0] for j in range(NS)] for i in range(NT)]
    A.add(solidify(grid_uv(P, cu=True, uscale=6, vscale=1), .026, 0), 'hat_leather')
    # --- 金の縁：外側の帯＋縁の玉縁＋鋲 ---
    def nrm(th, s):
        _, ph = brim(th, s); return (er(th) * math.sin(ph) - Z * math.cos(ph)).normalized()
    band = [[brim(TAU * i / NT, s)[0] + nrm(TAU * i / NT, s) * .016 for s in (.86, .9, .95, 1.0)] for i in range(NT)]
    A.add(solidify(grid_uv(band, cu=True), .008, 0), 'gold_satin')
    band_in = [[brim(TAU * i / NT, s)[0] - nrm(TAU * i / NT, s) * .016 for s in (1.0, .95, .91)] for i in range(NT)]
    A.add(solidify(grid_uv(band_in, cu=True), .008, 0), 'gold_satin')
    A.add(tube([brim(TAU * i / NT, 1.0)[0] for i in range(NT)], .021, cyclic=True, bres=2), 'gold')
    studs = [brim(TAU * (i + .5) / 72, .93)[0] + nrm(TAU * (i + .5) / 72, .93) * .03 for i in range(72)]
    A.add(beads(studs, .013, 8, 6), 'gold')
    # 縁の下の縫い目（短い糸目を一周）と、山の付け根の縫い目
    st = []
    for i in range(170):
        t0 = TAU * i / 170; t1 = t0 + TAU / 170 * .55
        st.append([brim(t, .8)[0] + nrm(t, .8) * .015 for t in (t0, t1)])
    A.add(merge([tube(seg, .0055, bres=1) for seg in st]), 'rope')
    seam = [er(TAU * i / 150) * (CR * 1.004) + Z * .12 for i in range(150)]
    A.add(merge([tube([seam[i], seam[i] + (seam[(i + 1) % 150] - seam[i]) * .55], .005, bres=1) for i in range(150)]), 'rope')
    # --- 正面のドクロ（立体的にふくらませ、目・鼻は穴） ---
    s0 = .66; p0, _ = brim(FRONT, s0); n0 = nrm(FRONT, s0)
    Ms = frame(p0 + n0 * .012, n0, Z)
    skull = catmull([(0, .14), (.075, .125), (.112, .07), (.112, .01), (.086, -.035), (.07, -.06), (.062, -.1), (.042, -.128), (0, -.134),
                     (-.042, -.128), (-.062, -.1), (-.07, -.06), (-.086, -.035), (-.112, .01), (-.112, .07), (-.075, .125)], 5, closed=True)
    eye = lambda cx: [(cx + .034 * math.cos(TAU * k / 18), .002 + .03 * math.sin(TAU * k / 18) - .006 * max(0, math.sin(TAU * k / 18))) for k in range(18)]
    nose = [(0, -.03), (.019, -.066), (-.019, -.066)]
    sk = plate_h([[(x, y) for x, y in skull], eye(.045), eye(-.045), nose], .018, .016, Ms @ Matrix.Scale(1.2, 4))
    A.add(sk, 'bone')
    A.add(plate([(x * .8, y * .8) for x, y in skull], .004, .002, Ms @ Matrix.Scale(1.2, 4) @ Matrix.Translation((0, 0, -.006))), 'iron')
    for x in (-.03, -.01, .01, .03):  # 歯のすき間
        A.add(plate(rrect(.004, .018, .003, 2), .006, .002, Ms @ Matrix.Scale(1.2, 4) @ Matrix.Translation((x, -.108, .03))), 'iron')
    # 交差した骨（骨頭は2つの玉）
    for sg in (1, -1):
        a = math.radians(38) * sg; dv = Vector((math.cos(a), math.sin(a), 0)); side = Vector((-dv.y, dv.x, 0))
        e1 = dv * .25 + Vector((0, -.03, 0)); e2 = -dv * .25 + Vector((0, -.03, 0))
        A.add(tube([Ms @ (Matrix.Scale(1.2, 4) @ (e1.lerp(e2, t) + Vector((0, 0, .006)))) for t in (0, .5, 1)], .016, bres=3), 'bone')
        for e in (e1, e2):
            out = e + (e - Vector((0, -.03, 0))).normalized() * .012
            A.add(beads([Ms @ (Matrix.Scale(1.2, 4) @ (out + side * ss * .02 + Vector((0, 0, .008)))) for ss in (1, -1)], .026, 12, 9), 'bone')
    # --- 赤い羽根（大きな羽根2枚。ぎざぎざの羽枝と軸、先は垂れる） ---
    def feather(ctrl, W, n=46, seed=0):
        sp = catmull(ctrl, 8); sp = resample(sp, sum((b - a).length for a, b in zip(sp, sp[1:])) / n)
        rows = []
        for i, p in enumerate(sp):
            t = i / (len(sp) - 1); tg = (sp[min(i + 1, len(sp) - 1)] - sp[max(i - 1, 0)]).normalized()
            side = tg.cross(Z); side = side.normalized() if side.length > 1e-4 else Vector((1, 0, 0)); up = side.cross(tg).normalized()
            w = W * math.sin(math.pi * min(1.0, .1 + t * .95)) ** .55
            row = []
            for u in (-1, -.66, -.33, 0, .33, .66, 1):
                jag = 1 - .22 * abs(math.sin(t * 23 + seed + (u > 0) * 1.7)) ** 3 - (.35 if (abs(math.sin(t * 7.3 + seed * 2 + u)) > .985) else 0)
                ww = w * (jag if abs(u) > .9 else 1)
                row.append(p + side * u * ww - up * (u * u) * ww * .45 + up * .012 * math.sin(t * 40 + u * 3))
            rows.append(row)
        A.add(grid_uv(rows), 'feather')
        A.add(tube(sp[:-2], .009, radii=[1 - .7 * k / len(sp) for k in range(len(sp) - 2)], bres=2), 'feather')
    th = math.radians(28); b = er(th) * (CR * .86) + Z * .4
    feather([b, b + Vector((.02, .1, .25)), b + Vector((.12, .28, .48)), b + Vector((.32, .5, .6)), b + Vector((.58, .66, .56)), b + Vector((.82, .74, .38))], .21)
    th = math.radians(20); b = er(th) * (CR * .9) + Z * .44
    feather([b, b + Vector((.08, .06, .2)), b + Vector((.3, .16, .38)), b + Vector((.58, .3, .42)), b + Vector((.84, .4, .3)), b + Vector((1.0, .46, .12))], .19, seed=5)
    th = math.radians(42); b = er(th) * (CR * .8) + Z * .38
    feather([b, b + Vector((-.04, .14, .22)), b + Vector((-.02, .36, .4)), b + Vector((.1, .58, .48)), b + Vector((.26, .78, .4)), b + Vector((.36, .9, .22))], .16, seed=3)
    # 羽根の根元を留める金の飾り
    A.add(beads([er(math.radians(33)) * (CR * .97) + Z * .42], .045, 14, 10), 'gold')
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
    ef = [(rnd.uniform(5, 40), rnd.uniform(0, 6), rnd.uniform(.004, .02)) for _ in range(10)]
    def edge(l, side):
        return HD - sum(a * (1 + math.sin(f * l + p + side * 1.7)) for f, p, a in ef) * .5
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
    cut = []
    Mz = Matrix.Translation((0, 0, Z0))
    # 柄（2本が交差）
    AG = math.radians(30)
    for a in (AG, -AG):
        cut.append(plate(rot(rect(-.34, .34, -.024, .024), a, 0, 0), .03, 0, Mz))
    # ツルハシの頭（三日月形）：柄の右上端
    a = AG; hx, hy = .31 * math.cos(a), .31 * math.sin(a)
    pick = []
    for i in range(25):
        t = -1 + 2 * i / 24; pick.append((t * .17, .034 - .07 * t * t))
    for i in range(24, -1, -1):
        t = -1 + 2 * i / 24; pick.append((t * .17 * .93, -.03 - .05 * t * t))
    cut.append(plate(rot(pick, a + math.pi / 2, hx, hy), .03, 0, Mz))
    # 金槌の頭：もう一本の柄の左上端
    a = math.pi - AG; hx, hy = .31 * math.cos(a), .31 * math.sin(a)
    cut.append(plate(rot(rect(-.13, .13, -.055, .055), a + math.pi / 2, hx, hy), .03, 0, Mz))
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
    A = Acc('conch'); k = .12; TM = 25.0; nt, nf = 260, 60
    FS = .62                                         # 肩（とげが並ぶ位置）の断面角
    SP = [TM - j * TAU / 9 for j in range(40)]        # とげの位置（θ）
    def frame_at(th, inner=False):
        g = math.exp(k * (th - TM)); er_ = Vector((math.cos(th), math.sin(th), 0))
        c = er_ * (.55 * g) + Vector((0, 0, 1.0 - 1.1 * g))
        rs = .5 * g; fl = 0.0
        s_ = (th - (TM - 1.3)) / 1.3
        if s_ > 0: fl = s_ * s_
        return g, er_, c, rs, fl
    def pt(th, f, inner=False):
        g, er_, c, rs, fl = frame_at(th)
        sf, cf = math.sin(f), math.cos(f)
        el = 1.0 + (1.3 if sf < 0 else .15) * abs(sf) ** 1.5      # 下は水管溝へ長く、上も少し
        rr = rs * (1 + .55 * fl * max(0.0, cf + .2))                # 外唇の張り出し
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
        ch.data.transform(Matrix.Translation((0, 0, 0)))
    return hero(root, .12, 0)

# ====================== 翠の秘薬 ======================
def potion():
    """丸いフラスコ：ガラスは外面と内面を持つ厚みのある殻。中に光る緑の液体と舞う光の粒。
    首にコルク栓、巻きつけた縄、右手前に縄で吊った古い札"""
    import random
    rnd = random.Random(12); A = Acc('potion')
    outer = [(.0005, 0), (.3, 0), (.42, .03), (.54, .13), (.61, .3), (.635, .5), (.61, .72), (.52, .91), (.36, 1.05), (.21, 1.13),
             (.17, 1.21), (.162, 1.5), (.17, 1.57), (.212, 1.59), (.222, 1.635), (.205, 1.67), (.16, 1.675)]
    inner = [(.132, 1.655), (.13, 1.5), (.135, 1.21), (.175, 1.115), (.33, 1.02), (.49, .89), (.575, .71), (.6, .5), (.577, .31),
             (.51, .165), (.4, .075), (.28, .048), (.0005, .048)]
    prof = [tuple(p) for p in catmull([Vector(p) for p in outer], 3)] + [tuple(p) for p in catmull([Vector(p) for p in inner], 3)]
    A.add(lathe([(r, z) for r, z, *_ in prof], 128), 'bottle_glass')
    # 液体（内面より少し内側、液面は平ら）
    liq = [(.0005, .058), (.27, .058), (.39, .08), (.5, .17), (.565, .31), (.588, .5), (.565, .69), (.53, .79), (.0005, .79)]
    A.add(lathe([(r, z) for r, z, *_ in [tuple(p) for p in catmull([Vector(p) for p in liq[:-1]], 3)] + [liq[-1]]], 96), 'potion')
    # 光の粒
    sp = []
    while len(sp) < 120:
        p = Vector((rnd.uniform(-.5, .5), rnd.uniform(-.5, .5), rnd.uniform(.12, .76)))
        if (p - Vector((0, 0, .48))).length < .47:
            bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rnd.uniform(.004, .011) * (1.8 if rnd.random() < .12 else 1))
            bmesh.ops.translate(bm, verts=bm.verts, vec=p)
            me = bpy.data.meshes.new('s'); bm.to_mesh(me); bm.free(); sp.append(link(bpy.data.objects.new('s', me)))
    A.add(merge(sp), 'potion_spark')
    # コルク
    A.add(lathe_uv([(.0005, 1.42), (.122, 1.42), (.128, 1.6), (.14, 1.69), (.15, 1.71), (.156, 1.84), (.15, 1.875), (.13, 1.89), (.0005, 1.892)], 64), 'cork')
    # 首に巻いた縄（2本撚り×3周）
    ROPE_R = .184
    for strand in range(2):
        P = []
        for i in range(300):
            t = i / 299; a = t * TAU * 3; z = 1.27 + .15 * t
            tw = a * 4 + strand * math.pi
            P.append(Vector((math.cos(a) * (ROPE_R + .011 * math.cos(tw)), math.sin(a) * (ROPE_R + .011 * math.cos(tw)), z + .011 * math.sin(tw))))
        A.add(tube(P, .014, bres=2), 'rope')
    # 札を吊る紐と札（右手前、胴に沿わせる）
    az = math.radians(-50)                       # -Y（正面）から右へ 40°
    dr = Vector((math.cos(az), math.sin(az), 0))
    top = dr * (ROPE_R + .02) + Vector((0, 0, 1.3))
    hang = dr * .68 + Vector((0, -.06, .9))
    mid = dr * .5 + Vector((0, 0, 1.1))
    A.add(tube(catmull([top, mid + dr * .05, hang], 8), .009, bres=1), 'rope')
    # 札：胴に接する面に置く（少し傾ける）
    fw = (dr + Vector((0, -1.6, 0))).normalized()          # 札の面は正面寄りに向ける
    up = Vector((0, 0, 1)); side = up.cross(fw).normalized()
    tilt = Matrix.Rotation(.18, 3, dr)
    sx, sz = tilt @ side, tilt @ up
    Wt, Ht = .17, .24; c0 = hang - sz * (Ht * .55) + dr * .015
    nu, nv = 8, 10; P = []
    for i in range(nu + 1):
        row = []
        for j in range(nv + 1):
            u = -1 + 2 * i / nu; v = -1 + 2 * j / nv
            bend = .03 * (1 - u * u) - .02 * v
            # 角を切った札の輪郭
            uu = u * (1 - .18 * max(0.0, v - .6) / .4) if v > .6 else u
            row.append(c0 + sx * (uu * Wt) + sz * (v * Ht) + fw * bend)
        P.append(row)
    tg = grid_uv(P, flip=True)
    A.add(solidify(tg, .008, 0), 'tag')
    # 札の穴の金属の輪
    ring = [c0 + sz * (Ht * .78) + (sx * math.cos(t) + sz * math.sin(t)) * .028 + dr * .008 for t in [TAU * i / 24 for i in range(24)]]
    A.add(tube(ring, .007, cyclic=True, bres=1), 'gold')
    return hero(A.finish(), .05, 0)

WAVE4 = {'pirate_hat': pirate_hat, 'vase': vase, 'treasure_map': treasure_map, 'silver_ingot': silver_ingot, 'conch': conch, 'potion': potion}
