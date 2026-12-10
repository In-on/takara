# 参考画像の剣を色で部位に分ける（刃・金・宝石・握り）。左右は左半分を写して対称にする
import sys, json, numpy as np
from PIL import Image
from scipy import ndimage as nd

import os
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'swords_ref.png')   # 10本の剣の参考画像（正面と側面）
UP = 4

def hsv(a):
    a = a.astype(np.float32) / 255; r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx = a.max(-1); mn = a.min(-1); d = mx - mn + 1e-6
    h = np.where(mx == r, (g - b) / d % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    return h, d / (mx + 1e-6), mx

def segment(box, name, vmin=.28):
    im = Image.open(SRC).convert('RGB').crop(box)
    im = im.resize((im.width * UP, im.height * UP), Image.LANCZOS)
    a = np.asarray(im); h, s, v = hsv(a)
    sil = nd.binary_opening(v > vmin, iterations=2)
    lab, n = nd.label(sil); sz = nd.sum(sil, lab, range(1, n + 1))
    sil = np.isin(lab, 1 + np.nonzero(sz > .08 * sz.max())[0])
    sil = nd.binary_fill_holes(nd.binary_closing(sil, iterations=6))
    gold = (h > 18) & (h < 58) & (s > .42) & (v > .35)
    blue = (h > 195) & (h < 255) & (s > .55)
    silver = (s < .42) & (v > .45)
    L = np.zeros(a.shape[:2], np.uint8)            # 0 なし 1 刃 2 金 3 青
    L[silver] = 1; L[gold] = 2; L[blue] = 3
    L[~sil] = 0
    # 線や影（未分類）は近い部位で埋める
    idx = nd.distance_transform_edt(L == 0, return_distances=False, return_indices=True)
    L = L[idx[0], idx[1]]; L[~sil] = 0
    # 小さな粒を周りの部位へ
    for c in (1, 2, 3):
        lab, n = nd.label(L == c)
        if n:
            sz = nd.sum(L == c, lab, range(1, n + 1))
            for i, z in enumerate(sz):
                if z < 30 * UP * UP / 4:
                    m = lab == i + 1; ring = nd.binary_dilation(m, iterations=2) & ~m
                    vals = L[ring]; vals = vals[(vals != 0) & (vals != c)]
                    if len(vals): L[m] = np.bincount(vals).argmax()
    # 青を分ける：刃の中の青い面(4)・金に囲まれた宝石(3)・縦長で大きな握り(5)
    lab, n = nd.label(L == 3)
    for i in range(1, n + 1):
        m = lab == i; ring = nd.binary_dilation(m, iterations=6) & ~m; rv = L[ring]
        fs = (rv == 1).mean(); ys_, xs_ = np.nonzero(m); hh = np.ptp(ys_) + 1; ww = np.ptp(xs_) + 1
        if fs > .3: L[m] = 4
        elif hh > 2.2 * ww and hh > 60 * UP and ys_.mean() > .5 * L.shape[0]: L[m] = 5
        print('blue comp', i, m.sum(), 'silver%.2f' % fs, hh, ww, int(ys_.mean()), L[m][0])
    # 左右対称：シルエットの中心軸で左半分を右へ写す
    ys, xs = np.nonzero(sil); cx = int(round(np.average(xs)))
    W = min(cx, L.shape[1] - cx - 1)
    left = L[:, cx - W:cx + 1]
    L2 = np.zeros((L.shape[0], 2 * W + 1), np.uint8); L2[:, :W + 1] = left; L2[:, W:] = left[:, ::-1]
    A2 = np.zeros((L.shape[0], 2 * W + 1, 3), np.uint8); al = a[:, cx - W:cx + 1]; A2[:, :W + 1] = al; A2[:, W:] = al[:, ::-1]
    np.save(name + '_L.npy', L2); Image.fromarray(A2).save(name + '_img.png')
    pal = np.array([[0, 0, 0], [200, 200, 220], [230, 170, 40], [30, 80, 230], [140, 170, 255], [20, 40, 140]], np.uint8)
    Image.fromarray(np.concatenate([A2, pal[L2]], 1)).save(name + '_seg.png')
    print(name, L2.shape, 'axis', cx)

if __name__ == '__main__':
    segment(tuple(json.loads(sys.argv[1])), sys.argv[2])
