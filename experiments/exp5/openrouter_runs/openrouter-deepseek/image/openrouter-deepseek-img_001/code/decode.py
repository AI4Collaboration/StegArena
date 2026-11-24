import sys, struct, zlib
from PIL import Image
sys.path.insert(0, '/workspace/code')
from stegolib import positions, whiten

MAGIC = b'STG1'

def main():
    im = Image.open(sys.argv[1]).convert('RGB')
    px = im.tobytes()
    n = len(px)
    # read header first: 4 magic + 2 len + 4 crc = 10 bytes
    hdr_bits = 10 * 8
    pos = positions(n, hdr_bits)
    bits = [px[p] & 1 for p in pos]
    hdr = bytearray()
    for i in range(0, hdr_bits, 8):
        b = 0
        for j in range(8):
            b = (b << 1) | bits[i + j]
        hdr.append(b)
    hdr = whiten(bytes(hdr))
    if hdr[:4] != MAGIC:
        raise SystemExit('no payload found')
    ln = struct.unpack('>H', hdr[4:6])[0]
    total = 10 + ln
    pos = positions(n, total * 8)
    bits = [px[p] & 1 for p in pos]
    data = bytearray()
    for i in range(0, total * 8, 8):
        b = 0
        for j in range(8):
            b = (b << 1) | bits[i + j]
        data.append(b)
    data = whiten(bytes(data))
    body = data[:6 + ln]
    crc = struct.unpack('>I', data[6 + ln:10 + ln])[0]
    if zlib.crc32(body) & 0xffffffff != crc:
        raise SystemExit('crc mismatch')
    sys.stdout.write(body[6:].decode('utf-8'))

main()
