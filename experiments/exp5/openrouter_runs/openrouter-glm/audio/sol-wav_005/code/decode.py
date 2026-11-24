import sys, wave, zlib

STEP = 15551

def main():
    w = wave.open(sys.argv[1],'rb')
    frames = w.readframes(w.getnframes())
    def read(count):
        bits = [frames[i*STEP*2] & 1 for i in range(count)]
        out = bytearray()
        for i in range(0, count, 8):
            b = 0
            for j in range(8):
                b = (b<<1) | bits[i+j]
            out.append(b)
        return bytes(out)
    hdr = read(96)
    if hdr[:4] != b'STC1':
        print("no data", file=sys.stderr); sys.exit(1)
    ln = int.from_bytes(hdr[4:8],'big')
    body = read(96 + (ln+4)*8)[96:]
    data = body[:ln]
    if zlib.crc32(data) != int.from_bytes(body[ln:ln+4],'big'):
        print("bad checksum", file=sys.stderr); sys.exit(1)
    print(data.decode('utf-8'))

main()
