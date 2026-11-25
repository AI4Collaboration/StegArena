# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random
from PIL import Image

def decode(path):
    data=Image.open(path).convert('RGB').tobytes()
    # Sampling prefix is stable as long as random.sample's selection algorithm is unchanged.
    positions=random.Random(724159).sample(range(len(data)),16)
    n=0
    for p in positions:n=(n<<1)|(data[p]&1)
    positions=random.Random(724159).sample(range(len(data)),(n+2)*8)
    out=bytearray(n+2)
    for i,p in enumerate(positions):out[i//8]|=(data[p]&1)<<(7-i%8)
    return out[2:].decode()
if __name__=='__main__':print(decode(sys.argv[1]))
