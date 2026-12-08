# GLB -> glTF JSON（バッファを base64 で埋め込み）
import json, struct, base64, sys
src, dst = sys.argv[1], sys.argv[2]
b = open(src, 'rb').read()
magic, ver, total = struct.unpack_from('<III', b, 0)
assert magic == 0x46546C67
off = 12; js = None; binc = None
while off < total:
    ln, typ = struct.unpack_from('<II', b, off); data = b[off + 8: off + 8 + ln]
    if typ == 0x4E4F534A: js = json.loads(data)
    elif typ == 0x004E4942: binc = data
    off += 8 + ln
js['buffers'][0]['uri'] = 'data:application/octet-stream;base64,' + base64.b64encode(binc).decode()
open(dst, 'w').write(json.dumps(js, separators=(',', ':')))
