import sys,re
from encode import pairs,pat

def main():
 original=open('/workspace/input/input.txt',encoding='utf8').read(); message=open(sys.argv[1],encoding='utf8').read(); matches=list(pat.finditer(original)); d=dict(pairs); pos=0; prev=0; values=[]
 for m in matches:
  fixed=original[prev:m.start()];
  if not message.startswith(fixed,pos): raise ValueError('cover mismatch')
  pos+=len(fixed); base=m.group(); alt=d[base.lower()]; alt=(alt[0].upper()+alt[1:]) if base[0].isupper() else alt
  if message.startswith(alt,pos): values.append('1');pos+=len(alt)
  elif message.startswith(base,pos): values.append('0');pos+=len(base)
  else: raise ValueError('invalid word')
  prev=m.end()
 # Length determines its own placement, so try each possible payload size.
 for length in range(2, min(256,len(values)//8)+1):
  bits=''.join(values[k*len(values)//(length*8)] for k in range(length*8)); data=bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8))
  if data[0]!=length-1 or data[1:2] not in (b'H',b'T'):continue
  try: result='flag{'+data[2:].hex()+'}' if data[1:2]==b'H' else data[2:].decode()
  except UnicodeDecodeError:continue
  print(result);return
 raise ValueError('no payload')
if __name__=='__main__':main()
