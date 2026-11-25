import sys,wave,random,struct,zlib
with wave.open(sys.argv[1],'rb') as w:
    data=w.readframes(w.getnframes())
positions=random.Random(918273645).sample([i for i in range(len(data)//2) if abs(struct.unpack_from("<h",data,i*2)[0])>=2002],8192)
def read(start,n):
    result=bytearray()
    for j in range(start*8,(start+n)*8,8):
        v=0
        for k in range(8): v=(v<<1)|(data[positions[j+k]*2]&1)
        result.append(v)
    return bytes(result)
n=struct.unpack('>H',read(0,2))[0]
assert n<=1018
payload=read(2,n)
assert zlib.crc32(payload)==struct.unpack('>I',read(n+2,4))[0]
print(payload.decode())
