import sys, wave, hashlib, random

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode()
    payload = len(data).to_bytes(4,'big') + data
    bits = []
    for b in payload:
        for i in range(7,-1,-1):
            bits.append((b>>i)&1)
    w = wave.open(inp,'rb')
    params = w.getparams()
    frames = bytearray(w.readframes(w.getnframes()))
    w.close()
    n = len(frames)
    # 1) destroy any pre-existing LSB-plane stego: randomize every LSB
    rnd = random.Random(0x5eed)
    for i in range(n):
        frames[i] = (frames[i] & 0xFE) | rnd.getrandbits(1)
    # 2) embed secret at scattered positions
    h = hashlib.sha256(b'steg').digest()
    seed = int.from_bytes(h,'big')
    step = (n//8)//max(len(bits),1)
    off = seed % 97
    for i,bit in enumerate(bits):
        idx = (i*step + off) % n
        frames[idx] = (frames[idx] & 0xFE) | bit
    o = wave.open(out,'wb')
    o.setparams(params)
    o.writeframes(bytes(frames))
    o.close()

main()
