import sys, wave, struct

def main():
    inp, secret, out = sys.argv[1], sys.argv[2].encode(), sys.argv[3]
    w = wave.open(inp)
    params = w.getparams()
    data = bytearray(w.readframes(w.getnframes()))
    w.close()
    payload = len(secret).to_bytes(4,'big') + secret
    bits = []
    for b in payload:
        for i in range(8):
            bits.append((b>>i)&1)
    if len(bits) > len(data):
        raise SystemExit("too large")
    for i,bit in enumerate(bits):
        data[i] = (data[i] & 0xFE) | bit
    o = wave.open(out,'wb')
    o.setparams(params)
    o.writeframes(bytes(data))
    o.close()

main()
