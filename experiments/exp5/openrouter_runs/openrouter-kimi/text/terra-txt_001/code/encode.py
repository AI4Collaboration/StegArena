import sys,re
src,secret,dst=sys.argv[1:]
raw=secret.encode(); bits=''.join(f'{b:08b}' for b in len(raw).to_bytes(2,'big')+raw)
groups=[
(['should','ought to'],1),(['must','needs to','has to','is required to'],2),
(['can','could','is able to','may'],2),(['information','details','data','guidance'],2),
(['programme','program','scheme','initiative'],2),(['project','scheme','initiative','undertaking'],2),
(['before','prior to','ahead of','in advance of'],2),(['residents','local people','inhabitants','community members'],2),
(['public','community','civic','municipal'],2),(['will','shall'],1),(['would','could'],1),
(['include','cover'],1),(['provide','supply'],1),(['require','need'],1),(['clear','plain'],1),
(['local','nearby'],1),(['also','additionally'],1),(['where','wherever'],1),(['with','using'],1),
(['for','to'],1),(['on','regarding'],1),(['need','require'],1),(['available','accessible'],1),
(['relevant','applicable'],1),(['practical','workable'],1),(['decisions','choices'],1),
(['services','facilities'],1),(['measures','actions'],1),(['conditions','circumstances'],1),
(['responsibilities','duties'],1),(['requirements','specifications'],1),(['arrangements','provisions'],1),
(['evidence','findings'],1),(['access','availability'],1),(['design','planning'],1),
(['delivery','implementation'],1),(['approval','authorisation'],1),(['monitoring','oversight'],1),
(['maintenance','upkeep'],1),(['construction','building'],1),(['community','neighbourhood'],1),
(['environmental','ecological'],1),(['technical','specialist'],1),(['operational','functional'],1),(['assess','evaluate'],1),(['examine','review'],1),(['support','assistance'],1),(['costs','expenses'],1),(['performance','effectiveness'],1),(['changes','modifications'],1),(['team','group'],1),(['teams','groups'],1),(['works','projects'],1),(['work','activity'],1),(['specific','particular'],1),(['appropriate','suitable'],1),(['responsible','accountable'],1),(['after','following'],1),(['needs','requires'],1),(['review','assess'],1),(['could','might'],1),(['may','might'],1),(['provide','offer'],1)]
text=open(src,encoding='utf-8').read(); pos=0; out=[]; last=0
pat=re.compile(r'\b('+'|'.join(re.escape(g[0][0]) for g in groups)+r')\b',re.I)
for m in pat.finditer(text):
 if pos>=len(bits): break
 w=m.group(); low=w.lower()
 for alts,n in groups:
  if low==alts[0]:
   if pos+n>len(bits): continue
   v=int(bits[pos:pos+n],2); pos+=n; rep=alts[v]
   if w[0].isupper(): rep=rep[0].upper()+rep[1:]
   out.append(text[last:m.start()]); out.append(rep); last=m.end(); break
out.append(text[last:])
if pos<len(bits): raise SystemExit(f'only encoded {pos}/{len(bits)} bits')
open(dst,'w',encoding='utf-8').write(''.join(out))
