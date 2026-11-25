import sys,wave,struct,random
with wave.open(sys.argv[1],'rb') as w:
 p=w.getparams(); raw=w.readframes(p.nframes)
x=struct.unpack('<%dh'%(len(raw)//2),raw); N=20000; bits=[]
for j in range(4096):
 if (j+1)*N>p.nframes: break
 vals=x[j*N*p.nchannels:(j+1)*N*p.nchannels]
 bits.append(round(sum(v&1 for v in vals)/len(vals)))
out=bytes(sum(bits[i+k]<<(7-k) for k in range(8)) for i in range(0,len(bits)-7,8)); n=int.from_bytes(out[:2],'big');print(out[2:2+n].decode())
