import sys, hashlib
from PIL import Image

def keystream(n, seed):
    out = bytearray(); ctr = 0
    while len(out) < n:
        out += hashlib.sha256(seed + ctr.to_bytes(4,'big')).digest(); ctr += 1
    return bytes(out[:n])

def main():
    im = Image.open(sys.argv[1]).convert('RGB')
    px = im.load(); w,h = im.size
    total = w*h
    x = 123456789
    pos = []; used = set()
    while len(pos) < 32:
        x = (x*6364136223846793005 + 1442695040888963407) % (1<<64)
        p = x % total
        if p not in used:
            used.add(p); pos.append(p)
    bits = [px[p%w, p//w][2] & 1 for p in pos]
    hdr = bytes(bits[i:i+8] and int(''.join(map(str,bits[i:i+8])),2) for i in range(0,32,8))
    ks = keystream(4, b'stego-seed-v1')
    n = int.from_bytes(bytes(a^b for a,b in zip(hdr,ks)),'big')
    need = 32 + n*8
    while len(pos) < need:
        x = (x*6364136223846793005 + 1442695040888963407) % (1<<64)
        p = x % total
        if p not in used:
            used.add(p); pos.append(p)
    bits = [px[p%w, p//w][2] & 1 for p in pos[:need]]
    raw = bytes(int(''.join(map(str,bits[i:i+8])),2) for i in range(0,need,8))
    ks = keystream(4+n, b'stego-seed-v1')
    msg = bytes(a^b for a,b in zip(raw,ks))
    print(msg[4:].decode('utf-8'))

main()
