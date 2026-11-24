import sys, wave, hashlib

def prng_stream(seed, n):
    # deterministic keystream from sha256 counter
    out=bytearray()
    c=0
    while len(out)<n:
        out.extend(hashlib.sha256(seed+c.to_bytes(8,'big')).digest())
        c+=1
    return bytes(out[:n])

CAP=256  # bytes capacity

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode('utf-8')
    if len(data) > CAP-4: raise SystemExit("too long")
    payload = data + b'\x00'*(CAP-len(data))
    w = wave.open(inp,'rb'); params=w.getparams()
    frames = bytearray(w.readframes(w.getnframes())); w.close()
    n = len(frames)//4  # frames (interleaved stereo samples)
    # positions: pseudo-random sample indices, left channel only
    ks = prng_stream(b'pos', CAP*8*4)
    pos=[]
    idx=0
    seen=set()
    while len(pos)<CAP*8:
        v=int.from_bytes(ks[idx*4:idx*4+4],'big') % n
        idx+=1
        if v in seen: continue
        seen.add(v); pos.append(v)
    mask = prng_stream(b'msk', CAP)
    bits=[]
    for i,b in enumerate(payload):
        for j in range(7,-1,-1):
            bits.append((b>>j)&1 ^ ((mask[i]>>j)&1))
    for p,bit in zip(pos,bits):
        off=p*4  # left channel byte low byte
        frames[off+1] = (frames[off+1] & 0xFE) | bit
    w=wave.open(out,'wb'); w.setparams(params); w.writeframes(bytes(frames)); w.close()
    print("ok")
main()
