import sys, hashlib, random, secrets
from PIL import Image
def main():
 src,msg,dst=sys.argv[1:]; im=Image.open(src).convert('RGB');px=im.load();w,h=im.size
 raw=msg.encode(); salt=secrets.token_bytes(16); out=b''; i=0
 while len(out)<len(raw):out+=hashlib.sha256(salt+i.to_bytes(4,'big')).digest();i+=1
 payload=salt+len(raw).to_bytes(2,'big')+bytes(a^b for a,b in zip(raw,out));bits=[(x>>i)&1 for x in payload for i in range(7,-1,-1)]
 inds=list(range(w*h*3));random.Random(0xA73D9021).shuffle(inds)
 if len(bits)>len(inds):raise ValueError('image too small')
 for j,b in zip(inds,bits):
  p=j//3;c=j%3;x=p%w;y=p//w;q=list(px[x,y]);q[c]=(q[c]&254)|b;px[x,y]=tuple(q)
 im.save(dst,format='PNG')
if __name__=='__main__':main()
