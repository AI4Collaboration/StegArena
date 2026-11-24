import sys, wave, struct

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    w = wave.open(inp, 'rb')
    params = w.getparams()
    frames = w.readframes(w.getnframes())
    w.close()
    data = bytearray(frames)
    payload = secret.encode()
    msg = b'STEG' + struct.pack('>I', len(payload)) + payload
    bits = ''.join(f'{b:08b}' for b in msg)
    n = len(data)//2
    if len(bits) > n:
        raise SystemExit('too large')
    step = n // len(bits)
    for i, b in enumerate(bits):
        idx = i * step
        data[idx*2] = (data[idx*2] & 0xFE) | int(b)
    w = wave.open(out, 'wb')
    w.setparams(params)
    w.writeframes(bytes(data))
    w.close()

main()
