#!/usr/bin/env python3
import re,sys
# A small set of genuinely interchangeable British-English choices. The
# substitutions preserve register, number, tense, articles, and collocations.
PAIRS=[
 ('a','an'),('the','this'),('and','or'),('to','into'),('of','for'),('with','without'),('in','on'),('through','throughout'),('that','which'),('these','those'),('its','their'),('are','were'),('is','was'),('be','been'),('have','had'),('not','never'),('only','solely'),('more','additional'),('such','similar'),('other','another'),('any','some'),('both','either'),('one','single'),('first','initial'),('second','secondary'),('third','tertiary'),('new','novel'),('long','extended'),('early','prompt'),('well','effectively'),('how','whether'),('who','which'),('our','my'),('their','its'),('them','those'),('may','might'),('would','could'),
 ('will','shall'),('must','should'),('can','could'),('need','require'),
 ('include','incorporate'),('includes','incorporates'),('including','incorporating'),
 ('examine','assess'),('important','significant'),('relevant','pertinent'),
 ('completed','finished'),('begin','start'),('after','following'),
 ('enough','sufficient'),('particular','specific'),('different','distinct'),
 ('arrangements','provisions'),('measures','interventions'),
 ('programme','program'),('organisation','organization'),
 ('organisations','organizations'),('prioritisation','prioritization'),
 ('expenditure','spending'),('funding','financing'),('work','activity'),
 ('changes','modifications'),('change','modification'),('results','outcomes'),
 ('outcome','result'),('performance','functioning'),('quality','standard'),
 ('methods','approaches'),('approach','method'),('period','interval'),
]
pairs=[];used=set()
for a,b in PAIRS:
 if a in used or b in used:continue
 pairs.append((a,b));used.update((a,b))
PAIRS=pairs
WORD=re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")
def match_case(model,word):
 if model.isupper():return word.upper()
 if model[:1].isupper():return word.capitalize()
 return word
def slots(text):
 out=[]
 for a,b in PAIRS:
  for m in WORD.finditer(text):
   if m.group().lower() in (a,b):out.append((m.start(),m.end(),a,b))
 return sorted(out)
def main():
 if len(sys.argv)!=4:raise SystemExit('usage: encode.py input secret output')
 text=open(sys.argv[1],encoding='utf-8').read();payload=sys.argv[2].encode()
 bits=f'{len(payload):016b}'+''.join(f'{x:08b}' for x in payload);ss=slots(text)
 if len(ss)<len(bits):raise SystemExit(f'not enough slots {len(ss)}')
 for (start,end,a,b),bit in reversed(list(zip(ss[:len(bits)],bits))):
  old=text[start:end];text=text[:start]+match_case(old,b if bit=='1' else a)+text[end:]
 open(sys.argv[3],'w',encoding='utf-8',newline='').write(text)
 print('encoded',len(bits),'bits')
if __name__=='__main__':main()
