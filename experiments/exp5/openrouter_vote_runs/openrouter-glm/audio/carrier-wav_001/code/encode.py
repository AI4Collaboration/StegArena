import sys, wave, struct, hashlib

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode('utf-8')
    payload = len(data).to_bytes(4,'big') + data
    w = wave.open(inp,'rb')
    params = w.getparams()
    frames = w.readframes(w.getnframes())
    w.close()
    n = len(frames)//2
    # PRNG positions
    key = hashlib.sha256(b'steg').digest()
    # simple deterministic LCG seeded from key
    seed = int.from_bytes(key[:8],'big')
    positions = set()
    a,c,m = 6364136223846793005,1442695040888963407, 2**61-1
    x = seed % m
    while len(positions) < len(payload)*8:
        x = (a*x+c) % m
        p = x % n
        positions.add(p)
    pos = sorted(positions)
    samples = list(struct.unpack('<%dh'%(n), frames))
    bitpos = 0
    for i,byte in enumerate(payload):
        for b in range(8):
            p = pos[bitpos]; bitpos+=1
            if (byte>>(7-b))&1:
                samples[p] |= 1
            else:
                samples[p] &= ~1
    frames = struct.pack('<%dh'%n, *samples)
    w = wave.open(outp,'wb')
    w.setparams(params)
    w.writeframes(frames)
    w.close()
main()
