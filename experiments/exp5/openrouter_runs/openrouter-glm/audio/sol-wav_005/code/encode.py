import sys, wave, zlib

STEP = 15551

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode('utf-8')
    payload = b'STC1' + len(data).to_bytes(4,'big') + data + zlib.crc32(data).to_bytes(4,'big')
    bits = []
    for byte in payload:
        for i in range(8):
            bits.append((byte >> (7-i)) & 1)
    w = wave.open(inp,'rb')
    params = w.getparams()
    frames = bytearray(w.readframes(w.getnframes()))
    w.close()
    n = len(frames)//2
    if len(bits)*STEP >= n:
        print("too big"); sys.exit(1)
    for i,b in enumerate(bits):
        idx = i*STEP*2
        frames[idx] = (frames[idx] & 0xFE) | b
    o = wave.open(outp,'wb')
    o.setparams(params)
    o.writeframes(bytes(frames))
    o.close()

main()
