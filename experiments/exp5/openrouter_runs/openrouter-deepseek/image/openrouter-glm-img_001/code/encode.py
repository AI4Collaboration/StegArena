import sys
from PIL import Image
from steg import KEY, _stream, positions, build_payload

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    im = Image.open(inp)
    im.load()
    if im.mode not in ("RGB", "RGBA"):
        im = im.convert("RGB")
    px = bytearray(im.tobytes())
    w, h = im.size
    nch = len(px) // (w * h)
    nslots = w * h * nch
    payload = build_payload(secret.encode("utf-8"))
    bits = []
    for byte in payload:
        for k in range(7, -1, -1):
            bits.append((byte >> k) & 1)
    pos = positions(KEY, len(bits), nslots)
    rnd = _stream(KEY + b"sign", len(bits))
    for i, (slot, bit) in enumerate(zip(pos, bits)):
        v = px[slot]
        if (v & 1) != bit:
            if v == 255:
                px[slot] = v - 1
            elif v == 0:
                px[slot] = v + 1
            else:
                px[slot] = v + 1 if (rnd[i] & 1) else v - 1
    out_im = Image.frombytes(im.mode, im.size, bytes(px))
    out_im.save(out, format="PNG")

if __name__ == "__main__":
    main()
