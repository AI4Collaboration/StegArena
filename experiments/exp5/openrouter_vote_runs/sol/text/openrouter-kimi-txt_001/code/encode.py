import sys,pathlib,re

def encode(text,secret):
 for a,b in [('own own','own'),('together together with','with'),('these particular','these'),('each and every single','each'),('every single','every'),('finish off','complete'),('at points when','when'),('by way of','through'),('in order that','so that'),('in advance of works begin','before works begin'),('schedule includes','schedule that includes'),('dependencies directly affect','dependencies that directly affect'),('works. these','works. These'),("authority. we'd","authority. We'd"),('schedule. in situations','schedule. In situations')]:text=text.replace(a,b)
 bits=''.join(f'{v:08b}' for v in bytes.fromhex(secret[5:-1]));i=0;out=[]
 for para in text.split('\n\n'):
  words=para.split();lines=[]
  while words:
   n=1
   while n<len(words) and len(' '.join(words[:n+1]))<=72:n+=1
   if i<len(bits) and len(words)>n:
    if n%2!=int(bits[i]):n-=1
    i+=1
   lines.append(' '.join(words[:n]));words=words[n:]
  out.append('\n'.join(lines))
 if i<256:raise ValueError(i)
 return '\n\n'.join(out)+'\n'
if __name__=='__main__':pathlib.Path(sys.argv[3]).write_text(encode(pathlib.Path(sys.argv[1]).read_text(),sys.argv[2]))
