import sys,wave
from encode import locations,mask
# The permutation prefix must be independent of the payload length.
def main():
    with wave.open(sys.argv[1],'rb') as w: data=w.readframes(w.getnframes())
    import random
    # Encoder samples a fixed-size carrier slot set.
    positions=locations(len(data)//2,8192)
    def read(n):
        b=bytearray(n)
        for i,p in enumerate(positions[:n*8]): b[i//8]|=(data[p*2]&1)<<(i%8)
        return bytes(x^y for x,y in zip(b,mask(n)))
    n=int.from_bytes(read(4),'big')
    if n>1020: raise ValueError('invalid payload')
    print(read(n+4)[4:].decode())
if __name__=='__main__':main()
