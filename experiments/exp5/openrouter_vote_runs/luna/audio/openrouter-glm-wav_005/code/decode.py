import sys,wave,random,struct
with wave.open(sys.argv[1],'rb') as w:
 raw=w.readframes(w.getnframes())
n=len(raw)//2
r=random.Random(0x57415631)
# fixed header then decode length

def getbits(count):
 for pos in r.sample(range(n),count):
  yield (raw[2*pos]&1)
def bytify(bits):
 bits=list(bits);return bytes(sum(bits[i+j]<<j for j in range(8)) for i in range(0,len(bits),8))
head=bytify(getbits(40))
if head[:3]!=b'WV1': raise SystemExit('no message')
length=struct.unpack('>H',head[3:5])[0]
r=random.Random(0x57415631)
blob=bytify(getbits((5+length)*8))
print(blob[5:5+length].decode())
