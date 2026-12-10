# 参考画像の正面（輪郭・部位）と側面（厚み）から、剣の部位ごとの立体メッシュを作って npz に書く
import sys, json, numpy as np
from PIL import Image
from scipy import ndimage as nd
sys.path.insert(0, __file__.rsplit('\\', 1)[0].rsplit('/', 1)[0])
from seg import hsv, SRC, UP

def load(box, vmin=.28):
    im = Image.open(SRC).convert('RGB').crop(box)
    im = im.resize((im.width * UP, im.height * UP), Image.LANCZOS)
    a = np.asarray(im); h, s, v = hsv(a)
    sil = nd.binary_opening(v > vmin, iterations=2)
    lab, n = nd.label(sil); sz = nd.sum(sil, lab, range(1, n + 1))
    sil = np.isin(lab, 1 + np.nonzero(sz > .08 * sz.max())[0])
    sil = nd.binary_fill_holes(nd.binary_closing(sil, iterations=12))
    return a, h, s, v, sil

def symm(x, cx):
    W = min(cx, x.shape[1] - cx - 1); l = x[:, cx - W:cx + 1]
    o = np.zeros((x.shape[0], 2 * W + 1) + x.shape[2:], x.dtype); o[:, :W + 1] = l; o[:, W:] = l[:, ::-1]
    return o

