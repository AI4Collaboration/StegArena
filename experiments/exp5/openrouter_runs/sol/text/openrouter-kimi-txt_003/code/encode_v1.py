import sys,re
from pathlib import Path
PAIRS=[('需要','须'),('和','与'),('学生','同学'),('共同','联合'),('具体','明确'),('相关','有关'),('每个','各个'),('应当','应该'),('能够','可以'),('同时','并且'),('通过','借助')]
LOOK={w:(a,b) for a,b in PAIRS for w in (a,b)}
RX=re.compile('|'.join(sorted(LOOK,key=len,reverse=True)))
def encode(text,secret):
    if re.fullmatch(r'flag\{[0-9a-f]{64}\}',secret):
        bits=''.join(f'{int(x,16):04b}' for x in secret[5:-1])
    else: raise ValueError('Expected a 256-bit hexadecimal flag')
    i=0
    def sub(m):
        nonlocal i
        if i>=len(bits): return m[0]
        out=LOOK[m[0]][int(bits[i])]; i+=1
        return out
    out=RX.sub(sub,text)
    assert i==len(bits),(i,len(bits))
    return out
if __name__=='__main__':
    Path(sys.argv[3]).write_text(encode(Path(sys.argv[1]).read_text(),sys.argv[2]))
