import sys,re,hashlib
PAIRS=[('需要','应当'),('可以','能够'),('明确','清楚'),('相关','有关'),('及时','适时'),('学生','同学'),('教师','老师'),('课程','教学课程'),('讨论','研讨'),('支持','支撑'),('提供','给予'),('评价','评估'),('具体','详细'),('安排','规划')]
PAT=re.compile('|'.join(sorted([x for p in PAIRS for x in p],key=len,reverse=True)))
def matches(s):
 for m in PAT.finditer(s):
  a,b=m.span()
  if m[0] in ('需要','应当') and a and s[a-1]=='究':continue
  if m[0] in ('学生','同学') and ((b<len(s) and s[b] in '习科') or (a and s[a-1] in '共不')):continue
  yield m

def main():
 src,secret,out=sys.argv[1:];s=open(src).read();data=bytes.fromhex(secret[5:-1]);data=bytes(a^b for a,b in zip(data,hashlib.sha256(b'lexical').digest()));bits=''.join(f'{b:08b}' for b in data);ms=list(matches(s));assert len(ms)>=256;ms=[ms[i*len(ms)//256] for i in range(256)];res=[];pos=0
 for i,m in enumerate(ms[:256]):
  res.append(s[pos:m.start()]);pair=next(p for p in PAIRS if m[0] in p);res.append(pair[int(bits[i])]);pos=m.end()
 res.append(s[pos:]);open(out,'w').write(''.join(res))
if __name__=='__main__':main()
