import sys, unicodedata
data = open(sys.argv[1], encoding='utf-8').read()
bits = ''.join('1' if unicodedata.normalize('NFKC', c) != c and len(unicodedata.normalize('NFKC', c)) == 1 else '0' for c in data)
s = ''
for j in range(0, len(bits), 8):
    v = int(bits[j:j+8], 2)
    if v == 0: break
    s += chr(v)
print(s)
