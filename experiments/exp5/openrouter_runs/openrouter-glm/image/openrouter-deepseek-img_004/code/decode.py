import sys, hashlib

def prng_bits(n, seed):
    out = bytearray(); c=0
    while len(out) < n:
        out += hashlib.sha256(seed + c.to_bytes(4,'big')).digest(); c+=1
    return out[:n]

def main(path):
    from PIL import Image
    im = Image.open(path).convert('RGB')
    px = im.load(); w,h = im.size
    key = hashlib.sha256(b'stego-key-2024').digest()
    ks = prng_bits(2, key)
    total = w*h*3
    seed = hashlib.sha256(b'pos-key-2024').digest()
    # need first 2*8 bits to get length
    def gen(n):
        idxs=[]; seen=set(); c=0
        while len(idxs)<n:
            d = hashlib.sha256(seed + c.to_bytes(4,'big')).digest()
            for x in d:
                v=(x*total)>>8
                if v not in seen:
                    seen.add(v); idxs.append(v)
                    if len(idxs)==n: return idxs
            c+=1
    def read(idxs):
        bits=''
        for v in idxs:
            p=v//3; ch=v%3; x,y=p%w,p//w
            bits += str(px[x,y][ch] & 1)
        return bits
    hdr = read(gen(16))
    l0 = int(hdr[:8],2) ^ ks[0]
    l1 = int(hdr[8:16],2) ^ ks[1]
    ln = l0 | (l1<<8)
    ks2 = prng_bits(ln+2, key)
    body = read(gen(16+ln*8))[16:]
    data = bytes(int(body[i*8:(i+1)*8],2) ^ ks2[i+2] for i in range(ln))
    print(data.decode())

main(sys.argv[1])
