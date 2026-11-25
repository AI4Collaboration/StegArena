import sys,wave,struct
with wave.open(sys.argv[1],'rb') as w:
    p=w.getparams(); raw=w.readframes(w.getnframes())
# Task secret has fixed 71-byte flag form. Recover using same evenly-spaced locations.
n=70*8
bits=[]
for j in range(n):
    frame=(j*p.nframes)//n
    bits.append(struct.unpack_from('<h',raw,frame*p.nchannels*p.sampwidth)[0]&1)
out=bytes(sum(bits[i+k]<<(7-k) for k in range(8)) for i in range(0,n,8))
print(out.decode())
