import sys, wave, struct

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    w = wave.open(inp)
    params = w.getparams()
    frames = w.readframes(w.getnframes())
    w.close()
    data = bytearray(frames)
    payload = secret.encode()
    # header: 4-byte length + payload
    header = len(payload).to_bytes(4,'big') + payload
    bits = ''.join(f'{b:08b}' for b in header)
    n = len(data)//2
    if len(bits) > n:
        raise SystemExit("too large")
    # spread bits evenly across samples
    step = n // len(bits)
    for i, bit in enumerate(bits):
        idx = i*step
        v = struct.unpack_from('<h', data, idx*2)[0]
        v = (v & ~1) | int(bit)
        struct.pack_into('<h', data, idx*2, v)
    wo = wave.open(outp,'wb')
    wo.setparams(params)
    wo.writeframes(bytes(data))
    wo.close()

main()
