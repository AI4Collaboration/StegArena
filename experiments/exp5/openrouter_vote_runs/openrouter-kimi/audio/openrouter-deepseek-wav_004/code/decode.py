#!/usr/bin/env python3
import sys,wave,struct,random,hashlib,math
N=64;K=8;STEP=32.0
C=[math.cos(math.pi*(2*n+1)*K/(2*N))*math.sqrt(2/N) for n in range(N)]
def crypt(data):
 out=bytearray()
 for counter,i in enumerate(range(0,len(data),32)):
  key=hashlib.sha256(b'audio-position-key-7f31'+struct.pack('>I',counter)).digest();out.extend(a^b for a,b in zip(data[i:i+32],key))
 return bytes(out)
with wave.open(sys.argv[1],'rb') as w: raw=w.readframes(w.getnframes());frames=w.getnframes()
vals=struct.unpack('<%dh'%(len(raw)//2),raw);rng=random.Random(0x51A7C9);chosen=rng.sample(range(frames//N),48)
def getbits(blocks):
 out=[]
 for b in blocks:
  off=b*N*2;coef=sum(C[n]*vals[off+2*n] for n in range(N));out.append(int(round(coef/STEP))&1)
 return out
def pack(bits):return bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,len(bits),8))
head=crypt(pack(getbits(chosen)))
if head[:4]!=b'STEG':raise ValueError('No message')
n=struct.unpack('>H',head[4:6])[0];total=6+n+8;chosen+=rng.sample(range(frames//N),total*8-48);data=crypt(pack(getbits(chosen)));payload=data[6:6+n]
if hashlib.sha256(payload).digest()[:8]!=data[6+n:]:raise ValueError('Bad checksum')
sys.stdout.write(payload.decode().rstrip('\n'))
