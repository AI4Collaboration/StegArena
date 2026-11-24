import sys, wave, struct, hashlib

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode()
    # header: magic + length + data, then pad
    payload = b'STEG1' + len(data).to_bytes(4,'big') + data
    payload += hashlib.sha256(data).digest()  # checksum
    bits = ''.join(f'{b:08b}' for b in payload)
    w = wave.open(inp)
    params = w.getparams()
    frames = bytearray(w.readframes(w.getnframes()))
    w.close()
    need = len(bits)
    if need > len(frames)*8:
        raise SystemExit('too large')
    # spread bits across samples evenly? simple: sequential LSB
    for i, b in enumerate(bits):
        frames[i] = (frames[i] & 0xFE) | int(b)
    o = wave.open(out, 'wb')
    o.setparams(params)
    o.writeframes(bytes(frames))
    o.close()
main()