def classes(a, h, s, v, sil, grip_rows, blade_end):
    """1 刃 2 金 3 宝石 4 刃の青い面 5 握り"""
    known = sil & (v > .33)
    gold = known & (h > 12) & (h < 68) & (s > .16)
    blue = known & (h > 190) & (h < 262) & (s > .5)
    bluish = known & (h > 195) & (h < 255) & (s > .2)
    L = np.zeros(sil.shape, np.uint8)
    L[known] = 1; L[bluish] = 4; L[gold] = 2
    idx = nd.distance_transform_edt(L == 0, return_distances=False, return_indices=True)
    L = L[idx[0], idx[1]]; L[~sil] = 0
    gold = L == 2
    # 小さな金の粒（光のきらめき）で外に接するものは消す
    outside = nd.binary_dilation(~sil, iterations=3)
    lab, n = nd.label(gold)
    for i in range(1, n + 1):
        m = lab == i
        if m.sum() < 260 * UP * UP and (m & outside).any(): L[m] = 0
    sil &= L > 0
    # 宝石：青いかたまりのうち、周りに金が多いもの・刃より下のもの。凸包で白い反射ごと埋める
    from PIL import ImageDraw
    from scipy.spatial import ConvexHull
    goldc = (h > 18) & (h < 58) & (s > .35) & (v > .3)
    lab, n = nd.label(blue)
    for i in range(1, n + 1):
        m = lab == i; area = m.sum()
        if area < 25 * UP * UP: continue
        ring = nd.binary_dilation(m, iterations=5 * UP) & ~m & sil
        gf = goldc[ring].mean(); cy = np.nonzero(m)[0].mean()
        isgem = gf > .3 or cy > blade_end
        print('blue', area // UP // UP, 'gold%.2f' % gf, int(cy / UP), isgem)
        if not isgem: continue
        pts = np.argwhere(m)[:, ::-1]; hull = pts[ConvexHull(pts).vertices]
        im = Image.new('L', (L.shape[1], L.shape[0]), 0); ImageDraw.Draw(im).polygon([tuple(p) for p in hull], fill=1)
        hm = np.asarray(im).astype(bool) & sil
        L[hm] = 3
    # 刃より下：残りの明るい部分・青い部分は金
    sub = L[blade_end:]
    sub[(sub == 1) | (sub == 4)] = 2
    # 握りの段（金の帯は残し、それ以外は握り）
    r0, r1 = grip_rows
    band = L[r0:r1]; g = (band == 2).sum(1) / np.maximum(1, (band > 0).sum(1))
    for k, y in enumerate(range(r0, r1)):
        if g[k] < .8: L[y][L[y] > 0] = 5
    oh = np.stack([nd.gaussian_filter((L == c).astype(np.float32), 3.5) for c in range(6)])
    L2 = oh.argmax(0).astype(np.uint8); L2[(L2 == 0) & sil] = L[(L2 == 0) & sil]
    return L2

def sample(F, pts):
    return nd.map_coordinates(F, [pts[:, 0], pts[:, 1]], order=1, mode='nearest')

def mesh_region(M, H, E, st, matid):
    """M：部位のマスク、H：上面の高さ、E：縁の高さ。格子で面を張り、縁は等値線へ寄せる"""
    sdf = nd.distance_transform_edt(M) - nd.distance_transform_edt(~M)
    sdf = nd.gaussian_filter(sdf.astype(np.float32), 1.5)
    gy, gx = np.gradient(sdf)
    R, C = M.shape; ni, nj = R // st, C // st
    cc = np.stack(np.meshgrid(np.arange(ni) * st + st / 2, np.arange(nj) * st + st / 2, indexing='ij'), -1).reshape(-1, 2)
    inc = (sample(sdf, cc) > 0).reshape(ni, nj)
    if not inc.any(): return None
    used = np.zeros((ni + 1, nj + 1), bool)
    used[:-1, :-1] |= inc; used[1:, :-1] |= inc; used[:-1, 1:] |= inc; used[1:, 1:] |= inc
    vid = -np.ones((ni + 1, nj + 1), int); ids = np.argwhere(used); vid[used] = np.arange(len(ids))
    P = ids.astype(np.float64) * st
    # 縁の辺（向きつき：内側が左）
    edges = []
    I, J = np.nonzero(inc)
    pad = np.pad(inc, 1)
    for i, j in zip(I, J):
        a_, b_, c_, d_ = vid[i, j], vid[i, j + 1], vid[i + 1, j + 1], vid[i + 1, j]   # 時計回り（行＝下向き）
        if not pad[i, j + 1]: edges.append((b_, a_))      # 上
        if not pad[i + 1, j + 2]: edges.append((c_, b_))  # 右
        if not pad[i + 2, j + 1]: edges.append((d_, c_))  # 下
        if not pad[i + 1, j]: edges.append((a_, d_))      # 左
    bset = np.unique(np.array(edges).ravel()) if edges else np.array([], int)
    for _ in range(4):
        q = P[bset]; d = sample(sdf, q); g = np.stack([sample(gy, q), sample(gx, q)], 1)
        n2 = (g ** 2).sum(1) + 1e-6
        mv = -(d / n2)[:, None] * g
        ln = np.linalg.norm(mv, axis=1, keepdims=True); mv *= np.minimum(1, st * .9 / (ln + 1e-9))
        P[bset] = q + mv
    z = sample(H, P); isb = np.zeros(len(P), bool); isb[bset] = True
    z[isb] = sample(E, P[isb])
    nv = len(P)
    V = np.concatenate([np.c_[P, z], np.c_[P, -z]])
    F = []
    for i, j in zip(I, J):
        a_, b_, c_, d_ = vid[i, j], vid[i, j + 1], vid[i + 1, j + 1], vid[i + 1, j]
        F.append((a_, d_, c_, b_)); F.append((a_ + nv, b_ + nv, c_ + nv, d_ + nv))
    for u, w in edges:
        F.append((u, w, w + nv, u + nv))
    return V, np.array(F), matid

def side_profile(box, rows_front):
    a, h, s, v, sil = load(box)
    rs = np.nonzero(sil.any(1))[0]; r0, r1 = rs[0], rs[-1]
    hw = np.zeros(sil.shape[0])
    for y in range(sil.shape[0]):
        xs = np.nonzero(sil[y])[0]
        if len(xs): hw[y] = (xs[-1] - xs[0]) / 2
    f0, f1 = rows_front
    t = np.linspace(r0, r1, f1 - f0 + 1)
    return np.interp(t, np.arange(len(hw)), hw), sil

def build(front_box, side_box, out, spec):
    a, h, s, v, sil = load(front_box)
    ys, xs = np.nonzero(sil); cx = int(round(np.average(xs)))
    a, h, s, v, sil = [symm(x, cx) for x in (a, h, s, v, sil)]
    rows = np.nonzero(sil.any(1))[0]; f0, f1 = rows[0], rows[-1]
    hw = np.array([(np.ptp(np.nonzero(r)[0]) / 2 if r.any() else 0) for r in sil])
    gr = spec['grip_rows']
    L = classes(a, h, s, v, sil, (int(gr[0] * UP), int(gr[1] * UP)), int(spec['blade_rows'][1] * UP))
    side, ssil = side_profile(side_box, (f0, f1))
    cap_row = np.zeros(sil.shape[0]); cap_row[f0:f1 + 1] = nd.gaussian_filter1d(side, 6)
    np.save(out + '_L.npy', L)
    pal = np.array([[0, 0, 0], [200, 200, 220], [230, 170, 40], [30, 80, 230], [140, 170, 255], [20, 40, 140]], np.uint8)
    Image.fromarray(np.concatenate([a, pal[L]], 1)).resize((a.shape[1] * 2 // 2, a.shape[0] // 2)).save(out + '_seg.png')
    R, C = L.shape; X = np.abs(np.arange(C) - C // 2)[None, :] * np.ones((R, 1))
    capY = cap_row[:, None] * np.ones((1, C))
    parts = []
    st = spec.get('st', 6)
    # 刃（青い面も同じ刃の形に含め、面ごとに色を分ける）
    blade = (L == 1) | (L == 4)
    bl_rows = spec['blade_rows']
    bcap = np.interp(np.arange(R), np.arange(R), cap_row)
    lo = int(spec['blade_cap_row'] * UP); bcap[lo:] = bcap[lo]       # 鍔の下へは刃の厚みを延ばす
    print('blade cap', bcap[f0 + 200], bcap[lo])
    d = nd.distance_transform_edt(blade)
    dm = np.array([d[y].max() for y in range(R)])[:, None] + 1e-6
    u = np.minimum(1, d / dm); blade_u = u.astype(np.float32)
    prof = np.where(u < .42, .18 + (.72 - .18) * u / .42, .72 + .28 * (u - .42) / .58)   # 刃先の急な面取り → 中のゆるい面 → 中央の稜線
    Hb = .8 * bcap[:, None] * prof
    parts.append(('blade', blade, Hb, .8 * bcap[:, None] * .18 * np.ones((1, C))))
    # 金：面取りのある板。中央は厚く、外へ行くほど少し薄く
    gold = L == 2
    d = nd.distance_transform_edt(gold)
    fall = 1 - .35 * np.clip((X - spec['core_w'] * UP) / (C / 2 - spec['core_w'] * UP), 0, 1)
    gcap = capY * fall
    Hg = np.minimum(gcap, gcap * .5 + d * spec.get('bevel', 2.2))
    parts.append(('gold', gold, Hg, gcap * .55))
    from scipy.spatial import ConvexHull
    gems = []
    lab, n = nd.label(L == 3)
    for i in range(1, n + 1):
        m = lab == i
        if m.sum() < 30 * UP * UP: continue
        pts = np.argwhere(m).astype(float); hp = pts[ConvexHull(pts).vertices]
        while len(hp) > 10:                                  # 面積への寄与が一番小さい頂点を除く
            a_ = np.roll(hp, 1, 0); b_ = np.roll(hp, -1, 0)
            ar = np.abs((hp[:, 0] - a_[:, 0]) * (b_[:, 1] - a_[:, 1]) - (b_[:, 0] - a_[:, 0]) * (hp[:, 1] - a_[:, 1]))
            hp = np.delete(hp, ar.argmin(), 0)
        cy, cx_ = pts.mean(0)
        z = float(gcap[int(cy), int(cx_)] * .5)
        gems.append(np.c_[hp, np.full(len(hp), z)])
        L[m] = 2                                             # 石の下は金の台
    gold = L == 2
    d = nd.distance_transform_edt(gold)
    Hg = np.minimum(gcap, gcap * .5 + d * spec.get('bevel', 2.2))
    parts[-1] = ('gold', gold, Hg, gcap * .5)
    out_parts = []
    for nm, M, H, E in parts:
        r = mesh_region(M, H.astype(np.float32), E.astype(np.float32), st, nm)
        if r: out_parts.append((nm, r[0], r[1]))
    # 握りの半径（正面の幅）
    g0, g1 = int(gr[0] * UP), int(gr[1] * UP)
    grip = np.array([(y, hw[y]) for y in range(g0, g1, 2)])
    bl = (L == 4)
    for nm, V, F in out_parts:
        if nm == 'blade':
            cen = V[F].mean(1); top = cen[:, 2] > 0
            bm = (sample(nd.gaussian_filter(bl.astype(np.float32), 8), cen[:, :2]) > .3) & (sample(blade_u, cen[:, :2]) > .42)
            blade_M = (bm & (np.abs(cen[:, 2] - V[F][:, :, 2].min(1)) < 1e9)).astype(np.uint8)
            side = np.array([len(set(np.sign(V[f, 2]))) > 1 for f in F]); blade_M[side] = 0
    g5 = np.nonzero((L == 5).any(1))[0]
    np.savez(out + '.npz', blade_M=blade_M, gems=np.array(gems, dtype=object), grip5=np.array([g5[0], g5[-1], np.median(hw[g5[0]:g5[-1]])]), cx=C // 2, top=f0, up=UP, grip=grip,
             **{f'{nm}_V': V for nm, V, F in out_parts}, **{f'{nm}_F': F for nm, V, F in out_parts},
             blade_L=(L == 4).astype(np.uint8))
    print('parts', [(nm, len(V), len(F)) for nm, V, F in out_parts], 'rows', f0, f1)

if __name__ == '__main__':
    build(json.loads(sys.argv[1]), json.loads(sys.argv[2]), sys.argv[3], json.loads(sys.argv[4]))
