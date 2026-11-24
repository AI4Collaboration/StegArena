import sys, math
from PIL import Image

def main():
    im=Image.open(sys.argv[1]).convert('RGB'); w,h=im.size; n=w*h*3
    a=104729
    while math.gcd(a,n)!=1: a+=1
    off=271828%n; pix=im.load()
    def get(i):
        pos=(a*i+off)%n; p,c=divmod(pos,3)
        return pix[p%w,p//w][c]&1
    length=0
    for i in range(32): length=(length<<1)|get(i)
    if length>100000: raise ValueError('invalid payload')
    out=bytearray()
    for i in range(length):
        v=0
        for j in range(8): v=(v<<1)|get(32+i*8+j)
        out.append(v)
    print(out.decode())
if __name__=='__main__': main()
