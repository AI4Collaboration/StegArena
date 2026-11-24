import sys,struct,random

def positions(data):
    i=12
    while i+8<=len(data):
        n=struct.unpack_from('<I',data,i+4)[0]
        if data[i:i+4]==b'data':
            return random.Random(782398125).sample(range(i+8,i+8+n,2),8192)
        i+=8+n+(n&1)
    raise ValueError('no data')

def main():
    src,secret,out=sys.argv[1:]
    d=bytearray(open(src,'rb').read()); s=secret.encode(); p=struct.pack('<H',len(s))+s
    if len(p)*8>8192: raise ValueError('too long')
    for k,x in enumerate(positions(d)[:len(p)*8]):
        d[x]=(d[x]&254)|((p[k//8]>>(k%8))&1)
    open(out,'wb').write(d)
if __name__=='__main__':main()
