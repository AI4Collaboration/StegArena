import sys, wave

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode('utf-8')
    payload = len(data).to_bytes(4,'big') + data
    w = wave.open(inp)
    params = w.getparams()
    frames = bytearray(w.readframes(w.getnframes()))
    w.close()
    n = len(frames)//2
    if len(payload)*8 > n:
        raise SystemExit('too large')
    stride = max(1, n // ((32+len(data))*8))
    # header (length, 4 bytes) at stride 1
    for i in range(32):
        bit = (payload[0] >> (7-i%8)) & 1 if i < 8 else (payload[1] >> (7-i%8)) & 1 if i < 16 else (payload[2] >> (7-i%8)) & 1 if i < 24 else (payload[3] >> (7-i%8)) & 1
        frames[i*2] = (frames[i*2] & 0xFE) | bit
    # payload at stride
    for j, b in enumerate(payload[4:]):
        for k in range(8):
            bit = (b >> (7-k)) & 1
            pos = (32 + j*8 + k)*stride*2
            frames[pos] = (frames[pos] & 0xFE) | bit
    o = wave.open(out, 'wb')
    o.setparams(params)
    o.writeframes(bytes(frames))
    o.close()

main()
