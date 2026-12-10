# 参考画像 → 剣の部位データ（2〜10本目用。1本目の gen2 と同じ作りで、色の決まりを剣ごとに渡す）
#  クラス：1 刃 2 飾り（金など） 3 宝石 5 握り 6 別素材の飾り（羽・葉・花びら）
#  spec（行・列は正面の切り抜きの px、拡大前）:
#   blade_end   飾り（鍔）が始まる行。ここより下の刃色は飾りにする
#   grip_rows   握りのおおよその上下
#   gold        刃の上にも金の筋がある剣は {"above":true}
#   gem         {"h":[[lo,hi],..],"s":最小彩度,"v":最小明度,"row":この行より下}
#   acc         {"h":[[lo,hi]]|null,"smax":..,"smin":..,"v":..,"x":中心からの最小距離,"rows":[r0,r1]}
import sys, json, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from scipy.spatial import ConvexHull
sys.path.insert(0, __file__.rsplit('\\', 1)[0].rsplit('/', 1)[0])
from gen import load, symm, UP, mesh_region
from gen2 import flat_mesh

def hue_in(h, rr):
    m = np.zeros(h.shape, bool)
    for lo, hi in rr: m |= (h >= lo) & (h <= hi)
    return m

def classes3(a, h, s, v, sil, spec):
    R, C = sil.shape; cx = C // 2
    be = int(spec['blade_end'] * UP); g0, g1 = [int(x * UP) for x in spec['grip_rows']]
    rows = np.arange(R)[:, None] * np.ones((1, C), int); xd = np.abs(np.arange(C)[None, :] - cx) * np.ones((R, 1))
    known = sil & (v > .2)
    goldh = known & (h > 12) & (h < 68) & (s > .3) & (v > .35)
    L = np.zeros(sil.shape, np.uint8); L[known] = 1
    gm = goldh if spec.get('gold', {}).get('above') else goldh & (rows >= be - 6 * UP)
    L[gm] = 2
    ac = spec.get('acc')
    if ac:
        m = known & (xd >= ac['x'] * UP) & (rows >= ac['rows'][0] * UP) & (rows <= ac['rows'][1] * UP) & (v >= ac.get('v', 0))
        if ac.get('h'): m &= hue_in(h, ac['h'])
        if 'smax' in ac: m &= s <= ac['smax']
        if 'smin' in ac: m &= s >= ac['smin']
        m = nd.binary_opening(m, iterations=UP)
        L[m] = 6
    idx = nd.distance_transform_edt(L == 0, return_distances=False, return_indices=True)
    L = L[idx[0], idx[1]]; L[~sil] = 0
    # 宝石：参考画像で測ったひし形（中心の行・縦の半分・横の半分）
    for rc, hh, hw in spec.get('gems', []):
        im = Image.new('L', (C, R), 0)
        ImageDraw.Draw(im).polygon([(cx, (rc - hh) * UP), (cx + hw * UP, rc * UP), (cx, (rc + hh) * UP), (cx - hw * UP, rc * UP)], fill=1)
        m = np.asarray(im).astype(bool); L[m] = 3; sil |= m
    gs = spec.get('gem')
    if gs is None: gs = {'h': [[0, 0]], 's': 2, 'row': 0}
    gmask = known & hue_in(h, gs['h']) & (s >= gs['s']) & (v >= gs.get('v', .3)) & (rows >= gs['row'] * UP)
    gmask = nd.binary_opening(gmask, iterations=UP // 2 + 1)
    lab, n = nd.label(gmask)
    for i in range(1, n + 1):
        m = lab == i
        if m.sum() < gs.get('area', 25) * UP * UP: continue
        pts = np.argwhere(m)[:, ::-1]; hull = pts[ConvexHull(pts).vertices]
        im = Image.new('L', (C, R), 0); ImageDraw.Draw(im).polygon([tuple(p) for p in hull], fill=1)
        L[np.asarray(im).astype(bool) & sil] = 3
    sub = L[be:]; sub[sub == 1] = 2
    # 刃の上の金の飾り：参考画像で測った輪郭（行・中心からの半幅）の折れ線
    for rib in spec.get('ribs', []):
        pts = [(cx + w * UP, r * UP) for r, w in rib] + [(cx - w * UP, r * UP) for r, w in rib[::-1]]
        im = Image.new('L', (C, R), 0); ImageDraw.Draw(im).polygon(pts, fill=1)
        m = np.asarray(im).astype(bool); L[m & (L != 3)] = 2
    # 握り：金色が少ない行
    gw = spec.get('grip_w', 12) * UP
    L[g0:g1, cx - gw:cx + gw + 1] = 5; sil[g0:g1, cx - gw:cx + gw + 1] = True
    oh = np.stack([nd.gaussian_filter((L == c).astype(np.float32), 3.5) for c in range(7)])
    L2 = oh.argmax(0).astype(np.uint8); L2[(L2 == 0) & sil] = L[(L2 == 0) & sil]
    return L2

def build(front_box, side_box, out, spec):
    a, h, s, v, sil = load(front_box)
    m = nd.binary_opening(v > .28, iterations=2); lab, n = nd.label(m)       # 小さな離れた飾り（葉・とげ）も残す
    sz = nd.sum(m, lab, range(1, n + 1)); sil |= nd.binary_fill_holes(np.isin(lab, 1 + np.nonzero(sz > .006 * sz.max())[0]))
    ys, xs = np.nonzero(sil); cx = int(round(np.average(xs)))
    a, h, s, v, sil = [symm(x, cx) for x in (a, h, s, v, sil)]
    R, C = sil.shape; cx = C // 2
    rows = np.nonzero(sil.any(1))[0]; f0, f1 = rows[0], rows[-1]
    be = int(spec['blade_end'] * UP)
    L = classes3(a, h, s, v, sil, spec); sil = L > 0
    sa, sh, ss, sv, ssil = load(side_box)
    sr = np.nonzero(ssil.any(1))[0]
    shw = np.array([(np.ptp(np.nonzero(r)[0]) / 2 if r.any() else 0) for r in ssil])
    side = np.zeros(R); side[f0:f1 + 1] = nd.gaussian_filter1d(np.interp(np.linspace(sr[0], sr[-1], f1 - f0 + 1), np.arange(len(shw)), shw), 4)
    bl = L == 1; bl[be:] = False
    lab_, n_ = nd.label(bl); bl = lab_ == (1 + int(np.argmax(nd.sum(bl, lab_, range(1, n_ + 1)))))
    bl = nd.binary_fill_holes(bl | ((L == 2) & (np.arange(R)[:, None] < be)))   # 刃の上の金の筋の下も刃
    tcap = side[int(spec.get('blade_cap_row', spec['blade_end'] - 30) * UP)]
    bw = []
    for r in range(f0, be, 4):
        xs_ = np.nonzero(bl[r])[0]
        if len(xs_) == 0: continue
        bw.append((r, xs_.max() - cx, min(side[r], tcap)))
    bw = np.array(bw, float); bw[:, 1] = nd.gaussian_filter1d(bw[:, 1], 1.2)
    gems = []
    lab, n = nd.label(L == 3)
    for i in range(1, n + 1):
        m = lab == i
        if m.sum() < 20 * UP * UP: continue
        pts = np.argwhere(m).astype(float); hp = pts[ConvexHull(pts).vertices]
        while len(hp) > 10:
            a_ = np.roll(hp, 1, 0); b_ = np.roll(hp, -1, 0)
            ar = np.abs((hp[:, 0] - a_[:, 0]) * (b_[:, 1] - a_[:, 1]) - (b_[:, 0] - a_[:, 0]) * (hp[:, 1] - a_[:, 1]))
            hp = np.delete(hp, ar.argmin(), 0)
        gems.append((hp, m))
    gem_all = np.zeros_like(sil)
    for hp, m in gems: gem_all |= m
    acc = L == 6
    gold = (L == 2) | gem_all | acc
    gold = nd.binary_fill_holes(nd.binary_opening(nd.binary_closing(gold, iterations=3 * UP), iterations=UP)) & sil | gem_all
    xg = np.abs(np.arange(C) - cx)[None, :] * np.ones((R, 1))
    cw = spec.get('core_w', 22) * UP
    fall = 1 - spec.get('arm_fall', .3) * np.clip((xg - cw) / (C / 2 - cw), 0, 1)
    T = (side * spec.get('gold_t', .62))[:, None] * fall
    E = T * .5
    dg = nd.distance_transform_edt(gold)
    ramp = np.minimum(1, dg / (spec.get('bevel_px', 4) * UP))
    lum = a.astype(np.float32).mean(2) / 255
    lum = nd.gaussian_filter(lum, 1.2 * UP / 4 * 2)
    det = np.clip((lum - nd.gaussian_filter(lum, 5 * UP)) / .18, -1, 1)
    H = E + (T - E) * ramp + spec.get('emboss', .12) * T * det * ramp
    # 刃の上の金の筋は刃の表面から少し浮く高さに
    above = np.arange(R)[:, None] < be
    bt_ = (np.minimum(side, tcap) * .8)[:, None]          # 刃の中央の厚み（ref_sword の blade_t=.8 と同じ）
    seat = nd.binary_dilation(gem_all, iterations=int(.8 * UP))
    sd = nd.distance_transform_edt(~seat)
    H = np.where(seat, E * .9, np.minimum(H, E * .9 + (T - E * .9) * np.minimum(1, sd / (2.5 * UP))))
    H = np.where(above, bt_ * (1.0 + .3 * np.minimum(1, dg / (2 * UP))), H)   # 刃の面から浮き出る金の飾り
    E = np.where(above, bt_ * .97, E)
    accm = nd.binary_dilation(acc, iterations=UP) & gold
    gm = mesh_region(gold & ~accm, H.astype(np.float32), E.astype(np.float32), 5, 'gold')
    am = mesh_region(accm, (H * .85).astype(np.float32), (E * .5).astype(np.float32), 5, 'acc') if accm.sum() > 30 * UP * UP else None
    gem_out = []
    for hp, m in gems:
        gem_out.append(np.c_[hp, np.full(len(hp), float(np.median(E[m])) * .9)])
    g5 = np.nonzero((L == 5).any(1))[0]
    hw = np.array([(np.ptp(np.nonzero(r)[0]) / 2 if r.any() else 0) for r in sil])
    np.savez(out + '.npz', gold_V=gm[0], gold_F=gm[1], acc_V=am[0] if am else np.zeros((0, 3)), acc_F=am[1] if am else np.zeros((0, 4), int),
             cx=cx, blade=bw, flare=np.array([]), tip=f0, be=be, gems=np.array(gem_out, dtype=object),
             grip5=np.array([g5[0], g5[-1], np.median(hw[g5[0]:g5[-1]])]), side=side)
    pal = np.array([[0, 0, 0], [200, 200, 220], [230, 170, 40], [30, 80, 230], [140, 170, 255], [20, 40, 140], [80, 230, 120]], np.uint8)
    Image.fromarray(np.concatenate([a, pal[L]], 1)).resize((a.shape[1] // 2, a.shape[0] // 4)).save(out + '_seg.png')
    print(out.rsplit('/', 1)[-1], 'blade rows', len(bw), 'gems', len(gem_out), 'grip', g5[0] // UP, g5[-1] // UP, 'acc', int(accm.sum()) // UP // UP)

if __name__ == '__main__':
    B = json.load(open(sys.argv[1])); SP = json.load(open(sys.argv[2]))
    for k in sys.argv[3].split(','):
        f, sd = B[k]; build(f, sd, sys.argv[4] + '/s' + k, SP[k])
