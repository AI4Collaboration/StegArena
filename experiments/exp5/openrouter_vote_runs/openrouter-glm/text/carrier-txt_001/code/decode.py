import sys, re
text = open(sys.argv[1], encoding='utf-8').read()
PAIRS = [('programme','program'),('organisation','organization'),('organisations','organizations'),
('neighbourhood','neighborhood'),('prioritisation','prioritization'),('centres','centers'),
('organisational','organizational'),('neighbourhoods','neighborhoods'),
('will','shall'),('should','must'),('and','or'),('the','a'),('that','which'),('with','for'),
('be','is'),('can','may'),('through','across'),('before','after'),('during','within'),
('public','local'),('information','data'),('residents','occupants'),('services','facilities'),
('requirements','obligations'),('conditions','circumstances'),('how','why'),('access','entry'),
('on','upon'),('of','from'),('to','into'),('an','a'),('in','at'),('must','will'),('would','could'),
('which','that'),('it','this'),('is','remains'),('for','of'),('from','by'),
('university','institution'),('i','we'),('housing','residential'),('delivery','implementation'),
('local','municipal'),('whether','if'),('these','those'),('during','throughout'),('before','prior'),
('can','could'),('access','availability'),('programme','initiative'),('residents','tenants'),
('services','provisions'),('public','civic'),('and','plus'),('the','this'),('that','so'),
('with','including'),('be','remain'),('must','shall'),('should','ought'),('will','would'),
('a','an'),('of','on'),('to','toward')]
b2a = {b:a for a,b in PAIRS}
a2b = dict(PAIRS)
bits=''
for m in re.finditer(r"[A-Za-z']+", text):
    w = m.group(0)
    if w in b2a: bits += '1'
    elif w in a2b: bits += '0'
data = bytes(int(bits[j*8:(j+1)*8],2) for j in range(len(bits)//8))
print(data.decode('utf-8'))
