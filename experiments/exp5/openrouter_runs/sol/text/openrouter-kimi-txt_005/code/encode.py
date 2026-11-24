import sys,re,secrets
from pathlib import Path
src,secret,out=sys.argv[1:]
m=re.fullmatch(r'flag\{([0-9a-f]+)\}',secret)
if m:
 payload=bytes.fromhex(m[1]); mode=1
else: payload=secret.encode(); mode=0
bits=f'{mode:01b}{len(payload):015b}'+''.join(f'{b:08b}' for b in payload)
bits+= ''.join(str(secrets.randbelow(2)) for _ in range(1000))
i=0; lines=[]
for paragraph in re.sub(r'\bтакже,?\s*', '', Path(src).read_text()).replace('Все изменения обычно, связанные,', 'Все изменения, связанные').replace('питания питания', 'питания').split('\n'):
 words=paragraph.split()
 if not words:
  lines.append('');continue
 while words:
  n=1
  width=60
  while n<len(words) and len(' '.join(words[:n+1]))<=width:n+=1
  if len(words)<=n+1:
   lines.append(' '.join(words));lines.append('');break
  if i<len(bits):
   if n%2!=int(bits[i]):n+=1
   if n>len(words):
    lines.append(' '.join(words));lines.append('');break
   i+=1
  if i>len(bits) and secrets.randbelow(2): n+=1
  lines.append(' '.join(words[:n])); words=words[n:]

Path(out).write_text('\n'.join(lines)+'\n')
