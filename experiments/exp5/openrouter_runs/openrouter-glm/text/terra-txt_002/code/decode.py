import sys
CAP = 1024
text = open(sys.argv[1], encoding='utf-8').read()
space_idx = [i for i,c in enumerate(text) if c in ' \u00a0']
sel = []
prev = -1
for k in range(CAP):
    j = int(k*(len(space_idx)-1)/(CAP-1))
    if j <= prev: j = prev+1
    sel.append(j); prev = j
bits = ''.join('1' if text[space_idx[j]]=='\u00a0' else '0' for j in sel)
bits = bits.rstrip('0')
bits = bits + '0' * ((8 - len(bits) % 8) % 8)
print(bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8)).decode('utf-8'))
