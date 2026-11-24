import sys,wave,random,hashlib
with wave.open(sys.argv[1],'rb') as w: data=w.readframes(w.getnframes())
r=random.Random(int.from_bytes(hashlib.sha256(b'gentle audio').digest()[:8],'big'))
slots=list(range(len(data)//2)); r.shuffle(slots)
def bit(i): return int.from_bytes(data[2*i:2*i+2],'little',signed=True)&1
bits=[bit(i) for i in slots[:16]]
n=int(''.join(map(str,bits)),2)
allb=[bit(i) for i in slots[16:16+n*8]]
print(bytes(int(''.join(map(str,allb[j:j+8])),2) for j in range(0,len(allb),8)).decode())
