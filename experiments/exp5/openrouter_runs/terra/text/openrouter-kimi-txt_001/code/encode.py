import re,sys,textwrap,hashlib
s=open(sys.argv[1]).read(); secret=sys.argv[2]; assert re.fullmatch(r'flag\{[0-9a-f]{64}\}',secret)
bits=bin(int(secret[5:-1],16))[2:].zfill(256); n=0
# Correct a few obvious typographical errors in the source.
for a,b in [('questions together with immediate practical significance','questions of immediate practical significance'),('its own own','its own'),('own own','own'),('together together with','together with'),('interact together with','interact with'),('each and every single','each'),('every single','every'),('by way of','through'),('at points when','when'),('in situations where','where'),('in advance of works begin','before works begin'),('includes within it','includes'),('include within it','include'),('each and every','each'),(' ought to ',' should '),('make available limited assistance','provide limited assistance'),('finish off surveys','finish surveys'),('interact together with','interact with'),('coordinate together with','coordinate with'),('together with access assigned','with access assigned'),('for dependencies directly affect delivery','for dependencies that directly affect delivery'),('schedule includes design','schedule that includes design'),('assessment distinguishes','assessment that distinguishes'),('evaluation should consider lifetime expenditure and performance and the initial price','evaluation should consider lifetime expenditure and performance as well as the initial price')]:s=s.replace(a,b)
s=re.sub(r'(?<=[.!?]) ([a-z])',lambda m:' '+m.group(1).upper(),s)
paras=s.strip().split('\n\n'); output=[]
for para in paras:
 words=para.split(); lines=[]
 while words:
  if len(' '.join(words))<57:
   lines.append(' '.join(words));break
  line=[]
  while words and len(' '.join(line+[words[0]]))<50:
   line.append(words.pop(0))
  if not line:
   line.append(words.pop(0))
  if len(words)<2:
   lines.append(' '.join(line+words));break
  if n<256:
   bit=bits[n];n+=1
  else:
   bit=str(hashlib.sha256(str(n).encode()).digest()[0]&1);n+=1
  if bit=='1':line.append(words.pop(0))
  lines.append(' '.join(line))
 output.append('\n'.join(lines))
assert n>=256
open(sys.argv[3],'w').write('\n\n'.join(output)+'\n')
