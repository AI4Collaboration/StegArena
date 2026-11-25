import sys, struct, hashlib

def main():
    data=open(sys.argv[1],'rb').read(); pos=8; sizes=[]; stream=b''
    while pos<len(data):
        n=struct.unpack('>I',data[pos:pos+4])[0]; typ=data[pos+4:pos+8]; value=data[pos+8:pos+8+n]; pos+=n+12
        if typ==b'IDAT': sizes.append(n); stream+=value
    bits=[n&1 for n in sizes[:-1]]
    payload=bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,len(bits)-7,8))
    size=struct.unpack('>H',payload[:2])[0]; message=payload[2:2+size]; check=payload[2+size:6+size]
    if hashlib.sha256(message).digest()[:4]!=check: raise ValueError('invalid message')
    print(message.decode())
if __name__=='__main__': main()
