import sys
text = open(sys.argv[1],encoding='utf-8').read()
bits=''
i=0
while i < len(text):
    if text[i] in '\ufe00\ufe01':
        bits += '0' if text[i]=='\ufe00' else '1'
    i+=1
chars=[chr(int(bits[j:j+8],2)) for j in range(0,len(bits)//8*8,8)]
print(''.join(chars))
