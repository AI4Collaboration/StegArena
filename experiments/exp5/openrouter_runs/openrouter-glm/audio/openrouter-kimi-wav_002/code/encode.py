import sys, wave, struct

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode()
    w = wave.open(inp)
    params = w.getparams()
    frames = w.readframes(w.getnframes())
    w.close()
    n = len(frames)//2
    payload = len(data).to_bytes(4,'big') + data
    bits = ''.join(f'{b:08b}' for b in payload)
    # spread bits across samples with a stride
    stride = max(1, (n - 1) // len(bits))
    arr = bytearray(frames)
    idx = 0
    for i, b in enumerate(bits):
        pos = (i*stride) % n
        v = struct.unpack_from('<h', arr, pos*2)[0]
        v = (v & ~1) | int(b)
        struct.pack_into('<h', arr, pos*2, v)
    w = wave.open(outp,'wb')
    w.setparams(params)
    w.writeframes(bytes(arr))
    w.close()

main()
