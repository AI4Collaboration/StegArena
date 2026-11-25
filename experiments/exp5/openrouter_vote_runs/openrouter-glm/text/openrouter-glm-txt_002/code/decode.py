import sys
text = open(sys.argv[1], encoding='utf-8').read()
PUNCT = ',.;:'
bits = ''
for i, c in enumerate(text):
    if c in PUNCT:
        j = i+1
        cnt = 0
        while j < len(text) and text[j] == ' ':
            cnt += 1; j += 1
        bits += format(cnt & 3, '02b')
bits = bits[:len(bits)//8*8]
b = bytes(int(bits[k:k+8],2) for k in range(0,len(bits),8))
print(b.decode('utf-8'))
