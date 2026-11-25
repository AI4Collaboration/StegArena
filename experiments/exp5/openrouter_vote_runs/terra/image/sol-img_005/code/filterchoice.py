def options(row,prev):
 scores=[0]*5
 for i,x in enumerate(row):
  l=row[i-3] if i>=3 else 0; u=prev[i]; c=prev[i-3] if i>=3 else 0
  p=l+u-c; a=abs(p-l); b=abs(p-u); d=abs(p-c); pa=l if a<=b and a<=d else u if b<=d else c
  for j,pred in enumerate((0,l,u,(l+u)//2,pa)):
   v=(x-pred)&255; scores[j]+=min(v,256-v)
 return sorted(range(5),key=lambda j:scores[j])[:2]
