import sys
from common import read,positions
chunks,w,h,rows,filters=read(sys.argv[1]); poss=positions(w,h,16)
def get(ps):
 bits=[rows[p//(w*3)][p%(w*3)]&1 for p in ps];return bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,len(bits),8))
n=int.from_bytes(get(poss),'big'); assert n<=65535
payload=get(positions(w,h,(n+2)*8));print(payload[2:].decode())
