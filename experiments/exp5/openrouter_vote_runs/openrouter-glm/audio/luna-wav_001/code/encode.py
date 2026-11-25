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

def main(inp, secret, outp):
    secret = secret.encode()
    payload = len(secret).to_bytes(4,'big') + secret
    w = wave.open(inp,'rb'); params = w.getparams()
    raw = bytearray(w.readframes(w.getnframes())); w.close()
    sw = params.sampwidth
    total = len(raw)//sw
    pos = stream(total, len(payload)*8)
    for i,byte in enumerate(payload):
        for b in range(8):
            bit = (byte>>(7-b))&1
            off = pos[i*8+b]*sw
            val = raw[off] | (raw[off+1]<<8)
            lsb = val & 1
            if lsb != bit:
                if val > 0 and val < 65535:
                    val += 1 if lsb==0 else -1
                else:
                    val += 1 if lsb==0 else -1
            raw[off] = val & 0xFF
            raw[off+1] = (val>>8)&0xFF
    o = wave.open(outp,'wb'); o.setparams(params)
    o.writeframes(bytes(raw)); o.close()

main(sys.argv[1], sys.argv[2], sys.argv[3])
