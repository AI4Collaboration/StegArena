import sys, wave

w = wave.open(sys.argv[1]); sw = w.getsampwidth()
data = w.readframes(w.getnframes()); w.close()
total = len(data)//sw
stride = total // 4096
def read(n, off):
    return ''.join(str(data[(i+off)*stride*sw]&1) for i in range(n))
ln = int(read(16,0),2)
bits = read(ln*8,16)
print(bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8)).decode())
