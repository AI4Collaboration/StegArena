import sys
from common import *
chunks,w,h,raw=read(sys.argv[1]); stride=w*3
def get(n):
 rows=random.Random(574932).sample(range(h),n)
 bits=[raw[y*(stride+1)]%2 for y in rows]
 return bytes(sum(bits[j+i]<<(7-i) for i in range(8)) for j in range(0,n,8))
length=int.from_bytes(get(16),'big'); print(get((length+2)*8)[2:].decode())
