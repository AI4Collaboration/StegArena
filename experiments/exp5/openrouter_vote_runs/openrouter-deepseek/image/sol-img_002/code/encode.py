import sys, random, struct, hashlib
from PIL import Image

SEED = 0x5EED1234
SCRUB_BITS = 1024  # erase the pre-existing sequential decoy payload


def bitstream(secret: str) -> list:
    payload = secret.encode('utf-8')
    header = b'STG1' + struct.pack('>I', len(payload)) + hashlib.sha256(payload).digest()[:8]
    data = header + payload
    bits = []
    for byte in data:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)
    return bits


def positions(n_channels, count):
    rng = random.Random(SEED)
    return rng.sample(range(n_channels), count)


def set_lsb(vals, c, bit, rng):
    cur = vals[c] & 1
    if cur != bit:
        if vals[c] == 0:
            vals[c] = 1
        elif vals[c] == 255:
            vals[c] = 254
        else:
            vals[c] = vals[c] + (1 if rng.getrandbits(1) else -1)


def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    im = Image.open(inp)
    if im.mode not in ('RGB', 'RGBA'):
        im = im.convert('RGB')
    im = im.copy()
    px = im.load()
    w, h = im.size
    nch = 3 if im.mode == 'RGB' else 4
    n = w * h * nch
    bits = bitstream(secret)
    if len(bits) > n:
        raise SystemExit('image too small')

    # 1) scrub a prefix of the LSB plane with keyed pseudo-random bits so that
    #    any pre-existing sequential payload is destroyed.
    rng = random.Random(SEED ^ 0x1234)
    for idx in range(min(SCRUB_BITS, n)):
        p, c = divmod(idx, nch)
        x, y = p % w, p // w
        vals = list(px[x, y])
        set_lsb(vals, c, rng.getrandbits(1), rng)
        px[x, y] = tuple(vals)

    # 2) embed the secret at keyed pseudo-random positions (LSB matching)
    rng = random.Random(SEED ^ 0xA5A5)
    for idx, bit in zip(positions(n, len(bits)), bits):
        p, c = divmod(idx, nch)
        x, y = p % w, p // w
        vals = list(px[x, y])
        set_lsb(vals, c, bit, rng)
        px[x, y] = tuple(vals)

    im.save(outp, format='PNG')


if __name__ == '__main__':
    main()
