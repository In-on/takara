# 参考画像 → 剣の部位データ（第2版）
#  刃：正面の行ごとの半幅と側面の厚み（ロフト用）
#  金：つながった部品ごとの平らな輪郭メッシュ＋側面から決めた厚み、内側の段（ひと回り小さな板）
#  宝石：輪郭（凸包を 10 点に）と座る高さ
#  握り：上下の行と半径
import sys, json, numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import ConvexHull
sys.path.insert(0, __file__.rsplit('\\', 1)[0].rsplit('/', 1)[0])
from gen import load, symm, classes, sample, UP

def flat_mesh(M, st=6):
    """マスクの上面だけの平らな格子メッシュ。縁の頂点は輪郭の等値線へ寄せる。(行,列) の頂点と四角形"""
    sdf = nd.distance_transform_edt(M) - nd.distance_transform_edt(~M)
    sdf = nd.gaussian_filter(sdf.astype(np.float32), 2.5)
    gy, gx = np.gradient(sdf)
    R, C = M.shape; ni, nj = R // st, C // st
    cc = np.stack(np.meshgrid(np.arange(ni) * st + st / 2, np.arange(nj) * st + st / 2, indexing='ij'), -1).reshape(-1, 2)
    inc = (sample(sdf, cc) > 0).reshape(ni, nj)
    if inc.sum() < 2: return None
    used = np.zeros((ni + 1, nj + 1), bool)
    used[:-1, :-1] |= inc; used[1:, :-1] |= inc; used[:-1, 1:] |= inc; used[1:, 1:] |= inc
    vid = -np.ones((ni + 1, nj + 1), int); ids = np.argwhere(used); vid[used] = np.arange(len(ids))
    P = ids.astype(np.float64) * st
    pad = np.pad(inc, 1); I, J = np.nonzero(inc); bnd = set()
    F = []
    for i, j in zip(I, J):
        a, b, c, d = vid[i, j], vid[i, j + 1], vid[i + 1, j + 1], vid[i + 1, j]
        F.append((a, d, c, b))
        if not pad[i, j + 1]: bnd |= {a, b}
        if not pad[i + 1, j + 2]: bnd |= {b, c}
        if not pad[i + 2, j + 1]: bnd |= {c, d}
        if not pad[i + 1, j]: bnd |= {a, d}
    bset = np.array(sorted(bnd))
    for _ in range(5):
        q = P[bset]; dd = sample(sdf, q); g = np.stack([sample(gy, q), sample(gx, q)], 1)
        mv = -(dd / ((g ** 2).sum(1) + 1e-6))[:, None] * g
        ln = np.linalg.norm(mv, axis=1, keepdims=True); mv *= np.minimum(1, st * .9 / (ln + 1e-9))
        P[bset] = q + mv
    return P, np.array(F)

