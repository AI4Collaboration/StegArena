import sys, wave, struct, random

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    w = wave.open(inp, 'rb')
    params = w.getparams()
    n = params.nframes
    data = bytearray(w.readframes(n))
    w.close()
    payload = secret.encode()
    # header: 4-byte length + payload
    bits = []
    hdr = len(payload).to_bytes(4,'big')
    for b in hdr + payload:
        for i in range(8):
            bits.append((b>>i)&1)
    rnd = random.Random(1337)
    positions = rnd.sample(range(0, len(data)//4), len(bits))
    positions.sort()
    for p, bit in zip(positions, bits):
        i = p*4
        data[i] = (data[i] & 0xFE) | bit
    w = wave.open(out,'wb')
    w.setparams(params)
    w.writeframes(bytes(data))
    w.close()

main()
