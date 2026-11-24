import sys
text = open(sys.argv[1], encoding='utf-8').read()
bits=''
for line in text.split('\n'):
    t = line.rstrip('\r')
    core = t.rstrip(' \t')
    trail = t[len(core):]
    for ch in trail:
        bits += '1' if ch=='\t' else '0'
bs=bytearray()
for i in range(0,len(bits)//8*8,8):
    b=int(bits[i:i+8],2)
    if b==0: break
    bs.append(b)
print(bs.decode('utf-8'))
