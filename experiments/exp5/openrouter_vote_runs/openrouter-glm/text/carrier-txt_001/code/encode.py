import sys, re
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(inp, encoding='utf-8').read()
data = secret.encode('utf-8')
bits = ''.join(format(b,'08b') for b in data)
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
PAIRS_MAP = {a:(a,b) for a,b in PAIRS}
i=0
def repl(m):
    global i
    if i < len(bits):
        i+=1
        return PAIRS_MAP[m.group(1)][1] if bits[i-1]=='1' else m.group(1)
    return m.group(0)
pattern = re.compile(r'\b(' + '|'.join(a for a,b in PAIRS) + r')\b')
res = pattern.sub(repl, text)
if i < len(bits): sys.exit('not enough carriers: %d' % i)
open(out,'w',encoding='utf-8').write(res)
