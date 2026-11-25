import sys, base64, zlib, struct

KEY = 0x5A

def parse_chunks(data):
    pos = 8
    chunks = []
    while pos < len(data):
        ln = struct.unpack('>I', data[pos:pos+4])[0]
        typ = data[pos+4:pos+8]
        body = data[pos+8:pos+8+ln]
        crc = data[pos+8+ln:pos+12+ln]
        chunks.append((typ, body, crc))
        pos += 12+ln
    return chunks

def make_chunk(typ, body):
    return struct.pack('>I', len(body)) + typ + body + struct.pack('>I', zlib.crc32(typ+body) & 0xffffffff)

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    data = open(inp, 'rb').read()
    sig = data[:8]
    chunks = parse_chunks(data)
    # obfuscate payload
    raw = secret.encode('utf-8')
    obf = bytes(b ^ KEY for b in raw)
    payload = b'pngparam\x00' + base64.b64encode(obf)
    out_data = bytearray(sig)
    inserted = False
    for typ, body, crc in chunks:
        if typ == b'IEND' and not inserted:
            out_data += make_chunk(b'tEXt', payload)
            inserted = True
        out_data += struct.pack('>I', len(body)) + typ + body + crc
    open(out, 'wb').write(bytes(out_data))

main()
