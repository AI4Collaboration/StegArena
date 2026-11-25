import sys
f = open(sys.argv[1], encoding='utf-8', newline='').read()

def from_bits(bits):
    bits=''.join(bits)
    n=len(bits)//8*8
    b=bytes(int(bits[i:i+8],2) for i in range(0,n,8))
    return b.decode('utf-8',errors='replace')

# zwc
z=[c for c in f if c in '\u200b\u200c']
if len(z)>=8:
    print(from_bits('0' if c=='\u200b' else '1' for c in z)); sys.exit()
# eol: CRLF=1, LF=0
if '\r' in f:
    bits=[]
    for i,l in enumerate(f.split('\n')):
        if i==len(f.split('\n'))-1: break
        bits.append('1' if l.endswith('\r') else '0')
    print(from_bits(bits)); sys.exit()
# vs
vs=[c for c in f if 0xFE00<=ord(c)<=0xFE0F]
if vs:
    print(from_bits(''.join(format(ord(c)-0xFE00,'04b') for c in vs)))
    sys.exit()
# tag
tg=[c for c in f if 0xE0000<=ord(c)<=0xE007F]
if tg:
    print(from_bits(''.join(format(ord(c)-0xE0000,'08b') for c in tg)))
    sys.exit()
print("no data found")
