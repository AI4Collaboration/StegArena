# /// script
# dependencies = ["numpy"]
# ///
import sys,wave,hashlib,numpy as np
N=16384; D=(90,120)
def main():
 with wave.open(sys.argv[1],'rb') as w:x=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').reshape(-1,w.getnchannels())[:,0].astype(float)
 def bits(start,count):
  out=[]
  for i in range(start,start+count):
   z=x[i*N:(i+1)*N];z=np.append(z[0],np.diff(z));c=np.fft.irfft(np.log(np.maximum(abs(np.fft.rfft(z)),1e-9)))
   out.append(int(c[D[1]]>c[D[0]]))
  return out
 def data(start,n):
  b=bits(start,n*8);return bytes(sum(b[i+j]<<(7-j) for j in range(8)) for i in range(0,len(b),8))
 if data(0,2)!=b'E3':raise ValueError('no message')
 n=data(2,1)[0];msg=data(3,n)
 if data(3+n,8)!=hashlib.sha256(msg).digest()[:8]:raise ValueError('checksum')
 sys.stdout.write(msg.decode())
if __name__=='__main__':main()
