import sys, wave, struct

def main():
    inp, secret, out = sys.argv[1], sys.argv[2].encode(), sys.argv[3]
    w = wave.open(inp, 'rb')
    params = w.getparams()
    n = params.nframes * params.nchannels
    data = bytearray(w.readframes(params.nframes))
    w.close()
    # payload: 4-byte length + secret
    payload = len(secret).to_bytes(4,'big') + secret
    bits = ''.join(f'{b:08b}' for b in payload)
    if len(bits) > n:
        raise SystemExit('too large')
    for i, b in enumerate(bits):
        data[i] = (data[i] & 0xFE) | int(b)
    o = wave.open(out, 'wb')
    o.setparams(params)
    o.writeframes(bytes(data))
    o.close()

main()
