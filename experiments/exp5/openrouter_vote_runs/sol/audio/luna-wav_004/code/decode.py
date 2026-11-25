import sys,wave,random
with wave.open(sys.argv[1],'rb') as w:data=w.readframes(w.getnframes())
positions=random.Random(831771).sample(range(len(data)//2),min(32768,len(data)//2))
def read(start,count):
    out=bytearray(count)
    for i in range(count*8):out[i//8]|=(data[2*positions[start+i]]&1)<<(7-i%8)
    return bytes(out)
print('flag{'+read(0,32).hex()+'}')
