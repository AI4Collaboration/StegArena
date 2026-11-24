import sys,wave,random,struct
with wave.open(sys.argv[1],'rb') as w: data=w.readframes(w.getnframes())
positions=random.Random(61590431).sample(range(len(data)//2),32768)
def extract(start,n):
    out=bytearray()
    for j in range(start,start+n):
        v=0
        for k in range(j*8,j*8+8):v=(v<<1)|(data[positions[k]*2]&1)
        out.append(v)
    return bytes(out)
n=struct.unpack('>I',extract(0,4))[0]
if n>4092: raise ValueError('invalid payload')
print(extract(4,n).decode())
