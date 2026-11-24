import sys
s=open(sys.argv[1]).read();bits=''
for p in s.rstrip().split('\n\n'):
 lines=p.split('\n')
 if len(lines)<=1 or not all(len(x)>=55 for x in lines[:-1]): continue
 words=' '.join(lines).split(); offset=0
 for line in lines[:-1]:
  rem=words[offset:]; length=0; candidates=[]
  for k,w in enumerate(rem):
   length+=len(w)+(k>0)
   if length>=100: break
   if length>=55 and k+1<len(rem): candidates.append(length)
  residues={x%8 for x in candidates}
  width=3 if len(residues)==8 else (2 if len({x%4 for x in residues})==4 else (1 if len({x%2 for x in residues})==2 else 0))
  width=min(width,256-len(bits))
  if width: bits+=format(len(line)%(2**width),f'0{width}b')
  offset+=len(line.split())
raw=bytes(int(bits[i:i+8],2) for i in range(0,256,8))
print('flag{'+raw.hex()+'}')
