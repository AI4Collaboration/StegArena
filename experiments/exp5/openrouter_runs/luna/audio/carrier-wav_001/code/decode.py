import sys,wave,struct
with wave.open(sys.argv[1],'rb') as w: raw=w.readframes(w.getnframes())
a=struct.unpack('<'+'h'*(len(raw)//2),raw)
bits=''.join(str(x&1) for x in a[:70*8]);print(bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8)).decode())
