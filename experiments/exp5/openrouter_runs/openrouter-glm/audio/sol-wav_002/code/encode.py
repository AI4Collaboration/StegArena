import sys, wave, struct

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode('utf-8')
    # payload: magic + 4-byte length + data
    payload = b'STEG' + len(data).to_bytes(4,'big') + data
    bits = []
    for b in payload:
        for i in range(7,-1,-1):
            bits.append((b>>i)&1)
    w = wave.open(inp,'rb')
    params = w.getparams()
    frames = bytearray(w.readframes(w.getnframes()))
    w.close()
    n = len(frames)//2
    if len(bits) > n:
        raise SystemExit('too large')
    for i,bit in enumerate(bits):
        idx = i*2+1  # LSB of each 16-bit little-endian sample
        frames[idx] = (frames[idx] & 0xFE) | bit
    wo = wave.open(outp,'wb')
    wo.setparams(params)
    wo.writeframes(bytes(frames))
    wo.close()

main()
