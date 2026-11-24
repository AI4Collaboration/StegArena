import sys,textwrap,re,random

def main():
 t=open(sys.argv[1]).read();payload=bytes.fromhex(sys.argv[2][5:-1]);ns=[int(c,16) for c in payload.hex()];i=0;out=[]
 fixes={'together together with':'with','its own own':'its own','by way of':'through','at points when':'when','these particular':'these','this particular':'this','ought to':'should','in order that':'so that','together with':'with','includes within it':'includes','include within it':'include','in situations where':'where','in advance of works begin':'before works begin','finish off':'complete','each and every single':'each','every single':'each','long term':'long-term','in person':'in-person','a transparent assessment distinguishes':'a transparent assessment that distinguishes','a consolidated schedule includes':'a consolidated schedule that includes','dependencies directly affect':'dependencies that directly affect','. these':'. These', '. this':'. This', '. in situations':'. In situations', ". we'd":". We'd"}
 for a,b in fixes.items():t=re.sub(r'\b'+re.escape(a)+r'\b',lambda m:b,t)
 t=re.sub(r'([.!?]\s+)([a-z])',lambda m:m[1]+m[2].upper(),t)
 bits=''.join(f'{b:08b}' for b in payload)
 lines=[]
 for p in t.split('\n\n'):
  lines.extend(textwrap.wrap(p,width=62,replace_whitespace=True) if len(p)>300 else p.splitlines())
  lines.append('')
 if len(lines)<256:raise ValueError(len(lines))
 rng=random.Random(73129)
 with open(sys.argv[3],'wb') as f:
  for i,line in enumerate(lines):f.write(line.encode()+ (b'\r\n' if ((int(bits[i]) if i<len(bits) else 0) ^ rng.randrange(2))==1 else b'\n'))
if __name__=='__main__':main()
