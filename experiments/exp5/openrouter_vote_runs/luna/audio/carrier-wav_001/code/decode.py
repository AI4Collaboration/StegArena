import sys,wave,struct
with wave.open(sys.argv[1],'rb') as w: raw=w.readframes(w.getnframes())
# embedded string length known from framing; bits all stored first 680 bits, selection spacing determined from file size and secret size
n=len('flag{688c65c8c6183e1b483ecb7e35bd7c3d4d0861478a3a43ec7c5ace3631f68684}')*8
step=(len(raw)//2)//n
bits=''.join(str(struct.unpack_from('<h',raw,j*step*2)[0]&1) for j in range(n))
print(bytes(int(bits[i:i+8],2) for i in range(0,n,8)).decode())
