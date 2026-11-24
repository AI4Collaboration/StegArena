import sys,wave,random,struct
with wave.open(sys.argv[1],'rb') as w:
    sw=w.getsampwidth(); data=w.readframes(w.getnframes())
positions=random.Random(867452019).sample(range(len(data)//sw),32768)
def read(start,n):
    out=bytearray()
    for j in range(start,start+n*8,8):
        val=0
        for k in range(8): val=(val<<1)|(data[positions[j+k]*sw]&1)
        out.append(val)
    return bytes(out)
n=struct.unpack('>I',read(0,4))[0]
print(read(32,n).decode())
