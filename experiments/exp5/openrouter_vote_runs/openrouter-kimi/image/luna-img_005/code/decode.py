import sys, hashlib, struct, zlib
from encode import readpng, positions

def integer(bits): return sum(b<<(len(bits)-1-i) for i,b in enumerate(bits))
def main():
    w,h,vals,filters=readpng(sys.argv[1]); head=[vals[p]&1 for p in positions(len(vals),48)]
    if integer(head[:32])!=0x7f534731: raise ValueError('No message')
    n=integer(head[32:48]); total=48+8*n+32
    bits=[vals[p]&1 for p in positions(len(vals),total)]
    raw=bytes(integer(bits[i:i+8]) for i in range(0,total,8)); data=raw[6:6+n]
    if zlib.crc32(data)!=integer(bits[-32:]): raise ValueError('Bad checksum')
    print(zlib.decompress(data).decode())
if __name__=='__main__': main()
