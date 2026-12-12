# 確認用：tools/rec.js が送った H.264 の中身（<名前>.h264 と <名前>.json）を、スマホでも再生できる MP4 に箱詰めする
# 実行: python tools/mp4mux.py tools/out/chest_sr   → tools/out/chest_sr.mp4
import sys, json, struct, base64
base = sys.argv[1]
m = json.load(open(base + '.json')); data = open(base + '.h264', 'rb').read()
W, H, FPS, sizes, keys = m['w'], m['h'], m['fps'], m['sizes'], m['keys']
avcC = base64.b64decode(m['avcC']); TS = 90000; D = TS // FPS; n = len(sizes)
def box(t, *p): b = b''.join(p); return struct.pack('>I', 8 + len(b)) + t + b
def full(t, v, f, *p): return box(t, struct.pack('>I', (v << 24) | f), *p)
M = (0x10000, 0, 0, 0, 0x10000, 0, 0, 0, 0x40000000)
ftyp = box(b'ftyp', b'isom', struct.pack('>I', 512), b'isomiso2avc1mp41')
def moov(off):
    stsd = full(b'stsd', 0, 0, struct.pack('>I', 1), box(b'avc1', b'\0' * 6, struct.pack('>H', 1), b'\0' * 16, struct.pack('>HHIIIH', W, H, 0x480000, 0x480000, 0, 1),
          b'\0' * 32, struct.pack('>Hh', 24, -1), box(b'avcC', avcC)))
    stts = full(b'stts', 0, 0, struct.pack('>III', 1, n, D))
    ks = [i + 1 for i, k in enumerate(keys) if k]
    stss = full(b'stss', 0, 0, struct.pack('>I', len(ks)), *[struct.pack('>I', k) for k in ks])
    stsc = full(b'stsc', 0, 0, struct.pack('>IIII', 1, 1, n, 1))
    stsz = full(b'stsz', 0, 0, struct.pack('>II', 0, n), *[struct.pack('>I', s) for s in sizes])
    stco = full(b'stco', 0, 0, struct.pack('>II', 1, off))
    stbl = box(b'stbl', stsd, stts, stss, stsc, stsz, stco)
    minf = box(b'minf', full(b'vmhd', 0, 1, b'\0' * 8), box(b'dinf', full(b'dref', 0, 0, struct.pack('>I', 1), full(b'url ', 0, 1))), stbl)
    mdia = box(b'mdia', full(b'mdhd', 0, 0, struct.pack('>IIIIHH', 0, 0, TS, n * D, 0x55c4, 0)),
               full(b'hdlr', 0, 0, b'\0' * 4, b'vide', b'\0' * 12, b'video\0'), minf)
    tkhd = full(b'tkhd', 0, 3, struct.pack('>IIIII', 0, 0, 1, 0, n * D * 1000 // TS), b'\0' * 8, struct.pack('>hhhh', 0, 0, 0, 0), struct.pack('>9I', *M), struct.pack('>II', W << 16, H << 16))
    mvhd = full(b'mvhd', 0, 0, struct.pack('>IIII', 0, 0, 1000, n * D * 1000 // TS), struct.pack('>IH', 0x10000, 0x100), b'\0' * 10, struct.pack('>9I', *M), b'\0' * 24, struct.pack('>I', 2))
    return box(b'moov', mvhd, box(b'trak', tkhd, mdia))
mv = moov(0); off = len(ftyp) + len(moov(0)) + 8
open(base + '.mp4', 'wb').write(ftyp + moov(off) + struct.pack('>I', 8 + len(data)) + b'mdat' + data)
print(base + '.mp4', n, 'frames', round(n / FPS, 2), 's')
