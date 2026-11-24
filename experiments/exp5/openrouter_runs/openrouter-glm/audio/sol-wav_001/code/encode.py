import sys, wave, hashlib

def main(inp, secret, outp):
    data = secret.encode('utf-8')
    key = hashlib.sha256(b'steg-key').digest()
    # payload: 4-byte length + data
    payload = len(data).to_bytes(4,'big') + data
    bits = []
    for byte in payload:
        for i in range(8):
            bits.append((byte >> (7-i)) & 1)
    w = wave.open(inp,'rb')
    params = w.getparams()
    frames = bytearray(w.readframes(w.getnframes()))
    w.close()
    n = len(frames)//2  # 16-bit samples
    # PRNG positions
    seed = int.from_bytes(key,'big')
    positions = set()
    x = seed
    need = len(bits)
    while len(positions) < need:
        x = (x*6364136223846793005 + 1442695040888963407) % (1<<64)
        p = (x >> 16) % n
        positions.add(p)
    for i,p in enumerate(sorted(positions)):
        # embed in LSB of low byte of sample
        idx = p*2
        frames[idx] = (frames[idx] & 0xFE) | bits[i]
    o = wave.open(outp,'wb')
    o.setparams(params)
    o.writeframes(bytes(frames))
    o.close()

if __name__=='__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3])
