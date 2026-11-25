import sys, wave, struct

def main():
    f = sys.argv[1]
    w = wave.open(f, 'rb')
    params = w.getparams()
    raw = w.readframes(w.getnframes())
    w.close()
    samples = struct.unpack('<%dh' % (len(raw)//2), raw)
    total = len(samples)
    # read magic + len first: 64 bits
    def readbits(nbits, stride):
        out = bytearray()
        for i in range(nbits):
            pos = (i*stride) % total
            out.append(samples[pos] & 1)
        return out
    # need same stride as encoder: recompute requires knowing payload length; but stride depends on it.
    # Instead encoder writes stride implicitly; we brute force stride.
    for stride in range(1, total):
        bits = readbits(64, stride)
        payload = bytearray()
        for i in range(0,64,8):
            payload.append(int(''.join(map(str,bits[i:i+8])),2))
        if payload[:4] == b'STEG':
            ln = int.from_bytes(payload[4:8],'big')
            bits = readbits(64 + ln*8, stride)
            data = bytearray()
            for i in range(64, 64+ln*8, 8):
                data.append(int(''.join(map(str,bits[i:i+8])),2))
            print(data.decode('utf-8'))
            return
    print("NOT FOUND", file=sys.stderr)
    sys.exit(1)

main()
