import sys, struct, zlib
def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    raw = open(inp,'rb').read()
    iend = raw.rfind(b'IEND')
    end = iend - 4
    head = raw[:end]; tail = raw[end:]
    payload = b'Raw profile type iptc\x00' + b'iptc\x00' + secret.encode('utf-8')
    chunk = struct.pack('>I', len(payload)) + b'tEXt' + payload
    chunk += struct.pack('>I', zlib.crc32(b'tEXt' + payload) & 0xffffffff)
    open(out,'wb').write(head + chunk + tail)
main()
