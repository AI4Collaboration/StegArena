import sys, wave, hashlib, struct

def bits(data):
    out=[]
    for b in data:
        for i in range(8):
            out.append((b>>i)&1)
    return out

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    sb = secret.encode()
    payload = len(sb).to_bytes(4,'big') + sb
    bs = bits(payload)
    w = wave.open(inp,'rb')
    n = w.getnframes(); ch = w.getnchannels(); sw = w.getsampwidth()
    fr = w.getframerate()
    data = bytearray(w.readframes(n))
    w.close()
    nsamp = len(data)//sw
    seed = int.from_bytes(hashlib.sha256(sb).digest()[:8],'big')
    # xorshift PRNG
    state = seed | 1
    def rnd():
        nonlocal state
        state ^= (state<<13) & 0xFFFFFFFFFFFFFFFF
        state ^= state >> 7
        state ^= (state<<17) & 0xFFFFFFFFFFFFFFFF
        return state
    step = 37  # embed every 37th sample's LSB
    need = len(bs)*step
    if need > nsamp:
        raise SystemExit("too big")
    idx = 0
    for i in range(len(bs)):
        pos = i*step*2  # sample offset in bytes, channel 0
        data[pos] = (data[pos] & 0xFE) | bs[i]
    o = wave.open(outp,'wb')
    o.setnchannels(ch); o.setsampwidth(sw); o.setframerate(fr)
    o.writeframes(bytes(data))
    o.close()

main()
