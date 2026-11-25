import sys, wave, hashlib

START = 1_000_000
STRIDE = 5000

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode()
    payload = b'STG1' + len(data).to_bytes(4,'big') + data + hashlib.sha256(data).digest()
    bits=[]
    for b in payload:
        for i in range(8):
            bits.append((b>>i)&1)
    w = wave.open(inp); params = w.getparams()
    f = bytearray(w.readframes(w.getnframes())); w.close()
    n = len(f)//2
    def val(i): return f[2*i] | (f[2*i+1]<<8)
    def put(i,v):
        f[2*i]=v&0xff; f[2*i+1]=(v>>8)&0xff
    # 1) remove any stego tell in digital silence: force near-zero samples to exactly 0
    for i in range(n):
        v = val(i)
        sv = v-65536 if v>32767 else v
        if -2 <= sv <= 2:
            put(i, 0)
    # 2) embed bits at fixed positions inside loud music
    positions=[]
    i = START
    while len(positions) < len(bits):
        v = val(i); sv = v-65536 if v>32767 else v
        if abs(sv) > 500:
            positions.append(i)
            i += STRIDE
        else:
            i += 1
            if i >= n:
                raise SystemExit('no room')
    for pos, bit in zip(positions, bits):
        v = val(pos)
        v = (v & ~1) | bit
        put(pos, v)
    o = wave.open(out,'wb'); o.setparams(params); o.writeframes(bytes(f)); o.close()
main()
