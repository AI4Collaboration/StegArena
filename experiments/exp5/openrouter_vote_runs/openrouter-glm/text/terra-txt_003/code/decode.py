import sys
text = open(sys.argv[1], encoding='utf-8').read()
bits = ''
i = 0
n = len(text)
while i < n:
    ch = text[i]
    if ch in '。，、：；！？）》”’':
        if i + 1 < n and text[i+1] == ' ':
            bits += '1'
            i += 2
            continue
        bits += '0'
    i += 1
    if len(bits) % 8 == 0 and len(bits) >= 8:
        s = ''.join(chr(int(bits[j:j+8],2)) for j in range(0,len(bits),8))
        if s.endswith('}'):
            print(s); break
