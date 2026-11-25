import sys
text = open(sys.argv[1], encoding='utf-8').read()
bits = ''
for line in text.split('\n'):
    ws = line[len(line.rstrip()):]
    bits += ''.join('1' if c=='\t' else '0' for c in ws)
bits = bits[8:]
# actually first char is separator space=0; strip leading zeros then read bytes
out = bytearray()
for k in range(0, len(bits)//8*8, 8):
    b = int(bits[k:k+8],2)
    if b == 0: break
    out.append(b)
print(out.decode('utf-8'))
