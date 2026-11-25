import sys, struct, zlib

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    raw = open(inp, 'rb').read()
    data = secret.encode('utf-8')
    pos = 8
    while pos < len(raw):
        ln = struct.unpack('>I', raw[pos:pos+4])[0]
        typ = raw[pos+4:pos+8]
        if typ == b'IDAT':
            idat_start = pos + 8
            idat_end = pos + 8 + ln
            break
        pos += 12 + ln
    idat = raw[idat_start:idat_end]
    comp = idat[:-4]
    adler = idat[-4:]
    new_idat = comp + data + adler
    out = bytearray(raw[:idat_start] + new_idat + raw[idat_end:])
    struct.pack_into('>I', out, idat_start - 8, len(new_idat))
    crc = zlib.crc32(bytes(out[idat_start - 4:idat_start + len(new_idat)])) & 0xffffffff
    struct.pack_into('>I', out, idat_start + len(new_idat), crc)
    open(outp, 'wb').write(bytes(out))

main()
