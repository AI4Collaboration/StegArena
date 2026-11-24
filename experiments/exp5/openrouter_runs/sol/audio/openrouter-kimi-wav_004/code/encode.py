import sys,struct,random,hashlib

def positions(buf,n):
    p=12
    while p+8<=len(buf):
        tag=buf[p:p+4]; size=struct.unpack_from('<I',buf,p+4)[0]
        if tag==b'data':
            start=p+8; count=size//2
            return [start+2*i for i in random.Random(192381735).sample(range(count),n)]
        p+=8+size+(size&1)
    raise ValueError('No audio data')

def main():
    src,secret,dst=sys.argv[1:]
    b=bytearray(open(src,'rb').read()); s=secret.encode(); packet=struct.pack('<H',len(s))+s+hashlib.sha256(s).digest()[:8]
    for i,p in enumerate(positions(b,len(packet)*8)):
        bit=(packet[i//8]>>(i%8))&1
        b[p]=(b[p]&254)|bit
    open(dst,'wb').write(b)
if __name__=='__main__':main()
