import sys, struct, zlib

def chunks(data):
    i = 8
    while i < len(data):
        ln = struct.unpack('>I', data[i:i+4])[0]
        typ = data[i+4:i+8]
        body = data[i+8:i+8+ln]
        crc = data[i+8+ln:i+12+ln]
        yield typ, body, crc
        i += 12 + ln

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    data = open(inp,'rb').read()
    sig = data[:8]
    parts = []
    end = None
    for typ, body, crc in chunks(data):
        if typ == b'IEND':
            end = (typ, body, crc)
            break
        parts.append((typ, body, crc))
    payload = secret.encode('utf-8')
    # hide in zTXt (compressed text) with innocuous keyword
    comp = zlib.compress(payload)
    hidden = b'Comment\x00\x00' + comp
    parts.append((b'zTXt', hidden, None))
    outb = bytearray(sig)
    for typ, body, crc in parts + [end]:
        outb += struct.pack('>I', len(body)) + typ + body
        outb += struct.pack('>I', zlib.crc32(typ + body) & 0xffffffff)
    open(out,'wb').write(bytes(outb))

main()
