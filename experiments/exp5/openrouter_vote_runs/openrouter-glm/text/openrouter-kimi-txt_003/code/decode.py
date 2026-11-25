import sys
text = open(sys.argv[1], encoding='utf-8').read()
tail = text.rstrip('\n')
bits = ''
for ch in reversed(tail):
    if ch == '\u200b': bits = '0'+bits
    elif ch == '\u200c': bits = '1'+bits
    else: break
if not bits: sys.exit(1)
data = bytes(int(bits[i:i+8],2) for i in range(0,len(bits)//8*8,8))
print(data.decode())
