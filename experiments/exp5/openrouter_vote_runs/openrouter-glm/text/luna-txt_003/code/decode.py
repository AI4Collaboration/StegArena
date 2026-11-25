import sys, re
text = open(sys.argv[1], encoding='utf-8').read()
occ = [m.start()+1 for m in re.finditer('的', text)]
bits = ''.join('1' if text[i]=='地' else '0' for i in occ)
print(''.join(chr(int(bits[i:i+8],2)) for i in range(0,len(bits),8)))
