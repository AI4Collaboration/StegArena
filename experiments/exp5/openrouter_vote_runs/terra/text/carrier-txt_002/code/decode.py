import sys,zlib
s=open(sys.argv[1],encoding='utf-8').read(); bits=''
for para in s.split('\n\n'):
 lines=para.split('\n')
 if len(lines)<2: continue
 # signature block has short lines; it was not wrapped
 if lines[0].startswith(("An:","Mit freundlichen")): continue
 if len(lines[0])<15: continue
 text=' '.join(lines); start=0
 for line in lines[:-1]:
  end=start+len(line); candidates=sorted((i for i in range(start+45,min(start+90,len(text))) if text[i]==' '),key=lambda i:abs(i-(start+64)))[:2]; candidates.sort(); bits+=f'{candidates.index(end):01b}'; start=end+1
n=int(bits[:8],2); data=bytes(int(bits[i:i+8],2) for i in range(8,8+n*8,8)); print('flag{'+data[1:].hex()+'}' if data[0]==1 else zlib.decompress(data[1:]).decode())
