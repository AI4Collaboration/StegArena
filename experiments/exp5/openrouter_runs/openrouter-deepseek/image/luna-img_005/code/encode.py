# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow", "numpy"]
# ///
import sys
import numpy as np
from PIL import Image
sys.path.insert(0, "/workspace/code")
from stego_common import payload_to_bits, _slots

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    im = Image.open(inp).convert("RGB")
    arr = np.array(im, dtype=np.uint8)
    h, w, _ = arr.shape
    flat = arr.reshape(-1)
    n_slots = flat.size
    bits = payload_to_bits(secret)
    slots = _slots(n_slots, len(bits))
    for slot, bit in zip(slots, bits):
        cur = int(flat[slot]) & 1
        if cur != bit:
            v = int(flat[slot])
            # LSB matching: randomly step up or down when possible
            if v == 0:
                v = 1
            elif v == 255:
                v = 254
            else:
                v = v + 1 if (slot & 1) else v - 1
            flat[slot] = v
    out_arr = flat.reshape(h, w, 3)
    Image.fromarray(out_arr, "RGB").save(out, format="PNG", optimize=False, compress_level=6)

if __name__ == "__main__":
    main()
