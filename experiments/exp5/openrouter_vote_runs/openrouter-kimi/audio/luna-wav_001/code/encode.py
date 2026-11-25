# /// script
# dependencies = ["numpy"]
# ///
import sys,wave,hashlib,struct,numpy as np
N=16384; D=(90,120); ALPHA=.8
def main():
 src,secret,dst=sys.argv[1:]; raw=secret.encode()
 payload=b'E3'+bytes([len(raw)])+raw+hashlib.sha256(raw).digest()[:8]
 bits=np.unpackbits(np.frombuffer(payload,dtype=np.uint8))
 with wave.open(src,'rb') as w:
  p=w.getparams(); x=np.frombuffer(w.readframes(p.nframes),dtype='<i2').copy().reshape(-1,p.nchannels)
 if len(bits)*N>len(x): raise ValueError('audio too short')
 mono=x[:,0].astype(np.float64)
 for i,b in enumerate(bits):
  a=i*N; z=mono[a:a+N]; d=D[int(b)]
  mono[a+d:a+N]+=ALPHA*z[:-d]
 x[:,0]=np.clip(np.rint(mono),-32768,32767).astype(np.int16)
 with wave.open(dst,'wb') as w: w.setparams(p); w.writeframes(x.tobytes())
if __name__=='__main__':main()
