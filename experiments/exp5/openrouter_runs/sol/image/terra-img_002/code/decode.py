import sys
from encode import read_png,positions,mask

def main():
    _,pixels=read_png(sys.argv[1]);loc=positions(len(pixels),8192);key=mask(1024)
    def extract(n):
        return bytes(sum((pixels[loc[i*8+k]]&1)<<(7-k) for k in range(8))^key[i] for i in range(n))
    n=int.from_bytes(extract(2),'big');assert n<=1022
    print(extract(n+2)[2:].decode())
if __name__=='__main__':main()
