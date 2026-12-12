# 参考画像（engimono_ref.png）の金のだるまを部位に色分けする（正面・横・後ろ）。
#  クラス：1 胴の金 2 赤（漆） 3 顔（白地） 4 顔の金のふち 5 王冠 6 赤地の上の金の筋 7 台輪 8 「福」
import sys, os, json, itertools, numpy as np
from PIL import Image
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'engimono_ref.png')
BOX = {'front': (200, 470, 620, 887), 'side': (700, 470, 1120, 887), 'back': (1145, 470, 1565, 887)}

def hsv(a):
    a = a.astype(np.float32) / 255; r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx = a.max(-1); mn = a.min(-1); d = mx - mn + 1e-6
    h = np.where(mx == r, (g - b) / d % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    return h, d / (mx + 1e-6), mx

def load(view):
    a = np.asarray(Image.open(SRC).convert('RGB').crop(BOX[view])); h, s, v = hsv(a)
    sil = nd.binary_opening(v > .16, iterations=1)
    lab, n = nd.label(sil); sz = nd.sum(sil, lab, range(1, n + 1))
    sil = np.isin(lab, 1 + np.nonzero(sz > .02 * sz.max())[0])
    sil = nd.binary_fill_holes(nd.binary_closing(sil, iterations=3))
    return a, h, s, v, sil

def colors(h, s, v):
    red = ((h < 15) | (h > 338)) & (s > .55) & (v > .18)
    gold = (h >= 22) & (h < 62) & (s > .4) & (v > .35)
    face = (s < .4) & (v > .5) | (v < .25) | ((h < 32) & (s < .8) & (v > .8) & ~red)
    return red, gold, face

FACE_CX = 411
# 正面の顔の白地の輪郭（右半分：中心からの横の距離, 行）。参考画像の顔の色を列ごと・行ごとに測った。
#  上の真ん中は下へくぼみ、下の真ん中は上へ上がる。横の線は上へいくほど内側へすぼまる
FACE_R = [(0, 608), (12, 607), (24, 604), (36, 601), (50, 599), (64, 598), (78, 599), (88, 602), (96, 606), (104, 612),
          (110, 619), (114, 626), (116, 634), (118, 645), (121, 657), (123, 668), (124, 680), (124, 690), (122, 699),
          (118, 705), (111, 709), (104, 712), (96, 715), (86, 717), (74, 718), (62, 717), (48, 714), (32, 712), (16, 710), (0, 710)]

def face_poly(cx=FACE_CX):
    R = [(cx + dx, y) for dx, y in FACE_R]
    L = [(cx - dx, y) for dx, y in FACE_R[::-1][1:-1]]
    return R + L
RIM = 10                                                     # 顔の金のふちの幅（ピクセル）
PAL = np.array([[0, 0, 0], [222, 168, 40], [200, 24, 28], [246, 236, 220], [150, 96, 14], [255, 214, 90],
                [250, 200, 60], [120, 10, 16], [255, 236, 120]], np.uint8)

def classes(view):
    a, h, s, v, sil = load(view)
    X0, Y0 = BOX[view][:2]
    R, C = sil.shape
    yy, xx = np.mgrid[0:R, 0:C]; X = xx + X0; Y = yy + Y0
    red, gold, facec = colors(h, s, v)
    L = np.zeros((R, C), np.uint8); L[sil] = 1
    cxv = {'front': 408.5, 'side': 909, 'back': 1355.5}[view]
    # 顔（白地）：正面は求めた輪郭、横は顔の色のかたまり
    if view == 'front':
        from PIL import ImageDraw
        im = Image.new('L', (C * 4, R * 4), 0)
        ImageDraw.Draw(im).polygon([((x - X0) * 4, (y - Y0) * 4) for x, y in face_poly()], fill=255)
        fm = np.asarray(im.resize((C, R), Image.LANCZOS)) > 127
    elif view == 'side':
        rimc = (h >= 22) & (h < 45) & (s > .78) & (v > .55)            # 顔のふちの濃い金
        boxm = (Y > 588) & (Y < 728) & (X < 872)
        m = (facec | (v < .3)) & ~rimc & sil & boxm
        lab, n = nd.label(m); sz = nd.sum(m, lab, range(1, n + 1))
        keep = [i + 1 for i in range(n) if sz[i] > 15 and (X[lab == i + 1].mean() < 850)]
        fm = np.isin(lab, keep)
        fm = nd.binary_fill_holes(nd.binary_closing(fm, iterations=5)) & sil & boxm
        fm = nd.binary_opening(fm, iterations=2)
        lab, n = nd.label(fm); sz = nd.sum(fm, lab, range(1, n + 1)); fm = lab == 1 + int(np.argmax(sz))
    else:
        fm = np.zeros_like(sil)
    rim = nd.binary_dilation(fm, iterations=RIM) & sil & ~fm if fm.any() else np.zeros_like(sil)
    # 赤：小さな点を除いてなめらかに
    K = np.zeros((R, C), np.uint8); K[gold & sil] = 1; K[red & sil] = 2          # はっきりした色だけ。光や影は近い色で埋める
    idx = nd.distance_transform_edt(K == 0, return_distances=False, return_indices=True); K = K[idx[0], idx[1]]
    K = (nd.gaussian_filter((K == 2).astype(np.float32), 1.5) > .5)
    rd = K & sil & ~fm & ~rim & (Y > 600)
    rd = nd.binary_opening(nd.binary_closing(rd, iterations=2), iterations=2)
    lab, n = nd.label(rd)
    if n:
        sz = nd.sum(rd, lab, range(1, n + 1)); rd = np.isin(lab, 1 + np.nonzero(sz > 60)[0])
    zone = nd.binary_fill_holes(rd | rim | fm)
    inner = zone & ~rd & ~rim & ~fm & sil & (Y > 700)
    L[rd] = 2; L[inner] = 6; L[rim] = 4; L[fm] = 3
    fuku = (inner | (gold & zone)) & ~rim & ~fm & (X > 352) & (X < 475) & (Y > 728) & (Y < 840) if view == 'front' else np.zeros_like(sil)
    if view == 'front':                                                        # 「福」は金の色そのまま（中の赤いすきまを残す）
        box = (X > 352) & (X < 475) & (Y > 728) & (Y < 840)
        fuku = nd.binary_opening(gold & box & ~rd, iterations=1) | (inner & box & ~nd.binary_dilation(rd & box, iterations=1))
        L[box & inner & ~fuku] = 2
    L[fuku] = 8
    # 台輪と王冠
    L[sil & (Y >= 862)] = 7
    crown = sil & ((Y < 547) | ((Y < 568) & (np.abs(X - cxv) < 62)))
    L[crown] = 5
    # なめらかに（部位ごとにぼかして多いほう）
    UPS = 3
    big = np.kron(L, np.ones((UPS, UPS), np.uint8))
    oh = np.stack([nd.gaussian_filter((big == c).astype(np.float32), 1.6) for c in range(9)])
    L2 = oh.argmax(0).astype(np.uint8)
    return a, L2

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else HERE
    res = {}
    tiles = []
    for vw in ('front', 'side', 'back'):
        a, L = classes(vw); res[vw] = L
        ref = Image.fromarray(a).resize((L.shape[1], L.shape[0]), Image.LANCZOS)
        seg = Image.fromarray(PAL[L])
        Image.fromarray(PAL[L]).save(os.path.join(out, f'daruma_{vw}_seg.png'))
        t = Image.new('RGB', (L.shape[1] * 2 + 20, L.shape[0]), (0, 0, 0)); t.paste(ref, (0, 0)); t.paste(seg, (L.shape[1] + 20, 0)); tiles.append(t)
    W = sum(t.width for t in tiles) + 40; c = Image.new('RGB', (W, tiles[0].height), (25, 25, 25)); x = 0
    for t in tiles:
        c.paste(t, (x, 0)); x += t.width + 20
    c.save(os.path.join(out, 'daruma_seg_all.png'))
    np.savez_compressed(os.path.join(out, 'daruma_seg.npz'), **res)
