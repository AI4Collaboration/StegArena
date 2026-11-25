import sys,re
pairs=[('should', 'must'), ('will', 'shall'), ('can', 'may'), ('include', 'contain'), ('provide', 'offer'), ('require', 'need'), ('clear', 'obvious'), ('local', 'nearby'), ('public', 'community'), ('information', 'details'), ('residents', 'occupants'), ('before', 'prior to'), ('after', 'following'), ('through', 'via'), ('each', 'every'), ('also', 'too'), ('whether', 'if'), ('within', 'inside'), ('during', 'throughout'), ('about', 'regarding'), ('relevant', 'appropriate'), ('agreed', 'accepted'), ('available', 'accessible'), ('necessary', 'needed'), ('practical', 'workable'), ('responsible', 'accountable'), ('maintain', 'keep'), ('review', 'assess'), ('examine', 'inspect'), ('ensure', 'confirm'), ('support', 'assistance'), ('services', 'facilities'), ('conditions', 'circumstances'), ('decisions', 'choices'), ('evidence', 'proof'), ('identify', 'determine'), ('establish', 'create'), ('proposed', 'suggested'), ('existing', 'current'), ('sufficient', 'adequate'), ('direct', 'immediate'), ('consistent', 'uniform'), ('distinct', 'separate'), ('actual', 'real'), ('complete', 'comprehensive'), ('expected', 'anticipated'), ('ordinary', 'normal'), ('meaningful', 'significant'), ('approved', 'authorised'), ('named', 'designated'), ('technical', 'specialist'), ('completed', 'finished'), ('initial', 'early'), ('routine', 'regular'), ('eventual', 'ultimate'), ('identified', 'recognised'), ('documented', 'recorded'), ('coordinated', 'synchronised'), ('safe', 'secure'), ('timely', 'prompt'), ('possibility', 'risk'), ('improved', 'enhanced'), ('verified', 'confirmed'), ('proportionate', 'commensurate'), ('usable', 'serviceable'), ('associated', 'related'), ('binding', 'enforceable'), ('ultimately', 'finally'), ('concrete', 'tangible'), ('dependable', 'reliable'), ('particularly', 'especially')]
# unique word mapping, first definition wins
m={}
for a,b in pairs:
 m[a]=b
src,secret,out=sys.argv[1:]; text=open(src).read(); data=secret.encode();bits=iter(''.join(f'{b:08b}' for b in len(data).to_bytes(2,'big')+data))
pat=re.compile(r'\b('+'|'.join(map(re.escape,sorted(m,key=len,reverse=True)))+r')\b',re.I)
def sub(x):
 try:b=next(bits)
 except StopIteration:return x.group()
 w=x.group(); r=m[w.lower()]
 return r.capitalize() if w[0].isupper() else r
text=pat.sub(sub,text);open(out,'w').write(text)
