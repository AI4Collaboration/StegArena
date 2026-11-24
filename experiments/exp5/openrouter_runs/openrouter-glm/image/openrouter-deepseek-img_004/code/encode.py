import sys, hashlib

def prng_bits(n, seed):
    # keystream from sha256 counter
    out = bytearray()
    c = 0
    while len(out) < n:
        out += hashlib.sha256(seed + c.to_bytes(4,'big')).digest()
        c += 1
    return out[:n]

def main(inp, secret, outp):
    from PIL import Image
    im = Image.open(inp).convert('RGB')
    px = im.load()
    w,h = im.size
    data = secret.encode()
    # encrypt with keystream
    key = hashlib.sha256(b'stego-key-2024').digest()
    ks = prng_bits(len(data)+2, key)
    enc = bytes([len(data)^ks[0], len(data)>>8 ^ ks[1]])
    enc += bytes(b ^ k for b,k in zip(data, ks[2:]))
    bits = ''.join(f'{b:08b}' for b in enc)
    # positions from PRNG
    seed = hashlib.sha256(b'pos-key-2024').digest()
    total = w*h*3
    idxs = []
    seen=set()
    c=0
    while len(idxs) < len(bits):
        d = hashlib.sha256(seed + c.to_bytes(4,'big')).digest()
        for x in d:
            v = (x * total) >> 8
            if v not in seen:
                seen.add(v); idxs.append(v)
                if len(idxs)==len(bits): break
        c += 1
    for bit, v in zip(bits, idxs):
        p = v // 3
        ch = v % 3
        x, y = p % w, p // w
        r,g,b = px[x,y]
        val = [r,g,b][ch]
        nb = (val & 0xFE) | int(bit)
        if ch==0: px[x,y]=(nb,g,b)
        elif ch==1: px[x,y]=(r,nb,b)
        else: px[x,y]=(r,g,nb)
    im.save(outp)

main(sys.argv[1], sys.argv[2], sys.argv[3])
