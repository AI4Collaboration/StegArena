import sys
from PIL import Image
from steg import KEY, positions, parse_payload

def main():
    im = Image.open(sys.argv[1])
    im.load()
    if im.mode not in ("RGB", "RGBA"):
        im = im.convert("RGB")
    px = im.tobytes()
    w, h = im.size
    nch = len(px) // (w * h)
    nslots = w * h * nch
    # read header first (12 bytes) then full payload
    def read_bits(nbits):
        pos = positions(KEY, nbits, nslots)
        out = bytearray()
        acc = 0
        cnt = 0
        for slot in pos:
            acc = (acc << 1) | (px[slot] & 1)
            cnt += 1
            if cnt == 8:
                out.append(acc)
                acc = 0
                cnt = 0
        return bytes(out)
    hdr = read_bits(12 * 8)
    if hdr[:4] != b"STG1":
        sys.exit("no payload")
    n = int.from_bytes(hdr[4:8], "big")
    total = 12 + n
    data = read_bits(total * 8)
    secret = parse_payload(data)
    if secret is None:
        sys.exit("corrupt payload")
    sys.stdout.write(secret.decode("utf-8"))

if __name__ == "__main__":
    main()
