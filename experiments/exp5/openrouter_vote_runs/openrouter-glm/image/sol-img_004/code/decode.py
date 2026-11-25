import sys, struct, zlib

def main():
    raw = open(sys.argv[1], 'rb').read()
    pos = 8
    while pos < len(raw):
        ln = struct.unpack('>I', raw[pos:pos+4])[0]
        typ = raw[pos+4:pos+8]
        if typ == b'IDAT':
            idat = raw[pos+8:pos+8+ln]
            break
        pos += 12 + ln
    d = zlib.decompressobj()
    try:
        d.decompress(idat)
    except zlib.error:
        pass
    tail = d.unconsumed_tail
    if not tail:
        tail = d.unused_data[:-4]
    # strip trailing adler32 bytes (4 bytes) if present
    end = tail.find(b'}')
    if end != -1:
        tail = tail[:end+1]
    print(tail.decode('utf-8'))

main()
