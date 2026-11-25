import sys, wave, struct, zlib, hashlib

def main():
    f = sys.argv[1]
    w = wave.open(f,'rb')
    nframes = w.getnframes()
    raw = w.readframes(nframes)
    w.close()
    samples = struct.unpack('<%dh' % (len(raw)//2), raw)
    total = len(samples)
    seed = int(hashlib.sha256(b'seed').hexdigest(),16)
    p = seed % total
    bits = []
    # header: 8 bytes -> 64 bits
    for i in range(64):
        p = (p*1103515245 + 12345) % (2**31)
        bits.append(samples[p % total] & 1)
    def tobytes(bits):
        out = bytearray()
        for i in range(0,len(bits),8):
            b=0
            for j in range(8):
                b = (b<<1) | bits[i+j]
            out.append(b)
        return bytes(out)
    hdr = tobytes(bits)
    assert hdr[:4]==b'STEG', 'bad magic'
    n = int.from_bytes(hdr[4:8],'big')
    need = (8 + n + 4)*8
    bits = []
    p = seed % total
    for i in range(need):
        p = (p*1103515245 + 12345) % (2**31)
        bits.append(samples[p % total] & 1)
    payload = tobytes(bits)
    data = payload[8:8+n]
    crc = int.from_bytes(payload[8+n:8+n+4],'big')
    assert zlib.crc32(data)==crc, 'crc fail'
    print(data.decode('utf-8'))

main()
