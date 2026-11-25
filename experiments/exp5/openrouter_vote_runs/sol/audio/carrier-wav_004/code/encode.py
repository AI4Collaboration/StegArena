import sys,random,hashlib,struct

def positions(n,count):
    return random.Random(781932581).sample(range(n//2),count)

def mask(n):
    return hashlib.shake_256(b'audio-dither-v1').digest(n)

def main():
    src,secret,out=sys.argv[1:]
    data=bytearray(open(src,'rb').read())
    start=data.index(b'data')+8
    length=struct.unpack_from('<I',data,start-4)[0]
    raw=secret.encode()
    msg=struct.pack('<H',len(raw))+raw
    msg=bytes(a^b for a,b in zip(msg,mask(len(msg))))
    for j,p in enumerate(positions(length,len(msg)*8)):
        i=start+2*p
        data[i]=(data[i]&254)|((msg[j//8]>>(j%8))&1)
    open(out,'wb').write(data)
if __name__=='__main__':main()
