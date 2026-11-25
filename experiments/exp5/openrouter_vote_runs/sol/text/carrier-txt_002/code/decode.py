import sys,hashlib
text=open(sys.argv[1]).read();bits=''
for p in open(sys.argv[1]).read().split('\n\n'):
 if len(p)<300:continue
 for line in p.splitlines()[:-1]:bits+=str(len(line.split())%2)
mask=''.join(f'{v:08b}' for v in hashlib.sha256(' '.join(text.split()).encode()).digest())
bits=''.join(str(int(x)^int(y)) for x,y in zip(bits,mask))
print('flag{'+format(int(bits[:256],2),'064x')+'}')
