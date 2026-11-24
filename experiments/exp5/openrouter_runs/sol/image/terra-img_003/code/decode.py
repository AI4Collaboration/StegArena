# /// script
# dependencies = ["pillow"]
# ///
import sys,random,hashlib
from pngutil import load

def main():
    _,data,_,_=load(sys.argv[1])
    # The location stream is generated once for a fixed maximum payload.
    def read(k):
        loc=random.Random(572891).sample(range(len(data)),k*8)
        raw=bytes(sum((data[loc[i*8+j]]&1)<<(7-j) for j in range(8)) for i in range(k))
        return bytes(a^b for a,b in zip(raw,hashlib.shake_256(b'mountain-light-v1').digest(k)))
    n=int.from_bytes(read(2),'big')
    print(read(n+2)[2:].decode())
if __name__=='__main__': main()
