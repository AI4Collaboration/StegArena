import sys
from codec import data_chunk,positions
b=open(sys.argv[1],'rb').read(); offset,size=data_chunk(b)
it=positions(size//2,size//2)
bits=''
def read(n):
    global bits
    while len(bits)<n*8:
        syndrome=0
        for j in range(1,128):
            if b[offset+2*next(it)]&1: syndrome ^= j
        bits+=f'{syndrome:07b}'
    out=bytes(int(bits[i:i+8],2) for i in range(0,n*8,8))
    bits=bits[n*8:]
    return out
n=int.from_bytes(read(2),'big')
print(read(n).decode('utf-8'))
