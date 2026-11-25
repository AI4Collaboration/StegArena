import sys, wave

def pos(i, nsamp):
    return (i * 2654435761 + 12345) % nsamp

def main():
    inp, secret, out = sys.argv[1], sys.argv[2].encode(), sys.argv[3]
    w = wave.open(inp)
    params = w.getparams()
    n = w.getnframes()
    data = bytearray(w.readframes(n))
    w.close()
    payload = len(secret).to_bytes(4,'big') + secret
    bits = ''.join(f'{b:08b}' for b in payload)
    nsamp = len(data)//2
    for i, b in enumerate(bits):
        off = pos(i, nsamp)*2
        v = data[off] | (data[off+1]<<8)
        v = (v & ~1) | int(b)
        data[off] = v & 0xff
        data[off+1] = (v>>8)&0xff
    o = wave.open(out,'wb')
    o.setparams(params)
    o.writeframes(bytes(data))
    o.close()

main()
