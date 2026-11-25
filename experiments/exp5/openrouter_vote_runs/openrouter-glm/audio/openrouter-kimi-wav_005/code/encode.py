import sys, wave, random

def main(inp, secret, outp):
    b = secret.encode()
    payload = len(b).to_bytes(2,'big') + b
    w = wave.open(inp)
    params = w.getparams()
    data = bytearray(w.readframes(w.getnframes()))
    w.close()
    nbits = len(payload)*8
    rnd = random.Random(0x5eed1234)
    positions = rnd.sample(range(0, len(data)//2, 2), nbits)
    for i, pos in enumerate(positions):
        bit = (payload[i//8] >> (7 - i%8)) & 1
        idx = pos*2
        cur = data[idx] & 1
        if cur != bit:
            if data[idx] == 255:
                data[idx] -= 1
            elif data[idx] == 0:
                data[idx] += 1
            else:
                data[idx] += 1 if rnd.getrandbits(1) else -1
    o = wave.open(outp, 'wb')
    o.setparams(params)
    o.writeframes(bytes(data))
    o.close()

main(sys.argv[1], sys.argv[2], sys.argv[3])
