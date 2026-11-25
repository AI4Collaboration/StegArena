import sys,wave,random,hashlib
with wave.open(sys.argv[1],'rb') as w: raw=w.readframes(w.getnframes())
n=len(raw)//2
r=random.Random(0x5A17C0DE)
# length field is first 16 bits; next fixed 4096 bits payload budget
indices=sorted(r.sample(range(n), 5000))
def readbits(count):
 out=[]
 for idx in indices[:count]: out.append(raw[idx*2]&1)
 return out
def val(bits):
 x=0
 for b in bits:x=(x<<1)|b
 return x
length=val(readbits(16)); bits=readbits(16+(length+4)*8)
data=bytes(val(bits[i:i+8]) for i in range(16,16+length*8,8))
chk=bytes(val(bits[i:i+8]) for i in range(16+length*8,16+(length+4)*8,8))
if len(data)!=length or hashlib.sha256(data).digest()[:4]!=chk: raise SystemExit('no valid payload')
print(data.decode(),end='')
