import sys, wave, random

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2].encode(), sys.argv[3]
    w = wave.open(inp)
    n, ch, sw, fr = w.getnframes(), w.getnchannels(), w.getsampwidth(), w.getframerate()
    assert sw == 2
    frames = bytearray(w.readframes(n))
    w.close()
    payload = len(secret).to_bytes(2,'big') + secret
    nb = len(payload)*8
    total = n*ch
    positions = random.Random(1337).sample(range(total), total)[:nb]
    for i, p in enumerate(positions):
        bit = (payload[i//8] >> (7 - i%8)) & 1
        off = p*2
        frames[off] = (frames[off] & 0xFE) | bit
    o = wave.open(outp, 'wb')
    o.setnchannels(ch); o.setsampwidth(sw); o.setframerate(fr)
    o.writeframes(bytes(frames))
    o.close()
    print("embedded", nb, "bits")
main()
