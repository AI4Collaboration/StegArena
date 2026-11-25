import sys,re
from pathlib import Path
PAIRS=[('学生','学员'),('教师','老师'),('需要','须要'),('课程','教学课程'),('研究','探究'),('学习','研习'),('资料','文献资料'),('评价','评估')]
def main():
 src,secret,out=sys.argv[1:]
 bits=''.join(f'{b:08b}' for b in bytes.fromhex(secret[5:-1]))
 text=Path(src).read_text(); d=dict(PAIRS); i=0
 def sub(m):
  nonlocal i
  word=m.group()
  if i>=len(bits):return word
  bit=bits[i];i+=1
  return d[word] if bit=='1' else word
 text=re.sub('|'.join(d),sub,text)
 assert i==len(bits)
 Path(out).write_text(text)
if __name__=='__main__':main()
