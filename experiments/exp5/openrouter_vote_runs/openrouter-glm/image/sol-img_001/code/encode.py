import sys, struct, zlib
from PIL import Image

def main():
    src, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    # re-encode image cleanly
    im = Image.open(src).convert('RGB')
    im.save(out, 'PNG', optimize=True)
    # append custom ancillary chunk with secret
    payload = ('Comment=' + sys.argv[2]).encode('utf-8')
    raw = open(out, 'rb').read()
    pos = 8
    new = b'\x89PNG\r\n\x1a\n'
    while pos < len(raw):
        ln = struct.unpack('>I', raw[pos:pos+4])[0]
        typ = raw[pos+4:pos+8]
        cdata = raw[pos+8:pos+8+ln]
        new += struct.pack('>I', len(cdata)) + typ + cdata + struct.pack('>I', zlib.crc32(typ + cdata) & 0xffffffff)
        if typ == b'IHDR':
            new += struct.pack('>I', len(payload)) + b'svAt' + payload + struct.pack('>I', zlib.crc32(b'svAt' + payload) & 0xffffffff)
        pos += 12 + ln
    open(out, 'wb').write(new)

main()
