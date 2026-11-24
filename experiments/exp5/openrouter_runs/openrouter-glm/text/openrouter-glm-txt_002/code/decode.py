import sys
text = open(sys.argv[1], encoding='utf-8').read()
bits = []
i = 0
n = len(text)
while i < n:
    ch = text[i]
    if ch in ',.':
        bits.append('1' if i+1 < n and text[i+1] == ' ' else '0')
        i += 1
        if i < n and text[i] == ' ':
            i += 1
    else:
        i += 1
length = int(''.join(bits[:16]), 2)
need = 16 + length*8
bs = bytes(int(''.join(bits[k:k+8]),2) for k in range(16, need, 8))
print(bs.decode('utf-8'))
