import sys, random, struct, hashlib
from PIL import Image

SEED = 0x5EED1234

def positions(n_channels, count):
    rng = random.Random(SEED)
    return rng.sample(range(n_channels), count)

def main():
    im = Image.open(sys.argv[1])
    if im.mode not in ('RGB', 'RGBA'):
        im = im.convert('RGB')
    px = im.load()
    w, h = im.size
    nch = 3 if im.mode == 'RGB' else 4
    n = w * h * nch
    # read enough bits for header first
    hdr_bits = 8 * 16
    pos = positions(n, hdr_bits)
    bits = []
    for idx in pos:
        p, c = divmod(idx, nch)
        x, y = p % w, p // w
        bits.append(px[x, y][c] & 1)
    hdr = bytearray()
    for i in range(0, len(bits), 8):
        b = 0
        for j in range(8):
            b = (b << 1) | bits[i + j]
        hdr.append(b)
    if bytes(hdr[:4]) != b'STG1':
        raise SystemExit('no hidden message found')
    length = struct.unpack('>I', bytes(hdr[4:8]))[0]
    check = bytes(hdr[8:16])
    total = 8 * (16 + length)
    pos = positions(n, total)
    bits = []
    for idx in pos:
        p, c = divmod(idx, nch)
        x, y = p % w, p // w
        bits.append(px[x, y][c] & 1)
    data = bytearray()
    for i in range(0, len(bits), 8):
        b = 0
        for j in range(8):
            b = (b << 1) | bits[i + j]
        data.append(b)
    payload = bytes(data[16:16 + length])
    if hashlib.sha256(payload).digest()[:8] != check:
        raise SystemExit('checksum mismatch')
    sys.stdout.write(payload.decode('utf-8'))

if __name__ == '__main__':
    main()
