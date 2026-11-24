import sys,struct,random

def data_chunk(b):
    p=12
    while p+8<=len(b):
        tag=b[p:p+4]; n=int.from_bytes(b[p+4:p+8],'little')
        if tag==b'data': return p+8,n
        p+=8+n+(n&1)
    raise ValueError('No data chunk')

def main():
    src,secret,out=sys.argv[1:]; b=bytearray(open(src,'rb').read()); start,n=data_chunk(b)
    msg=secret.encode('utf-8'); payload=struct.pack('>I',len(msg))+msg
    if len(payload)*8>n//2: raise ValueError('message too long')
    positions=random.Random(98712345).sample(range(n//2),len(payload)*8)
    for i,pos in enumerate(positions):
        bit=(payload[i//8]>>(7-i%8))&1; idx=start+2*pos
        b[idx]=(b[idx]&254)|bit
    open(out,'wb').write(b)
if __name__=='__main__':main()
