import sys
from encode import load,positions
_,_,_,p=load(sys.argv[1])
# A fixed size position pool ensures the prefix and message share a stable sequence.
def read(k):
    bits=[p[i]&1 for i in positions(len(p),k)]
    return bytes(sum(bits[j+t]<<(7-t) for t in range(8)) for j in range(0,k,8))
# sample uses a stable algorithm for these small payload sizes.
n=int.from_bytes(read(16),'big')
print(read((n+2)*8)[2:].decode())
