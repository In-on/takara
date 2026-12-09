# 第5弾：冬の宝物（氷の雪の結晶・聖夜の贈り物・金の鐘・雪のケープ）
# treasures.py から wave4.py の後に exec される（ell, boolop, strip などは wave4/ここで定義）。各宝物は正面が -Y。
import random

for k, v in {'ice': ((.55, .7, 1), 0, .05), 'ice_core': ((.85, .93, 1), 0, .1), 'gift_paper': ((.1, .45, .2), 0, .4),
             'ribbon': ((.8, .05, .08), 0, .3), 'holly': ((.05, .35, .1), 0, .3), 'berry': ((.8, .03, .05), 0, .15),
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

def holly_cluster(A, c, up, fw, n_leaf=3, n_berry=3, sc=1.0):
    """ヒイラギの葉（中央の筋で少し折れ曲がる）と赤い実"""
    up = Vector(up).normalized(); fw = Vector(fw).normalized(); sd = up.cross(fw).normalized()
    angs = [math.radians(a) for a in ((-50, 50, 180) if n_leaf == 3 else (-35, 35))]
    for k, a in enumerate(angs):
        d = (sd * math.cos(a) + up * math.sin(a) * .55 + fw * .15).normalized()
        nrm = (fw - d * fw.dot(d)).normalized()
        Mx = frame(c, nrm, d)
        # frame の y 軸が d になるので、葉の長さ方向（x）を y へ回す
        leaf = [(y, x) for x, y in holly_leaf(.3 * sc, .1 * sc)]
        ob = plate(leaf, .006 * sc, .003 * sc, Mx)
        for v in ob.data.vertices:          # 中央の筋で折り、先を反らす
            loc = Mx.inverted() @ v.co
            loc.z += abs(loc.x) * .5 - (loc.y / (.3 * sc)) ** 2 * .04 * sc
            v.co = Mx @ loc
        A.add(ob, 'holly')
    pts = [c + fw * .05 * sc + (sd * math.cos(TAU * k / n_berry + .4) + up * math.sin(TAU * k / n_berry + .4)) * .045 * sc for k in range(n_berry)]
    A.add(beads(pts, .045 * sc, 18, 12), 'berry')

def bow(A, c, up, fw, span=.6, w=.09, tail=None, sc=1.0, yaw=0.0):
    """リボンの蝶結び。輪は正面を向いた平たい帯（上の辺から先端で折り返して下の辺へ）で、中ほどは奥へふくらむ。
    結び目と、垂れる2本の端（ゆるくねじれ、端はV字に切る）"""
    up = Vector(up).normalized(); fw = Vector(fw).normalized(); sd = up.cross(fw).normalized()
    R = Matrix.Rotation(yaw, 3, up); sd, fw = R @ sd, R @ fw
    P = lambda x, z, y=0.0: c + sd * x * sc + up * z * sc - fw * y * sc
    for sg in (1, -1):
        ctrl = [(.05, .03), (.2, .16), (.42, .26), (span, .24), (span + .08, .1), (span + .02, -.06), (span - .12, -.14), (.36, -.13), (.16, -.06), (.05, -.02)]
        path = []
        cp = catmull([Vector((sg * x, 0, z)) for x, z in ctrl], 10)
        for k, q in enumerate(cp):
            t = k / (len(cp) - 1)
            path.append(P(q.x, q.z, .16 * math.sin(math.pi * t) ** 1.3))   # 輪の真ん中は奥へ
        n = len(path)
        def wd(t, p, path=path, n=n):
            i = min(n - 2, int(t * (n - 1))); tg = (path[i + 1] - path[i]).normalized()
            inpl = tg.cross(fw).normalized()
            return (inpl * .85 + fw * .35 * math.sin(math.pi * t)).normalized()
        A.add(solidify(strip(path, wd, lambda t: w * sc * (.6 + .4 * math.sin(math.pi * t)), uscale=1.5), .014 * sc, 0), 'ribbon')
    kn = ell(c - fw * .02 * sc, .1 * sc, .08 * sc, .1 * sc, 24, 16)
    A.add(kn, 'ribbon')
    if tail:
        for sg in (1, -1):
            path = catmull([P(sg * .04, -.04)] + [P(sg * x, z, y) for x, z, y in tail], 10)
            n = len(path)
            def wd(t, p, path=path, n=n, sg=sg):
                i = min(n - 2, int(t * (n - 1))); tg = (path[i + 1] - path[i]).normalized()
                inpl = tg.cross(fw).normalized()
                tw = .5 * math.sin(t * math.pi * 1.5)
                return (inpl * math.cos(tw) + fw * math.sin(tw)).normalized()
            ob = strip(path, wd, w * sc * .62, uscale=1.5)
            # 端をV字に：最後の2頂点（両縁）を先へ伸ばし、中央は残す形に見せる
            vs = ob.data.vertices; tg = (path[-1] - path[-2]).normalized()
            for v in list(vs)[-2:]: v.co += tg * w * sc * .9
            A.add(solidify(ob, .014 * sc, 0), 'ribbon')

# ====================== 氷晶の雪の結晶 ======================
def snowflake():
    """六方の雪の結晶。腕は面の立った氷の柱、途中に枝、先は幅の広い矢じり形の結晶。中心は六角の板と光る芯"""
    A = Acc('snowflake'); parts = []
    P = lambda r, a: Vector((r * math.cos(a), 0, r * math.sin(a)))
    for k in range(6):
        a = math.pi / 2 + k * math.pi / 3
        parts.append(facet_bar(P(.12, a), P(.82, a), .08, .085))
        for sg in (1, -1):
            b0 = P(.25, a); parts.append(facet_bar(b0, b0 + P(1, a + sg * math.pi / 3) * .16, .045, .04))
            b0 = P(.43, a); parts.append(facet_bar(b0, b0 + P(1, a + sg * math.radians(55)) * .3, .075, .05, .3, .7))
            b0 = P(.62, a); parts.append(facet_bar(b0, b0 + P(1, a + sg * math.radians(50)) * .22, .06, .045, .3, .7))
            b0 = P(.86, a); parts.append(facet_bar(b0, b0 + P(1, a + sg * math.radians(36)) * .16, .05, .04))
        parts.append(facet_bar(P(.68, a), P(1.08, a), .15, .1, .45, .72))
    hexp = [P(.21, math.pi / 2 + k * math.pi / 3) for k in range(6)]
    V = [Vector((0, -.12, 0)), Vector((0, .12, 0))] + hexp
    F = []
    for i in range(6):
        j = (i + 1) % 6; F += [(0, 2 + i, 2 + j), (1, 2 + j, 2 + i)]
    parts.append(clean(mk(V, F, False), True))
    A.add(box_uv(merge(parts), 2.2), 'ice')       # ひびのテクスチャ用の UV（形は変えない）
    A.add(beads([Vector((0, -.1, 0))], .09, 18, 12), 'ice_core')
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
    c = Vector((0, 0, .95))
    bow(A, c, Z, Vector((0, -1, 0)), span=.5, w=.15, sc=1.0, yaw=.25,
        tail=[(.14, -.04, -.12), (.26, -.06, -.3), (.36, -.06, -.46), (.42, -.1, -.56), (.44, -.24, -.6)])
    holly_cluster(A, c + Vector((0, -.06, .07)), Z, Vector((0, -1, .3)), 3, 3, .9)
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
    A.add(tube([Vector((0, 0, 1.08)), Vector((0, 0, .08))], .028, bres=2), 'gold')
    A.add(ell((0, 0, -.06), .11, .11, .13, 32, 20), 'gold')
    A.add(beads([Vector((0, 0, -.2))], .03, 12, 8), 'gold')
    # リボンの蝶結び（大きく左右へ）と、鐘の両脇へ垂れる端
    c = Vector((0, -.05, 1.36))
    bow(A, c, Z, Vector((0, -1, 0)), span=.62, w=.17, sc=1.05, yaw=0,
        tail=[(.12, -.06, -.06), (.3, -.22, -.12), (.5, -.42, -.16), (.68, -.6, -.1), (.8, -.78, -.04), (.86, -.92, -.06)])
    holly_cluster(A, c + Vector((0, -.08, .07)), Z, Vector((0, -1, .2)), 2, 2, .9)
    return hero(A.finish(), .1, 0)

# ====================== 雪の女王のケープ ======================
def fuzz(ob, amt, seed=0):
    """毛皮：頂点を法線方向へ不規則に押し出して、ふわふわの輪郭にする"""
    rnd = random.Random(seed); me = ob.data
    for v in me.vertices:
        n = v.normal.copy(); c = v.co
        k = .55 * rnd.random() + .45 * (.5 + .5 * math.sin(c.x * 47 + c.y * 41 + c.z * 53) * math.sin(c.x * 23 - c.z * 31))
        v.co = c + n * amt * k
    return ob

def snow_cape():
    """青いビロードのケープ（白い雪の結晶模様）。肩は丸く、裾へ大きく広がり、ひだが寄る。前は裾ほど開く。
    襟・前端・裾は白い毛皮。後ろにフード。襟元に蒼玉の金のブローチ、金の紐の先に毛皮の玉2つ"""
    A = Acc('snow_cape'); FRONT = -math.pi / 2; ZT = 1.3
    prof = catmull([Vector((.98, 0, 0)), Vector((.86, 0, .4)), Vector((.7, 0, .78)), Vector((.58, 0, 1.04)), Vector((.46, 0, 1.18)), Vector((.3, 0, 1.27)), Vector((.26, 0, ZT))], 8)
    def rad(z):
        for a, b in zip(prof, prof[1:]):
            if a.z <= z <= b.z:
                t = (z - a.z) / max(1e-6, b.z - a.z); return a.x + (b.x - a.x) * t
        return prof[-1].x
    def opening(z): return .05 + .42 * (1 - z / ZT) ** 2.4
    NA, NZ = 160, 46
    def S(i, j, inset=0.0):
        z = ZT * j / (NZ - 1); o = opening(z); phi = o + (TAU - 2 * o) * i / (NA - 1); th = FRONT + phi
        fold = .075 * math.sin(11 * phi + .6) * (1 - z / ZT) ** 1.3 + .02 * math.sin(23 * phi) * (1 - z / ZT)
        r = rad(z) * (1 + fold) - inset
        zz = z - .05 * (1 - z / ZT) * (.5 - .5 * math.cos(phi))      # 後ろの裾は少し長い
        return Vector((r * math.cos(th), r * math.sin(th), zz))
    A.add(grid_uv([[S(i, j) for j in range(NZ)] for i in range(NA)], uscale=4.2, vscale=1.25), 'cape_cloth')
    A.add(grid_uv([[S(i, j, .022) for j in range(NZ)] for i in range(NA)], flip=True), 'cape_lining')
    # 毛皮：裾・前端・襟
    hem = [S(i, 0, .01) + Vector((0, 0, .02)) for i in range(0, NA, 1)]
    fr = [S(0, j, .01) for j in range(NZ)]; fl = [S(NA - 1, j, .01) for j in range(NZ)]
    A.add(fuzz(tube(hem, .09, bres=6), .06, 1), 'fur')
    A.add(fuzz(tube(fr, .075, bres=6), .05, 2), 'fur')
    A.add(fuzz(tube(fl, .075, bres=6), .05, 3), 'fur')
    col = [Vector((.3 * math.cos(TAU * i / 120), .3 * math.sin(TAU * i / 120), ZT + .02 - .05 * max(0, -math.sin(TAU * i / 120)))) for i in range(120)]
    A.add(fuzz(tube(col, .12, cyclic=True, bres=7), .06, 4), 'fur')
    # フード（背中に垂れた袋状の布）
    hd = ell((0, .48, 1.02), .34, .12, .24, 48, 28)
    bm = bmesh.new(); bm.from_mesh(hd.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < .42], context='VERTS')
    bm.to_mesh(hd.data); bm.free()
    A.add(hd, 'cape_cloth')
        # ブローチ（八角の金の台に蒼玉）と金の紐・毛皮の玉
    bp = Vector((0, -.56, 1.1)); n = Vector((0, -1, .3)).normalized()
    Mb = frame(bp, n)
    star = [(.13 * (1 if k % 2 == 0 else .74) * math.cos(TAU * k / 16), .13 * (1 if k % 2 == 0 else .74) * math.sin(TAU * k / 16)) for k in range(16)]
    A.add(plate(star, .025, .01, Mb), 'gold')
    A.add(tube([Mb @ Vector((.1 * math.cos(TAU * k / 32), .1 * math.sin(TAU * k / 32), .028)) for k in range(32)], .011, cyclic=True, bres=1), 'gold')
    jewel(A, bp + n * .028, n, .08, .08, 'sapphire', prongs=4)
    for sg in (1, -1):
        ze = .78; ye = -(rad(ze) + .1)
        cord = catmull([bp + Vector((sg * .02, -.01, -.06)), Vector((sg * .05, (bp.y + ye) / 2 - .03, (bp.z + ze) / 2)), Vector((sg * .08, ye, ze))], 8)
        A.add(tube(cord, .011, bres=2), 'gold')
        A.add(beads([cord[-1] + Vector((0, 0, .02))], .022, 12, 8), 'gold')
        A.add(fuzz(beads([cord[-1] + Vector((0, -.01, -.08))], .095, 28, 20), .035, 6 + sg), 'fur')
    return hero(A.finish(), .12, 0)

WAVE5 = {'snowflake': snowflake, 'gift_box': gift_box, 'bell': bell, 'snow_cape': snow_cape}
