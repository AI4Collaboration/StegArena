import sys,math,hashlib
from pathlib import Path
def permute(a,n):
 out=[]
 while a:
  f=math.factorial(len(a)-1);q,n=divmod(n,f);out.append(a.pop(q))
 return out
def main():
 ps=Path(sys.argv[1]).read_text().split('\n\n');key=hashlib.sha256(sys.argv[2].encode()).digest()[:5];n=int.from_bytes(key,'big');ps[9:-2]=permute(ps[9:-2],n);Path(sys.argv[3]).write_text('\n\n'.join(ps))
if __name__=='__main__':main()
