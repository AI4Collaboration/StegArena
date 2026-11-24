import sys,re
from pathlib import Path
PAIRS=[('学生','学员'),('教师','老师'),('研究','探究'),('课程','教学课程'),('需要','有必要'),('应当','应该'),('资料','文献资料'),('说明','阐明'),('评价','评估')]
def main():
 s=Path(sys.argv[1]).read_text(); secret=sys.argv[2]; payload=bytes.fromhex(secret[5:-1]); bits=''.join(f'{b:08b}' for b in payload); i=0
 def sub(m):
  nonlocal i
  a=m.group(); p=next(p for p in PAIRS if a==p[0]); b=bits[i] if i<len(bits) else '0'; i+=1; return p[int(b)]
 s=re.sub('|'.join(re.escape(p[0]) for p in PAIRS),sub,s)
 if i<len(bits):raise ValueError('capacity')
 Path(sys.argv[3]).write_text(s)
if __name__=='__main__':main()
