import sys,wave,random
with wave.open(sys.argv[1],'rb') as w:
    params=w.getparams(); data=w.readframes(w.getnframes())
if params.sampwidth != 2: raise ValueError('16-bit PCM required')
count=len(data)//2
positions=random.Random(48139857).sample(range(count), min(65537,count))
def readbyte(i):
    x=0
    for p in positions[i*8:i*8+8]: x=(x<<1)|(data[p*2]&1)
    return x
length=(readbyte(0)<<8)|readbyte(1)
if (length+2)*8>len(positions): raise ValueError('invalid payload')
print(bytes(readbyte(i) for i in range(2,length+2)).decode('utf-8'))
