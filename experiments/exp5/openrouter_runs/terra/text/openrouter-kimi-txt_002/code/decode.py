import sys
parts=open(sys.argv[1],encoding='utf8').read().strip().split('\n\n');bits=''
for para in parts[2:]:
 lines=para.splitlines();words=' '.join(lines).split()
 for line in lines[:-1]:
  options=[];length=0
  for i,w in enumerate(words):
   length+=len(w)+(i>0)
   if i+1<len(words):options.append((abs(length-69),i+1))
   if length>90:break
  options=sorted(n for _,n in sorted(options)[:2]);n=len(line.split());bits+=str(options.index(n));words=words[n:]
  if len(bits)==256:
   print('flag{'+format(int(bits,2),'064x')+'}');sys.exit()
raise ValueError('incomplete')
