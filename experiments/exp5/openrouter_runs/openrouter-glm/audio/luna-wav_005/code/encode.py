import sys, wave
from keystream import keystream

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode()
    payload = len(data).to_bytes(4,'big') + data
    w = wave.open(inp,'rb')
    params = w.getparams()
    frames = bytearray(w.readframes(w.getnframes()))
    w.close()
    nsamples = len(frames)//2
    ks = keystream(nsamples)
    paybits = bytearray()
    for b in payload:
        for i in range(7,-1,-1):
            paybits.append((b>>i)&1)
    for i in range(nsamples):
        bit = (ks[i>>3]>>(i&7))&1
        if i < len(paybits):
            bit ^= paybits[i]
        frames[i*2] = (frames[i*2] & 0xFE) | bit
    w2 = wave.open(out,'wb')
    w2.setparams(params)
    w2.writeframes(bytes(frames))
    w2.close()

main()
