import sys, wave, hashlib

def stream(total, count):
    key = hashlib.sha256(b'steg-key-v2').digest()
    state = int.from_bytes(key[:8],'big')
    used=set(); pos=[]
    while len(pos) < count:
        state = (state*6364136223846793005 + 1442695040888963407) % (1<<64)
        p = (state >> 16) % total
        if p in used: continue
        used.add(p); pos.append(p)
    return pos

def main(f):
    w = wave.open(f,'rb'); raw = w.readframes(w.getnframes())
    sw = w.getsampwidth(); w.close()
    total = len(raw)//sw
    pos = stream(total, 32)
    hdr=0
    for p in pos:
        val = raw[p*sw] | (raw[p*sw+1]<<8)
        hdr = (hdr<<1) | (val&1)
    ln = hdr
    pos = stream(total, 32+ln*8)
    data = bytearray()
    for i in range(ln):
        byte=0
        for b in range(8):
            p = pos[32+i*8+b]
            val = raw[p*sw] | (raw[p*sw+1]<<8)
            byte = (byte<<1) | (val&1)
        data.append(byte)
    print(data.decode())

main(sys.argv[1])
