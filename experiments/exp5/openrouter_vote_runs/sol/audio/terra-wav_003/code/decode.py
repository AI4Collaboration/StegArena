import sys,wave,random,struct
with wave.open(sys.argv[1],'rb') as w:
    width=w.getsampwidth();data=w.readframes(w.getnframes())
r=random.Random(76139248);positions=r.sample(range(len(data)//width),8192)
def read(start,n):
    out=bytearray()
    for i in range(start,start+n*8,8):
        v=0
        for j in range(8):v=(v<<1)|((data[positions[i+j]*width]>>4)&1)
        out.append(v)
    return bytes(out)
n=struct.unpack('>I',read(0,4))[0]
print('flag{'+read(32,n).hex()+'}')
