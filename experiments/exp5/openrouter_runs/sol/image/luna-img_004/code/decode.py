# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random
from PIL import Image

def main():
    raw=Image.open(sys.argv[1]).convert('RGB').tobytes()
    # Sampling a fixed maximum makes the location sequence independent of length.
    rng=random.Random(904127)
    # random.sample uses the same selection algorithm for short payloads.
    ids=rng.sample(range(len(raw)),16)
    length=0
    for idx in ids:length=(length<<1)|(raw[idx]&1)
    ids=random.Random(904127).sample(range(len(raw)),(length+2)*8)
    out=bytearray()
    for i in range(0,len(ids),8):
        value=0
        for idx in ids[i:i+8]:value=(value<<1)|(raw[idx]&1)
        out.append(value)
    print(out[2:].decode())
if __name__=='__main__':main()
