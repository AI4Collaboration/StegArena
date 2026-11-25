import sys, re
text = open(sys.argv[1], encoding='utf-8').read()
bits=''
started=False
for line in text.split('\n'):
    if line == '':
        if started: break
        continue
    m = re.search(r'( +)$', line)
    if m:
        n = len(m.group(1))-1
        if 0 <= n < 256:
            bits += f'{n:08b}'
            started=True
            continue
    if started: break
data = bytes(int(bits[i:i+8],2) for i in range(0,len(bits)//8*8))
print(data.decode('utf-8'))
