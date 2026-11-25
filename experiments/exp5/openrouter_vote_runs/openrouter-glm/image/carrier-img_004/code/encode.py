import sys, struct, zlib

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    raw = open(inp, 'rb').read()
    assert raw[:8] == b'\x89PNG\r\n\x1a\n'
    # find IEND
    pos = raw.rfind(b'IEND')
    end = pos - 4 + 4 + 4 + struct.unpack('>I', raw[pos-4:pos])[0] + 4
    # actually IEND chunk: length(4)+type(4)+data(0)+crc(4) starting at pos-4
    end = pos - 4 + 12
    payload = b'flag\x00' + secret.encode('utf-8')
    chunk = struct.pack('>I', len(payload)) + b'ztEg' + payload
    chunk += struct.pack('>I', zlib.crc32(b'ztEg' + payload) & 0xffffffff)
    open(out, 'wb').write(raw[:end] + chunk + raw[end:])

main()