def build(front_box, side_box, out, spec):
    a, h, s, v, sil = load(front_box)
    ys, xs = np.nonzero(sil); cx = int(round(np.average(xs)))
    a, h, s, v, sil = [symm(x, cx) for x in (a, h, s, v, sil)]
    R, C = sil.shape; cx = C // 2
    rows = np.nonzero(sil.any(1))[0]; f0, f1 = rows[0], rows[-1]
    gr = spec['grip_rows']; be = int(spec['blade_rows'][1] * UP)
    L = classes(a, h, s, v, sil, (int(gr[0] * UP), int(gr[1] * UP)), be)
    sil = L > 0
    # 側面：行ごとの半幅（正面の上端・下端に合わせて伸縮）
    sa, sh, ss, sv, ssil = load(side_box)
    sr = np.nonzero(ssil.any(1))[0]
    shw = np.array([(np.ptp(np.nonzero(r)[0]) / 2 if r.any() else 0) for r in ssil])
    side = np.zeros(R); side[f0:f1 + 1] = nd.gaussian_filter1d(np.interp(np.linspace(sr[0], sr[-1], f1 - f0 + 1), np.arange(len(shw)), shw), 4)
    # 刃：行ごとの半幅（刃と、刃の段にある金も含めた輪郭）
    bw = []
    bl = (L == 1) | (L == 4); bl[be:] = False
    lab_, n_ = nd.label(bl); bl = lab_ == (1 + int(np.argmax(nd.sum(bl, lab_, range(1, n_ + 1)))))
    tcap = side[int(spec['blade_cap_row'] * UP)]
    for r in range(f0, be, 4):
        xs_ = np.nonzero(bl[r])[0]
        if len(xs_) == 0: break
        bw.append((r, xs_.max() - cx, min(side[r], tcap)))
    bw = np.array(bw, float); bw[:, 1] = nd.gaussian_filter1d(bw[:, 1], 1.2)
    # 刃の根元の肩（下へ反って外へ張り出す部分）は輪郭どおりの板にする
    fr = int(spec['flare_row'] * UP)
    flare = bl.copy(); flare[:fr] = False
    flare_m = flat_mesh(flare) if flare.sum() > 50 * UP * UP else None
    # 宝石
    gems = []
    lab, n = nd.label(L == 3)
    for i in range(1, n + 1):
        m = lab == i
        if m.sum() < 30 * UP * UP: continue
        pts = np.argwhere(m).astype(float); hp = pts[ConvexHull(pts).vertices]
        while len(hp) > 10:
            a_ = np.roll(hp, 1, 0); b_ = np.roll(hp, -1, 0)
            ar = np.abs((hp[:, 0] - a_[:, 0]) * (b_[:, 1] - a_[:, 1]) - (b_[:, 0] - a_[:, 0]) * (hp[:, 1] - a_[:, 1]))
            hp = np.delete(hp, ar.argmin(), 0)
        gems.append((hp, m))
    gem_all = np.zeros_like(sil)
    for hp, m in gems: gem_all |= m
    # 金：つながった部品ごと。宝石の下も金の台にする
    gold = (L == 2) | gem_all
    gold = nd.binary_fill_holes(nd.binary_opening(nd.binary_closing(gold, iterations=3 * UP), iterations=UP)) & sil | gem_all
    lab, n = nd.label(gold)
    plates = []
    for i in range(1, n + 1):
        m = lab == i
        if m.sum() < 40 * UP * UP: continue
        rr = np.nonzero(m.any(1))[0]
        t = float(np.percentile(side[rr], 70)) * spec.get('gold_t', .62)
        fm = flat_mesh(m)
        if fm is None: continue
        plates.append(('base', fm[0], fm[1], t))
        # 内側の段：ひと回り小さく、宝石のまわりはあける
        inner = nd.binary_erosion(m, iterations=int(spec.get('step_in', 4.5) * UP)) & ~nd.binary_dilation(gem_all, iterations=int(2.5 * UP))
        lab2, n2 = nd.label(inner)
        for k in range(1, n2 + 1):
            m2 = lab2 == k
            if m2.sum() < 25 * UP * UP: continue
            fm2 = flat_mesh(m2)
            if fm2: plates.append(('step', fm2[0], fm2[1], t * spec.get('step_t', 1.28)))
    # 金を一体の立体に：側面の行ごとの厚み、縁の面取り、参考画像の陰影から彫りの凹凸
    from gen import mesh_region
    xg = np.abs(np.arange(C) - cx)[None, :] * np.ones((R, 1))
    cw = spec['core_w'] * UP
    fall = 1 - spec.get('arm_fall', .3) * np.clip((xg - cw) / (C / 2 - cw), 0, 1)
    T = (side * spec.get('gold_t', .62))[:, None] * fall
    E = T * .5
    dg = nd.distance_transform_edt(gold)
    ramp = np.minimum(1, dg / (spec.get('bevel_px', 4) * UP))
    lum = a.astype(np.float32).mean(2) / 255
    lum = nd.gaussian_filter(lum, 1.2 * UP / 4 * 2)
    det = lum - nd.gaussian_filter(lum, 5 * UP)
    det = np.clip(det / .18, -1, 1)
    H = E + (T - E) * ramp + spec.get('emboss', .12) * T * det * ramp
    # 宝石の座：石の下を低くくぼませ、まわりの枠は高いまま
    seat = nd.binary_dilation(gem_all, iterations=int(.8 * UP))
    sd = nd.distance_transform_edt(~seat)
    H = np.where(seat, E * .9, np.minimum(H, E * .9 + (T - E * .9) * np.minimum(1, sd / (2.5 * UP))))
    gm = mesh_region(gold, H.astype(np.float32), E.astype(np.float32), 5, 'gold')
    gem_out = []
    for hp, m in gems:
        r_, c_ = hp.mean(0)
        k = lab[int(r_), int(c_)]
        rr = np.nonzero((lab == k).any(1))[0] if k else np.nonzero(m.any(1))[0]
        t = float(np.median(E[m])) * .9
        gem_out.append(np.c_[hp, np.full(len(hp), t)])
    g5 = np.nonzero((L == 5).any(1))[0]
    hw = np.array([(np.ptp(np.nonzero(r)[0]) / 2 if r.any() else 0) for r in sil])
    np.savez(out + '.npz', gold_V=gm[0], gold_F=gm[1], cx=cx, blade=bw, flare=np.array([flare_m[0], flare_m[1], tcap, fr], dtype=object) if flare_m else np.array([]), tip=f0, gems=np.array(gem_out, dtype=object),
             plates=np.array([(k, P, F, t) for k, P, F, t in plates], dtype=object),
             grip5=np.array([g5[0], g5[-1], np.median(hw[g5[0]:g5[-1]])]), side=side)
    pal = np.array([[0, 0, 0], [200, 200, 220], [230, 170, 40], [30, 80, 230], [140, 170, 255], [20, 40, 140]], np.uint8)
    Image.fromarray(np.concatenate([a, pal[L]], 1)).resize((a.shape[1] // 2 * 2 // 2, a.shape[0] // 2)).save(out + '_seg.png')
    print('blade rows', len(bw), 'plates', [(k, len(P), round(t, 1)) for k, P, F, t in plates], 'gems', len(gem_out))

if __name__ == '__main__':
    build(json.loads(sys.argv[1]), json.loads(sys.argv[2]), sys.argv[3], json.loads(sys.argv[4]))
