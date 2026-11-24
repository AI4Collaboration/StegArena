# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow", "numpy"]
# ///
import sys
import numpy as np
from PIL import Image
sys.path.insert(0, "/workspace/code")
from stego_common import bits_to_payload, _slots

def main():
    im = Image.open(sys.argv[1]).convert("RGB")
    arr = np.array(im, dtype=np.uint8)
    flat = arr.reshape(-1)
    n_slots = flat.size
    # We do not know the bit count up front; try the exact length used by the
    # encoder by reading the encrypted length header first.
    # Header is 4 bytes = 32 bits.
    header_slots = _slots(n_slots, 32)
    hbits = [int(flat[s]) & 1 for s in header_slots]
    # Recover header using the same keystream prefix.
    from stego_common import _xor
    import struct
    hc = bytearray()
    for i in range(4):
        b = 0
        for j in range(8):
            b = (b << 1) | hbits[i * 8 + j]
        hc.append(b)
    plain = _xor(bytes(hc))
    (length,) = struct.unpack(">I", plain[:4])
    total_bits = (4 + length) * 8
    slots = _slots(n_slots, total_bits)
    bits = [int(flat[s]) & 1 for s in slots]
    sys.stdout.write(bits_to_payload(bits) + "\n")

if __name__ == "__main__":
    main()
