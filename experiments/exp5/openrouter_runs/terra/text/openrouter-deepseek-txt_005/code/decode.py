import sys,re
s=open(sys.argv[1],encoding='utf8').read(); bits=''
for p in s.split('\n\n'):
 lines=p.split('\n')
 if lines[0].startswith(('Кому:', 'С уважением,')): continue
 for i in range(len(lines)-1):
  remaining=' '.join(lines[i:]); c=[m.start() for m in re.finditer(' ',remaining[:79])]
  if len(c)<4 or len(lines[i]) not in c[-4:]: raise ValueError('invalid line')
  bits+=f'{c[-4:].index(len(lines[i])):02b}'
  if len(bits)>=256:
   print('flag{'+bytes(int(bits[j:j+8],2) for j in range(0,256,8)).hex()+'}'); sys.exit()
raise ValueError('missing data')
