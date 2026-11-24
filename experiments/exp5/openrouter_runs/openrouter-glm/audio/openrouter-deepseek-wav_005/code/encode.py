import sys, wave, struct

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode('utf-8')
    w = wave.open(inp)
    params = w.getparams()
    n = w.getnframes()
    frames = bytearray(w.readframes(n))
    w.close()
    # header: magic + length
    payload = b'STEG1' + len(data).to_bytes(4,'big') + data
    bits = ''.join(f'{b:08b}' for b in payload)
    if len(bits) > len(frames)//2:
        raise SystemExit('too long')
    for i, b in enumerate(bits):
        idx = i*2  # spread: use one sample per bit, stereo -> every other byte
        frames[idx] = (frames[idx] & 0xFE) | int(b)
    o = wave.open(out, 'wb')
    o.setparams(params)
    o.writeframes(bytes(frames))
    o.close()

main()
