import sys, wave, hashlib

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode()
    # payload: magic + len + data + checksum
    payload = b'STEG' + len(data).to_bytes(4,'big') + data
    payload += hashlib.md5(data).digest()
    bits = ''.join(f'{b:08b}' for b in payload)
    w = wave.open(inp,'rb')
    params = w.getparams()
    frames = bytearray(w.readframes(w.getnframes()))
    w.close()
    n = len(bits)
    assert n <= len(frames)//2, "too big"
    # spread bits across samples evenly
    step = 1000
    for i,b in enumerate(bits):
        idx = 2*(i*step)
        frames[idx] = (frames[idx] & 0xFE) | int(b)
    o = wave.open(out,'wb')
    o.setparams(params)
    o.writeframes(bytes(frames))
    o.close()
main()
