import sys, struct, zlib
from PIL import Image
sys.path.insert(0, '/workspace/code')
from stegolib import positions, whiten, dirs

MAGIC = b'STG1'

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    im = Image.open(inp).convert('RGB')
    w, h = im.size
    px = bytearray(im.tobytes())
    n = len(px)
    payload = MAGIC + struct.pack('>H', len(secret)) + secret.encode('utf-8')
    payload += struct.pack('>I', zlib.crc32(payload) & 0xffffffff)
    payload = whiten(payload)
    bits = []
    for byte in payload:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)
    k = len(bits)
    pos = positions(n, k)
    ds = dirs(k)
    for i, p in enumerate(pos):
        v = px[p]
        if (v & 1) != bits[i]:
            d = ds[i]
            nv = v + d
            if nv < 0 or nv > 255:
                nv = v - d
            px[p] = nv
    out = Image.frombytes('RGB', (w, h), bytes(px))
    out.save(outp, 'PNG', optimize=False)
    print('embedded %d bits into %d samples' % (k, n), file=sys.stderr)

main()
