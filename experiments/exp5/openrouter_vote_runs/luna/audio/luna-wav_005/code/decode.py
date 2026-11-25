import sys,wave
with wave.open(sys.argv[1],'rb') as w: p=w.getparams(); raw=w.readframes(w.getnframes())
n=len(raw)//2
bits=''.join(str(raw[2*(j*1000)]&1) for j in range(32)); length=int(bits,2); total=(4+length)*8
body=[]
for j in range(total-32):
 pos=32000+(j*(n-32000)//(total-32)); body.append(str(raw[2*pos]&1))
s=''.join(body); payload=bytes(int(s[i:i+8],2) for i in range(0,len(s),8)); print(payload.decode(),end='')
