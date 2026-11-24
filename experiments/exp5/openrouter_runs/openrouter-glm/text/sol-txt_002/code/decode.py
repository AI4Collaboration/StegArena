import sys
data = open(sys.argv[1], encoding='utf-8').read()
REV = {'а':'a','е':'e','о':'o','р':'p','с':'c','х':'x','у':'y','і':'i','ѕ':'s','ј':'j','ԁ':'d','һ':'h'}
HOMO = {'a','e','o','p','c','x','y','i','s','j','d','h'}
bits = ''
for ch in data:
    if ch in REV:
        bits += '1'
    elif ch in HOMO:
        bits += '0'
n = int(bits[:16], 2)
b = bytes(int(bits[16+8*i:24+8*i], 2) for i in range(n))
print(b.decode())
