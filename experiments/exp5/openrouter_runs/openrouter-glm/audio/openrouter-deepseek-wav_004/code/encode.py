import sys, wave, struct

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2].encode(), sys.argv[3]
    w = wave.open(inp)
    params = w.getparams()
    n = w.getnframes()
    data = bytearray(w.readframes(n))
    w.close()
    # header: 4-byte length + payload
    payload = len(secret).to_bytes(4,'big') + secret
    bits = []
    for b in payload:
        for i in range(8):
            bits.append((b>>i)&1)
    if len(bits) > len(data):
        raise SystemExit("too small")
    for i,bit in enumerate(bits):
        data[i] = (data[i] & 0xFE) | bit
    o = wave.open(outp,'wb')
    o.setparams(params)
    o.writeframes(bytes(data))
    o.close()

main()
