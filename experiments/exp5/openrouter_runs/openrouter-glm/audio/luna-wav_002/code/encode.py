import sys, wave, struct

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    w = wave.open(inp)
    params = w.getparams()
    frames = w.readframes(w.getnframes())
    w.close()
    o = wave.open(outp, 'wb')
    o.setparams(params)
    o.writeframes(frames)
    o.close()
    # append a standard LIST/INFO/ICMT metadata chunk
    text = secret.encode()
    payload = b'INFO' + b'ICMT' + struct.pack('<I', len(text)+1) + text + b'\x00'
    if len(payload) % 2: payload += b'\x00'
    chunk = b'LIST' + struct.pack('<I', len(payload)) + payload
    with open(outp, 'ab') as f:
        f.write(chunk)

main()
