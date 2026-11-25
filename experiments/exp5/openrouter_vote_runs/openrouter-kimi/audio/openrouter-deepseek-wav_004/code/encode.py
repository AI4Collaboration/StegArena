#!/usr/bin/env python3
import sys,wave,struct,random,hashlib,math
N=64; K=8; STEP=32.0
C=[[math.cos(math.pi*(2*n+1)*k/(2*N))*math.sqrt((1 if k==0 else 2)/N) for n in range(N)] for k in range(N)]
def crypt(data):
 out=bytearray()
 for counter,i in enumerate(range(0,len(data),32)):
  key=hashlib.sha256(b'audio-position-key-7f31'+struct.pack('>I',counter)).digest()
  out.extend(a^b for a,b in zip(data[i:i+32],key))
 return bytes(out)
def main():
 src,secret,dst=sys.argv[1:4]
 payload=secret.encode()+b'\n'; payload=b'STEG'+struct.pack('>H',len(payload))+payload+hashlib.sha256(payload).digest()[:8]; payload=crypt(payload)
 bits=[(b>>(7-j))&1 for b in payload for j in range(8)]
 with wave.open(src,'rb') as w: params=w.getparams();raw=w.readframes(w.getnframes())
 if params.sampwidth!=2 or params.nchannels!=2: raise ValueError('16-bit stereo PCM required')
 vals=list(struct.unpack('<%dh'%(len(raw)//2),raw)); blocks=params.nframes//N
 rng=random.Random(0x51A7C9); chosen=rng.sample(range(blocks),len(bits))
 for block,bit in zip(chosen,bits):
  off=block*N*2; x=[float(vals[off+2*i]) for i in range(N)]
  coeff=sum(C[K][n]*x[n] for n in range(N)); target=round(coeff/STEP)*STEP
  if int(round(target/STEP))&1 != bit: target += STEP if coeff>=target else -STEP
  delta=target-coeff
  for n in range(N): vals[off+2*n]=max(-32768,min(32767,round(x[n]+delta*C[K][n])))
 with wave.open(dst,'wb') as w: w.setparams(params);w.writeframes(struct.pack('<%dh'%len(vals),*vals))
if __name__=='__main__':main()
