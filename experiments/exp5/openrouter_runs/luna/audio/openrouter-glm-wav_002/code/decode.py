import sys,wave
with wave.open(sys.argv[1],'rb') as w: data=w.readframes(w.getnframes())
bits=[]
for i in range(0,len(data),2): bits.append(data[i]&1)
def byte_at(off):
 v=0
 for b in bits[off:off+8]:v=(v<<1)|b
 return v
for off in range(0,4096):
 if bytes(byte_at(off+i*8) for i in range(5))==b'WAVS1':
  n=byte_at(off+40)*256+byte_at(off+48)
  # byte offsets above are bit offsets: each byte consumes 8 bits
  out=bytes(byte_at(off+(7+i)*8) for i in range(n))
  print(out.decode()); sys.exit(0)
raise SystemExit('message not found')
