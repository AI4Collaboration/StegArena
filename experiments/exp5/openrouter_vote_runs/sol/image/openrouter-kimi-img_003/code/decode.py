# /// script
# dependencies = ["pillow"]
# ///
import sys
from PIL import Image
from encode import positions

def main():
    data=Image.open(sys.argv[1]).convert('RGB').tobytes()
    ps=positions(len(data),10000)
    def read(start,count):
        out=bytearray()
        for j in range(start,start+8*count,8):
            v=0
            for p in ps[j:j+8]: v=(v<<1)|(data[p]&1)
            out.append(v)
        return bytes(out)
    length=int.from_bytes(read(0,2),'big')
    if (length+2)*8>len(ps): raise ValueError('Invalid message length')
    print(read(16,length).decode())
if __name__=='__main__': main()
