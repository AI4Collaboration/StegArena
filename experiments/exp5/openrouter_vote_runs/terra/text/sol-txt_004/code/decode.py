import sys
s=open('/workspace/input/input.txt',encoding='utf-8').read(); s='\n'.join(x.rstrip(' \t') for x in s.split('\n')); parts=s.split('、'); t=open(sys.argv[1],encoding='utf-8').read(); pos=0; bits=''
for i,p in enumerate(parts[:257]):
 if not t.startswith(p,pos): raise ValueError('carrier differs from reference')
 pos+=len(p)
 if i<256:
  bit=t.startswith('、',pos); bits+=str(int(bit)); pos+=int(bit)
print('flag{'+bytes(int(bits[i:i+8],2) for i in range(0,256,8)).hex()+'}')
